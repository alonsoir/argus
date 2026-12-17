#pragma once
// sniffer/include/flow_table_config.hpp — [FLOW-TABLE-D308] [CONFIG-REGISTRO-D359]
// Configuracion de la tabla de flujos del sniffer (ShardedFlowManager): un solo sitio, la seccion "flow_table" de
// sniffer.json (DEBT-SNIFFER-FLOWTABLE-CONFIG-001). Politica de Alonso (DAY291/DAY300/DAY308): el JSON es la ley y se
// lee SIEMPRE; si un campo falta, no es entero, esta fuera de rango o rompe una regla con otro, se usa el DEFECTO validado
// de flow_table_params.hpp (los mismos valores que trae sniffer.json) y el sniffer arranca igual. El valor de cada campo y su
// origen, en el registro (argus/config_registro.hpp); la linea [FLOW-TABLE] del arranque, los valores activos.
// Sin estado y sin dependencias del resto del sniffer, para probarlo suelto (tests/test_flow_expiry.cpp), como
// heads_config.hpp (DAY305).
#include "argus/config_jsoncpp.hpp"
#include "flow_table_params.hpp"

#include <cstdint>
#include <iostream>
#include <string>

namespace argus::flowtable {

// Lee la seccion "flow_table" de la raiz de sniffer.json. Dice ademas con [CONFIG-OBSOLETO] los campos de la tabla que
// ya no se usan desde DAY308 (sus valores nunca llegaron a la tabla: si siguen en un JSON, el admin cree configurado
// algo que no lo esta).
inline FlowTableParams parse_flow_table(const Json::Value& root, argus::config_log::Registro& reg,
                                        std::ostream& info = std::cout) {
    namespace cj = argus::config_jsoncpp;
    const Json::Value blk = cj::bloque(root, "flow_table");
    const FlowTableParams d{};
    FlowTableParams p{};
    const auto leer = [&](const char* clave, uint64_t def, uint64_t mn, uint64_t mx, const std::string& detalle = "",
                          const std::string& regla = "") {
        return static_cast<uint64_t>(reg.entero(std::string("flow_table.") + clave, cj::entero(blk, clave),
                                                static_cast<long long>(def), static_cast<long long>(mn),
                                                static_cast<long long>(mx), detalle, regla));
    };
    // El valor que saldria de cada campo por si solo, para mirar las reglas antes de registrar nada
    const auto previo = [&](const char* clave, uint64_t def, uint64_t mn, uint64_t mx) {
        const auto l = cj::entero(blk, clave);
        return argus::config_log::Registro::vale(l, static_cast<long long>(mn), static_cast<long long>(mx))
                   ? static_cast<uint64_t>(*l.valor) : def;
    };
    FlowTableParams v{};
    v.idle_timeout_s = previo("idle_timeout_s", d.idle_timeout_s, kIdleMin, kIdleMax);
    v.cleanup_interval_ms = previo("cleanup_interval_ms", d.cleanup_interval_ms, kCleanupMin, kCleanupMax);
    const std::string limpieza = regla_limpieza_ok(v) ? "" : "idle_timeout_s * 1000 > cleanup_interval_ms";

    p.shards = leer("shards", d.shards, kShardsMin, kShardsMax);
    p.max_flows_per_shard = leer("max_flows_per_shard", d.max_flows_per_shard, kMaxFlowsMin, kMaxFlowsMax);
    p.idle_timeout_s = leer("idle_timeout_s", d.idle_timeout_s, kIdleMin, kIdleMax, "", limpieza);
    v.idle_timeout_s = p.idle_timeout_s;
    // 0 = sin tope; kActiveMin es 1, asi que [0, kActiveMax] es todo lo que vale
    static_assert(kActiveMin == 1);
    v.active_timeout_s = previo("active_timeout_s", d.active_timeout_s, 0, kActiveMax);
    const std::string tope = regla_tope_ok(v) ? "" : "active_timeout_s = 0 (sin tope) o >= idle_timeout_s";
    p.active_timeout_s = leer("active_timeout_s", d.active_timeout_s, 0, kActiveMax, "sin tope", tope);
    p.cleanup_interval_ms = leer("cleanup_interval_ms", d.cleanup_interval_ms, kCleanupMin, kCleanupMax, "", limpieza);
    p.log_interval_s = leer("log_interval_s", d.log_interval_s, kLogMin, kLogMax);

    if (cj::campo(cj::bloque(root, "kernel_space"), "flow_timeout_seconds") != nullptr) {
        reg.obsoleto("kernel_space.flow_timeout_seconds",
                     "el campo no se usa desde DAY308 (nunca llegó a la tabla de flujos): la inactividad es "
                     "flow_table.idle_timeout_s; quítalo del JSON");
    }
    if (cj::campo(cj::bloque(cj::bloque(root, "processing"), "feature_extraction"), "flow_timeout_seconds") != nullptr) {
        reg.obsoleto("processing.feature_extraction.flow_timeout_seconds",
                     "el campo no se usa desde DAY308 (nunca llegó a la tabla de flujos): la inactividad es "
                     "flow_table.idle_timeout_s; quítalo del JSON");
    }
    if (cj::campo(root, "user_space") != nullptr) {
        reg.obsoleto("user_space", "la sección no se usa desde DAY308 (nunca llegó a la tabla de flujos): la tabla se configura en "
                                   "flow_table; quítala del JSON");
    }
    info << "[FLOW-TABLE] shards=" << p.shards << " max_flows_per_shard=" << p.max_flows_per_shard
         << " capacidad=" << p.shards * p.max_flows_per_shard << " idle_timeout_s=" << p.idle_timeout_s
         << " active_timeout_s=" << p.active_timeout_s << (p.active_timeout_s == 0 ? " (sin tope)" : "")
         << " cleanup_interval_ms=" << p.cleanup_interval_ms << " log_interval_s=" << p.log_interval_s << std::endl;
    return p;
}

}  // namespace argus::flowtable
