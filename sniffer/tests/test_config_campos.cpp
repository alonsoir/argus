// sniffer/tests/test_config_campos.cpp — [CONFIG-CAMPOS-D362] los 44 campos del sniffer.json que el sniffer leía en
// directo, ahora por la regla común (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, tabla aprobada por Alonso DAY362). El cargador de
// verdad (strict_load_json_config) y DualNICManager. Predicciones escritas antes de compilar:
//   1 con el sniffer.json del repo, cada uno de los 44 sale una vez con [CONFIG] y ninguno con [CONFIG-DEFAULT]; el valor
//     aplicado es el defecto del código (el defecto es el valor del JSON, DAY308) salvo ddos_kernel_agg_csv_path (E1);
//     cada campo tiene su _doc_ en el JSON y dice su defecto;
//   2 con un JSON vacío ({}): los 39 que no son de deployment salen con [CONFIG-DEFAULT] motivo=ausente y su defecto, y
//     deployment entero con una sola línea: host-only sobre capture.interface (E2);
//   3 cada campo con un valor de otro tipo: carga, una línea [CONFIG-DEFAULT] motivo=tipo para ese campo y ninguna para
//     los demás, y se aplica el defecto;
//   4 cada campo con un valor de su tipo que no vale (fuera de rango, formato, lista con un elemento malo): motivo rango o
//     formato, y se aplica el defecto; una lista con un elemento malo va entera al defecto (D3);
//   5 valores válidos distintos del defecto se aplican tal cual, también los extremos de cada rango;
//   6 deployment: no es un objeto = host-only (motivo tipo); host-only = una interfaz; gateway-only sin host_interface =
//     solo la de gateway; dual = las dos; DualNICManager pone el ifindex de "lo".
// Sin root: solo lee ficheros temporales y pregunta el índice de "lo". SNIFFER_JSON lo da CMake.
#include "config_types.h"
#include "dual_nic_manager.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {
int g_casos = 0;
int g_fallos = 0;
// extra va aparte, sin concatenar: "texto" + un temporal da un -Wrestrict falso en GCC 12 con -O3
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}
// Líneas del log que empiezan por la etiqueta y hablan del campo (campo=X seguido de espacio).
int lineas(const std::string& log, const std::string& etiqueta, const std::string& campo, const std::string& motivo = "") {
    std::istringstream in(log);
    int n = 0;
    for (std::string l; std::getline(in, l);) {
        if (l.rfind(etiqueta + " ", 0) != 0 || l.find(" campo=" + campo + " ") == std::string::npos) continue;
        if (motivo.empty() || l.find(" motivo=" + motivo + " ") != std::string::npos) ++n;
    }
    return n;
}
int lineas_todas(const std::string& log, const std::string& etiqueta) {
    std::istringstream in(log);
    int n = 0;
    for (std::string l; std::getline(in, l);) n += l.rfind(etiqueta + " ", 0) == 0;
    return n;
}

Json::Value json_del_repo() {
    Json::Value raiz;
    std::ifstream f(SNIFFER_JSON);
    Json::CharReaderBuilder b;
    std::string err;
    comprueba(f.is_open() && Json::parseFromStream(b, f, &raiz, &err), "se lee el sniffer.json del repo", err);
    return raiz;
}

struct Carga {
    bool ok = false;
    StrictSnifferConfig c;
    std::string log;
};

Carga cargar_json(const Json::Value& raiz) {
    Carga r;
    char dir[] = "/tmp/test_config_campos_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return r;
    }
    const std::string d = dir;
    const std::string ruta = d + "/sniffer.json";
    { std::ofstream(ruta) << raiz; }
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    r.ok = strict_load_json_config(ruta, r.c, false);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::filesystem::remove_all(d);
    r.log = todo.str();
    return r;
}

// El JSON del repo tras pasar por 'cambiar'.
Carga cargar(const std::function<void(Json::Value&)>& cambiar) {
    Json::Value raiz = json_del_repo();
    cambiar(raiz);
    return cargar_json(raiz);
}

Json::Value* nodo(Json::Value& j, const std::string& ruta, std::string& hoja) {
    Json::Value* n = &j;
    size_t i = 0;
    for (size_t p; (p = ruta.find('.', i)) != std::string::npos; i = p + 1) n = &(*n)[ruta.substr(i, p - i)];
    hoja = ruta.substr(i);
    return n;
}
void poner(Json::Value& j, const std::string& ruta, const Json::Value& v) {
    std::string h;
    (*nodo(j, ruta, h))[h] = v;
}

