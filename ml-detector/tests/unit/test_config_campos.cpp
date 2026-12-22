// ml-detector/tests/unit/test_config_campos.cpp — [CONFIG-RETIRADOS-D360] los campos que eran obligatorios
// (get_required: si faltaban, el ml-detector no arrancaba) siguen ahora la regla común (decisión de Alonso DAY360): el
// valor del JSON si vale, dicho con [CONFIG] origen=json; si falta o no vale, el defecto del código (el mismo valor que
// trae el JSON de referencia), dicho con [CONFIG-DEFAULT] y su motivo, y el proceso arranca igual. Con el cargador de
// verdad (src/config_loader.cpp). Predicciones escritas antes de compilar:
//   1 el JSON del repo: cada campo de la tabla sale una vez con [CONFIG] origen=json y su valor; 0 defectos;
//   2 por cada campo, quitarlo: carga, una línea [CONFIG-DEFAULT] motivo=ausente con el defecto, que es igual al valor
//     del repo, y un defecto más en el resumen;
//   3 por cada campo, un valor de otro tipo: motivo=tipo; uno fuera de rango o de formato: motivo=rango o formato;
//   4 un JSON vacío ({}): carga, todos los campos de la tabla con su defecto, y ninguna cabeza configurada;
//   5 logging.level sin distinguir mayúsculas ("INFO", "Debug" valen y el programa lo usa en minúsculas); un modo
//     "Connect" no vale (antes cualquier cosa distinta de "connect" hacía bind sin avisar).
#include "config_loader.hpp"

#include <cstdio>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {
int g_casos = 0;
int g_fallos = 0;
void comprueba(bool ok, const std::string& que, const std::string& detalle = "") {
    ++g_casos;
    if (!ok) {
        ++g_fallos;
        std::cerr << "FALLA: " << que << (detalle.empty() ? "" : "\n  " + detalle) << "\n";
    }
}
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (auto p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}
using nlohmann::json;

struct Carga {
    bool ok = false;
    std::string log;
    std::string error;
    size_t defectos = 0, avisos = 0;
    ml_detector::DetectorConfig c;
};
Carga cargar(const json& j, const std::string& nombre) {
    const auto ruta = std::filesystem::temp_directory_path() / ("test_config_campos_" + nombre + ".json");
    std::ofstream(ruta) << j.dump(2);
    Carga r;
    std::ostringstream captura;
    auto* antes = std::cerr.rdbuf(captura.rdbuf());
    try {
        ml_detector::ConfigLoader l(ruta.string());
        r.c = l.load();
        r.defectos = l.registro().defectos();
        r.avisos = l.registro().avisos();
        r.ok = true;
    } catch (const std::exception& e) {
        r.error = e.what();
    }
    std::cerr.rdbuf(antes);
    r.log = captura.str();
    std::filesystem::remove(ruta);
    return r;
}
std::string linea_de(const std::string& log, const std::string& campo) {
    const auto p = log.find(" campo=" + campo + " ");
    if (p == std::string::npos) return "";
    const auto i = log.rfind('\n', p);
    const auto f = log.find('\n', p);
    return log.substr(i == std::string::npos ? 0 : i + 1, f == std::string::npos ? std::string::npos : f - i - 1);
}
json::json_pointer puntero(const std::string& ruta) {
    std::string p = "/" + ruta;
    for (auto& ch : p) if (ch == '.') ch = '/';
    return json::json_pointer(p);
}

// ruta, valor en el log (= defecto), un valor de otro tipo, uno fuera de rango o de formato y su motivo
struct Fila {
    const char* ruta;
    const char* valor;
    json otro_tipo;
    json fuera;
    const char* motivo_fuera;
};
const std::vector<Fila>& tabla() {
    static const std::vector<Fila> t = {
        {"network.input_socket.endpoint", "tcp://127.0.0.1:5571", 5571, "tcp://127.0.0.1", "formato"},
        {"network.input_socket.mode", "connect", true, "Connect", "formato"},
        {"network.input_socket.high_water_mark", "1000", "1000", 0, "rango"},
        {"network.output_socket.endpoint", "tcp://0.0.0.0:5572", json::array(), "tcp://0.0.0.0:70000", "formato"},
        {"network.output_socket.mode", "bind", nullptr, "listen", "formato"},
        {"network.output_socket.high_water_mark", "1000", 1000.5, 1000001, "rango"},
        {"zmq.connection_settings.linger_ms", "100", "100", -1, "rango"},
        {"monitoring.stats_interval_seconds", "60", 60.0, 5, "rango"},
        {"monitoring.alerts.max_memory_usage_mb", "1024", "1024", 63, "rango"},
        {"logging.level", "INFO", 1, "verbose", "formato"},
        {"logging.file", "/vagrant/logs/lab/detector.log", json::object(), "", "formato"},
        {"correlation_writer.base_dir", "/vagrant/logs/correlation", 3, "a\tb", "formato"},
        {"correlation_writer.rotation_seconds", "30", "30", 3601, "rango"},
        {"scoring.divergence_warn_threshold", "0.3", "0,3", 1.01, "rango"},
        {"scoring.malicious_threshold", "0.7", "0.7", -0.5, "rango"},
        {"ddos_dataset_writer.enabled", "false", 0, nullptr, ""},
        {"ddos_dataset_writer.base_dir", "/vagrant/logs/lab/ddos_dataset", false, "", "formato"},
    };
    return t;
}
}  // namespace

