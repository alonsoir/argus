// sniffer/tests/test_config_check.cpp — [CONFIG-CHECK-D363] sniffer --check-config: el cargador de verdad, el lector del
// bloque etcd de verdad y la línea [CONFIG-CHECK] (common/include/argus/config_check.hpp). Sin root y sin arrancar nada:
// los ficheros PEM del bloque etcd son temporales propios (el lector solo mira que se puedan leer). El binario entero se
// prueba en la VM (scripts/testing/config_resumen_vm.sh, C7-C10). Predicciones escritas antes de compilar:
//   1 linea() da exactamente las tres formas (ok, con_defectos, ilegible), con el id de cada una;
//   2 el sniffer.json del repo, fuera de /etc/ml-defender/ y con PEM legibles: leído, 0 defectos, 0 avisos, 0 fatales,
//     sale con 0, una sola línea [CONFIG-CHECK] resultado=ok y ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO];
//   3 con los tres campos mal del C2 de la VM: defectos=3, sale con 1, resultado=con_defectos;
//   4 con etcd.key_file ilegible: avisos=1, etcd_fatales=1, sale con 1 (un fatal del bloque etcd no se despliega);
//   5 con un campo retirado (auto_tuner): un [CONFIG-OBSOLETO] y sale con 0 (los obsoletos solo avisan);
//   6 un fichero que no existe y otro que no es JSON: ilegible, sale con 1, y una línea [CONFIG-ERROR] cada uno;
//   7 [JSON-ESTRICTO-D369] una clave repetida y texto detrás: se lee (vale la última), avisos=2 y sale con 1.
#include "comprobar_config.hpp"

#include <nlohmann/json.hpp>

#include <unistd.h>

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& extra = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (extra.empty() ? "" : ": ") << extra << "\n";
    }
}
int lineas_con(const std::string& log, const std::string& prefijo) {
    std::istringstream in(log);
    int n = 0;
    for (std::string l; std::getline(in, l);) n += l.rfind(prefijo, 0) == 0;
    return n;
}
bool hay(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

struct Corrida {
    int rc = -1;
    ::argus::config_check::Resultado r;
    std::string log;
};
// Lo que escribe el cargador va a std::cout (su registro) y a std::cerr: todo, al mismo sitio que la línea final.
Corrida correr(const std::string& ruta) {
    Corrida c;
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    c.r = sniffer::comprobar_config::comprobar(ruta, std::cout);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::ostringstream todo2;
    o = std::cout.rdbuf(todo2.rdbuf());
    e = std::cerr.rdbuf(todo2.rdbuf());
    c.rc = sniffer::comprobar_config::ejecutar(ruta, std::cout);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    c.log = todo2.str();
    return c;
}

std::string escribir(const std::filesystem::path& p, const std::string& texto) {
    std::ofstream f(p);
    f << texto;
    return p.string();
}
}  // namespace

