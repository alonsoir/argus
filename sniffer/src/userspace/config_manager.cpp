#include "config_manager.hpp"
#include "argus/config_jsoncpp.hpp"  // [CONFIG-REGISTRO-D359]
#include "arranque_error.hpp"  // [ARRANQUE-ERROR-D362]
#include <fstream>
#include <iostream>
#include <sstream>
#include <algorithm>
#include <cstdlib>
#include <filesystem>
#include <arpa/inet.h>  // [CONFIG-CAMPOS-D362] inet_pton
#include <cctype>
#include <initializer_list>
#include <unordered_set>

namespace sniffer {

// [CONFIG-REGISTRO-D359] la regla del JSON (DAY291, DAY308) vive en argus/config_registro.hpp: cada campo se dice con su
// valor y su origen, y lo que no vale toma el DEFECTO validado. El sniffer arranca siempre.
namespace cj = ::argus::config_jsoncpp;
using ::argus::config_log::Registro;

namespace {
// [CONFIG-RETIRADOS-D362] Campos y bloques del JSON que ningún código del sniffer usaba (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001,
// medido DAY362: traza de cada lectura de la configuración con un jsoncpp instrumentado y los miembros marcados
// [[deprecated]] en las 23 fuentes del binario), los que solo salían en el log o solo se validaban (decisión de Alonso
// DAY362; se quedan component.name y cluster_name, que distinguen sniffers en un mismo despliegue), el mecanismo de
// perfiles entero (profiles, profile: la interfaz va en capture.interface) y las claves que el cargador buscaba aunque el
// JSON de referencia no las traía. Si un JSON los trae, cada uno se dice una vez con [CONFIG-OBSOLETO] y el sniffer
// arranca igual (decisión de Alonso DAY360). Un bloque retirado entero es una entrada.
constexpr const char* kRetiradosD362[] = {
    "auto_tuner",
    "backpressure",
    "buffers.flow_state_buffer_entries",
    "buffers.protobuf_serialize_buffer_size",
    "buffers.ring_buffer_entries",
    "buffers.statistics_buffer_entries",
    "buffers.user_processing_queue_depth",
    "buffers.zmq_send_buffer_size",
    "capture.af_xdp",
    "capture.buffer_size",
    "capture.excluded_ports",
    "capture.filter.mode",
    "capture.filter.version",
    "capture.filter_expression",
    "capture.included_protocols",
    "capture.kernel_interface",
    "capture.max_packet_size",
    "capture.min_packet_size",
    "capture.mode",
    "capture.promiscuous_mode",
    "capture.user_interface",
    "capture.xdp_flags",
    "component.kernel_version_required",
    "component.mode",
    "component.version",
    "deployment.detection",
    "deployment.gateway_interface.capture_direction",
    "deployment.gateway_interface.description",
    "deployment.gateway_interface.mode",
    "deployment.gateway_interface.promiscuous",
    "deployment.gateway_interface.xdp_mode",
    "deployment.host_interface.capture_direction",
    "deployment.host_interface.description",
    "deployment.host_interface.mode",
    "deployment.host_interface.promiscuous",
    "deployment.host_interface.xdp_mode",
    "deployment.network_settings",
    "deployment.performance",
    "deployment.validation_mode",
    "fast_detector.logging.log_decisions",
    "fast_detector.logging.log_features",
    "fast_detector.logging.log_frequency_seconds",
    "fast_detector.performance",
    "fast_detector.ransomware.activation_thresholds.burst_connections",
    "fast_detector.ransomware.activation_thresholds.dns_entropy",
    "fast_detector.ransomware.activation_thresholds.failed_dns_ratio",
    "fast_detector.ransomware.activation_thresholds.unique_destinations_30s",
    "fast_detector.ransomware.activation_thresholds.upload_download_ratio",
    "fast_detector.ransomware.classification",
    "identity.private_key",
    "identity.public_key",
    "identity.seed_bin",
    "kernel_space.kernel_features",
    "kernel_space.max_flows_in_kernel",
    "kernel_space.performance",
    "kernel_space.ring_buffer_size",
    "kernel_space.xdp_mode",
    "logging",
    "monitoring.alerts",
    "monitoring.kernel_metrics",
    "monitoring.performance_tracking",
    "monitoring.user_metrics",
    "network.output_socket.high_water_mark",
    "network.output_socket.socket_type",
    "processing",
    "profile",
    "profiles",
    "protobuf",
    "security",
    "sniffer_time_windows",
    "threading.total_worker_threads",
    "transport",
    "zmq.batch_processing",
    "zmq.connection_settings.max_reconnect_attempts",
    "zmq.connection_settings.rcvbuf",
    "zmq.connection_settings.rcvhwm",
    "zmq.connection_settings.reconnect_interval_ms",
    "zmq.connection_settings.recv_timeout_ms",
    "zmq.connection_settings.send_timeout_ms",
    "zmq.queue_management.internal_queues",
    "zmq.queue_management.overflow_policy",
    "zmq.queue_management.queue_size",
    "zmq.socket_pools.failover_enabled",
    "zmq.socket_pools.load_balancing",
    "zmq.worker_threads",
};

constexpr const char* kMsgRetirado =
    "ningún código lo usa (medido DAY362) y ya no está en el JSON de referencia: es candidato inmediato a ser borrado. "
    "Quítalo de este JSON y, por favor, abre una PR para que desaparezca también de la plantilla de la que sale";

// Las rutas concretas de 'ruta' ("a.b.c", "*" = cualquier clave) que trae el JSON, en orden. Lineal en lo que recorre.
// Copia de la del firewall (DAY361); a common/, con DEBT-CONFIG-RETIRADOS-COMUN-001.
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
}  // namespace

// [TIMEBASE-D295] Seccion "timebase" del JSON (contrato temporal v1); defectos y rangos, en timebase.hpp.
namespace {
::argus::timebase::TimebaseParams parse_timebase(const Json::Value& root, Registro& reg) {
    namespace tb = ::argus::timebase;
    const Json::Value t = cj::bloque(root, "timebase");
    const tb::TimebaseParams d{};
    const auto periodo = cj::real(t, "anchor_period_s");
    const auto ventana = cj::real(t, "slew_window_s");
    const double vp = Registro::vale(periodo, tb::kAnchorPeriodMin, tb::kAnchorPeriodMax) ? *periodo.valor : d.anchor_period_s;
    const double vv = Registro::vale(ventana, tb::kSlewWindowMin, tb::kSlewWindowMax) ? *ventana.valor : d.slew_window_s;
    const std::string regla = vv >= vp ? "" : "slew_window_s >= anchor_period_s";
    tb::TimebaseParams p{};
    p.anchor_period_s = reg.real("timebase.anchor_period_s", periodo, d.anchor_period_s, tb::kAnchorPeriodMin,
                                 tb::kAnchorPeriodMax, "", regla);
    p.step_threshold_s = reg.real("timebase.step_threshold_s", cj::real(t, "step_threshold_s"), d.step_threshold_s,
                                  tb::kStepThresholdMin, tb::kStepThresholdMax);
    p.slew_window_s = reg.real("timebase.slew_window_s", ventana, d.slew_window_s, tb::kSlewWindowMin, tb::kSlewWindowMax,
                               "", regla);
    p.slew_ppm_threshold = reg.real("timebase.slew_ppm_threshold", cj::real(t, "slew_ppm_threshold"), d.slew_ppm_threshold,
                                    tb::kSlewPpmMin, tb::kSlewPpmMax);
    p.stepped_recent_s = reg.real("timebase.stepped_recent_s", cj::real(t, "stepped_recent_s"), d.stepped_recent_s,
                                  tb::kSteppedRecentMin, tb::kSteppedRecentMax);
    return p;
}
}  // namespace

// [CONFIG-CAMPOS-D362] Formatos de los campos de texto y de las listas (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, tabla
// aprobada por Alonso DAY362). Cada uno en el _doc_ de su campo en sniffer.json.
namespace {
constexpr const char* kFmtNombre = "texto de 1 a 64 caracteres [A-Za-z0-9._-]";
constexpr const char* kFmtIface = "nombre de interfaz Linux: de 1 a 15 caracteres, sin '/', ':' ni espacios, ni . ni ..";
constexpr const char* kFmtPrioridad = "low|normal|high|realtime";
constexpr const char* kFmtRol = "wan|lan";

bool una_de(const std::string& s, std::initializer_list<const char*> v) {
    return std::any_of(v.begin(), v.end(), [&](const char* x) { return s == x; });
}

bool nombre_vale(const std::string& s) {
    if (s.empty() || s.size() > 64) return false;
    return std::all_of(s.begin(), s.end(), [](char ch) {
        const auto c = static_cast<unsigned char>(ch);
        return std::isalnum(c) != 0 || c == '.' || c == '_' || c == '-';
    });
}

// La regla del kernel para un nombre de interfaz (dev_valid_name): IFNAMSIZ 16 con el cero final.
bool iface_vale(const std::string& s) {
    if (s.empty() || s.size() > 15 || s == "." || s == "..") return false;
    return std::none_of(s.begin(), s.end(), [](char ch) {
        return ch == '/' || ch == ':' || std::isspace(static_cast<unsigned char>(ch)) != 0;
    });
}

bool ipv4_vale(const std::string& s) {
    in_addr a{};
    return inet_pton(AF_INET, s.c_str(), &a) == 1;
}

// Vacío (sin fichero) o ruta absoluta de fichero: empieza por / y no acaba en /.
bool ruta_o_vacio(const std::string& s) { return s.empty() || (s.front() == '/' && s.back() != '/'); }

std::string lista_json(const std::vector<long long>& v) {
    std::string r = "[";
    for (std::size_t i = 0; i < v.size(); ++i) {
        if (i) r += ',';  // por partes: "," + un temporal da un -Wstringop-overflow falso en GCC 12.2 con -flto
        r += std::to_string(v[i]);
    }
    return r + "]";
}

// Lista de enteros. Falta, no es una lista o algún elemento no vale (no es entero, fuera de [mn, mx], repetido si no
// se admiten, más de max_n): la lista entera al defecto, con aviso (decisión de Alonso DAY362, D3). Lineal.
std::vector<long long> lista_enteros(const Json::Value& blk, const std::string& clave, const std::string& campo,
                                     const std::vector<long long>& def, long long mn, long long mx, std::size_t max_n,
                                     bool sin_repetidos, Registro& reg) {
    std::string f = "lista de enteros en [";
    f += std::to_string(mn) + ", " + std::to_string(mx) + "], hasta " + std::to_string(max_n);
    if (sin_repetidos) f += ", sin repetidos";
    const auto* v = cj::campo(blk, clave);
    if (v == nullptr) return reg.defecto(campo, lista_json(def), "ausente", f), def;
    if (!v->isArray()) return reg.defecto(campo, lista_json(def), "tipo", f, cj::crudo(*v)), def;
    std::vector<long long> r;
    std::unordered_set<long long> vistos;
    bool bien = v->size() <= max_n;
    for (Json::ArrayIndex i = 0; bien && i < v->size(); ++i) {
        const Json::Value& e = (*v)[i];
        long long x = 0;
        if (e.type() == Json::intValue) {
            x = static_cast<long long>(e.asLargestInt());
        } else if (e.type() == Json::uintValue && e.asLargestUInt() <= static_cast<Json::LargestUInt>(mx)) {
            x = static_cast<long long>(e.asLargestUInt());
        } else {
            bien = false;
            break;
        }
        bien = x >= mn && x <= mx && (!sin_repetidos || vistos.insert(x).second);
        r.push_back(x);
    }
    if (!bien) return reg.defecto(campo, lista_json(def), "formato", f, cj::crudo(*v)), def;
    reg.json(campo, cj::crudo(*v));
    return r;
}

std::vector<int> a_int(const std::vector<long long>& v) { return {v.begin(), v.end()}; }
std::vector<uint16_t> a_u16(const std::vector<long long>& v) { return {v.begin(), v.end()}; }

std::string texto_con(const Json::Value& blk, const std::string& clave, const std::string& campo, const std::string& def,
                      bool (*vale)(const std::string&), const std::string& formato, Registro& reg,
                      const std::string& detalle = "") {
    const auto l = cj::texto(blk, clave);
    return reg.texto(campo, l, def, l.valor && vale(*l.valor), formato, detalle);
}

std::string enumerado(const Json::Value& blk, const std::string& clave, const std::string& campo, const std::string& def,
                      std::initializer_list<const char*> v, const std::string& formato, Registro& reg) {
    const auto l = cj::texto(blk, clave);
    return reg.texto(campo, l, def, l.valor && una_de(*l.valor, v), formato);
}

int entero_en(const Json::Value& blk, const std::string& clave, const std::string& campo, long long def, long long mn,
              long long mx, Registro& reg) {
    return static_cast<int>(reg.entero(campo, cj::entero(blk, clave), def, mn, mx));
}
}  // namespace

std::unique_ptr<SnifferConfig> ConfigManager::load_from_file(const std::string& config_path) {
    // [ARRANQUE-ERROR-D362] sin fichero no hay configuración: una línea [CONFIG-ERROR] y la excepción llega a
    // strict_load_json_config, que devuelve false (antes, fail_fast salía del proceso desde aquí con [FATAL])
    const auto sin_fichero = [&](const char* motivo, const char* id, const std::string& msg) {
        ::sniffer::arranque::no_arranca("fichero", config_path, "-c", motivo, id, msg);
        throw ConfigException(std::string("[CONFIG-ERROR] fichero ") + motivo + ": " + config_path);
    };
    if (!std::filesystem::exists(config_path)) {
        sin_fichero("no_existe", "CFG_FICHERO_NO_EXISTE", "el fichero de configuración no existe");
    }

    std::ifstream config_file(config_path);
    if (!config_file.is_open()) {
        sin_fichero("no_abre", "CFG_FICHERO_NO_ABRE", "el fichero de configuración no se puede abrir (permisos)");
    }

    Json::Value root;
    Json::CharReaderBuilder builder;
    std::string errors;

    if (!Json::parseFromStream(builder, config_file, &root, &errors)) {
        std::string msg = "el fichero no es un JSON válido: ";
        msg += ::argus::config_log::acotado(errors, 160);
        sin_fichero("no_json", "CFG_FICHERO_NO_JSON", msg);
    }

    auto config = std::make_unique<SnifferConfig>();
    avisar_obsoletos(root, config->registro);  // [CONFIG-RETIRADOS-D362] antes de leer nada

    // [CONFIG-CAMPOS-D362] identidad: component.name y cluster_name distinguen sniffers en un mismo despliegue;
    // node_id viaja en cada evento
    auto& reg = config->registro;
    config->component_name = texto_con(cj::bloque(root, "component"), "name", "component.name", "cpp_evolutionary_sniffer",
                                       nombre_vale, kFmtNombre, reg);
    config->node_id = texto_con(root, "node_id", "node_id", "cpp_sniffer_v33_day12", nombre_vale, kFmtNombre, reg);
    config->cluster_name =
        texto_con(root, "cluster_name", "cluster_name", "ml-defender-dual-nic-stable", nombre_vale, kFmtNombre, reg);

    config->buffers = parse_buffers(cj::bloque(root, "buffers"), reg);
    config->threading = parse_threading(cj::bloque(root, "threading"), reg);
    config->capture = parse_capture(cj::bloque(root, "capture"), reg);
    config->deployment = parse_deployment(root, config->capture.interface, reg);
    config->kernel_space = parse_kernel_space(cj::bloque(root, "kernel_space"), config->registro);
    config->timebase = parse_timebase(root, config->registro);  // [TIMEBASE-D295]
    config->flow_table = ::argus::flowtable::parse_flow_table(root, config->registro);  // [FLOW-TABLE-D308] un solo sitio, en el log

    config->network = parse_network(cj::bloque(root, "network"), reg);
    config->zmq = parse_zmq(cj::bloque(root, "zmq"), reg);
    config->etcd = parse_etcd(root.get("etcd", Json::Value{}));
    config->monitoring = parse_monitoring(cj::bloque(root, "monitoring"), config->registro);
    config->avisos_repetir_segundos = cj::repetir_segundos(root, config->registro);  // [CONFIG-REGISTRO-D359]

    std::cout << "[INFO] Enhanced configuration loaded successfully from: " << config_path << std::endl;
    log_config_summary(*config);

    return config;
}

BufferConfig ConfigManager::parse_buffers(const Json::Value& b, Registro& reg) {
    BufferConfig buffers;
    buffers.batch_processing_size =
        static_cast<size_t>(entero_en(b, "batch_processing_size", "buffers.batch_processing_size", 4, 1, 10000, reg));
    return buffers;
}

ThreadingConfig ConfigManager::parse_threading(const Json::Value& t, Registro& reg) {
    ThreadingConfig threading;
    const auto hilos = [&](const char* clave) {
        return entero_en(t, clave, std::string("threading.") + clave, 1, 1, 64, reg);
    };
    threading.ring_consumer_threads = hilos("ring_consumer_threads");
    threading.feature_processor_threads = hilos("feature_processor_threads");
    threading.zmq_sender_threads = hilos("zmq_sender_threads");
    threading.statistics_collector_threads = hilos("statistics_collector_threads");

    // CPU 0..1023: CPU_SETSIZE de glibc
    const Json::Value a = cj::bloque(t, "cpu_affinity");
    threading.cpu_affinity.enabled =
        reg.booleano("threading.cpu_affinity.enabled", cj::booleano(a, "enabled"), false);
    const auto cpus = [&](const char* clave, std::vector<long long> def) {
        return a_int(lista_enteros(a, clave, std::string("threading.cpu_affinity.") + clave, def, 0, 1023, 1024, false,
                                   reg));
    };
    threading.cpu_affinity.ring_consumers = cpus("ring_consumers", {0, 1});
    threading.cpu_affinity.processors = cpus("processors", {2, 3, 4, 5});
    threading.cpu_affinity.zmq_senders = cpus("zmq_senders", {6, 7});
    threading.cpu_affinity.statistics = cpus("statistics", {8});

    // Antes, un texto que no fuera low, high ni realtime quedaba en normal sin decirlo (string_to_priority)
    const Json::Value p = cj::bloque(t, "thread_priorities");
    const auto prioridad = [&](const char* clave, const char* def) {
        threading.thread_priorities[clave] = enumerado(p, clave, std::string("threading.thread_priorities.") + clave,
                                                       def, {"low", "normal", "high", "realtime"}, kFmtPrioridad, reg);
    };
    prioridad("ring_consumers", "high");
    prioridad("processors", "normal");
    prioridad("zmq_senders", "normal");
    return threading;
}

CaptureConfig ConfigManager::parse_capture(const Json::Value& c, Registro& reg) {
    CaptureConfig capture;
    capture.interface = texto_con(c, "interface", "capture.interface", "eth1", iface_vale, kFmtIface, reg);

    // Puertos: los mapas BPF excluded_ports e included_ports tienen 1024 entradas (sniffer.bpf.c). included gana.
    const Json::Value f = cj::bloque(c, "filter");
    capture.filter.excluded_ports =
        a_u16(lista_enteros(f, "excluded_ports", "capture.filter.excluded_ports", {22}, 1, 65535, 1024, true, reg));
    capture.filter.included_ports =
        a_u16(lista_enteros(f, "included_ports", "capture.filter.included_ports", {}, 1, 65535, 1024, true, reg));
    capture.filter.default_action =
        enumerado(f, "default_action", "capture.filter.default_action", "capture", {"capture", "drop"}, "capture|drop", reg);
    return capture;
}

// Sin bloque deployment (o si no es un objeto): host-only sobre capture.interface, dicho con [CONFIG-DEFAULT] (decisión
// de Alonso DAY362, E2). Con bloque, cada campo por la regla; host_interface en host-only y dual (y en gateway-only si
// el JSON la trae, como antes), gateway_interface en gateway-only y dual.
DespliegueConfig ConfigManager::parse_deployment(const Json::Value& root, const std::string& capture_interface,
                                                 Registro& reg) {
    DespliegueConfig d;
    const auto* b = cj::campo(root, "deployment");
    if (b == nullptr || !b->isObject()) {
        reg.defecto("deployment", "host-only sobre capture.interface (" + capture_interface + ")",
                    b == nullptr ? "ausente" : "tipo", "objeto con mode, host_interface y gateway_interface",
                    b == nullptr ? "" : cj::crudo(*b), "una sola interfaz, la de capture.interface");
        d.modo = "host-only";
        d.interfaces.push_back({capture_interface, 0, InterfaceMode::HOST_BASED, true});
        return d;
    }
    d.modo = enumerado(*b, "mode", "deployment.mode", "dual", {"host-only", "gateway-only", "dual"},
                       "host-only|gateway-only|dual", reg);
    const auto interfaz = [&](const char* clave, const char* nombre, const char* rol, InterfaceMode modo) {
        const Json::Value i = cj::bloque(*b, clave);
        const std::string ctx = std::string("deployment.") + clave;
        const auto n = texto_con(i, "name", ctx + ".name", nombre, iface_vale, kFmtIface, reg);
        const auto r = enumerado(i, "role", ctx + ".role", rol, {"wan", "lan"}, kFmtRol, reg);
        d.interfaces.push_back({n, 0, modo, r == "wan"});
    };
    if (d.modo != "gateway-only" || cj::campo(*b, "host_interface") != nullptr) {
        interfaz("host_interface", "eth1", "wan", InterfaceMode::HOST_BASED);
    }
    if (d.modo != "host-only") interfaz("gateway_interface", "eth2", "lan", InterfaceMode::GATEWAY);
    return d;
}

// [DDOS-HYST-D291] Parametros de la EWMA por victima; defectos y rangos, en ddos_contract_v2.hpp.
namespace {
::argus::ddos::VictimEwmaParams parse_victim_ewma(const Json::Value& k, int interval_ms, Registro& reg) {
    namespace dd = ::argus::ddos;
    const dd::VictimEwmaParams d{};
    dd::VictimEwmaParams p{};
    const auto real = [&](const char* clave, double def, double mn, double mx, const std::string& regla = "") {
        return reg.real(std::string("kernel_space.") + clave, cj::real(k, clave), def, mn, mx, "", regla);
    };
    const auto entero = [&](const char* clave, uint64_t def, double mn, double mx) {
        return static_cast<uint64_t>(reg.entero(std::string("kernel_space.") + clave, cj::entero(k, clave),
                                                static_cast<long long>(def), static_cast<long long>(mn),
                                                static_cast<long long>(mx)));
    };
    const auto in = cj::real(k, "ddos_victim_ewma_k_in");
    const auto out = cj::real(k, "ddos_victim_ewma_k_out");
    const double vin = Registro::vale(in, dd::kVictimEwmaKInMin, dd::kVictimEwmaKInMax) ? *in.valor : d.k_in;
    const double vout = Registro::vale(out, dd::kVictimEwmaKOutMin, dd::kVictimEwmaKOutMax) ? *out.valor : d.k_out;
    const std::string regla = vout < vin ? "" : "ddos_victim_ewma_k_out < ddos_victim_ewma_k_in";

    p.alpha = real("ddos_victim_ewma_alpha", d.alpha, dd::kVictimEwmaAlphaMin, dd::kVictimEwmaAlphaMax);
    p.abs_pps = real("ddos_victim_ewma_abs_pps", d.abs_pps, dd::kVictimEwmaAbsPpsMin, dd::kVictimEwmaAbsPpsMax);  // [DDOS-ETAPA1-D298]
    if (k.isMember("ddos_victim_ewma_tau_s")) {
        reg.obsoleto("kernel_space.ddos_victim_ewma_tau_s",
                     "el campo no se usa desde DAY298 (bajo_presion congela la EWMA; antes aprendía con alfa lento y absorbía "
                     "los ataques sostenidos); quítalo del JSON");
    }
    p.k_in = real("ddos_victim_ewma_k_in", d.k_in, dd::kVictimEwmaKInMin, dd::kVictimEwmaKInMax, regla);
    p.k_out = real("ddos_victim_ewma_k_out", d.k_out, dd::kVictimEwmaKOutMin, dd::kVictimEwmaKOutMax, regla);
    p.warm_windows = entero("ddos_victim_ewma_warm_windows", d.warm_windows, dd::kVictimEwmaWarmMin, dd::kVictimEwmaWarmMax);
    p.floor_pps = real("ddos_victim_ewma_floor_pps", d.floor_pps, dd::kVictimEwmaFloorMin, dd::kVictimEwmaFloorMax);
    p.evict_windows = entero("ddos_victim_ewma_evict_windows", d.evict_windows, dd::kVictimEwmaEvictMin,
                             dd::kVictimEwmaEvictMax);
    p.arranque_ventanas = entero("ddos_victim_arranque_ventanas", d.arranque_ventanas, dd::kVictimArranqueVentanasMin,
                                 dd::kVictimArranqueVentanasMax);  // [DDOS-ESTADO-ARRANQUE-D299]
    p.estado_volcado_ventanas = entero("ddos_victim_estado_volcado_ventanas", d.estado_volcado_ventanas,
                                       dd::kVictimEstadoVolcadoMin, dd::kVictimEstadoVolcadoMax);  // [DDOS-ESTADO-PERSIST-D299]
    p.estado_max_edad_ventanas = entero("ddos_victim_estado_max_edad_ventanas", d.estado_max_edad_ventanas,
                                        dd::kVictimEstadoEdadMin, dd::kVictimEstadoEdadMax);
    const auto ruta = cj::texto(k, "ddos_victim_estado_ruta");
    p.estado_ruta = reg.texto("kernel_space.ddos_victim_estado_ruta", ruta, d.estado_ruta,
                              ruta.valor && dd::victim_estado_ruta_ok(*ruta.valor), "ruta absoluta de un fichero (/dir/fichero)");
    p.interval_ms = static_cast<double>(interval_ms);
    std::cout << "[DDOS-HYST] ewma alpha=" << p.alpha << " bajo_presion=congelada abs_pps=" << p.abs_pps
              << " k_in=" << p.k_in << " k_out=" << p.k_out << " warm=" << p.warm_windows
              << " floor_pps=" << p.floor_pps << " evict=" << p.evict_windows
              << " interval_ms=" << p.interval_ms << " arranque_ventanas=" << p.arranque_ventanas
              << " estado_ruta=" << p.estado_ruta << " volcado_ventanas=" << p.estado_volcado_ventanas
              << " max_edad_ventanas=" << p.estado_max_edad_ventanas
              << std::endl;  // [DDOS-ESTADO-ARRANQUE-D299] [DDOS-ESTADO-PERSIST-D299]
    return p;
}
}  // namespace

KernelSpaceConfig ConfigManager::parse_kernel_space(const Json::Value& kernel_json, Registro& reg) {
    KernelSpaceConfig kernel;
    kernel.ebpf_program = texto_con(  // [CONFIG-CAMPOS-D362] si no carga, el sniffer no arranca (D4)
        kernel_json, "ebpf_program", "kernel_space.ebpf_program", "sniffer.bpf.o",
        [](const std::string& x) { return !x.empty(); }, "nombre o ruta de fichero, no vacío", reg);
    // [DDOS-KREAD-D274:CFG-MGR-CPP] lector del agregador DDoS en-kernel (DAY274)
    kernel.ddos_kernel_agg_enabled =
        reg.booleano("kernel_space.ddos_kernel_agg_enabled", cj::booleano(kernel_json, "ddos_kernel_agg_enabled"), true);
    kernel.ddos_kernel_agg_interval_ms = static_cast<int>(reg.entero(  // los limites del lector (ddos_kernel_reader.hpp)
        "kernel_space.ddos_kernel_agg_interval_ms", cj::entero(kernel_json, "ddos_kernel_agg_interval_ms"), 1000, 100, 60000));
    // Salida de laboratorio del lector: el defecto es sin CSV, no la ruta del lab (decisión de Alonso DAY362, E1)
    kernel.ddos_kernel_agg_csv_path =
        texto_con(kernel_json, "ddos_kernel_agg_csv_path", "kernel_space.ddos_kernel_agg_csv_path", "", ruta_o_vacio,
                  "vacío (sin CSV) o ruta absoluta de fichero (empieza por /, no acaba en /)", reg, "sin CSV");
    kernel.ddos_victim_ewma = parse_victim_ewma(kernel_json, kernel.ddos_kernel_agg_interval_ms, reg);  // [DDOS-HYST-D291]

    return kernel;
}

NetworkConfig ConfigManager::parse_network(const Json::Value& n, Registro& reg) {
    NetworkConfig network;
    const Json::Value o = cj::bloque(n, "output_socket");
    network.output_socket.address = texto_con(o, "address", "network.output_socket.address", "127.0.0.1", ipv4_vale,
                                              "dirección IPv4 (cuatro números de 0 a 255)", reg);
    network.output_socket.port = entero_en(o, "port", "network.output_socket.port", 5571, 1, 65535, reg);
    network.output_socket.mode =
        enumerado(o, "mode", "network.output_socket.mode", "bind", {"bind", "connect"}, "bind|connect", reg);
    return network;
}

// Rangos de cordura provisionales: los buenos, con el ADR de valores por hardware.
ZmqConfig ConfigManager::parse_zmq(const Json::Value& z, Registro& reg) {
    ZmqConfig zmq;
    zmq.io_thread_pools = entero_en(z, "io_thread_pools", "zmq.io_thread_pools", 1, 1, 64, reg);
    zmq.socket_pools.push_sockets =
        entero_en(cj::bloque(z, "socket_pools"), "push_sockets", "zmq.socket_pools.push_sockets", 1, 1, 64, reg);
    zmq.queue_management.queue_timeout_ms = entero_en(cj::bloque(z, "queue_management"), "queue_timeout_ms",
                                                      "zmq.queue_management.queue_timeout_ms", 100, 1, 60000, reg);
    const Json::Value c = cj::bloque(z, "connection_settings");
    const auto conexion = [&](const char* clave, long long def, long long mn, long long mx) {
        return entero_en(c, clave, std::string("zmq.connection_settings.") + clave, def, mn, mx, reg);
    };
    zmq.connection_settings.sndhwm = conexion("sndhwm", 10000, 1, 10000000);
    zmq.connection_settings.linger_ms = conexion("linger_ms", 100, 0, 60000);
    zmq.connection_settings.tcp_keepalive = conexion("tcp_keepalive", 1, -1, 1);  // los valores de ZMQ_TCP_KEEPALIVE
    zmq.connection_settings.sndbuf = static_cast<size_t>(conexion("sndbuf", 2621440, 4096, 268435456));
    return zmq;
}

EtcdConfig ConfigManager::parse_etcd(const Json::Value& etcd_json) {
    // [ETCD-CLIENTE-D316] F1: antes, endpoints ausente = "localhost:2379" sin avisar, y 9 campos leídos que no usaba
    // nadie. Ahora el bloque viaja entero a la librería, que valida y registra cada campo.
    EtcdConfig etcd;
    if (!etcd_json.isNull()) {
        Json::StreamWriterBuilder w;
        w["indentation"] = "";
        etcd.bloque_json = Json::writeString(w, etcd_json);
    }
    return etcd;
}

MonitoringConfig ConfigManager::parse_monitoring(const Json::Value& monitoring_json, Registro& reg) {
    MonitoringConfig monitoring;
    monitoring.stats_interval_seconds = static_cast<int>(reg.entero(  // [PARADA-INMEDIATA-D300]
        "monitoring.stats_interval_seconds", cj::entero(monitoring_json, "stats_interval_seconds"), 30, 1, 3600));

    return monitoring;
}

void ConfigManager::validate_config(const SnifferConfig& config) {
    std::vector<std::string> errors;

    // Validate basic configuration
    if (config.component_name.empty()) {
        errors.push_back("Component name cannot be empty");
    }

    if (config.node_id.empty()) {
        errors.push_back("Node ID cannot be empty");
    }

    // Validate network configuration
    if (config.network.output_socket.port <= 0 || config.network.output_socket.port > 65535) {
        errors.push_back("Invalid port number: " + std::to_string(config.network.output_socket.port));
    }

    // Validate threading configuration
    validate_threading_config(config.threading);
    validate_zmq_config(config.zmq);

    // Validate interface
    if (config.capture.interface.empty()) {
        errors.push_back("Capture interface cannot be empty");
    }

    if (!errors.empty()) {
        std::string error_msg = "Configuration validation failed:\n";
        for (const auto& error : errors) {
            error_msg += "  - " + error + "\n";
        }
        fail_fast(error_msg);
    }

    std::cout << "[INFO] Enhanced configuration validation passed" << std::endl;
}

void ConfigManager::validate_threading_config(const ThreadingConfig& threading) {
    if (threading.ring_consumer_threads <= 0) {
        fail_fast("Ring consumer threads must be > 0");
    }
    if (threading.feature_processor_threads <= 0) {
        fail_fast("Feature processor threads must be > 0");
    }
    if (threading.zmq_sender_threads <= 0) {
        fail_fast("ZMQ sender threads must be > 0");
    }
}

void ConfigManager::validate_zmq_config(const ZmqConfig& zmq) {
    if (zmq.socket_pools.push_sockets <= 0) {
        fail_fast("ZMQ push sockets must be > 0");
    }
    if (zmq.connection_settings.sndhwm <= 0) {
        fail_fast("ZMQ send high water mark must be > 0");
    }
}

void ConfigManager::fail_fast(const std::string& error_message) {
    std::cerr << "[FATAL] " << error_message << std::endl;
    std::exit(1);
}

void ConfigManager::log_config_summary(const SnifferConfig& config) {
    std::cout << "\n=== Enhanced Configuration Summary ===" << std::endl;
    std::cout << "Component: " << config.component_name << std::endl;
    std::cout << "Node ID: " << config.node_id << std::endl;
    std::cout << "Cluster: " << config.cluster_name << std::endl;

    // Threading info
    std::cout << "Threading:" << std::endl;
    std::cout << "  - Ring consumers: " << config.threading.ring_consumer_threads << std::endl;
    std::cout << "  - Feature processors: " << config.threading.feature_processor_threads << std::endl;
    std::cout << "  - ZMQ senders: " << config.threading.zmq_sender_threads << std::endl;

    // Capture info
    std::cout << "Capture: " << config.capture.interface << std::endl;

    // Network info
    std::cout << "Output: " << config.network.output_socket.address
              << ":" << config.network.output_socket.port << std::endl;

    // etcd info [ETCD-CLIENTE-D316]: el bloque lo valida y lo registra campo a campo la librería al arrancar
    std::cout << "etcd: " << (config.etcd.bloque_json.empty() ? "sin bloque en el JSON" : "bloque presente")
              << " (lo valida etcd_client::leer_bloque_etcd)" << std::endl;

    std::cout << "=========================================\n" << std::endl;
}

// [CONFIG-RETIRADOS-D362] lo que el sniffer ya no lee (ver config_manager.hpp)
void ConfigManager::avisar_obsoletos(const Json::Value& root, Registro& reg) {
    for (const char* campo : kRetiradosD362) {
        std::vector<std::string> hay;
        presentes(root, campo, 0, "", hay);
        for (const auto& c : hay) reg.obsoleto(c, kMsgRetirado);
    }
}

std::vector<std::string> ConfigManager::campos_retirados() {
    return {std::begin(kRetiradosD362), std::end(kRetiradosD362)};
}

// SnifferConfig methods
bool SnifferConfig::is_valid() const {
    return !component_name.empty() && !node_id.empty() && !capture.interface.empty();
}

std::vector<std::string> SnifferConfig::validate() const {
    std::vector<std::string> errors;
    if (component_name.empty()) errors.push_back("Component name required");
    if (node_id.empty()) errors.push_back("Node ID required");
    if (capture.interface.empty()) errors.push_back("Capture interface required");
    if (network.output_socket.port <= 0) errors.push_back("Valid network port required");
    return errors;
}

} // namespace sniffer