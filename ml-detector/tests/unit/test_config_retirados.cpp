// ml-detector/tests/unit/test_config_retirados.cpp — [CONFIG-RETIRADOS-D360] los campos que eran obligatorios y que
// ningún código leía (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001). Predicciones escritas antes de compilar:
//   1 el JSON del repo carga y no trae ninguno: 0 líneas [CONFIG-OBSOLETO];
//   2 con los campos antiguos devueltos al JSON: carga igual, una línea [CONFIG-OBSOLETO] por entrada de la lista (87:
//     los bloques retirados enteros son una), con el mensaje que pide borrarlo y abrir una PR; nada más cambia;
//   3 un bloque retirado con otro tipo (una cadena) también se dice; un JSON sin ninguno de los bloques retirados no
//     echa nada en falta; sin linger_ms carga con su defecto (DAY360: ya no hay campos obligatorios).
#include "config_loader.hpp"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& detalle = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (detalle.empty() ? "" : "\n  " + detalle) << "\n";
    }
}
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
using nlohmann::json;

struct Carga {
    bool ok = false;
    std::string log;
    std::string error;
    size_t defectos = 0, avisos = 0;
    ml_detector::DetectorConfig c;
};
// Carga un JSON con ConfigLoader; lo que escribe su registro (std::cerr) queda en log.
Carga cargar(const json& j, const std::string& nombre) {
    const auto ruta = std::filesystem::temp_directory_path() / ("test_config_retirados_" + nombre + ".json");
    std::ofstream(ruta) << j.dump(2);
    Carga r;
    std::ostringstream captura;
    auto* antes = std::cerr.rdbuf(captura.rdbuf());
    try {
        ml_detector::ConfigLoader l(ruta.string());
        r.c = l.load();
        r.defectos = l.registro().defectos();
        r.avisos = l.registro().avisos();
        r.ok = true;
    } catch (const std::exception& e) {
        r.error = e.what();
    }
    std::cerr.rdbuf(antes);
    r.log = captura.str();
    std::filesystem::remove(ruta);
    return r;
}
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (auto p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}
// Pone en j la ruta "a.b.c" con el valor v (crea los objetos que falten).
void poner(json& j, const std::string& ruta, const json& v) {
    json* n = &j;
    size_t i = 0;
    for (size_t p; (p = ruta.find('.', i)) != std::string::npos; i = p + 1) n = &(*n)[ruta.substr(i, p - i)];
    (*n)[ruta.substr(i)] = v;
}
}  // namespace

