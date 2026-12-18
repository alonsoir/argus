//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// config_manager.cpp - JSON Configuration Parser (JSON is LAW)
//===----------------------------------------------------------------------===//

#include "firewall/config_loader.hpp"
#include "firewall/set_name_validator.hpp"
#include "argus/ip_cidr_validator.hpp"
#include "argus/irp_config.hpp"  // [IRP-CARGADOR-D355]
#include "argus/config_jsoncpp.hpp"  // [CONFIG-REGISTRO-D359]
#include "firewall_observability_logger.hpp"  // los niveles de logging.level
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
int entero(Registro& reg, const Json::Value& b, const std::string& ctx, const char* clave, int def, int mn, int mx) {
    return static_cast<int>(reg.entero(ctx + "." + clave, cj::entero(b, clave), def, mn, mx));
}

// Texto con una regla propia: vale(texto) decide, formato se lo explica a la persona
template <typename Vale>
std::string texto(Registro& reg, const Json::Value& b, const std::string& ctx, const char* clave, const std::string& def,
                  Vale vale, const std::string& formato) {
    const auto l = cj::texto(b, clave);
    return reg.texto(ctx + "." + clave, l, def, l.valor && vale(*l.valor), formato);
}
}  // namespace

//===----------------------------------------------------------------------===//
// Template Implementations
//===----------------------------------------------------------------------===//

template<typename T>
T ConfigLoader::get_required(const Json::Value& json, const std::string& key, 
                              const std::string& context, const std::string& config_path) {
    if (!json.isMember(key)) {
        throw std::invalid_argument(
            "❌ MISSING REQUIRED FIELD: '" + key + "' in [" + context + "]\n"
            "   Config file: " + config_path + "\n"
            "   Fix: Add '" + key + "' to the JSON and restart"
        );
    }
    
    if constexpr (std::is_same_v<T, std::string>) {
        return json[key].asString();
    } else if constexpr (std::is_same_v<T, int>) {
        return json[key].asInt();
    } else if constexpr (std::is_same_v<T, float>) {
        return json[key].asFloat();
    } else if constexpr (std::is_same_v<T, bool>) {
        return json[key].asBool();
    } else {
        throw std::invalid_argument("Unsupported type in get_required");
    }
}

template<typename T>
T ConfigLoader::get_optional(const Json::Value& json, const std::string& key, const T& default_value) {
    if (!json.isMember(key)) {
        return default_value;
    }
    
    if constexpr (std::is_same_v<T, std::string>) {
        return json[key].asString();
    } else if constexpr (std::is_same_v<T, int>) {
        return json[key].asInt();
    } else if constexpr (std::is_same_v<T, float>) {
        return json[key].asFloat();
    } else if constexpr (std::is_same_v<T, bool>) {
        return json[key].asBool();
    } else {
        return default_value;
    }
}

