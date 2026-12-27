// ml-detector/tests/unit/test_config_check.cpp — [CONFIG-CHECK-D363] ml-detector --check-config: el cargador de verdad
// (src/config_loader.cpp), el lector del bloque etcd de verdad y la línea [CONFIG-CHECK] (common/include/argus/
// config_check.hpp). Sin root y sin arrancar nada: los PEM del bloque etcd son temporales propios (el lector solo mira que
// se puedan leer). El binario entero se prueba en la VM (scripts/testing/config_resumen_vm.sh, C7-C11). Predicciones
// escritas antes de compilar:
//   1 el JSON del repo, fuera de /etc/ml-defender/ y con PEM legibles: leído, 0 defectos, 0 avisos, 0 fatales, sale con
//     0, una sola línea [CONFIG-CHECK] resultado=ok y ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO];
//   2 con los tres campos mal del C2 de la VM: defectos=3, sale con 1, resultado=con_defectos;
//   3 con etcd.key_file ilegible: avisos=1, etcd_fatales=1, sale con 1;
//   4 sin ninguna cabeza (modo solo captura, decisión de Alonso DAY363): sale con 0, una línea [CONFIG] campo=ml
//     id=CFG_SOLO_CAPTURA y las 5 cabezas con CFG_NO_CONFIGURADO; con ddos_v2 apagada, lo mismo;
//   5 con un campo retirado (ml.level1.features_count): un [CONFIG-OBSOLETO] y sale con 0;
//   6 un fichero que no existe y otro que no es JSON: ilegible, sale con 1, y una línea [CONFIG-ERROR] campo=fichero con
//     motivo=no_existe / no_json (antes de DAY363 el cargador lanzaba sin escribir ninguna línea);
//   7 [JSON-ESTRICTO-D369] una clave repetida y texto detrás: se lee (vale la última), avisos=2 y sale con 1.
#include "comprobar_config.hpp"

#include <nlohmann/json.hpp>

#include <unistd.h>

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
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (auto p = s.find(t); p != std::string::npos; p = s.find(t, p + t.size())) ++n;
    return n;
}
bool hay(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }

struct Corrida {
    int rc = -1;
    ::argus::config_check::Resultado r;
    std::string log;
};
// El cargador escribe en std::cerr (y algo en std::cout): todo, al mismo sitio que la línea final, como en main.
Corrida correr(const std::string& ruta) {
    Corrida c;
    {
        std::ostringstream todo;
        auto* o = std::cout.rdbuf(todo.rdbuf());
        auto* e = std::cerr.rdbuf(todo.rdbuf());
        c.r = ml_detector::comprobar_config::comprobar(ruta, std::cerr);
        std::cout.rdbuf(o);
        std::cerr.rdbuf(e);
    }
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    c.rc = ml_detector::comprobar_config::ejecutar(ruta, std::cerr);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    c.log = todo.str();
    return c;
}

std::string escribir(const std::filesystem::path& p, const std::string& texto) {
    std::ofstream f(p);
    f << texto;
    return p.string();
}
std::string n3(const ::argus::config_check::Resultado& r) {
    return std::to_string(r.defectos) + "/" + std::to_string(r.avisos) + "/" + std::to_string(r.etcd_fatales);
}
}  // namespace

