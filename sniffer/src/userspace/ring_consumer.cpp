// sniffer/src/userspace/ring_consumer.cpp
#include <sstream>
#include "compression_handler.hpp"
#include <crypto_transport/contexts.hpp>
#include "ring_consumer.hpp"
#include "arranque_error.hpp"  // [ARRANQUE-ERROR-D362]
#include "fast_detector.hpp"
#include "ddos_contract_v2.hpp"  // [DDOS-V2-D286]
#include <reason_codes.hpp>
// ADR-013 PHASE 2 — DAY 98
#include <lz4.h>
#include <cstring>
#include "feature_logger.hpp"
#include "flow/sharded_flow_manager.hpp"
#include "flow_start.hpp"  // [FLOW-START-D369]
#include "flow/community_id.hpp"
#include "flow/community_id_log.hpp"
#include <iostream>
#include <cstring>
#include <arpa/inet.h>
#include "ip_format.hpp"
#include <google/protobuf/timestamp.pb.h>
#include <chrono>
#include <iomanip>

extern FeatureLogger::VerbosityLevel g_verbosity;

// Thread-local FastDetector instance (Layer 1 detection)

// DAY 77: NaN sentinel — fuerza serializacion sin contaminar distribuciones reales
// NaN es non-default en proto3 -> submensaje presente en wire
// NaN != ninguna metrica real -> modelo ML no lo interpreta como senal valida
// Reemplaza 0.5f (DAY 76) que podia coincidir con trafico real (tcp_udp_ratio~0.5)
static void init_embedded_sentinels(protobuf::NetworkFeatures* net) {
    // DAY 78: sentinel en ml_defender_features.hpp
    auto* ddos = net->mutable_ddos_embedded();
    ddos->set_syn_ack_ratio(MISSING_FEATURE_SENTINEL);
    ddos->set_packet_size_entropy(MISSING_FEATURE_SENTINEL);
    ddos->set_flow_completion_rate(MISSING_FEATURE_SENTINEL);
    // [DDOS-V2-D286] centinelas del contrato v2
    ddos->set_mean_packet_size(MISSING_FEATURE_SENTINEL);
    ddos->set_reflection_signature(MISSING_FEATURE_SENTINEL);
    ddos->set_flow_packet_count(MISSING_FEATURE_SENTINEL);
    ddos->set_victim_rate_ratio(MISSING_FEATURE_SENTINEL);
    ddos->set_victim_pps(MISSING_FEATURE_SENTINEL);
    auto* ransom = net->mutable_ransomware_embedded();
    ransom->set_io_intensity(MISSING_FEATURE_SENTINEL);
    ransom->set_entropy(MISSING_FEATURE_SENTINEL);
    ransom->set_resource_usage(MISSING_FEATURE_SENTINEL);
    ransom->set_network_activity(MISSING_FEATURE_SENTINEL);
    ransom->set_file_operations(MISSING_FEATURE_SENTINEL);
    ransom->set_process_anomaly(MISSING_FEATURE_SENTINEL);
    ransom->set_temporal_pattern(MISSING_FEATURE_SENTINEL);
    ransom->set_access_frequency(MISSING_FEATURE_SENTINEL);
    ransom->set_data_volume(MISSING_FEATURE_SENTINEL);
    ransom->set_behavior_consistency(MISSING_FEATURE_SENTINEL);
    auto* traffic = net->mutable_traffic_classification();
    traffic->set_packet_rate(MISSING_FEATURE_SENTINEL);
    traffic->set_connection_rate(MISSING_FEATURE_SENTINEL);
    traffic->set_tcp_udp_ratio(MISSING_FEATURE_SENTINEL);
    traffic->set_avg_packet_size(MISSING_FEATURE_SENTINEL);
    traffic->set_port_entropy(MISSING_FEATURE_SENTINEL);
    traffic->set_flow_duration_std(MISSING_FEATURE_SENTINEL);
    traffic->set_src_ip_entropy(MISSING_FEATURE_SENTINEL);
    traffic->set_dst_ip_concentration(MISSING_FEATURE_SENTINEL);
    traffic->set_protocol_variety(MISSING_FEATURE_SENTINEL);
    traffic->set_temporal_consistency(MISSING_FEATURE_SENTINEL);
    auto* internal = net->mutable_internal_anomaly();
    internal->set_internal_connection_rate(MISSING_FEATURE_SENTINEL);
    internal->set_service_port_consistency(MISSING_FEATURE_SENTINEL);
    internal->set_protocol_regularity(MISSING_FEATURE_SENTINEL);
    internal->set_packet_size_consistency(MISSING_FEATURE_SENTINEL);
    internal->set_connection_duration_std(MISSING_FEATURE_SENTINEL);
    internal->set_lateral_movement_score(MISSING_FEATURE_SENTINEL);
    internal->set_service_discovery_patterns(MISSING_FEATURE_SENTINEL);
    internal->set_data_exfiltration_indicators(MISSING_FEATURE_SENTINEL);
    internal->set_temporal_anomaly_score(MISSING_FEATURE_SENTINEL);
    internal->set_access_pattern_entropy(MISSING_FEATURE_SENTINEL);
}

namespace sniffer {
    // ============================================================================
    // Thread-Local Detectors and Extractors (Phase 1, Day 3)
    // ============================================================================
    thread_local FastDetector RingBufferConsumer::fast_detector_;
    thread_local PayloadAnalyzer RingBufferConsumer::payload_analyzer_;

    // ML Defender: Flow tracking (thread-local, per-consumer)

	// ML Defender: Feature extractor (thread-local, stateless)
	thread_local MLDefenderExtractor RingBufferConsumer::ml_extractor_;

    // ============================================================================
    // CONSTRUCTOR
    // ============================================================================

    RingBufferConsumer::RingBufferConsumer(
    const SnifferConfig& config,
    const std::string& ruta_config,
    const FastDetectorConfig& fast_detector_config)
    : config_(config)
    , ruta_config_(ruta_config)
    , fast_detector_config_(fast_detector_config)
    , ring_buf_(nullptr)
        , ring_fd_(-1)
        , active_consumers_(0)
        , running_(false)
        , should_stop_(false)
        , initialized_(false)
        , socket_round_robin_(0)
        , ransomware_enabled_(false) {

        std::cout << "[INFO] RingBufferConsumer constructor called" << std::endl;

        // ⭐ NUEVO - Log Fast Detector config (Day 12)
        if (fast_detector_config_.enabled) {
            std::cout << "[INFO] Fast Detector enabled:" << std::endl;
            std::cout << "       High threat score: " << fast_detector_config_.ransomware.scores.high_threat << std::endl;
            std::cout << "       Suspicious score: " << fast_detector_config_.ransomware.scores.suspicious << std::endl;
            std::cout << "       Alert score: " << fast_detector_config_.ransomware.scores.alert << std::endl;
            std::cout << "       ExtIPs threshold: " << fast_detector_config_.ransomware.activation_thresholds.external_ips_30s << std::endl;
            std::cout << "       SMB diversity threshold: " << fast_detector_config_.ransomware.activation_thresholds.smb_diversity << std::endl;
        } else {
            std::cout << "[INFO] Fast Detector disabled" << std::endl;
        }

        // ✅ DAY 45: Initialize ShardedFlowManager (thread-safe singleton)
        // [FLOW-TABLE-D308] desde la seccion flow_table de sniffer.json (antes, 16 x 10000 y 120 s escritos aqui y una
        // caducidad que nunca se aplicaba)
        auto& flow_manager = sniffer::flow::ShardedFlowManager::instance();
        static std::once_flag init_flag;
        std::call_once(init_flag, [&]() {
            const auto& ft = config_.flow_table;
            flow_manager.initialize(sniffer::flow::ShardedFlowManager::Config{
                .shard_count = static_cast<size_t>(ft.shards),
                .max_flows_per_shard = static_cast<size_t>(ft.max_flows_per_shard),
                .idle_timeout_ns = ft.idle_timeout_s * 1'000'000'000ULL,
                .active_timeout_ns = ft.active_timeout_s * 1'000'000'000ULL
            });
            std::cout << "[INFO] ✅ ShardedFlowManager initialized (" << ft.shards << " shards, "
                      << ft.max_flows_per_shard << " flows/shard, idle " << ft.idle_timeout_s << " s, active "
                      << ft.active_timeout_s << " s" << (ft.active_timeout_s == 0 ? " = sin tope" : "") << ")"
                      << std::endl;
        });
    }

RingBufferConsumer::~RingBufferConsumer() {
    if (running_) {
        stop();
    }
    cleanup_resources();
}

bool RingBufferConsumer::initialize(int ring_fd, std::shared_ptr<ThreadManager> thread_manager) {
    if (initialized_) {
        std::cout << "[WARNING] RingBufferConsumer already initialized" << std::endl;
        return true;
    }

    if (ring_fd < 0) {
        std::cerr << "[ERROR] Invalid ring buffer file descriptor: " << ring_fd << std::endl;
        return false;
    }

    if (!thread_manager) {
        std::cerr << "[ERROR] ThreadManager is required for enhanced RingBufferConsumer" << std::endl;
        return false;
    }

    ring_fd_ = ring_fd;
    thread_manager_ = thread_manager;

    // Initialize ring buffer
    ring_buf_ = ring_buffer__new(ring_fd_, handle_event, this, nullptr);
    if (!ring_buf_) {
        std::cerr << "[ERROR] Failed to create ring buffer consumer" << std::endl;
        return false;
    }

    // [ARRANQUE-ERROR-D362] primero las claves: sin ellas no se cifra y nunca se envía en claro. Cada uno dice su
    // [CONFIG-ERROR] (antes, sin claves salía "Failed to initialize ZeroMQ")
    if (!initialize_crypto()) return false;
    if (!initialize_zmq()) return false;

    // Initialize buffers
    if (!initialize_buffers()) {
        std::cerr << "[ERROR] Failed to initialize buffers" << std::endl;
        return false;
    }

    // Initialize ransomware detection
    if (!initialize_ransomware_detection()) {  // [HEADS-SNIFFER-D305]
        std::cerr << "[WARNING] procesador ransomware NO inicializado: 8 rasgos de traffic/internal iran a centinela y "
                     "no habra ventanas de ransomware aunque el fast-path este encendido" << std::endl;
    }

    // Initialize batching
    current_batch_ = std::make_unique<EventBatch>(get_optimal_batch_size());

    initialized_ = true;
    std::cout << "[INFO] Enhanced RingBufferConsumer initialized successfully" << std::endl;
    std::cout << "  - Ring buffer FD: " << ring_fd_ << std::endl;
    std::cout << "  - ZMQ sockets: " << zmq_sockets_.size() << std::endl;
    std::cout << "  - Optimal batch size: " << get_optimal_batch_size() << std::endl;

    return true;
}

bool RingBufferConsumer::start() {
    if (!initialized_) {
        std::cerr << "[ERROR] Cannot start - not initialized. Call initialize() first" << std::endl;
        return false;
    }

    if (running_) {
        std::cout << "[INFO] Enhanced RingBufferConsumer already running" << std::endl;
        return true;
    }

    should_stop_ = false;
    running_ = true;
    active_consumers_ = 0;

    // [TIMEBASE-D295] Primera lectura SINCRONA antes de lanzar hilos: sin ella los primeros eventos
    // saldrian con ancla 0 (epoch en 1970). El log muestra los parametros que llegaron al consumidor
    // (cadena sniffer.json -> ConfigManager -> g_config -> main.cpp -> aqui).
    {
        namespace tb = ::argus::timebase;
        tb::TimebaseParams p = config_.timebase;
        if (!tb::params_ok(p)) {
            // No deberia pasar: ConfigManager ya los ha validado. Es un error nuestro, no del JSON [CONFIG-REGISTRO-D359]
            std::cerr << "[TIMEBASE] ERROR: parametros invalidos al llegar al consumidor: se usan los defectos" << std::endl;
            p = tb::TimebaseParams{};
        }
        tb_state_ = tb::TimebaseState(p);
        const auto r0 = tb::read_clocks();
        tb_state_.update(r0);
        tb_anchor_ns_.store(tb_state_.anchor_ns(), std::memory_order_relaxed);
        tb_clock_state_.store(static_cast<uint8_t>(tb::ClockState::Ok), std::memory_order_relaxed);
        tb_start_mono_ns_ = r0.mono_ns;
        tb_boot_id_ = tb::read_boot_id();
        std::cout << "[TIMEBASE] contrato v" << tb::kContractVersion << " activos: anchor_period_s=" << p.anchor_period_s
                  << " step_threshold_s=" << p.step_threshold_s << " slew_window_s=" << p.slew_window_s
                  << " slew_ppm_threshold=" << p.slew_ppm_threshold << " stepped_recent_s=" << p.stepped_recent_s
                  << " boot_id=" << tb_boot_id_ << " ancla_ns=" << tb_state_.anchor_ns() << std::endl;
        if (tb_boot_id_.size() != 36) {
            std::cerr << "[TIMEBASE] AVISO: boot_id no legible; el orden entre arranques no esta garantizado" << std::endl;
        }
    }

    // Start ring buffer consumer threads
    int consumer_count = config_.threading.ring_consumer_threads;
    consumer_threads_.reserve(consumer_count +
                             config_.threading.feature_processor_threads +
                             config_.threading.zmq_sender_threads +
                             2);  // +1 stats, +1 reloj [TIMEBASE-D295]

    for (int i = 0; i < consumer_count; ++i) {
        consumer_threads_.emplace_back(&RingBufferConsumer::ring_consumer_loop, this, i);
        active_consumers_++;
    }

    // Start feature processor threads
    for (int i = 0; i < config_.threading.feature_processor_threads; ++i) {
        consumer_threads_.emplace_back(&RingBufferConsumer::feature_processor_loop, this);
    }

    // Start ZMQ sender threads
    for (int i = 0; i < config_.threading.zmq_sender_threads; ++i) {
        consumer_threads_.emplace_back(&RingBufferConsumer::zmq_sender_loop, this);
    }

    // [HEADS-SNIFFER-D305] el procesador arranca siempre (recogida de rasgos); su hilo de emision de ventanas, solo con fast-path
    if (ransomware_enabled_) {
        ransomware_processor_->start();
        if (fast_detector_config_.enabled) {
            consumer_threads_.emplace_back(&RingBufferConsumer::ransomware_processor_loop, this);
            std::cout << "[INFO] + 1 hilo de emision de ventanas de ransomware (cada "
                      << fast_detector_config_.ransomware.window_interval_seconds << " s)" << std::endl;
        }
    }

    // [TIMEBASE-D295] hilo del reloj (ancla, CLOCK_STEP, CLOCK_SLEW)
    consumer_threads_.emplace_back(&RingBufferConsumer::timebase_loop, this);

    // [FLOW-TABLE-D308] hilo de la tabla de flujos (limpieza por inactividad y linea [FLOW-TABLE])
    consumer_threads_.emplace_back(&RingBufferConsumer::flow_table_loop, this);

    // Start statistics display thread
    consumer_threads_.emplace_back(&RingBufferConsumer::stats_display_loop, this);

    stats_.start_time = std::chrono::steady_clock::now();

    std::cout << "[INFO] Enhanced RingBufferConsumer started with " << consumer_count
              << " ring consumer threads" << std::endl;
    std::cout << "[INFO] + " << config_.threading.feature_processor_threads
              << " feature processor threads" << std::endl;
    std::cout << "[INFO] + " << config_.threading.zmq_sender_threads
              << " ZMQ sender threads" << std::endl;
    std::cout << "[INFO] + 1 statistics display thread" << std::endl;
    std::cout << "[INFO] Multi-threaded protobuf pipeline active" << std::endl;
    log_heads_state("arranque");  // [HEADS-SNIFFER-D305]

    return true;
}