std::vector<std::string> ConfigLoader::parse_string_array(const Json::Value& array) {
    std::vector<std::string> result;
    if (array.isArray()) {
        for (const auto& item : array) {
            result.push_back(item.asString());
        }
    }
    return result;
}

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
                                                    const std::string& allowed_prefix) {
    std::cout << "[INFO] Loading configuration from: " << config_path << std::endl;

    // allowed_prefix es SIEMPRE fijo — nunca derivado del input.
    // Usamos resolve_config() que permite symlinks en el prefix confiable:
    // /etc/ml-defender/*.json → /vagrant/*.json en dev (paridad dev/prod).
    // (DEBT-DEV-PROD-SYMLINK-001 DAY 127)
    namespace fs = std::filesystem;
    const auto safe_config_path =
        argus::safe_path::resolve_config(config_path, allowed_prefix);
    std::ifstream file(safe_config_path);
    if (!file.is_open()) {
        throw std::runtime_error(
            "❌ CANNOT OPEN CONFIG FILE: " + config_path + "\n"
            "   Check that the file exists and has read permissions"
        );
    }
    
    // Parse JSON
    Json::Value root;
    Json::CharReaderBuilder builder;
    std::string errors;
    
    if (!Json::parseFromStream(builder, file, &root, &errors)) {
        throw std::runtime_error(
            "❌ INVALID JSON in " + config_path + "\n"
            "   Parse error: " + errors + "\n"
            "   Fix the JSON syntax and restart"
        );
    }
    
    FirewallAgentConfig config;
    Registro& reg = config.registro;  // [CONFIG-REGISTRO-D359]
    
    // Parse each section
    if (root.isMember("operation")) {
        config.operation = parse_operation(root["operation"]);
    }
    
    if (root.isMember("zmq")) {
        config.zmq = parse_zmq(root["zmq"]);
    }
    
    if (root.isMember("ipset")) {
        config.ipset = parse_ipset(root["ipset"]);
    }
    
    if (root.isMember("ipsets")) {
        config.ipsets = parse_ipsets(root["ipsets"], reg);
    }
    
    if (root.isMember("iptables")) {
        config.iptables = parse_iptables(root["iptables"]);
    }
    
    if (root.isMember("batch_processor")) {
        config.batch_processor = parse_batch_processor(root["batch_processor"]);
    }

    // RECIDIVISM-D276: opcional -- si falta, los defectos de RecidivismConfigNew, dichos [CONFIG-REGISTRO-D359]
    config.recidivism = parse_recidivism(cj::bloque(root, "recidivism"), reg);
    // ADR-042: cargar IRP config desde isolate.json. [RUTA-CONFIG-D356] su ruta, del campo irp.isolate_json de este
    // JSON (antes, fija en el código); y los bloques que ya no se aplican, avisados.
    config.irp = parse_irp(leer_ruta_isolate(root, reg));
    avisar_obsoletos(root, reg);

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
    
    if (root.isMember("validation")) {
        config.validation = parse_validation(root["validation"]);
    }
    
    if (root.isMember("logging")) {
        config.logging = parse_logging(root["logging"]);
    }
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

    // ✅ Day 23: Transport configuration
    if (root.isMember("transport")) {
        config.transport = parse_transport(root["transport"]);
    }

    // ✅ Day 61: CSV batch logger config (proper parser)
    if (root.isMember("csv_batch_logger")) {
        config.csv_batch_logger = parse_csv_batch_logger(root["csv_batch_logger"]);
        std::cout << "[INFO] CSV batch logger output_dir: "
                  << config.csv_batch_logger.output_dir << std::endl;
    }
    // DAY 155: autonomy — REQUERIDO. Sin esta sección el reactor
    // no sabe qué subredes proteger. Fail-fast explícito.
    if (!root.isMember("autonomy")) {
        throw std::runtime_error(
            "❌ MISSING REQUIRED SECTION: 'autonomy' en " + config_path + "\n"
            "   Fix: Añadir sección 'autonomy' con 'whitelist_cidrs' al JSON.\n"
            "   Ver DEBT-FIREWALL-DENY-SELECTIVE-001."
        );
    }
    config.autonomy = parse_autonomy(root["autonomy"], config_path);
    config.avisos_repetir_segundos = cj::repetir_segundos(root, reg);  // [CONFIG-REGISTRO-D359]
    // Validate configuration
    validate_config(config);

    std::cout << "[INFO] ✓ Configuration loaded successfully" << std::endl;
    if (config.operation.dry_run) {
        std::cout << "[INFO] ⚠️  DRY-RUN MODE ENABLED - No actual firewall changes will be made" << std::endl;
    }

    return config;
}

//===----------------------------------------------------------------------===//
// Section Parsers
//===----------------------------------------------------------------------===//

