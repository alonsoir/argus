// firewall-acl-agent/tests/unit/test_config_retirados.cpp — [CONFIG-RETIRADOS-D361] los campos del firewall.json que ningún
// código leía (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001). El cargador de verdad (ConfigLoader::load_from_file). Predicciones
// escritas antes de compilar:
//   1 la lista tiene 53 entradas (52 medidas DAY361 y el bloque "ipset" en singular), sin repetidas; el firewall.json del repo no trae ninguna: carga con 0 [CONFIG-OBSOLETO];
//   2 con todas devueltas al JSON (y un segundo ipset con family): carga igual, una línea [CONFIG-OBSOLETO] por cada una
//     (56: los 3 de ipsets.* salen una vez por ipset, en los dos), con el mensaje que pide borrarlo y abrir una PR; ningún defecto ni
//     aviso nuevo y los valores que sí se usan, los mismos;
//   3 el alias permanent_after_strikes ya no se lee: con él y sin max_penalty_after_strikes, se aplica 6 (el defecto) y
//     no su valor, y se dice obsoleto;
//   4 un bloque retirado de otro tipo (una cadena, una lista) también se dice;
//   5 el nombre del ipset que se crea de verdad (ipsets.blacklist.set_name) se valida: "x;y" no se aplica nunca. Antes de
//     DAY361 se validaba el bloque "ipset" en singular, que el JSON no trae, y "x;y" se aplicaba; desde la rama 4
//     ([CONFIG-ARRANQUE-D361]) carga con el nombre por defecto y lo dice, en vez de no cargar.
// Sin root ni kernel: solo lee un fichero temporal. FIREWALL_JSON lo da CMake.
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

// Carga el firewall.json del repo tras pasar por 'cambiar'. Todo lo que escribe (cout y cerr) queda en 'log'.
Carga cargar(const std::function<void(Json::Value&)>& cambiar) {
    Json::Value raiz;
    {
        std::ifstream f(FIREWALL_JSON);
        Json::CharReaderBuilder b;
        std::string err;
        comprueba(f.is_open() && Json::parseFromStream(b, f, &raiz, &err), "se lee el firewall.json del repo", err);
    }
    cambiar(raiz);
    Carga r;
    char dir[] = "/tmp/test_config_retirados_XXXXXX";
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

// Pone en j la ruta "a.b.c" con el valor v (crea los objetos que falten).
void poner(Json::Value& j, const std::string& ruta, const Json::Value& v) {
    Json::Value* n = &j;
    size_t i = 0;
    for (size_t p; (p = ruta.find('.', i)) != std::string::npos; i = p + 1) n = &(*n)[ruta.substr(i, p - i)];
    (*n)[ruta.substr(i)] = v;
}

const std::string kObs = "[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=";
// Líneas [CONFIG-DEFAULT] y [CONFIG-AVISO] del firewall, sin las de isolate.json (las prueba test_irp_config_firewall)
int defectos_y_avisos(const std::string& log) {
    int n = 0;
    std::istringstream in(log);
    for (std::string l; std::getline(in, l);) {
        if ((l.rfind("[CONFIG-DEFAULT] comp=firewall-acl-agent ", 0) == 0 || l.rfind("[CONFIG-AVISO] comp=firewall-acl-agent ", 0) == 0) &&
            !tiene(l, " campo=isolate.")) {
            ++n;
        }
    }
    return n;
}
}  // namespace

