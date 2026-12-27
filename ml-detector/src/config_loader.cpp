#include "config_loader.hpp"
#include <filesystem>
#include <fstream>
#include <system_error>
#include <stdexcept>
#include <cctype>
#include <iostream>
#include <utility>
#include "argus/json_estricto.hpp"  // [JSON-ESTRICTO-D369]
#include "heads_config.hpp"  // [HEADS-TESTS-D305]

namespace ml_detector {

namespace {

// [CONFIG-RETIRADOS-D360] Campos que ningún código leía, o que solo salían en el banner (decisión de Alonso DAY360: en el
// log solo aparece lo que el código usa de verdad) (medido DAY360: marcados [[deprecated]] y compilado todo el
// pipeline, 0 usos; DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001), más los que solo leía el cargador o solo salían en el banner de
// las tres cabezas embebidas (decisión de Alonso DAY360: sus metadatos vuelven con su v2). Se quitaron del código y del
// JSON de referencia. Si un JSON aún los trae, cada uno se dice una vez con [CONFIG-OBSOLETO] y el proceso arranca
// igual (decisión de Alonso DAY360). Un bloque retirado entero es una sola entrada.
constexpr const char* kRetiradosD360[] = {
    // bloques enteros que ya no lee nadie: el cifrado y la compresión van siempre (CryptoTransport, ADR-013); los
    // hilos y la identidad del banner solo se imprimían
    "component",
    "node_id",
    "cluster_name",
    "transport",
    "threading",
    "network.input_socket.socket_type",
    "network.output_socket.socket_type",
    "ml.level1.name",
    "ml.level1.model_type",
    "zmq.worker_threads",
    "zmq.io_thread_pools",
    "zmq.connection_settings.sndhwm",
    "zmq.connection_settings.rcvhwm",
    "zmq.connection_settings.send_timeout_ms",
    "zmq.connection_settings.recv_timeout_ms",
    "zmq.connection_settings.sndbuf",
    "zmq.connection_settings.rcvbuf",
    "zmq.connection_settings.immediate",
    "zmq.queue_management",
    "ml.thresholds.level3_anomaly",
    "ml.level1.description",
    "ml.level1.requires_scaling",
    "ml.level1.timeout_ms",
    "ml.level1.scaler_file",
    "ml.level2.ransomware.name",
    "ml.level2.ransomware.model_file",
    "ml.level2.ransomware.features_count",
    "ml.level2.ransomware.model_type",
    "ml.level2.ransomware.description",
    "ml.level2.ransomware.requires_scaling",
    "ml.level2.ransomware.timeout_ms",
    // ml.level2.ransomware.threshold salió de aquí (DAY360): era un umbral falso que nadie leía y ahora es el de verdad
    "ml.level2.ransomware.implementation",
    "ml.level2.ransomware.features",
    "ml.level3.internal.name",
    "ml.level3.internal.model_file",
    "ml.level3.internal.features_count",
    "ml.level3.internal.model_type",
    "ml.level3.internal.description",
    "ml.level3.internal.requires_scaling",
    "ml.level3.internal.timeout_ms",
    "ml.level3.internal.implementation",
    "ml.level3.internal.features",
    "ml.level3.web.name",
    "ml.level3.web.model_file",
    "ml.level3.web.features_count",
    "ml.level3.web.model_type",
    "ml.level3.web.description",
    "ml.level3.web.requires_scaling",
    "ml.level3.web.timeout_ms",
    "ml.level3.web.implementation",
    "ml.level3.web.features",
    "ml.inference.batch_size",
    "ml.inference.onnx_optimization_level",
    "ml.inference.inter_op_threads",
    "ml.inference.enable_cpu_mem_arena",
    "ml.inference.enable_profiling",
    "ml.feature_extraction",
    "ml.degraded_mode",
    "processing",
    "backpressure",
    "monitoring.performance_tracking",
    "monitoring.ml_metrics",
    "monitoring.system_metrics",
    "monitoring.alerts.max_inference_latency_ms",
    "monitoring.alerts.max_queue_usage_percent",
    "monitoring.alerts.max_cpu_usage_percent",
    "monitoring.alerts.min_compression_ratio",
    "monitoring.alerts.max_model_failures_per_minute",
    "profile",
    "profiles",
    "logging.max_file_size_mb",
    "logging.backup_count",
    "logging.include_performance_logs",
    "logging.include_compression_stats",
    "logging.include_thread_stats",
    "logging.include_ml_predictions",
    "logging.log_inference_scores",
    "logging.log_feature_extraction",
    "protobuf",
    "security",
    "performance",
    // copias en la raíz de ml.inference, ml.feature_extraction y ml.degraded_mode, con otros valores: nunca se leyeron
    "inference",
    "feature_extraction",
    "degraded_mode",
    // la semilla sale de identity.keys_dir + "seed.bin" (libs/seed-client): estas tres rutas no las lee nadie
    "identity.public_key",
    "identity.private_key",
    "identity.seed_bin",
};

constexpr const char* kMsgRetirado =
    "ningún código lo usa (medido DAY360) y ya no está en el JSON de referencia: es candidato inmediato a ser borrado. "
    "Quítalo de este JSON y, por favor, abre una PR para que desaparezca también de la plantilla de la que sale";

// [CONFIG-RETIRADOS-D360] Campos que cambiaron de sitio: cada cabeza lleva en su bloque todo lo suyo (decisión de Alonso
// DAY360). Si un JSON aún los trae en el sitio antiguo, se dice con [CONFIG-OBSOLETO] y de ahí no se leen.
constexpr std::pair<const char*, const char*> kMovidosD360[] = {
    {"ml.models_base_dir", "ml.level1.models_base_dir"},
    {"ml.thresholds.level1_attack", "ml.level1.threshold"},
    {"ml.thresholds.level2_ransomware", "ml.level2.ransomware.threshold"},
    {"ml.thresholds.level3_web", "ml.level3.web.threshold"},
    {"ml.thresholds.level3_internal", "ml.level3.internal.threshold"},
    {"ml.inference.enable_model_warmup", "ml.level1.inference.enable_model_warmup"},
    {"ml.inference.warmup_iterations", "ml.level1.inference.warmup_iterations"},
    {"ml.inference.intra_op_threads", "ml.level1.inference.intra_op_threads"},
};

constexpr const char* kMsgRasgos =
    "el número de rasgos lo dice el modelo ONNX (ONNXModel lo lee al cargarlo), no el JSON: el campo se ignora; quítalo "
    "de este JSON y de la plantilla de la que sale";

// Defectos de LABORATORIO: los mismos valores que trae el JSON de referencia. Los rangos son límites amplios de
// cordura; el valor bueno para cada instalación lo elige y lo comprueba el despliegue (Jenkins/Jinja/Ansible).
constexpr double kUmbralLevel1 = 0.65;
constexpr double kUmbralRansomware = 0.75;
constexpr double kUmbralWeb = 0.6;
constexpr double kUmbralInternal = 0.65;
constexpr bool kWarmupDefecto = true;
constexpr long long kWarmupIteraciones = 10;
constexpr long long kIntraOpHilos = 4;

constexpr const char* kFormatoRuta = "ruta del sistema: no vacía, hasta 4096 caracteres, sin caracteres de control";

// Ruta del sistema: no vacía, hasta 4096 caracteres y sin caracteres de control. Que exista y se pueda leer o escribir lo
// comprueba quien la usa (y, antes, el despliegue).
bool ruta_valida(const std::string& s) {
    if (s.empty() || s.size() > 4096) return false;
    for (const char ch : s) {
        const auto c = static_cast<unsigned char>(ch);
        if (c < 0x20 || c == 0x7f) return false;
    }
    return true;
}

// [CONFIG-RETIRADOS-D360] Los sockets: la combinación que funciona en el lab (VMs en el mismo hardware) es el defecto.
// El tipo (PULL de entrada, PUB de salida) lo fija zmq_handler.cpp; las otras combinaciones, cuando haya un lab
// distribuido de verdad (decisión de Alonso DAY360).
constexpr const char* kEntradaEndpoint = "tcp://127.0.0.1:5571";
constexpr const char* kEntradaModo = "connect";
constexpr const char* kSalidaEndpoint = "tcp://0.0.0.0:5572";
constexpr const char* kSalidaModo = "bind";
constexpr long long kHwm = 1000;
constexpr long long kLingerMs = 100;
constexpr long long kStatsSegundos = 60;
constexpr long long kMemoriaMb = 1024;
constexpr const char* kNivelLog = "info";
constexpr const char* kFicheroLog = "/vagrant/logs/lab/detector.log";
constexpr const char* kBronceDir = "/vagrant/logs/correlation";
constexpr long long kRotacionSegundos = 30;
constexpr const char* kDatasetDir = "/vagrant/logs/lab/ddos_dataset";
constexpr double kDivergencia = 0.3;
constexpr double kMalicioso = 0.7;

constexpr const char* kFormatoEndpoint = "tcp://<host>:<puerto>, puerto en [1, 65535]";
constexpr const char* kFormatoNivel = "trace|debug|info|warn|warning|error|err|critical|off (mayúsculas o minúsculas)";

// tcp://<host>:<puerto>: host no vacío, sin espacios ni caracteres de control; puerto de 1 a 5 cifras, en [1, 65535].
bool endpoint_tcp_valido(const std::string& s) {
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

std::string minusculas(std::string s) {
    for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    return s;
}

// Los nombres que entiende main.cpp (string_to_log_level), sin distinguir mayúsculas (decisión de Alonso DAY360).
bool nivel_log_valido(const std::string& s) {
    const std::string m = minusculas(s);
    for (const char* n : {"trace", "debug", "info", "warn", "warning", "error", "err", "critical", "off"}) {
        if (m == n) return true;
    }
    return false;
}

// ¿Trae el JSON esta ruta "a.b.c"? Solo baja por objetos: un tipo inesperado por el camino es «no».
bool trae(const nlohmann::json& j, const std::string& ruta) {
    const nlohmann::json* n = &j;
    size_t i = 0;
    while (true) {
        const size_t p = ruta.find('.', i);
        const std::string clave = ruta.substr(i, p == std::string::npos ? std::string::npos : p - i);
        if (!n->is_object()) return false;
        const auto it = n->find(clave);
        if (it == n->end()) return false;
        if (p == std::string::npos) return true;
        n = &*it;
        i = p + 1;
    }
}

}  // namespace

std::vector<std::string> ConfigLoader::campos_retirados() {
    return {std::begin(kRetiradosD360), std::end(kRetiradosD360)};
}

std::vector<std::pair<std::string, std::string>> ConfigLoader::campos_movidos() {
    std::vector<std::pair<std::string, std::string>> v;
    for (const auto& [antes, ahora] : kMovidosD360) v.emplace_back(antes, ahora);
    return v;
}

ConfigLoader::ConfigLoader(const std::string& config_path)
    : config_path_(config_path), registro_("ml-detector", std::cerr) {
}

// [HEADS-SWITCH-D305] [HEADS-DEFAULT-OFF-D305] [HEADS-TESTS-D305] la regla de 'enabled' vive en heads_config.hpp (probada en
// tests/unit/test_heads_config.cpp). El estado EFECTIVO de cada cabeza se registra con [HEADS] (zmq_handler).
DetectorConfig ConfigLoader::load() {
    // [CONFIG-CHECK-D363] sin fichero no hay configuración: una línea [CONFIG-ERROR] (como el sniffer, DAY362) y la
    // excepción, que main convierte en salida 1 y --check-config en resultado=ilegible
    const auto sin_fichero = [&](const char* motivo, const char* id, const std::string& msg) {
        argus::config_log::Campo c;
        c.nivel = argus::config_log::Nivel::error;
        c.comp = "ml-detector";
        c.campo = "fichero";
        c.valor = config_path_;
        c.origen = "-c";
        c.motivo = motivo;
        c.id = id;
        c.msg = msg;
        argus::config_log::escribir(std::cerr, c);  // el mismo flujo que el registro
        std::string e = "[CONFIG-ERROR] fichero ";
        e += motivo;
        e += ": ";
        e += config_path_;
        throw std::runtime_error(e);
    };
    std::error_code ec;
    if (!std::filesystem::exists(config_path_, ec)) {
        sin_fichero("no_existe", "CFG_FICHERO_NO_EXISTE", "el fichero de configuración no existe");
    }
    std::ifstream file(config_path_);
    if (!file.is_open()) {
        sin_fichero("no_abre", "CFG_FICHERO_NO_ABRE", "el fichero de configuración no se puede abrir (permisos)");
    }
    try {
        file >> json_;
    } catch (const nlohmann::json::exception& e) {
        // con += y no con const char* + std::string (GCC 12.2 con -O3 -flto, lección DAY355)
        std::string msg = "el fichero no es un JSON válido: ";
        msg += argus::config_log::acotado(e.what(), 160);
        sin_fichero("no_json", "CFG_FICHERO_NO_JSON", msg);
    }
    argus::json_estricto::avisar(file, registro_);  // [JSON-ESTRICTO-D369]
    
    DetectorConfig config;

    // [CONFIG-RETIRADOS-D360] antes de leer nada: ningún operator[] ha creado aún claves vacías
    for (const char* campo : kRetiradosD360) {
        if (trae(json_, campo)) registro_.obsoleto(campo, kMsgRetirado);
    }
    for (const auto& [antes, ahora] : kMovidosD360) {
        if (trae(json_, antes)) {
            registro_.obsoleto(antes, std::string("este campo ahora va en ") + ahora + " (cada cabeza lleva en su bloque "
                               "todo lo suyo, DAY360); aquí se ignora: muévelo en este JSON y en la plantilla de la que sale");
        }
    }
    if (trae(json_, "ml.level1.features_count")) registro_.obsoleto("ml.level1.features_count", kMsgRasgos);
    
    namespace cn = argus::config_nlohmann;

    // ========================================
    // Network y ZMQ [CONFIG-RETIRADOS-D360] el JSON manda; si un campo falta o no vale se aplica el defecto (la
    // combinación del lab), se dice con [CONFIG-DEFAULT] y el ml-detector arranca igual. Los rangos son de cordura.
    // ========================================
    {
        const auto net = cn::bloque(json_, "network");
        const auto socket = [&](const char* clave, const char* endpoint_def, const char* modo_def, auto& destino) {
            const auto b = cn::bloque(net, clave);
            const std::string ctx = std::string("network.") + clave;
            const auto ep = cn::texto(b, "endpoint");
            destino.endpoint = registro_.texto(ctx + ".endpoint", ep, endpoint_def,
                                               ep.valor && endpoint_tcp_valido(*ep.valor), kFormatoEndpoint);
            const auto mo = cn::texto(b, "mode");
            destino.mode = registro_.texto(ctx + ".mode", mo, modo_def,
                                           mo.valor && (*mo.valor == "connect" || *mo.valor == "bind"), "connect|bind");
            destino.high_water_mark = static_cast<int>(
                registro_.entero(ctx + ".high_water_mark", cn::entero(b, "high_water_mark"), kHwm, 1, 1000000));
        };
        socket("input_socket", kEntradaEndpoint, kEntradaModo, config.network.input_socket);
        socket("output_socket", kSalidaEndpoint, kSalidaModo, config.network.output_socket);

        const auto conn = cn::bloque(cn::bloque(json_, "zmq"), "connection_settings");
        config.zmq.connection_settings.linger_ms = static_cast<int>(
            registro_.entero("zmq.connection_settings.linger_ms", cn::entero(conn, "linger_ms"), kLingerMs, 0, 60000));
    }
    
    // ========================================
    // ETCD
    // ========================================
    // [ETCD-CLIENTE-D316] F1: el bloque viaja entero a la librería (un solo lector para los tres componentes)
    config.etcd.bloque = json_.contains("etcd") ? json_.at("etcd") : nlohmann::json();
    
    // ========================================
    // ML [CONFIG-RETIRADOS-D360] cada cabeza está en el JSON con todo lo suyo, o no está (decisión de Alonso DAY360):
    // sin bloque no se configura, no se le aplica ningún defecto y no participa en la inferencia. Los campos de una
    // cabeza solo se leen si está encendida.
    // ========================================
    {
        const auto ml = cn::bloque(json_, "ml");
        const auto no_configurada = [this](const std::string& ctx) {
            registro_.no_configurado(ctx, "cabeza sin bloque en el JSON: no se configura, no se le aplica ningún defecto "
                                          "y no participa en la inferencia");
        };

        // [DDOS-V1-RETIRE-D306] la cabeza DDoS v1 se retiro: si el JSON aun trae su umbral o su bloque, se avisa y se
        // ignora
        if (trae(json_, "ml.thresholds.level2_ddos")) {
            registro_.obsoleto("ml.thresholds.level2_ddos", "la cabeza DDoS v1 se retiró (DAY306); el campo se ignora: "
                               "quítalo del JSON. La cabeza DDoS vigente es ml.ddos_v2");
        }
        if (trae(json_, "ml.level2.ddos")) {
            registro_.obsoleto("ml.level2.ddos", "la cabeza DDoS v1 se retiró (DAY306); el bloque se ignora: quítalo del "
                               "JSON. La cabeza DDoS vigente es ml.ddos_v2");
        }

        // [DDOS-V2-D293] ml.ddos_v2: el JSON manda; si un campo falta o es inválido se aplica el defecto validado,
        // se dice con [CONFIG-DEFAULT] (argus/config_registro.hpp) y el ml-detector arranca igual.
        if (cn::campo(ml, "ddos_v2") == nullptr) {
            no_configurada("ml.ddos_v2");
        } else {
            const auto d2 = cn::bloque(ml, "ddos_v2");
            config.ml.ddos_v2.enabled = heads::read_enabled(d2, "ml.ddos_v2", registro_);  // [HEADS-DEFAULT-OFF-D305]
            if (config.ml.ddos_v2.enabled) {
                config.ml.ddos_v2.k_ratio =
                    registro_.real("ml.ddos_v2.k_ratio", cn::real(d2, "k_ratio"), 3.0, 1.5, 50.0);
            }
        }

        // level1 (ONNX): sus rutas no tienen defecto (decisión de Alonso DAY360). enabled=true sin ruta válida es como
        // enabled=false, y se avisa.
        if (cn::campo(ml, "level1") == nullptr) {
            no_configurada("ml.level1");
        } else {
            const auto l1 = cn::bloque(ml, "level1");
            bool activa = heads::read_enabled(l1, "ml.level1", registro_);  // [HEADS-SWITCH-D305]
            // Una ruta de modelo: la del JSON si vale; si no, aviso y level1 no se activa.
            const auto ruta_modelo = [&](const char* clave, std::string& destino) {
                const auto l = cn::texto(l1, clave);
                const std::string campo = std::string("ml.level1.") + clave;
                if (l.valor && ruta_valida(*l.valor)) {
                    registro_.json(campo, *l.valor);
                    destino = *l.valor;
                    return true;
                }
                std::string msg = l.hay ? "valor no válido en el JSON: " + argus::config_log::acotado(l.crudo) + "; "
                                        : std::string("falta en el JSON; ");
                msg += kFormatoRuta;
                msg += ". Una ruta de modelo no tiene valor por defecto: level1 NO se activa aunque enabled sea true; el "
                       "ml-detector arranca igual";
                registro_.aviso(campo, !l.hay ? "ausente" : !l.valor ? "tipo" : "formato", msg);
                return false;
            };
            if (activa) {
                const bool dir = ruta_modelo("models_base_dir", config.ml.level1.models_base_dir);
                const bool fic = ruta_modelo("model_file", config.ml.level1.model_file);
                activa = dir && fic;
            }
            if (activa) {
                config.ml.level1.threshold = static_cast<float>(
                    registro_.real("ml.level1.threshold", cn::real(l1, "threshold"), kUmbralLevel1, 0.0, 1.0));
                const auto inf = cn::bloque(l1, "inference");
                config.ml.level1.inference.enable_model_warmup = registro_.booleano(
                    "ml.level1.inference.enable_model_warmup", cn::booleano(inf, "enable_model_warmup"), kWarmupDefecto);
                config.ml.level1.inference.warmup_iterations = static_cast<int>(registro_.entero(
                    "ml.level1.inference.warmup_iterations", cn::entero(inf, "warmup_iterations"), kWarmupIteraciones, 0,
                    1000));
                config.ml.level1.inference.intra_op_threads = static_cast<int>(registro_.entero(
                    "ml.level1.inference.intra_op_threads", cn::entero(inf, "intra_op_threads"), kIntraOpHilos, 1, 64));
            }
            config.ml.level1.enabled = activa;
        }

        // [CONFIG-RETIRADOS-D360] las tres cabezas embebidas en el binario: enabled y, si está encendida, su umbral
        const auto embebida = [&](const nlohmann::json& padre, const char* clave, const std::string& ctx, double umbral,
                                  DetectorConfig::CabezaEmbebida& cab) {
            if (cn::campo(padre, clave) == nullptr) return no_configurada(ctx);
            const auto b = cn::bloque(padre, clave);
            cab.enabled = heads::read_enabled(b, ctx, registro_);  // [HEADS-SWITCH-D305]
            if (cab.enabled) {
                cab.threshold =
                    static_cast<float>(registro_.real(ctx + ".threshold", cn::real(b, "threshold"), umbral, 0.0, 1.0));
            }
        };
        const auto l2 = cn::bloque(ml, "level2");
        const auto l3 = cn::bloque(ml, "level3");
        embebida(l2, "ransomware", "ml.level2.ransomware", kUmbralRansomware, config.ml.level2.ransomware);
        embebida(l3, "web", "ml.level3.web", kUmbralWeb, config.ml.level3.web);
        embebida(l3, "internal", "ml.level3.internal", kUmbralInternal, config.ml.level3.internal);

        if (!config.ml.ddos_v2.enabled && !config.ml.level1.enabled && !config.ml.level2.ransomware.enabled &&
            !config.ml.level3.web.enabled && !config.ml.level3.internal.enabled) {
            // [CONFIG-CHECK-D363] un modo elegido, no un aviso (decisión de Alonso DAY363): sin clasificación, el bronce
            // se sigue escribiendo con final_decision=ALLOW y Suricata y Zeek llegan al grafo por sus adapters. No cuenta
            // para el resumen, así que --check-config lo deja desplegar; [HEADS] ... TODAS APAGADAS lo repite en el log
            argus::config_log::Campo c;
            c.comp = "ml-detector";
            c.campo = "ml";
            c.valor = "ninguna_cabeza";
            c.origen = "json";
            c.id = "CFG_SOLO_CAPTURA";
            c.msg = "ninguna cabeza activa: modo solo captura; el bronce se escribe sin clasificar (final_decision=ALLOW) "
                    "y el ml-detector no pide bloqueos al firewall";
            argus::config_log::escribir(std::cerr, c);
        }
    }
    
    // ========================================
    // Monitoring
    // ========================================
    {
        const auto mon = cn::bloque(json_, "monitoring");
        config.monitoring.stats_interval_seconds = static_cast<int>(registro_.entero(
            "monitoring.stats_interval_seconds", cn::entero(mon, "stats_interval_seconds"), kStatsSegundos, 10, 3600));
        // [HEADS-INTERVALO-D305] entero en [10, 3600], defecto 60
        config.monitoring.heads_log_interval_seconds = static_cast<int>(
            registro_.entero("monitoring.heads_log_interval_seconds",
                             cn::entero(mon, "heads_log_interval_seconds"), 60, 10, 3600));
        config.monitoring.alerts.max_memory_usage_mb = static_cast<int>(
            registro_.entero("monitoring.alerts.max_memory_usage_mb",
                             cn::entero(cn::bloque(mon, "alerts"), "max_memory_usage_mb"), kMemoriaMb, 64, 1048576));
    }
    
    // ========================================
    // Logging
    // ========================================
    {
        const auto lg = cn::bloque(json_, "logging");
        const auto nivel = cn::texto(lg, "level");
        // el log dice el valor tal como viene; el programa lo usa en minúsculas
        config.logging.level = minusculas(registro_.texto("logging.level", nivel, kNivelLog,
                                                          nivel.valor && nivel_log_valido(*nivel.valor), kFormatoNivel));
        const auto fichero = cn::texto(lg, "file");
        config.logging.file = registro_.texto("logging.file", fichero, kFicheroLog,
                                              fichero.valor && ruta_valida(*fichero.valor), kFormatoRuta);
    }
    
    // [CSV-WRITER-RETIRE-D310] el CsvEventWriter se retiro: si el JSON aun trae su bloque, se avisa y se ignora
    if (json_.contains("csv_writer")) {
        registro_.obsoleto("csv_writer", "el CsvEventWriter se retiró (DAY310); el bloque se ignora: quítalo del JSON. Los "
                           "CSV que se generan son los que salen de consultar el grafo");
    }

    // [RAG-LOGGER-RETIRE-D310] el RAG Logger se retiro: si el JSON aun trae su bloque, se avisa y se ignora
    if (json_.contains("rag_logger")) {
        registro_.obsoleto("rag_logger", "el RAG Logger se retiró (DAY310); el bloque se ignora: quítalo del JSON. El "
                           "bronce correlation_v1 y el grafo cubren lo que hacía");
    }

    // ========================================
    // Correlation Writer (bronce correlation_v1) — DAY 201/203
    // DEBT-CONFIG-BRONZE-HARDCODE-001 + DEBT-CIRCUIT-BRONZE-ROTATION-FOLLOW-001
    // ========================================
    {
        const auto corr = cn::bloque(json_, "correlation_writer");
        const auto dir = cn::texto(corr, "base_dir");
        config.correlation_writer.base_dir = registro_.texto("correlation_writer.base_dir", dir, kBronceDir,
                                                             dir.valor && ruta_valida(*dir.valor), kFormatoRuta);
        config.correlation_writer.rotation_seconds = static_cast<int>(registro_.entero(
            "correlation_writer.rotation_seconds", cn::entero(corr, "rotation_seconds"), kRotacionSegundos, 1, 3600));
        // [BRONZE-FASTALERT-D296] opcional: ausente o no booleano -> false con [CONFIG-DEFAULT]; el ml-detector arranca igual
        config.correlation_writer.include_fast_alerts = registro_.booleano(
            "correlation_writer.include_fast_alerts", cn::booleano(corr, "include_fast_alerts"), false);
    }

    // [BRONCE-CLAVE-D310] entero en [10, 3600], defecto 60 (el mismo que trae el JSON)
    config.bronze_key.check_interval_seconds = static_cast<int>(registro_.entero(
        "bronze_key.check_interval_seconds",
        cn::entero(cn::bloque(json_, "bronze_key"), "check_interval_seconds"), 60,
        10, 3600));

    // [DDOS-DATASET-D287] dataset DDoS v2 de laboratorio; apagado por defecto [CONFIG-RETIRADOS-D360] ya no en silencio
    {
        const auto dd = cn::bloque(json_, "ddos_dataset_writer");
        config.ddos_dataset_writer.enabled =
            registro_.booleano("ddos_dataset_writer.enabled", cn::booleano(dd, "enabled"), false);
        const auto dir = cn::texto(dd, "base_dir");
        config.ddos_dataset_writer.base_dir = registro_.texto("ddos_dataset_writer.base_dir", dir, kDatasetDir,
                                                              dir.valor && ruta_valida(*dir.valor), kFormatoRuta);
    }

    // ========================================
    // Scoring thresholds (Day 66)
    // ========================================
    {
        const auto sc = cn::bloque(json_, "scoring");
        config.scoring.divergence_warn_threshold = static_cast<float>(registro_.real(
            "scoring.divergence_warn_threshold", cn::real(sc, "divergence_warn_threshold"), kDivergencia, 0.0, 1.0));
        // [RAG-LOGGER-RETIRE-D310] solo los usaba el RAG Logger: si el JSON aun los trae, se avisa y se ignoran
        for (const char* obsoleto : {"divergence_high_threshold", "requires_rag_threshold"}) {
            if (cn::campo(sc, obsoleto) != nullptr) {
                registro_.obsoleto(std::string("scoring.") + obsoleto, "solo lo usaba el RAG Logger, retirado (DAY310); "
                                   "el campo se ignora: quítalo del JSON");
            }
        }
        config.scoring.malicious_threshold = static_cast<float>(registro_.real(
            "scoring.malicious_threshold", cn::real(sc, "malicious_threshold"), kMalicioso, 0.0, 1.0));
    }

    // [CONFIG-REGISTRO-D359] cada cuánto repite main el resumen de lo que no sale del JSON
    config.config_avisos.repetir_segundos = cn::repetir_segundos(json_, registro_);

    return config;
}

} // namespace ml_detector