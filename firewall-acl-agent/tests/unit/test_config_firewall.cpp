// firewall-acl-agent/tests/unit/test_config_firewall.cpp — [CONFIG-REGISTRO-D359] DEBT-LAB-RUNTIME-STANDARD-001, parte d, en el
// firewall. El cargador de verdad (ConfigLoader::load_from_file):
//   1. con el firewall.json del repo, todo sale del JSON: ningún defecto ni aviso, cada campo dicho una vez;
//   2. sin las secciones, los mismos valores, dichos como defectos; sin identificadores de planta, [CONFIG-AVISO];
//   3. roto, arranca igual, con el motivo de cada campo y el resumen que los nombra;
//   4. los avisos de valores que sí están en el JSON.
// Sin root ni kernel: solo lee un fichero temporal. Los lectores de jsoncpp los prueba sniffer/tests/test_config_sniffer.cpp.
// Predicciones escritas antes de compilar. FIREWALL_JSON lo da CMake.
#include "firewall/avisos_config.hpp"
#include "firewall/config_loader.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <sstream>
#include <string>

namespace {
using namespace mldefender::firewall;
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
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (size_t p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}

struct Carga {
    bool ok = false;
    std::string excepcion;
    FirewallAgentConfig c;
    std::string log;
};

// Carga el firewall.json del repo tras pasar por 'romper'. Todo lo que escribe (cout y cerr) queda en 'log'.
Carga cargar(const std::function<void(Json::Value&)>& romper) {
    Json::Value raiz;
    {
        std::ifstream f(FIREWALL_JSON);
        Json::CharReaderBuilder b;
        std::string err;
        comprueba(f.is_open() && Json::parseFromStream(b, f, &raiz, &err), "se lee el firewall.json del repo", err);
    }
    romper(raiz);
    Carga r;
    char dir[] = "/tmp/test_config_firewall_XXXXXX";
    if (mkdtemp(dir) == nullptr) {
        comprueba(false, "directorio temporal");
        return r;
    }
    const std::string d = dir;
    const std::string ruta = d + "/firewall.json";
    { std::ofstream(ruta) << raiz; }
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

// Cada campo, una sola línea ([CONFIG], [CONFIG-DEFAULT] o [CONFIG-AVISO]). Devuelve cuántos campos hay. Los de
// isolate.json (isolate.*) no se cuentan: su ruta por defecto es la de la máquina, y lo que haya allí (o no) no es de este
// test; los prueba test_irp_config_firewall.
size_t una_linea_por_campo(const std::string& log, const std::string& que) {
    std::set<std::string> vistos;
    std::istringstream in(log);
    for (std::string l; std::getline(in, l);) {
        if (l.rfind("[CONFIG", 0) != 0 || l.rfind("[CONFIG-OBSOLETO] ", 0) == 0) continue;
        comprueba(tiene(l, "] comp=firewall-acl-agent campo=") && tiene(l, " origen=") && tiene(l, " id=CFG_") &&
                      tiene(l, " msg=\""), que + ": formato", l);
        const auto i = l.find(" campo=") + 7;
        const auto campo = l.substr(i, l.find(' ', i) - i);
        comprueba(vistos.insert(campo).second, que + ": " + campo + " se dice una sola vez");
    }
    std::erase_if(vistos, [](const std::string& c) { return c.rfind("isolate.", 0) == 0; });
    return vistos.size();
}

// "defectos=N avisos=M campos=a,b,c" según las líneas del log, sin los isolate.*. Y, con ellos, lo mismo que el resumen.
std::string por_arreglar(const Carga& c, const std::string& que) {
    int n[2][2] = {{0, 0}, {0, 0}};  // [con isolate, sin isolate][defectos, avisos]
    std::string campos[2];
    std::istringstream in(c.log);
    for (std::string l; std::getline(in, l);) {
        const bool defecto = l.rfind("[CONFIG-DEFAULT] comp=", 0) == 0;
        if (!defecto && l.rfind("[CONFIG-AVISO] comp=", 0) != 0) continue;
        const auto i = l.find(" campo=") + 7;
        const auto campo = l.substr(i, l.find(' ', i) - i);
        for (int k = 0; k < 2; ++k) {
            if (k == 1 && campo.rfind("isolate.", 0) == 0) continue;
            ++n[k][defecto ? 0 : 1];
            if (!campos[k].empty()) campos[k] += ',';
            campos[k] += campo;
        }
    }
    std::string s[2];
    for (int k = 0; k < 2; ++k) {
        if (campos[k].empty()) continue;
        s[k] = "defectos=" + std::to_string(n[k][0]);
        s[k] += " avisos=" + std::to_string(n[k][1]);
        s[k] += " campos=";
        s[k] += campos[k];
    }
    const auto r = c.c.registro.resumen();
    comprueba(s[0].empty() ? r.empty() : r.rfind("[CONFIG-RESUMEN] comp=firewall-acl-agent " + s[0] + " id=CFG_RESUMEN ", 0) == 0,
              que + ": el resumen dice lo mismo que las líneas", r);
    return s[1];
}
}  // namespace

int main() {
    const auto bien = cargar([](Json::Value&) {});
    comprueba(bien.ok, "1 el firewall.json del repo carga", bien.excepcion);
    const auto p1 = por_arreglar(bien, "1");
    comprueba(p1.empty(), "1 firewall.json del repo: ningún defecto ni aviso", p1);
    // set_type 1, escalera 1, isolate_json 1, sombra 9, mitigación 4, hmac 1, protegidos 7, antispoof 6, nivel 1, repetir 1;
    // [CONFIG-CAMPOS-D361] y los 26 que se leían en silencio: dry_run 1, zmq 8, ipsets.blacklist 3, batch_processor 4,
    // recidivism 6, logging.file 1, transport 2, csv_batch_logger 1; [CONFIG-ARRANQUE-D361] y los 6 que impedían arrancar o
    // cambiaron de formato: autonomy 3, ipsets.blacklist.set_name y comment, iptables.chain_name
    const size_t n = una_linea_por_campo(bien.log, "1 firewall.json");
    comprueba(n == 64, "1 firewall.json: 64 campos dichos con [CONFIG]", std::to_string(n));
    // [CONFIG-RETIRADOS-D361] alerting salió del JSON: el del repo no trae nada obsoleto (lo demás, test_config_retirados)
    comprueba(cuenta(bien.log, "[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=") == 0, "1 ningún campo obsoleto");
    comprueba(tiene(bien.log, " campo=recidivism.strike_durations_sec valor=[3600,86400,604800,2073600] origen=json "), "1 la escalera");
    const auto& a = bien.c;

    const auto sin = cargar([](Json::Value& r) {
        for (const char* k : {"ddos_shadow", "ddos_mitigacion", "hmac_key", "protegidos", "recidivism", "logging", "irp", "config_avisos"})
            r.removeMember(k);
        r["ipsets"]["blacklist"].removeMember("set_type");
    });
    const auto& b = sin.c;
    const auto p2 = por_arreglar(sin, "2");
    // [CONFIG-CAMPOS-D361] + 6 de recidivism y logging.file
    comprueba(sin.ok && p2.rfind("defectos=37 avisos=2 ", 0) == 0, "2 sin secciones: 37 defectos y 2 avisos", p2);
    comprueba(una_linea_por_campo(sin.log, "2 sin secciones") == 64, "2 sin secciones: los mismos 64 campos");
    comprueba(cuenta(sin.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=protegidos.hospital_id valor=\"\" origen=ninguno motivo=ausente ") == 1 &&
                  b.protegidos.hospital_id.empty() && b.protegidos.despliegue_id.empty(), "2 sin hospital_id: aviso, y vacío");
    const auto &sa = a.ddos_shadow, &sb = b.ddos_shadow;
    comprueba(sa.enabled == sb.enabled && sa.m == sb.m && sa.k == sb.k && sa.n == sb.n && sa.hold_windows == sb.hold_windows &&
                  sa.resumen_s == sb.resumen_s && sa.lag_max_valid_s == sb.lag_max_valid_s && sa.seq_ventana == sb.seq_ventana &&
                  sa.anomalias_detalle_max == sb.anomalias_detalle_max, "2 ddos_shadow: el defecto es el valor del JSON");
    const auto &ma = a.ddos_mitigacion, &mb = b.ddos_mitigacion;
    comprueba(ma.habilitada == mb.habilitada && ma.min_drops_origen == mb.min_drops_origen && ma.max_origenes == mb.max_origenes &&
                  ma.aviso_castigo_corto_sec == mb.aviso_castigo_corto_sec, "2 ddos_mitigacion: ídem");
    const auto &pa = a.protegidos, &pb = b.protegidos;
    const auto &ta = pa.antispoof, &tb = pb.antispoof;
    comprueba(pa.set_name == pb.set_name && pa.manifiesto_cache == pb.manifiesto_cache && pa.aviso_sec == pb.aviso_sec &&
                  pa.consulta_sec == pb.consulta_sec && pa.comprobacion_kernel_sec == pb.comprobacion_kernel_sec &&
                  ta.cadena == tb.cadena && ta.set_redes == tb.set_redes && ta.set_ips_mac == tb.set_ips_mac && ta.set_mac == tb.set_mac &&
                  ta.log_por_minuto == tb.log_por_minuto && ta.log_rafaga == tb.log_rafaga && tb.valido, "2 protegidos y antispoof: ídem");
    comprueba(a.recidivism.strike_durations_sec == b.recidivism.strike_durations_sec && a.logging.level == b.logging.level &&
                  b.logging.level == "info" && a.hmac_key_check_interval_seconds == b.hmac_key_check_interval_seconds &&
                  a.irp.isolate_config_path == b.irp.isolate_config_path && a.avisos_repetir_segundos == b.avisos_repetir_segundos &&
                  a.ipsets.at("blacklist").set_type == b.ipsets.at("blacklist").set_type, "2 lo demás: ídem (sin logging, info y no debug)");

    const auto mal = cargar([](Json::Value& r) {
        r["ipsets"]["blacklist"]["set_type"] = "list:set";
        r["recidivism"]["strike_durations_sec"] = Json::Value(Json::arrayValue);
        r["recidivism"]["strike_durations_sec"].append(3600);
        r["recidivism"]["strike_durations_sec"].append(0);
        r["irp"]["isolate_json"] = "/tmp/isolate.json";
        r["ddos_shadow"]["n"] = 2;
        r["ddos_shadow"]["k"] = 3;             // k > n: el rango de k es [1, n]
        r["ddos_shadow"]["hold_s"] = 30;       // obsoleto
        r["ddos_mitigacion"]["habilitada"] = "true";
        r["protegidos"]["hospital_id"] = "Hospital Mayúsculas";
        r["protegidos"]["despliegue_id"] = 7;
        r["protegidos"]["manifiesto_cache"] = "/var/../etc/shadow";
        r["protegidos"]["antispoof"]["set_mac"] = "ml_defender_protegidos";  // el mismo que set_name
        r["ddos_protegidos"] = Json::Value(Json::objectValue);               // obsoleto
        r["logging"]["level"] = "WARN";
        r["config_avisos"]["repetir_segundos"] = 86401;
    });
    const auto& m = mal.c;
    comprueba(mal.ok && m.ipsets.at("blacklist").set_type == "hash:ip" && m.recidivism.strike_durations_sec == a.recidivism.strike_durations_sec &&
                  m.irp.isolate_config_path == kRutaIsolateDefecto && m.ddos_shadow.n == 2 && m.ddos_shadow.k == 2 && !m.ddos_mitigacion.habilitada &&
                  m.protegidos.hospital_id.empty() && m.protegidos.despliegue_id.empty() &&
                  m.protegidos.manifiesto_cache == pa.manifiesto_cache && !m.protegidos.antispoof.valido && m.logging.level == "info" &&
                  m.avisos_repetir_segundos == 3600, "3 JSON roto: arranca con los defectos", mal.excepcion);
    comprueba(cuenta(mal.log, " origen=defecto motivo=formato ") == 4 && cuenta(mal.log, " origen=defecto motivo=prefijo ") == 1 &&
                  cuenta(mal.log, " origen=defecto motivo=rango ") == 2 && cuenta(mal.log, " origen=defecto motivo=tipo ") == 1,
              "3 motivos de los defectos (4 formato, 1 prefijo, 2 rango, 1 tipo)");
    comprueba(cuenta(mal.log, " origen=ninguno motivo=formato id=CFG_SIN_DEFECTO ") == 1 && cuenta(mal.log, " origen=ninguno motivo=tipo ") == 1 &&
                  cuenta(mal.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=protegidos.antispoof valor=\"\" origen=ninguno motivo=regla ") == 1,
              "3 motivos de los avisos (formato, tipo, regla)");
    comprueba(cuenta(mal.log, "[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=") == 2, "3 obsoletos: hold_s y ddos_protegidos");
    const auto p3 = por_arreglar(mal, "3");
    comprueba(p3 == "defectos=8 avisos=3 campos=ipsets.blacklist.set_type,recidivism.strike_durations_sec,"
                  "irp.isolate_json,ddos_shadow.k,ddos_mitigacion.habilitada,protegidos.hospital_id,protegidos.despliegue_id,"
                  "protegidos.manifiesto_cache,protegidos.antispoof,logging.level,config_avisos.repetir_segundos",
              "3 el resumen los nombra", p3);

    // secciones que no son objetos: como ausentes, sin lanzar
    const auto raras = cargar([](Json::Value& r) {
        r["ddos_shadow"] = 5; r["ddos_mitigacion"] = "x"; r["protegidos"] = Json::Value(Json::arrayValue); r["recidivism"] = true; r["irp"] = "y";
    });
    const auto p4 = por_arreglar(raras, "3 secciones raras");
    comprueba(raras.ok && p4.rfind("defectos=32 avisos=2 ", 0) == 0, "3 secciones que no son objetos: 32 y 2 ([CONFIG-CAMPOS-D361] + 6 de recidivism)", raras.ok ? p4 : raras.excepcion);

    {
        std::ostringstream os;
        avisar_castigo_corto(os, {}, 3600);
        comprueba(os.str().empty(), "4 sin escalones cortos, nada");
        avisar_castigo_corto(os, {60, 120}, 3600);
        comprueba(os.str().rfind("[CONFIG-AVISO] comp=firewall-acl-agent campo=recidivism.strike_durations_sec valor=[60,120] origen=json "
                                 "motivo=regla id=CFG_AVISO_CASTIGO_CORTO msg=\"", 0) == 0 && cuenta(os.str(), "\n") == 1,
                  "4 escalones cortos", os.str());
    }
    std::cout << "[test_config_firewall] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
