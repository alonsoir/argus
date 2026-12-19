// firewall-acl-agent/tests/unit/test_config_campos.cpp — [CONFIG-CAMPOS-D361] los 26 campos del firewall.json que se
// leían en silencio (get_optional, DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001) pasan a la regla común: valor del JSON con
// [CONFIG], o defecto con [CONFIG-DEFAULT] y su motivo, y el agente carga igual. El cargador de verdad. Predicciones
// escritas antes de compilar:
//   1 con el firewall.json del repo, los 26 salen con [CONFIG] origen=json y su valor (sin comillas; el vacío, ""); ningún
//     defecto;
//   2 sin sus secciones (y sin los tres campos de ipsets.blacklist), los 26 salen con motivo=ausente y los valores
//     aplicados son los mismos que con el JSON (el defecto es el valor del JSON, regla DAY308);
//   3 13 valores que no valen (tipo, formato, rango y la regla max_reconnect >= reconnect): cada uno, su defecto y su
//     motivo; zmq.endpoint vacío ya no impide arrancar (antes, validate_config lo rechazaba);
//   4 los bordes de los rangos valen (linger 0, max_penalty_after_strikes 0, timeout 0, min_confidence 1.0,
//     max_reconnect igual a reconnect).
// Sin root ni kernel: solo lee un fichero temporal. FIREWALL_JSON lo da CMake.
#include "firewall/config_loader.hpp"

#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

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
    char dir[] = "/tmp/test_config_campos_XXXXXX";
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

const std::vector<std::string> kCampos = {
    "operation.dry_run",
    "zmq.endpoint", "zmq.topic", "zmq.recv_timeout_ms", "zmq.linger_ms", "zmq.reconnect_interval_ms",
    "zmq.max_reconnect_interval_ms", "zmq.enable_reconnect", "zmq.high_water_mark",
    "ipsets.blacklist.hash_size", "ipsets.blacklist.max_elements", "ipsets.blacklist.timeout",
    "batch_processor.batch_size_threshold", "batch_processor.batch_time_threshold_ms", "batch_processor.max_pending_ips",
    "batch_processor.min_confidence",
    "recidivism.enabled", "recidivism.max_penalty_after_strikes", "recidivism.max_penalty_sec",
    "recidivism.quiet_period_reset_sec", "recidivism.max_tracked_ips", "recidivism.overflow_log_path",
    "logging.file", "transport.compression.enabled", "transport.encryption.enabled", "csv_batch_logger.output_dir",
};
const std::string kCfg = "[CONFIG] comp=firewall-acl-agent campo=";
const std::string kDef = "[CONFIG-DEFAULT] comp=firewall-acl-agent campo=";

// El valor que el registro dice para el campo (valor=... hasta " origen="), o "" si no lo dice.
std::string dicho(const std::string& log, const std::string& prefijo, const std::string& campo) {
    const std::string t = prefijo + campo + " valor=";
    const auto p = log.find(t);
    if (p == std::string::npos) return "";
    const auto i = p + t.size();
    return log.substr(i, log.find(" origen=", i) - i);
}

bool iguales(const FirewallAgentConfig& a, const FirewallAgentConfig& b) {
    const auto &ia = a.ipsets.at("blacklist"), &ib = b.ipsets.at("blacklist");
    const auto &ra = a.recidivism, &rb = b.recidivism;
    const auto &za = a.zmq, &zb = b.zmq;
    const auto &pa = a.batch_processor, &pb = b.batch_processor;
    return a.operation.dry_run == b.operation.dry_run && za.endpoint == zb.endpoint && za.topic == zb.topic &&
           za.recv_timeout_ms == zb.recv_timeout_ms && za.linger_ms == zb.linger_ms &&
           za.reconnect_interval_ms == zb.reconnect_interval_ms && za.max_reconnect_interval_ms == zb.max_reconnect_interval_ms &&
           za.enable_reconnect == zb.enable_reconnect && za.high_water_mark == zb.high_water_mark &&
           ia.hash_size == ib.hash_size && ia.max_elements == ib.max_elements && ia.timeout == ib.timeout &&
           pa.batch_size_threshold == pb.batch_size_threshold && pa.batch_time_threshold_ms == pb.batch_time_threshold_ms &&
           pa.max_pending_ips == pb.max_pending_ips && pa.min_confidence == pb.min_confidence &&
           ra.enabled == rb.enabled && ra.max_penalty_after_strikes == rb.max_penalty_after_strikes &&
           ra.max_penalty_sec == rb.max_penalty_sec && ra.quiet_period_reset_sec == rb.quiet_period_reset_sec &&
           ra.max_tracked_ips == rb.max_tracked_ips && ra.overflow_log_path == rb.overflow_log_path &&
           a.logging.file == b.logging.file && a.transport.compression.enabled == b.transport.compression.enabled &&
           a.transport.encryption.enabled == b.transport.encryption.enabled &&
           a.csv_batch_logger.output_dir == b.csv_batch_logger.output_dir;
}
}  // namespace