    void RingBufferConsumer::stop() {
    if (!running_) {
        return;
    }

    std::cout << "[INFO] Stopping Enhanced RingBufferConsumer..." << std::endl;
    should_stop_ = true;
    { std::lock_guard<std::mutex> lk(parada_mtx_); }  // [PARADA-INMEDIATA-D300] sin despertar perdido
    parada_cv_.notify_all();

    // ORDEN CORRECTO DE PARADA:

    // 1️⃣ [HEADS-SNIFFER-D305] el procesador de ransomware ya NO se libera aqui: lo usan los hilos que aun no se han unido
    // (DEBT-SNIFFER-RANSOMWARE-STOP-RACE-001). Se libera tras shutdown_consumers().

    // 2️⃣ Notificar a todos los threads que deben parar
    processing_queue_cv_.notify_all();
    send_queue_cv_.notify_all();

    // 3️⃣ Flush batch pendiente (asegurar que no perdemos datos)
    flush_current_batch();

    // 4️⃣ Parar consumer threads (ya no recibirán eventos)
    shutdown_consumers();

    // 4b [HEADS-SNIFFER-D305] con todos los hilos unidos: ventana pendiente, cola de envio y despues liberar el procesador
    emitir_ventana_ransomware_pendiente();
    vaciar_cola_envio();
    shutdown_ransomware_detection();

    // 5️⃣ Parar ZMQ AL FINAL (flush final de colas)
    shutdown_zmq();

    running_ = false;
    active_consumers_ = 0;

    // 6️⃣ Stats finales (incluye ransomware)
    print_stats();

    std::cout << "[INFO] Enhanced RingBufferConsumer stopped" << std::endl;
}

// [ARRANQUE-ERROR-D362] ADR-013 PHASE 2 — DAY 98: CryptoTransport via SeedClient. Las claves las crea Jenkins y las guarda
// en Vault; sin ellas, el sniffer no arranca (decisión de Alonso DAY362: enviar en claro es un error).
namespace {
void sin_claves(const std::string& ruta_config, const char* detalle) {
    std::string msg = "sin las claves de cifrado del componente no se cifra, y el sniffer nunca envía en claro: "
                      "regenera su semilla en Vault (la crea y la guarda Jenkins) y vuelve a arrancarlo. Detalle: ";
    msg += detalle;
    ::sniffer::arranque::no_arranca("identity", ruta_config, "-c", "sin_claves", "CFG_SIN_CLAVES", msg);
}
}  // namespace

// Lo llama main antes que nada que use la semilla (el cliente etcd también la usa y, sin ella, lanzaba antes de llegar aquí).
bool RingBufferConsumer::comprobar_claves(const std::string& ruta_config) {
    try {
        ml_defender::SeedClient sc(ruta_config);
        sc.load();
        return true;
    } catch (const std::exception& e) {
        sin_claves(ruta_config, e.what());
        return false;
    }
}

bool RingBufferConsumer::initialize_crypto() {
    try {
        seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_config_);  // [RUTA-CONFIG-D357]
        seed_client_->load();
        tx_ = std::make_unique<crypto_transport::CryptoTransport>(
            *seed_client_, ml_defender::crypto::CTX_SNIFFER_TO_ML);
        std::cout << "[INFO] ✅ CryptoTransport inicializado (HKDF-SHA256 + ChaCha20-Poly1305)" << std::endl;
        return true;
    } catch (const std::exception& e) {
        sin_claves(ruta_config_, e.what());
        return false;
    }
}

// [ARRANQUE-ERROR-D362] un bind que falla (puerto ocupado, IP que no es de esta máquina) es un error de configuración
// del despliegue: no se reintenta, se dice y el sniffer no arranca. Los reintentos por la red física van en
// DEBT-ZMQ-REINTENTO-COMUN-001.
bool RingBufferConsumer::initialize_zmq() {
    std::string endpoint = "tcp://";
    endpoint += config_.network.output_socket.address;
    endpoint += ':';
    endpoint += std::to_string(config_.network.output_socket.port);
    try {
        // Create ZeroMQ context with optimal IO threads
        int io_threads = config_.zmq.io_thread_pools;
        zmq_context_ = std::make_unique<zmq::context_t>(io_threads);

        // Create socket pool
        int socket_count = config_.zmq.socket_pools.push_sockets;
        zmq_sockets_.reserve(socket_count);

        for (int i = 0; i < socket_count; ++i) {
            auto socket = std::make_unique<zmq::socket_t>(*zmq_context_, ZMQ_PUSH);

            // Configure socket with enhanced settings
            socket->set(zmq::sockopt::sndhwm, static_cast<int>(config_.zmq.connection_settings.sndhwm));
            socket->set(zmq::sockopt::linger, static_cast<int>(config_.zmq.connection_settings.linger_ms));
            socket->set(zmq::sockopt::sndbuf, static_cast<int>(config_.zmq.connection_settings.sndbuf));
            socket->set(zmq::sockopt::tcp_keepalive, static_cast<int>(config_.zmq.connection_settings.tcp_keepalive));

            // Bind socket
            if (config_.network.output_socket.mode == "bind") {
                socket->bind(endpoint);
            } else {
                socket->connect(endpoint);
            }

            zmq_sockets_.push_back(std::move(socket));
            socket_mutexes_.push_back(std::make_unique<std::mutex>());
        }

        std::cout << "[INFO] ZeroMQ initialized with " << socket_count
                  << " sockets to " << endpoint << std::endl;
        return true;

    } catch (const zmq::error_t& e) {
        std::string msg = config_.network.output_socket.mode;
        msg += " a ";
        msg += endpoint;
        msg += " falla: ";
        msg += e.what();
        msg += " (errno ";
        msg += std::to_string(e.num());
        msg += "); es configuración del despliegue: revisa la salida ZeroMQ en el fichero de valores";
        ::sniffer::arranque::no_arranca("network.output_socket", endpoint, "json", config_.network.output_socket.mode,
                                        "CFG_ZMQ_SALIDA", msg);
        return false;
    }
}

