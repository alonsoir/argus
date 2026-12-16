// [RUTA-CONFIG-D357] Pruebas de common/include/argus/ruta_config.hpp (header-only, CHECK propio). Va en los tests del
// firewall porque los de common/ no se lanzan (DEBT-COMMON-CTEST-SIN-LANZAR-001). Incluye la cabecera la primera para
// probar que se basta sola. Comprueba la regla común de los componentes: -c manda; sin -c, el defecto con aviso; un -c
// vacío o fuera de /etc/ml-defender/ no arranca ni se cambia por el defecto; y una sola línea en el log en cada caso.
#include "argus/ruta_config.hpp"

#include <algorithm>
#include <cstdio>
#include <filesystem>
#include <optional>
#include <sstream>
#include <string>

namespace {
int g_ok = 0;
int g_fallos = 0;
namespace rc = argus::ruta_config;

#define CHECK(cond)                                                     \
    do {                                                                \
        if (cond) {                                                     \
            ++g_ok;                                                     \
        } else {                                                        \
            ++g_fallos;                                                 \
            std::printf("FALLO %s:%d %s\n", __FILE__, __LINE__, #cond); \
        }                                                               \
    } while (0)

struct Salida {
    std::optional<std::string> ruta;
    std::string log;
};

Salida probar(const std::optional<std::string>& arg) {
    std::ostringstream os;
    Salida s;
    s.ruta = rc::resolver("sniffer", arg, rc::kSniffer, os);
    s.log = os.str();
    return s;
}

bool una_linea(const std::string& log) {
    return !log.empty() && log.back() == '\n' && std::count(log.begin(), log.end(), '\n') == 1;
}
bool tiene(const std::string& log, const std::string& t) { return log.find(t) != std::string::npos; }
bool empieza(const std::string& log, const std::string& t) { return log.rfind(t, 0) == 0; }

void rechazado(const std::string& arg, const char* motivo) {
    const auto s = probar(arg);
    CHECK(!s.ruta.has_value());
    CHECK(una_linea(s.log));
    CHECK(empieza(s.log, "[CONFIG-ERROR] comp=sniffer campo=fichero "));
    CHECK(tiene(s.log, std::string(" origen=-c motivo=") + motivo + " "));
}
}  // namespace

int main() {
    // -c bueno: ese y no el defecto
    {
        const auto s = probar(std::string("/etc/ml-defender/hospital-a/sniffer.json"));
        CHECK(s.ruta == std::optional<std::string>("/etc/ml-defender/hospital-a/sniffer.json"));
        CHECK(una_linea(s.log));
        CHECK(empieza(s.log, "[CONFIG] comp=sniffer campo=fichero valor=/etc/ml-defender/hospital-a/sniffer.json "
                             "origen=-c id=CFG_FICHERO_C "));
    }
    // normalizado, también en el log
    {
        const auto s = probar(std::string("/etc/ml-defender//sniffer/./x/../sniffer.json"));
        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));
        CHECK(tiene(s.log, std::string(" valor=") + rc::kSniffer + " "));
    }
    // sin -c: el defecto, con su aviso
    {
        const auto s = probar(std::nullopt);
        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));
        CHECK(una_linea(s.log));
        CHECK(empieza(s.log, "[CONFIG-DEFAULT] comp=sniffer campo=fichero "));
        CHECK(tiene(s.log, " origen=defecto motivo=ausente id=CFG_FICHERO_DEFECTO "));
    }
    // lo que no arranca
    rechazado("", "vacio");
    rechazado("/vagrant/sniffer/config/sniffer.json", "prefijo");
    rechazado("/etc/ml-defender/../shadow", "prefijo");
    rechazado("/etc/ml-defenderX/sniffer.json", "prefijo");
    rechazado("../config/sniffer.json", "prefijo");
    // una ruta relativa se resuelve contra el directorio de trabajo: desde / y bajo el prefijo, vale
    {
        const auto antes = std::filesystem::current_path();
        std::filesystem::current_path("/");
        const auto s = probar(std::string("etc/ml-defender/sniffer/sniffer.json"));
        std::filesystem::current_path(antes);
        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));
    }
    // los defectos cumplen su propia regla
    for (const char* d : {rc::kSniffer, rc::kSnifferLibpcap, rc::kMlDetector, rc::kEtcdServer}) {
        CHECK(probar(std::string(d)).ruta == std::optional<std::string>(d));
    }

    std::printf("test_ruta_config: %d bien, %d fallos\n", g_ok, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
