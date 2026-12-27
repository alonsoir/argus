// firewall-acl-agent/tests/unit/test_config_check.cpp — [CONFIG-CHECK-D364] firewall-acl-agent --check-config: el cargador
// de verdad, el lector del bloque etcd de verdad y la línea [CONFIG-CHECK] (common/include/argus/config_check.hpp). Sin
// root y sin arrancar nada: los PEM y el isolate.json son temporales propios. El binario entero se prueba en la VM
// (scripts/testing/config_resumen_vm.sh, C7-C10 y C12). Predicciones escritas antes de compilar:
//   1 el JSON del repo con el isolate.json del repo, fuera de /etc/ml-defender/: 0/0/0, sale con 0, una sola línea
//     [CONFIG-CHECK] resultado=ok, ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO], los 8 campos de etcd y los 16 de isolate;
//   2 con los cuatro campos mal del C2 de la VM: defectos=3 avisos=1, sale con 1, resultado=con_defectos;
//   3 con etcd.key_file ilegible: avisos=1 etcd_fatales=1, sale con 1;
//   4 isolate.json cuenta: si no existe, avisos=1; con un campo mal, defectos=1; y fuera de /etc/ml-defender/ (el prefijo
//     del proceso, sin el del test), motivo=prefijo: en los tres sale con 1;
//   5 con un bloque retirado (alerting): un [CONFIG-OBSOLETO] y sale con 0;
//   6 ilegibles, con 1 y una línea [CONFIG-ERROR] campo=fichero: no existe, no es JSON, una lista y la ruta vacía;
//   7 una ruta relativa vale igual: sale con 0;
//   8 [JSON-ESTRICTO-D369] una clave repetida y texto detrás en firewall.json: se lee (vale la última), avisos=2 y sale
//     con 1; una repetida en isolate.json, avisos=1 y sale con 1.
#include "firewall/comprobar_config.hpp"

#include <json/json.h>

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
    for (std::string l; std::getline(in, l);) n += l.rfind(prefijo, 0) == 0 ? 1 : 0;
    return n;
}
bool hay(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

struct Corrida {
    int rc = -1;
    ::argus::config_check::Resultado r;
    std::string log;
};
Corrida correr(const std::string& ruta, const std::string& prefijo) {
    namespace cc = mldefender::firewall::comprobar_config;
    Corrida c;
    std::ostringstream uno, dos;
    auto* o = std::cout.rdbuf(uno.rdbuf());
    c.r = cc::comprobar(ruta, std::cout, prefijo);
    std::cout.rdbuf(dos.rdbuf());
    c.rc = cc::ejecutar(ruta, std::cout, prefijo);
    std::cout.rdbuf(o);
    c.log = dos.str();
    return c;
}
std::string n3(const Corrida& c) {
    return "rc=" + std::to_string(c.rc) + " " + std::to_string(c.r.defectos) + "/" + std::to_string(c.r.avisos) + "/" +
           std::to_string(c.r.etcd_fatales);
}
bool es(const Corrida& c, int rc, std::size_t d, std::size_t a, std::size_t f) {
    return c.r.leido && c.rc == rc && c.r.defectos == d && c.r.avisos == a && c.r.etcd_fatales == f;
}
Json::Value leer(const std::string& ruta) {
    Json::Value v;
    std::ifstream f(ruta);
    Json::CharReaderBuilder b;
    std::string err;
    comprueba(f.is_open() && Json::parseFromStream(b, f, &v, &err), "se lee " + ruta, err);
    return v;
}
template <typename T>
std::string escribir(const std::filesystem::path& p, const T& que) {
    std::ofstream f(p);
    f << que;
    return p.string();
}
}  // namespace

