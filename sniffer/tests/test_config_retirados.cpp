// sniffer/tests/test_config_retirados.cpp — [CONFIG-RETIRADOS-D362] los campos del sniffer.json que ningún código usaba
// (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001). El cargador de verdad (strict_load_json_config) y DualNICManager. Predicciones
// escritas antes de compilar:
//   1 la lista tiene 85 entradas, sin repetidas; el sniffer.json del repo no trae ninguna: carga con 0 [CONFIG-OBSOLETO]
//     y 0 [CONFIG-DEFAULT];
//   2 con todas devueltas al JSON: carga igual, una línea [CONFIG-OBSOLETO] por cada una (85), con el mensaje que pide
//     borrarlo y abrir una PR; ningún defecto nuevo y los valores que sí se usan, los mismos;
//   3 los perfiles ya no cuentan: con profiles.lab.capture_interface "eth7" y profile "lab", la interfaz sigue siendo la
//     de capture.interface, y los dos se dicen obsoletos;
//   4 un bloque retirado de otro tipo (un texto, una lista) también se dice;
//   5 DualNICManager sin bloque deployment toma la interfaz de capture.interface (antes, del perfil activo): con "lo",
//     una interfaz host-only llamada lo. [CONFIG-CAMPOS-D362] el despliegue lo lee ya el cargador.
// Sin root: solo lee ficheros temporales y pregunta el índice de "lo". SNIFFER_JSON lo da CMake.
#include "config_manager.hpp"
#include "config_types.h"
#include "dual_nic_manager.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
// extra va aparte, sin concatenar: "texto" + un temporal da un -Wrestrict falso en GCC 12 con -O3
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (size_t p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}

Json::Value json_del_repo() {
    Json::Value raiz;
    std::ifstream f(SNIFFER_JSON);
    Json::CharReaderBuilder b;
    std::string err;
    comprueba(f.is_open() && Json::parseFromStream(b, f, &raiz, &err), "se lee el sniffer.json del repo", err);
    return raiz;
}

struct Carga {
    bool ok = false;
    StrictSnifferConfig c;
    std::string log;
};

// Carga el sniffer.json del repo tras pasar por 'cambiar'. Todo lo que escribe (cout y cerr) queda en 'log'.
Carga cargar(const std::function<void(Json::Value&)>& cambiar) {
    Json::Value raiz = json_del_repo();
    cambiar(raiz);
    Carga r;
    char dir[] = "/tmp/test_config_retirados_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return r;
    }
    const std::string d = dir;
    const std::string ruta = d + "/sniffer.json";
    { std::ofstream(ruta) << raiz; }
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    r.ok = strict_load_json_config(ruta, r.c, false);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::filesystem::remove_all(d);
    r.log = todo.str();
    return r;
}

// Pone en j la ruta "a.b.c" con el valor v (crea los objetos que falten).
void poner(Json::Value& j, const std::string& ruta, const Json::Value& v) {
    Json::Value* n = &j;
    size_t i = 0;
    for (size_t p; (p = ruta.find('.', i)) != std::string::npos; i = p + 1) n = &(*n)[ruta.substr(i, p - i)];
    (*n)[ruta.substr(i)] = v;
}

const std::string kObs = "[CONFIG-OBSOLETO] comp=sniffer campo=";
}  // namespace

