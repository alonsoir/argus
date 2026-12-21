// config_types.h - Enhanced Sniffer v3.2
// FECHA: 25 de Octubre de 2025
// DESCRIPCIÓN: Estructuras y declaraciones para strict JSON parsing + Filter System
// sniffer/include/config_types.h
#pragma once

#include <iostream>
#include <thread>
#include <chrono>
#include <vector>
#include <memory>
#include <atomic>
#include <string>
#include <unordered_map>
#include <stdexcept>
#include <filesystem>
#include <fstream>

// JSON parsing
#include <json/json.h>
#include "ddos_contract_v2.hpp"  // [DDOS-HYST-D291]
#include "timebase.hpp"  // [TIMEBASE-D295]
#include "flow_table_config.hpp"  // [FLOW-TABLE-D308]
#include "argus/config_registro.hpp"  // [CONFIG-REGISTRO-D359]
#include "dual_nic_manager.hpp"  // [CONFIG-CAMPOS-D362] DespliegueConfig

// ============================================================================
// MACROS DE VALIDACIÓN ESTRICTA JSON
// ============================================================================

#define REQUIRE_FIELD(json_obj, field_name, field_type) \
    do { \
        if (!json_obj.isMember(field_name)) { \
            throw std::runtime_error("CAMPO REQUERIDO FALTANTE: " + std::string(field_name) + " en sección " + #json_obj); \
        } \
        if (!json_obj[field_name].is##field_type()) { \
            throw std::runtime_error("TIPO INCORRECTO: " + std::string(field_name) + " debe ser " + #field_type + " en sección " + #json_obj); \
        } \
    } while(0)

#define REQUIRE_ARRAY(json_obj, field_name) \
    do { \
        if (!json_obj.isMember(field_name)) { \
            throw std::runtime_error("ARRAY REQUERIDO FALTANTE: " + std::string(field_name) + " en sección " + #json_obj); \
        } \
        if (!json_obj[field_name].isArray()) { \
            throw std::runtime_error("TIPO INCORRECTO: " + std::string(field_name) + " debe ser Array en sección " + #json_obj); \
        } \
    } while(0)

#define REQUIRE_OBJECT(json_obj, field_name) \
    do { \
        if (!json_obj.isMember(field_name)) { \
            throw std::runtime_error("OBJETO REQUERIDO FALTANTE: " + std::string(field_name) + " en sección " + #json_obj); \
        } \
        if (!json_obj[field_name].isObject()) { \
            throw std::runtime_error("TIPO INCORRECTO: " + std::string(field_name) + " debe ser Object en sección " + #json_obj); \
        } \
    } while(0)

// ============================================================================
// ESTRUCTURAS DE CONFIGURACIÓN
// ============================================================================

// ============================================================================
// Filter configuration structure (v3.2). [CONFIG-CAMPOS-D362] capture.filter, ya validado por el cargador
// ============================================================================
struct FilterConfiguration {
    std::vector<uint16_t> excluded_ports;
    std::vector<uint16_t> included_ports;
    std::string default_action;  // "capture" or "drop"

    // Convert string action to uint8_t for BPF
    uint8_t get_default_action_value() const {
        return (default_action == "capture") ? 1 : 0;
    }

    // Default constructor
    FilterConfiguration()
        : default_action("capture")
    {}
};

struct StrictSnifferConfig {
    // Componente - TODOS REQUERIDOS
    std::string component_name;

    // Identificación - TODOS REQUERIDOS
    std::string node_id;
    std::string cluster_name;

    // Captura: capture.interface [CONFIG-RETIRADOS-D362] (antes la ponia el perfil activo)
    std::string capture_interface;
    FilterConfiguration filter;  // [CONFIG-CAMPOS-D362] capture.filter (antes main.cpp volvia a abrir el JSON)
    sniffer::DespliegueConfig deployment;  // [CONFIG-CAMPOS-D362] deployment (antes lo leia DualNICManager)

    // Buffers - TODOS REQUERIDOS
    struct {
        int batch_processing_size;
    } buffers;

    // Threading - TODOS REQUERIDOS
    struct {
        int ring_consumer_threads;
        int feature_processor_threads;
        int zmq_sender_threads;
        int statistics_collector_threads;
        bool cpu_affinity_enabled;
        std::vector<int> ring_consumers_affinity;
        std::vector<int> processors_affinity;
        std::vector<int> zmq_senders_affinity;
        std::vector<int> statistics_affinity;
        std::string ring_consumers_priority;
        std::string processors_priority;
        std::string zmq_senders_priority;
    } threading;

    // Kernel space - TODOS REQUERIDOS
    struct {
        std::string ebpf_program;
        // [DDOS-KREAD-D274:CFG-TYPES-H] lector del agregador DDoS en-kernel (DAY274)
        bool ddos_kernel_agg_enabled = false;
        int ddos_kernel_agg_interval_ms = 1000;
        std::string ddos_kernel_agg_csv_path;
        ::argus::ddos::VictimEwmaParams ddos_victim_ewma{};  // [DDOS-HYST-D291]
    } kernel_space;

    ::argus::timebase::TimebaseParams timebase{};  // [TIMEBASE-D295]
    ::argus::flowtable::FlowTableParams flow_table{};  // [FLOW-TABLE-D308]
    ::argus::config_log::Registro registro{"sniffer", std::cout};  // [CONFIG-REGISTRO-D359] lo que no sale del JSON
    long long avisos_repetir_segundos = ::argus::config_log::kRepetirDefecto;  // config_avisos.repetir_segundos

    // Network output - TODOS REQUERIDOS
    struct {
        std::string address;
        int port;
        std::string mode;
    } network_output;

    // ZMQ - TODOS REQUERIDOS
    struct {
        int io_thread_pools;
        int push_sockets;
        int queue_timeout_ms;
        int sndhwm;
        int linger_ms;
        int tcp_keepalive;
        int sndbuf;
    } zmq;

    // etcd [ETCD-CLIENTE-D316]: el bloque tal cual; lo lee etcd_client::leer_bloque_etcd() (F1)
    struct {
        std::string bloque_json;
    } etcd;

    // Monitoring - TODOS REQUERIDOS
    struct {
        int stats_interval_seconds;
        int heads_log_interval_seconds = 60;  // [HEADS-SNIFFER-D305] [10, 3600] s
    } monitoring;

    // Fast Detector - Day 12 Externalized Thresholds (TODOS REQUERIDOS)
    struct {
        bool enabled = false;  // [HEADS-SNIFFER-D305] ausente o invalido -> APAGADO

        struct {
            struct {
                double high_threat;
                double suspicious;
                double alert;
            } scores;

            struct {
                int external_ips_30s;
                int smb_diversity;
            } activation_thresholds;
            int window_interval_seconds = 30;  // [HEADS-SNIFFER-D305] [5, 3600] s
        } ransomware;

        struct {
            bool log_activations;
        } logging;

    } fast_detector;

};

struct DetailedStats {
    // Estadísticas básicas
    std::atomic<uint64_t> packets_captured{0};
    std::atomic<uint64_t> packets_processed{0};
    std::atomic<uint64_t> packets_sent{0};
    std::atomic<uint64_t> bytes_captured{0};
    std::atomic<uint64_t> bytes_compressed{0};
    std::atomic<uint64_t> errors{0};
    std::atomic<uint64_t> drops{0};

    // Estadísticas kernel space
    std::atomic<uint64_t> kernel_packets_processed{0};
    std::atomic<uint64_t> kernel_map_updates{0};
    std::atomic<uint64_t> kernel_instructions_executed{0};

    // Estadísticas user space
    std::atomic<uint64_t> user_flows_tracked{0};
    std::atomic<uint64_t> user_features_extracted{0};
    std::atomic<uint64_t> user_memory_usage_mb{0};

    // Estadísticas ZMQ
    std::atomic<uint64_t> zmq_messages_sent{0};
    std::atomic<uint64_t> zmq_send_errors{0};
    std::atomic<uint64_t> zmq_reconnections{0};

    // Estadísticas compresión
    std::atomic<uint64_t> compression_operations{0};
    std::atomic<uint64_t> compression_savings_bytes{0};

    // Estadísticas etcd
    std::atomic<uint64_t> etcd_token_requests{0};
    std::atomic<uint64_t> etcd_connection_errors{0};

    std::chrono::steady_clock::time_point start_time{std::chrono::steady_clock::now()};

    // Métodos de incremento
    void incrementPacketsCaptured() { packets_captured++; }
    void incrementPacketsProcessed() { packets_processed++; }
    void incrementPacketsSent() { packets_sent++; }
    void addBytesCaptured(uint64_t bytes) { bytes_captured += bytes; }
    void addBytesCompressed(uint64_t bytes) { bytes_compressed += bytes; }
    void incrementErrors() { errors++; }
    void incrementDrops() { drops++; }
    void incrementKernelPacketsProcessed() { kernel_packets_processed++; }
    void incrementKernelMapUpdates() { kernel_map_updates++; }
    void addKernelInstructions(uint64_t count) { kernel_instructions_executed += count; }
    void setUserFlowsTracked(uint64_t count) { user_flows_tracked = count; }
    void incrementUserFeaturesExtracted() { user_features_extracted++; }
    void setUserMemoryUsage(uint64_t mb) { user_memory_usage_mb = mb; }
    void incrementZMQMessagesSent() { zmq_messages_sent++; }
    void incrementZMQSendErrors() { zmq_send_errors++; }
    void incrementZMQReconnections() { zmq_reconnections++; }
    void incrementCompressionOperations() { compression_operations++; }
    void addCompressionSavings(uint64_t bytes) { compression_savings_bytes += bytes; }
    void incrementEtcdTokenRequests() { etcd_token_requests++; }
    void incrementEtcdConnectionErrors() { etcd_connection_errors++; }

    // Getters
    uint64_t getPacketsCaptured() const { return packets_captured.load(); }
    uint64_t getPacketsProcessed() const { return packets_processed.load(); }
    uint64_t getPacketsSent() const { return packets_sent.load(); }
    uint64_t getBytesCaptured() const { return bytes_captured.load(); }
    uint64_t getBytesCompressed() const { return bytes_compressed.load(); }
    uint64_t getErrors() const { return errors.load(); }
    uint64_t getDrops() const { return drops.load(); }
    uint64_t getKernelPacketsProcessed() const { return kernel_packets_processed.load(); }
    uint64_t getKernelMapUpdates() const { return kernel_map_updates.load(); }
    uint64_t getKernelInstructionsExecuted() const { return kernel_instructions_executed.load(); }
    uint64_t getUserFlowsTracked() const { return user_flows_tracked.load(); }
    uint64_t getUserFeaturesExtracted() const { return user_features_extracted.load(); }
    uint64_t getUserMemoryUsage() const { return user_memory_usage_mb.load(); }
    uint64_t getZMQMessagesSent() const { return zmq_messages_sent.load(); }
    uint64_t getZMQSendErrors() const { return zmq_send_errors.load(); }
    uint64_t getZMQReconnections() const { return zmq_reconnections.load(); }
    uint64_t getCompressionOperations() const { return compression_operations.load(); }
    uint64_t getCompressionSavings() const { return compression_savings_bytes.load(); }
    uint64_t getEtcdTokenRequests() const { return etcd_token_requests.load(); }
    uint64_t getEtcdConnectionErrors() const { return etcd_connection_errors.load(); }

    uint64_t getUptime() const {
        return std::chrono::duration_cast<std::chrono::seconds>(
            std::chrono::steady_clock::now() - start_time).count();
    }

    void reset();
};

struct PacketInfo {
    std::string src_ip;
    std::string dst_ip;
    uint16_t src_port;
    uint16_t dst_port;
    uint8_t protocol;
    size_t packet_size;
    std::chrono::high_resolution_clock::time_point timestamp;
    std::vector<double> extracted_features;
};

// ============================================================================
// DECLARACIONES DE FUNCIONES
// ============================================================================

// Signal handling
void signal_handler(int signum);

// JSON configuration loading - STRICT MODE
bool strict_load_json_config(const std::string& config_path, StrictSnifferConfig& config, bool verbose);
void validate_component_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_profiles_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_capture_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_buffers_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_threading_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_kernel_space_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_user_space_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_time_windows_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_network_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_zmq_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_transport_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_etcd_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_processing_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_auto_tuner_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_monitoring_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_protobuf_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_logging_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_security_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_backpressure_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);
void validate_fast_detector_section(const Json::Value& root, StrictSnifferConfig& config, bool verbose);

// Configuration display
void print_complete_config(const StrictSnifferConfig& config, bool verbose);
void print_config_summary(const StrictSnifferConfig& config);

// etcd integration
bool initialize_etcd_connection(const StrictSnifferConfig& config, bool verbose);
std::string get_encryption_token_from_etcd(bool verbose);
void etcd_heartbeat_thread(const StrictSnifferConfig& config, DetailedStats& stats);

// Subsystem initialization
bool initialize_compression(const StrictSnifferConfig& config, bool verbose);
bool initialize_zmq_pool(const StrictSnifferConfig& config, bool verbose);
bool initialize_protobuf(const StrictSnifferConfig& config, bool verbose);

// Packet capture and processing
int create_advanced_raw_socket(const std::string& interface, const StrictSnifferConfig& config, bool verbose);
bool parse_advanced_packet(const uint8_t* packet_data, size_t packet_len, PacketInfo& info, const StrictSnifferConfig& config);
void extract_ml_features(PacketInfo& info, const StrictSnifferConfig& config);
void process_and_send_advanced_packet(const PacketInfo& packet_info, const StrictSnifferConfig& config, DetailedStats& stats);

// Threading functions
void packet_capture_thread(const StrictSnifferConfig& config, DetailedStats& stats);
void kernel_space_monitor_thread(const StrictSnifferConfig& config, DetailedStats& stats);
void user_space_processor_thread(const StrictSnifferConfig& config, DetailedStats& stats);
void zmq_sender_thread(const StrictSnifferConfig& config, DetailedStats& stats);
void detailed_stats_display_thread(const StrictSnifferConfig& config, DetailedStats& stats);

// Monitoring and alerts
void check_and_report_alerts(const StrictSnifferConfig& config, const DetailedStats& stats);
void log_performance_metrics(const StrictSnifferConfig& config, const DetailedStats& stats);

// Cleanup
void cleanup_subsystems();
void print_final_statistics(const StrictSnifferConfig& config, const DetailedStats& stats);

// ============================================================================
// DECLARACIONES EXTERN DE VARIABLES GLOBALES
// ============================================================================
extern std::atomic<bool> g_running;
extern StrictSnifferConfig g_config;
extern DetailedStats g_stats;