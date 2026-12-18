#pragma once
// firewall-acl-agent/include/firewall/avisos_config.hpp — [CONFIG-REGISTRO-D359] [CONFIG-AVISO] de valores que SÍ están en el
// JSON y se aplican, pero conviene revisar. Un sitio para el texto: lo dicen main.cpp al arrancar y ZMQSubscriber en su resumen.
#include "argus/config_log.hpp"

#include <cstdint>
#include <ostream>
#include <string>
#include <vector>

namespace mldefender::firewall {

// [DDOS-MITIGACION-B1-D301] 'cortos': los escalones de la escalera por debajo de aviso_sec. Vacío: nada que decir.
inline void avisar_castigo_corto(std::ostream& os, const std::vector<std::uint32_t>& cortos, int aviso_sec) {
    if (cortos.empty()) return;
    std::string v = "[";
    for (const auto s : cortos) {
        if (v.size() > 1) v += ',';
        v += std::to_string(s);
    }
    v += ']';
    std::string msg = "escalones por debajo de ddos_mitigacion.aviso_castigo_corto_sec (";
    msg += std::to_string(aviso_sec);
    msg += " s): castigo SOLO DE PRUEBAS, no de producción";
    argus::config_log::avisar_json(os, "firewall-acl-agent", "recidivism.strike_durations_sec", v, "regla",
                                   "CFG_AVISO_CASTIGO_CORTO", msg);
}

}  // namespace mldefender::firewall
