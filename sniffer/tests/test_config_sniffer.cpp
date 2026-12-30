// sniffer/tests/test_config_sniffer.cpp — [CONFIG-REGISTRO-D359] DEBT-LAB-RUNTIME-STANDARD-001, parte d, en el sniffer.
//   1. argus/config_jsoncpp.hpp: las mismas reglas que argus/config_nlohmann.hpp (ml-detector/tests/…/test_config_registro);
//      y lo que el sniffer estrena del registro: motivo=regla y motivo=formato;
//   2. el cargador de verdad (strict_load_json_config) con el sniffer.json del repo: todo sale del JSON, ningun defecto; y con
//      ese mismo JSON roto: arranca igual, con los defectos de antes, cada campo dicho una vez y contado en el resumen;
//   3. espera_senal.hpp: repite mientras espera, y la senal la corta enseguida.
// Sin GTest, con main propio. SNIFFER_JSON lo da CMake.
#include "argus/config_jsoncpp.hpp"
#include "config_types.h"
#include "espera_senal.hpp"

#include <pthread.h>
#include <unistd.h>

#include <chrono>
#include <cstdio>
#include <fstream>
#include <functional>
#include <iostream>
#include <set>
#include <sstream>
#include <string>
#include <thread>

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
bool tiene(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
int cuenta(const std::string& s, const std::string& t) {
    int n = 0;
    for (size_t p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n;
    return n;
}

namespace cl = argus::config_log;
namespace cj = argus::config_jsoncpp;

Json::Value leer_json(std::istream& in) {
    Json::Value v;
    Json::CharReaderBuilder b;
    std::string err;
    if (!Json::parseFromStream(b, in, &v, &err)) comprueba(false, "JSON de prueba ilegible", err);
    return v;
}
Json::Value j(const std::string& t) {
    std::istringstream in(t);
    return leer_json(in);
}

// ── 1. lectores de jsoncpp ───────────────────────────────────────────────────────────────────────────────────────────
void entero(const std::string& blk, long long esperado, const std::string& motivo) {
    std::ostringstream log;
    cl::Registro r("c", log);
    const auto v = r.entero("b.x", cj::entero(j(blk), "x"), 60, 10, 3600);
    const std::string ini = motivo.empty()
                                ? "[CONFIG] comp=c campo=b.x valor=" + std::to_string(esperado) + " origen=json id="
                                : "[CONFIG-DEFAULT] comp=c campo=b.x valor=60 origen=defecto motivo=" + motivo + " id=";
    comprueba(v == esperado && log.str().rfind(ini, 0) == 0, "entero " + blk, log.str());
    comprueba(log.str().find('\n') == log.str().size() - 1, "entero " + blk + ": una sola linea");
    comprueba(r.defectos() == (motivo.empty() ? 0U : 1U), "entero " + blk + ": cuenta");
}

void pruebas_lectores() {
    entero(R"({"x": 60})", 60, "");
    entero(R"({"x": 10})", 10, "");
    entero(R"({"x": 3600})", 3600, "");
    entero(R"({})", 60, "ausente");
    entero(R"([7])", 60, "ausente");
    entero(R"({"x": 9})", 60, "rango");
    entero(R"({"x": -5})", 60, "rango");
    entero(R"({"x": 18446744073709551615})", 60, "rango");
    entero(R"({"x": 60.0})", 60, "tipo");
    entero(R"({"x": "60"})", 60, "tipo");
    entero(R"({"x": true})", 60, "tipo");
    entero(R"({"x": null})", 60, "tipo");
    entero(R"({"x": {"y": 1}})", 60, "tipo");
    entero(R"({"x": "a\nb"})", 60, "tipo");

    std::ostringstream log;
    cl::Registro r("c", log);
    comprueba(r.real("r1", cj::real(j(R"({"x": 4})"), "x"), 3.0, 1.5, 50.0) == 4.0 && r.defectos() == 0, "real: un entero vale");
    comprueba(r.real("r2", cj::real(j(R"({"x": true})"), "x"), 3.0, 1.5, 50.0) == 3.0 && r.defectos() == 1, "real: true no vale");
    comprueba(r.real("r3", cj::real(j(R"({"x": 60.1})"), "x"), 3.0, 1.5, 50.0) == 3.0 &&
                  tiene(log.str(), "valor no válido en el JSON: 60.1; formato: número en [1.5, 50]"), "real: rango, con lo que habia");
    comprueba(r.real("r4", cj::real(j(R"({"x": 4})"), "x"), 3.0, 1.5, 50.0, "", "x < y") == 3.0 &&
                  tiene(log.str(), "campo=r4 valor=3 origen=defecto motivo=regla id=CFG_DEFECTO_REGLA msg=\"valor no válido en el "
                                   "JSON: 4; no cumple la regla: x < y; se aplica el valor por defecto\""), "real: regla rota");
    comprueba(r.real("r5", cj::real(j(R"({})"), "x"), 3.0, 1.5, 50.0, "", "x < y") == 3.0 &&
                  tiene(log.str(), "campo=r5 valor=3 origen=defecto motivo=ausente "), "regla rota y campo ausente: manda el ausente");
    const auto t = [&](const char* blk, bool sirve) {
        return r.texto("t", cj::texto(j(blk), "x"), "/d", sirve, "ruta absoluta");
    };
    comprueba(t(R"({"x": "/a"})", true) == "/a" && tiene(log.str(), "campo=t valor=/a origen=json"), "texto: vale");
    comprueba(t(R"({"x": "a"})", false) == "/d" && tiene(log.str(), "motivo=formato id=CFG_DEFECTO_FORMATO "), "texto: mal formado");
    comprueba(t(R"({"x": 5})", false) == "/d" && tiene(log.str(), "campo=t valor=/d origen=defecto motivo=tipo "), "texto: un numero");
    comprueba(r.resumen().rfind("[CONFIG-RESUMEN] comp=c defectos=6 avisos=0 campos=r2,r3,r4,r5,t,t id=CFG_RESUMEN ", 0) == 0,
              "resumen", r.resumen());
}

// ── 2. el cargador de verdad ─────────────────────────────────────────────────────────────────────────────────────────
struct Carga {
    bool ok = false;
    StrictSnifferConfig c;
    std::string log;
};

// Carga el sniffer.json del repo tras pasar por 'romper'. Todo lo que escribe (cout y cerr) queda en 'log'.
Carga cargar(const std::function<void(Json::Value&)>& romper) {
    std::ifstream f(SNIFFER_JSON);
    comprueba(f.is_open(), "se abre el sniffer.json del repo", SNIFFER_JSON);
    Json::Value raiz = leer_json(f);
    romper(raiz);
    char ruta[] = "/tmp/test_config_sniffer_XXXXXX";
    const int fd = mkstemp(ruta);
    comprueba(fd >= 0, "fichero temporal");
    if (fd >= 0) close(fd);
    { std::ofstream(ruta) << raiz; }
    std::ostringstream todo;
    auto* o = std::cout.rdbuf(todo.rdbuf());
    auto* e = std::cerr.rdbuf(todo.rdbuf());
    Carga r;
    r.ok = strict_load_json_config(ruta, r.c, false);
    std::cout.rdbuf(o);
    std::cerr.rdbuf(e);
    std::remove(ruta);
    r.log = todo.str();
    return r;
}

// Cada campo, una sola linea ([CONFIG] o [CONFIG-DEFAULT]). Devuelve cuantos campos hay.
size_t una_linea_por_campo(const std::string& log, const std::string& que) {
    std::set<std::string> vistos;
    std::istringstream in(log);
    for (std::string l; std::getline(in, l);) {
        if (l.rfind("[CONFIG] ", 0) != 0 && l.rfind("[CONFIG-DEFAULT] ", 0) != 0) continue;
        comprueba(tiene(l, " comp=sniffer campo=") && tiene(l, " origen=") && tiene(l, " msg=\""), que + ": formato", l);
        const auto i = l.find(" campo=") + 7;
        const auto campo = l.substr(i, l.find(' ', i) - i);
        comprueba(vistos.insert(campo).second, que + ": " + campo + " se dice una sola vez");
    }
    return vistos.size();
}

void pruebas_cargador() {
    const auto bien = cargar([](Json::Value&) {});
    comprueba(bien.ok, "el sniffer.json del repo carga");
    comprueba(bien.c.registro.defectos() == 0 && bien.c.registro.resumen().empty() && !tiene(bien.log, "[CONFIG-DEFAULT]"),
              "sniffer.json del repo: ningun defecto", bien.c.registro.resumen());
    const size_t n = una_linea_por_campo(bien.log, "sniffer.json");
    // interval_ms, 10 numeros y la ruta de la EWMA (12); timebase 5; flow_table 6; stats, heads, enabled, window y repetir 5;
    // y los 41 que se leian en directo (test_config_campos) [CONFIG-CAMPOS-D362]
    comprueba(n == 76, "sniffer.json: 76 campos dichos con [CONFIG]", std::to_string(n));
    comprueba(bien.c.avisos_repetir_segundos == 3600, "sniffer.json: repetir_segundos");

    // sin las secciones: los mismos valores que trae el JSON, y todos dichos
    const auto sin = cargar([](Json::Value& r) {
        for (const char* k : {"kernel_space", "timebase", "flow_table", "monitoring", "fast_detector", "config_avisos"}) r.removeMember(k);
    });
    // defectos: los 28 de antes y los 9 de la rama 2 que viven en esas secciones (ebpf_program, ddos_kernel_agg_enabled,
    // ddos_kernel_agg_csv_path y 6 de fast_detector) [CONFIG-CAMPOS-D362], los dos de [DDOS-MEMORIA-D371] y los cuatro de [DDOS-NIVELES-D371]
    // y el de [DDOS-CADUCIDAD-D372]
    comprueba(sin.ok && sin.c.registro.defectos() == 44 && una_linea_por_campo(sin.log, "sin secciones") == n,
              "sin secciones: arranca y los de esas secciones son defectos", std::to_string(sin.c.registro.defectos()));
    const auto& a = bien.c;
    const auto& b = sin.c;
    const auto &ea = a.kernel_space.ddos_victim_ewma, &eb = b.kernel_space.ddos_victim_ewma;
    comprueba(ea.alpha == eb.alpha && ea.abs_pps == eb.abs_pps && ea.k_in == eb.k_in && ea.k_out == eb.k_out &&
                  ea.warm_windows == eb.warm_windows && ea.floor_pps == eb.floor_pps && ea.evict_windows == eb.evict_windows &&
                  ea.memoria_ventanas == eb.memoria_ventanas && ea.memoria_max == eb.memoria_max &&
                  ea.niveles_margen == eb.niveles_margen && ea.niveles_max == eb.niveles_max &&
                  ea.niveles_caducidad_dias == eb.niveles_caducidad_dias &&
                  ea.niveles_ruta == eb.niveles_ruta && ea.presion_ruta == eb.presion_ruta &&
                  ea.arranque_ventanas == eb.arranque_ventanas && ea.estado_volcado_ventanas == eb.estado_volcado_ventanas &&
                  ea.estado_max_edad_ventanas == eb.estado_max_edad_ventanas && ea.estado_ruta == eb.estado_ruta &&
                  ea.interval_ms == eb.interval_ms, "EWMA: el defecto del codigo es el valor del JSON");
    comprueba(a.kernel_space.ddos_kernel_agg_interval_ms == b.kernel_space.ddos_kernel_agg_interval_ms &&
                  a.monitoring.stats_interval_seconds == b.monitoring.stats_interval_seconds &&
                  a.monitoring.heads_log_interval_seconds == b.monitoring.heads_log_interval_seconds &&
                  a.avisos_repetir_segundos == b.avisos_repetir_segundos, "intervalos: el defecto es el valor del JSON");
    comprueba(a.timebase.anchor_period_s == b.timebase.anchor_period_s && a.timebase.step_threshold_s == b.timebase.step_threshold_s &&
                  a.timebase.slew_window_s == b.timebase.slew_window_s && a.timebase.slew_ppm_threshold == b.timebase.slew_ppm_threshold &&
                  a.timebase.stepped_recent_s == b.timebase.stepped_recent_s, "timebase: el defecto es el valor del JSON");
    comprueba(!b.fast_detector.enabled && b.fast_detector.ransomware.window_interval_seconds == 30, "sin fast_detector: APAGADO y 30 s");

    // secciones que no son objetos: igual que ausentes (antes, el sniffer no arrancaba)
    const auto raras = cargar([](Json::Value& r) {
        r["timebase"] = "x"; r["flow_table"] = Json::Value(Json::arrayValue); r["config_avisos"] = 5; r["monitoring"] = 7;
    });
    comprueba(raras.ok && raras.c.registro.defectos() == 14, "secciones que no son objetos: 14 defectos",
              std::to_string(raras.c.registro.defectos()));

    // reglas entre campos y valores rotos
    const auto mal = cargar([](Json::Value& r) {
        auto& k = r["kernel_space"];
        k["ddos_victim_ewma_k_in"] = 2.0;
        k["ddos_victim_ewma_k_out"] = 2.0;                    // k_out < k_in
        k["ddos_kernel_agg_interval_ms"] = "1000";            // antes: no arrancaba si el texto no era un numero
        k["ddos_victim_estado_ruta"] = "relativa.csv";
        k["ddos_victim_ewma_tau_s"] = 3600;                   // obsoleto
        r["timebase"]["anchor_period_s"] = 20;
        r["timebase"]["slew_window_s"] = 10;                  // slew_window_s >= anchor_period_s
        r["monitoring"]["stats_interval_seconds"] = 0;
        r["config_avisos"]["repetir_segundos"] = 59;
    });
    const auto& m = mal.c;
    comprueba(mal.ok && m.kernel_space.ddos_victim_ewma.k_in == 3.0 && m.kernel_space.ddos_victim_ewma.k_out == 1.5 &&
                  m.kernel_space.ddos_kernel_agg_interval_ms == 1000 && m.kernel_space.ddos_victim_ewma.interval_ms == 1000.0 &&
                  m.kernel_space.ddos_victim_ewma.estado_ruta == ea.estado_ruta && m.timebase.anchor_period_s == 1.0 &&
                  m.timebase.slew_window_s == 10.0 && m.monitoring.stats_interval_seconds == 30 && m.avisos_repetir_segundos == 3600,
              "JSON roto: arranca con los defectos");
    comprueba(cuenta(mal.log, " motivo=regla ") == 4 && cuenta(mal.log, " motivo=tipo ") == 1 && cuenta(mal.log, " motivo=formato ") == 1 &&
                  cuenta(mal.log, " motivo=rango ") == 2, "JSON roto: motivos (4 regla, 1 tipo, 1 formato, 2 rango)");
    comprueba(una_linea_por_campo(mal.log, "JSON roto") == 76, "JSON roto: los mismos 76 campos");
    comprueba(cuenta(mal.log, "[CONFIG-OBSOLETO] comp=sniffer campo=kernel_space.ddos_victim_ewma_tau_s ") == 1, "JSON roto: obsoleto");
    comprueba(m.registro.resumen().rfind(
                  "[CONFIG-RESUMEN] comp=sniffer defectos=8 avisos=0 campos=kernel_space.ddos_kernel_agg_interval_ms,"
                  "kernel_space.ddos_victim_ewma_k_in,kernel_space.ddos_victim_ewma_k_out,kernel_space.ddos_victim_estado_ruta,"
                  "timebase.anchor_period_s,timebase.slew_window_s,monitoring.stats_interval_seconds,"
                  "config_avisos.repetir_segundos id=CFG_RESUMEN ", 0) == 0, "JSON roto: resumen", m.registro.resumen());

    // el limite de la regla del reloj vale: iguales
    const auto justo = cargar([](Json::Value& r) { r["timebase"]["anchor_period_s"] = 10; r["timebase"]["slew_window_s"] = 10; });
    comprueba(justo.c.registro.defectos() == 0 && justo.c.timebase.anchor_period_s == 10.0, "slew_window_s = anchor_period_s vale");
}

// ── 3. la espera ─────────────────────────────────────────────────────────────────────────────────────────────────────
void pruebas_espera() {
    using R = std::chrono::steady_clock;
    sigset_t s;
    sigemptyset(&s);
    sigaddset(&s, SIGTERM);
    sigaddset(&s, SIGHUP);
    pthread_sigmask(SIG_BLOCK, &s, nullptr);
    const pthread_t yo = pthread_self();
    // la senal la manda la propia accion a la tercera: asi no depende de lo cargada que este la maquina
    int veces = 0, sig = 0;
    auto t0 = R::now();
    int rc = sniffer::esperar_senal(s, 50, [&] { if (++veces == 3) pthread_kill(yo, SIGHUP); }, sig);
    comprueba(rc == 0 && sig == SIGHUP && veces == 3, "repite cada 50 ms y a la tercera llega la senal", std::to_string(veces));
    comprueba(R::now() - t0 >= std::chrono::milliseconds(150), "no repite antes de tiempo");
    const auto esperar = [&](long long cada_ms) {  // la senal llega a los 100 ms, desde otro hilo
        std::thread t([&] {
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
            pthread_kill(yo, SIGTERM);
        });
        sig = veces = 0;
        rc = sniffer::esperar_senal(s, cada_ms, [&] { ++veces; }, sig);
        t.join();
        return rc == 0 && sig == SIGTERM && veces == 0;
    };
    comprueba(esperar(0), "sin nada que repetir, espera la senal y no hace nada mas");
    t0 = R::now();
    comprueba(esperar(3600000) && R::now() - t0 < std::chrono::minutes(1), "con el plazo a una hora, la senal la corta enseguida");
    pthread_kill(yo, SIGTERM);  // ya pendiente al entrar
    sig = 0;
    comprueba(sniffer::esperar_senal(s, 3600000, [] {}, sig) == 0 && sig == SIGTERM, "una senal ya pendiente no se pierde");
}
}  // namespace

int main() {
    pruebas_lectores();
    pruebas_cargador();
    pruebas_espera();
    std::cout << "[test_config_sniffer] " << (g_casos - g_fallos) << "/" << g_casos << " comprobaciones OK" << std::endl;
    return g_fallos == 0 ? 0 : 1;
}
