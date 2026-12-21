// sniffer/src/userspace/config_types.cpp - Minimal implementation for v3.2
// Implements strict_load_json_config using existing ConfigManager
#include "config_types.h"
#include "config_manager.hpp"
#include <fstream>
#include <iostream>
#include <cctype>  // [HEADS-SNIFFER-D305]
#include <string>  // [HEADS-SNIFFER-D305]

// [HEADS-SNIFFER-D305] [HEADS-TESTS-D305] reglas de Alonso (el JSON manda y ningun campo se lee en silencio) en
// heads_config.hpp, probadas en tests/test_heads_config.cpp.
#include "heads_config.hpp"  // [HEADS-TESTS-D305]
using sniffer::heads::leer_enabled;
using sniffer::heads::leer_entero;
namespace cj = ::argus::config_jsoncpp;  // [CONFIG-REGISTRO-D359]

bool strict_load_json_config(const std::string& config_path, StrictSnifferConfig& config, bool verbose) {
    try {
        // Use existing ConfigManager to load
        auto sniffer_config = sniffer::ConfigManager::load_from_file(config_path);

        if (!sniffer_config) {
            std::cerr << "Failed to load configuration using ConfigManager" << std::endl;
            return false;
        }

        // Convert SnifferConfig to StrictSnifferConfig
        config.component_name = sniffer_config->component_name;

        config.node_id = sniffer_config->node_id;
        config.cluster_name = sniffer_config->cluster_name;

        // [CONFIG-RETIRADOS-D362] la interfaz sale de capture.interface (antes la ponia el perfil activo)
        config.capture_interface = sniffer_config->capture.interface;
        // [CONFIG-CAMPOS-D362] el filtro y el despliegue, ya validados por el cargador
        config.filter.excluded_ports = sniffer_config->capture.filter.excluded_ports;
        config.filter.included_ports = sniffer_config->capture.filter.included_ports;
        config.filter.default_action = sniffer_config->capture.filter.default_action;
        config.deployment = sniffer_config->deployment;

        // Buffers
        config.buffers.batch_processing_size = sniffer_config->buffers.batch_processing_size;

        // Threading
        config.threading.ring_consumer_threads = sniffer_config->threading.ring_consumer_threads;
        config.threading.feature_processor_threads = sniffer_config->threading.feature_processor_threads;
        config.threading.zmq_sender_threads = sniffer_config->threading.zmq_sender_threads;
        config.threading.statistics_collector_threads = sniffer_config->threading.statistics_collector_threads;
        config.threading.cpu_affinity_enabled = sniffer_config->threading.cpu_affinity.enabled;
        config.threading.ring_consumers_affinity = sniffer_config->threading.cpu_affinity.ring_consumers;
        config.threading.processors_affinity = sniffer_config->threading.cpu_affinity.processors;
        config.threading.zmq_senders_affinity = sniffer_config->threading.cpu_affinity.zmq_senders;
        config.threading.statistics_affinity = sniffer_config->threading.cpu_affinity.statistics;

        // Thread priorities
        if (sniffer_config->threading.thread_priorities.count("ring_consumers") > 0) {
            config.threading.ring_consumers_priority = sniffer_config->threading.thread_priorities["ring_consumers"];
        }
        if (sniffer_config->threading.thread_priorities.count("processors") > 0) {
            config.threading.processors_priority = sniffer_config->threading.thread_priorities["processors"];
        }
        if (sniffer_config->threading.thread_priorities.count("zmq_senders") > 0) {
            config.threading.zmq_senders_priority = sniffer_config->threading.thread_priorities["zmq_senders"];
        }

        // Kernel space
        config.kernel_space.ebpf_program = sniffer_config->kernel_space.ebpf_program;
        // [DDOS-KREAD-D274:CFG-TYPES-CPP] lector del agregador DDoS en-kernel (DAY274)
        config.kernel_space.ddos_kernel_agg_enabled = sniffer_config->kernel_space.ddos_kernel_agg_enabled;
        config.kernel_space.ddos_kernel_agg_interval_ms = sniffer_config->kernel_space.ddos_kernel_agg_interval_ms;
        config.kernel_space.ddos_kernel_agg_csv_path = sniffer_config->kernel_space.ddos_kernel_agg_csv_path;
        config.kernel_space.ddos_victim_ewma = sniffer_config->kernel_space.ddos_victim_ewma;  // [DDOS-HYST-D291]
        config.timebase = sniffer_config->timebase;  // [TIMEBASE-D295]
        config.flow_table = sniffer_config->flow_table;  // [FLOW-TABLE-D308]
        config.registro = sniffer_config->registro;  // [CONFIG-REGISTRO-D359] abajo se le suman las cabezas
        config.avisos_repetir_segundos = sniffer_config->avisos_repetir_segundos;

        // Network output
        config.network_output.address = sniffer_config->network.output_socket.address;
        config.network_output.port = sniffer_config->network.output_socket.port;
        config.network_output.mode = sniffer_config->network.output_socket.mode;

        // ZMQ
        config.zmq.io_thread_pools = sniffer_config->zmq.io_thread_pools;
        config.zmq.push_sockets = sniffer_config->zmq.socket_pools.push_sockets;
        config.zmq.queue_timeout_ms = sniffer_config->zmq.queue_management.queue_timeout_ms;
        config.zmq.sndhwm = sniffer_config->zmq.connection_settings.sndhwm;
        config.zmq.linger_ms = sniffer_config->zmq.connection_settings.linger_ms;
        config.zmq.tcp_keepalive = sniffer_config->zmq.connection_settings.tcp_keepalive;
        config.zmq.sndbuf = sniffer_config->zmq.connection_settings.sndbuf;

        // etcd - Day 20 mapping
        config.etcd.bloque_json = sniffer_config->etcd.bloque_json;  // [ETCD-CLIENTE-D316]

        // Monitoring
        config.monitoring.stats_interval_seconds = sniffer_config->monitoring.stats_interval_seconds;

        // Fast Detector - Parse directly from JSON since it's new
        Json::Value root;
        std::ifstream config_file(config_path);
        if (config_file.is_open()) {
            config_file >> root;
            config_file.close();
            config.monitoring.heads_log_interval_seconds = leer_entero(  // [HEADS-SNIFFER-D305]
                cj::bloque(root, "monitoring"), "heads_log_interval_seconds", "monitoring", 60, 10, 3600, config.registro);
            // [HEADS-SNIFFER-D305] siempre: sin la seccion, fast-path APAGADO, y se dice campo a campo
            const Json::Value fd = cj::bloque(root, "fast_detector");
            config.fast_detector.enabled = leer_enabled(fd, "fast_detector", config.registro);
            config.fast_detector.ransomware.window_interval_seconds = leer_entero(
                cj::bloque(fd, "ransomware"), "window_interval_seconds", "fast_detector.ransomware", 30, 5, 3600,
                config.registro);

            // [CONFIG-CAMPOS-D362] siempre, cada campo por la regla común (antes, sin el bloque o sin uno de sus
            // sub-bloques, esos valores no se leían y quedaban a cero en g_config, sin decirlo)
            const Json::Value rw = cj::bloque(fd, "ransomware");
            const Json::Value sc = cj::bloque(rw, "scores");
            auto& reg = config.registro;
            auto& r = config.fast_detector.ransomware;
            const auto score = [&](const char* clave, double def) {
                return reg.real(std::string("fast_detector.ransomware.scores.") + clave, cj::real(sc, clave), def, 0.0, 1.0);
            };
            r.scores.high_threat = score("high_threat", 0.95);
            r.scores.suspicious = score("suspicious", 0.70);
            r.scores.alert = score("alert", 0.75);
            const Json::Value th = cj::bloque(rw, "activation_thresholds");
            const auto umbral = [&](const char* clave, long long def) {
                return static_cast<int>(reg.entero(std::string("fast_detector.ransomware.activation_thresholds.") + clave,
                                                   cj::entero(th, clave), def, 1, 10000));
            };
            r.activation_thresholds.external_ips_30s = umbral("external_ips_30s", 15);
            r.activation_thresholds.smb_diversity = umbral("smb_diversity", 10);
            config.fast_detector.logging.log_activations = reg.booleano(
                "fast_detector.logging.log_activations", cj::booleano(cj::bloque(fd, "logging"), "log_activations"), true);

            if (verbose) {
                std::cout << "✅ Fast Detector configuration loaded:" << std::endl;
                std::cout << "   - Enabled: " << (config.fast_detector.enabled ? "YES" : "NO") << std::endl;
                std::cout << "   - High threat score: " << config.fast_detector.ransomware.scores.high_threat << std::endl;
                std::cout << "   - ExtIPs threshold: " << config.fast_detector.ransomware.activation_thresholds.external_ips_30s << std::endl;
                std::cout << "   - SMB diversity threshold: " << config.fast_detector.ransomware.activation_thresholds.smb_diversity << std::endl;
            }
            std::cout << "[Config] [HEADS] efectivo: fast_detector.enabled="  // [HEADS-SNIFFER-D305]
                      << (config.fast_detector.enabled ? "true" : "false")
                      << " fast_detector.ransomware.window_interval_seconds="
                      << config.fast_detector.ransomware.window_interval_seconds
                      << " monitoring.heads_log_interval_seconds=" << config.monitoring.heads_log_interval_seconds
                      << std::endl;
        }

        if (verbose) {
            std::cout << "✅ Configuration loaded and converted successfully" << std::endl;
        }

        return true;

    } catch (const std::exception& e) {
        std::cerr << "❌ Error loading configuration: " << e.what() << std::endl;
        return false;
    }
}

// Stub implementations for validate functions (not used but declared in header)
void validate_component_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_profiles_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_capture_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_buffers_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_threading_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_kernel_space_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_user_space_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_time_windows_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_network_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_zmq_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_transport_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_etcd_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_processing_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_auto_tuner_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_monitoring_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_logging_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_protobuf_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_security_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_backpressure_section(const Json::Value&, StrictSnifferConfig&, bool) {}
void validate_fast_detector_section(const Json::Value&, StrictSnifferConfig&, bool) {}