int main() {
    namespace fs = std::filesystem;
    char plantilla[] = "/tmp/test_fw_config_check_XXXXXX";
    if (mkdtemp(plantilla) == nullptr) {
        std::cerr << "FALLA: mkdtemp\n";
        return 1;
    }
    const fs::path dir(plantilla);
    const std::string pre = dir.string() + "/";
    for (const char* pem : {"ca.crt", "fw.crt", "fw.key"}) escribir(dir / pem, "-----BEGIN PRUEBA-----\n");
    const auto isolate = leer(ARGUS_ISOLATE_JSON);
    auto base = leer(FIREWALL_JSON);
    base["etcd"]["ca_file"] = pre + "ca.crt";
    base["etcd"]["cert_file"] = pre + "fw.crt";
    base["etcd"]["key_file"] = pre + "fw.key";
    base["irp"]["isolate_json"] = escribir(dir / "isolate.json", isolate);
    const std::string linea = "[CONFIG-CHECK] comp=firewall-acl-agent fichero=";
    const std::string error = "[CONFIG-ERROR] comp=firewall-acl-agent campo=fichero ";

    const auto bien = escribir(dir / "bien.json", base);
    {
        const auto c = correr(bien, pre);
        comprueba(es(c, 0, 0, 0, 0), "1 repo: sale con 0 y 0/0/0", n3(c));
        comprueba(lineas_con(c.log, "[CONFIG-CHECK] ") == 1, "1 una línea [CONFIG-CHECK]");
        comprueba(lineas_con(c.log, linea + bien + " resultado=ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK ") == 1,
                  "1 resultado=ok con su ruta", c.log);
        comprueba(lineas_con(c.log, "[CONFIG-DEFAULT] ") + lineas_con(c.log, "[CONFIG-AVISO] ") == 0,
                  "1 ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO]");
        comprueba(lineas_con(c.log, "[CONFIG] comp=firewall-acl-agent campo=etcd.") == 8, "1 los 8 campos de etcd");
        comprueba(lineas_con(c.log, "[CONFIG] comp=firewall-acl-agent campo=isolate.") == 16, "1 los 16 de isolate.json");
    }
    {
        auto j = base;
        j["ddos_shadow"]["m"] = 0;
        j["hmac_key"].removeMember("check_interval_seconds");
        j["protegidos"].removeMember("hospital_id");
        j["protegidos"]["aviso_sec"] = "300";
        const auto ruta = escribir(dir / "mal.json", j);
        const auto c = correr(ruta, pre);
        comprueba(es(c, 1, 3, 1, 0), "2 sale con 1, defectos=3 avisos=1", n3(c));
        comprueba(lineas_con(c.log, linea + ruta + " resultado=con_defectos defectos=3 avisos=1 etcd_fatales=0 id=CFG_CHECK_DEFECTOS ") == 1,
                  "2 la línea lo dice", c.log);
        comprueba(lineas_con(c.log, "[CONFIG-RESUMEN] comp=firewall-acl-agent defectos=3 avisos=1 ") == 1, "2 y el resumen, una vez");
    }
    {
        auto j = base;
        j["etcd"]["key_file"] = pre + "no-existe.key";
        const auto c = correr(escribir(dir / "etcd.json", j), pre);
        comprueba(es(c, 1, 0, 1, 1), "3 key_file ilegible: sale con 1, avisos=1 etcd_fatales=1", n3(c));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=etcd.key_file ") == 1, "3 el aviso nombra el campo");
    }
    {
        auto j = base;
        j["irp"]["isolate_json"] = pre + "sin-isolate.json";
        const auto c = correr(escribir(dir / "sin_isolate.json", j), pre);
        comprueba(es(c, 1, 0, 1, 0), "4 sin isolate.json: sale con 1, avisos=1", n3(c));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=isolate.fichero ") == 1, "4 y dice cuál falta");
        auto i = isolate;
        i["rollback_timeout_sec"] = 5;
        j["irp"]["isolate_json"] = escribir(dir / "isolate_mal.json", i);
        const auto m = correr(escribir(dir / "con_isolate_mal.json", j), pre);
        comprueba(es(m, 1, 1, 0, 0), "4 isolate.json con un campo mal: sale con 1, defectos=1", n3(m));
        comprueba(lineas_con(m.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=isolate.rollback_timeout_sec ") == 1, "4 y lo nombra");
        const auto p = correr(bien, mldefender::firewall::kPrefijoConfig);  // como el binario; los isolate.*, los de la máquina
        comprueba(p.rc == 1 && lineas_con(p.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=irp.isolate_json ") == 1 &&
                      hay(p.log, " motivo=prefijo "),
                  "4 isolate.json fuera de /etc/ml-defender/: no se despliega", n3(p));
    }
    {
        auto j = base;
        j["alerting"]["enabled"] = true;
        const auto c = correr(escribir(dir / "obsoleto.json", j), pre);
        comprueba(es(c, 0, 0, 0, 0), "5 un bloque retirado: sale con 0", n3(c));
        comprueba(lineas_con(c.log, "[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=alerting ") == 1, "5 un [CONFIG-OBSOLETO]");
    }
    {
        const auto ilegible = [&](const std::string& ruta, const std::string& motivo) {
            const auto c = correr(ruta, pre);
            comprueba(!c.r.leido && c.rc == 1 && lineas_con(c.log, error) == 1 && hay(c.log, " motivo=" + motivo + " ") &&
                          lineas_con(c.log, "[CONFIG-CHECK] ") == 1 && hay(c.log, " resultado=ilegible id=CFG_CHECK_ILEGIBLE "),
                      "6 ilegible, motivo=" + motivo, c.log);
        };
        ilegible(pre + "no-existe.json", "no_existe");
        ilegible(escribir(dir / "roto.json", "{ \"logging\": "), "no_json");
        ilegible(escribir(dir / "lista.json", "[]"), "no_json");
        ilegible("", "vacio");
    }
    {
        const auto antes = fs::current_path();
        fs::current_path(dir);
        const auto c = correr("bien.json", pre);
        fs::current_path(antes);
        comprueba(es(c, 0, 0, 0, 0), "7 una ruta relativa vale igual", n3(c));
    }

    // 8 [JSON-ESTRICTO-D369] lo que jsoncpp acepta sin decir nada, y la repetida en isolate.json (nlohmann)
    {
        const auto texto = [](const Json::Value& v) {
            Json::StreamWriterBuilder w;
            w["emitUTF8"] = true;
            return Json::writeString(w, v);
        };
        const auto c = correr(escribir(dir / "estricto.json", "{\"config_avisos\": {\"repetir_segundos\": 77}, " + texto(base).substr(1) + " {}"), pre);
        comprueba(es(c, 1, 0, 2, 0), "8 se lee, avisos=2 y sale con 1", n3(c));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=config_avisos ") == 1 && hay(c.log, "id=CFG_JSON_REPETIDA") &&
                      lineas_con(c.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=fichero ") == 1 && hay(c.log, "id=CFG_JSON_NO_ESTRICTO"),
                  "8 y dice las dos cosas", c.log);
        comprueba(!hay(c.log, "campo=config_avisos.repetir_segundos valor=77 "), "8 vale la última");
        auto j = base;
        j["irp"]["isolate_json"] = escribir(dir / "isolate_rep.json", "{\"auto_isolate\": true, " + texto(isolate).substr(1));
        const auto i = correr(escribir(dir / "con_isolate_rep.json", j), pre);
        comprueba(es(i, 1, 0, 1, 0) && lineas_con(i.log, "[CONFIG-AVISO] comp=firewall-acl-agent campo=isolate.auto_isolate ") == 1,
                  "8 repetida en isolate.json: avisos=1, y la nombra", n3(i));
    }

    fs::remove_all(dir);
    std::cout << "test_config_check: " << (g_casos - g_fallos) << "/" << g_casos << " casos PASAN\n";
    return g_fallos == 0 ? 0 : 1;
}
