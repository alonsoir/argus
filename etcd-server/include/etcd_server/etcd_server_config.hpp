#pragma once
// etcd-server/include/etcd_server/etcd_server_config.hpp — [ETCD-CONFIG-D312]
// Configuración del etcd-server: bloques "server", "secrets", "heartbeat" y "autonomy" de
// etcd-server.json
// (DEBT-ETCD-SECRETS-CONFIG-HARDCODED-001). Política de Alonso (DAY291/DAY300/DAY308/DAY312): el JSON es la ley y se
// lee SIEMPRE; si un campo falta, tiene otro tipo o está fuera de rango, se usa el DEFECTO validado (los mismos
// valores que trae etcd-server.json), se avisa con [CONFIG-DEFAULT] (campo, formato y límites) y el proceso arranca
// igual. Cada campo se dice en el registro (argus/config_registro.hpp) con su valor y su origen [CONFIG-REGISTRO-D359]; la
// línea [ETCD-CONFIG] del arranque, los valores activos.
// Los bloques "identity" (SeedClient) y "alerting" (AlertClient) tienen su propio lector y no se tocan aquí.
// Sin estado y sin dependencias del resto del etcd-server, para probarlo suelto (tests/test_etcd_server_config.cpp),
// como flow_table_config.hpp del sniffer (DAY308).
#include "argus/config_nlohmann.hpp"  // [CONFIG-REGISTRO-D359]

#include <nlohmann/json.hpp>
#include <arpa/inet.h>
#include <cstdint>
#include <iostream>
#include <string>

