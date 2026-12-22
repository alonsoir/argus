#pragma once
//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// config.hpp - Complete Configuration Structures (JSON is LAW)
//===----------------------------------------------------------------------===//

#include "firewall/ddos_mitigacion.hpp"  // [DDOS-MITIGACION-B1-D301]
#include "argus/config_registro.hpp"  // [CONFIG-REGISTRO-D359]
#include <iostream>
#include <ostream>
#include <string>
#include <vector>
#include <chrono>
#include <json/json.h>
#include "firewall/ddos_shadow_policy.hpp"  // [DDOS-SHADOW-D293]
#include "protegidos/rangos.hpp"  // [PROTEGIDOS-D300]

namespace mldefender::firewall {

// [RUTA-CONFIG-D356] DEBT-LAB-RUNTIME-STANDARD-001, parte c1: las dos rutas por defecto, en un único sitio. El firewall
// arranca con el JSON que recibe con -c (el que genere Jenkins/Jinja para cada instalación); este defecto, solo si no
// llega -c. isolate.json: del campo irp.isolate_json de ese JSON; este defecto, solo si falta o no vale. Las dos, bajo
// /etc/ml-defender/ (safe_path::resolve_config, Consejo DAY125). test-firewall-ruta-config comprueba que ningún otro
// fichero del firewall las escribe.
inline constexpr const char* kRutaConfigDefecto  = "/etc/ml-defender/firewall-acl-agent/firewall.json";
inline constexpr const char* kRutaIsolateDefecto = "/etc/ml-defender/firewall-acl-agent/isolate.json";
inline constexpr const char* kPrefijoConfig      = "/etc/ml-defender/";

//===----------------------------------------------------------------------===//
// Operation Configuration (DRY-RUN Support!)
//===----------------------------------------------------------------------===//
struct OperationConfig {
    bool dry_run = true;
};

//===----------------------------------------------------------------------===//
// ZMQ Configuration  
//===----------------------------------------------------------------------===//
struct ZMQConfigNew {
    std::string endpoint = "tcp://localhost:5572";
    std::string topic = "";  // [CONFIG-CAMPOS-D361] "" = todos, como el JSON (antes, "BlockRequest")
    int recv_timeout_ms = 1000;
    int linger_ms = 1000;
    int reconnect_interval_ms = 1000;
    int max_reconnect_interval_ms = 30000;
    bool enable_reconnect = true;
    int high_water_mark = 1000;
};

//===----------------------------------------------------------------------===//
// IPSet Configuration
//===----------------------------------------------------------------------===//
struct IPSetConfigNew {
    std::string set_name = "ml_defender_blacklist_test";
    std::string set_type = "hash:ip";
    int hash_size = 1024;
    int max_elements = 1000;
    int timeout = 3600;
    // [CONFIG-ARRANQUE-D361] booleano: true enciende la extensión de comentarios del ipset (el comentario de cada entrada
    // lo pone el código: el motivo). Antes era un texto que solo se miraba si estaba vacío y no se escribía en ningún sitio.
    bool comment = true;
};

//===----------------------------------------------------------------------===//
// IPTables Configuration
//===----------------------------------------------------------------------===//
struct IPTablesConfigNew {
    std::string chain_name = "ML_DEFENDER_TEST";
};

//===----------------------------------------------------------------------===//
// Batch Processor Configuration
//===----------------------------------------------------------------------===//
struct BatchProcessorConfigNew {
    int batch_size_threshold = 10;
    int batch_time_threshold_ms = 1000;
    int max_pending_ips = 100;
    float min_confidence = 0.5f;
};

//===----------------------------------------------------------------------===//
// Recidivism Configuration (RECIDIVISM-D276)
//===----------------------------------------------------------------------===//
struct RecidivismConfigNew {
    bool enabled = true;
    std::vector<int> strike_durations_sec = {3600, 86400, 604800, 2073600};  // [DDOS-MITIGACION-B1-D301] 1 h, 1 d, 7 d, 24 d
    int max_penalty_after_strikes = 6;   // DAY277-NEVER-PERMANENT (antes permanent_after_strikes)
    int max_penalty_sec = 2073600;       // 24 dias; techo ipset medido 2147483
    int quiet_period_reset_sec = 259200;
    int max_tracked_ips = 100000;
    std::string overflow_log_path = "/vagrant/logs/lab/firewall_strike_overflow.log";
};

//===----------------------------------------------------------------------===//
// Logging Configuration
//===----------------------------------------------------------------------===//
struct LoggingConfigNew {
    std::string level = "debug";
    std::string file = "/vagrant/logs/lab/firewall-agent.log";
};
    //===----------------------------------------------------------------------===//
    // CSV Batch Logger Configuration (Day 59)
    //===----------------------------------------------------------------------===//
    // [CONFIG-RETIRADOS-D361] solo output_dir: el directorio de los CSV de bloqueos (ZMQSubscriber::Config::log_directory)
    struct CsvBatchLoggerConfig {
        std::string output_dir = "/vagrant/logs/firewall_logs";
    };
    //===----------------------------------------------------------------------===//
    // Etcd Configuration
    //===----------------------------------------------------------------------===//
    // [ETCD-CLIENTE-D316] F1: el bloque "etcd" tal cual (texto JSON); lo lee y valida etcd_client::leer_bloque_etcd()
    // al arrancar, igual que en sniffer y ml-detector. Vacío = el JSON no lo trae.
    struct EtcdConfig {
        std::string bloque_json;
    };