int main() {
    std::ifstream f(ARGUS_ML_JSON);
    const json repo = json::parse(f);

    // 1
    const auto a = cargar(repo, "repo");
    comprueba(a.ok, "1 el JSON del repo carga", a.error);
    comprueba(a.defectos == 0, "1 ningún defecto", std::to_string(a.defectos));
    for (const auto& r : tabla()) {
        const std::string esperado = std::string("[CONFIG] comp=ml-detector campo=") + r.ruta + " valor=" + r.valor +
                                     " origen=json ";
        comprueba(cuenta(a.log, std::string(" campo=") + r.ruta + " ") == 1 && linea_de(a.log, r.ruta).rfind(esperado, 0) == 0,
                  std::string("1 ") + r.ruta, linea_de(a.log, r.ruta));
    }

    for (const auto& r : tabla()) {
        // 2
        {
            json j = repo;
            const auto p = puntero(r.ruta);
            j[p.parent_pointer()].erase(p.back());
            const auto b = cargar(j, "sin");
            const auto l = linea_de(b.log, r.ruta);
            std::string esperado = std::string("[CONFIG-DEFAULT] comp=ml-detector campo=") + r.ruta + " valor=" +
                                   (std::string(r.ruta) == "logging.level" ? "info" : r.valor) +
                                   " origen=defecto motivo=ausente ";
            comprueba(b.ok && l.rfind(esperado, 0) == 0 && b.defectos == a.defectos + 1,
                      std::string("2 sin ") + r.ruta + ": defecto y arranca", b.error + l);
        }
        // 3
        for (const auto& [valor, motivo] : {std::pair<json, std::string>{r.otro_tipo, "tipo"}, {r.fuera, r.motivo_fuera}}) {
            if (motivo.empty()) continue;
            json j = repo;
            j[puntero(r.ruta)] = valor;
            const auto b = cargar(j, "mal");
            const auto l = linea_de(b.log, r.ruta);
            comprueba(b.ok && l.rfind("[CONFIG-DEFAULT] ", 0) == 0 && tiene(l, " motivo=" + motivo + " "),
                      std::string("3 ") + r.ruta + " = " + valor.dump() + ": motivo " + motivo, b.error + l);
        }
    }

    // 4
    {
        const auto b = cargar(json::object(), "vacio");
        comprueba(b.ok, "4 un JSON vacío carga", b.error);
        for (const auto& r : tabla()) {
            comprueba(linea_de(b.log, r.ruta).rfind("[CONFIG-DEFAULT] ", 0) == 0, std::string("4 defecto: ") + r.ruta);
        }
        comprueba(b.c.network.input_socket.endpoint == "tcp://127.0.0.1:5571" && b.c.network.input_socket.mode == "connect" &&
                      b.c.network.output_socket.endpoint == "tcp://0.0.0.0:5572" && b.c.network.output_socket.mode == "bind" &&
                      b.c.network.input_socket.high_water_mark == 1000 && b.c.zmq.connection_settings.linger_ms == 100 &&
                      b.c.logging.level == "info" && b.c.scoring.malicious_threshold == 0.7f &&
                      !b.c.ddos_dataset_writer.enabled,
                  "4 los defectos son la combinación del lab");
        comprueba(cuenta(b.log, "CFG_NO_CONFIGURADO") == 5 && tiene(b.log, "id=CFG_SOLO_CAPTURA"),
                  "4 ninguna cabeza configurada: modo solo captura [CONFIG-CHECK-D363]");
    }

    // 5
    for (const auto& [nivel, efectivo] : {std::pair{"INFO", "info"}, {"Debug", "debug"}, {"warn", "warn"},
                                          {"CRITICAL", "critical"}}) {
        json j = repo;
        j["logging"]["level"] = nivel;
        const auto b = cargar(j, "nivel");
        comprueba(b.ok && b.c.logging.level == efectivo &&
                      linea_de(b.log, "logging.level").rfind(std::string("[CONFIG] comp=ml-detector campo=logging.level "
                                                                         "valor=") + nivel + " origen=json", 0) == 0,
                  std::string("5 nivel ") + nivel, linea_de(b.log, "logging.level"));
    }
    {
        json j = repo;
        j["network"]["input_socket"]["mode"] = "Connect";
        const auto b = cargar(j, "modo");
        comprueba(b.ok && b.c.network.input_socket.mode == "connect" &&
                      tiene(linea_de(b.log, "network.input_socket.mode"), "motivo=formato"),
                  "5 \"Connect\": defecto connect, y se dice");
        j["network"]["input_socket"]["endpoint"] = "tcp://*:5571";
        j["network"]["input_socket"]["mode"] = "bind";
        const auto c = cargar(j, "comodin");
        comprueba(c.ok && c.c.network.input_socket.endpoint == "tcp://*:5571" && c.c.network.input_socket.mode == "bind",
                  "5 tcp://*:puerto con bind vale (el comodín de ZeroMQ)", linea_de(c.log, "network.input_socket.endpoint"));
        j["network"]["input_socket"]["endpoint"] = "ipc:///tmp/x";
        const auto d = cargar(j, "ipc");
        comprueba(d.ok && d.c.network.input_socket.endpoint == "tcp://127.0.0.1:5571",
                  "5 ipc:// no vale todavía (BACKLOG): defecto");
    }

    std::printf("[CONFIG-CAMPOS] %d casos, %d fallos\n", g_casos, g_fallos);
    return g_fallos == 0 ? 0 : 1;
}