bool RingBufferConsumer::initialize_buffers() {
    int thread_count = config_.threading.ring_consumer_threads;

    // Pre-allocate IP buffers for each consumer thread
    ip_buffers_src_.resize(thread_count);
    ip_buffers_dst_.resize(thread_count);

    std::cout << "[INFO] Initialized " << thread_count << " buffer sets for consumer threads" << std::endl;
    return true;
}

void RingBufferConsumer::ring_consumer_loop(int consumer_id) {
    std::cout << "[INFO] Ring consumer " << consumer_id << " started" << std::endl;

    while (!should_stop_) {
        // Poll ring buffer with configurable timeout
        auto timeout_ms = std::chrono::duration_cast<std::chrono::milliseconds>(
            get_processing_timeout()).count();

        int err = ring_buffer__poll(ring_buf_, static_cast<int>(timeout_ms));
        stats_.ring_buffer_polls++;

        if (err < 0) {
            if (err != -EINTR) {
                handle_ring_buffer_error(err);
                break;
            }
        } else if (err == 0) {
            stats_.ring_buffer_timeouts++;
        }
    }

    active_consumers_--;
    std::cout << "[INFO] Ring consumer " << consumer_id << " stopped" << std::endl;
}

void RingBufferConsumer::feature_processor_loop() {
    std::cout << "[INFO] Feature processor thread started" << std::endl;
    while (!should_stop_) {
        QueuedEvent event;  // [DDOS-SNAP-D290]

        {
            std::unique_lock<std::mutex> lock(processing_queue_mutex_);
            processing_queue_cv_.wait_for(lock, get_processing_timeout(), [this] {
                return !processing_queue_.empty() || should_stop_;
            });

            if (processing_queue_.empty()) {
                continue;
            }

            event = processing_queue_.front();
            processing_queue_.pop();
        }

        process_event_features(event);
    }
    std::cout << "[INFO] Feature processor thread stopped" << std::endl;
}

void RingBufferConsumer::zmq_sender_loop() {
    std::cout << "[INFO] ZMQ sender thread started" << std::endl;
    // [ZMQ-DROP-D285] resumen periodico de descartes, siempre visible (sin verbose)
    constexpr auto kDropReportInterval = std::chrono::seconds(10);
    auto drop_last_report = std::chrono::steady_clock::now();
    uint64_t drop_last_total = stats_.zmq_send_failures.load();
    while (!should_stop_) {
        {  // [ZMQ-DROP-D285]
            const auto now = std::chrono::steady_clock::now();
            if (now - drop_last_report >= kDropReportInterval) {
                const uint64_t total = stats_.zmq_send_failures.load();
                if (total > drop_last_total) {
                    std::cerr << "[ZMQ-DROP] descartados=" << (total - drop_last_total)
                              << " en los últimos "
                              << std::chrono::duration_cast<std::chrono::seconds>(now - drop_last_report).count()
                              << " s (total=" << total << ")" << std::endl;
                }
                drop_last_total = total;
                drop_last_report = now;
            }
        }
        std::vector<uint8_t> data;

        {
            std::unique_lock<std::mutex> lock(send_queue_mutex_);
            send_queue_cv_.wait_for(lock, get_processing_timeout(), [this] {
                return !send_queue_.empty() || should_stop_;
            });

            if (send_queue_.empty()) {
                continue;
            }

            data = std::move(send_queue_.front());
            send_queue_.pop();
        }

        send_protobuf_message(data);
    }
    std::cout << "[INFO] ZMQ sender thread stopped" << std::endl;
}

// [TIMEBASE-D295] Hilo del reloj: cada anchor_period_s relee REALTIME, MONOTONIC y MONOTONIC_RAW;
// publica el ancla y el estado (atomicos) y avisa de [CLOCK-STEP] y [CLOCK-SLEW]. Duerme en trozos
// de 100 ms para que la parada no espere un periodo entero.
void RingBufferConsumer::timebase_loop() {
    namespace tb = ::argus::timebase;
    using clk = std::chrono::steady_clock;
    const auto periodo = std::chrono::duration_cast<clk::duration>(
        std::chrono::duration<double>(tb_state_.params().anchor_period_s));
    const double umbral_ppm = tb_state_.params().slew_ppm_threshold;
    uint64_t saltos = 0;
    auto proximo = clk::now() + periodo;
    while (!should_stop_) {
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
        const auto ahora = clk::now();
        if (ahora < proximo) continue;
        proximo += periodo;
        if (proximo < ahora) proximo = ahora + periodo;
        const auto r = tb::read_clocks();
        const auto ev = tb_state_.update(r);
        tb_anchor_ns_.store(tb_state_.anchor_ns(), std::memory_order_relaxed);
        tb_clock_state_.store(static_cast<uint8_t>(tb_state_.state_at(r.mono_ns)), std::memory_order_relaxed);
        if (ev.stepped) {
            ++saltos;
            std::cerr << "[CLOCK-STEP] el reloj de pared salto " << ev.step_delta_s
                      << " s (REALTIME-MONOTONIC); ancla nueva; saltos desde el arranque=" << saltos << std::endl;
        }
        if (ev.slew_measured && tb_state_.slewing()) {
            std::cerr << "[CLOCK-SLEW] " << (ev.slewing_changed ? "INICIO" : "sigue") << " ppm=" << ev.slew_ppm
                      << " (umbral " << umbral_ppm << "): las duraciones en MONOTONIC no son fiables" << std::endl;
        } else if (ev.slew_measured && ev.slewing_changed) {
            std::cerr << "[CLOCK-SLEW] FIN ppm=" << ev.slew_ppm << std::endl;
        }
    }
}

// [FLOW-TABLE-D308] Hilo de la tabla de flujos: cada cleanup_interval_ms borra los flujos inactivos mas de
// idle_timeout_s (desde la cola de la LRU de cada shard) y cada log_interval_s escribe la linea [FLOW-TABLE] con los
// contadores del intervalo. Duerme en trozos de 100 ms para que la parada no espere un periodo entero, como
// timebase_loop. La hora es steady_clock (CLOCK_MONOTONIC), la misma base que las marcas de los paquetes
// (bpf_ktime_get_ns); si no lo fuera, marcas_futuras deja de ser 0.
void RingBufferConsumer::flow_table_loop() {
    using clk = std::chrono::steady_clock;
    const auto& ft = config_.flow_table;
    const auto paso_limpieza = std::chrono::milliseconds(ft.cleanup_interval_ms);
    const auto paso_log = std::chrono::seconds(ft.log_interval_s);
    const uint64_t capacidad = ft.shards * ft.max_flows_per_shard;
    auto& mgr = sniffer::flow::ShardedFlowManager::instance();
    auto proxima_limpieza = clk::now() + paso_limpieza;
    auto proximo_log = clk::now() + paso_log;
    while (!should_stop_) {
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
        const auto ahora = clk::now();
        if (ahora >= proxima_limpieza) {
            mgr.cleanup_expired_flows(mgr.now_ns());
            proxima_limpieza += paso_limpieza;
            if (proxima_limpieza < ahora) proxima_limpieza = ahora + paso_limpieza;
        }
        if (ahora >= proximo_log) {
            const auto c = mgr.take_counters();
            std::cout << "[FLOW-TABLE] vivos=" << c.vivos << " capacidad=" << capacidad << " caducados=" << c.caducados
                      << " cortes_tope=" << c.cortes_tope << " desalojos_lru=" << c.desalojos_lru
                      << " marcas_futuras=" << c.marcas_futuras << " max_lock_us=" << c.max_lock_us
                      << " (ultimos " << ft.log_interval_s << " s)" << std::endl;
            proximo_log += paso_log;
            if (proximo_log < ahora) proximo_log = ahora + paso_log;
        }
    }
}

void RingBufferConsumer::stats_display_loop() {
    std::cout << "[INFO] Statistics display thread started (interval: "
              << stats_interval_seconds_ << "s)" << std::endl;

    // [HEADS-SNIFFER-D305] dos plazos en el mismo hilo: ESTADISTICAS (stats_interval_seconds) y [HEADS] (heads_log_interval_seconds)
    auto prox_stats = std::chrono::steady_clock::now() + std::chrono::seconds(stats_interval_seconds_);
    auto prox_heads = std::chrono::steady_clock::now() + std::chrono::seconds(heads_log_interval_seconds_);
    while (!should_stop_) {
        const auto ahora0 = std::chrono::steady_clock::now();
        const auto prox = (prox_stats < prox_heads) ? prox_stats : prox_heads;
        if (prox > ahora0 &&
            espera_o_parada_ms(std::chrono::ceil<std::chrono::milliseconds>(prox - ahora0))) break;  // [PARADA-INMEDIATA-D300]

        if (should_stop_) break;
        const auto ahora1 = std::chrono::steady_clock::now();
        if (ahora1 >= prox_heads) {
            log_heads_state("periodico");
            prox_heads = ahora1 + std::chrono::seconds(heads_log_interval_seconds_);
        }
        if (ahora1 < prox_stats) continue;
        prox_stats = ahora1 + std::chrono::seconds(stats_interval_seconds_);

        // Calculate runtime and rates
        auto now = std::chrono::steady_clock::now();
        auto runtime = std::chrono::duration_cast<std::chrono::seconds>(
            now - stats_.start_time).count();

        std::cout << "\n=== ESTADÍSTICAS ===\n";
        std::cout << "Paquetes procesados: " << stats_.events_processed << "\n";
        std::cout << "Paquetes enviados: " << stats_.events_sent << "\n";
        std::cout << "Tiempo activo: " << runtime << " segundos\n";

        if (runtime > 0) {
            double rate = static_cast<double>(stats_.events_processed.load()) / runtime;
            std::cout << "Tasa: " << std::fixed << std::setprecision(2) << rate << " eventos/seg\n";
        }

        std::cout << "===================\n";
    }

    std::cout << "[INFO] Statistics display thread stopped" << std::endl;
}

int RingBufferConsumer::handle_event(void* ctx, void* data, size_t data_sz) {
    RingBufferConsumer* consumer = static_cast<RingBufferConsumer*>(ctx);

    if (data_sz != sizeof(SimpleEvent)) {
        std::cerr << "[ERROR] SIZE MISMATCH! Received: " << data_sz
                  << " bytes, Expected: " << sizeof(SimpleEvent)
                  << " bytes - DROPPING EVENT" << std::endl;
        consumer->stats_.events_dropped++;
        return 0;
    }

    const SimpleEvent* event = static_cast<const SimpleEvent*>(data);
    consumer->stats_.events_processed++;

    // Process the event in the current consumer thread context
    consumer->process_raw_event(*event, consumer->active_consumers_.load());

    return 0;
}