template <class T>
std::string lista(const std::vector<T>& v) {
    std::string r = "[";
    for (size_t i = 0; i < v.size(); ++i) {
        if (i) r += ',';  // por partes: "," + un temporal da un -Wstringop-overflow falso en GCC 12.2 con -flto
        r += std::to_string(v[i]);
    }
    return r + "]";
}
std::string num(double x) {
    std::ostringstream o;
    o << x;
    return o.str();
}

using J = Json::Value;
using Get = std::function<std::string(const StrictSnifferConfig&)>;
struct Prueba {
    J valor;
    std::string esperado;  // malos: el motivo; buenos: lo que debe quedar aplicado
};
struct Campo {
    std::string campo, tipo, def;
    Get get;
    std::vector<Prueba> malos, buenos;
};

J arr(std::initializer_list<J> v) {
    J a(Json::arrayValue);
    for (const auto& x : v) a.append(x);
    return a;
}
J larga(int n) {
    J a(Json::arrayValue);
    for (int i = 1; i <= n; ++i) a.append(i);
    return a;
}
std::string iface(const StrictSnifferConfig& c, size_t i, bool rol) {
    if (c.deployment.interfaces.size() <= i) return "(sin interfaz)";
    const auto& f = c.deployment.interfaces[i];
    return rol ? (f.is_wan ? "wan" : "lan") : f.name;
}

