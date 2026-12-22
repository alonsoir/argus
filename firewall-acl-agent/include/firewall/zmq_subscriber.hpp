//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// zmq_subscriber.hpp - ZMQ Subscriber for ML Detection Messages
// firewall-acl-agent/include/firewall/zmq_subscriber.hpp
// Purpose:
//   - Receives NetworkSecurityEvent messages from ml-detector via ZMQ PUB/SUB
//   - Parses protobuf binary messages
//   - Forwards detections to BatchProcessor for IP blocking
//   - Logs all blocked events to filesystem for RAG ingestion
//   - Handles reconnection, error recovery, and metrics
//
// Architecture:
//   ml-detector (ZMQ PUB) → zmq_subscriber (ZMQ SUB) → batch_processor → ipset
//                                    ↓
//                              FirewallLogger → /vagrant/logs/blocked/*.{json,proto}
//
// Design Philosophy:
//   - Simple blocking recv() in dedicated thread (Phase 1)
//   - Automatic reconnection with exponential backoff
//   - Parse errors are logged and skipped (don't crash)
//   - Metrics via atomic counters (zero lock contention)
//   - Async logging (non-blocking for detection pipeline)
//
// Thread Safety:
//   - run() intended to be called from single dedicated thread
//   - stop() can be called from any thread (atomic flag)
//   - BatchProcessor and FirewallLogger handle their own thread safety
//
// Performance Model:
//   Detection Rate     Throughput      Latency
//   100/sec            10K IPs/sec     <100ms
//   1K/sec             100K IPs/sec    <50ms
//   10K/sec            1M IPs/sec      <10ms
//
// Via Appia Quality: Simple subscriber, let batch_processor do the work
//===----------------------------------------------------------------------===//

#ifndef FIREWALL_ZMQ_SUBSCRIBER_HPP
#define FIREWALL_ZMQ_SUBSCRIBER_HPP

#include <chrono>  // [DDOS-SHADOW-OBS-D293]
#include "firewall/ddos_shadow_policy.hpp"  // [DDOS-SHADOW-D293]
#include "protegidos/manifiesto.hpp"  // [PROTEGIDOS-MANIFIESTO-D318] ADR-060
#include "firewall/ddos_mitigacion.hpp"  // [DDOS-MITIGACION-B2-D302]
#include "firewall/timebase_lite.hpp"  // [TIMEBASE-D295]
#include "firewall/seq_tracker.hpp"  // [TIMEBASE-SEQ-D297]
#include "firewall/batch_processor.hpp"
#include "firewall/logger.hpp"
#include "firewall/etcd_client.hpp"
#include "firewall/clave_csv.hpp"  // [FW-CSV-CLAVE-B2-D316]
#include "network_security.pb.h"
#include <zmq.hpp>
#include <string>
#include <memory>
#include <atomic>
#include <chrono>
#include <optional>
#include <lz4.h>
#include <openssl/evp.h>
// ADR-013 PHASE 2 — DAY 98
#include <seed_client/seed_client.hpp>
#include <crypto_transport/transport.hpp>

namespace mldefender {
namespace firewall {

/**
 * @brief ZMQ Subscriber for receiving ML detection messages
 *
 * This class subscribes to a ZMQ PUB socket (typically from ml-detector),
 * receives NetworkSecurityEvent protobuf messages, and forwards them to a
 * BatchProcessor for IP blocking. All blocked events are logged to disk
 * for RAG ingestion and analysis.
 *
 * Thread Model:
 *   - Call run() from a dedicated thread (blocking event loop)
 *   - Call stop() from any thread to trigger graceful shutdown
 *   - get_stats() and is_running() are thread-safe
 *   - FirewallLogger runs in its own async thread
 *
 * Example Usage:
 * @code
 *   ZMQSubscriber::Config config;
 *   config.endpoint = "tcp://localhost:5572";
 *   config.topic = "";  // Subscribe to all messages
 *   config.log_directory = "/vagrant/logs/blocked";
 *
 *   ZMQSubscriber subscriber(batch_processor, config);
 *
 *   std::thread zmq_thread([&] {
 *       subscriber.run();  // Blocking
 *   });
 *
 *   // ... do work ...
 *
 *   subscriber.stop();
 *   zmq_thread.join();
 * @endcode
 */
class ZMQSubscriber {
public:
    //==========================================================================
    // CONFIGURATION
    //==========================================================================