void RingBufferConsumer::process_raw_event(const SimpleEvent& event, [[maybe_unused]] int consumer_id) {
    auto start_time = std::chrono::steady_clock::now();

    // Fast Detection (thread-local, O(1)). [HEADS-SNIFFER-D305] solo con el fast-path encendido (fast_detector.enabled)
    if (fast_detector_config_.enabled) {
        fast_detector_.ingest(event);
        if (fast_detector_.is_suspicious()) {
            send_fast_alert(event);
        }
    }

    // ===== ML DEFENDER: Flow Tracking (Phase 1, Day 3) =====
    // Track flow state for feature extraction
    // NOTE: Each thread maintains its own flow table (thread_local)
    // ✅ DAY 45: Migración a ShardedFlowManager
    FlowKey flow_key{
        .src_ip = event.src_ip,
        .dst_ip = event.dst_ip,
        .src_port = event.src_port,
        .dst_port = event.dst_port,
        .protocol = event.protocol
    };
    auto& flow_manager = sniffer::flow::ShardedFlowManager::instance();
    // [FLOW-START-D369] el inicio del flujo se toma aqui, en el instante del paquete: en el hilo que rellena el evento, el
    // flujo ya puede haber caducado o ser otro
    const uint64_t flow_start_epoch_ns =
        flow_manager.add_packet(flow_key, event, tb_anchor_ns_.load(std::memory_order_relaxed));

    // [DDOS-SNAP-D290] Foto de los rasgos DDoS v2 en el instante del paquete, en este hilo:
    // flujo (dentro del lock del shard, sin copiar) y ventana por victima del kernel.
    DdosFlowSnap ddos_snap{};
    flow_manager.with_flow_stats(flow_key, [&](const auto& fs) {
        ddos_snap = ml_extractor_.ddos_v2_flow_snapshot(fs);
    });
    bool snap_have_victim = false;
    ::sniffer::DdosVictimLookup snap_victim{};
    if (victim_board_) {
        snap_victim = victim_board_->lookup(static_cast<uint32_t>(event.dst_ip),
                                            static_cast<uint32_t>(event.protocol));
        snap_have_victim = true;
    }

    // ===== Layer 1.5: Payload Analysis (thread-local, ~1-150 μs) =====
    // Only analyze if payload is present
    // [PAYLOAD-VERBOSE-D290] solo con verbosidad BASIC+: el resultado solo lo consume el log de abajo
    if (event.payload_len > 0 && g_verbosity >= FeatureLogger::VerbosityLevel::BASIC) {
        auto payload_features = payload_analyzer_.analyze(event.payload, event.payload_len);

        // Check for high-risk indicators
        if (payload_features.high_entropy ||
            payload_features.is_pe_executable ||
            payload_features.suspicious_strings > 0) {

            // TODO: Store payload features for protobuf
            // Could add to thread_local cache or pass to populate_protobuf_event

            // Optional: Log suspicious payloads
            if (g_verbosity >= FeatureLogger::VerbosityLevel::BASIC) {
                std::cout << "[Payload] Suspicious: entropy=" << payload_features.entropy
                          << " PE=" << payload_features.is_pe_executable
                          << " patterns=" << payload_features.suspicious_strings << std::endl;
            }
        }
    }

#ifdef PLUGIN_LOADER_ENABLED
    // PHASE 2c: plugin_process_message con payload real (ADR-023)
    // mode=PLUGIN_MODE_NORMAL, D8-v2 CRC32 activo, result_code!=0 → paquete descartado
    if (plugin_loader_ && event.payload_len > 0) {
        MessageContext ctx_msg{};
        ctx_msg.payload     = event.payload;
        ctx_msg.payload_len = event.payload_len;
        ctx_msg.mode        = PLUGIN_MODE_NORMAL;
        ctx_msg.src_ip      = event.src_ip;
        ctx_msg.dst_ip      = event.dst_ip;
        ctx_msg.src_port    = event.src_port;
        ctx_msg.dst_port    = event.dst_port;
        ctx_msg.protocol    = event.protocol;
        ctx_msg.direction   = 0;  // RX — capturado por XDP
        ctx_msg.nonce       = nullptr;  // sniffer: pre-encrypt, no nonce aún
        ctx_msg.tag         = nullptr;
        ctx_msg.result_code = 0;
        plugin_loader_->invoke_all(ctx_msg);
        if (ctx_msg.result_code != 0) {
            // Plugin señaló anomalía — descartar paquete
            stats_.events_dropped++;
            return;
        }
    }
#endif
#ifdef PLUGIN_LOADER_ENABLED
    // PHASE 2c: plugin_process_message con payload real (ADR-023)
    // mode=PLUGIN_MODE_NORMAL, D8-v2 CRC32 activo, result_code!=0 → paquete descartado
    if (plugin_loader_ && event.payload_len > 0) {
        MessageContext ctx_msg{};
        ctx_msg.payload     = event.payload;
        ctx_msg.payload_len = event.payload_len;
        ctx_msg.mode        = PLUGIN_MODE_NORMAL;
        ctx_msg.src_ip      = event.src_ip;
        ctx_msg.dst_ip      = event.dst_ip;
        ctx_msg.src_port    = event.src_port;
        ctx_msg.dst_port    = event.dst_port;
        ctx_msg.protocol    = event.protocol;
        ctx_msg.direction   = 0;  // RX — capturado por XDP
        ctx_msg.nonce       = nullptr;  // sniffer: pre-encrypt, no nonce aún
        ctx_msg.tag         = nullptr;
        ctx_msg.result_code = 0;
        plugin_loader_->invoke_all(ctx_msg);
        if (ctx_msg.result_code != 0) {
            // Plugin señaló anomalía — descartar paquete
            stats_.events_dropped++;
            return;
        }
    }
#endif
    // Deep Analysis (thread-safe)
    if (ransomware_enabled_ && ransomware_processor_) {
        ransomware_processor_->process_packet(event);
    }

    // Call external callback if set
    if (external_callback_) {
        try {
            external_callback_(event);
        } catch (const std::exception& e) {
            std::cerr << "[WARNING] External callback failed: " << e.what() << std::endl;
        }
    }

    // Add to batch for efficient processing
    add_to_batch(QueuedEvent{event, ddos_snap, snap_have_victim, snap_victim, flow_start_epoch_ns});  // [DDOS-SNAP-D290]

    // Update processing time statistics
    auto end_time = std::chrono::steady_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
    update_processing_time(duration);
}

void RingBufferConsumer::process_event_features(const QueuedEvent& queued) {  // [DDOS-SNAP-D290]
    const SimpleEvent& event = queued.event;
    try {
        // Create protobuf message
        protobuf::NetworkSecurityEvent proto_event;
        populate_protobuf_event(event, proto_event, 0, &queued);  // [DDOS-SNAP-D290]
        stamp_time_context(proto_event, event.timestamp);  // [TIMEBASE-D295] flujo: reloj del kernel

        // Log features if verbosity is enabled
        if (g_verbosity != FeatureLogger::VerbosityLevel::NONE) {
            FeatureLogger::log_packet_features(proto_event, g_verbosity);
        }

        // Serialize to binary
        std::vector<uint8_t> serialized_data;
        std::string serialized_string;

        if (!proto_event.SerializeToString(&serialized_string)) {
            std::cerr << "[ERROR] Protobuf serialization FAILED!" << std::endl;
            stats_.protobuf_serialization_failures++;
            return;
        }

        // Convert to vector for queue
        serialized_data.assign(serialized_string.begin(), serialized_string.end());

        // Add to send queue
        {
            std::lock_guard<std::mutex> lock(send_queue_mutex_);
            send_queue_.push(std::move(serialized_data));
        }
        send_queue_cv_.notify_one();

    } catch (const std::exception& e) {
        handle_protobuf_error(e);
    }
}

void RingBufferConsumer::send_event_batch(const std::vector<QueuedEvent>& events) {  // [DDOS-SNAP-D290]
    for (const auto& event : events) {
        // Submit to feature processing queue
        {
            std::lock_guard<std::mutex> lock(processing_queue_mutex_);
            processing_queue_.push(event);
        }
        processing_queue_cv_.notify_one();
    }

}

bool RingBufferConsumer::send_protobuf_message(const std::vector<uint8_t>& serialized_data) {
    try {
        // ====================================================================
        // 🎯 DAY 29: COMPRESS + ENCRYPT using crypto-transport
        // Pattern: serialize → compress → encrypt → zmq_send
        // ====================================================================

        if (!tx_) {
            std::cerr << "[ERROR] CryptoTransport no inicializado!" << std::endl;
            stats_.zmq_send_failures++;
            return false;
        }

        // Step 1: Comprimir con LZ4
        std::vector<uint8_t> to_encrypt;
        {
            int orig_size = static_cast<int>(serialized_data.size());
            int max_compressed = LZ4_compressBound(orig_size);
            std::vector<uint8_t> compressed(sizeof(uint32_t) + max_compressed);
            uint32_t orig_le = static_cast<uint32_t>(orig_size);
            std::memcpy(compressed.data(), &orig_le, sizeof(orig_le));
            int compressed_size = LZ4_compress_default(
                reinterpret_cast<const char*>(serialized_data.data()),
                reinterpret_cast<char*>(compressed.data() + sizeof(uint32_t)),
                orig_size, max_compressed
            );
            if (compressed_size > 0) {
                compressed.resize(sizeof(uint32_t) + compressed_size);
                to_encrypt = std::move(compressed);
                if (g_verbosity >= FeatureLogger::VerbosityLevel::DETAILED) {  // DAY284: log por evento fuera del camino caliente
                    std::cout << "[CRYPTO] 📦 Compressed: " << orig_size
                              << " → " << to_encrypt.size() << " bytes" << std::endl;
                }
            } else {
                to_encrypt = serialized_data;
                std::cerr << "[CRYPTO] ⚠️  LZ4 falló — enviando sin comprimir" << std::endl;
            }
        }

        // Step 2: Cifrar con CryptoTransport
        auto encrypted = tx_->encrypt(to_encrypt);
        if (g_verbosity >= FeatureLogger::VerbosityLevel::DETAILED) {  // DAY284: log por evento fuera del camino caliente
            std::cout << "[CRYPTO] 🔒 Encrypted: " << to_encrypt.size()
                      << " → " << encrypted.size() << " bytes" << std::endl;
        }

        // Step 3: Send encrypted
        zmq::message_t message(encrypted.size());
        memcpy(message.data(), encrypted.data(), encrypted.size());

        // Get next socket using round-robin with proper locking
        size_t idx = socket_round_robin_.fetch_add(1, std::memory_order_relaxed) % zmq_sockets_.size();
        std::lock_guard<std::mutex> lock(*socket_mutexes_[idx]);
        zmq::socket_t* socket = zmq_sockets_[idx].get();

        auto result = socket->send(message, zmq::send_flags::dontwait);

        if (result.has_value()) {
            stats_.events_sent++;
            return true;
        } else {
            // [ZMQ-DROP-D285] sin log por mensaje: lo resume zmq_sender_loop cada 10 s
            stats_.zmq_send_failures++;
            return false;
        }

    } catch (const zmq::error_t& e) {
        std::cerr << "[ERROR] ZMQ exception: " << e.what() << std::endl;
        handle_zmq_error(e);
        return false;
    } catch (const std::exception& e) {
        std::cerr << "[ERROR] Crypto exception: " << e.what() << std::endl;
        stats_.zmq_send_failures++;
        return false;
    }
}

