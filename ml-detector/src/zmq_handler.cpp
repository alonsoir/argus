#include "ml_defender/ddos_v2_head.hpp"  // [DDOS-V2-D293]
#include <crypto_transport/contexts.hpp>
#include <filesystem>
#include <reason_codes.hpp>
#include "zmq_handler.hpp"
#include "l2_gate.hpp"     // DEBUG DAY271
#include "contract_validator.h"
#include <spdlog/sinks/stdout_color_sinks.h>
#include <chrono>
#include <algorithm>  // [BRONCE-CLAVE-D310]
#include <cctype>     // [BRONCE-CLAVE-D310]
#include <ctime>      // [BRONCE-CLAVE-D310]
#include <iomanip>    // [BRONCE-CLAVE-D310]
#include <sstream>
#include <unistd.h>
#include <cstdio>

namespace ml_detector {

ZMQHandler::ZMQHandler(
    const DetectorConfig& config,
    std::shared_ptr<ONNXModel> level1_model,
    std::shared_ptr<FeatureExtractor> extractor,
    std::shared_ptr<ml_defender::RansomwareDetector> ransomware_detector,
    std::shared_ptr<ml_defender::TrafficDetector> traffic_detector,
    std::shared_ptr<ml_defender::InternalDetector> internal_detector,
    // DEPRECATED DAY 98 — crypto_manager eliminado (ADR-013)
    const std::string& ruta_config,  // [RUTA-CONFIG-D357]
    std::function<std::string()> bronze_key_provider
)
    : config_(config)
    , level1_model_(level1_model)
    , ransomware_detector_(ransomware_detector)
    , traffic_detector_(traffic_detector)
    , internal_detector_(internal_detector)
    , extractor_(extractor)
    , context_(1)
    , running_(false)
    , last_stats_report_(std::chrono::steady_clock::now())
    , logger_(spdlog::get("ml-detector"))
    , start_time_(std::chrono::system_clock::now())
    // DEPRECATED DAY 98 — crypto_manager ignorado
    , bronze_key_provider_(std::move(bronze_key_provider))  // [BRONCE-CLAVE-D310]
{
    if (!logger_) {
        logger_ = spdlog::stdout_color_mt("zmq-handler");
    }

    logger_->info("🔌 Initializing ZMQ Handler");

    // ADR-013 PHASE 2 — DAY 98: inicializar CryptoTransport via SeedClient
    try {
        seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_config);  // [RUTA-CONFIG-D357]
        seed_client_->load();
        tx_ = std::make_unique<crypto_transport::CryptoTransport>(
            *seed_client_, ml_defender::crypto::CTX_ML_TO_FIREWALL);
        rx_ = std::make_unique<crypto_transport::CryptoTransport>(
            *seed_client_, ml_defender::crypto::CTX_SNIFFER_TO_ML);
        logger_->info("🔐 CryptoTransport inicializado (HKDF-SHA256 + ChaCha20-Poly1305)");
    } catch (const std::exception& e) {
        logger_->error("❌ CryptoTransport init failed: {}", e.what());
        throw;
    }

    // Log detector status
    logger_->info("📊 ML Detectors loaded:");
    if (level1_model_) {  // [HEADS-SWITCH-D305]
        logger_->info("   Level 1: General Attack (ONNX)");
    }
    log_heads_state("arranque");  // [HEADS-SWITCH-D305]
    logger_->info("[HEADS] resumen periodico cada {} s (monitoring.heads_log_interval_seconds)",  // [HEADS-INTERVALO-D305]
                  config_.monitoring.heads_log_interval_seconds);
    logger_->info("[DDOS-V2] cabeza factorizada {}: modelo {} ({}), {} árboles, {} rasgos de flujo, k_ratio={}",  // [DDOS-V2-D293]
                  config_.ml.ddos_v2.enabled ? "ACTIVA" : "DESACTIVADA", ml_defender::ddos_v2::kModelName,
                  ml_defender::ddos_v2::kModelVersion, ml_defender::ddos_v2::kNumTrees,
                  ml_defender::ddos_v2::kNumFeatures, config_.ml.ddos_v2.k_ratio);
    if (ransomware_detector_) {
        logger_->info("   Level 2: Ransomware ({} trees, {} features)",
                     ransomware_detector_->num_trees(), ransomware_detector_->num_features());
    }
    if (traffic_detector_) {
        logger_->info("   Level 3: Traffic ({} trees, {} features)",
                     traffic_detector_->num_trees(), traffic_detector_->num_features());
    }
    if (internal_detector_) {
        logger_->info("   Level 3: Internal ({} trees, {} features)",
                     internal_detector_->num_trees(), internal_detector_->num_features());
    }

    // ZMQ sockets
    try {
        input_socket_ = std::make_unique<zmq::socket_t>(context_, zmq::socket_type::pull);
        int hwm = config_.network.input_socket.high_water_mark;
        input_socket_->set(zmq::sockopt::rcvhwm, hwm);
        input_socket_->set(zmq::sockopt::linger, config_.zmq.connection_settings.linger_ms);

        if (config_.network.input_socket.mode == "connect") {
            logger_->info("   Input: PULL connect {}", config_.network.input_socket.endpoint);
            input_socket_->connect(config_.network.input_socket.endpoint);
        } else {
            logger_->info("   Input: PULL bind {}", config_.network.input_socket.endpoint);
            input_socket_->bind(config_.network.input_socket.endpoint);
        }

        output_socket_ = std::make_unique<zmq::socket_t>(context_, zmq::socket_type::pub);
        hwm = config_.network.output_socket.high_water_mark;
        output_socket_->set(zmq::sockopt::sndhwm, hwm);
        output_socket_->set(zmq::sockopt::linger, config_.zmq.connection_settings.linger_ms);

        if (config_.network.output_socket.mode == "connect") {
            logger_->info("   Output: PUB connect {}", config_.network.output_socket.endpoint);
            output_socket_->connect(config_.network.output_socket.endpoint);
        } else {
            logger_->info("   Output: PUB bind {}", config_.network.output_socket.endpoint);
            output_socket_->bind(config_.network.output_socket.endpoint);
        }

        logger_->info("✅ ZMQ sockets initialized successfully");

    } catch (const zmq::error_t& e) {
        logger_->error("❌ ZMQ initialization failed: {}", e.what());
        throw;
    }

    // DAY 175: CorrelationWriter (zona bronce), firmado con la clave HMAC de /secrets/ml-detector.
    // DAY 201: base_dir desde JSON (DEBT-CONFIG-BRONZE-HARDCODE-001, mitad writer).
    // [BRONCE-CLAVE-D310] el writer se crea siempre; la clave la pone bronze_key_check (aqui y cada intervalo).
    // Sin clave no escribe: nunca bronce sin firma.
    try {
        ml_defender::CorrelationWriterConfig corr_cfg;
        corr_cfg.base_dir         = config_.correlation_writer.base_dir;
        corr_cfg.rotation_seconds = config_.correlation_writer.rotation_seconds;
        correlation_writer_ = std::make_shared<ml_defender::CorrelationWriter>(corr_cfg, logger_);
        logger_->info("[BRONZE-FASTALERT-D296] fast-alerts al bronce: {} (correlation_writer.include_fast_alerts)",
                      config_.correlation_writer.include_fast_alerts ? "SI" : "NO");
        logger_->info("✅ CorrelationWriter initialized (bronce correlation_v1, base_dir={})",
                     corr_cfg.base_dir);
    } catch (const std::exception& e) {
        logger_->error("❌ Failed to initialize CorrelationWriter: {}", e.what());
        correlation_writer_ = nullptr;
    }
    if (correlation_writer_) {
        logger_->info("[BRONCE-CLAVE] clave del bronce: /secrets/ml-detector, comprobada cada {} s "
                      "(bronze_key.check_interval_seconds)", config_.bronze_key.check_interval_seconds);
        bronze_key_check(true);
    }

