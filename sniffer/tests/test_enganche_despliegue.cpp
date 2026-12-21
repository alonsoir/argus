// sniffer/tests/test_enganche_despliegue.cpp — [ENGANCHE-D362] dónde engancha el sniffer el eBPF según deployment.
// Antes solo el modo dual usaba las interfaces de deployment; host-only y gateway-only enganchaban en capture.interface
// aunque deployment dijera otra cosa. Ahora: las de deployment en cualquier modo si el despliegue quedó configurado;
// si no, capture.interface. Predicción escrita antes de compilar (capture.interface = eth1, el JSON del repo pasado por
// el cargador de verdad):
//   P1 sin bloque deployment            -> eth1
//   P2 host-only, host_interface eth7   -> eth7
//   P3 gateway-only sin host_interface  -> eth2
//   P4 gateway-only con host_interface  -> eth1,eth2
//   P5 dual (el JSON del repo, el lab)  -> eth1,eth2
//   P6 despliegue no configurado, cualquier modo -> eth1
// Sin root ni libbpf: solo el cargador y interfaces_a_enganchar. SNIFFER_JSON lo da CMake.
#include "config_types.h"
#include "dual_nic_manager.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}

std::string unidas(const std::vector<std::string>& v) {
    std::string r;
    for (size_t i = 0; i < v.size(); ++i) {
        if (i) r += ',';
        r += v[i];
    }
    return r;
}

// El JSON del repo tras pasar por 'cambiar', cargado por strict_load_json_config (log al vacío).
bool cargar(const std::function<void(Json::Value&)>& cambiar, StrictSnifferConfig& c) {
    Json::Value raiz;
    {
        std::ifstream f(SNIFFER_JSON);
        Json::CharReaderBuilder b;
        std::string err;
        if (!f.is_open() || !Json::parseFromStream(b, f, &raiz, &err)) {
            comprueba(false, "se lee el sniffer.json del repo", err);
            return false;
        }
    }
    cambiar(raiz);
    char dir[] = "/tmp/test_enganche_despliegue_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return false;
    }
    const std::string d = dir;
    const std::string ruta = d + "/sniffer.json";
    { std::ofstream(ruta) << raiz; }
    std::ostringstream nada;
    auto* o = std::cout.rdbuf(nada.rdbuf());
    auto* e = std::cerr.rdbuf(nada.rdbuf());
    const bool ok = strict_load_json_config(ruta, c, false);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::filesystem::remove_all(d);
    comprueba(ok, "carga");
    return ok;
}

void caso(const std::string& nombre, const std::function<void(Json::Value&)>& cambiar, const std::string& esperado,
          const std::string& modo_esperado) {
    StrictSnifferConfig c;
    if (!cargar(cambiar, c)) return;
    comprueba(c.capture_interface == "eth1", nombre + ": capture.interface", c.capture_interface);
    comprueba(c.deployment.modo == modo_esperado, nombre + ": modo", c.deployment.modo);
    const auto con = unidas(sniffer::interfaces_a_enganchar(true, c.deployment.interfaces, c.capture_interface));
    comprueba(con == esperado, nombre + ": despliegue configurado, esperado " + esperado, con);
    // P6: si el despliegue no quedó configurado, siempre capture.interface
    const auto sin = unidas(sniffer::interfaces_a_enganchar(false, c.deployment.interfaces, c.capture_interface));
    comprueba(sin == "eth1", nombre + ": despliegue no configurado, esperado eth1", sin);
}
}  // namespace

int main() {
    const auto base = [](Json::Value& j) { j["capture"]["interface"] = "eth1"; };
    caso("P1 sin deployment", [&](Json::Value& j) { base(j); j.removeMember("deployment"); }, "eth1", "host-only");
    caso("P2 host-only", [&](Json::Value& j) {
        base(j);
        j["deployment"]["mode"] = "host-only";
        j["deployment"]["host_interface"]["name"] = "eth7";
    }, "eth7", "host-only");
    caso("P3 gateway-only sin host_interface", [&](Json::Value& j) {
        base(j);
        j["deployment"]["mode"] = "gateway-only";
        j["deployment"].removeMember("host_interface");
    }, "eth2", "gateway-only");
    caso("P4 gateway-only con host_interface", [&](Json::Value& j) {
        base(j);
        j["deployment"]["mode"] = "gateway-only";
    }, "eth1,eth2", "gateway-only");
    caso("P5 dual (el del repo)", base, "eth1,eth2", "dual");
    // una lista vacía nunca deja el eBPF sin interfaz
    comprueba(unidas(sniffer::interfaces_a_enganchar(true, {}, "eth1")) == "eth1", "deployment sin interfaces: eth1");
    std::cout << "test_enganche_despliegue: " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones\n";
    return g_fallos == 0 ? EXIT_SUCCESS : EXIT_FAILURE;
}