void RingBufferConsumer::add_to_batch(const QueuedEvent& event) {  // [DDOS-SNAP-D290]
    std::lock_guard<std::mutex> lock(batch_mutex_);

    if (!current_batch_) {
        current_batch_ = std::make_unique<EventBatch>(get_optimal_batch_size());
    }

    current_batch_->events.push_back(event);

    if (current_batch_->is_ready()) {
        send_event_batch(current_batch_->events);
        current_batch_ = std::make_unique<EventBatch>(get_optimal_batch_size());
    }
}

void RingBufferConsumer::flush_current_batch() {
    std::lock_guard<std::mutex> lock(batch_mutex_);

    if (current_batch_ && !current_batch_->events.empty()) {
        std::cout << "[INFO] flush_current_batch(): Flushing "
                  << current_batch_->events.size() << " eventos pendientes" << std::endl;
        send_event_batch(current_batch_->events);
        current_batch_.reset();
    } else {
        std::cout << "[INFO] flush_current_batch(): No hay eventos pendientes" << std::endl;
    }
}

void RingBufferConsumer::populate_protobuf_event(const SimpleEvent& event,
                                                 protobuf::NetworkSecurityEvent& proto_event,
                                                 int buffer_index,
                                                 const QueuedEvent* queued) const {  // [DDOS-SNAP-D290]
    // ============================================================================
    // DAY 77: NaN-first — orden correcto: NaN -> populate(reales). [SNIFFER-NO-INFER-D305] sin inferencia en el sniffer
    init_embedded_sentinels(proto_event.mutable_network_features());

    // ML DEFENDER: Feature Extraction (Phase 1, Day 3)
    // ============================================================================

    // Create flow key from event
    FlowKey flow_key{
        .src_ip = event.src_ip,
        .dst_ip = event.dst_ip,
        .src_port = event.src_port,
        .dst_port = event.dst_port,
        .protocol = event.protocol
    };
    auto& flow_manager = sniffer::flow::ShardedFlowManager::instance();
    auto flow_stats_opt = flow_manager.get_flow_stats_copy(flow_key);

    if (flow_stats_opt.has_value()) {
        const auto& flow_stats = flow_stats_opt.value();

        // Extract and populate ML Defender features (40 features)
        // This populates 4 submessages: DDoS, Ransomware, Traffic, Internal
        // DAY 78: inyección lazy — thread_local no admite constructor con args
		if (!ml_extractor_.has_aggregator() && ransomware_processor_) {
    		ml_extractor_.set_aggregator(ransomware_processor_->get_aggregator());
		}
		// [D308-PASO1, D1] la entropia de longitudes viene de la foto DDoS v2 (mismo calculo, en el lock, en el
		// instante del paquete): la copia del flujo ya no lleva el histograma. Sin foto -> centinela.
		const float len_entropy = (queued && queued->flow.valid) ? queued->flow.packet_size_entropy
		                                                          : MISSING_FEATURE_SENTINEL;
		ml_extractor_.populate_ml_defender_features(flow_stats, len_entropy, proto_event);
		// [DDOS-V2-D286] reflection_signature: depende de la tupla del paquete, no de FlowStatistics
		proto_event.mutable_network_features()->mutable_ddos_embedded()->set_reflection_signature(
		    ::argus::ddos::reflection_signature(event.protocol, event.src_port, event.dst_port));

        // Optional: Log feature extraction if verbosity enabled
        if (g_verbosity >= FeatureLogger::VerbosityLevel::GROUPED) {
            std::cout << "[ML Defender] Extracted features for flow: "
                      << "spkts=" << flow_stats.spkts
                      << ", dpkts=" << flow_stats.dpkts
                      << ", duration=" << (flow_stats.get_duration_us() / 1000.0) << "ms"
                      << std::endl;
        }
    } else {
        // Flow not found (shouldn't happen, but handle gracefully)
        if (g_verbosity >= FeatureLogger::VerbosityLevel::DETAILED) {
            std::cout << "[ML Defender] WARNING: Flow not found for feature extraction" << std::endl;
        }
    }
	// ============================================================================
    // [SNIFFER-NO-INFER-D305] el sniffer solo recoge rasgos; la inferencia de las cabezas vive en el ml-detector
    // ============================================================================
    // [DDOS-SNAP-D290] Rasgos DDoS v2 de flujo desde la foto del hilo del anillo (instante del
    // paquete), nunca desde la copia tomada con retraso en este hilo. Foto invalida -> centinela.
    if (queued) {
        auto* dd = proto_event.mutable_network_features()->mutable_ddos_embedded();
        if (queued->flow.valid) {
            dd->set_syn_ack_ratio(queued->flow.syn_ack_ratio);
            dd->set_flow_completion_rate(queued->flow.flow_completion_rate);
            dd->set_flow_packet_count(queued->flow.flow_packet_count);
            dd->set_mean_packet_size(queued->flow.mean_packet_size);
            dd->set_packet_size_entropy(queued->flow.packet_size_entropy);
        } else {
            dd->set_syn_ack_ratio(MISSING_FEATURE_SENTINEL);
            dd->set_flow_completion_rate(MISSING_FEATURE_SENTINEL);
            dd->set_flow_packet_count(MISSING_FEATURE_SENTINEL);
            dd->set_mean_packet_size(MISSING_FEATURE_SENTINEL);
            dd->set_packet_size_entropy(MISSING_FEATURE_SENTINEL);
            if (ddos_snap_invalid_.fetch_add(1, std::memory_order_relaxed) == 0) {
                std::cerr << "[DDOS-SNAP] WARNING: foto DDoS sin flujo en la tabla; se escriben "
                             "centinelas (aviso unico, se siguen contando)" << std::endl;
            }
        }
    }
    // ============================================================================
    // END ML DEFENDER Integration
    // ============================================================================

    // Use pre-allocated buffers for IP conversion
    // DAY 229: conversion unificada en ip_format.hpp (DEBT-SNIFFER-IP-BYTE-ORDER-001)

    char* src_buffer = ip_buffers_src_[buffer_index % ip_buffers_src_.size()].data();
    char* dst_buffer = ip_buffers_dst_[buffer_index % ip_buffers_dst_.size()].data();

    argus::sniffer::ip_host_to_buffer(event.src_ip, src_buffer, 16);
    argus::sniffer::ip_host_to_buffer(event.dst_ip, dst_buffer, 16);

    // Generate event ID
    std::string event_id = std::to_string(event.timestamp) + "_" +
                          std::to_string(event.src_ip ^ event.dst_ip);

    // Populate basic fields
    proto_event.set_event_id(event_id);
    proto_event.set_event_kind(protobuf::EVENT_KIND_FLOW);  // [EVENT-KIND-D285]
    proto_event.set_originating_node_id(config_.node_id);
    proto_event.set_correlation_id(event_id);
    proto_event.set_schema_version(32);  // [TIMEBASE-D295] contrato temporal v1
    proto_event.set_protobuf_version("3.1.0");

    // Timestamp
    google::protobuf::Timestamp* timestamp = proto_event.mutable_event_timestamp();
    timestamp->set_seconds(event.timestamp / 1000000000ULL);
    timestamp->set_nanos(event.timestamp % 1000000000ULL);

    // Network features
    protobuf::NetworkFeatures* features = proto_event.mutable_network_features();
    features->set_source_ip(src_buffer);
    features->set_destination_ip(dst_buffer);
    features->set_source_port(event.src_port);
    features->set_destination_port(event.dst_port);
    features->set_protocol_number(event.protocol);
    features->set_protocol_name(protocol_to_string(event.protocol));
    // 🔗 Community ID v1 (Corelight spec) — DAY 170. Sobre la 5-tupla ya fijada.
    if (auto cid = sniffer::flow::compute_community_id(
        features->source_ip(), features->destination_ip(),
        static_cast<uint16_t>(features->source_port()),
        static_cast<uint16_t>(features->destination_port()),
        static_cast<uint8_t>(features->protocol_number()))) {
            features->set_community_id(*cid);
            if (sniffer::flow::cid_crosscheck_enabled())
                sniffer::flow::log_community_id_emission(*cid,
                    features->source_ip(), features->destination_ip(),
                    static_cast<uint16_t>(features->source_port()),
                    static_cast<uint16_t>(features->destination_port()),
                    static_cast<uint8_t>(features->protocol_number()));
        }
        // else -> community_id queda "" (default): ICMP/no-IP, diferido
    // Dual-NIC deployment metadata (Phase 1, Day 7)
    // [DEBUG] Dual-NIC values from eBPF
    if (g_verbosity >= FeatureLogger::VerbosityLevel::DETAILED) {  // DAY284: log por evento fuera del camino caliente
        std::cout << "[DUAL-NIC] ifindex=" << event.source_ifindex
                  << " mode=" << (int)event.interface_mode
                  << " wan=" << (int)event.is_wan_facing
                  << " iface=" << event.source_interface << std::endl;
    }
    features->set_interface_mode(event.interface_mode);
    features->set_is_wan_facing(event.is_wan_facing);
    features->set_source_ifindex(event.source_ifindex);
    features->set_source_interface(event.source_interface);

    // Basic packet features
    features->set_total_forward_packets(1);
    features->set_total_backward_packets(0);
    features->set_total_forward_bytes(event.packet_len);
    features->set_total_backward_bytes(0);
    features->set_minimum_packet_length(event.packet_len);
    features->set_maximum_packet_length(event.packet_len);
    features->set_packet_length_mean(static_cast<double>(event.packet_len));
    features->set_average_packet_size(static_cast<double>(event.packet_len));

    // Hora del paquete. [TIMEBASE-D295:FLOWSTART] epoch derivado (mono + ancla), como event_timestamp: el bronce
    // correlation_v1, flow_uid y ADR-057 esperan epoch. mono = epoch - time_context.wall_anchor_ns.
    const uint64_t fst_epoch_ns = ::argus::timebase::epoch_ns(
        event.timestamp, tb_anchor_ns_.load(std::memory_order_relaxed));
    // [FLOW-START-D369] flow_start_time: la hora del flujo, no la del paquete
    ::argus::flowstart::escribir(*features, queued ? queued->flow_start_epoch_ns : 0, fst_epoch_ns);

    // Time window
    protobuf::TimeWindow* time_window = proto_event.mutable_time_window();
    google::protobuf::Timestamp* window_start = time_window->mutable_window_start();
    window_start->set_seconds(static_cast<int64_t>(fst_epoch_ns / 1000000000ULL));  // [TIMEBASE-D295:FLOWSTART]
    window_start->set_nanos(static_cast<int32_t>(fst_epoch_ns % 1000000000ULL));
    time_window->set_window_type(protobuf::TimeWindow::SLIDING);
    time_window->set_sequence_number(event.timestamp);

    // [DDOS-VWIN-D279:STAMP-MAIN] ventana por victima (kernel) -> evento
    if (queued) {  // [DDOS-SNAP-D290] la consulta se hizo en el hilo del anillo (foto)
        if (queued->have_victim) stamp_victim_window_from(proto_event, event, queued->victim);
    } else {
        stamp_victim_window(proto_event, event);
    }

    // Distributed node info
    protobuf::DistributedNode* node = proto_event.mutable_capturing_node();
    node->set_node_id(config_.node_id);
    node->set_node_hostname("ebpf_sniffer_enhanced");
    node->set_node_role(protobuf::DistributedNode::PACKET_SNIFFER);
    node->set_node_status(protobuf::DistributedNode::ACTIVE);
    node->set_agent_version("3.1.0");

    // Heartbeat timestamp
    google::protobuf::Timestamp* heartbeat = node->mutable_last_heartbeat();
    heartbeat->set_seconds(event.timestamp / 1000000000ULL);
    heartbeat->set_nanos(event.timestamp % 1000000000ULL);

    // Classification
    proto_event.set_overall_threat_score(0.0);
    proto_event.set_final_classification("UNCATEGORIZED");
    proto_event.set_threat_category("RAW_CAPTURE");

    // Tags
    proto_event.add_event_tags("raw_ebpf_capture");
    proto_event.add_event_tags("enhanced_multithreaded");
    proto_event.add_event_tags("requires_processing");

}