int main() {
    comprueba(kCampos.size() == 26, "0 son 26 campos");

    // 1 el JSON del repo
    const auto repo = cargar([](Json::Value&) {});
    comprueba(repo.ok, "1 el firewall.json del repo carga", repo.excepcion);
    for (const auto& c : kCampos) {
        comprueba(cuenta(repo.log, kCfg + c + " ") == 1 && cuenta(repo.log, kDef + c + " ") == 0, "1 " + c + ": [CONFIG], una vez");
    }
    comprueba(dicho(repo.log, kCfg, "zmq.endpoint") == "tcp://localhost:5572" && dicho(repo.log, kCfg, "zmq.topic") == "\"\"" &&
                  dicho(repo.log, kCfg, "zmq.high_water_mark") == "1000" && dicho(repo.log, kCfg, "batch_processor.min_confidence") == "0.5" &&
                  dicho(repo.log, kCfg, "recidivism.max_penalty_sec") == "2073600" && dicho(repo.log, kCfg, "operation.dry_run") == "true",
              "1 los valores, tal como están en el JSON", dicho(repo.log, kCfg, "zmq.endpoint"));
    comprueba(cuenta(repo.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent ") == 0, "1 ningún defecto");

    // 2 sin nada: los defectos son los valores del JSON
    const auto sin = cargar([](Json::Value& r) {
        for (const char* k : {"operation", "zmq", "batch_processor", "recidivism", "logging", "transport", "csv_batch_logger"})
            r.removeMember(k);
        for (const char* k : {"hash_size", "max_elements", "timeout"}) r["ipsets"]["blacklist"].removeMember(k);
    });
    comprueba(sin.ok, "2 sin las secciones, carga", sin.excepcion);
    for (const auto& c : kCampos) {
        comprueba(tiene(sin.log, kDef + c + " ") && tiene(sin.log.substr(sin.log.find(kDef + c + " ")), " motivo=ausente "),
                  "2 " + c + ": defecto por ausente");
    }
    comprueba(sin.ok && iguales(repo.c, sin.c), "2 los valores aplicados, los mismos que con el JSON (regla DAY308)");

    // 3 valores que no valen
    const auto mal = cargar([](Json::Value& r) {
        r["operation"]["dry_run"] = "false";                // tipo: queda true, lo seguro
        r["zmq"]["endpoint"] = "";                         // formato (antes, validate_config no dejaba arrancar)
        r["zmq"]["topic"] = "a\nb";                        // formato
        r["zmq"]["linger_ms"] = -1;                        // rango
        r["zmq"]["reconnect_interval_ms"] = 5000;
        r["zmq"]["max_reconnect_interval_ms"] = 4999;      // rango: menos que reconnect_interval_ms
        r["zmq"]["high_water_mark"] = 1000001;             // rango
        r["ipsets"]["blacklist"]["timeout"] = 2147484;     // rango: más que el techo de ipset
        r["batch_processor"]["min_confidence"] = 1.5;      // rango
        r["recidivism"]["max_penalty_sec"] = "2073600";    // tipo
        r["recidivism"]["overflow_log_path"] = "logs/x";   // formato: relativa
        r["logging"]["file"] = "/a/../b.log";              // formato: con ..
        r["transport"]["encryption"]["enabled"] = 1;       // tipo: queda true
    });
    comprueba(mal.ok, "3 con 13 valores que no valen, carga", mal.excepcion);
    const auto& m = mal.c;
    comprueba(m.operation.dry_run && m.zmq.endpoint == "tcp://localhost:5572" && m.zmq.topic.empty() && m.zmq.linger_ms == 1000 &&
                  m.zmq.reconnect_interval_ms == 5000 && m.zmq.max_reconnect_interval_ms == 30000 && m.zmq.high_water_mark == 1000 &&
                  m.ipsets.at("blacklist").timeout == 3600 && m.batch_processor.min_confidence == 0.5f &&
                  m.recidivism.max_penalty_sec == 2073600 && m.recidivism.overflow_log_path == repo.c.recidivism.overflow_log_path &&
                  m.logging.file == repo.c.logging.file && m.transport.encryption.enabled,
              "3 cada uno, su defecto");
    comprueba(cuenta(mal.log, " origen=defecto motivo=tipo ") == 3 && cuenta(mal.log, " origen=defecto motivo=formato ") == 4 &&
                  cuenta(mal.log, " origen=defecto motivo=rango ") == 5,
              "3 motivos: 3 tipo, 4 formato, 5 rango",
              std::to_string(cuenta(mal.log, " origen=defecto motivo=tipo ")) + " " +
                  std::to_string(cuenta(mal.log, " origen=defecto motivo=formato ")) + " " +
                  std::to_string(cuenta(mal.log, " origen=defecto motivo=rango ")));
    comprueba(cuenta(mal.log, kCfg + "zmq.reconnect_interval_ms valor=5000 ") == 1, "3 reconnect_interval_ms, del JSON");
    comprueba(tiene(mal.log, kDef + "zmq.max_reconnect_interval_ms valor=30000 origen=defecto motivo=rango ") &&
                  tiene(mal.log, "entero en [5000, 600000]"),
              "3 max_reconnect_interval_ms: el rango empieza en reconnect_interval_ms");
    comprueba(cuenta(mal.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent ") == 12, "3 12 defectos (13 valores, uno es del JSON)",
              std::to_string(cuenta(mal.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent ")));

    // 4 los bordes valen
    const auto bordes = cargar([](Json::Value& r) {
        r["zmq"]["linger_ms"] = 0;
        r["zmq"]["max_reconnect_interval_ms"] = 1000;  // igual que reconnect_interval_ms
        r["recidivism"]["max_penalty_after_strikes"] = 0;
        r["ipsets"]["blacklist"]["timeout"] = 0;
        r["batch_processor"]["min_confidence"] = 1.0;
    });
    comprueba(bordes.ok && bordes.c.zmq.linger_ms == 0 && bordes.c.zmq.max_reconnect_interval_ms == 1000 &&
                  bordes.c.recidivism.max_penalty_after_strikes == 0 && bordes.c.ipsets.at("blacklist").timeout == 0 &&
                  bordes.c.batch_processor.min_confidence == 1.0f &&
                  cuenta(bordes.log, "[CONFIG-DEFAULT] comp=firewall-acl-agent ") == 0,
              "4 los bordes de los rangos valen, sin defectos");

    std::cout << "[test_config_campos] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
