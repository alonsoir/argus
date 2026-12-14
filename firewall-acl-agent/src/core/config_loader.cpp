//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// config_manager.cpp - JSON Configuration Parser (JSON is LAW)
//===----------------------------------------------------------------------===//

#include "firewall/config_loader.hpp"
#include "firewall/set_name_validator.hpp"
#include "argus/ip_cidr_validator.hpp"
#include "argus/irp_config.hpp"  // [IRP-CARGADOR-D355]
#include "argus/config_log.hpp"  // [RUTA-CONFIG-D356]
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
    std::cout << "[CONFIG] Loading configuration from: " << config_path << std::endl;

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
        config.ipsets = parse_ipsets(root["ipsets"]);
    }
    
    if (root.isMember("iptables")) {
        config.iptables = parse_iptables(root["iptables"]);
    }
    
    if (root.isMember("batch_processor")) {
        config.batch_processor = parse_batch_processor(root["batch_processor"]);
    }

    // RECIDIVISM-D276: opcional -- si falta, usa los defaults de RecidivismConfigNew
    if (root.isMember("recidivism")) {
        config.recidivism = parse_recidivism(root["recidivism"]);
    }
    // ADR-042: cargar IRP config desde isolate.json. [RUTA-CONFIG-D356] su ruta, del campo irp.isolate_json de este
    // JSON (antes, fija en el código); y los bloques que ya no se aplican, avisados.
    config.irp = parse_irp(leer_ruta_isolate(root, std::cout));
    avisar_obsoletos(root, std::cout);

    // [DDOS-SHADOW-D293] política por víctima en sombra. El JSON manda; campo ausente o inválido -> defecto validado,
    // aviso [CONFIG-DEFAULT] con campo, formato y límites, y el agente arranca igual. Validación explícita (sin get_optional).
    {
        ::mldefender::firewall::DdosShadowParams d;
        const Json::Value s = root.isMember("ddos_shadow") ? root["ddos_shadow"] : Json::Value(Json::nullValue);
        if (!s.isObject()) {
            std::cerr << "[CONFIG-DEFAULT] ddos_shadow ausente o no es un objeto: enabled=true m=5 k=3 n=5 hold_windows=30\n";
        } else {
            auto get_int = [&s](const char* name, int def, int lo, int hi) -> int {
                if (s.isMember(name) && s[name].isInt() && s[name].asInt() >= lo && s[name].asInt() <= hi) {
                    return s[name].asInt();
                }
                std::cerr << "[CONFIG-DEFAULT] ddos_shadow." << name << " ausente, no entero o fuera de rango (entero en ["
                          << lo << ", " << hi << "]): se usa " << def << "\n";
                return def;
            };
            if (s.isMember("enabled") && s["enabled"].isBool()) {
                d.enabled = s["enabled"].asBool();
            } else {
                std::cerr << "[CONFIG-DEFAULT] ddos_shadow.enabled ausente o no booleano (formato true|false): se usa true\n";
            }
            d.m = get_int("m", 5, 1, 1000);
            d.n = get_int("n", 5, 1, 60);
            d.k = get_int("k", d.n < 3 ? d.n : 3, 1, d.n);
            if (s.isMember("hold_s")) {  // [TIMEBASE-D295]
                std::cerr << "[CONFIG-DEFAULT] ddos_shadow.hold_s esta obsoleto: renombrado a hold_windows "
                             "(ventanas de 1 s de CLOCK_MONOTONIC del sniffer); se ignora hold_s\n";
            }
            d.hold_windows = get_int("hold_windows", 30, 1, 3600);  // [TIMEBASE-D295]
            d.resumen_s = get_int("resumen_s", 10, 1, 3600);  // [DDOS-SHADOW-OBS-D293]
            d.lag_max_valid_s = get_int("lag_max_valid_s", 600, 1, 86400);  // [TIMEBASE-D295]
            d.anomalias_detalle_max = get_int("anomalias_detalle_max", 10, 0, 1000);  // [TIMEBASE-D295]
            d.seq_ventana = get_int("seq_ventana", 4096, 64, 1048576);  // [TIMEBASE-SEQ-D297]
        }
        config.ddos_shadow = d;
    }
    {   // [DDOS-MITIGACION-B1-D301] mitigacion real de la cabeza ddos_v2 (paso 3b)
        ::mldefender::firewall::DdosMitigacionParams dm;
        const Json::Value s = root.isMember("ddos_mitigacion") ? root["ddos_mitigacion"] : Json::Value(Json::nullValue);
        if (!s.isObject()) {
            std::cerr << "[CONFIG-DEFAULT] ddos_mitigacion ausente o no es un objeto: habilitada=false (sombra pura) "
                         "min_drops_origen=1 aviso_castigo_corto_sec=3600 max_origenes=100000" << std::endl;
        } else {
            auto get_int = [&s](const char* name, int def, int lo, int hi) -> int {
                if (s.isMember(name) && s[name].isInt() && s[name].asInt() >= lo && s[name].asInt() <= hi) {
                    std::cout << "[CONFIG] ddos_mitigacion." << name << "=" << s[name].asInt() << std::endl;
                    return s[name].asInt();
                }
                std::cerr << "[CONFIG-DEFAULT] ddos_mitigacion." << name << " ausente, no entero o fuera de rango (entero en ["
                          << lo << ", " << hi << "]): se usa " << def << std::endl;
                return def;
            };
            if (s.isMember("habilitada") && s["habilitada"].isBool()) {
                dm.habilitada = s["habilitada"].asBool();
                std::cout << "[CONFIG] ddos_mitigacion.habilitada=" << (dm.habilitada ? "true" : "false") << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] ddos_mitigacion.habilitada ausente o no booleano (formato true|false): "
                             "se usa false (sombra pura)" << std::endl;
            }
            dm.min_drops_origen = get_int("min_drops_origen", 1, 1, 100);
            dm.aviso_castigo_corto_sec = get_int("aviso_castigo_corto_sec", 3600, 1, 2147483);
            dm.max_origenes = get_int("max_origenes", 100000, 1, 10000000);
        }
        config.ddos_mitigacion = dm;
    }
    {   // [FW-CSV-CLAVE-B2-D316] hmac_key.check_interval_seconds: el JSON manda y se registra siempre de dónde sale el valor
        constexpr int kDef = 60, kMin = 10, kMax = 3600;
        const Json::Value h = root.isMember("hmac_key") ? root["hmac_key"] : Json::Value(Json::nullValue);
        const bool hay = h.isObject() && h.isMember("check_interval_seconds");
        if (hay && h["check_interval_seconds"].isInt() && h["check_interval_seconds"].asInt() >= kMin &&
            h["check_interval_seconds"].asInt() <= kMax) {
            config.hmac_key_check_interval_seconds = h["check_interval_seconds"].asInt();
            std::cout << "[CONFIG] hmac_key.check_interval_seconds=" << config.hmac_key_check_interval_seconds
                      << " (JSON)" << std::endl;
        } else {
            config.hmac_key_check_interval_seconds = kDef;
            std::cerr << "[CONFIG-DEFAULT] hmac_key.check_interval_seconds " << (hay ? "mal formado" : "ausente")
                      << " (entero en [" << kMin << ", " << kMax << "]): se usa " << kDef << std::endl;
        }
    }
    {   // [PROTEGIDOS-MANIFIESTO-D318] ADR-060 sección 6. Los rangos NO están aquí: salen del manifiesto firmado.
        // Ningún campo se lee en silencio: cada uno se registra con su valor y su origen.
        auto& pc = config.protegidos;
        const Json::Value p = root.isMember("protegidos") ? root["protegidos"] : Json::Value(Json::nullValue);
        if (root.isMember("ddos_protegidos")) {
            std::cerr << "[CONFIG-AVISO] ddos_protegidos ya no se lee (ADR-060): los rangos protegidos salen SOLO del "
                         "manifiesto firmado; retire el bloque de este firewall.json" << std::endl;
        }
        if (!p.isObject()) {
            std::cerr << "[CONFIG-AVISO] protegidos ausente o no es un objeto: sin hospital_id ni despliegue_id no hay "
                         "manifiesto verificado (candado cerrado); el resto, defectos" << std::endl;
        }
        auto es_id = [](const std::string& s) {
            return !s.empty() && s.size() <= 64 && std::all_of(s.begin(), s.end(), [](char c) {
                return (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-';
            });
        };
        auto id = [&](const char* k, std::string& out) {
            if (p.isObject() && p.isMember(k) && p[k].isString() && es_id(p[k].asString())) {
                out = p[k].asString();
                std::cout << "[CONFIG] protegidos." << k << "=" << out << " (JSON)" << std::endl;
            } else {
                out.clear();
                std::cerr << "[CONFIG-AVISO] protegidos." << k << " " << (p.isObject() && p.isMember(k) ? "mal formado" : "ausente")
                          << " ([a-z0-9-], de 1 a 64): sin valor sano por defecto; no habrá manifiesto verificado "
                             "(candado cerrado)" << std::endl;
            }
        };
        id("hospital_id", pc.hospital_id);
        id("despliegue_id", pc.despliegue_id);
        {
            const std::string def = pc.set_name;
            const bool hay = p.isObject() && p.isMember("set_name");
            if (hay && p["set_name"].isString() && p["set_name"].asString().size() <= 29 &&
                ::mldefender::firewall::is_valid_set_name(p["set_name"].asString())) {
                pc.set_name = p["set_name"].asString();
                std::cout << "[CONFIG] protegidos.set_name=" << pc.set_name << " (JSON)" << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] protegidos.set_name " << (hay ? "mal formado" : "ausente")
                          << " ([A-Za-z0-9_-], de 1 a 29): se usa " << def << std::endl;
            }
        }
        {
            const std::string def = pc.manifiesto_cache;
            const bool hay = p.isObject() && p.isMember("manifiesto_cache");
            const std::string v = hay && p["manifiesto_cache"].isString() ? p["manifiesto_cache"].asString() : "";
            if (!v.empty() && v[0] == '/' && v.size() <= 255 && v.find("..") == std::string::npos &&
                std::none_of(v.begin(), v.end(), [](char c) { return static_cast<unsigned char>(c) < 0x20; })) {
                pc.manifiesto_cache = v;
                std::cout << "[CONFIG] protegidos.manifiesto_cache=" << v << " (JSON)" << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] protegidos.manifiesto_cache " << (hay ? "mal formado" : "ausente")
                          << " (ruta absoluta, sin .., hasta 255): se usa " << def << std::endl;
            }
        }
        {
            constexpr int kMin = 30, kMax = 86400;
            const int def = pc.aviso_sec;
            const bool hay = p.isObject() && p.isMember("aviso_sec");
            if (hay && p["aviso_sec"].isInt() && p["aviso_sec"].asInt() >= kMin && p["aviso_sec"].asInt() <= kMax) {
                pc.aviso_sec = p["aviso_sec"].asInt();
                std::cout << "[CONFIG] protegidos.aviso_sec=" << pc.aviso_sec << " (JSON)" << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] protegidos.aviso_sec " << (hay ? "mal formado" : "ausente")
                          << " (entero en [" << kMin << ", " << kMax << "]): se usa " << def << std::endl;
            }
        }
        {   // [PROTEGIDOS-MANIFIESTO-D318] 8e.3c (F-E)
            constexpr int kMin = 5, kMax = 3600;
            const int def = pc.consulta_sec;
            const bool hay = p.isObject() && p.isMember("consulta_sec");
            if (hay && p["consulta_sec"].isInt() && p["consulta_sec"].asInt() >= kMin && p["consulta_sec"].asInt() <= kMax) {
                pc.consulta_sec = p["consulta_sec"].asInt();
                std::cout << "[CONFIG] protegidos.consulta_sec=" << pc.consulta_sec << " (JSON)" << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] protegidos.consulta_sec " << (hay ? "mal formado" : "ausente")
                          << " (entero en [" << kMin << ", " << kMax << "]): se usa " << def << std::endl;
            }
        }
        {   // [PROTEGIDOS-VIGIA-D320] 8e.4a (ADR-060 D8): vigía kernel <-> manifiesto
            constexpr int kMin = 5, kMax = 3600;
            const int def = pc.comprobacion_kernel_sec;
            const bool hay = p.isObject() && p.isMember("comprobacion_kernel_sec");
            if (hay && p["comprobacion_kernel_sec"].isInt() && p["comprobacion_kernel_sec"].asInt() >= kMin &&
                p["comprobacion_kernel_sec"].asInt() <= kMax) {
                pc.comprobacion_kernel_sec = p["comprobacion_kernel_sec"].asInt();
                std::cout << "[CONFIG] protegidos.comprobacion_kernel_sec=" << pc.comprobacion_kernel_sec << " (JSON)"
                          << std::endl;
            } else {
                std::cerr << "[CONFIG-DEFAULT] protegidos.comprobacion_kernel_sec " << (hay ? "mal formado" : "ausente")
                          << " (entero en [" << kMin << ", " << kMax << "]): se usa " << def << std::endl;
            }
        }
        {   // [PROTEGIDOS-ANTISPOOF-D320] 8e.4b (ADR-060 D8, H-B..H-E): protegidos.antispoof
            auto& ac = pc.antispoof;
            const Json::Value a = (p.isObject() && p.isMember("antispoof")) ? p["antispoof"] : Json::Value();
            if (!a.isObject()) {
                std::cerr << "[CONFIG-DEFAULT] protegidos.antispoof " << (a.isNull() ? "ausente" : "mal formado")
                          << " (objeto): se usan los defectos de todos sus campos" << std::endl;
            }
            auto nombre = [&](const char* k, std::string& dst, std::size_t max, bool es_set) {
                const std::string def = dst;
                const bool hay = a.isObject() && a.isMember(k);
                const std::string v = hay && a[k].isString() ? a[k].asString() : "";
                const bool ok = !v.empty() && v.size() <= max && v[0] != '-' &&
                                std::all_of(v.begin(), v.end(), [](char c) {
                                    return std::isalnum(static_cast<unsigned char>(c)) || c == '_' || c == '-';
                                }) &&
                                (!es_set || ::mldefender::firewall::is_valid_set_name(v));
                if (ok) {
                    dst = v;
                    std::cout << "[CONFIG] protegidos.antispoof." << k << "=" << v << " (JSON)" << std::endl;
                } else {
                    std::cerr << "[CONFIG-DEFAULT] protegidos.antispoof." << k << " " << (hay ? "mal formado" : "ausente")
                              << " ([A-Za-z0-9_-], de 1 a " << max << "): se usa " << def << std::endl;
                }
            };
            nombre("cadena", ac.cadena, 24, false);
            nombre("set_redes", ac.set_redes, 29, true);
            nombre("set_ips_mac", ac.set_ips_mac, 29, true);
            nombre("set_mac", ac.set_mac, 29, true);
            auto entero = [&](const char* k, int& dst, int kMin, int kMax) {
                const int def = dst;
                const bool hay = a.isObject() && a.isMember(k);
                if (hay && a[k].isInt() && a[k].asInt() >= kMin && a[k].asInt() <= kMax) {
                    dst = a[k].asInt();
                    std::cout << "[CONFIG] protegidos.antispoof." << k << "=" << dst << " (JSON)" << std::endl;
                } else {
                    std::cerr << "[CONFIG-DEFAULT] protegidos.antispoof." << k << " " << (hay ? "mal formado" : "ausente")
                              << " (entero en [" << kMin << ", " << kMax << "]): se usa " << def << std::endl;
                }
            };
            entero("log_por_minuto", ac.log_por_minuto, 1, 600);
            entero("log_rafaga", ac.log_rafaga, 1, 100);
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
                std::cerr << "[CONFIG-AVISO] protegidos.antispoof NO se instala: " << ac.motivo_invalido
                          << " (cada set necesita su propio nombre)" << std::endl;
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
        std::cout << "[CONFIG] CSV batch logger output_dir: "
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
    // Validate configuration
    validate_config(config);

    std::cout << "[CONFIG] ✓ Configuration loaded successfully" << std::endl;
    if (config.operation.dry_run) {
        std::cout << "[CONFIG] ⚠️  DRY-RUN MODE ENABLED - No actual firewall changes will be made" << std::endl;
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
    config.set_type = get_optional<std::string>(json, "set_type", "hash:ip");
    config.hash_size = get_optional<int>(json, "hash_size", 1024);
    config.max_elements = get_optional<int>(json, "max_elements", 1000);
    config.timeout = get_optional<int>(json, "timeout", 3600);
    config.comment = get_optional<std::string>(json, "comment", "ML Defender blocked IPs");
    config.family = get_optional<std::string>(json, "family", "inet");
    config.create_if_missing = get_optional<bool>(json, "create_if_missing", true);
    config.flush_on_startup = get_optional<bool>(json, "flush_on_startup", false);
    return config;
}

std::map<std::string, IPSetConfigNew> ConfigLoader::parse_ipsets(const Json::Value& json) {
    std::map<std::string, IPSetConfigNew> ipsets;

    if (!json.isObject()) {
        return ipsets;
    }

    // Iterar sobre cada entrada en "ipsets" (blacklist, whitelist, etc.)
    for (const auto& key : json.getMemberNames()) {
        ipsets[key] = parse_ipset(json[key]);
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
std::string ConfigLoader::leer_ruta_isolate(const Json::Value& root, std::ostream& log) {
    namespace cl = argus::config_log;
    cl::Campo c;
    c.comp = "firewall-acl-agent";
    c.campo = "irp.isolate_json";
    const auto defecto = [&](const char* motivo, const std::string& msg) {
        c.nivel = cl::Nivel::defecto;
        c.valor = kRutaIsolateDefecto;
        c.origen = "defecto";
        c.motivo = motivo;
        c.id = std::string("CFG_DEFECTO_") + motivo;
        for (auto& ch : c.id) ch = static_cast<char>(std::toupper(static_cast<unsigned char>(ch)));
        c.msg = msg;
        cl::escribir(log, c);
        return std::string(kRutaIsolateDefecto);
    };
    const std::string formato = "cadena con la ruta absoluta de isolate.json, bajo " + std::string(kPrefijoConfig);
    if (!root.isObject() || !root.isMember("irp") || !root["irp"].isObject() || !root["irp"].isMember("isolate_json")) {
        return defecto("ausente", "falta el campo; se aplica el defecto validado (formato: " + formato + ")");
    }
    const Json::Value& v = root["irp"]["isolate_json"];
    if (!v.isString()) {
        return defecto("tipo", "el campo no es una cadena; se aplica el defecto validado (formato: " + formato + ")");
    }
    const std::string ruta = v.asString();
    if (ruta.empty()) {
        return defecto("vacio", "el campo está vacío; se aplica el defecto validado (formato: " + formato + ")");
    }
    const std::string normal = std::filesystem::path(ruta).lexically_normal().string();
    if (normal.rfind(kPrefijoConfig, 0) != 0) {
        return defecto("prefijo", "la ruta '" + ruta + "' está fuera de " + std::string(kPrefijoConfig) +
                                  "; se aplica el defecto validado (formato: " + formato + ")");
    }
    c.nivel = cl::Nivel::config;
    c.valor = normal;
    c.origen = "json";
    c.id = "CFG_JSON";
    c.msg = "valor del JSON";
    cl::escribir(log, c);
    return normal;
}

// [RUTA-CONFIG-D356] bloques que el firewall ya no aplica (ver config_loader.hpp)
void ConfigLoader::avisar_obsoletos(const Json::Value& root, std::ostream& log) {
    namespace cl = argus::config_log;
    if (root.isObject() && root.isMember("alerting")) {
        cl::Campo c;
        c.nivel = cl::Nivel::obsoleto;
        c.comp = "firewall-acl-agent";
        c.campo = "alerting";
        c.valor = "sin_uso";
        c.origen = "json";
        c.motivo = "sin_uso";
        c.id = "CFG_OBSOLETO_SIN_USO";
        c.msg = "el firewall no envía alertas (se retiró alert_client; DEBT-ALERTING-VAULT-001): el bloque no se aplica "
                "y se retirará de las plantillas (DEBT-CONFIG-OBSOLETOS-RETIRAR-001)";
        cl::escribir(log, c);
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
RecidivismConfigNew ConfigLoader::parse_recidivism(const Json::Value& json) {
    RecidivismConfigNew config;
    config.enabled = get_optional<bool>(json, "enabled", true);
    {   // [DDOS-MITIGACION-B1-D301] escalera validada: lista no vacia de enteros en [1, 2147483] s; si no, defecto de produccion
        const Json::Value& a = json["strike_durations_sec"];
        bool ok = json.isMember("strike_durations_sec") && a.isArray() && !a.empty();
        std::vector<int> v;
        if (ok) {
            for (const auto& e : a) {
                if (!e.isInt() || e.asInt() < 1 || e.asInt() > 2147483) {
                    ok = false;
                    break;
                }
                v.push_back(e.asInt());
            }
        }
        if (ok) {
            config.strike_durations_sec = v;
        } else {
            std::cerr << "[CONFIG-DEFAULT] recidivism.strike_durations_sec ausente, vacia o con valores fuera de rango (lista "
                         "no vacia de enteros en [1, 2147483] s): se usa la escalera de produccion [3600, 86400, 604800, 2073600]"
                      << std::endl;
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
    if (!json.isMember("level")) {  // [LOG-LEVEL-D296]
        std::cerr << "[CONFIG-DEFAULT] logging.level ausente; se usa el defecto validado 'info' (admitidos: debug|info|batch|ipset|warn|error|crash)" << std::endl;
    }
    config.level = get_optional<std::string>(json, "level", "info");  // [LOG-LEVEL-D296] defecto validado: info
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