std::string RingBufferConsumer::protocol_to_string(uint8_t protocol) const {
    switch (protocol) {
        case 1: return "ICMP";
        case 6: return "TCP";
        case 17: return "UDP";
        case 47: return "GRE";
        case 50: return "ESP";
        case 51: return "AH";
        case 58: return "ICMPv6";
        default: return "UNKNOWN";
    }
}

// Statistics and utility methods

RingConsumerStatsSnapshot RingBufferConsumer::get_stats() const {
    RingConsumerStatsSnapshot snapshot;
    snapshot.events_processed = stats_.events_processed.load();
    snapshot.events_sent = stats_.events_sent.load();
    snapshot.events_dropped = stats_.events_dropped.load();
    snapshot.protobuf_serialization_failures = stats_.protobuf_serialization_failures.load();
    snapshot.zmq_send_failures = stats_.zmq_send_failures.load();
    snapshot.ring_buffer_polls = stats_.ring_buffer_polls.load();
    snapshot.ring_buffer_timeouts = stats_.ring_buffer_timeouts.load();
    snapshot.total_processing_time_us = stats_.total_processing_time_us.load();
    snapshot.average_processing_time_us = stats_.average_processing_time_us.load();
    snapshot.start_time = stats_.start_time;

    // NEW: Ransomware stats
    snapshot.ransomware_fast_alerts = stats_.ransomware_fast_alerts.load();
    snapshot.ransomware_feature_extractions = stats_.ransomware_feature_extractions.load();
    snapshot.ransomware_confirmed_threats = stats_.ransomware_confirmed_threats.load();
    snapshot.ransomware_processing_time_us = stats_.ransomware_processing_time_us.load();

	return snapshot;
}

void RingBufferConsumer::print_stats() const {
    auto now = std::chrono::steady_clock::now();
    auto runtime = std::chrono::duration_cast<std::chrono::seconds>(now - stats_.start_time).count();

    std::cout << "\n╔═══════════════════════════════════════════════════════╗\n";
    std::cout << "║  Enhanced RingBufferConsumer Statistics              ║\n";
    std::cout << "╚═══════════════════════════════════════════════════════╝\n";

    std::cout << "\n📊 General Statistics:\n";
    std::cout << "  Runtime: " << runtime << " seconds\n";
    std::cout << "  Events processed: " << stats_.events_processed << "\n";
    std::cout << "  Events sent: " << stats_.events_sent << "\n";
    std::cout << "  Events dropped: " << stats_.events_dropped << "\n";

    if (runtime > 0) {
        double eps = static_cast<double>(stats_.events_processed.load()) / runtime;
        double send_rate = static_cast<double>(stats_.events_sent.load()) / runtime;
        std::cout << "  Events per second: " << std::fixed << std::setprecision(2) << eps << "\n";
        std::cout << "  Send rate: " << send_rate << "\n";
    }

    std::cout << "\n🔧 Processing:\n";
    std::cout << "  Protobuf failures: " << stats_.protobuf_serialization_failures << "\n";
    std::cout << "  ZMQ send failures: " << stats_.zmq_send_failures << "\n";
    std::cout << "  Ring buffer polls: " << stats_.ring_buffer_polls << "\n";
    std::cout << "  Ring buffer timeouts: " << stats_.ring_buffer_timeouts << "\n";
    std::cout << "  Avg processing time: " << std::fixed << std::setprecision(2)
              << stats_.average_processing_time_us.load() << " μs\n";

    // Ransomware statistics section
    if (ransomware_enabled_) {
        std::cout << "\n🚨 Ransomware Detection:\n";
        std::cout << "  Fast alerts (Layer 1): " << stats_.ransomware_fast_alerts << "\n";
        std::cout << "  Feature extractions (Layer 2): " << stats_.ransomware_feature_extractions << "\n";
        std::cout << "  Confirmed threats: " << stats_.ransomware_confirmed_threats << "\n";

        uint64_t ransom_time = stats_.ransomware_processing_time_us.load();
        if (ransom_time > 0) {
            std::cout << "  Ransomware processing time: "
                      << (ransom_time / 1000.0) << " ms total\n";

            if (stats_.ransomware_fast_alerts.load() > 0) {
                double avg_alert_time = static_cast<double>(ransom_time) /
                                       stats_.ransomware_fast_alerts.load();
                std::cout << "  Avg alert time: " << std::fixed << std::setprecision(2)
                          << avg_alert_time << " μs\n";
            }
        }

        // Detection rates
        if (runtime > 0 && stats_.ransomware_fast_alerts.load() > 0) {
            double alerts_per_min = (stats_.ransomware_fast_alerts.load() * 60.0) / runtime;
            std::cout << "  Alert rate: " << std::fixed << std::setprecision(2)
                      << alerts_per_min << " alerts/min\n";
        }
    } else {
        std::cout << "\n🚨 Ransomware Detection: DISABLED\n";
    }

    std::cout << "\n⚙️  System Status:\n";
    std::cout << "  Active consumers: " << active_consumers_ << "\n";
    std::cout << "  Processing queue size: " << processing_queue_.size() << "\n";
    std::cout << "  Send queue size: " << send_queue_.size() << "\n";

    std::cout << "╚═══════════════════════════════════════════════════════╝\n";
}

void RingBufferConsumer::reset_stats() {
    stats_.events_processed = 0;
    stats_.events_sent = 0;
    stats_.events_dropped = 0;
    stats_.protobuf_serialization_failures = 0;
    stats_.zmq_send_failures = 0;
    stats_.ring_buffer_polls = 0;
    stats_.ring_buffer_timeouts = 0;
    stats_.total_processing_time_us = 0;
    stats_.average_processing_time_us = 0.0;

    // NEW: Reset ransomware stats
    stats_.ransomware_fast_alerts = 0;
    stats_.ransomware_feature_extractions = 0;
    stats_.ransomware_confirmed_threats = 0;
    stats_.ransomware_processing_time_us = 0;

    stats_.start_time = std::chrono::steady_clock::now();
}

void RingBufferConsumer::set_event_callback(EventCallback callback) {
    external_callback_ = std::move(callback);
}

// Configuration helpers
size_t RingBufferConsumer::get_optimal_batch_size() const {
    return config_.buffers.batch_processing_size;
}

std::chrono::milliseconds RingBufferConsumer::get_processing_timeout() const {
    return std::chrono::milliseconds(config_.zmq.queue_management.queue_timeout_ms);
}

// Error handling
void RingBufferConsumer::handle_ring_buffer_error(int error_code) {
    std::cerr << "[ERROR] Ring buffer error: " << strerror(-error_code) << std::endl;
    stats_.events_dropped++;
}

void RingBufferConsumer::handle_zmq_error(const zmq::error_t& error) {
    if (error.num() != EAGAIN) {
        std::cerr << "[ERROR] ZeroMQ error: " << error.what() << std::endl;
    }
    stats_.zmq_send_failures++;
}

void RingBufferConsumer::handle_protobuf_error(const std::exception& error) {
    std::cerr << "[ERROR] Protobuf error: " << error.what() << std::endl;
    stats_.protobuf_serialization_failures++;
}

// Shutdown methods
void RingBufferConsumer::shutdown_consumers() {
    for (auto& thread : consumer_threads_) {
        if (thread.joinable()) {
            thread.join();
        }
    }
    consumer_threads_.clear();
}

void RingBufferConsumer::shutdown_zmq() {
    for (auto& socket : zmq_sockets_) {
        if (socket) {
            socket->close();
        }
    }
    zmq_sockets_.clear();
	socket_mutexes_.clear();
    zmq_context_.reset();
}

void RingBufferConsumer::cleanup_resources() {
    if (ring_buf_) {
        ring_buffer__free(ring_buf_);
        ring_buf_ = nullptr;
    }
}

void RingBufferConsumer::update_processing_time(std::chrono::microseconds duration) {
    stats_.total_processing_time_us += duration.count();

    // Update rolling average (exponential moving average)
    double current_avg = stats_.average_processing_time_us.load();
    double new_avg = EMA_SMOOTHING_FACTOR * current_avg +
                     EMA_NEW_SAMPLE_WEIGHT * duration.count();
    stats_.average_processing_time_us = new_avg;
}