OperationConfig ConfigLoader::parse_operation(const Json::Value& json) {
    OperationConfig config;
    config.dry_run = get_optional<bool>(json, "dry_run", true);

    // Default log directory (can be overridden by csv_batch_logger in load_from_file)
    config.log_directory = get_optional<std::string>(json, "log_directory",
        "/vagrant/firewall-acl-agent/build/logs");

    config.enable_debug_logging = get_optional<bool>(json, "enable_debug_logging", true);
    config.simulate_block = get_optional<bool>(json, "simulate_block", true);
    config.validation_strictness = get_optional<std::string>(json, "validation_strictness", "high");
    config.max_processing_delay_ms = get_optional<int>(json, "max_processing_delay_ms", 10);

    return config;
}

ZMQConfigNew ConfigLoader::parse_zmq(const Json::Value& json) {
    ZMQConfigNew config;
    config.endpoint = get_optional<std::string>(json, "endpoint", "tcp://localhost:5572");
    config.topic = get_optional<std::string>(json, "topic", "BlockRequest");
    config.recv_timeout_ms = get_optional<int>(json, "recv_timeout_ms", 1000);
    config.linger_ms = get_optional<int>(json, "linger_ms", 1000);
    config.reconnect_interval_ms = get_optional<int>(json, "reconnect_interval_ms", 1000);
    config.max_reconnect_interval_ms = get_optional<int>(json, "max_reconnect_interval_ms", 30000);
    config.enable_reconnect = get_optional<bool>(json, "enable_reconnect", true);
    config.high_water_mark = get_optional<int>(json, "high_water_mark", 1000);
    config.monitor_interval_sec = get_optional<int>(json, "monitor_interval_sec", 30);
    return config;
}

IPSetConfigNew ConfigLoader::parse_ipset(const Json::Value& json) {
    IPSetConfigNew config;
    config.set_name = get_optional<std::string>(json, "set_name", "ml_defender_blacklist_test");
    config.set_type = cj::texto(json, "set_type").valor.value_or("hash:ip");  // en ipsets lo valida parse_ipsets
    config.hash_size = get_optional<int>(json, "hash_size", 1024);
    config.max_elements = get_optional<int>(json, "max_elements", 1000);
    config.timeout = get_optional<int>(json, "timeout", 3600);
    config.comment = get_optional<std::string>(json, "comment", "ML Defender blocked IPs");
    config.family = get_optional<std::string>(json, "family", "inet");
    config.create_if_missing = get_optional<bool>(json, "create_if_missing", true);
    config.flush_on_startup = get_optional<bool>(json, "flush_on_startup", false);
    return config;
}

std::map<std::string, IPSetConfigNew> ConfigLoader::parse_ipsets(const Json::Value& json, Registro& reg) {
    std::map<std::string, IPSetConfigNew> ipsets;

    if (!json.isObject()) {
        return ipsets;
    }

    // Iterar sobre cada entrada en "ipsets" (blacklist, whitelist, etc.)
    for (const auto& key : json.getMemberNames()) {
        const Json::Value b = cj::bloque(json, key);
        ipsets[key] = parse_ipset(b);
        ipsets[key].set_type = texto(  // [DDOS-MITIGACION-B1-D301] el tipo sale del JSON
            reg, b, "ipsets." + key, "set_type", "hash:ip",
            [](const std::string& v) { return v == "hash:ip" || v == "hash:net"; }, "hash:ip|hash:net");
    }

    return ipsets;
}

IPTablesConfigNew ConfigLoader::parse_iptables(const Json::Value& json) {
    IPTablesConfigNew config;
    config.chain_name = get_optional<std::string>(json, "chain_name", "ML_DEFENDER_TEST");
    config.default_policy = get_optional<std::string>(json, "default_policy", "ACCEPT");
    config.log_blocked = get_optional<bool>(json, "log_blocked", true);
    config.log_prefix = get_optional<std::string>(json, "log_prefix", "ML_DEFENDER_DROP: ");
    config.enable_rate_limiting = get_optional<bool>(json, "enable_rate_limiting", false);
    config.rate_limit_connections = get_optional<int>(json, "rate_limit_connections", 100);
    config.create_chain = get_optional<bool>(json, "create_chain", true);
    config.insert_rule_position = get_optional<int>(json, "insert_rule_position", 1);
    return config;
}