    /**
     * @brief Configuration for ZMQ subscriber
     */
    struct Config {
        std::string endpoint;           ///< ZMQ endpoint (e.g., "tcp://localhost:5572")
        /// [RUTA-CONFIG-D356] JSON con el que arrancó el firewall (-c o defecto): de él saca el SeedClient la semilla
        /// del CryptoTransport (identity.keys_dir). Antes, una ruta fija en el .cpp.
        std::string ruta_config;
        std::string topic;              ///< Subscription topic ("" = all messages)
        int recv_timeout_ms;            ///< ZMQ_RCVTIMEO (0 = infinite)
        int linger_ms;                  ///< ZMQ_LINGER on close
        int reconnect_interval_ms;      ///< Base reconnection interval
        int max_reconnect_interval_ms;  ///< Max exponential backoff interval
        bool enable_reconnect;          ///< Auto-reconnect on connection loss
        int high_water_mark;            ///< ZMQ_RCVHWM (BACKLOG-ZMQ-TUNING-001)

        // ✅ AÑADIDO: Logger configuration
        std::string log_directory;      ///< Directory for blocked event logs
        size_t log_queue_size;          ///< Max events in logger queue
        // ✅ Day 23: Transport layer config
        bool compression_enabled;        ///< Enable LZ4 decompression
        bool encryption_enabled;         ///< Enable ChaCha20 decryption
        std::string crypto_token;        ///< Decryption key (hex)
        ::mldefender::firewall::DdosShadowParams ddos_shadow;  ///< [DDOS-SHADOW-D293] política por víctima en sombra
        /// [PROTEGIDOS-MANIFIESTO-D318] lo vigente (ADR-060). null = nada protegido y candado cerrado
        std::shared_ptr<::argus::protegidos::ProtegidosVigentes> protegidos;
        ::mldefender::firewall::DdosMitigacionParams ddos_mitigacion;  ///< [DDOS-MITIGACION-B2-D302] mitigacion real
        std::vector<uint32_t> ddos_escalones_cortos;  ///< [DDOS-MITIGACION-B2-D302] escalones de prueba (aviso periodico)
        bool dry_run = true;  ///< [DDOS-MITIGACION-B2-D302] copia de operation.dry_run (1.a llave); defecto el seguro
        int hmac_key_check_interval_seconds = 60;  ///< [FW-CSV-CLAVE-B2-D316] copia de hmac_key.check_interval_seconds

        /**
         * @brief Default configuration
         */
        Config()
            : endpoint("tcp://localhost:5572")
            , topic("")  // Subscribe to all messages
            , recv_timeout_ms(1000)  // 1 second timeout for graceful shutdown
            , linger_ms(1000)        // Wait 1s for pending sends on close
            , reconnect_interval_ms(1000)      // Start with 1s backoff
            , max_reconnect_interval_ms(30000) // Max 30s backoff
            , enable_reconnect(true)
            , log_directory("/vagrant/logs/blocked")  // ✅ AÑADIDO
            , log_queue_size(10000)                   // ✅ AÑADIDO
            , compression_enabled(false)              // ✅ Day 23
            , encryption_enabled(false)               // ✅ Day 23
            , crypto_token("")                        // ✅ Day 23
        {}
    };

    //==========================================================================
    // METRICS
    //==========================================================================

    /**
     * @brief Runtime statistics (thread-safe via atomics)
     */
    struct Stats {
        std::atomic<uint64_t> messages_received{0};
        std::atomic<uint64_t> detections_processed{0};
        std::atomic<uint64_t> parse_errors{0};
        std::atomic<uint64_t> reconnects{0};
        std::atomic<uint64_t> empty_batches{0};
        std::atomic<uint64_t> invalid_detections{0};

        // Timing
        std::atomic<uint64_t> total_processing_time_us{0};
        std::atomic<uint64_t> last_message_timestamp{0};

        // Connection state
        std::atomic<bool> currently_connected{false};
        std::atomic<uint64_t> connection_established_at{0};
        std::atomic<uint64_t> last_reconnect_attempt{0};