bool RingBufferConsumer::initialize_ransomware_detection() {
    try {
        ransomware_processor_ = std::make_unique<RansomwareFeatureProcessor>();
        ransomware_processor_->set_extraction_interval_seconds(  // [HEADS-SNIFFER-D305]
            static_cast<uint32_t>(fast_detector_config_.ransomware.window_interval_seconds));

        if (!ransomware_processor_->initialize()) {
            std::cerr << "[ERROR] Failed to initialize RansomwareFeatureProcessor" << std::endl;
            return false;
        }

        ransomware_enabled_ = true;
        std::cout << "[INFO] procesador ransomware INICIALIZADO: agregador de ventana para la recogida de rasgos "  // [HEADS-SNIFFER-D305]
                     "(siempre); emision de ventanas de ransomware: "
                  << (fast_detector_config_.enabled ? "SI" : "NO (fast-path apagado)") << ", cada "
                  << fast_detector_config_.ransomware.window_interval_seconds << " s" << std::endl;
        return true;

    } catch (const std::exception& e) {
        std::cerr << "[ERROR] Ransomware detection init failed: " << e.what() << std::endl;
        ransomware_enabled_ = false;
        return false;
    }
}

void RingBufferConsumer::ransomware_processor_loop() {
    std::cout << "[INFO] Ransomware processor thread started ("
              << fast_detector_config_.ransomware.window_interval_seconds << "s extraction)" << std::endl;  // [HEADS-SNIFFER-D305]

    while (!should_stop_) {
        if (espera_o_parada(std::chrono::seconds(fast_detector_config_.ransomware.window_interval_seconds))) break;  // [PARADA-INMEDIATA-D300] [HEADS-SNIFFER-D305]

        if (should_stop_) break;

        protobuf::RansomwareFeatures features;
        if (ransomware_processor_->get_features_if_ready(features)) {
            send_ransomware_features(features);
        }
    }

    std::cout << "[INFO] Ransomware processor thread stopped" << std::endl;
}

// [DDOS-VWIN-D279:STAMP-DEF] Estampa en el evento la ventana por victima contada en el
// kernel (mapa ddos_victims). Sin tablero o sin snapshot publicado -> el evento sale SIN
// victim_window (= lector apagado). Con snapshot y victima ausente -> d_pkts = 0.
// [TIMEBASE-D295] Contrato temporal v1: estampa TimeContext y event_timestamp (= epoch derivado =
// mono_ns + ancla) justo antes de serializar. Mismo codigo para flujo, fast-alert y ventana.
// sniffer_send_mono_ns = instante de serializacion (entrada en send_queue_), no el envio por socket.
void RingBufferConsumer::stamp_time_context(protobuf::NetworkSecurityEvent& ev, uint64_t mono_ns) {
    namespace tb = ::argus::timebase;
    const int64_t ancla = tb_anchor_ns_.load(std::memory_order_relaxed);
    const uint64_t epoch = tb::epoch_ns(mono_ns, ancla);
    auto* ts = ev.mutable_event_timestamp();
    ts->set_seconds(static_cast<int64_t>(epoch / 1000000000ULL));
    ts->set_nanos(static_cast<int32_t>(epoch % 1000000000ULL));
    auto* tc = ev.mutable_time_context();
    tc->set_mono_ns(mono_ns);
    tc->set_boot_id(tb_boot_id_);
    tc->set_producer_start_mono_ns(tb_start_mono_ns_);
    tc->set_producer_seq(tb_seq_.fetch_add(1, std::memory_order_relaxed) + 1);
    tc->set_wall_anchor_ns(ancla);
    tc->set_clock_state(static_cast<protobuf::ClockState>(tb_clock_state_.load(std::memory_order_relaxed)));
    tc->set_time_contract_version(tb::kContractVersion);
    tc->set_sniffer_send_mono_ns(static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(
        std::chrono::steady_clock::now().time_since_epoch()).count()));
}

// [DDOS-ETAPA1-D298] el estado del sniffer se sella con static_cast: los valores deben coincidir con el proto.
static_assert(static_cast<int>(::argus::ddos::VictimEwmaEstado::Frio) == protobuf::VICTIM_STATE_COLD &&
              static_cast<int>(::argus::ddos::VictimEwmaEstado::Normal) == protobuf::VICTIM_STATE_NORMAL &&
              static_cast<int>(::argus::ddos::VictimEwmaEstado::BajoPresion) == protobuf::VICTIM_STATE_UNDER_PRESSURE &&
              static_cast<int>(::argus::ddos::VictimEwmaEstado::Aceptada) == protobuf::VICTIM_STATE_ACCEPTED,
              "VictimEwmaEstado desalineado con protobuf::VictimState");

void RingBufferConsumer::stamp_victim_window(protobuf::NetworkSecurityEvent& ev,
                                             const SimpleEvent& e) const {
    if (!victim_board_) return;
    stamp_victim_window_from(ev, e, victim_board_->lookup(static_cast<uint32_t>(e.dst_ip),
                                                          static_cast<uint32_t>(e.protocol)));
}

// [DDOS-SNAP-D290] Estampa una consulta ya hecha: el camino normal la toma en el hilo del anillo,
// en el instante del paquete (foto), y la trae en el QueuedEvent.
void RingBufferConsumer::stamp_victim_window_from(protobuf::NetworkSecurityEvent& ev,
                                                  const SimpleEvent& e,
                                                  const ::sniffer::DdosVictimLookup& r) const {
    const uint32_t dst = static_cast<uint32_t>(e.dst_ip);
    const uint32_t proto = static_cast<uint32_t>(e.protocol);
    if (!r.have_snapshot) {  // [DDOS-ESTADO-ARRANQUE-D299]
        const auto sello = ::sniffer::sello_estado_victima(r);
        if (sello) {
            ev.mutable_network_features()->mutable_ddos_embedded()->set_victim_state(
                static_cast<protobuf::VictimState>(*sello));
        } else if (r.arranque_vencido && !aviso_arranque_vencido_.exchange(true)) {
            std::cerr << "[DDOS-ARRANQUE] ERROR sin foto del agregador tras el plazo de arranque "
                         "(ddos_victim_arranque_ventanas): la cabeza DDoS no ve el estado de las victimas. "
                         "Guia: docs/operaciones/GUIA_OPERACIONES.md seccion DDOS-V2-ANOMALIA" << std::endl;
        }
        return;
    }
    auto* vw = ev.mutable_victim_window();
    vw->set_victim_ip(::sniffer::DdosKernelAggregator::ip_to_string(dst));
    vw->set_protocol(proto);
    vw->set_d_pkts(r.d_pkts);
    vw->set_d_bytes(r.d_bytes);
    vw->set_window_ms(r.window_ms);
    vw->set_window_seq(r.seq);
    vw->set_snapshot_age_ms(r.age_ms);
    if (r.window_ms > 0) {  // [DDOS-V2-D286] victim_pps; la ventana de arranque deja el centinela
        ev.mutable_network_features()->mutable_ddos_embedded()->set_victim_pps(
            ::argus::ddos::victim_pps(r.d_pkts, r.window_ms));
        ev.mutable_network_features()->mutable_ddos_embedded()->set_victim_rate_ratio(r.rate_ratio);  // [DDOS-H2-D286]
        ev.mutable_network_features()->mutable_ddos_embedded()->set_victim_state(
            static_cast<protobuf::VictimState>(r.estado));  // [DDOS-ETAPA1-D298]
    }
}