// [RUTA-CONFIG-D356] irp.isolate_json (ver config_loader.hpp)
std::string ConfigLoader::leer_ruta_isolate(const Json::Value& root, Registro& reg) {
    const std::string campo = "irp.isolate_json";
    const auto l = cj::texto(cj::bloque(root, "irp"), "isolate_json");
    std::string motivo = !l.hay ? "ausente" : !l.valor ? "tipo" : l.valor->empty() ? "vacio" : "";
    if (motivo.empty()) {
        const std::string normal = std::filesystem::path(*l.valor).lexically_normal().string();
        if (normal.rfind(kPrefijoConfig, 0) == 0) {
            reg.json(campo, normal);  // lo que se aplica es lo que se dice
            return normal;
        }
        motivo = "prefijo";
    }
    std::string formato = "ruta absoluta de isolate.json, bajo ";
    formato += kPrefijoConfig;
    reg.defecto(campo, kRutaIsolateDefecto, motivo, formato, l.crudo);
    return kRutaIsolateDefecto;
}

// [RUTA-CONFIG-D356] bloques que el firewall ya no aplica (ver config_loader.hpp)
void ConfigLoader::avisar_obsoletos(const Json::Value& root, Registro& reg) {
    if (cj::campo(root, "alerting") != nullptr) {
        reg.obsoleto("alerting", "el firewall no envía alertas (se retiró alert_client; DEBT-ALERTING-VAULT-001): el bloque no "
                                 "se aplica y se retirará de las plantillas (DEBT-CONFIG-OBSOLETOS-RETIRAR-001)");
    }
}

IrpConfig ConfigLoader::parse_irp(const std::string& isolate_json_path) {
    // [IRP-CARGADOR-D355] DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001: el cargador común (validado; no lanza nunca).
    // Antes (DEBT-IRP-AUTOISO-FALSE-001, DAY144): sin fichero, JSON roto o sin auto_isolate, el agente no arrancaba.
    // Ahora (regla de Alonso DAY291, decisión DAY355): arranca sin aislamiento automático (auto_isolate=false), lo dice
    // con [CONFIG-DEFAULT] y avisa cada protegidos.aviso_sec ([IRP-AVISO]); el resto del firewall sigue protegiendo.
    const auto c = argus::irp::IsolateConfig::cargar(isolate_json_path);
    IrpConfig cfg;
    cfg.auto_isolate             = c.auto_isolate;
    cfg.threat_score_threshold   = static_cast<float>(c.threat_score_threshold);
    cfg.isolate_interface        = c.isolate_interface;
    cfg.isolate_config_path      = isolate_json_path;
    cfg.auto_isolate_event_types = c.auto_isolate_event_types;
    cfg.informe                  = c.informe;
    cfg.avisos                   = argus::irp::avisos(c);
    for (const auto& l : cfg.informe) {
        if (l.rfind("[CONFIG-DEFAULT]", 0) == 0) std::cerr << "[IRP] " << l << std::endl;
        else                                     std::cout << "[IRP] " << l << std::endl;
    }
    return cfg;
}

BatchProcessorConfigNew ConfigLoader::parse_batch_processor(const Json::Value& json) {
    BatchProcessorConfigNew config;
    config.batch_size_threshold = get_optional<int>(json, "batch_size_threshold", 10);
    config.batch_time_threshold_ms = get_optional<int>(json, "batch_time_threshold_ms", 1000);
    config.max_pending_ips = get_optional<int>(json, "max_pending_ips", 100);
    config.min_confidence = get_optional<float>(json, "min_confidence", 0.5f);
    config.enable_batching = get_optional<bool>(json, "enable_batching", true);
    config.flush_on_shutdown = get_optional<bool>(json, "flush_on_shutdown", true);
    return config;
}