std::vector<Campo> campos() {
    const std::vector<Prueba> nombre_malos = {{"a b", "formato"}, {"", "formato"}, {std::string(65, 'x'), "formato"}};
    const std::vector<Prueba> iface_malos = {{"eth0/1", "formato"}, {"", "formato"}, {"a:b", "formato"},
                                             {"..", "formato"}, {"0123456789abcdef", "formato"}};
    const std::vector<Prueba> iface_buenos = {{"lo", "lo"}, {"abcdefghijklmno", "abcdefghijklmno"}};
    const auto entero = [](const std::string& c, long long def, long long mn, long long mx, Get g) {
        return Campo{c, "entero", std::to_string(def), std::move(g),
                     {{J(static_cast<Json::Int64>(mn - 1)), "rango"},
                      {J(static_cast<Json::Int64>(mx + 1)), "rango"},
                      {J(60.0), "tipo"}},
                     {{J(static_cast<Json::Int64>(mn)), std::to_string(mn)},
                      {J(static_cast<Json::Int64>(mx)), std::to_string(mx)}}};
    };
    const auto real01 = [](const std::string& c, double def, Get g) {
        return Campo{c, "real", num(def), std::move(g), {{-0.1, "rango"}, {1.1, "rango"}}, {{0, "0"}, {1, "1"}, {0.5, "0.5"}}};
    };
    const auto prioridad = [](const std::string& c, const std::string& def, Get g) {
        return Campo{c, "texto", def, std::move(g), {{"media", "formato"}, {"HIGH", "formato"}},
                     {{"low", "low"}, {"realtime", "realtime"}}};
    };
    const auto cpus = [](const std::string& c, const std::string& def, Get g) {
        return Campo{c, "lista", def, std::move(g),
                     {{arr({-1}), "formato"}, {arr({1024}), "formato"}, {arr({"0"}), "formato"}, {arr({0, 1.5}), "formato"},
                      {larga(1025), "formato"}},
                     {{arr({}), "[]"}, {arr({0, 1023}), "[0,1023]"}, {arr({3, 3}), "[3,3]"}}};
    };
    const auto puertos = [](const std::string& c, const std::string& def, Get g) {
        return Campo{c, "lista", def, std::move(g),
                     {{arr({0}), "formato"}, {arr({65536}), "formato"}, {arr({80, 80}), "formato"}, {arr({"22"}), "formato"},
                      {arr({80, -1}), "formato"}, {larga(1025), "formato"}},
                     {{arr({}), "[]"}, {arr({1, 65535}), "[1,65535]"}}};
    };
    const auto booleano = [](const std::string& c, bool def, Get g) {
        return Campo{c, "booleano", def ? "true" : "false", std::move(g), {}, {{!def, def ? "false" : "true"}}};
    };
    const auto b2s = [](bool b) { return std::string(b ? "true" : "false"); };
    using S = const StrictSnifferConfig&;
    return {
        {"component.name", "texto", "cpp_evolutionary_sniffer", [](S c) { return c.component_name; }, nombre_malos,
         {{"sniffer-planta_2.a", "sniffer-planta_2.a"}, {std::string(64, 'x'), std::string(64, 'x')}}},
        {"node_id", "texto", "cpp_sniffer_v33_day12", [](S c) { return c.node_id; }, nombre_malos, {{"nodo-7", "nodo-7"}}},
        {"cluster_name", "texto", "ml-defender-dual-nic-stable", [](S c) { return c.cluster_name; }, nombre_malos,
         {{"hospital.uci", "hospital.uci"}}},
        {"deployment.mode", "texto", "dual", [](S c) { return c.deployment.modo; }, {{"validation", "formato"}},
         {{"host-only", "host-only"}, {"gateway-only", "gateway-only"}}},
        {"deployment.host_interface.name", "texto", "eth1", [](S c) { return iface(c, 0, false); }, iface_malos, iface_buenos},
        {"deployment.host_interface.role", "texto", "wan", [](S c) { return iface(c, 0, true); }, {{"WAN", "formato"}},
         {{"lan", "lan"}}},
        {"deployment.gateway_interface.name", "texto", "eth2", [](S c) { return iface(c, 1, false); }, iface_malos, iface_buenos},
        {"deployment.gateway_interface.role", "texto", "lan", [](S c) { return iface(c, 1, true); }, {{"dmz", "formato"}},
         {{"wan", "wan"}}},
        {"capture.interface", "texto", "eth1", [](S c) { return c.capture_interface; }, iface_malos, iface_buenos},
        puertos("capture.filter.excluded_ports", "[22]", [](S c) { return lista(c.filter.excluded_ports); }),
        puertos("capture.filter.included_ports", "[]", [](S c) { return lista(c.filter.included_ports); }),
        {"capture.filter.default_action", "texto", "capture", [](S c) { return c.filter.default_action; },
         {{"accept", "formato"}}, {{"drop", "drop"}}},
        entero("buffers.batch_processing_size", 4, 1, 10000, [](S c) { return std::to_string(c.buffers.batch_processing_size); }),
        entero("threading.ring_consumer_threads", 1, 1, 64,
               [](S c) { return std::to_string(c.threading.ring_consumer_threads); }),
        entero("threading.feature_processor_threads", 1, 1, 64,
               [](S c) { return std::to_string(c.threading.feature_processor_threads); }),
        entero("threading.zmq_sender_threads", 1, 1, 64, [](S c) { return std::to_string(c.threading.zmq_sender_threads); }),
        entero("threading.statistics_collector_threads", 1, 1, 64,
               [](S c) { return std::to_string(c.threading.statistics_collector_threads); }),
        booleano("threading.cpu_affinity.enabled", false, [b2s](S c) { return b2s(c.threading.cpu_affinity_enabled); }),
        cpus("threading.cpu_affinity.ring_consumers", "[0,1]", [](S c) { return lista(c.threading.ring_consumers_affinity); }),
        cpus("threading.cpu_affinity.processors", "[2,3,4,5]", [](S c) { return lista(c.threading.processors_affinity); }),
        cpus("threading.cpu_affinity.zmq_senders", "[6,7]", [](S c) { return lista(c.threading.zmq_senders_affinity); }),
        cpus("threading.cpu_affinity.statistics", "[8]", [](S c) { return lista(c.threading.statistics_affinity); }),
        prioridad("threading.thread_priorities.ring_consumers", "high", [](S c) { return c.threading.ring_consumers_priority; }),
        prioridad("threading.thread_priorities.processors", "normal", [](S c) { return c.threading.processors_priority; }),
        prioridad("threading.thread_priorities.zmq_senders", "normal", [](S c) { return c.threading.zmq_senders_priority; }),
        {"kernel_space.ebpf_program", "texto", "sniffer.bpf.o", [](S c) { return c.kernel_space.ebpf_program; },
         {{"", "formato"}}, {{"/opt/argus/otro.bpf.o", "/opt/argus/otro.bpf.o"}}},
        booleano("kernel_space.ddos_kernel_agg_enabled", true,
                 [b2s](S c) { return b2s(c.kernel_space.ddos_kernel_agg_enabled); }),
        {"kernel_space.ddos_kernel_agg_csv_path", "texto", "", [](S c) { return c.kernel_space.ddos_kernel_agg_csv_path; },
         {{"relativo.csv", "formato"}, {"/var/lib/argus/", "formato"}}, {{"", ""}, {"/tmp/x.csv", "/tmp/x.csv"}}},
        {"network.output_socket.address", "texto", "127.0.0.1", [](S c) { return c.network_output.address; },
         {{"999.1.1.1", "formato"}, {"localhost", "formato"}, {"::1", "formato"}}, {{"10.0.0.1", "10.0.0.1"}}},
        entero("network.output_socket.port", 5571, 1, 65535, [](S c) { return std::to_string(c.network_output.port); }),
        {"network.output_socket.mode", "texto", "bind", [](S c) { return c.network_output.mode; }, {{"BIND", "formato"}},
         {{"connect", "connect"}}},
        entero("zmq.io_thread_pools", 1, 1, 64, [](S c) { return std::to_string(c.zmq.io_thread_pools); }),
        entero("zmq.socket_pools.push_sockets", 1, 1, 64, [](S c) { return std::to_string(c.zmq.push_sockets); }),
        entero("zmq.queue_management.queue_timeout_ms", 100, 1, 60000,
               [](S c) { return std::to_string(c.zmq.queue_timeout_ms); }),
        entero("zmq.connection_settings.sndhwm", 10000, 1, 10000000, [](S c) { return std::to_string(c.zmq.sndhwm); }),
        entero("zmq.connection_settings.linger_ms", 100, 0, 60000, [](S c) { return std::to_string(c.zmq.linger_ms); }),
        entero("zmq.connection_settings.tcp_keepalive", 1, -1, 1, [](S c) { return std::to_string(c.zmq.tcp_keepalive); }),
        entero("zmq.connection_settings.sndbuf", 2621440, 4096, 268435456, [](S c) { return std::to_string(c.zmq.sndbuf); }),
        real01("fast_detector.ransomware.scores.high_threat", 0.95,
               [](S c) { return num(c.fast_detector.ransomware.scores.high_threat); }),
        real01("fast_detector.ransomware.scores.suspicious", 0.70,
               [](S c) { return num(c.fast_detector.ransomware.scores.suspicious); }),
        real01("fast_detector.ransomware.scores.alert", 0.75, [](S c) { return num(c.fast_detector.ransomware.scores.alert); }),
        entero("fast_detector.ransomware.activation_thresholds.external_ips_30s", 15, 1, 10000,
               [](S c) { return std::to_string(c.fast_detector.ransomware.activation_thresholds.external_ips_30s); }),
        entero("fast_detector.ransomware.activation_thresholds.smb_diversity", 10, 1, 10000,
               [](S c) { return std::to_string(c.fast_detector.ransomware.activation_thresholds.smb_diversity); }),
        booleano("fast_detector.logging.log_activations", true,
                 [b2s](S c) { return b2s(c.fast_detector.logging.log_activations); }),
    };
}