    // [DDOS-DATASET-D287] dataset DDoS v2 de laboratorio; no depende de la clave HMAC
    if (config_.ddos_dataset_writer.enabled) {
        try {
            ddos_dataset_writer_ = std::make_unique<ml_defender::DdosDatasetWriter>(config_.ddos_dataset_writer.base_dir);
            logger_->info("✅ DdosDatasetWriter initialized ({})", ddos_dataset_writer_->path());
        } catch (const std::exception& e) {
            logger_->error("❌ Failed to initialize DdosDatasetWriter: {}", e.what());
            ddos_dataset_writer_.reset();
        }
    }
}

ZMQHandler::~ZMQHandler() {
    stop();
}

void ZMQHandler::start() {
    if (running_.load()) {
        logger_->warn("ZMQ Handler already running");
        return;
    }

    logger_->info("🚀 Starting ZMQ Handler");
    running_.store(true);
    worker_thread_ = std::make_unique<std::thread>(&ZMQHandler::run, this);
    if (correlation_writer_) {  // [BRONCE-CLAVE-D310] la peticion HTTP de la clave nunca va en el hilo de eventos
        bronze_key_running_.store(true);
        bronze_key_thread_ = std::thread(&ZMQHandler::bronze_key_loop, this);
    }
    logger_->info("✅ ZMQ Handler started");
}

void ZMQHandler::stop() {
    if (!running_.load()) {
        return;
    }

    logger_->info("🛑 Stopping ZMQ Handler...");
    running_.store(false);

    if (worker_thread_ && worker_thread_->joinable()) {
        worker_thread_->join();
    }
    {  // [BRONCE-CLAVE-D310]
        std::lock_guard<std::mutex> lock(bronze_key_mutex_);
        bronze_key_running_.store(false);
    }
    bronze_key_cv_.notify_all();
    if (bronze_key_thread_.joinable()) {
        bronze_key_thread_.join();
    }
    if (input_socket_)  input_socket_->close();
    if (output_socket_) output_socket_->close();

    logger_->info("✅ ZMQ Handler stopped");
}

void ZMQHandler::run() {
    logger_->info("📥 ZMQ Handler loop started");

    auto stats_interval = std::chrono::seconds(config_.monitoring.stats_interval_seconds);
    // [HEADS-INTERVALO-D305] resumen [HEADS] con temporizador propio (monitoring.heads_log_interval_seconds)
    const auto heads_interval = std::chrono::seconds(config_.monitoring.heads_log_interval_seconds);
    auto heads_last = std::chrono::steady_clock::now();
    // [SUMMARY-D285] resumenes siempre visibles cada 10 s (intervalo fijo, independiente de stats_interval)
    constexpr auto kSummaryInterval = std::chrono::seconds(10);
    auto summary_last = std::chrono::steady_clock::now();
    Stats summary_prev = get_stats();
    auto summary_delta = [](uint64_t cur, uint64_t prev) -> uint64_t {
        return cur >= prev ? cur - prev : cur;  // reset_stats(): sin desbordar
    };
    // [PARADA-ORDENADA-D364] al vencer kSummaryInterval y una vez mas al parar: lo contado desde el ultimo no se pierde
    auto escribir_resumenes = [&](std::chrono::steady_clock::time_point now) {
        const auto s = get_stats();
        const auto secs = std::chrono::duration_cast<std::chrono::seconds>(now - summary_last).count();
        const uint64_t d_drop = summary_delta(s.send_failures, summary_prev.send_failures);
        const uint64_t d_rw   = summary_delta(s.detections_ransomware, summary_prev.detections_ransomware);
        const uint64_t d_int  = summary_delta(s.detections_internal, summary_prev.detections_internal);
        const uint64_t d_v2p  = summary_delta(s.ddos_v2_presion, summary_prev.ddos_v2_presion);  // [DDOS-V2-D293]
        const uint64_t d_v2a  = summary_delta(s.ddos_v2_ataque, summary_prev.ddos_v2_ataque);
        const uint64_t d_v2c  = summary_delta(s.ddos_v2_aceptada, summary_prev.ddos_v2_aceptada);  // [DDOS-NIVELES-D371]
        const uint64_t d_v2ca = summary_delta(s.ddos_v2_aceptada_ataque, summary_prev.ddos_v2_aceptada_ataque);
        const uint64_t d_v2s  = summary_delta(s.ddos_v2_sin_estado, summary_prev.ddos_v2_sin_estado);  // [DDOS-ETAPA1-D298]
        if (d_drop > 0) {
            logger_->warn("[ZMQ-DROP-OUT] descartados={} en los últimos {} s (total={})",
                          d_drop, secs, s.send_failures);
        }
        if (d_rw + d_int > 0) {  // [DDOS-V1-RETIRE-D306] sin ddos v1; ddos_v2 tiene su resumen [DDOS-V2]
            logger_->warn("[DETECCIONES] ransomware={} internal={} en los últimos {} s",
                          d_rw, d_int, secs);
        }
        if (d_v2p > 0) {  // [DDOS-V2-D293]
            logger_->warn("[DDOS-V2] bajo_presion={} ataque={} en los últimos {} s (k_ratio={})",
                          d_v2p, d_v2a, secs, config_.ml.ddos_v2.k_ratio);
        }
        if (d_v2c > 0) {  // [DDOS-NIVELES-D371] aparte de [DDOS-V2]: aqui no se actua
            const auto nivel = d_v2ca > 0 ? spdlog::level::warn : spdlog::level::info;
            logger_->log(nivel, "[DDOS-V2-ACEPTADA] eventos={} el_modelo_ve_ataque={} en los últimos {} s: trafico que el "
                         "administrador acepto a esta hora; no se actua. Guia: docs/operaciones/GUIA_OPERACIONES.md "
                         "§DDOS-NIVELES", d_v2c, d_v2ca, secs);
        }
        if (d_v2s > 0) {  // [DDOS-ETAPA1-D298]
            logger_->warn("[DDOS-V2-ANOMALIA] estado_victima_ausente={} en los últimos {} s: eventos sin "
                          "victim_state (campo 16); la cabeza DDoS no puede marcar ataques en ellos. Causas: "
                          "agregador del kernel apagado o sin foto, o sniffer sin el campo 16. Qué hacer: "
                          "docs/operaciones/GUIA_OPERACIONES.md §DDOS-V2-ANOMALIA",
                          d_v2s, secs);  // [DDOS-ESTADO-ARRANQUE-D299]
        }
        summary_prev = s;
        summary_last = now;
    };

    while (running_.load()) {
        try {
            zmq::message_t encrypted_message;
            auto result = input_socket_->recv(encrypted_message, zmq::recv_flags::dontwait);

            if (result) {
                mld_recv_mono_ns_ = mld_mono_now_ns();  // [TIMEBASE-D296] D17: antes de descifrar
                std::string encrypted_data(
                    static_cast<char*>(encrypted_message.data()),
                    encrypted_message.size()
                );

                {
                    std::lock_guard<std::mutex> lock(stats_mutex_);
                    stats_.events_received++;
                }

                try {
                    // ADR-013 PHASE 2 — DAY 98: decrypt + LZ4 decompress
                    std::vector<uint8_t> cipher_bytes(encrypted_data.begin(), encrypted_data.end());
                    auto plain_bytes = rx_->decrypt(cipher_bytes);

                    // LZ4 decompress: cabecera [uint32_t orig_size LE] + datos
                    std::string decompressed;
                    if (plain_bytes.size() > sizeof(uint32_t)) {
                        uint32_t orig_size = 0;
                        std::memcpy(&orig_size, plain_bytes.data(), sizeof(orig_size));
                        decompressed.resize(orig_size);
                        int result = LZ4_decompress_safe(
                            reinterpret_cast<const char*>(plain_bytes.data() + sizeof(uint32_t)),
                            decompressed.data(),
                            static_cast<int>(plain_bytes.size() - sizeof(uint32_t)),
                            static_cast<int>(orig_size)
                        );
                        if (result < 0) {
                            // Sin cabecera LZ4 — asumir sin compresión
                            decompressed = std::string(plain_bytes.begin(), plain_bytes.end());
                        }
                    } else {
                        decompressed = std::string(plain_bytes.begin(), plain_bytes.end());
                    }

                    logger_->trace("🔓 Decrypted: {} → {} bytes", encrypted_data.size(), decompressed.size());
                    process_event(decompressed);

                } catch (const std::exception& e) {
                    logger_->error("❌ Decryption/decompression failed: {}", e.what());
                    std::lock_guard<std::mutex> lock(stats_mutex_);
                    stats_.deserialization_errors++;
                }

            } else {
                std::this_thread::sleep_for(std::chrono::milliseconds(1));
            }

            // Stats report
            auto now = std::chrono::steady_clock::now();
            if (now - last_stats_report_ >= stats_interval) {
                auto stats = get_stats();
                logger_->info("📊 Stats: received={}, processed={}, sent={}, attacks={}, "
                             "errors=(deser:{}, feat:{}, inf:{})",
                             stats.events_received, stats.events_processed, stats.events_sent,
                             stats.attacks_detected, stats.deserialization_errors,
                             stats.feature_extraction_errors, stats.inference_errors);
                last_stats_report_ = now;
            }

            if (now - heads_last >= heads_interval) {  // [HEADS-INTERVALO-D305]
                log_heads_state("periodico");
                heads_last = now;
            }

            // [SUMMARY-D285] solo se imprime si hay algo que contar
            if (now - summary_last >= kSummaryInterval) {
                escribir_resumenes(now);
            }

        } catch (const zmq::error_t& e) {
            if (e.num() == ETERM) break;
            logger_->error("ZMQ error: {}", e.what());
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        } catch (const std::exception& e) {
            logger_->error("Unexpected error: {}", e.what());
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
        }
    }

    escribir_resumenes(std::chrono::steady_clock::now());
    logger_->info("📥 ZMQ Handler loop stopped");
}