// RECIDIVISM-D276
RecidivismConfigNew ConfigLoader::parse_recidivism(const Json::Value& json, Registro& reg) {
    RecidivismConfigNew config;
    config.enabled = get_optional<bool>(json, "enabled", true);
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
    // DAY277-NEVER-PERMANENT: clave renombrada (ya no existe bloqueo permanente).
    // La antigua se acepta como fallback para no romper configs desplegadas.
    config.max_penalty_after_strikes = get_optional<int>(json, "max_penalty_after_strikes",
        get_optional<int>(json, "permanent_after_strikes", 6));
    config.max_penalty_sec = get_optional<int>(json, "max_penalty_sec", 2073600);
    config.quiet_period_reset_sec = get_optional<int>(json, "quiet_period_reset_sec", 259200);
    config.max_tracked_ips = get_optional<int>(json, "max_tracked_ips", 100000);
    config.overflow_log_path = get_optional<std::string>(json, "overflow_log_path",
        "/vagrant/logs/lab/firewall_strike_overflow.log");
    return config;
}

ValidationConfig ConfigLoader::parse_validation(const Json::Value& json) {
    ValidationConfig config;
    config.validate_ip_addresses = get_optional<bool>(json, "validate_ip_addresses", true);
    config.validate_confidence_scores = get_optional<bool>(json, "validate_confidence_scores", true);
    config.min_confidence_score = get_optional<float>(json, "min_confidence_score", 0.5f);
    config.max_confidence_score = get_optional<float>(json, "max_confidence_score", 1.0f);
    config.block_localhost = get_optional<bool>(json, "block_localhost", false);
    config.block_gateway = get_optional<bool>(json, "block_gateway", false);

    if (json.isMember("allowed_ip_ranges")) {
        config.allowed_ip_ranges = parse_string_array(json["allowed_ip_ranges"]);
    }

    return config;
}

LoggingConfigNew ConfigLoader::parse_logging(const Json::Value& json) {
    LoggingConfigNew config;
    // level lo lee load_from_file, también cuando falta la sección [CONFIG-REGISTRO-D359]
    config.console = get_optional<bool>(json, "console", true);
    config.syslog = get_optional<bool>(json, "syslog", false);
    config.file = get_optional<std::string>(json, "file", "/vagrant/firewall-acl-agent/build/logs/firewall-agent.log");
    config.max_file_size_mb = get_optional<int>(json, "max_file_size_mb", 10);
    config.backup_count = get_optional<int>(json, "backup_count", 5);
    config.log_protobuf_messages = get_optional<bool>(json, "log_protobuf_messages", true);
    config.log_zmq_events = get_optional<bool>(json, "log_zmq_events", true);
    config.log_block_decisions = get_optional<bool>(json, "log_block_decisions", true);
    config.log_performance_metrics = get_optional<bool>(json, "log_performance_metrics", true);
    return config;
}

//===----------------------------------------------------------------------===//
// Validation
//===----------------------------------------------------------------------===//

void ConfigLoader::validate_config(const FirewallAgentConfig& config) {
    std::vector<std::string> errors;

    // Validate ZMQ endpoint
    if (config.zmq.endpoint.empty()) {
        errors.push_back("ZMQ endpoint cannot be empty");
    }

    // Validate IPSet name
    // H-2: set_name se interpola en system()/popen() (ipset_wrapper.cpp) y el agente
    // corre como root. Allow-list estricta = el unico contenido que ipset acepta
    // ([A-Za-z0-9_-], <=31 chars). Cierra inyeccion de comandos via config.
    if (config.ipset.set_name.empty()) {
        errors.push_back("IPSet name cannot be empty");
    } else if (!is_valid_set_name(config.ipset.set_name)) {
        errors.push_back("IPSet name must match [A-Za-z0-9_-]{1,31}, "
                         "no leading '-' (got: '" + config.ipset.set_name + "')");
    }

    // Validate chain name
    if (config.iptables.chain_name.empty()) {
        errors.push_back("IPTables chain name cannot be empty");
    }

    // Validate confidence thresholds
    if (config.batch_processor.min_confidence < 0.0f || config.batch_processor.min_confidence > 1.0f) {
        errors.push_back("Batch processor min_confidence must be between 0.0 and 1.0");
    }

    if (!errors.empty()) {
        std::string error_msg = "❌ CONFIGURATION VALIDATION FAILED:\n";
        for (const auto& error : errors) {
            error_msg += "   - " + error + "\n";
        }
        throw std::invalid_argument(error_msg);
    }
}