J de_otro_tipo(const std::string& tipo) {
    if (tipo == "texto") return J(5);
    if (tipo == "lista") return J("22");
    if (tipo == "booleano") return J("true");
    return J("5");  // entero, real
}
}  // namespace

int main() {
    const auto cs = campos();
    comprueba(cs.size() == 44, "la tabla tiene los 44 campos", std::to_string(cs.size()));
    const J repo_json = json_del_repo();

    // 1 el JSON del repo
    const auto repo = cargar([](J&) {});
    comprueba(repo.ok, "1 el sniffer.json del repo carga");
    comprueba(lineas_todas(repo.log, "[CONFIG-DEFAULT]") == 0, "1 ningún defecto",
              std::to_string(lineas_todas(repo.log, "[CONFIG-DEFAULT]")));
    for (const auto& f : cs) {
        comprueba(lineas(repo.log, "[CONFIG]", f.campo) == 1, "1 " + f.campo + " sale una vez con [CONFIG]");
        const bool lab = f.campo == "kernel_space.ddos_kernel_agg_csv_path";  // E1: el defecto no es la ruta del lab
        const auto v = f.get(repo.c);
        comprueba(lab ? v == "/vagrant/logs/lab/ddos_windows.csv" : v == f.def,
                  "1 " + f.campo + ": el valor del JSON es el defecto del código", v);
        J copia = repo_json;
        std::string hoja;
        const J* padre = nodo(copia, f.campo, hoja);
        const std::string clave = "_doc_" + hoja;
        const J* doc = padre->find(clave.data(), clave.data() + clave.size());
        comprueba(doc != nullptr && doc->isString() && doc->asString().find("defecto") != std::string::npos,
                  "1 " + f.campo + " tiene su _doc_ con el defecto");
    }

    // 2 JSON vacío
    const auto vacio = cargar_json(J(Json::objectValue));
    comprueba(vacio.ok, "2 un JSON vacío carga");
    for (const auto& f : cs) {
        if (f.campo.rfind("deployment.", 0) == 0) {
            comprueba(lineas(vacio.log, "[CONFIG-DEFAULT]", f.campo) == 0, "2 " + f.campo + " no se dice: no hay bloque");
            continue;
        }
        comprueba(lineas(vacio.log, "[CONFIG-DEFAULT]", f.campo, "ausente") == 1, "2 " + f.campo + ": ausente, una vez");
        comprueba(f.get(vacio.c) == f.def, "2 " + f.campo + ": el defecto", f.get(vacio.c));
    }
    comprueba(lineas(vacio.log, "[CONFIG-DEFAULT]", "deployment", "ausente") == 1, "2 deployment ausente, una línea");
    comprueba(vacio.c.deployment.modo == "host-only" && vacio.c.deployment.interfaces.size() == 1 &&
                  vacio.c.deployment.interfaces[0].name == "eth1" && vacio.c.deployment.interfaces[0].is_wan &&
                  vacio.c.deployment.interfaces[0].mode == sniffer::InterfaceMode::HOST_BASED,
              "2 sin deployment: host-only, una interfaz, la de capture.interface");

    // 3 de otro tipo; 4 que no vale; 5 válidos
    for (const auto& f : cs) {
        auto probar = [&](const J& valor, const std::string& motivo, const std::string& que) {
            const auto r = cargar([&](J& j) { poner(j, f.campo, valor); });
            const auto v = f.get(r.c);
            comprueba(r.ok && lineas(r.log, "[CONFIG-DEFAULT]", f.campo, motivo) == 1 &&
                          lineas_todas(r.log, "[CONFIG-DEFAULT]") == 1 && v == f.def,
                      que + " " + f.campo + " = " + valor.toStyledString().substr(0, 40) + ": motivo " + motivo +
                          " y el defecto",
                      v);
        };
        probar(de_otro_tipo(f.tipo), "tipo", "3");
        for (const auto& m : f.malos) probar(m.valor, m.esperado, "4");
        for (const auto& b : f.buenos) {
            const auto r = cargar([&](J& j) { poner(j, f.campo, b.valor); });
            comprueba(r.ok && lineas(r.log, "[CONFIG]", f.campo) == 1 && lineas_todas(r.log, "[CONFIG-DEFAULT]") == 0 &&
                          f.get(r.c) == b.esperado,
                      "5 " + f.campo + " = " + b.esperado + " se aplica", f.get(r.c));
        }
    }

    // 6 deployment
    const auto no_obj = cargar([](J& j) { j["deployment"] = "dual"; });
    comprueba(no_obj.ok && lineas(no_obj.log, "[CONFIG-DEFAULT]", "deployment", "tipo") == 1 &&
                  no_obj.c.deployment.modo == "host-only" && no_obj.c.deployment.interfaces.size() == 1,
              "6 deployment que no es un objeto: host-only, motivo tipo");
    const auto host = cargar([](J& j) { j["deployment"]["mode"] = "host-only"; });
    comprueba(host.ok && host.c.deployment.interfaces.size() == 1 && host.c.deployment.interfaces[0].name == "eth1" &&
                  lineas(host.log, "[CONFIG]", "deployment.gateway_interface.name") == 0,
              "6 host-only: solo host_interface, gateway_interface no se lee");
    const auto gw = cargar([](J& j) {
        j["deployment"]["mode"] = "gateway-only";
        j["deployment"].removeMember("host_interface");
    });
    comprueba(gw.ok && gw.c.deployment.interfaces.size() == 1 && gw.c.deployment.interfaces[0].name == "eth2" &&
                  gw.c.deployment.interfaces[0].mode == sniffer::InterfaceMode::GATEWAY &&
                  lineas_todas(gw.log, "[CONFIG-DEFAULT]") == 0,
              "6 gateway-only sin host_interface: solo la de gateway, sin defectos");
    const auto dual = cargar([](J& j) {
        j["deployment"]["host_interface"]["name"] = "lo";
        j["deployment"]["gateway_interface"]["name"] = "lo";
    });
    comprueba(dual.ok && dual.c.deployment.interfaces.size() == 2 &&
                  dual.c.deployment.interfaces[0].mode == sniffer::InterfaceMode::HOST_BASED &&
                  dual.c.deployment.interfaces[0].is_wan &&
                  dual.c.deployment.interfaces[1].mode == sniffer::InterfaceMode::GATEWAY &&
                  !dual.c.deployment.interfaces[1].is_wan,
              "6 dual: host wan y gateway lan");
    sniffer::DualNICManager dn(dual.c.deployment);
    std::ostringstream log6;
    auto* o6 = std::cout.rdbuf(log6.rdbuf());
    bool ok6 = true;
    try {
        dn.initialize();
    } catch (const std::exception&) {
        ok6 = false;
    }
    std::cout.rdbuf(o6);
    comprueba(ok6 && dn.is_dual_mode() && dn.get_interfaces().size() == 2 && dn.get_interfaces()[0].ifindex != 0,
              "6 DualNICManager con el despliegue del cargador: dual, dos interfaces con su ifindex");

    std::cout << "[test_config_campos] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