void RingBufferConsumer::send_fast_alert(const SimpleEvent& event) {
    auto start_time = std::chrono::steady_clock::now();

    try {
        protobuf::NetworkSecurityEvent alert;
        alert.set_event_id("fast-alert-" + std::to_string(event.timestamp));
        alert.set_event_kind(protobuf::EVENT_KIND_FAST_ALERT);  // [EVENT-KIND-D285]

        auto* ts = alert.mutable_event_timestamp();
        ts->set_seconds(event.timestamp / 1'000'000'000ULL);
        ts->set_nanos(event.timestamp % 1'000'000'000ULL);

        alert.set_originating_node_id(config_.node_id);
        stamp_victim_window(alert, event);  // [DDOS-VWIN-D279:STAMP-FAST]
        stamp_time_context(alert, event.timestamp);  // [TIMEBASE-D295] fast-alert: reloj del kernel

        auto* net_features = alert.mutable_network_features();

        char src_ip_str[INET_ADDRSTRLEN];
        char dst_ip_str[INET_ADDRSTRLEN];
        // DAY 229: misma conversion que el camino principal (antes duplicada)
        argus::sniffer::ip_host_to_buffer(event.src_ip, src_ip_str, INET_ADDRSTRLEN);
        argus::sniffer::ip_host_to_buffer(event.dst_ip, dst_ip_str, INET_ADDRSTRLEN);

        net_features->set_source_ip(src_ip_str);
        net_features->set_destination_ip(dst_ip_str);
        net_features->set_source_port(event.src_port);
        net_features->set_destination_port(event.dst_port);
        net_features->set_protocol_number(event.protocol);
        net_features->set_protocol_name(sniffer::protocol_to_string(event.protocol));
        // 🔗 Community ID v1 (Corelight spec) — DAY 170. Sobre la 5-tupla ya fijada.
        if (auto cid = sniffer::flow::compute_community_id(
                net_features->source_ip(), net_features->destination_ip(),
                static_cast<uint16_t>(net_features->source_port()),
                static_cast<uint16_t>(net_features->destination_port()),
                static_cast<uint8_t>(net_features->protocol_number()))) {
                    net_features->set_community_id(*cid);
                    if (sniffer::flow::cid_crosscheck_enabled())
                        sniffer::flow::log_community_id_emission(*cid,
                            net_features->source_ip(), net_features->destination_ip(),
                            static_cast<uint16_t>(net_features->source_port()),
                            static_cast<uint16_t>(net_features->destination_port()),
                            static_cast<uint8_t>(net_features->protocol_number()));
                }
        // else -> community_id queda "" (default): ICMP/no-IP, diferido
		// FIX 76
		init_embedded_sentinels(net_features);

        alert.set_overall_threat_score(fast_detector_config_.ransomware.scores.alert);

		// 🎯 DAY 13: Dual-Score Architecture
		alert.set_fast_detector_score(fast_detector_config_.ransomware.scores.alert);
		alert.set_ml_detector_score(0.0);  // ML no ha ejecutado aún
		alert.set_fast_detector_triggered(true);
		alert.set_fast_detector_reason("high_external_ips");
		alert.set_authoritative_source(protobuf::DETECTOR_SOURCE_FAST_ONLY);

        // 🎯 ADR-002: Multi-Engine Provenance (Day 37)
        auto* provenance = alert.mutable_provenance();
        auto* sniffer_verdict = provenance->add_verdicts();
        sniffer_verdict->set_engine_name("fast-path-sniffer");
        sniffer_verdict->set_classification("SUSPICIOUS");
        sniffer_verdict->set_confidence(fast_detector_config_.ransomware.scores.alert);
        sniffer_verdict->set_reason_code(ml_defender::to_string(ml_defender::ReasonCode::STAT_ANOMALY));
        sniffer_verdict->set_timestamp_ns(event.timestamp);

        provenance->set_global_timestamp_ns(event.timestamp);
        provenance->set_final_decision("ALERT");  // Sniffer solo alerta, no bloquea
        provenance->set_discrepancy_score(0.0);   // Solo un motor por ahora

		alert.set_final_classification("SUSPICIOUS");
        alert.set_threat_category("RANSOMWARE_FAST_DETECTION");

        auto snapshot = fast_detector_.snapshot();
        alert.set_correlation_id("ransomware-" + std::to_string(event.timestamp / 1'000'000'000ULL));

        std::string serialized;
        if (alert.SerializeToString(&serialized)) {
            std::vector<uint8_t> data(serialized.begin(), serialized.end());

            std::lock_guard<std::mutex> lock(send_queue_mutex_);
            send_queue_.push(std::move(data));
            send_queue_cv_.notify_one();

            stats_.ransomware_fast_alerts++;

            if (g_verbosity >= FeatureLogger::VerbosityLevel::BASIC) {  // DAY284: log por evento fuera del camino caliente
                std::cout << "[FAST ALERT] Ransomware heuristic: "
                          << "src=" << src_ip_str << ":" << event.src_port
                          << " dst=" << dst_ip_str << ":" << event.dst_port
                          << " (ExtIPs=" << snapshot.external_ips_10s
                          << ", SMB=" << snapshot.smb_conns << ")" << std::endl;
            }
        }

    } catch (const std::exception& e) {
        std::cerr << "[WARNING] Fast alert failed: " << e.what() << std::endl;
    }

    auto end_time = std::chrono::steady_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
    stats_.ransomware_processing_time_us += duration.count();
}

void RingBufferConsumer::send_ransomware_features(const protobuf::RansomwareFeatures& features) {
    auto start_time = std::chrono::steady_clock::now();

    try {
        protobuf::NetworkSecurityEvent event;

        uint64_t now_ns = std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count();
        event.set_event_id("ransomware-features-" + std::to_string(now_ns));
        event.set_event_kind(protobuf::EVENT_KIND_RANSOMWARE_WINDOW);  // [EVENT-KIND-D285]

        auto* ts = event.mutable_event_timestamp();
        ts->set_seconds(now_ns / 1'000'000'000ULL);
        ts->set_nanos(now_ns % 1'000'000'000ULL);

        event.set_originating_node_id(config_.node_id);
        stamp_time_context(event, static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(
            std::chrono::steady_clock::now().time_since_epoch()).count()));  // [TIMEBASE-D295] ventana: instante de emision

        auto* net_features = event.mutable_network_features();
        auto* ransom_features = net_features->mutable_ransomware();
        ransom_features->CopyFrom(features);

        // DAY 75 FIX: Populate embedded detector messages with Phase 1 sentinel values.
        // These events are time-window aggregates from RansomwareProcessor —
        // no FlowStatistics is available here, so populate_ml_defender_features()
        // cannot be called. Proto3 does NOT serialize submessages where all float
        // fields equal 0.0f (the default), causing has_ddos_embedded()==false on
        // the receiver side (DAY 75: "Skipping artifact save" in the RAG Logger, retired DAY310).
        // Sentinel 0.5f matches the Phase 1 TODO neutral used in ml_defender_features.cpp.
        // Phase 2: replace with real values once FlowAggregator is available.
        // DAY 76 FIX: reemplaza bloque DAY75 parcial con helper completo (40 campos)
        init_embedded_sentinels(net_features);

        bool high_threat = (
            features.new_external_ips_30s() > fast_detector_config_.ransomware.activation_thresholds.external_ips_30s ||
            features.smb_connection_diversity() > fast_detector_config_.ransomware.activation_thresholds.smb_diversity
        );

        // Calculate fast detector score
        double fast_score = high_threat
        ? fast_detector_config_.ransomware.scores.high_threat
        : fast_detector_config_.ransomware.scores.suspicious;

        // 🎯 DAY 13: Dual-Score Architecture
        event.set_fast_detector_score(fast_score);
        event.set_ml_detector_score(0.0);  // ML no ha ejecutado aún
        event.set_fast_detector_triggered(true);
        event.set_fast_detector_reason(
            high_threat ? "external_ips_smb_high" : "external_ips_smb_medium"
        );
        event.set_authoritative_source(protobuf::DETECTOR_SOURCE_FAST_ONLY);

        // 🎯 ADR-002: Multi-Engine Provenance (Day 37)
        auto* provenance = event.mutable_provenance();
        auto* sniffer_verdict = provenance->add_verdicts();
        sniffer_verdict->set_engine_name("fast-path-sniffer");
        sniffer_verdict->set_classification(high_threat ? "MALICIOUS" : "SUSPICIOUS");
        sniffer_verdict->set_confidence(fast_score);
        sniffer_verdict->set_reason_code(
            high_threat
                ? ml_defender::to_string(ml_defender::ReasonCode::STAT_ANOMALY)
                : ml_defender::to_string(ml_defender::ReasonCode::STAT_ANOMALY)
        );
        sniffer_verdict->set_timestamp_ns(now_ns);

        provenance->set_global_timestamp_ns(now_ns);
        provenance->set_final_decision(high_threat ? "DROP" : "ALERT");
        provenance->set_discrepancy_score(0.0);

        // Set overall score and classification
        event.set_overall_threat_score(fast_score);

    if (high_threat) {
        event.set_final_classification("MALICIOUS");
        stats_.ransomware_confirmed_threats++;

        // ✅ Day 12: Logging detallado con configuración externalizada
        if (fast_detector_config_.logging.log_activations) {
            std::cout << "[FAST-DETECT] HIGH_THREAT: "
                      << "ExtIPs=" << features.new_external_ips_30s()
                      << " (threshold=" << fast_detector_config_.ransomware.activation_thresholds.external_ips_30s << "), "
                      << "SMB=" << features.smb_connection_diversity()
                      << " (threshold=" << fast_detector_config_.ransomware.activation_thresholds.smb_diversity << "), "
                      << "DNS=" << std::fixed << std::setprecision(2) << features.dns_query_entropy()
                      << ", FastScore=" << fast_score
                      << std::endl;
        }
    } else {
        event.set_final_classification("SUSPICIOUS");

        // ✅ Day 12: Logging detallado con configuración externalizada
        if (fast_detector_config_.logging.log_activations) {
            std::cout << "[FAST-DETECT] SUSPICIOUS: "
                      << "ExtIPs=" << features.new_external_ips_30s()
                      << " (threshold=" << fast_detector_config_.ransomware.activation_thresholds.external_ips_30s << "), "
                      << "SMB=" << features.smb_connection_diversity()
                      << " (threshold=" << fast_detector_config_.ransomware.activation_thresholds.smb_diversity << "), "
                      << "DNS=" << std::fixed << std::setprecision(2) << features.dns_query_entropy()
                      << ", FastScore=" << fast_score
                      << std::endl;
        }
    }

            event.set_threat_category("RANSOMWARE_CONFIRMED");
            event.set_correlation_id("ransomware-analysis-" + std::to_string(now_ns / 1'000'000'000ULL));

            std::string serialized;
            if (event.SerializeToString(&serialized)) {
                std::vector<uint8_t> data(serialized.begin(), serialized.end());

                std::lock_guard<std::mutex> lock(send_queue_mutex_);
                send_queue_.push(std::move(data));
                send_queue_cv_.notify_one();

                stats_.ransomware_feature_extractions++;

                std::cout << "[RANSOMWARE] Features: ExtIPs=" << features.new_external_ips_30s()
                          << ", SMB=" << features.smb_connection_diversity()
                          << ", DNS=" << features.dns_query_entropy()
                          << ", Score=" << event.overall_threat_score()
                          << ", Class=" << event.final_classification() << std::endl;
            }

    } catch (const std::exception& e) {
        std::cerr << "[ERROR] Ransomware features failed: " << e.what() << std::endl;
    }

    auto end_time = std::chrono::steady_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::microseconds>(end_time - start_time);
    stats_.ransomware_processing_time_us += duration.count();
}
void RingBufferConsumer::shutdown_ransomware_detection() {
    if (ransomware_processor_) {
        ransomware_processor_->stop();
        ransomware_processor_.reset();
    }
    // [HEADS-SNIFFER-D305] ransomware_enabled_ NO se toca: dice si el procesador estuvo inicializado (estadisticas finales veraces)
}

// [HEADS-SNIFFER-D305] estado EFECTIVO: en el sniffer la unica cabeza es el fast-path; lo demas es recogida de rasgos.
void RingBufferConsumer::log_heads_state(const char* momento) const {
    std::cout << "[HEADS] (" << momento << ") fast_path=" << (fast_detector_config_.enabled ? "ON" : "OFF")
              << " ventanas_ransomware=" << ((fast_detector_config_.enabled && ransomware_enabled_) ? "ON" : "OFF")
              << " (cada " << fast_detector_config_.ransomware.window_interval_seconds << " s)"
              << " procesador_ransomware=" << (ransomware_enabled_ ? "INICIALIZADO" : "NO_INICIALIZADO")
              << " recogida_rasgos=SIEMPRE agregador_kernel=" << (kernel_agg_enabled_ ? "ON" : "OFF")
              << " | la inferencia de las cabezas vive en el ml-detector" << std::endl;
}

// [HEADS-SNIFFER-D305] parada: la ultima ventana calculada y no enviada se emite antes de liberar el procesador.
void RingBufferConsumer::emitir_ventana_ransomware_pendiente() {
    if (!fast_detector_config_.enabled || !ransomware_enabled_ || !ransomware_processor_) {
        return;
    }
    protobuf::RansomwareFeatures f;
    if (ransomware_processor_->get_features_if_ready(f)) {
        send_ransomware_features(f);
        std::cout << "[PARADA] ventana de ransomware pendiente emitida" << std::endl;
    } else {
        std::cout << "[PARADA] sin ventana de ransomware pendiente" << std::endl;
    }
}

// [HEADS-SNIFFER-D305] parada: los hilos de envio ya estan unidos; lo que quede en la cola se envia aqui, antes de cerrar ZMQ.
void RingBufferConsumer::vaciar_cola_envio() {
    std::queue<std::vector<uint8_t>> pendientes;
    {
        std::lock_guard<std::mutex> lk(send_queue_mutex_);
        pendientes.swap(send_queue_);
    }
    const size_t n = pendientes.size();
    size_t ok = 0;
    while (!pendientes.empty()) {
        if (send_protobuf_message(pendientes.front())) {
            ++ok;
        }
        pendientes.pop();
    }
    std::cout << "[PARADA] cola de envio vaciada: " << ok << " de " << n << " mensajes enviados" << std::endl;
}
} // namespace sniffer