void ConfigLoader::fail_fast(const std::string& error_message) {
    std::cerr << "\n╔════════════════════════════════════════════════════════╗\n"
              << "║  FATAL CONFIGURATION ERROR                             ║\n"
              << "╚════════════════════════════════════════════════════════╝\n"
              << error_message << std::endl;
    std::exit(1);
}

void ConfigLoader::log_config_summary(const FirewallAgentConfig& config) {
    std::cout << "\n╔════════════════════════════════════════════════════════╗\n"
              << "║  Firewall ACL Agent Configuration Summary             ║\n"
              << "╚════════════════════════════════════════════════════════╝\n";

    std::cout << "\n[Operation]\n"
              << "  Dry-Run:         " << (config.operation.dry_run ? "ENABLED ⚠️" : "DISABLED") << "\n"
              << "  Debug Logging:   " << (config.operation.enable_debug_logging ? "ON" : "OFF") << "\n"
              << "  Simulate Block:  " << (config.operation.simulate_block ? "ON" : "OFF") << "\n";

    std::cout << "\n[ZMQ]\n"
              << "  Endpoint:        " << config.zmq.endpoint << "\n"
              << "  Topic:           " << config.zmq.topic << "\n"
              << "  Timeout:         " << config.zmq.recv_timeout_ms << "ms\n";

    std::cout << "\n[IPSet]\n"
              << "  Name:            " << config.ipset.set_name << "\n"
              << "  Type:            " << config.ipset.set_type << "\n"
              << "  Max Elements:    " << config.ipset.max_elements << "\n"
              << "  Timeout:         " << config.ipset.timeout << "s\n";

    std::cout << "\n[IPTables]\n"
              << "  Chain:           " << config.iptables.chain_name << "\n"
              << "  Log Blocked:     " << (config.iptables.log_blocked ? "ON" : "OFF") << "\n"
              << "  Rate Limiting:   " << (config.iptables.enable_rate_limiting ? "ON" : "OFF") << "\n";

    std::cout << "\n[Batch Processor]\n"
              << "  Batch Size:      " << config.batch_processor.batch_size_threshold << "\n"
              << "  Min Confidence:  " << config.batch_processor.min_confidence << "\n"
              << "  Batching:        " << (config.batch_processor.enable_batching ? "ON" : "OFF") << "\n";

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

TransportConfig ConfigLoader::parse_transport(const Json::Value& json) {
    TransportConfig config;

    // Parse compression section
    if (json.isMember("compression")) {
        const auto& comp = json["compression"];
        config.compression.enabled = get_optional<bool>(comp, "enabled", false);
        config.compression.decompression_only = get_optional<bool>(comp, "decompression_only", true);
        config.compression.algorithm = get_optional<std::string>(comp, "algorithm", "lz4");
    }

    // Parse encryption section
    if (json.isMember("encryption")) {
        const auto& enc = json["encryption"];
        config.encryption.enabled = get_optional<bool>(enc, "enabled", false);
        config.encryption.decryption_only = get_optional<bool>(enc, "decryption_only", true);
        config.encryption.etcd_token_required = get_optional<bool>(enc, "etcd_token_required", true);
        config.encryption.algorithm = get_optional<std::string>(enc, "algorithm", "chacha20-poly1305");
        config.encryption.fallback_mode = get_optional<std::string>(enc, "fallback_mode", "compressed_only");
    }

    return config;
}
//===----------------------------------------------------------------------===//
// CSV Batch Logger Parser (Day 59)
//===----------------------------------------------------------------------===//

CsvBatchLoggerConfig ConfigLoader::parse_csv_batch_logger(const Json::Value& json) {
    CsvBatchLoggerConfig config;
    config.enabled      = get_optional<bool>(json, "enabled", false);
    config.output_dir   = get_optional<std::string>(json, "output_dir", "/vagrant/logs/firewall_logs");
    config.batch_size   = get_optional<int>(json, "batch_size", 100);
    config.batch_timeout_sec = get_optional<int>(json, "batch_timeout_sec", 5);
    return config;
}
    //===----------------------------------------------------------------------===//
    // Autonomy Parser (DAY 155 — DEBT-FIREWALL-DENY-SELECTIVE-001)
    //===----------------------------------------------------------------------===//

    AutonomyConfig ConfigLoader::parse_autonomy(const Json::Value& json,
                                                 const std::string& config_path) {
    AutonomyConfig config;

    // whitelist_cidrs es OBLIGATORIO y no puede estar vacío.
    // Un vector vacío equivale a "denegar todo sin excepciones" — inaceptable
    // en infraestructura hospitalaria donde el loopback y la LAN clínica
    // deben sobrevivir al modo autónomo.
    if (!json.isMember("whitelist_cidrs") || !json["whitelist_cidrs"].isArray()) {
        throw std::runtime_error(
            "❌ MISSING REQUIRED FIELD: 'autonomy.whitelist_cidrs' en " + config_path + "\n"
            "   Fix: Añadir array de CIDRs permitidos durante modo autónomo.\n"
            "   Ejemplo: [\"10.0.0.0/8\", \"172.16.0.0/12\", \"192.168.0.0/16\"]"
        );
    }

    config.whitelist_cidrs = parse_string_array(json["whitelist_cidrs"]);

    if (config.whitelist_cidrs.empty()) {
        throw std::runtime_error(
            "❌ EMPTY FIELD: 'autonomy.whitelist_cidrs' en " + config_path + "\n"
            "   Fix: Especificar al menos un CIDR permitido durante modo autónomo.\n"
            "   Un array vacío bloquearía toda la LAN clínica."
        );
    }

    // H-2 DAY190 — DEBT-AUTONOMY-REACTOR-CWE78-001 (CWE-78): cada CIDR llega a iptables
    // -s <cidr> (autonomy_reactor.cpp) bajo root; desde DAY347 (SAFEEXEC-002) como un
    // argumento de execv, sin shell, y antes interpolado en system(). Allowlist
    // estricto ANTES de aceptar = defensa en profundidad ante config mala. Fail-fast:
    // un solo CIDR inválido aborta la carga (JSON is LAW — config mala no arranca).
    for (const auto& cidr : config.whitelist_cidrs) {
        if (!::argus::is_valid_ip_cidr(cidr)) {
            throw std::runtime_error(
                "❌ INVALID CIDR en 'autonomy.whitelist_cidrs': '" + cidr + "' ("
                + config_path + ")\n"
                "   Debe ser IPv4/IPv6 o CIDR válido ([0-9a-fA-F.:/], prefijo en rango).\n"
                "   Rechazado por allowlist — ver DEBT-AUTONOMY-REACTOR-CWE78-001 (CWE-78)."
            );
        }
    }

    config.reconcile_interval_sec = get_optional<int>(json, "reconcile_interval_sec", 90);
    config.zmq_endpoint = get_optional<std::string>(json, "zmq_endpoint", "ipc:///run/argus/autonomy.sock");

    return config;
}

} // namespace mldefender::firewall