    //===----------------------------------------------------------------------===//
    // Transport Configuration (Day 23)
    //===----------------------------------------------------------------------===//
    // [CONFIG-RETIRADOS-D361] solo enabled: LZ4 y ChaCha20-Poly1305 los fija CryptoTransport (ADR-013)
    struct CompressionConfig {
        bool enabled = true;
    };

    struct EncryptionConfig {
        bool enabled = true;
    };

    struct TransportConfig {
        CompressionConfig compression;
        EncryptionConfig encryption;
    };

//===----------------------------------------------------------------------===//
// IRP Configuration (ADR-042 — auto-isolate via argus-network-isolate)
//===----------------------------------------------------------------------===//
// [IRP-CARGADOR-D355] DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001: parse_irp lee isolate.json con el cargador común
// (common/include/argus/irp_config.hpp, el mismo que argus-network-isolate). Los defectos son los de ese cargador:
// sin fichero o sin auto_isolate, false (sin aislamiento automático) y el agente arranca (regla DAY291); sin
// isolate_interface, "" (no se lanza el aislamiento y se avisa); sin auto_isolate_event_types, [].
struct IrpConfig {
    bool        auto_isolate           = false;
    float       threat_score_threshold = 0.95f;  // float: consistente con Detection::confidence (protobuf float)
    std::string isolate_interface;               // "" = sin interfaz: no se lanza el aislamiento [IRP-CARGADOR-D355]
    std::string isolate_config_path    = kRutaIsolateDefecto;  // [RUTA-CONFIG-D356] lo fija irp.isolate_json
    std::string isolate_binary_path    = "/usr/local/bin/argus-network-isolate";
    std::vector<std::string> auto_isolate_event_types;
    std::vector<std::string> avisos;   // [IRP-CARGADOR-D355] [IRP-AVISO], al arrancar y cada protegidos.aviso_sec
};

    //===----------------------------------------------------------------------===//
    // Autonomy Configuration (DEBT-FIREWALL-DENY-SELECTIVE-001, DAY 155)
    //===----------------------------------------------------------------------===//
    // [CONFIG-ARRANQUE-D361] whitelist_cidrs: las tres redes privadas por defecto (decisión de Alonso DAY359), así que
    // nunca llega vacía al FirewallAutonomyReactor. Ningún campo de autonomy impide arrancar.
    inline const std::vector<std::string> kWhitelistCidrsDefecto = {"10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"};
    struct AutonomyConfig {
        std::vector<std::string> whitelist_cidrs = kWhitelistCidrsDefecto;
        int         reconcile_interval_sec = 90;
        std::string zmq_endpoint = "ipc:///run/argus/autonomy.sock";
    };

    // [PROTEGIDOS-ANTISPOOF-D320] ADR-060 8e.4b: antispoofing en raw PREROUTING generado desde el manifiesto.
    struct AntispoofConfig {
        std::string cadena = "ARGUS_ANTISPOOF";          // raw; [A-Za-z0-9_-], 1 a 24 (las de spoofing: _IF y _MAC)
        std::string set_redes = "ml_defender_prot_redes";  // hash:net, redes protegidas con su ruta comprobada
        std::string set_ips_mac = "ml_defender_prot_ipmac";  // hash:ip, las /32 que llevan MAC
        std::string set_mac = "ml_defender_prot_mac";      // hash:ip,mac
        int log_por_minuto = 5;  // [1, 600]: muestras de evidencia (LOG) por minuto y cadena
        int log_rafaga = 5;      // [1, 100]: ráfaga inicial de esas muestras
        bool valido = true;      // false: nombres que chocan entre sí o con protegidos.set_name (no se instala)
        std::string motivo_invalido;
    };

