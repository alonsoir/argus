// ml-detector/tests/unit/test_heads_config.cpp — [HEADS-TESTS-D305]
// Reglas de Alonso (DAY305) para 'enabled' de las cabezas: casos válidos, dichos con [CONFIG]; ausentes e inválidos, false
// con un [CONFIG-DEFAULT] que nombra el campo y dice APAGADA. Sin GTest, con main propio (como test_l2_gate). Los enteros
// en rango, en test_config_registro.cpp [CONFIG-REGISTRO-D359].
#include "heads_config.hpp"

#include <iostream>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que) {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << "\n";
    }
}
using nlohmann::json;

// motivo vacío: el valor sale del JSON
void caso(const json& blk, bool esperado, const std::string& motivo, const std::string& que) {
    std::ostringstream log;
    argus::config_log::Registro reg("ml-detector", log);
    const bool r = ml_detector::heads::read_enabled(blk, "ml.prueba", reg);
    const auto s = log.str();
    comprueba(r == esperado, "enabled " + que + ": valor");
    const std::string ini = motivo.empty() ? std::string("[CONFIG] comp=ml-detector campo=ml.prueba.enabled valor=") +
                                                 (esperado ? "true" : "false") + " origen=json"
                                           : "[CONFIG-DEFAULT] comp=ml-detector campo=ml.prueba.enabled valor=false "
                                             "origen=defecto motivo=" + motivo;
    comprueba(s.rfind(ini, 0) == 0, "enabled " + que + ": línea " + s);
    comprueba((s.find("APAGADA") != std::string::npos) == !motivo.empty(), "enabled " + que + ": APAGADA solo en el defecto");
}
}  // namespace

int main() {
    caso(json{{"enabled", true}}, true, "", "true");
    caso(json{{"enabled", false}}, false, "", "false");
    caso(json{{"enabled", "true"}}, true, "", "\"true\"");
    caso(json{{"enabled", "TRUE"}}, true, "", "\"TRUE\"");
    caso(json{{"enabled", "False"}}, false, "", "\"False\"");
    caso(json{{"enabled", "FALSE"}}, false, "", "\"FALSE\"");
    caso(json::object(), false, "ausente", "ausente");
    caso(json{{"enabled", "yes"}}, false, "tipo", "\"yes\"");
    caso(json{{"enabled", " true"}}, false, "tipo", "\" true\" con espacio");
    caso(json{{"enabled", 1}}, false, "tipo", "1");
    caso(json{{"enabled", 0}}, false, "tipo", "0");
    caso(json{{"enabled", nullptr}}, false, "tipo", "null");
    caso(json::array({true}), false, "ausente", "bloque que no es objeto");

    std::cout << "[test_heads_config] ml-detector: " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK"
              << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