namespace argus::etcdcfg {

// Defectos validados: iguales a etcd-server.json. Límites: los del _doc de cada bloque del JSON.
struct EtcdServerConfig {
    std::string host = "0.0.0.0";           // server.host: IPv4 en notación decimal con puntos
    int port = 2379;                         // server.port: [1024, 65535]
    int grace_period_seconds = 300;          // secrets.grace_period_seconds: [1, 86400]
    int default_key_length_bytes = 32;       // secrets.default_key_length_bytes: [32, 64]
    int min_rotation_interval_seconds = 300; // secrets.min_rotation_interval_seconds: [1, 86400], >= grace_period
    int heartbeat_interval_seconds = 30;     // heartbeat.interval_seconds: [1, 3600]
    int heartbeat_timeout_multiplier = 3;    // heartbeat.timeout_multiplier: [2, 10]
    int heartbeat_check_interval_seconds = 10; // heartbeat.check_interval_seconds: [1, 3600], <= interval * multiplier
    int vault_check_seconds = 30;            // autonomy.vault_check_seconds: [5, 3600] [VAULT-VIGIA-D358]
    int autonomy_notice_seconds = 300;       // autonomy.notice_seconds: [10, 3600]
};

struct Resultado {
    EtcdServerConfig cfg;
    int defectos = 0;   // campos con valor por defecto (ausente, tipo, formato, rango o regla)
    int obsoletos = 0;  // campos que ya no se usan y siguen en el JSON
};

namespace detalle {
namespace cn = argus::config_nlohmann;
using argus::config_log::Registro;

// Entero en [mn, mx]: solo enteros JSON (un 300.0, un "300" o un true no valen).
inline int entero(Registro& reg, const nlohmann::json& blk, const std::string& ctx, const char* clave, int def, int mn, int mx,
                  const std::string& regla = "") {
    return static_cast<int>(reg.entero(ctx + "." + clave, cn::entero(blk, clave), def, mn, mx, "", regla));
}

// El valor que saldría del campo por sí solo, para mirar una regla entre campos antes de registrar nada.
inline int previo(const nlohmann::json& blk, const char* clave, int def, int mn, int mx) {
    const auto l = cn::entero(blk, clave);
    return Registro::vale(l, static_cast<long long>(mn), static_cast<long long>(mx)) ? static_cast<int>(*l.valor) : def;
}

// Texto con una regla propia: 'vale' decide y 'formato' se lo explica a la persona.
template <typename Vale>
std::string texto(Registro& reg, const nlohmann::json& blk, const std::string& ctx, const char* clave, const std::string& def,
                  Vale vale, const std::string& formato, const std::string& detalle = "") {
    const auto l = cn::texto(blk, clave);
    return reg.texto(ctx + "." + clave, l, def, l.valor && vale(*l.valor), formato, detalle);
}
}  // namespace detalle

inline Resultado parse_etcd_server_config(const nlohmann::json& root, argus::config_log::Registro& reg,
                                          std::ostream& info = std::cout) {
    using detalle::entero;
    using detalle::previo;
    Resultado r;
    EtcdServerConfig& c = r.cfg;
    const EtcdServerConfig d{};
    const auto antes = reg.defectos();
    const auto srv = detalle::cn::bloque(root, "server");
    const auto sec = detalle::cn::bloque(root, "secrets");
    const auto hb = detalle::cn::bloque(root, "heartbeat");
    const auto aut = detalle::cn::bloque(root, "autonomy");

    c.host = detalle::texto(reg, srv, "server", "host", d.host,
                            [](const std::string& v) {
                                in_addr a{};
                                return inet_pton(AF_INET, v.c_str(), &a) == 1;
                            },
                            "IPv4 en notación decimal con puntos, p. ej. 0.0.0.0 o 192.168.100.20");
    c.port = entero(reg, srv, "server", "port", d.port, 1024, 65535);

    // Regla ADR-004: una clave antigua no puede acumularse; la rotación mínima no baja de la gracia.
    const int gracia = previo(sec, "grace_period_seconds", d.grace_period_seconds, 1, 86400);
    const int rotacion = previo(sec, "min_rotation_interval_seconds", d.min_rotation_interval_seconds, 1, 86400);
    const std::string regla_rot = rotacion >= gracia ? "" : "min_rotation_interval_seconds >= grace_period_seconds";
    c.grace_period_seconds = entero(reg, sec, "secrets", "grace_period_seconds", d.grace_period_seconds, 1, 86400, regla_rot);
    c.default_key_length_bytes = entero(reg, sec, "secrets", "default_key_length_bytes", d.default_key_length_bytes, 32, 64);
    c.min_rotation_interval_seconds = entero(reg, sec, "secrets", "min_rotation_interval_seconds",
                                             d.min_rotation_interval_seconds, 1, 86400, regla_rot);

    // Regla: el monitor mira al menos una vez dentro del plazo de muerte de un componente.
    const int latido = previo(hb, "interval_seconds", d.heartbeat_interval_seconds, 1, 3600);
    const int multiplo = previo(hb, "timeout_multiplier", d.heartbeat_timeout_multiplier, 2, 10);
    const int mirada = previo(hb, "check_interval_seconds", d.heartbeat_check_interval_seconds, 1, 3600);
    const std::string regla_lat =
        mirada <= latido * multiplo ? "" : "check_interval_seconds <= interval_seconds * timeout_multiplier";
    c.heartbeat_interval_seconds =
        entero(reg, hb, "heartbeat", "interval_seconds", d.heartbeat_interval_seconds, 1, 3600, regla_lat);
    c.heartbeat_timeout_multiplier =
        entero(reg, hb, "heartbeat", "timeout_multiplier", d.heartbeat_timeout_multiplier, 2, 10, regla_lat);
    c.heartbeat_check_interval_seconds =
        entero(reg, hb, "heartbeat", "check_interval_seconds", d.heartbeat_check_interval_seconds, 1, 3600, regla_lat);

    c.vault_check_seconds = entero(reg, aut, "autonomy", "vault_check_seconds", d.vault_check_seconds, 5, 3600);
    c.autonomy_notice_seconds = entero(reg, aut, "autonomy", "notice_seconds", d.autonomy_notice_seconds, 10, 3600);

    // Campos que nunca hicieron nada (leídos en el código o no): si siguen, el admin cree configurado algo que no lo está.
    const auto obsoleto = [&](const nlohmann::json& blk, const std::string& ctx, const char* clave, const char* motivo) {
        if (detalle::cn::campo(blk, clave) == nullptr) return;
        std::string msg = "el campo no se usa desde DAY312 (";
        msg += motivo;
        msg += "); quítalo del JSON";
        reg.obsoleto(ctx + clave, msg);
        ++r.obsoletos;
    };
    obsoleto(srv, "server.", "worker_threads", "httplib usa su propio pool; nunca se leyó");
    obsoleto(sec, "secrets.", "enabled", "el SecretsManager siempre está activo; nunca se leyó");
    obsoleto(sec, "secrets.", "rotation_interval_hours", "no hay rotación automática; solo se escribía en el log");
    obsoleto(sec, "secrets.", "auto_generate_on_startup", "la clave se crea en la primera petición; nunca se leyó");
    obsoleto(sec, "secrets.", "storage", "las claves pasan a Vault (paso 4b.5); nunca se leyó");
    obsoleto(sec, "secrets.", "keys", "rutas de ejemplo que nadie leía");
    obsoleto(hb, "heartbeat.", "enabled", "el monitor de latidos siempre está activo; nunca se leyó");
    obsoleto(root, "", "auto_restart", "nunca se leyó; el reinicio por system() que lo usaría se borra en 4b.6 por inseguro");
    obsoleto(root, "", "security", "cifrado y compresión los decide la petición; nunca se leyó");

    r.defectos = static_cast<int>(reg.defectos() - antes);
    info << "[ETCD-CONFIG] server.host=" << c.host << " server.port=" << c.port
         << " secrets.grace_period_seconds=" << c.grace_period_seconds
         << " secrets.default_key_length_bytes=" << c.default_key_length_bytes
         << " secrets.min_rotation_interval_seconds=" << c.min_rotation_interval_seconds
         << " heartbeat.interval_seconds=" << c.heartbeat_interval_seconds
         << " heartbeat.timeout_multiplier=" << c.heartbeat_timeout_multiplier
         << " heartbeat.check_interval_seconds=" << c.heartbeat_check_interval_seconds
         << " autonomy.vault_check_seconds=" << c.vault_check_seconds
         << " autonomy.notice_seconds=" << c.autonomy_notice_seconds << std::endl;
    return r;
}

}  // namespace argus::etcdcfg