void ZMQHandler::process_event(const std::string& message) {
    auto start_time = std::chrono::steady_clock::now();

    try {
        // Deserialization
        protobuf::NetworkSecurityEvent event;
        if (!event.ParseFromString(message)) {
            logger_->error("Failed to deserialize protobuf message");
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.deserialization_errors++;
            return;
        }

        // [TIMEBASE-D296] D17: solo si el evento trae time_context; mutable_time_context() sobre un evento sin el
        // crearia uno vacio con version 0 y el firewall lo clasificaria como 'version' en vez de 'sin_time_context'.
        if (event.has_time_context()) {
            event.mutable_time_context()->set_mld_recv_mono_ns(mld_recv_mono_ns_);
        }

        logger_->debug("📦 Event received: id={}", event.event_id());

        // Contract validation (Day 48)
        static std::atomic<uint64_t> event_counter{0};
        event_counter++;

        int feature_count = mldefender::ContractValidator::count_features(event);
        mldefender::g_contract_stats.record(feature_count);
        mldefender::g_contract_stats.log_progress(event_counter.load());

        static std::atomic<uint64_t> violations_logged{0};
        if (feature_count < 100 && violations_logged.load() < 10) {
            mldefender::ContractValidator::log_missing_features(event, event_counter.load());
            violations_logged++;
        }

        // Fast detector score
        double fast_score   = event.fast_detector_score();
        bool fast_triggered = event.fast_detector_triggered();
        std::string fast_reason = event.fast_detector_reason();

        logger_->debug("🎯 Fast Detector: score={:.4f}, triggered={}, reason={}",
                       fast_score, fast_triggered, fast_reason);

        // [EVENT-KIND-D285] Solo los eventos de flujo traen rasgos; fast alert y ventana
        // ransomware llegan con centinelas y no pasan por level1 ni por las cabezas.
        const bool is_flow_event = (event.event_kind() == protobuf::EVENT_KIND_FLOW);
        // [HEADS-SWITCH-D305] level1 solo si su modelo existe (ml.level1.enabled); apagada: ni rasgos, ni inferencia, ni
        // prediccion/veredicto level1 publicados (antes un label -1 se habria publicado como "ATTACK").
        const bool l1_on = is_flow_event && level1_model_ != nullptr;

        // Level 1: General Attack Detection (ONNX)
        std::vector<float> features_l1;
        if (l1_on) try {  // [EVENT-KIND-D285] level1 solo sobre flujo; [HEADS-SWITCH-D305] y encendida
            features_l1 = extractor_->extract_level1_features(event);
            if (!extractor_->validate_features(features_l1)) {
                logger_->error("Feature validation failed for event {}", event.event_id());
                std::lock_guard<std::mutex> lock(stats_mutex_);
                stats_.feature_extraction_errors++;
                return;
            }
        } catch (const std::exception& e) {
            logger_->error("Level 1 feature extraction failed: {}", e.what());
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.feature_extraction_errors++;
            return;
        }

        int64_t label_l1      = -1;
        float confidence_l1   = 0.0f;

        if (l1_on) try {  // [EVENT-KIND-D285] [HEADS-SWITCH-D305]
            auto [pred_label, pred_confidence] = level1_model_->predict(features_l1);
            label_l1      = pred_label;
            confidence_l1 = pred_confidence;

            logger_->debug("🤖 Level 1: label={} ({}), confidence={:.4f}",
                          label_l1, (label_l1 == 0 ? "BENIGN" : "ATTACK"), confidence_l1);

        } catch (const std::exception& e) {
            logger_->error("Level 1 inference failed: {}", e.what());
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.inference_errors++;
            return;
        }

        // Enrich with Level 1
        auto* ml_analysis  = event.mutable_ml_analysis();
        if (l1_on) {  // [EVENT-KIND-D285] sin level1, sin enriquecer; [HEADS-SWITCH-D305]
            auto* level1_pred  = ml_analysis->mutable_level1_general_detection();
            level1_pred->set_model_name("level1_attack_detector");
            level1_pred->set_model_version("1.0.0");
            level1_pred->set_model_type(protobuf::ModelPrediction::RANDOM_FOREST_GENERAL);
            level1_pred->set_prediction_class(label_l1 == 0 ? "BENIGN" : "ATTACK");
            level1_pred->set_confidence_score(confidence_l1);

            ml_analysis->set_attack_detected_level1(label_l1 == 1);
            ml_analysis->set_level1_confidence(confidence_l1);
        }

        // [DDOS-V2-D293] cabeza DDoS v2 factorizada (docs/ml-heads/bloque1_day293.md): corre en TODO evento de flujo,
        // sin compuerta de level1 (sin veto, DAY272). Etapa 1: victim_rate_ratio >= k_ratio; etapa 2: bosque sobre los
        // 6 rasgos de flujo de ddos_embedded (contrato v2). Decide final_decision (más abajo).
        bool ddos_v2_attack = false;
        int hs_v2_c = -1;      // [DDOS-V1-RETIRE-D306] clase de ddos_v2 para [HEAD-SCORES]; -1 = no evaluada
        double hs_v2_p = 0.0;  // [DDOS-V1-RETIRE-D306] p1 de ddos_v2 para [HEAD-SCORES]
        double ddos_v2_score = 0.0;  // [DDOS-SHADOW-D293] p1 de ddos_v2 si pasa la etapa 1; 0 si no
        if (is_flow_event && config_.ml.ddos_v2.enabled && event.has_network_features() &&
            event.network_features().has_ddos_embedded()) {
            const auto& dv2 = event.network_features().ddos_embedded();
            const ml_defender::ddos_v2::Input in2{dv2.syn_ack_ratio(), dv2.mean_packet_size(), dv2.reflection_signature(),
                                                  dv2.packet_size_entropy(), dv2.flow_packet_count(),
                                                  dv2.flow_completion_rate(), dv2.victim_rate_ratio()};
            // [DDOS-ETAPA1-D298] la etapa 1 consume el estado de la victima del sniffer
            static_assert(static_cast<int>(ml_defender::ddos_v2::EstadoVictima::Frio) == protobuf::VICTIM_STATE_COLD &&
                          static_cast<int>(ml_defender::ddos_v2::EstadoVictima::Normal) == protobuf::VICTIM_STATE_NORMAL &&
                          static_cast<int>(ml_defender::ddos_v2::EstadoVictima::BajoPresion) ==
                              protobuf::VICTIM_STATE_UNDER_PRESSURE &&
                          static_cast<int>(ml_defender::ddos_v2::EstadoVictima::Aceptada) == protobuf::VICTIM_STATE_ACCEPTED &&
                          static_cast<int>(ml_defender::ddos_v2::EstadoVictima::Desconocido) == protobuf::VICTIM_STATE_UNKNOWN,
                          "EstadoVictima desalineado con protobuf::VictimState");
            const auto ev2 = static_cast<ml_defender::ddos_v2::EstadoVictima>(static_cast<int>(dv2.victim_state()));
            const auto r2 = ml_defender::ddos_v2::evaluate(in2, config_.ml.ddos_v2.k_ratio, ev2);
            ddos_v2_attack = ml_defender::ddos_v2::actua(r2, ev2);
            const bool aceptada = ev2 == ml_defender::ddos_v2::EstadoVictima::Aceptada;  // [DDOS-NIVELES-D371]
            ddos_v2_score = r2.stage1 ? r2.p1 : 0.0;  // [DDOS-SHADOW-D293]
            hs_v2_c = static_cast<int>(r2.clase);  // [DDOS-V1-RETIRE-D306]
            hs_v2_p = static_cast<double>(r2.p1);
            auto* p2 = ml_analysis->add_level2_specialized_predictions();
            p2->set_model_name(ml_defender::ddos_v2::kModelName);
            p2->set_model_version(ml_defender::ddos_v2::kModelVersion);
            p2->set_model_type(protobuf::ModelPrediction::RANDOM_FOREST_DDOS);
            p2->set_prediction_class(r2.clase == 1 ? (aceptada ? "DDOS_ACCEPTED" : "DDOS") : (r2.stage1 ? "NORMAL" : "NO_PRESSURE"));
            p2->set_confidence_score(static_cast<float>(r2.p1));
            if (dv2.victim_state() == protobuf::VICTIM_STATE_UNKNOWN) {  // [DDOS-ETAPA1-D298] etapa 1 antigua
                std::lock_guard<std::mutex> lock(stats_mutex_);
                stats_.ddos_v2_sin_estado++;
            }
            if (aceptada) {
                std::lock_guard<std::mutex> lock(stats_mutex_);
                stats_.ddos_v2_aceptada++;
                if (r2.clase == 1) stats_.ddos_v2_aceptada_ataque++;
            } else if (r2.stage1) {
                std::lock_guard<std::mutex> lock(stats_mutex_);
                stats_.ddos_v2_presion++;
                if (ddos_v2_attack) {
                    stats_.ddos_v2_ataque++;
                }
            }
            logger_->debug("🤖 DDoS-v2: etapa1={} estado={} ratio={:.3f} p1={:.4f} clase={} event={}",
                           r2.stage1, static_cast<int>(dv2.victim_state()), dv2.victim_rate_ratio(), r2.p1, r2.clase,
                           event.event_id());
        }

        // Dual-Score Architecture
        // [EVENT-KIND-D285] sin rasgos de flujo el ML no se evalua: 0 (no 1 - 0 = 1)
        double ml_score    = !l1_on ? 0.0  // [HEADS-SWITCH-D305] level1 apagada: tampoco hay ML que puntuar
                           : (label_l1 == 1 ? confidence_l1 : (1.0 - confidence_l1));
        event.set_ml_detector_score(ml_score);

        double final_score = std::max(fast_score, ml_score);
        // [DDOS-SHADOW-D293] opción (b): overall_threat_score = p1 de ddos_v2, coherente con final_decision. La puntuación
        // dual sigue en final_score solo para usos internos (log, veredicto MALICIOUS/BENIGN).
        event.set_overall_threat_score(ddos_v2_score);

        double score_divergence = std::abs(fast_score - ml_score);

        if (!l1_on) {  // [EVENT-KIND-D285] sin ML que comparar: autoridad del fast; [HEADS-SWITCH-D305] idem con level1 apagada
            event.set_authoritative_source(protobuf::DETECTOR_SOURCE_FAST_ONLY);
        } else if (score_divergence > config_.scoring.divergence_warn_threshold) {
            event.set_authoritative_source(protobuf::DETECTOR_SOURCE_DIVERGENCE);
            logger_->debug("⚠️  Score divergence: fast={:.4f}, ml={:.4f}, diff={:.4f}",  // [LOG-VERBOSE-D285]
                          fast_score, ml_score, score_divergence);
        } else if (fast_triggered && ml_score > 0.5) {
            event.set_authoritative_source(protobuf::DETECTOR_SOURCE_CONSENSUS);
        } else if (fast_score > ml_score) {
            event.set_authoritative_source(protobuf::DETECTOR_SOURCE_FAST_PRIORITY);
        } else {
            event.set_authoritative_source(protobuf::DETECTOR_SOURCE_ML_PRIORITY);
        }

        auto* metadata = event.mutable_decision_metadata();
        metadata->set_score_divergence(score_divergence);
        metadata->set_confidence_level(std::min(fast_score, ml_score));

        logger_->debug("[DUAL-SCORE] event={}, fast={:.4f}, ml={:.4f}, final={:.4f}, source={}, div={:.4f}",  // [LOG-VERBOSE-D285]
                      event.event_id(), fast_score, ml_score, final_score,
                      protobuf::DetectorSource_Name(event.authoritative_source()),
                      score_divergence);

        // [DDOS-VWIN-D279:ML-LOG] senal agregada por victima (kernel). SOLO observacion:
        // no entra en ninguna cabeza ni en final_score (DAY279, paso 1 de la opcion a).
        if (event.has_victim_window()) {
            const auto& vw = event.victim_window();
            logger_->debug("[VICTIM-WINDOW] event={}, victim={}, proto={}, d_pkts={}, d_bytes={}, window_ms={}, seq={}, age_ms={}",  // [LOG-VERBOSE-D285]
                          event.event_id(), vw.victim_ip(), vw.protocol(), vw.d_pkts(), vw.d_bytes(),
                          vw.window_ms(), vw.window_seq(), vw.snapshot_age_ms());
        } else {
            logger_->debug("[VICTIM-WINDOW] event={}, absent", event.event_id());  // [LOG-VERBOSE-D285]
        }

        event.set_final_classification(
            final_score >= config_.scoring.malicious_threshold ? "MALICIOUS" : "BENIGN"
        );

        // Provenance (ADR-002)
        auto* provenance = event.mutable_provenance();
        bool sniffer_verdict_exists = (provenance->verdicts_size() > 0);

        if (sniffer_verdict_exists) {
            logger_->debug("📊 Provenance: Sniffer verdict exists, adding ML verdict");
        }

        if (l1_on) {  // [EVENT-KIND-D285] sin level1, sin veredicto RF; [HEADS-SWITCH-D305]
            auto* rf_verdict = provenance->add_verdicts();
            rf_verdict->set_engine_name("random-forest-level1");
            rf_verdict->set_classification(label_l1 == 0 ? "Benign" : "Attack");
            rf_verdict->set_confidence(confidence_l1);
            rf_verdict->set_reason_code(
                label_l1 == 1
                    ? ml_defender::to_string(ml_defender::ReasonCode::STAT_ANOMALY)
                    : ml_defender::to_string(ml_defender::ReasonCode::UNKNOWN)
            );
            rf_verdict->set_timestamp_ns(
                static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(
                    std::chrono::system_clock::now().time_since_epoch()
                ).count())
            );
        }

        float discrepancy = 0.0f;
        if (sniffer_verdict_exists) {
            const auto& sniffer_v = provenance->verdicts(0);
            discrepancy = std::abs(sniffer_v.confidence() - static_cast<float>(ml_score));
            logger_->debug("📊 Provenance discrepancy: sniffer={:.4f}, ml={:.4f}, diff={:.4f}",
                          sniffer_v.confidence(), ml_score, discrepancy);
        }

        provenance->set_discrepancy_score(discrepancy);
        provenance->set_global_timestamp_ns(
            static_cast<uint64_t>(std::chrono::duration_cast<std::chrono::nanoseconds>(
                std::chrono::system_clock::now().time_since_epoch()
            ).count())
        );
        // [DDOS-V2-D293] final_decision = SOLO la cabeza DDoS v2 (única certificada; DAY285: las cabezas no arregladas
        // no cuentan). La puntuación dual (fast + level1) sigue en overall_threat_score, sin decidir.
        provenance->set_final_decision(ddos_v2_attack ? "DROP" : "ALLOW");

        if (score_divergence > config_.scoring.divergence_warn_threshold) {
            provenance->set_discrepancy_reason(
                "Fast detector and ML detector disagree (divergence: " +
                std::to_string(score_divergence) + ")"
            );
        }

        // DAY 175: zona bronce correlation_v1 — punto UNICO de escritura del bronce.
        if (correlation_writer_ && !event.network_features().community_id().empty() &&
            (event.event_kind() != protobuf::EVENT_KIND_FAST_ALERT ||
             config_.correlation_writer.include_fast_alerts)) {  // [BRONZE-FASTALERT-D296]
            correlation_writer_->write_record(event);
        }

        // Level 2 & 3: Specialized detectors (si Level 1 detectó ATTACK)
        // [HEAD-SCORES-D282] clase:puntuacion por cabeza; -1 = no evaluada
        int hs_ransom_c = -1, hs_traffic_c = -1, hs_internal_c = -1;  // [DDOS-V1-RETIRE-D306] sin ddos v1
        double hs_ransom_p = 0.0, hs_traffic_p = 0.0, hs_internal_p = 0.0;
        // [EVENT-KIND-D285] sin rasgos de flujo la compuerta nunca abre, ni con FORCE_ALL_HEADS
        const bool hs_gate = is_flow_event &&
                             l2_gate_open(force_all_heads_, label_l1, confidence_l1, config_.ml.level1.threshold);
        if (hs_gate) {
            event.set_threat_category("ATTACK");

            {
                std::lock_guard<std::mutex> lock(stats_mutex_);
                stats_.attacks_detected++;
            }

            // Level 2: Ransomware
            if (ransomware_detector_ && config_.ml.level2.ransomware.enabled) {
                try {
                    logger_->debug("🔍 Running Level 2 Ransomware classification...");

                    if (!event.has_network_features()) {
                        logger_->error("❌ Event {} missing network_features, skipping Ransomware",
                                      event.event_id());
                    } else {
                        const auto& nf = event.network_features();

                        std::vector<float> ransomware_features_vec;
                        try {
                            ransomware_features_vec = extractor_->extract_level2_ransomware_features(nf);
                            if (ransomware_features_vec.size() != 10) {
                                throw std::runtime_error("Invalid Ransomware feature count");
                            }
                            logger_->debug("   Ransomware Features: entropy={:.3f}, io={:.3f}, resource={:.3f}",
                                          ransomware_features_vec[1], ransomware_features_vec[0],
                                          ransomware_features_vec[2]);
                        } catch (const std::exception& e) {
                            logger_->error("❌ Ransomware feature extraction failed: {}", e.what());
                            std::lock_guard<std::mutex> lock(stats_mutex_);
                            stats_.feature_extraction_errors++;
                            throw;
                        }

                        ml_defender::RansomwareDetector::Features ransomware_features{
                            .io_intensity         = ransomware_features_vec[0],
                            .entropy              = ransomware_features_vec[1],
                            .resource_usage       = ransomware_features_vec[2],
                            .network_activity     = ransomware_features_vec[3],
                            .file_operations      = ransomware_features_vec[4],
                            .process_anomaly      = ransomware_features_vec[5],
                            .temporal_pattern     = ransomware_features_vec[6],
                            .access_frequency     = ransomware_features_vec[7],
                            .data_volume          = ransomware_features_vec[8],
                            .behavior_consistency = ransomware_features_vec[9]
                        };

                        auto ransomware_result = ransomware_detector_->predict(ransomware_features);
                        hs_ransom_c = static_cast<int>(ransomware_result.class_id); hs_ransom_p = ransomware_result.ransomware_prob;
                        logger_->debug("🤖 Ransomware: class={} ({}), conf={:.4f}",
                                      ransomware_result.class_id,
                                      (ransomware_result.class_id == 0 ? "BENIGN" : "RANSOMWARE"),
                                      ransomware_result.probability);

                        auto* level2_ransomware_pred = ml_analysis->add_level2_specialized_predictions();
                        level2_ransomware_pred->set_model_name("ransomware_detector_embedded_cpp20");
                        level2_ransomware_pred->set_model_version("1.0.0");
                        level2_ransomware_pred->set_model_type(protobuf::ModelPrediction::RANDOM_FOREST_RANSOMWARE);
                        level2_ransomware_pred->set_prediction_class(
                            ransomware_result.class_id == 0 ? "BENIGN" : "RANSOMWARE"
                        );
                        level2_ransomware_pred->set_confidence_score(ransomware_result.ransomware_prob);

                        if (ransomware_result.is_ransomware(config_.ml.level2.ransomware.threshold)) {
                            event.set_threat_category("RANSOMWARE");
                            ml_analysis->set_final_threat_classification("RANSOMWARE");
                            { std::lock_guard<std::mutex> lock(stats_mutex_); stats_.detections_ransomware++; }  // [SUMMARY-D285]
                            logger_->debug("🔴 RANSOMWARE ATTACK: event={}, L1={:.2f}%, L2={:.2f}%, entropy={:.3f}",  // [LOG-VERBOSE-D285]
                                         event.event_id(), confidence_l1 * 100,
                                         ransomware_result.ransomware_prob * 100,
                                         ransomware_features_vec[1]);
                        }
                    }
                } catch (const std::exception& e) {
                    logger_->error("❌ Level 2 Ransomware processing failed: {}", e.what());
                    std::lock_guard<std::mutex> lock(stats_mutex_);
                    stats_.inference_errors++;
                }
            }

            // Level 3: Traffic Classification
            if (traffic_detector_ && config_.ml.level3.web.enabled) {
                try {
                    logger_->debug("🔍 Running Level 3 Traffic classification...");

                    if (!event.has_network_features()) {
                        logger_->error("❌ Event {} missing network_features, skipping Traffic",
                                      event.event_id());
                    } else {
                        const auto& nf = event.network_features();

                        std::vector<float> traffic_features_vec;
                        try {
                            traffic_features_vec = extractor_->extract_level3_traffic_features(nf);
                            if (traffic_features_vec.size() != 10) {
                                throw std::runtime_error("Invalid Traffic feature count");
                            }
                        } catch (const std::exception& e) {
                            logger_->error("❌ Traffic feature extraction failed: {}", e.what());
                            std::lock_guard<std::mutex> lock(stats_mutex_);
                            stats_.feature_extraction_errors++;
                            throw;
                        }

                        ml_defender::TrafficDetector::Features traffic_features{
                            .packet_rate           = traffic_features_vec[0],
                            .connection_rate       = traffic_features_vec[1],
                            .tcp_udp_ratio         = traffic_features_vec[2],
                            .avg_packet_size       = traffic_features_vec[3],
                            .port_entropy          = traffic_features_vec[4],
                            .flow_duration_std     = traffic_features_vec[5],
                            .src_ip_entropy        = traffic_features_vec[6],
                            .dst_ip_concentration  = traffic_features_vec[7],
                            .protocol_variety      = traffic_features_vec[8],
                            .temporal_consistency  = traffic_features_vec[9]
                        };

                        auto traffic_result = traffic_detector_->predict(traffic_features);
                        hs_traffic_c = static_cast<int>(traffic_result.class_id); hs_traffic_p = traffic_result.probability;
                        logger_->debug("🤖 Traffic: class={} ({}), conf={:.4f}",
                                      traffic_result.class_id,
                                      (traffic_result.class_id == 0 ? "INTERNET" : "INTERNAL"),
                                      traffic_result.probability);

                        auto* level3_traffic_pred = ml_analysis->add_level3_specialized_predictions();
                        level3_traffic_pred->set_model_name("traffic_detector_embedded_cpp20");
                        level3_traffic_pred->set_model_version("1.0.0");
                        level3_traffic_pred->set_prediction_class(
                            traffic_result.class_id == 0 ? "INTERNET" : "INTERNAL"
                        );
                        level3_traffic_pred->set_confidence_score(traffic_result.probability);

                        // Level 3: Internal
                        if (traffic_result.is_internal(config_.ml.level3.web.threshold) &&
                            internal_detector_ && config_.ml.level3.internal.enabled) {

                            try {
                                logger_->debug("🔍 Running Level 3 Internal analysis...");

                                std::vector<float> internal_features_vec;
                                try {
                                    internal_features_vec = extractor_->extract_level3_internal_features(nf);
                                    if (internal_features_vec.size() != 10) {
                                        throw std::runtime_error("Invalid Internal feature count");
                                    }
                                } catch (const std::exception& e) {
                                    logger_->error("❌ Internal feature extraction failed: {}", e.what());
                                    std::lock_guard<std::mutex> lock(stats_mutex_);
                                    stats_.feature_extraction_errors++;
                                    throw;
                                }

                                ml_defender::InternalDetector::Features internal_features{
                                    .internal_connection_rate  = internal_features_vec[0],
                                    .service_port_consistency  = internal_features_vec[1],
                                    .protocol_regularity       = internal_features_vec[2],
                                    .packet_size_consistency   = internal_features_vec[3],
                                    .connection_duration_std   = internal_features_vec[4],
                                    .lateral_movement_score    = internal_features_vec[5],
                                    .service_discovery_patterns = internal_features_vec[6],
                                    .data_exfiltration_indicators = internal_features_vec[7],
                                    .temporal_anomaly_score    = internal_features_vec[8],
                                    .access_pattern_entropy    = internal_features_vec[9]
                                };

                                auto internal_result = internal_detector_->predict(internal_features);
                                hs_internal_c = static_cast<int>(internal_result.class_id); hs_internal_p = internal_result.suspicious_prob;
                                logger_->debug("🤖 Internal: class={} ({}), conf={:.4f}",
                                              internal_result.class_id,
                                              (internal_result.class_id == 0 ? "BENIGN" : "SUSPICIOUS"),
                                              internal_result.probability);

                                auto* level3_internal_pred = ml_analysis->add_level3_specialized_predictions();
                                level3_internal_pred->set_model_name("internal_detector_embedded_cpp20");
                                level3_internal_pred->set_model_version("1.0.0");
                                level3_internal_pred->set_prediction_class(
                                    internal_result.class_id == 0 ? "BENIGN" : "SUSPICIOUS"
                                );
                                level3_internal_pred->set_confidence_score(internal_result.suspicious_prob);

                                if (internal_result.is_suspicious(config_.ml.level3.internal.threshold)) {
                                    event.set_threat_category("SUSPICIOUS_INTERNAL");
                                    ml_analysis->set_final_threat_classification("SUSPICIOUS_INTERNAL");
                                    { std::lock_guard<std::mutex> lock(stats_mutex_); stats_.detections_internal++; }  // [SUMMARY-D285]
                                    logger_->debug("🔴 SUSPICIOUS INTERNAL ACTIVITY: event={}, "  // [LOG-VERBOSE-D285]
                                                 "lateral_movement={:.3f}, exfiltration={:.3f}, conf={:.2f}%",
                                                 event.event_id(),
                                                 internal_features_vec[5],
                                                 internal_features_vec[7],
                                                 internal_result.suspicious_prob * 100);
                                }

                            } catch (const std::exception& e) {
                                logger_->error("❌ Level 3 Internal processing failed: {}", e.what());
                                std::lock_guard<std::mutex> lock(stats_mutex_);
                                stats_.inference_errors++;
                            }
                        }
                    }
                } catch (const std::exception& e) {
                    logger_->error("❌ Level 3 Traffic processing failed: {}", e.what());
                    std::lock_guard<std::mutex> lock(stats_mutex_);
                    stats_.inference_errors++;
                }
            }

        } else if (is_flow_event) {  // [EVENT-KIND-D285] fast alert / ventana: conserva la categoria del sniffer
            event.set_threat_category("NORMAL");
        }

        if (logger_->should_log(spdlog::level::debug)) {  // [LOG-VERBOSE-D285] sin coste si no hay verbose
            auto hs_fmt = [](int c, double p) -> std::string {
                if (c < 0) return std::string("na");
                char b[32]; std::snprintf(b, sizeof(b), "%d:%.4f", c, p); return std::string(b);
            };
            logger_->debug("[HEAD-SCORES] event={}, src={}:{}, dst={}:{}, gate={}, l1={}:{:.4f}, fast={:.4f}, ddos_v2={}, ransom={}, traffic={}, internal={}, cat={}",  // [LOG-VERBOSE-D285]
                          event.event_id(),
                  event.network_features().source_ip(), event.network_features().source_port(),
                  event.network_features().destination_ip(), event.network_features().destination_port(),
                  hs_gate ? 1 : 0, label_l1, confidence_l1, fast_score,
                          hs_fmt(hs_v2_c, hs_v2_p), hs_fmt(hs_ransom_c, hs_ransom_p),
                          hs_fmt(hs_traffic_c, hs_traffic_p), hs_fmt(hs_internal_c, hs_internal_p),
                          event.threat_category());
        }
        if (ddos_dataset_writer_) {  // [DDOS-DATASET-D287] cada evento una vez, sin depender de VERBOSE
            ddos_dataset_writer_->write(event);  // [DDOS-V1-RETIRE-D306] old_ddos_* = -1 (cabeza v1 retirada)
        }
        if (logger_->should_log(spdlog::level::debug)) {  // [DDOS-V2-D286] contrato v2 tal como llega del sniffer (observacion)
            const auto& dv = event.network_features().ddos_embedded();
            logger_->debug("[DDOS-V2] event={}, src={}:{}, dst={}:{}, syn_ack={:.3f}, mean_size={:.1f}, refl={:.0f}, entropy={:.3f}, pkts={:.0f}, completion={:.2f}, vratio={:.3f}, vpps={:.1f}",
                           event.event_id(),
                           event.network_features().source_ip(), event.network_features().source_port(),
                           event.network_features().destination_ip(), event.network_features().destination_port(),
                           dv.syn_ack_ratio(), dv.mean_packet_size(), dv.reflection_signature(),
                           dv.packet_size_entropy(), dv.flow_packet_count(), dv.flow_completion_rate(),
                           dv.victim_rate_ratio(), dv.victim_pps());
        }
        // ADR-012 PHASE 2d — invoke plugins post-inferencia (Consejo DAY 111)
        if (plugin_loader_ != nullptr && plugin_loader_->loaded_count() > 0) {  // [WRITERS-D285] sin plugins: sin serializar
            std::string serialized = event.SerializeAsString();
            MessageContext ctx{};
            ctx.payload     = reinterpret_cast<const uint8_t*>(serialized.data());
            ctx.payload_len = serialized.size();
            ctx.mode        = PLUGIN_MODE_NORMAL;
            ctx.result_code = 0;
            // IPs son strings en protobuf — usar 0 (payload contiene el evento completo)
            ctx.src_ip      = 0;
            ctx.dst_ip      = 0;
            ctx.src_port    = static_cast<uint16_t>(event.network_features().source_port());
            ctx.dst_port    = static_cast<uint16_t>(event.network_features().destination_port());
            ctx.protocol    = static_cast<uint8_t>(event.network_features().protocol_number());
            ctx.direction   = 0;
            ctx.nonce       = nullptr;
            ctx.tag         = nullptr;
            memset(ctx.annotation, 0, sizeof(ctx.annotation));
            memset(ctx.reserved,   0, sizeof(ctx.reserved));
            plugin_loader_->invoke_all(ctx);
            if (ctx.result_code != 0) {
                logger_->warn("[plugin-loader] plugin returned error={} — dropping event {}",
                              ctx.result_code, event.event_id());
                return;
            }
        }
        // Send enriched event
        // [TIMEBASE-D296] D17: sello de envio justo antes de serializar (serializacion+cifrado+envio -> tramo mld_fw)
        if (event.has_time_context()) {
            event.mutable_time_context()->set_mld_send_mono_ns(mld_mono_now_ns());
        }
        send_enriched_event(event);

        // Stats
        auto end_time    = std::chrono::steady_clock::now();
        auto duration_ms = std::chrono::duration<double, std::milli>(end_time - start_time).count();

        {
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.events_processed++;
            stats_.avg_processing_time_ms =
                (stats_.avg_processing_time_ms * static_cast<double>(stats_.events_processed - 1) + duration_ms) /
                static_cast<double>(stats_.events_processed);
        }

        if (label_l1 == 1) {
            logger_->debug("🚨 ATTACK: event={}, L1_conf={:.2f}%, processing={:.2f}ms",  // [LOG-VERBOSE-D285]
                         event.event_id(), confidence_l1 * 100, duration_ms);
        } else {
            logger_->debug("✅ BENIGN: event={}, confidence={:.2f}%, processing={:.2f}ms",
                          event.event_id(), confidence_l1 * 100, duration_ms);
        }

    } catch (const std::exception& e) {
        logger_->error("Failed to process event: {}", e.what());
    }
}

