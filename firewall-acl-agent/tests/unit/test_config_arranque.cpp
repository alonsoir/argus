// firewall-acl-agent/tests/unit/test_config_arranque.cpp — [CONFIG-ARRANQUE-D361] ningún campo del firewall.json impide
// arrancar (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, decisiones de Alonso DAY360 y DAY361). El cargador de verdad.
// Predicciones escritas antes de compilar:
//   1 un JSON vacío ({}) carga: los 64 campos salen con su defecto (62 [CONFIG-DEFAULT] y los 2 identificadores de
//     planta con [CONFIG-AVISO], que no tienen defecto); y los valores aplicados son los del firewall.json del repo;
//   2 sin el bloque autonomy (antes, no arrancaba): whitelist_cidrs, las tres redes privadas, motivo=ausente;
//   3 sin ipsets (antes, main salía con 1): blacklist existe con los defectos de sus 6 campos;
//   4 ipsets sin blacklist y con otro ipset: blacklist con sus defectos y el otro, tal cual;
//   5 iptables.chain_name que no vale (antes, validate_config no dejaba arrancar si estaba vacía): su defecto;
//   6 comment de texto (el formato de antes de DAY361): el defecto true, motivo=tipo.
//   7 un fichero que no es JSON, o que es una lista: no carga, con una línea [CONFIG-ERROR] motivo=no_json [CONFIG-CHECK-D364].
// Solo el fichero que no se abre, que no es JSON o que está fuera del prefijo sigue impidiendo arrancar (DAY360).
#include "firewall/config_loader.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <sstream>
#include <string>

namespace {
using namespace mldefender::firewall;
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

struct Carga {
    bool ok = false;
    std::string excepcion;
    FirewallAgentConfig c;
    std::string log;
};

Json::Value del_repo() {
    Json::Value raiz;
    std::ifstream f(FIREWALL_JSON);
    Json::CharReaderBuilder b;
    std::string err;
    comprueba(f.is_open() && Json::parseFromStream(b, f, &raiz, &err), "se lee el firewall.json del repo", err);
    return raiz;
}

// Carga 'raiz' tal cual, o el texto 'crudo' si no va vacío.
Carga cargar(const Json::Value& raiz, const std::string& crudo = "") {
    Carga r;
    char dir[] = "/tmp/test_config_arranque_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return r;
    }
    const std::string d = dir;
    const std::string ruta = d + "/firewall.json";
    {
        std::ofstream f(ruta);
        if (crudo.empty()) f << raiz; else f << crudo;
    }
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    try {
        r.c = ConfigLoader::load_from_file(ruta, d + "/");
        r.ok = true;
    } catch (const std::exception& ex) {
        r.excepcion = ex.what();
    }
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::filesystem::remove_all(d);
    r.log = todo.str();
    return r;
}
Carga cambiar(const std::function<void(Json::Value&)>& f) {
    auto r = del_repo();
    f(r);
    return cargar(r);
}

// Líneas que empiezan por 'prefijo', sin las de isolate.* (su ruta por defecto es la de la máquina)
int lineas(const std::string& log, const std::string& prefijo) {
    int n = 0;
    std::istringstream in(log);
    for (std::string l; std::getline(in, l);) {
        if (l.rfind(prefijo, 0) == 0 && !tiene(l, " campo=isolate.")) ++n;
    }
    return n;
}
const std::string kDef = "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=";
}  // namespace