        // ✅ AÑADIDO: Logger statistics
        std::atomic<uint64_t> events_logged{0};
        std::atomic<uint64_t> log_errors{0};
    };

    //==========================================================================
    // LIFECYCLE
    //==========================================================================

    /**
     * @brief Constructor
     *
     * @param processor BatchProcessor to send detections to
     * @param config ZMQ configuration
     * @param etcd_client For HMAC keys and seed
     *
     * @throws zmq::error_t if ZMQ context creation fails
     * @throws std::runtime_error if logger initialization fails
     */
    ZMQSubscriber(BatchProcessor& processor,
                      const Config& config,
                      EtcdClient* etcd_client = nullptr);
    /**
     * @brief Destructor - ensures graceful shutdown
     */
    ~ZMQSubscriber();

    // Non-copyable, non-movable (manages ZMQ resources)
    ZMQSubscriber(const ZMQSubscriber&) = delete;
    ZMQSubscriber& operator=(const ZMQSubscriber&) = delete;
    ZMQSubscriber(ZMQSubscriber&&) = delete;
    ZMQSubscriber& operator=(ZMQSubscriber&&) = delete;

    //==========================================================================
    // CONTROL
    //==========================================================================

    /**
     * @brief Start receiving messages (blocking)
     *
     * This is the main event loop. It will:
     *   1. Connect to the ZMQ endpoint
     *   2. Subscribe to the configured topic
     *   3. Receive messages in a loop until stop() is called
     *   4. Parse NetworkSecurityEvent protobuf messages
     *   5. Forward detections to BatchProcessor
     *   6. Log blocked events to disk
     *   7. Handle reconnection on errors
     *
     * @note This function blocks until stop() is called
     * @note Should be called from a dedicated thread
     *
     * @throws std::runtime_error if called while already running
     */
    void run();

    /**
     * @brief Stop receiving messages (thread-safe)
     *
     * Sets the stop flag, causing run() to exit gracefully after
     * the current recv() completes (or times out).
     *
     * @note Can be called from any thread
     * @note Safe to call multiple times
     */
    void stop();

    /**
     * @brief Check if subscriber is running
     *
     * @return true if run() is executing, false otherwise
     */
    bool is_running() const {
        return running_.load();
    }

    //==========================================================================
    // METRICS
    //==========================================================================

    /**
     * @brief Get current statistics
     *
     * @return Reference to stats (thread-safe via atomics)
     */
    const Stats& get_stats() const {
        return stats_;
    }

    /**
     * @brief Get configuration
     */
    const Config& get_config() const {
        return config_;
    }

    /**
     * @brief Get logger statistics
     *
     * @return Logger stats (total_logged, total_dropped, queue_size)
     */
    struct LoggerStats {
        uint64_t total_logged;
        uint64_t total_dropped;
        size_t queue_size;
    };

    LoggerStats get_logger_stats() const {
        if (logger_) {
            return {
                logger_->total_logged(),
                logger_->total_dropped(),
                logger_->queue_size()
            };
        }
        return {0, 0, 0};
    }

private:
    //==========================================================================
    // INTERNAL METHODS
    //==========================================================================

    /**
     * @brief Connect/reconnect to ZMQ endpoint
     *
     * @throws zmq::error_t on connection failure
     */
    void connect();

    /**
     * @brief Main receive loop
     *
     * Called by run() after successful connection.
     * Continues until running_ becomes false.
     */
    void receive_loop();

    /**
     * @brief Handle a single received message
     *
     * @param msg_data Raw message bytes
     * @param msg_size Size of message in bytes
     *
     * Parses NetworkSecurityEvent and forwards to processor.
     * Catches and logs parse errors without crashing.
     */
    void handle_message(const void* msg_data, size_t msg_size);

    /// [PARADA-ORDENADA-D364] resumen del periodo en curso; pone sus contadores a cero
    void escribir_resumen_ddos(std::chrono::steady_clock::time_point ahora);

    /**
     * @brief Handle reconnection with exponential backoff
     *
     * Increments reconnect counter and sleeps for backoff interval.
     * Backoff doubles each time up to max_reconnect_interval_ms.
     */
    void handle_reconnect();