void ZMQHandler::send_enriched_event(const protobuf::NetworkSecurityEvent& event) {
    try {
        // DAY 75: Defensive null guards — ADR-013 PHASE 2
        if (!tx_) {
            logger_->error("[DAY98] send_enriched_event: CryptoTransport tx_ NULL — dropping {}", event.event_id());
            return;
        }
        if (!output_socket_) {
            logger_->error("[DAY75] send_enriched_event: output_socket_ NULL — dropping {}", event.event_id());
            return;
        }
        std::string serialized;
        if (!event.SerializeToString(&serialized)) {
            logger_->error("Failed to serialize enriched event {}", event.event_id());
            return;
        }

        // ADR-013 PHASE 2 — LZ4 + CryptoTransport
        std::vector<uint8_t> to_encrypt;
        {
            int orig_size = static_cast<int>(serialized.size());
            int max_compressed = LZ4_compressBound(orig_size);
            std::vector<uint8_t> compressed(sizeof(uint32_t) + static_cast<size_t>(max_compressed));
            uint32_t orig_le = static_cast<uint32_t>(orig_size);
            std::memcpy(compressed.data(), &orig_le, sizeof(orig_le));
            int compressed_size = LZ4_compress_default(
                serialized.data(),
                reinterpret_cast<char*>(compressed.data() + sizeof(uint32_t)),
                orig_size, max_compressed
            );
            if (compressed_size > 0) {
                compressed.resize(sizeof(uint32_t) + static_cast<size_t>(compressed_size));
                to_encrypt = std::move(compressed);
            } else {
                to_encrypt = std::vector<uint8_t>(serialized.begin(), serialized.end());
            }
        }
        auto encrypted = tx_->encrypt(to_encrypt, 0);  // FASE 3: epoch_id=0 hasta FASE 4

        logger_->trace("🔒 Encrypted: {} → {} bytes", serialized.size(), encrypted.size());

        zmq::message_t message(encrypted.size());
        memcpy(message.data(), encrypted.data(), encrypted.size());

        auto result = output_socket_->send(message, zmq::send_flags::dontwait);

        if (result) {
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.events_sent++;
            logger_->debug("📤 Event sent: id={}, encrypted_size={} bytes",
                          event.event_id(), encrypted.size());
        } else {
            std::lock_guard<std::mutex> lock(stats_mutex_);
            stats_.send_failures++;  // [SUMMARY-D285] resumido cada 10 s en run()
            logger_->debug("Failed to send event {} (queue full?)", event.event_id());
        }

    } catch (const zmq::error_t& e) {
        logger_->error("ZMQ send error: {}", e.what());
    } catch (const std::exception& e) {
        logger_->error("Encryption/send error: {}", e.what());
    }
}

