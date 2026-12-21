// sniffer/tests/test_config_arranque_error.cpp — [ARRANQUE-ERROR-D362] cuando el sniffer no puede arrancar lo dice en una
// sola línea [CONFIG-ERROR] (arranque_error.hpp). Aquí, sin root: el formato de la línea y los tres casos del fichero de
// configuración con el cargador de verdad. Los de las claves y el bind se prueban con el binario en la VM
// (scripts/testing/config_resumen_vm.sh, C5 y C6); los del eBPF necesitan el kernel. Predicciones escritas antes de compilar:
//   1 no_arranca escribe una sola línea que empieza por "[CONFIG-ERROR] comp=sniffer campo=<campo> ", con valor, origen,
//     motivo, id y un msg que acaba en "el sniffer no arranca";
//   2 fichero que no existe: strict_load_json_config devuelve false (antes, exit desde el cargador), una línea
//     [CONFIG-ERROR] campo=fichero motivo=no_existe y ninguna [FATAL];
//   3 fichero que no es JSON: motivo=no_json, con el error del lector en el msg;
//   4 fichero sin permiso de lectura: motivo=no_abre (solo sin root: root lo lee igual);
//   5 el sniffer.json del repo: ningún [CONFIG-ERROR].
#include "arranque_error.hpp"
#include "config_types.h"

#include <unistd.h>

#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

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
int lineas_con(const std::string& log, const std::string& prefijo) {
    std::istringstream in(log);
    int n = 0;
    for (std::string l; std::getline(in, l);) n += l.rfind(prefijo, 0) == 0;
    return n;
}
bool hay(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

struct Carga {
    bool ok = false;
    std::string log;
};
Carga cargar(const std::string& ruta) {
    Carga r;
    StrictSnifferConfig c;
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    r.ok = strict_load_json_config(ruta, c, false);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    r.log = todo.str();
    return r;
}
}  // namespace

int main() {
    // 1 el formato
    std::ostringstream os;
    sniffer::arranque::no_arranca("kernel_space.ebpf_program", "sniffer.bpf.o", "json", "no_carga", "CFG_EBPF_NO_CARGA",
                                  "el programa eBPF no se carga", os);
    const std::string l = os.str();
    comprueba(lineas_con(l, "[CONFIG-ERROR] comp=sniffer campo=kernel_space.ebpf_program ") == 1 &&
                  std::count(l.begin(), l.end(), '\n') == 1,
              "1 una sola línea [CONFIG-ERROR] con el campo", l);
    comprueba(hay(l, " valor=sniffer.bpf.o ") && hay(l, " origen=json ") && hay(l, " motivo=no_carga ") &&
                  hay(l, " id=CFG_EBPF_NO_CARGA ") && hay(l, "; el sniffer no arranca\"\n"),
              "1 valor, origen, motivo, id y msg", l);

    char dir[] = "/tmp/test_config_arranque_error_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return 1;
    }
    const std::string d = dir;

    // 2 no existe
    const auto no = cargar(d + "/no_existe.json");
    comprueba(!no.ok, "2 sin fichero, strict_load_json_config devuelve false");
    comprueba(lineas_con(no.log, "[CONFIG-ERROR] comp=sniffer campo=fichero ") == 1 && hay(no.log, " motivo=no_existe ") &&
                  lineas_con(no.log, "[CONFIG-ERROR] ") == 1,
              "2 una línea [CONFIG-ERROR] campo=fichero motivo=no_existe", no.log);
    comprueba(!hay(no.log, "[FATAL]"), "2 ningún [FATAL]");

    // 3 no es JSON
    const std::string roto = d + "/roto.json";
    { std::ofstream(roto) << "{ \"node_id\": "; }
    const auto mal = cargar(roto);
    comprueba(!mal.ok && lineas_con(mal.log, "[CONFIG-ERROR] comp=sniffer campo=fichero ") == 1 &&
                  hay(mal.log, " motivo=no_json ") && hay(mal.log, "el fichero no es un JSON válido: "),
              "3 no es JSON: motivo=no_json con el error del lector", mal.log);

    // 4 sin permiso de lectura (root lo lee igual)
    if (geteuid() != 0) {
        const std::string cerrado = d + "/cerrado.json";
        { std::ofstream(cerrado) << "{}"; }
        std::filesystem::permissions(cerrado, std::filesystem::perms::none);
        const auto ce = cargar(cerrado);
        comprueba(!ce.ok && lineas_con(ce.log, "[CONFIG-ERROR] comp=sniffer campo=fichero ") == 1 &&
                      hay(ce.log, " motivo=no_abre "),
                  "4 sin permiso de lectura: motivo=no_abre", ce.log);
    }

    // 5 el del repo
    const auto repo = cargar(SNIFFER_JSON);
    comprueba(repo.ok && lineas_con(repo.log, "[CONFIG-ERROR] ") == 0, "5 el sniffer.json del repo: ningún [CONFIG-ERROR]");

    std::filesystem::remove_all(d);
    std::cout << "[test_config_arranque_error] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK"
              << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
