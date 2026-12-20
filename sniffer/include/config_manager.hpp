#pragma once
// sniffer/include/config_manager.hpp
#include <string>
#include <vector>
#include <memory>
#include <stdexcept>
#include <unordered_map>
#include <json/json.h>
#include <iostream>
#include "argus/config_registro.hpp"  // [CONFIG-REGISTRO-D359]
#include "ddos_contract_v2.hpp"  // [DDOS-HYST-D291]
#include "timebase.hpp"  // [TIMEBASE-D295]
#include "flow_table_config.hpp"  // [FLOW-TABLE-D308]
#include "dual_nic_manager.hpp"  // [CONFIG-CAMPOS-D362] DespliegueConfig
#include <cstdint>

namespace sniffer {

// Exception para errores de configuración
class ConfigException : public std::runtime_error {
public:
    explicit ConfigException(const std::string& message)
        : std::runtime_error("Configuration Error: " + message) {}
};

// Buffer configuration
struct BufferConfig {
    size_t batch_processing_size;
};

// CPU affinity configuration
struct CpuAffinityConfig {
    bool enabled;
    std::vector<int> ring_consumers;
    std::vector<int> processors;
    std::vector<int> zmq_senders;
    std::vector<int> statistics;
};

// Threading configuration
struct ThreadingConfig {
    int ring_consumer_threads;
    int feature_processor_threads;
    int zmq_sender_threads;
    int statistics_collector_threads;
    CpuAffinityConfig cpu_affinity;
    std::unordered_map<std::string, std::string> thread_priorities;
};

// Capture configuration
struct CaptureConfig {
    std::string interface;  // [CONFIG-RETIRADOS-D362] antes la ponia el perfil activo
    // [CONFIG-CAMPOS-D362] capture.filter, ya validado (antes lo leia main.cpp volviendo a abrir el JSON)
    struct Filtro {
        std::vector<uint16_t> excluded_ports{22};
        std::vector<uint16_t> included_ports;
        std::string default_action = "capture";
    } filter;
};

// Kernel space configuration
struct KernelSpaceConfig {
    std::string ebpf_program;
    // [DDOS-KREAD-D274:CFG-MGR-HPP] lector del agregador DDoS en-kernel (DAY274)
    bool ddos_kernel_agg_enabled = false;
    int ddos_kernel_agg_interval_ms = 1000;
    std::string ddos_kernel_agg_csv_path;
    ::argus::ddos::VictimEwmaParams ddos_victim_ewma{};  // [DDOS-HYST-D291]
};

// Network configuration
struct NetworkConfig {
    struct OutputSocket {
        std::string address;
        int port;
        std::string mode;
    } output_socket;
};

// Socket pool configuration
struct SocketPoolConfig {
    int push_sockets;
};

// Queue management configuration
struct QueueManagementConfig {
    int queue_timeout_ms;
};

// ZMQ connection settings
struct ZmqConnectionConfig {
    int sndhwm;
    int linger_ms;
    int tcp_keepalive;
    size_t sndbuf;
};

// ZMQ configuration
struct ZmqConfig {
    int io_thread_pools;
    SocketPoolConfig socket_pools;
    QueueManagementConfig queue_management;
    ZmqConnectionConfig connection_settings;
};

// etcd configuration. [ETCD-CLIENTE-D316] F1: el bloque "etcd" se guarda tal cual (texto JSON) y lo lee y valida
// etcd_client::leer_bloque_etcd() al arrancar, igual que en ml-detector y firewall. Vacío = el JSON no lo trae.
struct EtcdConfig {
    std::string bloque_json;
};

// Monitoring configuration
struct MonitoringConfig {
    int stats_interval_seconds;
};

// Main configuration structure
struct SnifferConfig {
    // Component info
    std::string component_name;
    std::string node_id;
    std::string cluster_name;

    // Configuration sections
    BufferConfig buffers;
    ThreadingConfig threading;
    CaptureConfig capture;
    KernelSpaceConfig kernel_space;
    NetworkConfig network;
    ZmqConfig zmq;
    EtcdConfig etcd;
    MonitoringConfig monitoring;
    DespliegueConfig deployment;  // [CONFIG-CAMPOS-D362] antes lo leia DualNICManager del JSON
    ::argus::timebase::TimebaseParams timebase{};  // [TIMEBASE-D295]
    ::argus::flowtable::FlowTableParams flow_table{};  // [FLOW-TABLE-D308]
    ::argus::config_log::Registro registro{"sniffer", std::cout};  // [CONFIG-REGISTRO-D359] lo que no sale del JSON
    long long avisos_repetir_segundos = ::argus::config_log::kRepetirDefecto;

    // Validation methods
    bool is_valid() const;
    std::vector<std::string> validate() const;
};

// Enhanced ConfigManager
class ConfigManager {
public:
    // Load configuration from JSON file
    static std::unique_ptr<SnifferConfig> load_from_file(const std::string& config_path);

    // Validation
    static void validate_config(const SnifferConfig& config);
    static void validate_threading_config(const ThreadingConfig& threading);
    static void validate_zmq_config(const ZmqConfig& zmq);

    // Utilities
    static void fail_fast(const std::string& error_message);
    static void log_config_summary(const SnifferConfig& config);

    // [CONFIG-RETIRADOS-D362] un [CONFIG-OBSOLETO] por cada campo retirado que traiga el JSON; la lista, para los tests
    static void avisar_obsoletos(const Json::Value& root, ::argus::config_log::Registro& reg);
    static std::vector<std::string> campos_retirados();

private:
    // JSON parsing helpers
    // [CONFIG-CAMPOS-D362] cada campo por la regla común: valor del JSON o defecto (el mismo valor que trae el JSON),
    // y siempre dicho en el log
    static BufferConfig parse_buffers(const Json::Value& buffers_json, ::argus::config_log::Registro& reg);
    static ThreadingConfig parse_threading(const Json::Value& threading_json, ::argus::config_log::Registro& reg);
    static CaptureConfig parse_capture(const Json::Value& capture_json, ::argus::config_log::Registro& reg);
    static DespliegueConfig parse_deployment(const Json::Value& root, const std::string& capture_interface,
                                             ::argus::config_log::Registro& reg);
    static KernelSpaceConfig parse_kernel_space(const Json::Value& kernel_json, ::argus::config_log::Registro& reg);
    static NetworkConfig parse_network(const Json::Value& network_json, ::argus::config_log::Registro& reg);
    static ZmqConfig parse_zmq(const Json::Value& zmq_json, ::argus::config_log::Registro& reg);
    static EtcdConfig parse_etcd(const Json::Value& etcd_json);
    static MonitoringConfig parse_monitoring(const Json::Value& monitoring_json, ::argus::config_log::Registro& reg);
};

} // namespace sniffer