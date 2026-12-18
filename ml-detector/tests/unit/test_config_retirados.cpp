// ml-detector/tests/unit/test_config_retirados.cpp — [CONFIG-RETIRADOS-D360] los campos que eran obligatorios y que
// ningún código leía (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001). Predicciones escritas antes de compilar:
//   1 el JSON del repo carga y no trae ninguno: 0 líneas [CONFIG-OBSOLETO];
//   2 con los 34 campos antiguos devueltos al JSON: carga igual, una línea [CONFIG-OBSOLETO] por entrada de la lista (28:
//     los bloques retirados enteros son una), con el mensaje que pide borrarlo y abrir una PR; nada más cambia;
//   3 un bloque retirado con otro tipo (una cadena) también se dice; un JSON sin ninguno de los bloques retirados no
//     echa nada en falta.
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

    comprueba(retirados.size() == 28, "la lista tiene 28 entradas", std::to_string(retirados.size()));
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
    };
    for (const auto& [r, v] : antiguos) poner(viejo, r, v);
    const auto b = cargar(viejo, "viejo");
    comprueba(b.ok, "2 el JSON antiguo carga igual", b.error);
    comprueba(cuenta(b.log, "[CONFIG-OBSOLETO]") == 28, "2 28 líneas [CONFIG-OBSOLETO]",
              std::to_string(cuenta(b.log, "[CONFIG-OBSOLETO]")));
    for (const auto& r : retirados) {
        comprueba(cuenta(b.log, "[CONFIG-OBSOLETO] comp=ml-detector campo=" + r + " ") == 1, "2 una línea para " + r);
    }
    comprueba(cuenta(b.log, "candidato inmediato a ser borrado") == 28 && cuenta(b.log, "abre una PR") == 28,
              "2 cada una pide borrarlo y abrir una PR", b.log.substr(0, 600));
    comprueba(b.ok && a.ok && b.c.zmq.connection_settings.linger_ms == a.c.zmq.connection_settings.linger_ms &&
                  b.c.threading.worker_threads == a.c.threading.worker_threads &&
                  b.c.transport.encryption.enabled == a.c.transport.encryption.enabled,
              "2 lo que sí se lee no cambia");
    comprueba(b.defectos == a.defectos && b.avisos == a.avisos, "2 los obsoletos no cuentan en el resumen");

    // 3
    json raro = repo;
    poner(raro, "threading.thread_priorities", "alta");
    const auto c = cargar(raro, "raro");
    comprueba(c.ok && cuenta(c.log, "[CONFIG-OBSOLETO] comp=ml-detector campo=threading.thread_priorities ") == 1,
              "3 un bloque retirado de otro tipo también se dice", c.log);
    json sin = repo;
    sin["zmq"].erase("connection_settings");
    const auto d = cargar(sin, "sin");
    comprueba(!d.ok && tiene(d.error, "linger_ms"), "3 lo que se lee sigue siendo obligatorio: sin linger_ms no carga",
              d.error);

    std::printf("[CONFIG-RETIRADOS] %d casos, %d fallos\n", g_casos, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