int main() {
    namespace fs = std::filesystem;
    char plantilla[] = "/tmp/test_ml_config_check_XXXXXX";
    const char* d = mkdtemp(plantilla);
    if (d == nullptr) {
        std::cerr << "FALLA: mkdtemp\n";
        return 1;
    }
    const fs::path dir(d);
    for (const char* pem : {"ca.crt", "ml.crt", "ml.key"}) escribir(dir / pem, "-----BEGIN PRUEBA-----\n");

    nlohmann::json base;
    {
        std::ifstream f(ARGUS_ML_JSON);
        base = nlohmann::json::parse(f);
    }
    base["etcd"]["ca_file"] = (dir / "ca.crt").string();
    base["etcd"]["cert_file"] = (dir / "ml.crt").string();
    base["etcd"]["key_file"] = (dir / "ml.key").string();
    const std::string pre = "[CONFIG-CHECK] comp=ml-detector fichero=";

    // 1 el JSON del repo
    {
        const auto ruta = escribir(dir / "bien.json", base.dump(2));
        const auto c = correr(ruta);
        comprueba(c.r.leido && c.r.defectos == 0 && c.r.avisos == 0 && c.r.etcd_fatales == 0, "1 repo: 0/0/0", n3(c.r));
        comprueba(c.rc == 0, "1 repo: sale con 0", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-CHECK] ") == 1, "1 una línea [CONFIG-CHECK]");
        comprueba(lineas_con(c.log, pre + ruta + " resultado=ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK ") == 1,
                  "1 resultado=ok con su ruta", c.log);
        comprueba(lineas_con(c.log, "[CONFIG-DEFAULT] ") + lineas_con(c.log, "[CONFIG-AVISO] ") == 0,
                  "1 ningún [CONFIG-DEFAULT] ni [CONFIG-AVISO]");
        comprueba(lineas_con(c.log, "[CONFIG] comp=ml-detector campo=etcd.") == 8, "1 los 8 campos de etcd, leídos");
    }

    // 2 tres campos mal (los del C2 de config_resumen_vm.sh)
    {
        auto j = base;
        j["ml"]["ddos_v2"].erase("k_ratio");
        j["bronze_key"]["check_interval_seconds"] = 5;
        j["monitoring"]["heads_log_interval_seconds"] = "60";
        const auto ruta = escribir(dir / "mal.json", j.dump(2));
        const auto c = correr(ruta);
        comprueba(c.r.leido && c.r.defectos == 3 && c.r.avisos == 0, "2 defectos=3 avisos=0", n3(c.r));
        comprueba(c.rc == 1, "2 sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, pre + ruta + " resultado=con_defectos defectos=3 avisos=0 etcd_fatales=0 ") == 1,
                  "2 la línea lo dice", c.log);
        comprueba(lineas_con(c.log, "[CONFIG-RESUMEN] comp=ml-detector defectos=3 ") == 1, "2 y el resumen, una vez");
    }

    // 3 un fatal del bloque etcd
    {
        auto j = base;
        j["etcd"]["key_file"] = (dir / "no-existe.key").string();
        const auto c = correr(escribir(dir / "etcd.json", j.dump(2)));
        comprueba(c.r.leido && c.r.defectos == 0 && c.r.avisos == 1 && c.r.etcd_fatales == 1, "3 avisos=1 etcd_fatales=1",
                  n3(c.r));
        comprueba(c.rc == 1, "3 sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=ml-detector campo=etcd.key_file ") == 1, "3 el aviso nombra el campo");
    }

    // 4 modo solo captura: sin ninguna cabeza, y con la única activa apagada
    {
        auto j = base;
        for (const char* k : {"ddos_v2", "level1", "level2", "level3"}) j["ml"].erase(k);
        const auto c = correr(escribir(dir / "sin_cabezas.json", j.dump(2)));
        comprueba(c.rc == 0 && c.r.defectos == 0 && c.r.avisos == 0, "4 sin cabezas: sale con 0", std::to_string(c.rc) + " " + n3(c.r));
        comprueba(lineas_con(c.log, "[CONFIG] comp=ml-detector campo=ml valor=ninguna_cabeza origen=json id=CFG_SOLO_CAPTURA ") == 1,
                  "4 sin cabezas: una línea CFG_SOLO_CAPTURA", c.log);
        comprueba(cuenta(c.log, "CFG_NO_CONFIGURADO") == 5, "4 sin cabezas: las 5, no configuradas");
        comprueba(!hay(c.log, "motivo=sin_cabezas"), "4 ya no hay aviso motivo=sin_cabezas");
        auto k = base;
        k["ml"]["ddos_v2"]["enabled"] = false;
        const auto s = correr(escribir(dir / "apagadas.json", k.dump(2)));
        comprueba(s.rc == 0 && lineas_con(s.log, "[CONFIG] comp=ml-detector campo=ml valor=ninguna_cabeza ") == 1,
                  "4 todas apagadas: lo mismo", s.log);
    }

    // 5 un campo retirado: avisa y se despliega igual
    {
        auto j = base;
        j["ml"]["level1"]["features_count"] = 23;
        const auto c = correr(escribir(dir / "obsoleto.json", j.dump(2)));
        comprueba(c.rc == 0 && c.r.defectos == 0 && c.r.avisos == 0, "5 sale con 0", std::to_string(c.rc) + " " + n3(c.r));
        comprueba(lineas_con(c.log, "[CONFIG-OBSOLETO] comp=ml-detector campo=ml.level1.features_count ") == 1,
                  "5 un [CONFIG-OBSOLETO]", c.log);
    }

    // 6 ilegibles
    {
        const auto c = correr((dir / "no-existe.json").string());
        comprueba(!c.r.leido && c.rc == 1, "6 no existe: ilegible y sale con 1", std::to_string(c.rc));
        comprueba(lineas_con(c.log, "[CONFIG-ERROR] comp=ml-detector campo=fichero ") == 1 &&
                      hay(c.log, " motivo=no_existe ") && hay(c.log, " resultado=ilegible id=CFG_CHECK_ILEGIBLE "),
                  "6 no existe: [CONFIG-ERROR] motivo=no_existe y resultado=ilegible", c.log);
        const auto c2 = correr(escribir(dir / "roto.json", "{ \"logging\": "));
        comprueba(!c2.r.leido && c2.rc == 1, "6 no es JSON: ilegible y sale con 1", std::to_string(c2.rc));
        comprueba(lineas_con(c2.log, "[CONFIG-ERROR] comp=ml-detector campo=fichero ") == 1 && hay(c2.log, " motivo=no_json "),
                  "6 no es JSON: [CONFIG-ERROR] motivo=no_json", c2.log);
    }

    // 7 [JSON-ESTRICTO-D369] lo que el >> de nlohmann acepta sin decir nada
    {
        const std::string bueno = base.dump();
        const auto c = correr(escribir(dir / "estricto.json", "{\"config_avisos\": {\"repetir_segundos\": 77}, " + bueno.substr(1) + " {}"));
        comprueba(c.r.leido && c.rc == 1 && c.r.defectos == 0 && c.r.avisos == 2, "7 se lee, avisos=2 y sale con 1",
                  std::to_string(c.rc) + " " + n3(c.r));
        comprueba(lineas_con(c.log, "[CONFIG-AVISO] comp=ml-detector campo=config_avisos ") == 1 && hay(c.log, "id=CFG_JSON_REPETIDA") &&
                      lineas_con(c.log, "[CONFIG-AVISO] comp=ml-detector campo=fichero ") == 1 && hay(c.log, "id=CFG_JSON_NO_ESTRICTO"),
                  "7 y dice las dos cosas");
        comprueba(!hay(c.log, "campo=config_avisos.repetir_segundos valor=77 "), "7 vale la última");
    }

    fs::remove_all(dir);
    std::cout << "test_config_check: " << (g_casos - g_fallos) << "/" << g_casos << " casos PASAN\n";
    return g_fallos == 0 ? 0 : 1;
}
