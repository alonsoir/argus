// [FW-LOGGER-D356] Pruebas de ObservabilityLogger (firewall_observability_logger.hpp). Header-only, CHECK propio.
// Lo que se prueba: cada línea está en el disco en cuanto log() vuelve, con el logger vivo (si el agente muere después,
// la línea no se pierde); el formato «[NIVEL] mensaje | clave=valor»; el filtro de nivel; que abre en modo añadir; y que
// una ruta imposible lanza. Las predicciones están escritas antes de compilar (DAY356).
#include "firewall_observability_logger.hpp"

#include <cstdio>
#include <fstream>
#include <memory>
#include <stdexcept>
#include <string>
#include <unistd.h>
#include <vector>

namespace mldefender::firewall::observability {
std::unique_ptr<ObservabilityLogger> g_logger;
}

namespace {
int g_ok = 0;
int g_fallos = 0;
using L = ::mldefender::firewall::observability::ObservabilityLogger;

#define CHECK(cond)                                                                    \
    do {                                                                               \
        if (cond) {                                                                    \
            ++g_ok;                                                                    \
        } else {                                                                       \
            ++g_fallos;                                                                \
            std::printf("FALLO %s:%d %s\n", __FILE__, __LINE__, #cond);                \
        }                                                                              \
    } while (0)

std::string ruta(const char* nombre) {
    return "/tmp/argus_test_obs_logger_" + std::to_string(::getpid()) + "_" + nombre + ".log";
}

// Lee el fichero con otro descriptor, como lo vería quien lo abre mientras el agente sigue vivo.
std::vector<std::string> lineas(const std::string& r) {
    std::vector<std::string> v;
    std::ifstream f(r);
    std::string s;
    while (std::getline(f, s)) v.push_back(s);
    return v;
}

// 1. Cada línea, en el disco al volver log(), sin destruir el logger. Predicción: 1, 2 y 3 líneas.
void caso_en_disco_al_volver() {
    const std::string r = ruta("disco");
    std::remove(r.c_str());
    L log(r, false);
    log.log(L::Level::LOG_INFO, "uno");
    CHECK(lineas(r).size() == 1);
    log.log(L::Level::LOG_WARN, "dos", "k", 2);
    CHECK(lineas(r).size() == 2);
    log.log(L::Level::LOG_ERROR, "tres");
    CHECK(lineas(r).size() == 3);
    std::remove(r.c_str());
}

// 2. Formato. Predicción: «[INFO ] alta | ip=10.0.0.1 | n=7» al final de la línea, tras la marca de tiempo.
void caso_formato() {
    const std::string r = ruta("formato");
    std::remove(r.c_str());
    {
        L log(r, false);
        log.log(L::Level::LOG_INFO, "alta", "ip", "10.0.0.1", "n", 7);
    }
    const auto v = lineas(r);
    CHECK(v.size() == 1);
    const std::string fin = " [INFO ] alta | ip=10.0.0.1 | n=7";
    CHECK(v.size() == 1 && v[0].size() > fin.size() &&
          v[0].compare(v[0].size() - fin.size(), fin.size(), fin) == 0);
    std::remove(r.c_str());
}

// 3. Filtro de nivel. Predicción: con el defecto (info) no sale debug; con warn, ni info ni batch; error sí.
void caso_nivel() {
    const std::string r = ruta("nivel");
    std::remove(r.c_str());
    L log(r, false);
    log.log(L::Level::LOG_DEBUG, "no");
    CHECK(lineas(r).empty());
    log.set_min_level(L::Level::LOG_WARN);
    log.log(L::Level::LOG_INFO, "no");
    log.log(L::Level::LOG_BATCH, "no");
    CHECK(lineas(r).empty());
    log.log(L::Level::LOG_ERROR, "si");
    CHECK(lineas(r).size() == 1);
    L::Level n{};
    CHECK(L::parse_level("warn", n) && n == L::Level::LOG_WARN);
    CHECK(!L::parse_level("WARN", n));
    std::remove(r.c_str());
}

// 4. Modo añadir. Predicción: un segundo logger sobre el mismo fichero deja 2 líneas, no 1.
void caso_anade() {
    const std::string r = ruta("anade");
    std::remove(r.c_str());
    { L a(r, false); a.log(L::Level::LOG_INFO, "primero"); }
    { L b(r, false); b.log(L::Level::LOG_INFO, "segundo"); }
    CHECK(lineas(r).size() == 2);
    std::remove(r.c_str());
}

// 5. Ruta imposible. Predicción: el constructor lanza runtime_error.
void caso_ruta_imposible() {
    bool lanzo = false;
    try {
        L log("/nonexistent-argus-dir/x/y.log", false);
    } catch (const std::runtime_error&) {
        lanzo = true;
    }
    CHECK(lanzo);
}
}  // namespace

int main() {
    caso_en_disco_al_volver();
    caso_formato();
    caso_nivel();
    caso_anade();
    caso_ruta_imposible();
    std::printf("test_observability_logger: %d bien, %d fallos\n", g_ok, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