    /**
     * @brief Reset reconnection backoff to initial interval
     *
     * Called after successful connection.
     */
    void reset_reconnect_backoff();

    // ✅ Day 23: Crypto helper methods
    std::vector<uint8_t> decrypt_chacha20_poly1305(
        const std::vector<uint8_t>& encrypted_data,
        const std::string& key_hex
    );

    std::vector<uint8_t> decompress_lz4(
        const std::vector<uint8_t>& compressed_data
    );

    //==========================================================================
    // MEMBER VARIABLES
    //==========================================================================

    BatchProcessor& processor_;          ///< Target for detections
    Config config_;                      ///< Configuration
    // ADR-013 PHASE 2 — DAY 98: CryptoTransport (sustituye crypto_token hex)
    std::unique_ptr<ml_defender::SeedClient>           seed_client_;
    std::unique_ptr<crypto_transport::CryptoTransport> rx_;
    mutable Stats stats_;                ///< Runtime statistics
    ::mldefender::firewall::DdosShadowPolicy ddos_shadow_{config_.ddos_shadow};  ///< [DDOS-SHADOW-D293]
    // [DDOS-SHADOW-OBS-D293] observabilidad de la sombra (solo hilo receptor)
    uint64_t sombra_eventos_ = 0;
    uint64_t sombra_flujo_ = 0;  // [DDOS-SHADOW-RELOJ-D293]
    uint64_t sombra_drop_ = 0;
    uint64_t sombra_allow_ = 0;
    uint64_t sombra_otro_ = 0;
    int64_t sombra_ts_min_ = 0;
    int64_t sombra_ts_max_ = 0;
    bool sombra_primer_drop_ = false;
    uint64_t prot_alertas_[5] = {};  // [PROTEGIDOS-D300] ALERTA_PROTEGIDO acumuladas por CategoriaProtegida (+infra D318)
    uint64_t prot_detalle_ = 0;      // [PROTEGIDOS-D300] lineas de detalle del periodo (tope anomalias_detalle_max)
    uint64_t aisl_drop_ = 0;          // [SOMBRA-AISLADO-D311] DROP de los AISLADO cerrados en el periodo
    uint64_t aisl_victimas_ = 0;      // [SOMBRA-AISLADO-D311] registros AISLADO cerrados en el periodo
    uint64_t aisl_detalle_ = 0;       // [SOMBRA-AISLADO-D311] lineas de detalle del periodo (tope anomalias_detalle_max)
    uint64_t aisl_omitidos_ = 0;      // [SOMBRA-AISLADO-D311] registros sin linea de detalle en el periodo
    ::mldefender::firewall::DdosMitigacion ddos_mitigacion_{config_.ddos_mitigacion};  ///< [DDOS-MITIGACION-B2-D302]
    // [DDOS-MITIGACION-B2-D302] contadores del periodo de resumen y acumulados (solo hilo receptor)
    uint64_t mit_bloquear_ = 0;
    uint64_t mit_renovar_ = 0;
    uint64_t mit_esperar_ = 0;
    uint64_t mit_protegido_ = 0;
    uint64_t mit_invalida_ = 0;
    uint64_t mit_candado_ = 0;  // [PROTEGIDOS-MANIFIESTO-D318] DROP no mitigados por el candado (D6) en el periodo
    uint64_t mit_bloquear_total_ = 0;
    uint64_t mit_renovar_total_ = 0;
    // [TIMEBASE-D295] validacion de time_context y retraso sniffer->firewall (contrato temporal v1).
    // Todo evento anomalo queda FUERA de las ventanas: puede ser un fallo nuestro, un productor sin contrato o un
    // componente comprometido; se registra para estudiarlo, nunca se castiga a la IP del paquete.
    static constexpr int kTbCausas = 10;  // [TIMEBASE-D296] +mld_sin_sello, +mld_orden
    static constexpr const char* kTbCausaNombre[kTbCausas] = {
        "sin_time_context", "version", "mono_cero", "boot_id", "futuro",
        "retraso_otro_boot", "retraso_negativo", "retraso_absurdo", "mld_sin_sello", "mld_orden"};
    std::string tb_boot_id_propio_;
    uint64_t tb_anom_[kTbCausas] = {};
    uint64_t tb_detalle_[kTbCausas] = {};
    uint64_t tb_lag_n_ = 0;
    double tb_lag_suma_ms_ = 0.0;
    double tb_lag_max_ms_ = 0.0;
    // [TIMEBASE-D296] D17: retraso partido en tramos (mismo nodo y boot_id, CLOCK_MONOTONIC):
    // 0 sniffer->mld (red + espera hasta el recv), 1 mld interno (descifrado+parseo+inferencia),
    // 2 mld->fw (serializacion+cifrado+red+descifrado en el firewall). n = tb_lag_n_.
    static constexpr int kTbTramos = 3;
    static constexpr const char* kTbTramoNombre[kTbTramos] = {"sniffer_mld", "mld_interno", "mld_fw"};
    double tb_tramo_suma_ms_[kTbTramos] = {};
    double tb_tramo_max_ms_[kTbTramos] = {};
    // [TIMEBASE-SEQ-D297] D15 A1 / D17: duplicados, huecos y desorden por productor (contadores acumulados)
    ::mldefender::firewall::SeqTracker tb_secuencia_{static_cast<uint64_t>(config_.ddos_shadow.seq_ventana)};
    uint64_t tb_seq_detalle_ = 0;  // [TIMEBASE-SEQ-DET-D297] detalles [TIMEBASE-SEQ] en el periodo

