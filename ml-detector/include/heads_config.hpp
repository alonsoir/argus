#pragma once
// ml-detector/include/heads_config.hpp — [HEADS-TESTS-D305]
// 'enabled' de las cabezas del ml-detector (reglas de Alonso, DAY305). Sin estado, para poder probarlo suelto
// (tests/unit/test_heads_config.cpp). La lectura y el aviso, comunes: argus/config_registro.hpp [CONFIG-REGISTRO-D359].
#include "argus/config_nlohmann.hpp"

#include <string>

namespace ml_detector::heads {

// Booleano JSON o texto "true"/"false" sin distinguir mayúsculas. Ausente o cualquier otro valor -> false (cabeza
// APAGADA) con [CONFIG-DEFAULT].
inline bool read_enabled(const nlohmann::json& block, const std::string& ctx, argus::config_log::Registro& reg) {
    return reg.booleano(ctx + ".enabled", argus::config_nlohmann::booleano(block, "enabled", true), false,
                        "cabeza APAGADA");
}

}  // namespace ml_detector::heads