    // [PROTEGIDOS-MANIFIESTO-D318] ADR-060 sección 6: el manifiesto firmado de protegidos de ESTE firewall.
    struct ProtegidosConfig {
        std::string hospital_id;    // [a-z0-9-]{1,64}; sin defecto: vacío = sin manifiesto (candado cerrado) y aviso
        std::string despliegue_id;  // la planta; igual que hospital_id
        std::string set_name = "ml_defender_protegidos";  // set hash:net,iface; 1 a 29 (el temporal añade _n)
        std::string manifiesto_cache = "/var/lib/ml-defender/firewall/protegidos.manifiesto";
        int aviso_sec = 300;        // [30, 86400]: avisos periódicos y nueva verificación de la caché (D7)
        int consulta_sec = 30;      // [5, 3600]: cada cuánto se pide el manifiesto al etcd-server (8e.3c, F-E)
        int comprobacion_kernel_sec = 30;  // [5, 3600]: vigía kernel <-> manifiesto (8e.4a, D8) [PROTEGIDOS-VIGIA-D320]
        AntispoofConfig antispoof;         // [PROTEGIDOS-ANTISPOOF-D320] 8e.4b
        std::vector<std::string> etcd_endpoints;  // copia de etcd.endpoints para D-C (solo lectura)
    };

//===----------------------------------------------------------------------===//
// MAIN CONFIGURATION STRUCTURE
//===----------------------------------------------------------------------===//
struct FirewallAgentConfig {
    OperationConfig operation;
    ZMQConfigNew zmq;
    // [CONFIG-RETIRADOS-D361] fuera el bloque "ipset" en singular: el JSON no lo trae desde DAY52 y validate_config y el
    // banner miraban ese bloque muerto en vez del de verdad
    std::map<std::string, IPSetConfigNew> ipsets;  // blacklist (el de protegidos lo crea el agente: ADR-060)
    IPTablesConfigNew iptables;
    BatchProcessorConfigNew batch_processor;
    RecidivismConfigNew recidivism;   // RECIDIVISM-D276
    LoggingConfigNew logging;
    EtcdConfig etcd;
    TransportConfig transport;  // ✅ Day 23: AÑADIR ESTA LÍNEA
    CsvBatchLoggerConfig csv_batch_logger;  // ✅ Day 59
    IrpConfig irp;                           // ADR-042 auto-isolate
    AutonomyConfig autonomy;   // DAY 155 — DEBT-FIREWALL-DENY-SELECTIVE-001
    DdosShadowParams ddos_shadow;  // [DDOS-SHADOW-D293] política por víctima en sombra
    ProtegidosConfig protegidos;  // [PROTEGIDOS-MANIFIESTO-D318] ADR-060 (sustituye a ddos_protegidos)
    ::mldefender::firewall::DdosMitigacionParams ddos_mitigacion;  // [DDOS-MITIGACION-B1-D301] mitigacion real de ddos_v2
    // [FW-CSV-CLAVE-B2-D316] cada cuánto se pide la clave HMAC del CSV al etcd-server; entero [10, 3600], defecto 60
    int hmac_key_check_interval_seconds = 60;
    // [CONFIG-REGISTRO-D359] lo que no sale del JSON, para [CONFIG-RESUMEN], y cada cuánto se repite
    ::argus::config_log::Registro registro{"firewall-acl-agent", std::cout};
    long long avisos_repetir_segundos = ::argus::config_log::kRepetirDefecto;

};

//===----------------------------------------------------------------------===//
// ConfigLoader - Loads firewall.json (JSON is LAW, fail fast)
//===----------------------------------------------------------------------===//
class ConfigLoader {
public:
    // public para testabilidad directa — función pura de parseo (ADR-042, DEBT-IRP-AUTOISO-FALSE-001)
    static IrpConfig parse_irp(const std::string& isolate_json_path, ::argus::config_log::Registro& reg);
    // [RUTA-CONFIG-D356] irp.isolate_json del JSON del firewall: cadena no vacía bajo kPrefijoConfig. Ausente, de otro
    // tipo, vacía o fuera del prefijo -> kRutaIsolateDefecto con [CONFIG-DEFAULT] y su motivo; si vale, [CONFIG].
    // Nunca lanza (regla DAY291). Una línea clave=valor por llamada, en el registro (argus/config_registro.hpp).
    static std::string leer_ruta_isolate(const Json::Value& root, ::argus::config_log::Registro& reg,
                                         const std::string& prefijo = kPrefijoConfig);
    // [CONFIG-RETIRADOS-D361] campos y bloques que el firewall ya no lee y que salieron del JSON de referencia (alerting
    // incluido, DEBT-ALERTING-VAULT-001): una línea [CONFIG-OBSOLETO] por cada uno que traiga el JSON, para que una
    // plantilla vieja no pase en silencio; el agente arranca igual (decisión de Alonso DAY360). Nunca lanza.
    static void avisar_obsoletos(const Json::Value& root, ::argus::config_log::Registro& reg);
    // [CONFIG-RETIRADOS-D361] la lista que avisa avisar_obsoletos ("a.b.c"; "*" vale cualquier clave: ipsets.*.family)
    static std::vector<std::string> campos_retirados();
    // public para testabilidad directa — valida CIDRs contra inyección (DEBT-AUTONOMY-REACTOR-CWE78-001).
    // [CONFIG-ARRANQUE-D361] no lanza: si whitelist_cidrs falta, no es una lista, está vacía o trae UN solo elemento que no
    // es un CIDR, se aplica la lista entera por defecto (las tres redes privadas) con [CONFIG-DEFAULT] y su motivo; el valor
    // malo nunca se aplica (decisión de Alonso DAY361).
    static AutonomyConfig parse_autonomy(const Json::Value& json, ::argus::config_log::Registro& reg);
    // Load configuration from JSON file. [CONFIG-ARRANQUE-D361] Ningún campo impide arrancar: solo lanza si el fichero
    // no se puede abrir, no es JSON o está fuera de allowed_prefix (decisión de Alonso DAY360). [CONFIG-CHECK-D364] Sin
    // fichero, o si no es un objeto JSON, antes de lanzar escribe una línea [CONFIG-ERROR] campo=fichero
    // motivo=vacio|no_existe|no_abre|no_json. prefijo_isolate: bajo qué directorio tiene que estar irp.isolate_json; en el
    // proceso, siempre kPrefijoConfig (los tests, su directorio temporal).
    static FirewallAgentConfig load_from_file(const std::string& config_path,
                                                const std::string& allowed_prefix = kPrefijoConfig,
                                                const std::string& prefijo_isolate = kPrefijoConfig);
    static void log_config_summary(const FirewallAgentConfig& config);

private:
    // JSON parsing helpers
    // [CONFIG-CAMPOS-D361] cada campo, por la regla común: valor del JSON o defecto (el del JSON del repo) con su motivo
    static OperationConfig parse_operation(const Json::Value& json, ::argus::config_log::Registro& reg);
    static ZMQConfigNew parse_zmq(const Json::Value& json, ::argus::config_log::Registro& reg);
    static IPSetConfigNew parse_ipset(const Json::Value& json, ::argus::config_log::Registro& reg, const std::string& ctx);
    static std::map<std::string, IPSetConfigNew> parse_ipsets(const Json::Value& json, ::argus::config_log::Registro& reg);
    static IPTablesConfigNew parse_iptables(const Json::Value& json, ::argus::config_log::Registro& reg);
    static BatchProcessorConfigNew parse_batch_processor(const Json::Value& json, ::argus::config_log::Registro& reg);
    static RecidivismConfigNew parse_recidivism(const Json::Value& json, ::argus::config_log::Registro& reg);  // RECIDIVISM-D276
    static LoggingConfigNew parse_logging(const Json::Value& json, ::argus::config_log::Registro& reg);
    static EtcdConfig parse_etcd(const Json::Value& json);
    static TransportConfig parse_transport(const Json::Value& json, ::argus::config_log::Registro& reg);  // Day 23

    // Utility helpers. [CONFIG-ARRANQUE-D361] fuera get_required (nadie lo llamaba), get_optional (leía en silencio) y
    // parse_string_array
    static std::vector<int> parse_int_array(const Json::Value& array);  // RECIDIVISM-D276

    static CsvBatchLoggerConfig parse_csv_batch_logger(const Json::Value& json, ::argus::config_log::Registro& reg);


};

} // namespace mldefender::firewall