int main() {
    std::ifstream f(ARGUS_ML_JSON);
    const json repo = json::parse(f);
    const auto retirados = ml_detector::ConfigLoader::campos_retirados();

    comprueba(retirados.size() == 87, "la lista tiene 87 entradas", std::to_string(retirados.size()));
    comprueba(std::set<std::string>(retirados.begin(), retirados.end()).size() == retirados.size(), "sin repetidas");

    // 1
    const auto a = cargar(repo, "repo");
    comprueba(a.ok, "1 el JSON del repo carga", a.error);
    comprueba(cuenta(a.log, "[CONFIG-OBSOLETO]") == 0, "1 ningún [CONFIG-OBSOLETO]", a.log);
    for (const auto& r : retirados) {
        std::string p = r;
        for (auto& ch : p) if (ch == '.') ch = '/';
        comprueba(!repo.contains(json::json_pointer("/" + p)), "1 el JSON del repo ya no trae " + r);
    }

    // 2: los valores que traía el JSON hasta DAY359
    json viejo = repo;
    const std::pair<const char*, json> antiguos[] = {
        {"zmq.worker_threads", 2}, {"zmq.io_thread_pools", 1},
        {"zmq.connection_settings.sndhwm", 1000}, {"zmq.connection_settings.rcvhwm", 1000},
        {"zmq.connection_settings.send_timeout_ms", 250}, {"zmq.connection_settings.recv_timeout_ms", 500},
        {"zmq.connection_settings.sndbuf", 262144}, {"zmq.connection_settings.rcvbuf", 262144},
        {"zmq.connection_settings.immediate", 0},
        {"zmq.queue_management", json{{"input_queue_size", 300}, {"output_queue_size", 200}, {"queue_timeout_ms", 100},
                                      {"overflow_policy", "drop_oldest"}}},
        {"transport.compression.algorithm", "lz4"}, {"transport.compression.level", 1},
        {"transport.compression.min_compress_size", 0}, {"transport.compression.compression_ratio_threshold", 0.8},
        {"transport.compression.adaptive_compression", false},
        {"transport.encryption.etcd_token_required", false}, {"transport.encryption.algorithm", "chacha20-poly1305"},
        {"transport.encryption.key_size", 256}, {"transport.encryption.key_rotation_hours", 24},
        {"transport.encryption.fallback_mode", "compression_only"},
        {"threading.protobuf_deserializer_threads", 1}, {"threading.zmq_sender_threads", 1},
        {"threading.total_worker_threads", 7},
        {"threading.cpu_affinity.deserializers", json::array({0})},
        {"threading.cpu_affinity.feature_extractors", json::array({1, 2})},
        {"threading.cpu_affinity.ml_inference", json::array({3, 4, 5})},
        {"threading.cpu_affinity.zmq_senders", json::array({6})},
        {"threading.thread_priorities", json{{"deserializers", "high"}, {"feature_extractors", "normal"},
                                             {"ml_inference", "high"}, {"zmq_senders", "normal"}}},
        // los de ml, con los valores que traía el JSON hasta DAY360
        {"ml.thresholds.level3_anomaly", 0.8},
        {"ml.level1.description", "General attack detection - Random Forest (23 features)"},
        {"ml.level1.requires_scaling", true}, {"ml.level1.timeout_ms", 10}, {"ml.level1.scaler_file", "level1/scaler.json"},
        {"ml.level2.ransomware.name", "ransomware_detector_embedded"}, {"ml.level2.ransomware.model_file", ""}, {"ml.level2.ransomware.features_count", 10},
        {"ml.level2.ransomware.model_type", "RandomForest-Embedded"}, {"ml.level2.ransomware.description", "Ransomware Detection"},
        {"ml.level2.ransomware.requires_scaling", false}, {"ml.level2.ransomware.timeout_ms", 1}, {"ml.level2.ransomware.implementation", "native_cpp"},
        {"ml.level2.ransomware.features", json::array({"io_intensity", "entropy"})},
        {"ml.level3.internal.name", "internal_detector_embedded"}, {"ml.level3.internal.model_file", ""}, {"ml.level3.internal.features_count", 10},
        {"ml.level3.internal.model_type", "RandomForest-Embedded"}, {"ml.level3.internal.description", "Internal Traffic Analysis"},
        {"ml.level3.internal.requires_scaling", false}, {"ml.level3.internal.timeout_ms", 1}, {"ml.level3.internal.implementation", "native_cpp"},
        {"ml.level3.internal.features", json::array({"internal_connection_rate"})},
        {"ml.level3.web.name", "traffic_detector_embedded"}, {"ml.level3.web.model_file", ""}, {"ml.level3.web.features_count", 10},
        {"ml.level3.web.model_type", "RandomForest-Embedded"}, {"ml.level3.web.description", "Traffic Classification"},
        {"ml.level3.web.requires_scaling", false}, {"ml.level3.web.timeout_ms", 1}, {"ml.level3.web.implementation", "native_cpp"},
        {"ml.level3.web.features", json::array({"packet_rate", "connection_rate"})},
        {"ml.inference.batch_size", 32}, {"ml.inference.onnx_optimization_level", "all"},
        {"ml.inference.inter_op_threads", 4}, {"ml.inference.enable_cpu_mem_arena", true},
        {"ml.inference.enable_profiling", false},
        {"ml.feature_extraction", json{{"validate_features", true}, {"pad_missing", true}, {"log_extraction_errors", true},
                                       {"cache_extractions", false}, {"cache_size", 1000}, {"simd_optimization", true}}},
        {"ml.degraded_mode", json{{"min_models_required", 1}, {"continue_with_partial_models", true},
                                  {"fallback_to_heuristics", false}, {"log_degraded_operations", true}}},
        // processing, backpressure y monitoring, con los valores que traía el JSON hasta DAY360
        {"processing", json{{"input_queue_size", 300}, {"output_queue_size", 200}, {"queue_timeout_ms", 100},
                            {"batch_processing", {{"enabled", false}, {"batch_size", 1}, {"batch_timeout_ms", 10}}},
                            {"lockfree_queues", true}, {"numa_aware_allocation", false}, {"memory_prefaulting", false}}},
        {"backpressure", json{{"enabled", true}, {"activation_threshold", 0.7}, {"max_drops_per_second", 1000},
                              {"adaptive_rate_limiting", true},
                              {"circuit_breaker", {{"enabled", true}, {"failure_threshold", 50},
                                                   {"recovery_timeout_seconds", 30}}}}},
        {"monitoring.performance_tracking", true},
        {"monitoring.ml_metrics", json{{"inference_time", true}, {"model_accuracy", false}, {"feature_importance", false},
                                       {"predictions_per_second", true}, {"model_load_time", true}}},
        {"monitoring.system_metrics", json{{"queue_depth", true}, {"memory_usage", true}, {"thread_utilization", true},
                                           {"compression_ratio", true}, {"zmq_throughput", true}}},
        {"monitoring.alerts.max_inference_latency_ms", 10}, {"monitoring.alerts.max_queue_usage_percent", 85},
        {"monitoring.alerts.max_cpu_usage_percent", 80}, {"monitoring.alerts.min_compression_ratio", 0.3},
        {"monitoring.alerts.max_model_failures_per_minute", 10},
        // rama 4, con los valores que traía el JSON hasta DAY360
        // rama 5: lo que solo salía en el banner
        {"component", json{{"name", "cpp_ml_detector_tricapa"}, {"version", "1.0.0"}, {"mode", "ml_inference_tricapa"},
                           {"onnx_runtime_version", "1.16.0"}}},
        {"node_id", "ml_detector_tricapa_lab_node_01"}, {"cluster_name", "argus-lab"},
        {"network.input_socket.socket_type", "PULL"}, {"network.output_socket.socket_type", "PUB"},
        {"transport.compression.enabled", true}, {"transport.encryption.enabled", true},
        {"threading.worker_threads", 2}, {"threading.feature_extractor_threads", 1},
        {"threading.ml_inference_threads", 2}, {"threading.cpu_affinity.enabled", false},
        {"ml.level1.name", "level1_attack_detector"}, {"ml.level1.model_type", "RandomForest"},
        {"profile", "lab"},
        {"profiles", json{{"lab", {{"worker_threads", 2}, {"input_queue_size", 300}, {"output_queue_size", 200},
                                   {"compression_level", 1}, {"enable_all_models", true}}}}},
        {"logging.max_file_size_mb", 200}, {"logging.backup_count", 10}, {"logging.include_performance_logs", true},
        {"logging.include_compression_stats", true}, {"logging.include_thread_stats", true},
        {"logging.include_ml_predictions", true}, {"logging.log_inference_scores", true},
        {"logging.log_feature_extraction", false},
        {"protobuf", json{{"schema_version", "v3.1.0"}, {"pool_size", 1000}, {"reuse_objects", true}}},
        {"security", json{{"input_validation", {{"enabled", true}, {"sanitize_features", true},
                                                {"max_feature_value", 1000000000}}}}},
        {"performance", json{{"enable_zero_copy", true}, {"enable_simd", true}, {"cache_line_size", 64}}},
        {"inference", json{{"batch_size", 1}, {"warmup_iterations", 3}, {"intra_op_threads", 2}}},
        {"feature_extraction", json{{"validate_features", true}, {"cache_size", 500}}},
        {"degraded_mode", json{{"min_models_required", 1}}},
        {"identity.public_key", "/etc/ml-defender/ml-detector/public.pem"},
        {"identity.private_key", "/etc/ml-defender/ml-detector/private.pem"},
        {"identity.seed_bin", "/etc/ml-defender/ml-detector/seed.bin"},
    };
    for (const auto& [r, v] : antiguos) poner(viejo, r, v);
    const auto b = cargar(viejo, "viejo");
    comprueba(b.ok, "2 el JSON antiguo carga igual", b.error);
    comprueba(cuenta(b.log, "[CONFIG-OBSOLETO]") == 87, "2 87 líneas [CONFIG-OBSOLETO]",
              std::to_string(cuenta(b.log, "[CONFIG-OBSOLETO]")));
    for (const auto& r : retirados) {
        comprueba(cuenta(b.log, "[CONFIG-OBSOLETO] comp=ml-detector campo=" + r + " ") == 1, "2 una línea para " + r);
    }
    comprueba(cuenta(b.log, "candidato inmediato a ser borrado") == 87 && cuenta(b.log, "abre una PR") == 87,
              "2 cada una pide borrarlo y abrir una PR", b.log.substr(0, 600));
    comprueba(b.ok && a.ok && b.c.zmq.connection_settings.linger_ms == a.c.zmq.connection_settings.linger_ms &&
                  b.c.network.input_socket.endpoint == a.c.network.input_socket.endpoint &&
                  b.c.network.output_socket.high_water_mark == a.c.network.output_socket.high_water_mark &&
                  b.c.ml.level1.model_file == a.c.ml.level1.model_file &&
                  b.c.ml.level2.ransomware.threshold == a.c.ml.level2.ransomware.threshold &&
                  b.c.ml.level2.ransomware.enabled == a.c.ml.level2.ransomware.enabled &&
                  b.c.ml.level3.web.enabled == a.c.ml.level3.web.enabled &&
                  b.c.ml.level3.internal.enabled == a.c.ml.level3.internal.enabled &&
                  b.c.ml.level1.inference.intra_op_threads == a.c.ml.level1.inference.intra_op_threads &&
                  b.c.monitoring.stats_interval_seconds == a.c.monitoring.stats_interval_seconds &&
                  b.c.monitoring.heads_log_interval_seconds == a.c.monitoring.heads_log_interval_seconds &&
                  b.c.monitoring.alerts.max_memory_usage_mb == a.c.monitoring.alerts.max_memory_usage_mb &&
                  b.c.logging.level == a.c.logging.level && b.c.logging.file == a.c.logging.file &&
                  b.c.ml.level1.inference.warmup_iterations == a.c.ml.level1.inference.warmup_iterations,
              "2 lo que sí se lee no cambia");
    comprueba(b.defectos == a.defectos && b.avisos == a.avisos, "2 los obsoletos no cuentan en el resumen");

    // 3
    json raro = repo;
    poner(raro, "zmq.queue_management", "grande");
    const auto c = cargar(raro, "raro");
    comprueba(c.ok && cuenta(c.log, "[CONFIG-OBSOLETO] comp=ml-detector campo=zmq.queue_management ") == 1,
              "3 un bloque retirado de otro tipo también se dice", c.log);
    json perfil = repo;
    perfil["profile"] = "no_existe";
    const auto e = cargar(perfil, "perfil");
    comprueba(e.ok, "3 un profile cualquiera ya no impide arrancar", e.error);
    json sin = repo;
    sin["zmq"].erase("connection_settings");
    const auto d = cargar(sin, "sin");
    // [CONFIG-RETIRADOS-D360] ya nada es obligatorio: sin linger_ms carga con su defecto, y lo dice
    comprueba(d.ok && d.c.zmq.connection_settings.linger_ms == 100 &&
                  tiene(d.log, "[CONFIG-DEFAULT] comp=ml-detector campo=zmq.connection_settings.linger_ms valor=100 "
                               "origen=defecto motivo=ausente"),
              "3 sin linger_ms carga con el defecto 100 y lo dice", d.error + d.log);

    std::printf("[CONFIG-RETIRADOS] %d casos, %d fallos\n", g_casos, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