    void tb_detallar(int causa, const ::protobuf::NetworkSecurityEvent& ev, const std::string& valor) {
        ++tb_anom_[causa];
        if (tb_detalle_[causa] >= static_cast<uint64_t>(config_.ddos_shadow.anomalias_detalle_max)) return;
        ++tb_detalle_[causa];
        const auto& nf = ev.network_features();
        std::cerr << "[TIMEBASE-ANOMALIA] causa=" << kTbCausaNombre[causa] << " event_id=" << ev.event_id()
                  << " nodo=" << ev.originating_node_id() << " kind=" << static_cast<int>(ev.event_kind())
                  << " src=" << nf.source_ip() << " dst=" << nf.destination_ip()
                  << (valor.empty() ? "" : " ") << valor << std::endl;
    }

    // Devuelve true si el evento puede entrar en las ventanas; mide el retraso de los validos.
    bool tb_validar_time_context(const ::protobuf::NetworkSecurityEvent& ev) {
        namespace tl = ::mldefender::firewall::timebase_lite;
        if (tb_boot_id_propio_.empty()) tb_boot_id_propio_ = tl::read_boot_id();
        const uint64_t ahora = tl::mono_now_ns();
        if (!ev.has_time_context()) {
            tb_detallar(0, ev, "");
            return false;
        }
        const auto& tc = ev.time_context();
        // [TIMEBASE-SEQ-D297] la secuencia se registra ANTES de las demas causas: un evento rechazado por otra
        // causa no debe aparecer como hueco. Clave = (nodo, boot_id, arranque del productor), como dice el proto.
        {  // [TIMEBASE-SEQ-DET-D297] desorden/dup/viejo detallados (tope anomalias_detalle_max por periodo)
            const auto obs = tb_secuencia_.observe(ev.originating_node_id() + "|" + tc.boot_id() + "|" +
                                                       std::to_string(tc.producer_start_mono_ns()),
                                                   tc.producer_seq(), tc.mono_ns(),
                                                   static_cast<uint32_t>(ev.event_kind()));
            using R = ::mldefender::firewall::SeqResultado;
            if ((obs.r == R::kDesorden || obs.r == R::kDup || obs.r == R::kViejo) &&
                tb_seq_detalle_ < static_cast<uint64_t>(config_.ddos_shadow.anomalias_detalle_max)) {
                ++tb_seq_detalle_;
                std::cerr << "[TIMEBASE-SEQ] " << ::mldefender::firewall::seq_resultado_nombre(obs.r)
                          << " seq=" << tc.producer_seq() << " kind=" << static_cast<int>(ev.event_kind())
                          << " mono_ns=" << tc.mono_ns() << " sniffer_send_mono_ns=" << tc.sniffer_send_mono_ns()
                          << " max_previo=" << obs.max_previo << " kind_max=" << obs.etiqueta_max
                          << " mono_max=" << obs.mono_max << " event_id=" << ev.event_id() << std::endl;
            }
        }
        if (tc.time_contract_version() != 1) {
            tb_detallar(1, ev, "version=" + std::to_string(tc.time_contract_version()));
            return false;
        }
        if (tc.mono_ns() == 0) {
            tb_detallar(2, ev, "");
            return false;
        }
        if (tc.boot_id().size() != 36) {
            tb_detallar(3, ev, "boot_id='" + tc.boot_id().substr(0, 40) + "'");
            return false;
        }
        if (tc.boot_id() != tb_boot_id_propio_) {
            tb_detallar(5, ev, "boot_id_evento=" + tc.boot_id() + " boot_id_firewall=" + tb_boot_id_propio_);
            return false;
        }
        if (tc.mono_ns() > ahora) {
            tb_detallar(4, ev, "mono_ns=" + std::to_string(tc.mono_ns()) + " ahora=" + std::to_string(ahora));
            return false;
        }
        const uint64_t enviado = tc.sniffer_send_mono_ns();
        if (enviado > ahora) {
            tb_detallar(6, ev, "sniffer_send_mono_ns=" + std::to_string(enviado) + " ahora=" + std::to_string(ahora));
            return false;
        }
        // [TIMEBASE-D296] D17: sellos del ml-detector; ausentes o desordenados -> fuera de las ventanas
        const uint64_t m_rx = tc.mld_recv_mono_ns();
        const uint64_t m_tx = tc.mld_send_mono_ns();
        if (m_rx == 0 || m_tx == 0) {
            tb_detallar(8, ev, "mld_recv_mono_ns=" + std::to_string(m_rx) + " mld_send_mono_ns=" + std::to_string(m_tx));
            return false;
        }
        if ((enviado != 0 && enviado > m_rx) || m_rx > m_tx || m_tx > ahora) {
            tb_detallar(9, ev, "sniffer_send_mono_ns=" + std::to_string(enviado) + " mld_recv_mono_ns=" +
                                   std::to_string(m_rx) + " mld_send_mono_ns=" + std::to_string(m_tx) +
                                   " ahora=" + std::to_string(ahora));
            return false;
        }
        if (enviado != 0) {
            const double ms = static_cast<double>(ahora - enviado) / 1e6;
            if (ms > static_cast<double>(config_.ddos_shadow.lag_max_valid_s) * 1000.0) {
                tb_detallar(7, ev, "retraso_ms=" + std::to_string(ms));
                return false;
            }
            ++tb_lag_n_;
            tb_lag_suma_ms_ += ms;
            if (ms > tb_lag_max_ms_) tb_lag_max_ms_ = ms;
            const double tr[kTbTramos] = {static_cast<double>(m_rx - enviado) / 1e6,  // [TIMEBASE-D296]
                                          static_cast<double>(m_tx - m_rx) / 1e6,
                                          static_cast<double>(ahora - m_tx) / 1e6};
            for (int t = 0; t < kTbTramos; ++t) {
                tb_tramo_suma_ms_[t] += tr[t];
                if (tr[t] > tb_tramo_max_ms_[t]) tb_tramo_max_ms_[t] = tr[t];
            }
        }
        return true;
    }
    std::chrono::steady_clock::time_point sombra_ultimo_resumen_{std::chrono::steady_clock::now()};

    std::unique_ptr<zmq::context_t> context_;  ///< ZMQ context
    std::unique_ptr<zmq::socket_t> socket_;    ///< ZMQ SUB socket

    std::atomic<bool> running_;          ///< Event loop control flag
    int current_reconnect_interval_ms_;  ///< Current backoff interval

    // ✅ AÑADIDO: Logger for blocked events
    std::unique_ptr<FirewallLogger> logger_;
    // ✅ Day 59: HMAC integration
    EtcdClient* etcd_client_;  ///< etcd client for HMAC key retrieval (not owned)
    std::unique_ptr<ClaveCsv> clave_csv_;  ///< [FW-CSV-CLAVE-B2-D316] clave del CSV, pedida cada intervalo
};

} // namespace firewall
} // namespace mldefender

#endif // FIREWALL_ZMQ_SUBSCRIBER_HPP