int main() {
    const auto retirados = ConfigLoader::campos_retirados();
    comprueba(retirados.size() == 53, "1 la lista tiene 53 entradas", std::to_string(retirados.size()));
    comprueba(std::set<std::string>(retirados.begin(), retirados.end()).size() == retirados.size(), "1 sin repetidas");

    const auto repo = cargar([](Json::Value&) {});
    comprueba(repo.ok, "1 el firewall.json del repo carga", repo.excepcion);
    comprueba(cuenta(repo.log, kObs) == 0, "1 el firewall.json del repo no trae ningún campo retirado",
              std::to_string(cuenta(repo.log, kObs)));
    const int base = defectos_y_avisos(repo.log);
    comprueba(base == 0, "1 ningún defecto ni aviso con el JSON del repo", std::to_string(base));

    // 2 todas de vuelta; el comodín de ipsets, en blacklist y en un segundo ipset (con su tipo, para no añadir un defecto)
    const auto todos = cargar([&](Json::Value& r) {
        for (auto c : retirados) {
            const auto p = c.find('*');
            if (p != std::string::npos) c.replace(p, 1, "blacklist");
            poner(r, c, Json::Value(1));
        }
        r["ipsets"]["whitelist"] = r["ipsets"]["blacklist"];
        r["ipsets"]["whitelist"]["set_name"] = "ml_defender_whitelist_test";
    });
    comprueba(todos.ok, "2 con todos los retirados, carga", todos.excepcion);
    comprueba(cuenta(todos.log, kObs) == 56, "2 una línea [CONFIG-OBSOLETO] por cada uno (56)", std::to_string(cuenta(todos.log, kObs)));
    for (auto c : retirados) {
        const auto p = c.find('*');
        if (p != std::string::npos) {
            auto w = c;
            c.replace(p, 1, "blacklist");
            w.replace(p, 1, "whitelist");
            comprueba(cuenta(todos.log, kObs + w + " ") == 1, "2 " + w + ", una vez");
        }
        comprueba(cuenta(todos.log, kObs + c + " ") == 1, "2 " + c + ", una vez");
    }
    comprueba(cuenta(todos.log, "abre una PR para que desaparezca también de la plantilla") == 56, "2 cada una pide la PR");
    comprueba(defectos_y_avisos(todos.log) == base, "2 ningún defecto ni aviso nuevo",
              std::to_string(defectos_y_avisos(todos.log)));
    const auto &a = repo.c, &b = todos.c;
    comprueba(a.operation.dry_run == b.operation.dry_run && a.zmq.endpoint == b.zmq.endpoint &&
                  a.zmq.high_water_mark == b.zmq.high_water_mark && a.iptables.chain_name == b.iptables.chain_name &&
                  a.batch_processor.min_confidence == b.batch_processor.min_confidence &&
                  a.batch_processor.batch_size_threshold == b.batch_processor.batch_size_threshold &&
                  a.logging.level == b.logging.level && a.logging.file == b.logging.file &&
                  a.csv_batch_logger.output_dir == b.csv_batch_logger.output_dir &&
                  a.transport.compression.enabled == b.transport.compression.enabled &&
                  a.transport.encryption.enabled == b.transport.encryption.enabled &&
                  a.recidivism.max_penalty_after_strikes == b.recidivism.max_penalty_after_strikes &&
                  a.ipsets.at("blacklist").timeout == b.ipsets.at("blacklist").timeout,
              "2 los valores que sí se usan, los mismos");

    // 3 el alias
    const auto alias = cargar([](Json::Value& r) {
        r["recidivism"].removeMember("max_penalty_after_strikes");
        r["recidivism"]["permanent_after_strikes"] = 2;
    });
    comprueba(alias.ok && alias.c.recidivism.max_penalty_after_strikes == 6,
              "3 permanent_after_strikes no se lee: 6 y no 2", std::to_string(alias.c.recidivism.max_penalty_after_strikes));
    comprueba(cuenta(alias.log, kObs + "recidivism.permanent_after_strikes ") == 1, "3 y se dice obsoleto");

    // 4 bloques retirados de otro tipo
    const auto raros = cargar([](Json::Value& r) {
        r["validation"] = "x";
        r["alerting"] = Json::Value(Json::arrayValue);
        r["logging"]["_new_day23"] = 0;
    });
    comprueba(raros.ok && cuenta(raros.log, kObs) == 3 && cuenta(raros.log, kObs + "validation ") == 1 &&
                  cuenta(raros.log, kObs + "alerting ") == 1 && cuenta(raros.log, kObs + "logging._new_day23 ") == 1,
              "4 un bloque retirado de otro tipo también se dice", std::to_string(cuenta(raros.log, kObs)));

    // 5 el bloque de verdad
    const auto nombre = cargar([](Json::Value& r) { r["ipsets"]["blacklist"]["set_name"] = "x;y"; });
    comprueba(nombre.ok && nombre.c.ipsets.at("blacklist").set_name == "ml_defender_blacklist_test" &&
                  tiene(nombre.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=ipsets.blacklist.set_name valor=ml_defender_blacklist_test "
                                    "origen=defecto motivo=formato "),
              "5 ipsets.blacklist.set_name con x;y: no se aplica; el defecto, dicho", nombre.ok ? nombre.c.ipsets.at("blacklist").set_name : nombre.excepcion);

    std::cout << "[test_config_retirados] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
