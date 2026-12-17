#pragma once
// sniffer/include/heads_config.hpp — [HEADS-TESTS-D305] [CONFIG-REGISTRO-D359]
// Lectores de configuracion del fast-path y de los intervalos del sniffer (reglas de Alonso, DAY305). Sin estado,
// para poder probarlos sueltos (tests/test_heads_config.cpp). Cada campo se dice en el registro, con su origen.
#include "argus/config_jsoncpp.hpp"

#include <string>

namespace sniffer::heads {

// 'enabled': booleano o texto "true"/"false" sin distinguir mayusculas; ausente o invalido -> false (APAGADO).
inline bool leer_enabled(const Json::Value& blk, const std::string& ctx, argus::config_log::Registro& reg) {
    return reg.booleano(ctx + ".enabled", argus::config_jsoncpp::booleano(blk, "enabled", true), false, "APAGADO");
}

// Entero en [mn, mx]: solo tipos enteros de JSON (un 30.0 o un "30" no valen).
inline int leer_entero(const Json::Value& blk, const std::string& clave, const std::string& ctx, int def, int mn, int mx,
                       argus::config_log::Registro& reg) {
    return static_cast<int>(reg.entero(ctx + "." + clave, argus::config_jsoncpp::entero(blk, clave), def, mn, mx));
}

}  // namespace sniffer::heads