int main() {
    namespace fs = std::filesystem;
    char plantilla[] = "/tmp/test_config_check_XXXXXX";
    const char* d = mkdtemp(plantilla);
    if (d == nullptr) {
        std::cerr << "FALLA: mkdtemp\n";
        return 1;
    }
    const fs::path dir(d);
    for (const char* pem : {"ca.crt", "sniffer.crt", "sniffer.key"}) escribir(dir / pem, "-----BEGIN PRUEBA-----\n");

    nlohmann::json base;
    {
        std::ifstream f(SNIFFER_JSON);
        base = nlohmann::json::parse(f);
    }
    base["etcd"]["ca_file"] = (dir / "ca.crt").string();
    base["etcd"]["cert_file"] = (dir / "sniffer.crt").string();
    base["etcd"]["key_file"] = (dir / "sniffer.key").string();

    // 1 la línea, tal cual
    {
        using argus::config_check::linea;
        argus::config_check::Resultado ok;
        ok.leido = true;
        const std::string l_ok = linea("sniffer", "/tmp/a.json", ok);
        comprueba(l_ok == "[CONFIG-CHECK] comp=sniffer fichero=/tmp/a.json resultado=ok defectos=0 avisos=0 etcd_fatales=0 "
                          "id=CFG_CHECK_OK msg=\"cada campo sale del JSON: se puede desplegar\"",
                  "1 línea ok", l_ok);
        argus::config_check::Resultado mal = ok;
        mal.defectos = 2;
        mal.avisos = 1;
        mal.etcd_fatales = 1;
        const std::string l_mal = linea("sniffer", "/tmp/a.json", mal);
        comprueba(l_mal == "[CONFIG-CHECK] comp=sniffer fichero=/tmp/a.json resultado=con_defectos defectos=2 avisos=1 "
                           "etcd_fatales=1 id=CFG_CHECK_DEFECTOS msg=\"hay campos que no salen del JSON (arriba, uno por "
                           "línea): no se despliega\"",
                  "1 línea con_defectos", l_mal);
        const std::string l_no = linea("sniffer", "/tmp/a b.json", argus::config_check::Resultado{});
        comprueba(l_no == "[CONFIG-CHECK] comp=sniffer fichero=\"/tmp/a b.json\" resultado=ilegible id=CFG_CHECK_ILEGIBLE "
                          "msg=\"no se puede leer como JSON (el motivo, en la línea [CONFIG-ERROR] de arriba): no se despliega\"",
                  "1 línea ilegible (y la ruta con espacio, entre comillas)", l_no);
        comprueba(argus::config_check::salida(ok) == 0 && argus::config_check::salida(mal) == 1 &&
                      argus::config_check::salida(argus::config_check::Resultado{}) == 1,
                  "1 salida: 0 solo si está limpio");
    }

    // 2 el JSON del repo
    {
        const auto c = correr(escribir(dir / "bien.json", base.dump(2)));
        comprueba(c.r.leido && c.r.defectos == 0 && c.r.avisos == 0 && c.r.etcd_fatales == 0, "2 repo: 0/0/0",
                  std::to_string(c.r.defectos) + "/" + std::to_string(c.r.avisos) + "/" + std::to_string(c.r.etcd_fatales));
        comprueba(c.rc == 0, "2 repo: sale con 0", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-CHECK] comp=sniffer ") == 1, "2 una línea [CONFIG-CHECK]");
        comprueba(lineas_con(c.log, "[CONFIG-CHECK] comp=sniffer fichero=" + (dir / "bien.json").string() + " resultado=ok ") == 1,
                  "2 resultado=ok con su ruta");
        comprueba(lineas_con(c.log, "[CONFIG-DEFAULT] ") + lineas_con(c.log, "[CONFIG-AVISO] ") == 0,
                  "2 ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO]");
        comprueba(lineas_con(c.log, "[CONFIG] comp=sniffer campo=etcd.") == 8, "2 los 8 campos de etcd, leídos");
    }

    // 3 tres campos mal (los del C2 de config_resumen_vm.sh)
    {
        auto j = base;
        j["kernel_space"]["ddos_victim_ewma_k_in"] = 500;
        j["flow_table"].erase("idle_timeout_s");
        j["monitoring"]["stats_interval_seconds"] = "30";
        const auto c = correr(escribir(dir / "mal.json", j.dump(2)));
        comprueba(c.r.leido && c.r.defectos == 3 && c.r.avisos == 0, "3 defectos=3 avisos=0",
                  std::to_string(c.r.defectos) + "/" + std::to_string(c.r.avisos));
        comprueba(c.rc == 1, "3 sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-CHECK] comp=sniffer fichero=" + (dir / "mal.json").string() +
                                        " resultado=con_defectos defectos=3 avisos=0 etcd_fatales=0 ") == 1,
                  "3 la línea lo dice");
        comprueba(lineas_con(c.log, "[CONFIG-RESUMEN] comp=sniffer defectos=3 ") == 1, "3 y el resumen, una vez");
    }

    // 4 un fatal del bloque etcd
    {
        auto j = base;
        j["etcd"]["key_file"] = (dir / "no-existe.key").string();
        const auto c = correr(escribir(dir / "etcd.json", j.dump(2)));
        comprueba(c.r.leido && c.r.defectos == 0 && c.r.avisos == 1 && c.r.etcd_fatales == 1, "4 avisos=1 etcd_fatales=1",
                  std::to_string(c.r.defectos) + "/" + std::to_string(c.r.avisos) + "/" + std::to_string(c.r.etcd_fatales));
        comprueba(c.rc == 1, "4 sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=sniffer campo=etcd.key_file ") == 1, "4 el aviso nombra el campo");
    }

    // 5 un campo retirado: avisa y se despliega igual
    {
        auto j = base;
        j["auto_tuner"] = nlohmann::json::object();
        const auto c = correr(escribir(dir / "obsoleto.json", j.dump(2)));
        comprueba(c.rc == 0 && c.r.defectos == 0 && c.r.avisos == 0, "5 sale con 0", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-OBSOLETO] comp=sniffer campo=auto_tuner ") == 1, "5 un [CONFIG-OBSOLETO]");
    }

    // 6 ilegibles
    {
        const auto c = correr((dir / "no-existe.json").string());
        comprueba(!c.r.leido && c.rc == 1, "6 no existe: ilegible y sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-ERROR] comp=sniffer campo=fichero ") == 1 &&
                      hay(c.log, " motivo=no_existe ") && hay(c.log, " resultado=ilegible id=CFG_CHECK_ILEGIBLE "),
                  "6 no existe: [CONFIG-ERROR] motivo=no_existe y resultado=ilegible");
        const auto c2 = correr(escribir(dir / "roto.json", "{ \"node_id\": "));
        comprueba(!c2.r.leido && c2.rc == 1, "6 no es JSON: ilegible y sale con 1", std::to_string(c2.rc));
        comprueba(lineas_con(c2.log, "[CONFIG-ERROR] comp=sniffer campo=fichero ") == 1 && hay(c2.log, " motivo=no_json "),
                  "6 no es JSON: [CONFIG-ERROR] motivo=no_json");
    }

    // 7 [JSON-ESTRICTO-D369] lo que jsoncpp acepta sin decir nada
    {
        const std::string bueno = base.dump();
        const auto c = correr(escribir(dir / "estricto.json", "{\"config_avisos\": {\"repetir_segundos\": 77}, " + bueno.substr(1) + " {}"));
        comprueba(c.r.leido && c.rc == 1 && c.r.defectos == 0 && c.r.avisos == 2, "7 se lee, avisos=2 y sale con 1",
                  std::to_string(c.rc) + " " + std::to_string(c.r.defectos) + "/" + std::to_string(c.r.avisos));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=sniffer campo=config_avisos ") == 1 && hay(c.log, "id=CFG_JSON_REPETIDA") &&
                      lineas_con(c.log, "[CONFIG-AVISO] comp=sniffer campo=fichero ") == 1 && hay(c.log, "id=CFG_JSON_NO_ESTRICTO"),
                  "7 y dice las dos cosas");
        comprueba(!hay(c.log, "campo=config_avisos.repetir_segundos valor=77 "), "7 vale la última");
    }

    fs::remove_all(dir);
    std::cout << "test_config_check: " << (g_casos - g_fallos) << "/" << g_casos << " casos PASAN\n";
    return g_fallos == 0 ? 0 : 1;
}