ZMQHandler::Stats ZMQHandler::get_stats() const {
    std::lock_guard<std::mutex> lock(stats_mutex_);
    return stats_;
}

void ZMQHandler::reset_stats() {
    std::lock_guard<std::mutex> lock(stats_mutex_);
    stats_ = Stats{};
    last_stats_report_ = std::chrono::steady_clock::now();
    logger_->info("📊 Stats reset");
}

void ZMQHandler::log_periodic_stats() {
    double memory_mb = get_memory_usage_mb();
    auto stats = get_stats();
    logger_->info("📈 Periodic Stats - Memory: {:.1f} MB, Events: {} received, {} processed",
                  memory_mb, stats.events_received, stats.events_processed);
}

void ZMQHandler::periodic_health_check() {
    double memory_mb = get_memory_usage_mb();
    auto uptime_s = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now() - start_time_
    ).count();

    logger_->info("🧠 ML Detector Health - Memory: {:.1f} MB, Uptime: {}s", memory_mb, uptime_s);

    if (memory_mb > config_.monitoring.alerts.max_memory_usage_mb) {
        logger_->warn("⚠️  High memory usage: {:.1f} MB", memory_mb);
    }
}

void ZMQHandler::start_memory_monitoring() {
    memory_monitor_running_ = true;
    memory_monitor_thread_ = std::thread(&ZMQHandler::memory_monitor_loop, this);
    logger_->info("📊 Memory monitoring started");
}