int main() {
    const auto repo = cargar(del_repo());
    comprueba(repo.ok, "0 el firewall.json del repo carga", repo.excepcion);

    // 1 vacío
    const auto vacio = cargar(Json::Value(Json::objectValue));
    comprueba(vacio.ok, "1 un JSON vacío carga", vacio.excepcion);
    const int nd = lineas(vacio.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent ");
    const int na = lineas(vacio.log, "[CONFIG-AVISO] comp=firewall-acl-agent ");
    comprueba(nd == 62 && na == 2, "1 62 defectos y 2 avisos", std::to_string(nd) + " " + std::to_string(na));
    const auto &a = repo.c, &b = vacio.c;
    comprueba(a.autonomy.whitelist_cidrs == b.autonomy.whitelist_cidrs && a.autonomy.zmq_endpoint == b.autonomy.zmq_endpoint &&
                  a.autonomy.reconcile_interval_sec == b.autonomy.reconcile_interval_sec &&
                  a.iptables.chain_name == b.iptables.chain_name && a.ipsets.size() == 1 && b.ipsets.size() == 1 &&
                  a.ipsets.at("blacklist").set_name == b.ipsets.at("blacklist").set_name &&
                  a.ipsets.at("blacklist").comment == b.ipsets.at("blacklist").comment &&
                  a.ipsets.at("blacklist").set_type == b.ipsets.at("blacklist").set_type &&
                  a.zmq.topic == b.zmq.topic && a.operation.dry_run == b.operation.dry_run &&
                  a.transport.encryption.enabled == b.transport.encryption.enabled,
              "1 los valores aplicados, los del firewall.json del repo (regla DAY308)");

    // 2 sin autonomy
    const auto sa = cambiar([](Json::Value& r) { r.removeMember("autonomy"); });
    comprueba(sa.ok && sa.c.autonomy.whitelist_cidrs == kWhitelistCidrsDefecto &&
                  tiene(sa.log, kDef + "autonomy.whitelist_cidrs valor=[10.0.0.0/8,172.16.0.0/12,192.168.0.0/16] origen=defecto motivo=ausente "),
              "2 sin autonomy: carga con las tres redes privadas", sa.excepcion);

    // 3 sin ipsets
    const auto si = cambiar([](Json::Value& r) { r.removeMember("ipsets"); });
    comprueba(si.ok && si.c.ipsets.size() == 1 && si.c.ipsets.count("blacklist") == 1 &&
                  si.c.ipsets.at("blacklist").set_name == "ml_defender_blacklist_test",
              "3 sin ipsets: blacklist con sus defectos", si.excepcion);
    int seis = 0;
    for (const char* k : {"set_name", "set_type", "hash_size", "max_elements", "timeout", "comment"})
        seis += tiene(si.log, kDef + "ipsets.blacklist." + k + " ") ? 1 : 0;
    comprueba(seis == 6, "3 los 6 campos de blacklist, dichos como defectos", std::to_string(seis));

    // 4 sin blacklist y con otro
    const auto sb = cambiar([](Json::Value& r) {
        r["ipsets"]["whitelist"] = r["ipsets"]["blacklist"];
        r["ipsets"]["whitelist"]["set_name"] = "ml_defender_whitelist_lab";
        r["ipsets"].removeMember("blacklist");
    });
    comprueba(sb.ok && sb.c.ipsets.size() == 2 && sb.c.ipsets.at("blacklist").set_name == "ml_defender_blacklist_test" &&
                  sb.c.ipsets.at("whitelist").set_name == "ml_defender_whitelist_lab" &&
                  tiene(sb.log, kDef + "ipsets.blacklist.set_name valor=ml_defender_blacklist_test origen=defecto motivo=ausente "),
              "4 sin blacklist: blacklist con sus defectos y el otro, tal cual", sb.excepcion);

    // 5 cadena
    const auto sc = cambiar([](Json::Value& r) { r["iptables"]["chain_name"] = "ARGUS; iptables -F"; });
    comprueba(sc.ok && sc.c.iptables.chain_name == "ML_DEFENDER_TEST" &&
                  tiene(sc.log, kDef + "iptables.chain_name valor=ML_DEFENDER_TEST origen=defecto motivo=formato "),
              "5 chain_name que no vale: su defecto", sc.excepcion);
    const auto sv = cambiar([](Json::Value& r) { r["iptables"]["chain_name"] = ""; });
    comprueba(sv.ok && sv.c.iptables.chain_name == "ML_DEFENDER_TEST", "5 chain_name vacío: su defecto (antes, no arrancaba)", sv.excepcion);

    // 6 comment de texto
    const auto st = cambiar([](Json::Value& r) { r["ipsets"]["blacklist"]["comment"] = "ML Defender TEST blocked IPs"; });
    comprueba(st.ok && st.c.ipsets.at("blacklist").comment && tiene(st.log, kDef + "ipsets.blacklist.comment valor=true origen=defecto motivo=tipo "),
              "6 comment de texto: true, motivo=tipo", st.excepcion);
    const auto sf = cambiar([](Json::Value& r) { r["ipsets"]["blacklist"]["comment"] = false; });
    comprueba(sf.ok && !sf.c.ipsets.at("blacklist").comment, "6 comment false se aplica", sf.excepcion);

    // lo que sigue impidiendo arrancar: el fichero que no es JSON
    const auto roto = cargar(Json::Value(), "{ esto no es JSON");
    const auto errores = [](const std::string& log) { return lineas(log, "[CONFIG-ERROR] comp=firewall-acl-agent campo=fichero "); };
    comprueba(!roto.ok && errores(roto.log) == 1 && tiene(roto.log, " motivo=no_json "),
              "7 un fichero que no es JSON no carga y lo dice en una línea [CONFIG-ERROR]", roto.excepcion + roto.log);
    // [CONFIG-CHECK-D364] una lista es JSON, pero no una configuración (antes, un error interno de jsoncpp)
    const auto lista = cargar(Json::Value(), "[]");
    comprueba(!lista.ok && errores(lista.log) == 1 && tiene(lista.log, " motivo=no_json "),
              "7 una lista no carga y lo dice en una línea [CONFIG-ERROR]", lista.excepcion + lista.log);

    std::cout << "[test_config_arranque] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