int main() {
    const auto retirados = sniffer::ConfigManager::campos_retirados();
    comprueba(retirados.size() == 85, "1 la lista tiene 85 entradas", std::to_string(retirados.size()));
    comprueba(std::set<std::string>(retirados.begin(), retirados.end()).size() == retirados.size(), "1 sin repetidas");

    const auto repo = cargar([](Json::Value&) {});
    comprueba(repo.ok, "1 el sniffer.json del repo carga");
    comprueba(cuenta(repo.log, kObs) == 0, "1 el sniffer.json del repo no trae ningún campo retirado",
              std::to_string(cuenta(repo.log, kObs)));
    comprueba(cuenta(repo.log, "[CONFIG-DEFAULT]") == 0, "1 ningún defecto con el JSON del repo");

    // 2 todas de vuelta
    const auto todos = cargar([&](Json::Value& r) {
        for (const auto& c : retirados) poner(r, c, Json::Value(1));
    });
    comprueba(todos.ok, "2 con todos los retirados, carga");
    comprueba(cuenta(todos.log, kObs) == 85, "2 una línea [CONFIG-OBSOLETO] por cada uno (85)", std::to_string(cuenta(todos.log, kObs)));
    for (const auto& c : retirados) comprueba(cuenta(todos.log, kObs + c + " ") == 1, "2 " + c + ", una vez");
    comprueba(cuenta(todos.log, "abre una PR para que desaparezca también de la plantilla") == 85, "2 cada una pide la PR");
    comprueba(cuenta(todos.log, "[CONFIG-DEFAULT]") == 0, "2 ningún defecto nuevo");
    const auto &a = repo.c, &b = todos.c;
    comprueba(a.capture_interface == b.capture_interface && a.node_id == b.node_id && a.cluster_name == b.cluster_name &&
                  a.component_name == b.component_name && a.buffers.batch_processing_size == b.buffers.batch_processing_size &&
                  a.threading.ring_consumer_threads == b.threading.ring_consumer_threads &&
                  a.threading.feature_processor_threads == b.threading.feature_processor_threads &&
                  a.threading.cpu_affinity_enabled == b.threading.cpu_affinity_enabled &&
                  a.kernel_space.ebpf_program == b.kernel_space.ebpf_program &&
                  a.network_output.address == b.network_output.address && a.network_output.port == b.network_output.port &&
                  a.network_output.mode == b.network_output.mode && a.zmq.sndhwm == b.zmq.sndhwm &&
                  a.zmq.push_sockets == b.zmq.push_sockets && a.zmq.queue_timeout_ms == b.zmq.queue_timeout_ms &&
                  a.etcd.bloque_json == b.etcd.bloque_json && a.fast_detector.enabled == b.fast_detector.enabled &&
                  a.monitoring.stats_interval_seconds == b.monitoring.stats_interval_seconds,
              "2 los valores que sí se usan, los mismos");

    // 3 los perfiles ya no cuentan
    const auto perfil = cargar([](Json::Value& r) {
        r["profiles"]["lab"]["capture_interface"] = "eth7";
        r["profile"] = "lab";
    });
    comprueba(perfil.ok && perfil.c.capture_interface == a.capture_interface && a.capture_interface == "eth1",
              "3 la interfaz es la de capture.interface (eth1), no la del perfil", perfil.c.capture_interface);
    comprueba(cuenta(perfil.log, kObs + "profiles ") == 1 && cuenta(perfil.log, kObs + "profile ") == 1,
              "3 profiles y profile se dicen obsoletos");
    const auto otra = cargar([](Json::Value& r) { r["capture"]["interface"] = "eth5"; });
    comprueba(otra.ok && otra.c.capture_interface == "eth5", "3 capture.interface manda", otra.c.capture_interface);

    // 4 bloques retirados de otro tipo
    const auto raros = cargar([](Json::Value& r) {
        r["transport"] = "x";
        r["processing"] = Json::Value(Json::arrayValue);
        r["zmq"]["batch_processing"] = false;
    });
    comprueba(raros.ok && cuenta(raros.log, kObs) == 3 && cuenta(raros.log, kObs + "transport ") == 1 &&
                  cuenta(raros.log, kObs + "processing ") == 1 && cuenta(raros.log, kObs + "zmq.batch_processing ") == 1,
              "4 un bloque retirado de otro tipo también se dice", std::to_string(cuenta(raros.log, kObs)));

    // 5 DualNICManager sin deployment: la interfaz de capture.interface
    const auto sin_deployment = cargar([](Json::Value& r) {
        r.removeMember("deployment");
        r["capture"]["interface"] = "lo";
        r["profiles"]["lab"]["capture_interface"] = "eth7";  // un JSON antiguo: no debe contar
        r["profile"] = "lab";
    });
    comprueba(sin_deployment.ok, "5 sin deployment, carga");
    sniffer::DualNICManager dn(sin_deployment.c.deployment);
    std::ostringstream log5;
    auto* o5 = std::cout.rdbuf(log5.rdbuf());
    bool ok5 = true;
    try {
        dn.initialize();
    } catch (const std::exception&) {
        ok5 = false;
    }
    std::cout.rdbuf(o5);
    const auto& ifs = dn.get_interfaces();
    comprueba(ok5 && ifs.size() == 1 && ifs[0].name == "lo" && dn.get_deployment_mode() == "host-only",
              "5 sin deployment: una interfaz host-only, la de capture.interface (lo)",
              ifs.empty() ? std::string("ninguna") : ifs[0].name);

    std::cout << "[test_config_retirados] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