void ZMQHandler::stop_memory_monitoring() {
    memory_monitor_running_ = false;
    if (memory_monitor_thread_.joinable()) {
        memory_monitor_thread_.join();
    }
    logger_->info("📊 Memory monitoring stopped");
}

void ZMQHandler::memory_monitor_loop() {
    while (memory_monitor_running_) {
        FILE* file = fopen("/proc/self/statm", "r");
        if (file) {
            long pages = 0;
            if (fscanf(file, "%*d %ld", &pages) == 1) {
                long page_size = sysconf(_SC_PAGESIZE);
                current_memory_mb_.store(compute_memory_mb(pages, page_size)); // F17 ADR-037
            }
            fclose(file);
        }
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
}

// [HEADS-SWITCH-D305] estado EFECTIVO de cada cabeza (no solo el JSON: una cabeza encendida cuyo detector no se pudo
// construir sale OFF). Siempre visible, sin verbose: al arrancar y en cada informe de estadisticas.
void ZMQHandler::log_heads_state(const char* momento) const {
    const bool l1 = level1_model_ != nullptr;
    const bool v2 = config_.ml.ddos_v2.enabled;
    const bool rw = ransomware_detector_ && config_.ml.level2.ransomware.enabled;
    const bool tr = traffic_detector_ && config_.ml.level3.web.enabled;
    const bool in = internal_detector_ && config_.ml.level3.internal.enabled;
    auto s = [](bool b) { return b ? "ON" : "OFF"; };
    std::string nota;
    if (!l1 && !v2 && !(force_all_heads_ && (rw || tr || in))) {  // [DDOS-V1-RETIRE-D306]
        nota = " | TODAS APAGADAS: sin clasificacion, final_decision=ALLOW (el bronce se sigue escribiendo)";
    } else if (!l1 && !force_all_heads_ && (rw || tr || in)) {
        nota = " | AVISO: ransomware/traffic/internal solo corren tras level1=ATTACK; con level1 OFF no se evaluan";
    }
    logger_->warn("[HEADS] ({}) level1={} ddos_v2={} ransomware={} traffic={} internal={} force_all_heads={}{}",
                  momento, s(l1), s(v2), s(rw), s(tr), s(in), s(force_all_heads_), nota);
}

double ZMQHandler::get_memory_usage_mb() {
    return current_memory_mb_.load();
}


// ============================================================================
// [BRONCE-CLAVE-D310] clave del bronce (decisiones de Alonso DAY310: D3, E1, E2, F2, F3)
// ============================================================================
namespace {
std::string bk_hora(std::chrono::system_clock::time_point t) {
    const std::time_t tt = std::chrono::system_clock::to_time_t(t);
    std::tm tm{};
    localtime_r(&tt, &tm);
    std::ostringstream ss;
    ss << std::put_time(&tm, "%Y-%m-%d %H:%M:%S");
    return ss.str();
}
long long bk_segundos(std::chrono::system_clock::duration d) {
    return static_cast<long long>(std::chrono::duration_cast<std::chrono::seconds>(d).count());
}
bool bk_es_clave(const std::string& hex) {
    return hex.size() == 64 &&
           std::all_of(hex.begin(), hex.end(), [](char c) { return std::isxdigit(static_cast<unsigned char>(c)) != 0; });
}
}  // namespace

void ZMQHandler::bronze_key_check(bool arranque) {
    if (!correlation_writer_) return;
    const auto ahora = std::chrono::system_clock::now();
    std::string hex;
    try {
        if (bronze_key_provider_) hex = bronze_key_provider_();
    } catch (const std::exception& e) {
        hex.clear();
        logger_->error("[BRONCE-CLAVE] fallo al pedir la clave al etcd-server: {}", e.what());
    }

    if (!bk_es_clave(hex)) {
        if (!correlation_writer_->has_key()) {
            // D3: sin clave no hay bronce. La clasificacion y el firewall siguen; el grafo tiene un hueco.
            if (!bk_sin_clave_) {
                bk_sin_clave_ = true;
                bk_sin_clave_desde_ = ahora;
                bk_sin_clave_base_ = correlation_writer_->get_stats().records_sin_clave;
            }
            const uint64_t sin_bronce = correlation_writer_->get_stats().records_sin_clave - bk_sin_clave_base_;
            logger_->critical("[BRONCE-SIN-CLAVE] el etcd-server no entrega la clave HMAC del bronce (/secrets/ml-detector) "
                              "desde {} ({} s): {} eventos sin bronce. La clasificacion y el envio al firewall siguen; al "
                              "grafo no llega nada de aRGus hasta recuperar la clave (nunca se escribe bronce sin firma). "
                              "Que hacer: comprobar el etcd-server (make pipeline-status; /vagrant/logs/lab/etcd-server.log)",
                              bk_hora(bk_sin_clave_desde_), bk_segundos(ahora - bk_sin_clave_desde_), sin_bronce);
        } else {
            // F2: la clave vigente sigue valiendo aunque el etcd-server no conteste: se sigue firmando con ella.
            if (!bk_sin_confirmar_) {
                bk_sin_confirmar_ = true;
                bk_sin_confirmar_desde_ = ahora;
            }
            logger_->warn("[BRONCE-CLAVE-SIN-CONFIRMAR] el etcd-server no responde desde {} ({} s en modo extendido): se "
                          "sigue firmando el bronce con la clave vigente (huella {}). Si al volver trae otra clave, se "
                          "cerrara el segmento abierto y se firmara con la nueva",
                          bk_hora(bk_sin_confirmar_desde_), bk_segundos(ahora - bk_sin_confirmar_desde_), bk_huella_);
        }
        return;
    }

    std::string cerrado;
    const auto r = correlation_writer_->set_key(hex, &cerrado);
    const std::string huella = ml_defender::CorrelationWriter::fingerprint(hex);
    if (bk_sin_confirmar_) {
        logger_->warn("[BRONCE-CLAVE-CONFIRMADA] el etcd-server vuelve a responder tras {} s en modo extendido (desde {} "
                      "hasta {}); entrega {} (huella {})",
                      bk_segundos(ahora - bk_sin_confirmar_desde_), bk_hora(bk_sin_confirmar_desde_), bk_hora(ahora),
                      r == ml_defender::CorrelationWriter::KeyChange::Igual ? "la misma clave" : "otra clave", huella);
        bk_sin_confirmar_ = false;
    }
    switch (r) {
        case ml_defender::CorrelationWriter::KeyChange::Primera:
            if (bk_sin_clave_) {
                const uint64_t sin_bronce = correlation_writer_->get_stats().records_sin_clave - bk_sin_clave_base_;
                logger_->warn("[BRONCE-CLAVE-RECUPERADA] clave HMAC del bronce recibida (huella {}) tras {} s sin clave: "
                              "hueco del grafo de {} a {}, {} eventos sin bronce",
                              huella, bk_segundos(ahora - bk_sin_clave_desde_), bk_hora(bk_sin_clave_desde_),
                              bk_hora(ahora), sin_bronce);
                bk_sin_clave_ = false;
            } else {
                logger_->info("[BRONCE-CLAVE] clave HMAC del bronce recibida de /secrets/ml-detector (huella {}){}",
                              huella, arranque ? " al arrancar" : "");
            }
            break;
        case ml_defender::CorrelationWriter::KeyChange::Cambiada:
            logger_->warn("[BRONCE-CLAVE-CAMBIADA] el etcd-server entrega otra clave HMAC del bronce (huella {} -> {}): "
                          "segmento cerrado {}; desde ahora el bronce se firma con la nueva",
                          bk_huella_, huella, cerrado.empty() ? "(ninguno abierto)" : cerrado);
            break;
        case ml_defender::CorrelationWriter::KeyChange::Igual:
            break;
        case ml_defender::CorrelationWriter::KeyChange::Invalida:
            logger_->error("[BRONCE-CLAVE] el CorrelationWriter rechazo la clave entregada; se conserva la vigente");
            return;
    }
    bk_huella_ = huella;
}

void ZMQHandler::bronze_key_loop() {
    const auto intervalo = std::chrono::seconds(config_.bronze_key.check_interval_seconds);
    std::unique_lock<std::mutex> lock(bronze_key_mutex_);
    while (bronze_key_running_.load()) {
        if (bronze_key_cv_.wait_for(lock, intervalo, [this] { return !bronze_key_running_.load(); })) break;
        lock.unlock();
        bronze_key_check(false);
        lock.lock();
    }
}

} // namespace ml_detector
