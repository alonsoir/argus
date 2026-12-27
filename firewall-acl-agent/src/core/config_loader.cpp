//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// config_manager.cpp - JSON Configuration Parser (JSON is LAW)
//===----------------------------------------------------------------------===//

#include "firewall/config_loader.hpp"
#include "firewall/set_name_validator.hpp"
#include "argus/ip_cidr_validator.hpp"
#include "argus/irp_config.hpp"  // [IRP-CARGADOR-D355]
#include "argus/config_jsoncpp.hpp"  // [CONFIG-REGISTRO-D359]
#include "argus/json_estricto.hpp"  // [JSON-ESTRICTO-D369]
#include "firewall_observability_logger.hpp"  // los niveles de logging.level
#include "argus/safe_exec.hpp"  // validate_chain_name [CONFIG-ARRANQUE-D361]
#include <algorithm>
#include <cctype>
#include <filesystem>
#include <fstream>
#include <safe_path/safe_path.hpp>
#include <stdexcept>
#include <iostream>
#include <iomanip>
#include <map>

namespace mldefender::firewall {

// [CONFIG-REGISTRO-D359] la regla del JSON (DAY291, DAY308) vive en argus/config_registro.hpp: cada campo se dice con su
// valor y su origen; lo que no vale toma el defecto validado y el agente arranca igual.
namespace cj = ::argus::config_jsoncpp;
using ::argus::config_log::Registro;

namespace {
// [CONFIG-RETIRADOS-D361] Campos y bloques del JSON que ningún código del firewall usaba (medido DAY361: los miembros de
// la configuración marcados [[deprecated]] y compiladas las fuentes del binario; DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001),
// los que solo salían en el log (transport.*.algorithm), iptables.enable_rate_limiting (solo avisaba de que no se crea
// nada, DEBT-FW-RATELIMIT-ACCEPT-ALL-001) e iptables.rate_limit_connections (se copiaba y nadie lo leía). Salieron del
// código y del JSON de referencia. Con ellos, alerting (DEBT-ALERTING-VAULT-001: volverá con Jenkins si hace falta), el
// alias permanent_after_strikes (DAY277: el bueno es max_penalty_after_strikes; un alias induce a error) y dos campos
// que el cargador aún leía aunque el JSON ya no traía desde DAY52. Si un JSON los trae, cada uno se dice una vez con
// [CONFIG-OBSOLETO] y el agente arranca igual (decisión de Alonso DAY360). Un bloque retirado entero es una entrada;
// "*" vale cualquier clave (cada ipset de ipsets).
constexpr const char* kRetiradosD361[] = {
    // bloques enteros que no lee nadie
    "component",
    "validation",
    "metrics",
    "health_check",
    "performance",
    "security",
    "debug",
    "testing",
    "alerting",
    "ipset",  // en singular: el JSON no lo trae desde DAY52 (ipsets.blacklist), pero el cargador aún lo leía
    "operation.simulate_block",
    "operation.validation_strictness",
    "operation.max_processing_delay_ms",
    "operation.log_directory",
    "operation.enable_debug_logging",
    // LZ4 y ChaCha20-Poly1305 los fija CryptoTransport (ADR-013): solo cuentan los dos enabled
    "transport.compression.decompression_only",
    "transport.compression.algorithm",
    "transport.compression.verify_checksum",
    "transport.compression.adaptive_compression",
    "transport.encryption.decryption_only",
    "transport.encryption.etcd_token_required",
    "transport.encryption.algorithm",
    "transport.encryption.key_size",
    "transport.encryption.fallback_mode",
    "zmq.monitor_interval_sec",
    "ipsets.*.family",
    "ipsets.*.create_if_missing",
    "ipsets.*.flush_on_startup",
    "iptables.default_policy",
    "iptables.log_blocked",
    "iptables.log_prefix",
    "iptables.enable_rate_limiting",
    "iptables.rate_limit_connections",
    "iptables.create_chain",
    "iptables.insert_rule_position",
    "batch_processor.enable_batching",
    "batch_processor.flush_on_shutdown",
    "recidivism.permanent_after_strikes",
    "logging.console",
    "logging.syslog",
    "logging.max_file_size_mb",
    "logging.backup_count",
    "logging.log_protobuf_messages",
    "logging.log_zmq_events",
    "logging.log_block_decisions",
    "logging.log_performance_metrics",
    "logging._new_day23",
    "csv_batch_logger.enabled",
    "csv_batch_logger.batch_size",
    "csv_batch_logger.batch_timeout_sec",
    // SeedClient solo lee identity.component_id e identity.keys_dir
    "identity.public_key",
    "identity.private_key",
    "identity.seed_bin",
};

constexpr const char* kMsgRetirado =
    "ningún código lo usa (medido DAY361) y ya no está en el JSON de referencia: es candidato inmediato a ser borrado. "
    "Quítalo de este JSON y, por favor, abre una PR para que desaparezca también de la plantilla de la que sale";

// Las rutas concretas de 'ruta' ("a.b.c", "*" = cualquier clave) que trae el JSON, en orden. Lineal en lo que recorre.
void presentes(const Json::Value& n, const std::string& ruta, std::size_t i, const std::string& hecho,
               std::vector<std::string>& out) {
    if (!n.isObject()) return;
    const auto p = ruta.find('.', i);
    const std::string clave = ruta.substr(i, p == std::string::npos ? std::string::npos : p - i);
    const auto seguir = [&](const std::string& k) {
        const std::string r = hecho.empty() ? k : hecho + "." + k;
        if (p == std::string::npos) {
            out.push_back(r);
        } else {
            presentes(n[k], ruta, p + 1, r, out);
        }
    };
    if (clave == "*") {
        for (const auto& k : n.getMemberNames()) seguir(k);
    } else if (n.isMember(clave)) {
        seguir(clave);
    }
}

int entero(Registro& reg, const Json::Value& b, const std::string& ctx, const char* clave, int def, int mn, int mx) {
    return static_cast<int>(reg.entero(ctx + "." + clave, cj::entero(b, clave), def, mn, mx));
}

bool booleano(Registro& reg, const Json::Value& b, const std::string& ctx, const char* clave, bool def) {
    return reg.booleano(ctx + "." + clave, cj::booleano(b, clave), def);
}

// [CONFIG-CAMPOS-D361] Ruta absoluta, sin .., de hasta 255 y sin caracteres de control (la regla de manifiesto_cache).
// Solo la forma: que exista o se pueda escribir lo dice quien la abre.
bool ruta_absoluta(const std::string& v) {
    return !v.empty() && v[0] == '/' && v.size() <= 255 && v.find("..") == std::string::npos &&
           std::none_of(v.begin(), v.end(), [](char ch) { return static_cast<unsigned char>(ch) < 0x20; });
}
constexpr const char* kFormatoRuta = "ruta absoluta, sin .., de hasta 255";

// [CONFIG-CAMPOS-D361] tcp://host:puerto, la misma forma que en ml-detector (endpoint_tcp_valido): host sin espacios,
// sin control ni '/', y puerto en [1, 65535]
bool endpoint_tcp(const std::string& s) {
    const std::string pre = "tcp://";
    if (s.size() > 4096 || s.compare(0, pre.size(), pre) != 0) return false;
    const auto p = s.rfind(':');
    if (p == std::string::npos || p <= pre.size()) return false;
    for (size_t i = pre.size(); i < p; ++i) {
        const auto c = static_cast<unsigned char>(s[i]);
        if (c <= 0x20 || c == 0x7f || c == '/') return false;
    }
    const std::string puerto = s.substr(p + 1);
    if (puerto.empty() || puerto.size() > 5) return false;
    long n = 0;
    for (const char ch : puerto) {
        if (ch < '0' || ch > '9') return false;
        n = n * 10 + (ch - '0');
    }
    return n >= 1 && n <= 65535;
}

// Texto con una regla propia: vale(texto) decide, formato se lo explica a la persona
template <typename Vale>
std::string texto(Registro& reg, const Json::Value& b, const std::string& ctx, const char* clave, const std::string& def,
                  Vale vale, const std::string& formato) {
    const auto l = cj::texto(b, clave);
    return reg.texto(ctx + "." + clave, l, def, l.valor && vale(*l.valor), formato);
}
}  // namespace


// RECIDIVISM-D276
std::vector<int> ConfigLoader::parse_int_array(const Json::Value& array) {
    std::vector<int> result;
    if (array.isArray()) {
        for (const auto& item : array) {
            result.push_back(item.asInt());
        }
    }
    return result;
}

//===----------------------------------------------------------------------===//
// Main Load Function
//===----------------------------------------------------------------------===//

FirewallAgentConfig ConfigLoader::load_from_file(const std::string& config_path,
                                                    const std::string& allowed_prefix,
                                                    const std::string& prefijo_isolate) {
    std::cout << "[INFO] Loading configuration from: " << config_path << std::endl;

    // [CONFIG-CHECK-D364] sin fichero no hay configuración: una línea [CONFIG-ERROR], como el sniffer (DAY362) y el
    // ml-detector (DAY363), y la excepción, que main convierte en salida 1 y --check-config en resultado=ilegible
    const auto sin_fichero = [&](const char* motivo, const char* id, const std::string& msg) {
        ::argus::config_log::Campo c;
        c.nivel = ::argus::config_log::Nivel::error;
        c.comp = "firewall-acl-agent";
        c.campo = "fichero";
        c.valor = config_path;
        c.origen = "-c";
        c.motivo = motivo;
        c.id = id;
        c.msg = msg;
        ::argus::config_log::escribir(std::cout, c);  // el mismo flujo que el registro
        std::string e = "[CONFIG-ERROR] fichero ";
        e += motivo;
        e += ": ";
        e += config_path;
        throw std::runtime_error(e);
    };
    if (config_path.empty()) sin_fichero("vacio", "CFG_FICHERO_VACIO", "la ruta del fichero de configuración está vacía");

    // allowed_prefix es SIEMPRE fijo — nunca derivado del input.
    // Usamos resolve_config() que permite symlinks en el prefix confiable:
    // /etc/ml-defender/*.json → /vagrant/*.json en dev (paridad dev/prod).
    // (DEBT-DEV-PROD-SYMLINK-001 DAY 127)
    namespace fs = std::filesystem;
    std::string safe_config_path;
    try {
        safe_config_path = argus::safe_path::resolve_config(config_path, allowed_prefix);
    } catch (const fs::filesystem_error&) {  // un directorio de la ruta que no se puede recorrer
        sin_fichero("no_abre", "CFG_FICHERO_NO_ABRE", "el fichero de configuración no se puede abrir (permisos)");
    }
    std::error_code ec;
    if (!fs::exists(safe_config_path, ec) && !ec) {
        sin_fichero("no_existe", "CFG_FICHERO_NO_EXISTE", "el fichero de configuración no existe");
    }
    std::ifstream file(safe_config_path);
    if (!file.is_open()) {
        sin_fichero("no_abre", "CFG_FICHERO_NO_ABRE", "el fichero de configuración no se puede abrir (permisos)");
    }
    
    // Parse JSON
    Json::Value root;
    Json::CharReaderBuilder builder;
    std::string errors;
    
    if (!Json::parseFromStream(builder, file, &root, &errors)) {
        std::string msg = "el fichero no es un JSON válido: ";
        msg += ::argus::config_log::acotado(errors, 160);
        sin_fichero("no_json", "CFG_FICHERO_NO_JSON", msg);
    }
    if (!root.isObject()) {  // antes, una lista lanzaba desde jsoncpp al buscar el primer campo
        sin_fichero("no_json", "CFG_FICHERO_NO_JSON", "el fichero es JSON, pero no un objeto { … }");
    }
    
    FirewallAgentConfig config;
    Registro& reg = config.registro;  // [CONFIG-REGISTRO-D359]
    ::argus::json_estricto::avisar(file, reg);  // [JSON-ESTRICTO-D369]
    avisar_obsoletos(root, reg);      // [CONFIG-RETIRADOS-D361] antes de leer nada, sobre el JSON tal cual llegó
    
    // [CONFIG-CAMPOS-D361] cada sección, también si falta: sus campos salen entonces con su defecto y el motivo
    config.operation = parse_operation(cj::bloque(root, "operation"), reg);
    config.zmq = parse_zmq(cj::bloque(root, "zmq"), reg);
    
    // [CONFIG-ARRANQUE-D361] también sin la sección: ipsets.blacklist con sus defectos, y la cadena con el suyo
    config.ipsets = parse_ipsets(cj::bloque(root, "ipsets"), reg);
    config.iptables = parse_iptables(cj::bloque(root, "iptables"), reg);
    
    config.batch_processor = parse_batch_processor(cj::bloque(root, "batch_processor"), reg);

    // RECIDIVISM-D276: opcional -- si falta, los defectos de RecidivismConfigNew, dichos [CONFIG-REGISTRO-D359]
    config.recidivism = parse_recidivism(cj::bloque(root, "recidivism"), reg);
    // ADR-042: cargar IRP config desde isolate.json. [RUTA-CONFIG-D356] su ruta, del campo irp.isolate_json de este
    // JSON (antes, fija en el código); y los bloques que ya no se aplican, avisados.
    config.irp = parse_irp(leer_ruta_isolate(root, reg, prefijo_isolate), reg);

    {   // [DDOS-SHADOW-D293] política por víctima en sombra
        const Json::Value s = cj::bloque(root, "ddos_shadow");
        const std::string c = "ddos_shadow";
        ::mldefender::firewall::DdosShadowParams d;
        d.enabled = reg.booleano(c + ".enabled", cj::booleano(s, "enabled"), true);
        d.m = entero(reg, s, c, "m", 5, 1, 1000);
        d.n = entero(reg, s, c, "n", 5, 1, 60);
        d.k = entero(reg, s, c, "k", d.n < 3 ? d.n : 3, 1, d.n);  // k de n: nunca más que n
        if (cj::campo(s, "hold_s") != nullptr) {  // [TIMEBASE-D295]
            reg.obsoleto(c + ".hold_s", "el campo se llama hold_windows desde DAY295 (ventanas de 1 s de CLOCK_MONOTONIC del "
                                        "sniffer) y hold_s no se aplica; quítalo del JSON");
        }
        d.hold_windows = entero(reg, s, c, "hold_windows", 30, 1, 3600);  // [TIMEBASE-D295]
        d.resumen_s = entero(reg, s, c, "resumen_s", 10, 1, 3600);  // [DDOS-SHADOW-OBS-D293]
        d.lag_max_valid_s = entero(reg, s, c, "lag_max_valid_s", 600, 1, 86400);  // [TIMEBASE-D295]
        d.anomalias_detalle_max = entero(reg, s, c, "anomalias_detalle_max", 10, 0, 1000);  // [TIMEBASE-D295]
        d.seq_ventana = entero(reg, s, c, "seq_ventana", 4096, 64, 1048576);  // [TIMEBASE-SEQ-D297]
        config.ddos_shadow = d;
    }
    {   // [DDOS-MITIGACION-B1-D301] mitigacion real de la cabeza ddos_v2 (paso 3b)
        const Json::Value s = cj::bloque(root, "ddos_mitigacion");
        const std::string c = "ddos_mitigacion";
        ::mldefender::firewall::DdosMitigacionParams dm;
        dm.habilitada = reg.booleano(c + ".habilitada", cj::booleano(s, "habilitada"), false, "sombra pura, no mitiga");
        dm.min_drops_origen = entero(reg, s, c, "min_drops_origen", 1, 1, 100);
        dm.aviso_castigo_corto_sec = entero(reg, s, c, "aviso_castigo_corto_sec", 3600, 1, 2147483);
        dm.max_origenes = entero(reg, s, c, "max_origenes", 100000, 1, 10000000);
        config.ddos_mitigacion = dm;
    }
    // [FW-CSV-CLAVE-B2-D316]
    config.hmac_key_check_interval_seconds =
        entero(reg, cj::bloque(root, "hmac_key"), "hmac_key", "check_interval_seconds", 60, 10, 3600);
    {   // [PROTEGIDOS-MANIFIESTO-D318] ADR-060 sección 6. Los rangos NO están aquí: salen del manifiesto firmado.
        auto& pc = config.protegidos;
        const Json::Value p = cj::bloque(root, "protegidos");
        const std::string c = "protegidos";
        if (cj::campo(root, "ddos_protegidos") != nullptr) {
            reg.obsoleto("ddos_protegidos", "el bloque ya no se lee (ADR-060): los rangos protegidos salen SOLO del manifiesto "
                                            "firmado; quítalo del JSON");
        }
        // Sin defecto posible: un identificador inventado buscaría el manifiesto de otra planta
        const auto id = [&](const char* k) {
            const auto l = cj::texto(p, k);
            if (l.valor && !l.valor->empty() && l.valor->size() <= 64 &&
                std::all_of(l.valor->begin(), l.valor->end(),
                            [](char ch) { return (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') || ch == '-'; })) {
                reg.json(c + "." + k, *l.valor);
                return *l.valor;
            }
            std::string msg = l.hay ? "valor no válido en el JSON: " : "falta en el JSON";
            if (l.hay) msg += ::argus::config_log::acotado(l.crudo);
            msg += "; formato: [a-z0-9-], de 1 a 64; sin él no hay manifiesto verificado (candado cerrado)";
            reg.aviso(c + "." + k, !l.hay ? "ausente" : !l.valor ? "tipo" : "formato", msg);
            return std::string();
        };
        pc.hospital_id = id("hospital_id");
        pc.despliegue_id = id("despliegue_id");
        pc.set_name = texto(reg, p, c, "set_name", pc.set_name,
                            [](const std::string& v) { return v.size() <= 29 && is_valid_set_name(v); },
                            "[A-Za-z0-9_-], de 1 a 29");
        pc.manifiesto_cache = texto(
            reg, p, c, "manifiesto_cache", pc.manifiesto_cache,
            [](const std::string& v) {
                return !v.empty() && v[0] == '/' && v.size() <= 255 && v.find("..") == std::string::npos &&
                       std::none_of(v.begin(), v.end(), [](char ch) { return static_cast<unsigned char>(ch) < 0x20; });
            },
            "ruta absoluta, sin .., de hasta 255");
        pc.aviso_sec = entero(reg, p, c, "aviso_sec", pc.aviso_sec, 30, 86400);
        pc.consulta_sec = entero(reg, p, c, "consulta_sec", pc.consulta_sec, 5, 3600);  // 8e.3c (F-E)
        pc.comprobacion_kernel_sec =  // [PROTEGIDOS-VIGIA-D320] 8e.4a (ADR-060 D8)
            entero(reg, p, c, "comprobacion_kernel_sec", pc.comprobacion_kernel_sec, 5, 3600);
        {   // [PROTEGIDOS-ANTISPOOF-D320] 8e.4b (ADR-060 D8, H-B..H-E): protegidos.antispoof
            auto& ac = pc.antispoof;
            const Json::Value a = cj::bloque(p, "antispoof");
            const std::string ca = c + ".antispoof";
            const auto nombre = [&](const char* k, const std::string& def, std::size_t max, bool es_set) {
                return texto(reg, a, ca, k, def,
                             [max, es_set](const std::string& v) {
                                 return !v.empty() && v.size() <= max && v[0] != '-' &&
                                        std::all_of(v.begin(), v.end(), [](char ch) {
                                            return std::isalnum(static_cast<unsigned char>(ch)) || ch == '_' || ch == '-';
                                        }) && (!es_set || is_valid_set_name(v));
                             },
                             max == 24 ? "[A-Za-z0-9_-], de 1 a 24" : "[A-Za-z0-9_-], de 1 a 29");
            };
            ac.cadena = nombre("cadena", ac.cadena, 24, false);
            ac.set_redes = nombre("set_redes", ac.set_redes, 29, true);
            ac.set_ips_mac = nombre("set_ips_mac", ac.set_ips_mac, 29, true);
            ac.set_mac = nombre("set_mac", ac.set_mac, 29, true);
            ac.log_por_minuto = entero(reg, a, ca, "log_por_minuto", ac.log_por_minuto, 1, 600);
            ac.log_rafaga = entero(reg, a, ca, "log_rafaga", ac.log_rafaga, 1, 100);
            // Cuatro sets de tipos distintos: un nombre repetido haría chocar los tipos en el kernel.
            const std::vector<std::string> nombres{pc.set_name, ac.set_redes, ac.set_ips_mac, ac.set_mac};
            for (std::size_t i = 0; i < nombres.size(); ++i) {
                for (std::size_t j = i + 1; j < nombres.size(); ++j) {
                    if (nombres[i] == nombres[j]) {
                        ac.valido = false;
                        ac.motivo_invalido = "el set " + nombres[i] + " aparece dos veces entre protegidos.set_name y "
                                             "protegidos.antispoof.set_*";
                    }
                }
            }
            if (!ac.valido) {
                std::string msg = ac.motivo_invalido;
                msg += ": el antispoofing NO se instala; cada set necesita su propio nombre";
                reg.aviso(ca, "regla", msg);
            }
        }
        // D-C: los endpoints del etcd-server (los valida etcd-client; aquí solo se copian para comparar)
        if (root.isMember("etcd") && root["etcd"].isObject() && root["etcd"]["endpoints"].isArray()) {
            for (const auto& e : root["etcd"]["endpoints"]) {
                if (e.isString()) pc.etcd_endpoints.push_back(e.asString());
            }
        }
    }
    
    config.logging = parse_logging(cj::bloque(root, "logging"), reg);
    // [LOG-LEVEL-D296] siempre, también sin la sección: antes, sin ella, quedaba debug en silencio [CONFIG-REGISTRO-D359]
    config.logging.level = texto(
        reg, cj::bloque(root, "logging"), "logging", "level", "info",
        [](const std::string& v) {
            using OL = observability::ObservabilityLogger;
            OL::Level lvl = OL::Level::LOG_INFO;
            return OL::parse_level(v, lvl);
        },
        "debug|info|batch|ipset|warn|error|crash");

    if (root.isMember("etcd")) {
        config.etcd = parse_etcd(root["etcd"]);
    }

    // Day 23: transporte; Day 61: directorio de los CSV de bloqueos
    config.transport = parse_transport(cj::bloque(root, "transport"), reg);
    config.csv_batch_logger = parse_csv_batch_logger(cj::bloque(root, "csv_batch_logger"), reg);
    // DAY 155: autonomy (DEBT-FIREWALL-DENY-SELECTIVE-001). [CONFIG-ARRANQUE-D361] sin la sección o con valores que no
    // valen, sus defectos (whitelist_cidrs: las tres redes privadas) y el agente arranca igual
    config.autonomy = parse_autonomy(cj::bloque(root, "autonomy"), reg);
    config.avisos_repetir_segundos = cj::repetir_segundos(root, reg);  // [CONFIG-REGISTRO-D359]
    std::cout << "[INFO] ✓ Configuration loaded successfully" << std::endl;
    if (config.operation.dry_run) {
        std::cout << "[INFO] ⚠️  DRY-RUN MODE ENABLED - No actual firewall changes will be made" << std::endl;
    }

    return config;
}

//===----------------------------------------------------------------------===//
// Section Parsers
//===----------------------------------------------------------------------===//

// [CONFIG-CAMPOS-D361] Los defectos son los de los structs de config_loader.hpp, los mismos valores que trae el
// firewall.json del repo (regla DAY308). Los rangos son de cordura, provisionales: los buenos saldrán de medir en un lab
// mayor (el ADR de los valores según el hardware). Ninguno impide arrancar.
OperationConfig ConfigLoader::parse_operation(const Json::Value& json, Registro& reg) {
    OperationConfig config;
    config.dry_run = booleano(reg, json, "operation", "dry_run", config.dry_run);
    return config;
}

ZMQConfigNew ConfigLoader::parse_zmq(const Json::Value& json, Registro& reg) {
    ZMQConfigNew config;
    const std::string c = "zmq";
    config.endpoint = texto(reg, json, c, "endpoint", config.endpoint, endpoint_tcp, "tcp://host:puerto, puerto en [1, 65535]");
    config.topic = texto(
        reg, json, c, "topic", config.topic,
        [](const std::string& v) {
            return v.size() <= 255 &&
                   std::none_of(v.begin(), v.end(), [](char ch) { return static_cast<unsigned char>(ch) < 0x20; });
        },
        "texto de hasta 255, sin caracteres de control; vacío = todos los mensajes");
    config.recv_timeout_ms = entero(reg, json, c, "recv_timeout_ms", config.recv_timeout_ms, 1, 60000);
    config.linger_ms = entero(reg, json, c, "linger_ms", config.linger_ms, 0, 60000);
    config.reconnect_interval_ms = entero(reg, json, c, "reconnect_interval_ms", config.reconnect_interval_ms, 10, 60000);
    // nunca menos que el intervalo base: el máximo del retroceso exponencial
    config.max_reconnect_interval_ms = entero(reg, json, c, "max_reconnect_interval_ms",
                                              std::max(config.max_reconnect_interval_ms, config.reconnect_interval_ms),
                                              config.reconnect_interval_ms, 600000);
    config.enable_reconnect = booleano(reg, json, c, "enable_reconnect", config.enable_reconnect);
    config.high_water_mark = entero(reg, json, c, "high_water_mark", config.high_water_mark, 1, 1000000);
    return config;
}

IPSetConfigNew ConfigLoader::parse_ipset(const Json::Value& json, Registro& reg, const std::string& ctx) {
    IPSetConfigNew config;
    // set_name lo lee parse_ipsets (el defecto solo existe para blacklist); set_type, ídem
    config.set_type = cj::texto(json, "set_type").valor.value_or("hash:ip");
    config.hash_size = entero(reg, json, ctx, "hash_size", config.hash_size, 64, 1048576);
    config.max_elements = entero(reg, json, ctx, "max_elements", config.max_elements, 1, 10000000);
    // 0 = sin caducidad; el techo, el medido de ipset (como recidivism)
    config.timeout = entero(reg, json, ctx, "timeout", config.timeout, 0, 2147483);
    config.comment = booleano(reg, json, ctx, "comment", config.comment);  // [CONFIG-ARRANQUE-D361] booleano
    return config;
}

// [CONFIG-ARRANQUE-D361] H-2: set_name llega a ipset como argumento y el agente corre como root: allow-list estricta
// ([A-Za-z0-9_-], de 1 a 31, sin '-' inicial). Un nombre que no vale nunca se aplica. blacklist siempre existe: sin el
// bloque, o con un nombre que no vale, sus defectos (los del JSON del repo) con [CONFIG-DEFAULT]; el agente arranca y
// bloquea igual (decisión de Alonso DAY361). Otro ipset sin nombre válido no se crea, con [CONFIG-AVISO]. Las claves
// que empiezan por _ son documentación.
std::map<std::string, IPSetConfigNew> ConfigLoader::parse_ipsets(const Json::Value& json, Registro& reg) {
    std::map<std::string, IPSetConfigNew> ipsets;
    const auto nombre_vale = [](const std::string& v) { return is_valid_set_name(v); };
    const std::string formato = "[A-Za-z0-9_-], de 1 a 31, sin '-' inicial";

    std::vector<std::string> claves = json.isObject() ? json.getMemberNames() : std::vector<std::string>{};
    if (std::find(claves.begin(), claves.end(), "blacklist") == claves.end()) claves.insert(claves.begin(), "blacklist");
    for (const auto& key : claves) {
        if (!key.empty() && key[0] == '_') continue;
        const Json::Value b = cj::bloque(json, key);
        const std::string ctx = "ipsets." + key;
        const auto l = cj::texto(b, "set_name");
        std::string nombre;
        if (key == "blacklist") {
            nombre = reg.texto(ctx + ".set_name", l, "ml_defender_blacklist_test", l.valor && nombre_vale(*l.valor), formato);
        } else if (l.valor && nombre_vale(*l.valor)) {
            nombre = *l.valor;
            reg.json(ctx + ".set_name", nombre);
        } else {
            std::string msg = l.hay ? "valor no válido en el JSON: " + ::argus::config_log::acotado(l.crudo) : "falta en el JSON";
            msg += "; formato: " + formato + "; este ipset NO se crea";
            reg.aviso(ctx + ".set_name", !l.hay ? "ausente" : !l.valor ? "tipo" : "formato", msg);
            continue;
        }
        ipsets[key] = parse_ipset(b, reg, ctx);
        ipsets[key].set_name = nombre;
        ipsets[key].set_type = texto(  // [DDOS-MITIGACION-B1-D301] el tipo sale del JSON
            reg, b, ctx, "set_type", "hash:ip",
            [](const std::string& v) { return v == "hash:ip" || v == "hash:net"; }, "hash:ip|hash:net");
    }
    return ipsets;
}

IPTablesConfigNew ConfigLoader::parse_iptables(const Json::Value& json, Registro& reg) {
    IPTablesConfigNew config;
    // [CONFIG-ARRANQUE-D361] la misma allow-list que aplica IPTablesWrapper (validate_chain_name, safe_exec.hpp)
    config.chain_name = texto(reg, json, "iptables", "chain_name", config.chain_name,
                              [](const std::string& v) { return validate_chain_name(v); }, "[A-Za-z0-9_-], de 1 a 29");
    return config;
}

// [RUTA-CONFIG-D356] irp.isolate_json (ver config_loader.hpp)
std::string ConfigLoader::leer_ruta_isolate(const Json::Value& root, Registro& reg, const std::string& prefijo) {
    const std::string campo = "irp.isolate_json";
    const auto l = cj::texto(cj::bloque(root, "irp"), "isolate_json");
    std::string motivo = !l.hay ? "ausente" : !l.valor ? "tipo" : l.valor->empty() ? "vacio" : "";
    if (motivo.empty()) {
        const std::string normal = std::filesystem::path(*l.valor).lexically_normal().string();
        if (normal.rfind(prefijo, 0) == 0) {
            reg.json(campo, normal);  // lo que se aplica es lo que se dice
            return normal;
        }
        motivo = "prefijo";
    }
    std::string formato = "ruta absoluta de isolate.json, bajo ";
    formato += prefijo;
    reg.defecto(campo, kRutaIsolateDefecto, motivo, formato, l.crudo);
    return kRutaIsolateDefecto;
}

// [CONFIG-RETIRADOS-D361] lo que el firewall ya no lee (ver config_loader.hpp)
void ConfigLoader::avisar_obsoletos(const Json::Value& root, Registro& reg) {
    for (const char* campo : kRetiradosD361) {
        std::vector<std::string> hay;
        presentes(root, campo, 0, "", hay);
        for (const auto& c : hay) reg.obsoleto(c, kMsgRetirado);
    }
}

std::vector<std::string> ConfigLoader::campos_retirados() {
    return {std::begin(kRetiradosD361), std::end(kRetiradosD361)};
}

IrpConfig ConfigLoader::parse_irp(const std::string& isolate_json_path, Registro& reg) {
    // [IRP-CARGADOR-D355] DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001: el cargador común (validado; no lanza nunca).
    // Antes (DEBT-IRP-AUTOISO-FALSE-001, DAY144): sin fichero, JSON roto o sin auto_isolate, el agente no arrancaba.
    // Ahora (regla de Alonso DAY291, decisión DAY355): arranca sin aislamiento automático (auto_isolate=false), lo dice
    // con [CONFIG-DEFAULT] o [CONFIG-AVISO] (campos isolate.*, en el registro del firewall) y avisa cada protegidos.aviso_sec ([IRP-AVISO]); el resto del firewall sigue protegiendo.
    const auto c = argus::irp::IsolateConfig::cargar(isolate_json_path, reg);
    IrpConfig cfg;
    cfg.auto_isolate             = c.auto_isolate;
    cfg.threat_score_threshold   = static_cast<float>(c.threat_score_threshold);
    cfg.isolate_interface        = c.isolate_interface;
    cfg.isolate_config_path      = isolate_json_path;
    cfg.auto_isolate_event_types = c.auto_isolate_event_types;
    cfg.avisos                   = argus::irp::avisos(c);
    return cfg;
}

BatchProcessorConfigNew ConfigLoader::parse_batch_processor(const Json::Value& json, Registro& reg) {
    BatchProcessorConfigNew config;
    const std::string c = "batch_processor";
    config.batch_size_threshold = entero(reg, json, c, "batch_size_threshold", config.batch_size_threshold, 1, 100000);
    config.batch_time_threshold_ms = entero(reg, json, c, "batch_time_threshold_ms", config.batch_time_threshold_ms, 1, 60000);
    config.max_pending_ips = entero(reg, json, c, "max_pending_ips", config.max_pending_ips, 1, 10000000);
    config.min_confidence = static_cast<float>(
        reg.real(c + ".min_confidence", cj::real(json, "min_confidence"), config.min_confidence, 0.0, 1.0));
    return config;
}

// RECIDIVISM-D276
RecidivismConfigNew ConfigLoader::parse_recidivism(const Json::Value& json, Registro& reg) {
    RecidivismConfigNew config;
    const std::string c = "recidivism";
    config.enabled = booleano(reg, json, c, "enabled", config.enabled);
    {   // [DDOS-MITIGACION-B1-D301] escalera validada; si no vale, la de produccion (la de RecidivismConfigNew)
        const std::string campo = "recidivism.strike_durations_sec";
        const auto* a = cj::campo(json, "strike_durations_sec");
        const bool lista = a != nullptr && a->isArray();
        const auto vale = [](const Json::Value& e) { return e.isInt() && e.asInt() >= 1 && e.asInt() <= 2147483; };
        if (lista && !a->empty() && std::all_of(a->begin(), a->end(), vale)) {
            config.strike_durations_sec = parse_int_array(*a);
            reg.json(campo, cj::crudo(*a));
        } else {
            std::string def = "[";
            for (const int s : config.strike_durations_sec) {
                if (def.size() > 1) def += ',';
                def += std::to_string(s);
            }
            def += ']';
            reg.defecto(campo, def, a == nullptr ? "ausente" : lista ? "formato" : "tipo",
                        "lista no vacía de enteros en [1, 2147483] s", a == nullptr ? "" : cj::crudo(*a),
                        "la escalera de producción");
        }
    }
    // DAY277-NEVER-PERMANENT: ya no existe bloqueo permanente. [CONFIG-RETIRADOS-D361] el nombre antiguo
    // (permanent_after_strikes) ya no se lee: lo avisa avisar_obsoletos
    // 0 es válido: el castigo máximo desde el 1.er strike (BatchProcessor lo avisa)
    config.max_penalty_after_strikes = entero(reg, json, c, "max_penalty_after_strikes", config.max_penalty_after_strikes, 0, 1000);
    config.max_penalty_sec = entero(reg, json, c, "max_penalty_sec", config.max_penalty_sec, 1, 2147483);  // techo de ipset
    config.quiet_period_reset_sec = entero(reg, json, c, "quiet_period_reset_sec", config.quiet_period_reset_sec, 1, 31536000);
    config.max_tracked_ips = entero(reg, json, c, "max_tracked_ips", config.max_tracked_ips, 1, 10000000);
    config.overflow_log_path = texto(reg, json, c, "overflow_log_path", config.overflow_log_path, ruta_absoluta, kFormatoRuta);
    return config;
}

LoggingConfigNew ConfigLoader::parse_logging(const Json::Value& json, Registro& reg) {
    LoggingConfigNew config;
    // level lo lee load_from_file, también cuando falta la sección [CONFIG-REGISTRO-D359]. [CONFIG-CAMPOS-D361] el defecto
    // de file, el del JSON (antes, /vagrant/firewall-acl-agent/build/logs/firewall-agent.log)
    config.file = texto(reg, json, "logging", "file", config.file, ruta_absoluta, kFormatoRuta);
    return config;
}

void ConfigLoader::log_config_summary(const FirewallAgentConfig& config) {
    std::cout << "\n╔════════════════════════════════════════════════════════╗\n"
              << "║  Firewall ACL Agent Configuration Summary             ║\n"
              << "╚════════════════════════════════════════════════════════╝\n";

    std::cout << "\n[Operation]\n"
              << "  Dry-Run:         " << (config.operation.dry_run ? "ENABLED ⚠️" : "DISABLED") << "\n";

    std::cout << "\n[ZMQ]\n"
              << "  Endpoint:        " << config.zmq.endpoint << "\n"
              << "  Topic:           " << config.zmq.topic << "\n"
              << "  Timeout:         " << config.zmq.recv_timeout_ms << "ms\n";

    for (const auto& [clave, ips] : config.ipsets) {  // [CONFIG-RETIRADOS-D361] los de verdad, no el bloque "ipset" muerto
        std::cout << "\n[IPSet " << clave << "]\n"
                  << "  Name:            " << ips.set_name << "\n"
                  << "  Type:            " << ips.set_type << "\n"
                  << "  Max Elements:    " << ips.max_elements << "\n"
                  << "  Timeout:         " << ips.timeout << "s\n";
    }

    std::cout << "\n[IPTables]\n"
              << "  Chain:           " << config.iptables.chain_name << "\n";

    std::cout << "\n[Batch Processor]\n"
              << "  Batch Size:      " << config.batch_processor.batch_size_threshold << "\n"
              << "  Min Confidence:  " << config.batch_processor.min_confidence << "\n";

    std::cout << std::endl;
}

//===----------------------------------------------------------------------===//
// Etcd Parser
//===----------------------------------------------------------------------===//

EtcdConfig ConfigLoader::parse_etcd(const Json::Value& json) {
    // [ETCD-CLIENTE-D316] F1: antes, sin endpoints quedaba un vector vacío y main.cpp leía endpoints[0]
    // (comportamiento indefinido). Ahora el bloque viaja entero a la librería, que valida y registra cada campo.
    EtcdConfig config;
    Json::StreamWriterBuilder w;
    w["indentation"] = "";
    config.bloque_json = Json::writeString(w, json);
    return config;
}

//===----------------------------------------------------------------------===//
// Transport Parser (Day 23)
//===----------------------------------------------------------------------===//

TransportConfig ConfigLoader::parse_transport(const Json::Value& json, Registro& reg) {
    TransportConfig config;
    // [CONFIG-CAMPOS-D361] defecto true, como el JSON (antes, false): sin el campo, el firewall sigue descifrando
    config.compression.enabled = booleano(reg, cj::bloque(json, "compression"), "transport.compression", "enabled", true);
    config.encryption.enabled = booleano(reg, cj::bloque(json, "encryption"), "transport.encryption", "enabled", true);
    return config;
}
//===----------------------------------------------------------------------===//
// CSV Batch Logger Parser (Day 59)
//===----------------------------------------------------------------------===//

CsvBatchLoggerConfig ConfigLoader::parse_csv_batch_logger(const Json::Value& json, Registro& reg) {
    CsvBatchLoggerConfig config;
    config.output_dir = texto(reg, json, "csv_batch_logger", "output_dir", config.output_dir, ruta_absoluta, kFormatoRuta);
    return config;
}
    //===----------------------------------------------------------------------===//
    // Autonomy Parser (DAY 155 — DEBT-FIREWALL-DENY-SELECTIVE-001)
    //===----------------------------------------------------------------------===//

AutonomyConfig ConfigLoader::parse_autonomy(const Json::Value& json, Registro& reg) {
    AutonomyConfig config;
    const std::string c = "autonomy";
    // H-2 DAY190 — DEBT-AUTONOMY-REACTOR-CWE78-001 (CWE-78): cada CIDR llega a iptables -s <cidr> (autonomy_reactor.cpp)
    // bajo root, como un argumento de execv sin shell (DAY347). Allowlist estricta ANTES de aceptar. [CONFIG-ARRANQUE-D361]
    // un solo elemento que no vale y la lista ENTERA toma el defecto: nunca se aplica a medias ni con el valor malo.
    {
        const std::string campo = c + ".whitelist_cidrs";
        const auto* a = cj::campo(json, "whitelist_cidrs");
        const bool lista = a != nullptr && a->isArray();
        const auto vale = [](const Json::Value& e) { return e.isString() && ::argus::is_valid_ip_cidr(e.asString()); };
        // en el log, [a,b,c] sin comillas (como la escalera de recidivism): ya validados, solo llevan [0-9a-fA-F.:/]
        const auto en_linea = [](const std::vector<std::string>& v) {
            std::string t = "[";
            for (const auto& x : v) {
                if (t.size() > 1) t += ',';
                t += x;
            }
            return t + ']';
        };
        if (lista && !a->empty() && a->size() <= 256 && std::all_of(a->begin(), a->end(), vale)) {
            config.whitelist_cidrs.clear();
            for (const auto& e : *a) config.whitelist_cidrs.push_back(e.asString());
            reg.json(campo, en_linea(config.whitelist_cidrs));
        } else {
            reg.defecto(campo, en_linea(kWhitelistCidrsDefecto), a == nullptr ? "ausente" : lista ? "formato" : "tipo",
                        "lista de 1 a 256 CIDR IPv4/IPv6 ([0-9a-fA-F.:/], prefijo en rango)", a == nullptr ? "" : cj::crudo(*a),
                        "las tres redes privadas");
        }
    }
    config.reconcile_interval_sec = entero(reg, json, c, "reconcile_interval_sec", config.reconcile_interval_sec, 10, 3600);
    config.zmq_endpoint = texto(
        reg, json, c, "zmq_endpoint", config.zmq_endpoint,
        [](const std::string& v) { return endpoint_tcp(v) || (v.rfind("ipc://", 0) == 0 && ruta_absoluta(v.substr(6))); },
        "ipc:// y una ruta absoluta, o tcp://host:puerto");
    return config;
}

} // namespace mldefender::firewall