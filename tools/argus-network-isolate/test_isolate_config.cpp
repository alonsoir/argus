// test_isolate_config.cpp — ADR-042 IRP config parser unit test
// DAY 143 — cobertura de campos auto_isolate, threat_score_threshold,
//            auto_isolate_event_types
// [IRP-SIN-SHELL-D346] TEST-4..12: valores maliciosos en el JSON y en los argumentos. Solo usan la
// API que ya existía (from_file, generate_rules, rollback): contra el isolate.cpp anterior (popen,
// sin validar) fallan; contra el nuevo, pasan. TEST-13..15, entre las marcas API-D346, prueban las
// funciones nuevas. Todo lo que el test escribe va a un directorio propio que se borra al final.
#include <fstream>
#include <iostream>
#include <sstream>
#include <filesystem>
#include <cstdlib>
#include <unistd.h>
#include "isolate.hpp"
#include <nlohmann/json.hpp>
#include <algorithm>
#include <set>

namespace fs = std::filesystem;

static int failures = 0;
static int total = 0;

static void check(bool ok, const std::string& nombre) {
    ++total;
    if (ok) std::cout << "PASS " << nombre << "\n";
    else  { std::cerr << "FAIL " << nombre << "\n"; ++failures; }
}

static void write_json(const std::string& path, const std::string& content) {
    std::ofstream f(path);
    f << content;
}

static std::string leer(const std::string& path) {
    std::ifstream f(path);
    std::stringstream ss;
    ss << f.rdbuf();
    return ss.str();
}

// [IRP-CARGADOR-D355] la configuración, como JSON, con los nombres del fichero (para comparar defectos y fichero)
static nlohmann::json a_json(const argus::irp::IsolateConfig& c) {
    return {{"nft_path", c.nft_path}, {"sudo_path", c.sudo_path}, {"systemctl_path", c.systemctl_path},
            {"systemd_run_path", c.systemd_run_path}, {"ip_path", c.ip_path}, {"backup_dir", c.backup_dir},
            {"rollback_timeout_sec", c.rollback_timeout_sec}, {"table_name", c.table_name},
            {"whitelist_ips", c.whitelist_ips}, {"whitelist_ports", c.whitelist_ports}, {"log_path", c.log_path},
            {"forensic_log_path", c.forensic_log_path}, {"auto_isolate", c.auto_isolate},
            {"threat_score_threshold", c.threat_score_threshold},
            {"auto_isolate_event_types", c.auto_isolate_event_types}, {"isolate_interface", c.isolate_interface}};
}

static bool hay(const std::vector<std::string>& v, const std::string& prefijo) {
    return std::any_of(v.begin(), v.end(), [&](const std::string& l) { return l.rfind(prefijo, 0) == 0; });
}

// from_file sin lanzar: un JSON con un campo de tipo erróneo no debe tumbar la carga
static bool cargar(const std::string& p, argus::irp::IsolateConfig& cfg) {
    try { cfg = argus::irp::IsolateConfig::from_file(p); return true; }
    catch (const std::exception& e) { std::cerr << "   from_file lanzo: " << e.what() << "\n"; return false; }
}

// [CONFIG-REGISTRO-D359] cargar() con un registro propio: la configuración, lo que se escribió y el resumen
struct Carga {
    argus::irp::IsolateConfig cfg;
    std::vector<std::string> lineas;
    std::string resumen;
};
static Carga cargar_con_log(const std::string& p) {
    Carga c;
    std::ostringstream os;
    argus::config_log::Registro reg("prueba", os);
    c.cfg = argus::irp::IsolateConfig::cargar(p, reg);
    c.resumen = reg.resumen();
    std::istringstream in(os.str());
    for (std::string l; std::getline(in, l);) c.lineas.push_back(l);
    return c;
}

int main() {
    const fs::path dir = fs::temp_directory_path() / ("argus_test_isolate_" + std::to_string(::getpid()));
    fs::create_directories(dir);
    const std::string d = dir.string();

    // ── TEST 1: campos nuevos presentes ──────────────────────────────────
    {
        const std::string p = d + "/full.json";
        write_json(p, R"({
            "auto_isolate": true,
            "threat_score_threshold": 0.95,
            "isolate_interface": "eth2",
            "auto_isolate_event_types": ["ransomware","lateral_movement","c2_beacon"]
        })");
        auto cfg = argus::irp::IsolateConfig::from_file(p);
        check(cfg.auto_isolate, "TEST-1a: auto_isolate=true");
        check(cfg.threat_score_threshold == 0.95, "TEST-1b: threat_score_threshold=0.95");
        check(cfg.isolate_interface == "eth2", "TEST-1d: isolate_interface=eth2");
        check(cfg.auto_isolate_event_types.size() == 3 &&
              cfg.auto_isolate_event_types[0] == "ransomware" &&
              cfg.auto_isolate_event_types[1] == "lateral_movement" &&
              cfg.auto_isolate_event_types[2] == "c2_beacon",
              "TEST-1c: auto_isolate_event_types=[ransomware,lateral_movement,c2_beacon]");
    }

    // ── TEST 2: defaults cuando los campos están ausentes ────────────────
    {
        const std::string p = d + "/defaults.json";
        write_json(p, R"({})");
        auto cfg = argus::irp::IsolateConfig::from_file(p);
        check(!cfg.auto_isolate, "TEST-2a: default auto_isolate=false");
        check(cfg.threat_score_threshold == 0.95, "TEST-2b: default threat_score_threshold=0.95");
        check(cfg.isolate_interface.empty(), "TEST-2d: default isolate_interface=\"\" (sin interfaz) [D355]");
        check(cfg.auto_isolate_event_types.empty(), "TEST-2c: default auto_isolate_event_types=[]");
    }

    // ── TEST 2e-2f [D354]: el defecto del código, el valor de config/isolate.json ──
    {
        std::ifstream in(ARGUS_ISOLATE_JSON);
        nlohmann::json j;
        bool leido = false;
        try { in >> j; leido = j.contains("auto_isolate") && j["auto_isolate"].is_boolean(); }
        catch (const std::exception& e) { std::cerr << "   " << ARGUS_ISOLATE_JSON << ": " << e.what() << "\n"; }
        check(leido, "TEST-2e: config/isolate.json trae auto_isolate booleano");
        check(leido && j["auto_isolate"].get<bool>() == argus::irp::IsolateConfig{}.auto_isolate,
              "TEST-2f: defecto del código de auto_isolate == config/isolate.json");
    }

    // ── TEST 3: auto_isolate=false ────────────────────────────────────────
    {
        const std::string p = d + "/disabled.json";
        write_json(p, R"({"auto_isolate": false, "threat_score_threshold": 0.99})");
        auto cfg = argus::irp::IsolateConfig::from_file(p);
        check(!cfg.auto_isolate, "TEST-3a: auto_isolate=false");
        check(cfg.threat_score_threshold == 0.99, "TEST-3b: threat_score_threshold=0.99");
    }

    // ── TEST 4-10 [IRP-SIN-SHELL-D346]: campos maliciosos o mal formados -> defecto ─────
    {
        const std::string p = d + "/malicioso.json";
        write_json(p, R"({
            "isolate_interface": "eth1\"; flush ruleset; #",
            "table_name": "argus_isolate; delete table ip filter",
            "nft_path": "nft; touch /tmp/argus_pwned",
            "backup_dir": "/run/argus/../../etc",
            "whitelist_ips": ["10.0.2.2", "1.2.3.4 accept\n ip saddr 0.0.0.0/0", "::1", "10.0.0.0/8"],
            "whitelist_ports": [22, 0, 70000, 80],
            "rollback_timeout_sec": 0,
            "auto_isolate_event_types": ["ransomware", "rm -rf /"]
        })");
        argus::irp::IsolateConfig cfg;
        // Sin campos de tipo erroneo: el codigo anterior carga este JSON y aplica lo malicioso.
        check(cargar(p, cfg), "TEST-4a: carga del JSON malicioso");
        check(cfg.isolate_interface.empty(), "TEST-4: isolate_interface maliciosa -> \"\" (sin interfaz) [D355]");
        check(cfg.table_name == "argus_isolate", "TEST-5: table_name maliciosa -> argus_isolate");
        check(cfg.nft_path == "/usr/sbin/nft", "TEST-6a: nft_path maliciosa -> /usr/sbin/nft");
        check(cfg.backup_dir == "/run/argus/irp", "TEST-6b: backup_dir con '..' -> /run/argus/irp");
        check(cfg.whitelist_ips == std::vector<std::string>{"10.0.2.2", "10.0.0.0/8"},
              "TEST-7: whitelist_ips solo IPv4 o IPv4/prefijo validas");
        check(cfg.whitelist_ports == (std::vector<int>{22, 80}), "TEST-8: whitelist_ports solo enteros en [1, 65535]");
        check(cfg.rollback_timeout_sec == 300, "TEST-9a: rollback_timeout_sec fuera de rango -> 300");
        check(cfg.auto_isolate_event_types == std::vector<std::string>{"ransomware"},
              "TEST-10: auto_isolate_event_types solo tipos conocidos");
    }

    // ── TEST 9b [IRP-SIN-SHELL-D346]: un campo de tipo erroneo no tumba la carga ─────────────
    {
        const std::string p = d + "/tipo.json";
        write_json(p, R"({"rollback_timeout_sec": "abc", "isolate_interface": "eth3"})");
        argus::irp::IsolateConfig cfg;
        const bool cargado = cargar(p, cfg);
        check(cargado && cfg.rollback_timeout_sec == 300 && cfg.isolate_interface == "eth3",
              "TEST-9b: tipo erroneo -> su defecto, y el resto del JSON se aplica");
    }

    // ── TEST 11-12 [IRP-SIN-SHELL-D346]: lo que llega al fichero de reglas de nft ─────────
    {
        const std::string p = d + "/reglas.json";
        write_json(p, std::string(R"({
            "backup_dir": ")") + d + R"(",
            "log_path": ")" + d + R"(/isolate.log",
            "forensic_log_path": ")" + d + R"(/forense.jsonl",
            "table_name": "argus_isolate } table ip x { chain y {",
            "whitelist_ips": ["10.0.2.2", "1.2.3.4 accept; flush ruleset"],
            "whitelist_ports": [22]
        })");
        argus::irp::IsolateConfig cfg;
        cargar(p, cfg);
        argus::irp::NetworkIsolator iso(cfg);
        std::string reglas;
        const auto r = iso.generate_rules("eth1", reglas);
        const std::string txt = r == argus::irp::IsolateResult::OK ? leer(reglas) : "";
        check(r == argus::irp::IsolateResult::OK && !txt.empty(), "TEST-11a: generate_rules con interfaz valida");
        // (la plantilla legitima ya lleva ';': "priority -100; policy drop;")
        check(txt.find("flush") == std::string::npos && txt.find("1.2.3.4") == std::string::npos &&
              txt.find("table ip x") == std::string::npos && txt.find("ip saddr 10.0.2.2 accept") != std::string::npos,
              "TEST-11b: ni la tabla ni las IPs maliciosas llegan al fichero de reglas");

        std::string reglas2;
        const auto r2 = iso.generate_rules("eth1\"; flush ruleset; #", reglas2);
        check(r2 != argus::irp::IsolateResult::OK, "TEST-12: generate_rules rechaza una interfaz maliciosa");
    }

    // ── TEST 16 [IRP-SIN-SHELL-D346]: rollback solo de una copia de backup_dir ────────────
    // nft_path y sudo_path inocuos: con el código anterior la orden se ejecuta pero no hace nada.
    {
        const std::string p = d + "/rollback.json";
        write_json(p, std::string(R"({
            "backup_dir": ")") + d + R"(",
            "log_path": ")" + d + R"(/isolate.log",
            "forensic_log_path": ")" + d + R"(/forense.jsonl",
            "nft_path": "/bin/true",
            "sudo_path": "/usr/bin/env"
        })");
        argus::irp::IsolateConfig cfg;
        cargar(p, cfg);
        argus::irp::NetworkIsolator iso(cfg);
        check(iso.rollback("/etc/passwd") == argus::irp::IsolateResult::ROLLBACK_FAILED,
              "TEST-16: rollback rechaza una copia fuera de backup_dir");
    }

    // ---- API-D346 (inicio): funciones nuevas de [IRP-SIN-SHELL-D346] ----
    {
        using argus::irp::interfaz_valida;
        check(interfaz_valida("eth0") && interfaz_valida("enp0s3") && interfaz_valida("br-lan.10") &&
              interfaz_valida("abcdefghijklmno"), "TEST-13a: interfaces validas");
        check(!interfaz_valida("") && !interfaz_valida(".") && !interfaz_valida("..") &&
              !interfaz_valida("abcdefghijklmnop") && !interfaz_valida("eth0;id") &&
              !interfaz_valida("eth0\"") && !interfaz_valida("eth 0") && !interfaz_valida("eth0/1") &&
              !interfaz_valida(std::string("eth0\0x", 6)), "TEST-13b: interfaces no validas");
        check(argus::irp::tabla_nft_valida("argus_isolate") && !argus::irp::tabla_nft_valida("1tabla") &&
              !argus::irp::tabla_nft_valida("a b") && !argus::irp::tabla_nft_valida(std::string(33, 'a')),
              "TEST-13c: tabla_nft_valida");
        check(argus::irp::ruta_absoluta_valida("/usr/sbin/nft") && !argus::irp::ruta_absoluta_valida("nft") &&
              !argus::irp::ruta_absoluta_valida("/a/../b") && !argus::irp::ruta_absoluta_valida("/a//b") &&
              !argus::irp::ruta_absoluta_valida("/a;b") && !argus::irp::ruta_absoluta_valida("/"),
              "TEST-13d: ruta_absoluta_valida");
        check(argus::irp::ipv4_o_cidr_valida("10.0.2.2") && argus::irp::ipv4_o_cidr_valida("10.0.0.0/8") &&
              !argus::irp::ipv4_o_cidr_valida("::1") && !argus::irp::ipv4_o_cidr_valida("10.0.0.0/33") &&
              !argus::irp::ipv4_o_cidr_valida("10.0.0.1 accept"), "TEST-13e: ipv4_o_cidr_valida");
    }
    {
        argus::irp::IsolateConfig cfg;
        cfg.backup_dir = "/run/argus/irp";
        using argus::irp::backup_valido;
        check(backup_valido(cfg, "") && backup_valido(cfg, "/run/argus/irp/argus-backup-1764830000.nft"),
              "TEST-14a: copias validas (vacia = sin copia)");
        check(!backup_valido(cfg, "/etc/passwd") && !backup_valido(cfg, "/run/argus/irp/argus-backup-.nft") &&
              !backup_valido(cfg, "/run/argus/irp/argus-backup-12a.nft") &&
              !backup_valido(cfg, "/run/argus/irp/argus-backup-1/../../x.nft") &&
              !backup_valido(cfg, "/run/argus/irp/argus-isolate-1764830000.nft") &&
              !backup_valido(cfg, "/run/argus/irpx/argus-backup-1.nft"), "TEST-14b: copias no validas");
    }
    {
        const std::string p = d + "/informe.json";
        write_json(p, R"({"isolate_interface": "x;y", "table_name": "argus_isolate", "rollback_timeout_sec": 29,
                          "threat_score_threshold": "0.9", "whitelist_ips": ["10.0.2.2", "::1", 7]})");
        const auto c = cargar_con_log(p);
        check(c.lineas.size() == 16 && c.cfg.config_path == p &&
              hay(c.lineas, "[CONFIG] comp=prueba campo=isolate.table_name valor=argus_isolate origen=json ") &&
              hay(c.lineas, "[CONFIG-DEFAULT] comp=prueba campo=isolate.isolate_interface valor=\"\" origen=defecto motivo=formato ") &&
              hay(c.lineas, "[CONFIG-DEFAULT] comp=prueba campo=isolate.nft_path valor=/usr/sbin/nft origen=defecto motivo=ausente ") &&
              hay(c.lineas, "[CONFIG-DEFAULT] comp=prueba campo=isolate.rollback_timeout_sec valor=300 origen=defecto motivo=rango ") &&
              hay(c.lineas, "[CONFIG-DEFAULT] comp=prueba campo=isolate.threat_score_threshold valor=0.95 origen=defecto motivo=tipo "),
              "TEST-15a: una línea por campo (16), con su valor, su origen y su motivo");
        check(hay(c.lineas, "[CONFIG-DEFAULT] comp=prueba campo=isolate.whitelist_ips valor=[10.0.2.2] origen=json motivo=formato "
                            "id=CFG_LISTA_PARCIAL msg=\"elementos no válidos, descartados: [\\\"::1\\\",7]; "),
              "TEST-15b: una lista con elementos que no valen: los que se aplican y los descartados, en una sola línea");
        check(c.resumen.rfind("[CONFIG-RESUMEN] comp=prueba defectos=15 avisos=0 campos=isolate.nft_path,", 0) == 0,
              "TEST-15c: el resumen los cuenta (15 de 16)");
    }
    // ---- API-D346 (fin) ----

    // ---- IRP-CARGADOR-D355 (inicio): cargador único, defectos propios, avisos y decisión ----
    // TEST-17..19: cargar() no lanza nunca (regla DAY291): fichero ausente, JSON roto, JSON que no es un objeto
    {
        const std::string ausente = d + "/no_existe.json";
        const std::string roto = d + "/roto.json";
        const std::string lista = d + "/lista.json";
        write_json(roto, "{\"auto_isolate\": tru");
        write_json(lista, "[1, 2]");
        bool ok = true;
        for (const auto& p : {ausente, roto, lista}) {
            Carga c;
            try { c = cargar_con_log(p); }
            catch (...) { ok = false; std::cerr << "   cargar lanzo con " << p << "\n"; continue; }
            const auto& cfg = c.cfg;
            const bool bien = !cfg.leido && !cfg.auto_isolate && cfg.isolate_interface.empty() &&
                              cfg.por_defecto == std::vector<std::string>{"(todos)"} &&
                              c.lineas.size() == 1 && c.lineas[0].find(" msg=\"" + p + ": ") != std::string::npos &&
                              c.resumen.rfind("[CONFIG-RESUMEN] comp=prueba defectos=0 avisos=1 campos=isolate.fichero ", 0) == 0 &&
                              cfg.config_path == p;
            if (!bien) { ok = false; std::cerr << "   " << p << ": defectos o aviso incorrectos\n"; }
        }
        check(ok, "TEST-17: cargar() sin fichero, con JSON roto o sin objeto: no lanza, todos los defectos y su aviso");
        bool lanza = false;
        try { (void)argus::irp::IsolateConfig::from_file(ausente); } catch (const std::exception&) { lanza = true; }
        check(lanza, "TEST-18: from_file() sigue lanzando sin fichero (lo usan los tests)");
        const std::string a = "[CONFIG-AVISO] comp=prueba campo=isolate.fichero valor=\"\" origen=ninguno motivo=";
        check(hay(cargar_con_log(ausente).lineas, a + "ilegible ") && hay(cargar_con_log(roto).lineas, a + "formato ") &&
              hay(cargar_con_log(lista).lineas, a + "tipo "),
              "TEST-19: cada caso con su motivo: ilegible, formato (JSON roto) y tipo (no es un objeto)");
    }
    // TEST-20: por_defecto nombra los campos ausentes, mal formados y las listas con elementos descartados
    {
        const std::string p = d + "/parcial.json";
        write_json(p, R"({"auto_isolate": "si", "whitelist_ports": [22, 0], "table_name": "argus_isolate"})");
        const auto cfg = cargar_con_log(p).cfg;
        auto tiene = [&](const char* c) {
            return std::find(cfg.por_defecto.begin(), cfg.por_defecto.end(), c) != cfg.por_defecto.end();
        };
        check(cfg.leido && tiene("auto_isolate") && tiene("whitelist_ports") && tiene("nft_path") &&
              tiene("isolate_interface") && !tiene("table_name") && cfg.por_defecto.size() == 15 &&
              cfg.whitelist_ports == std::vector<int>{22},
              "TEST-20: por_defecto = ausentes + mal formados + listas con descartes (15 de 16 aqui)");
    }
    // TEST-21: avisos periódicos
    {
        using argus::irp::avisos;
        const auto sin = cargar_con_log(d + "/no_existe.json").cfg;
        const auto a1 = avisos(sin);
        check(a1.size() == 1 && a1[0].find("no se pudo leer") != std::string::npos,
              "TEST-21a: sin fichero, un aviso: no se pudo leer");
        const auto real = cargar_con_log(ARGUS_ISOLATE_JSON).cfg;
        check(avisos(real).empty(), "TEST-21b: con config/isolate.json, ningun aviso");
        const std::string p = d + "/activo.json";
        write_json(p, R"({"auto_isolate": true})");
        const auto a3 = avisos(cargar_con_log(p).cfg);
        check(a3.size() == 3 && hay(a3, "[IRP-AVISO] " + p + ": campos con su defecto") &&
              hay(a3, "[IRP-AVISO] auto_isolate=true sin isolate_interface") &&
              hay(a3, "[IRP-AVISO] auto_isolate=true sin auto_isolate_event_types"),
              "TEST-21c: auto_isolate=true sin interfaz ni tipos: tres avisos");
        auto real_sin_iface = real;
        real_sin_iface.auto_isolate = true;
        real_sin_iface.isolate_interface.clear();
        const auto a4 = avisos(real_sin_iface);
        check(a4.size() == 1 && hay(a4, "[IRP-AVISO] auto_isolate=true sin isolate_interface"),
              "TEST-21d: solo falta la interfaz: un aviso");
    }
    // TEST-22: decidir(), cada rama; umbral en float: 0.95 aísla con 0.95 exacto y no con el float anterior
    {
        using argus::irp::decidir;
        using argus::irp::Decision;
        const std::vector<std::string> tipos{"ransomware", "c2_beacon"};
        const float u = static_cast<float>(0.95);
        const float justo_debajo = std::nextafter(u, 0.0f);
        check(decidir(false, u, tipos, "eth1", "ransomware", 1.0f) == Decision::NO_ACTIVADO, "TEST-22a: NO_ACTIVADO");
        check(decidir(true, u, tipos, "eth1", "lateral_movement", 1.0f) == Decision::TIPO_NO_ACTIVO &&
              decidir(true, u, tipos, "eth1", "", 1.0f) == Decision::TIPO_NO_ACTIVO &&
              decidir(true, u, {}, "eth1", "ransomware", 1.0f) == Decision::TIPO_NO_ACTIVO,
              "TEST-22b: TIPO_NO_ACTIVO (tipo fuera de la lista, vacío, o lista vacía)");
        check(decidir(true, u, tipos, "eth1", "ransomware", justo_debajo) == Decision::BAJO_UMBRAL,
              "TEST-22c: BAJO_UMBRAL con el float justo por debajo");
        check(decidir(true, u, tipos, "", "ransomware", 0.95f) == Decision::SIN_INTERFAZ,
              "TEST-22d: SIN_INTERFAZ solo cuando todo lo demás pide aislar");
        check(decidir(true, u, tipos, "", "ransomware", justo_debajo) == Decision::BAJO_UMBRAL,
              "TEST-22e: bajo el umbral y sin interfaz: BAJO_UMBRAL (no hay aislamiento perdido que avisar)");
        check(decidir(true, u, tipos, "eth1", "c2_beacon", 0.95f) == Decision::AISLAR, "TEST-22f: AISLAR con 0.95 exacto");
    }
    // TEST-23..24 (regla DAY308): config/isolate.json frente a los defectos del código
    {
        std::ifstream in(ARGUS_ISOLATE_JSON);
        nlohmann::json j;
        try { in >> j; } catch (const std::exception& e) { std::cerr << "   " << e.what() << "\n"; }
        const nlohmann::json def = a_json(argus::irp::IsolateConfig{});
        std::set<std::string> campos_json, campos_codigo;
        for (auto it = j.begin(); j.is_object() && it != j.end(); ++it)
            if (it.key().rfind('_', 0) != 0) campos_json.insert(it.key());
        for (auto it = def.begin(); it != def.end(); ++it) campos_codigo.insert(it.key());
        check(!campos_json.empty() && campos_json == campos_codigo,
              "TEST-23a: config/isolate.json trae exactamente los 16 campos del código");
        const auto& propios = argus::irp::campos_con_defecto_propio();
        std::string distintos;
        for (const auto& c : campos_codigo) {
            const bool propio = std::find(propios.begin(), propios.end(), c) != propios.end();
            if (!propio && j.contains(c) && j[c] != def[c]) distintos += " " + c;
        }
        check(campos_json == campos_codigo && distintos.empty(),
              "TEST-23b: fuera de los de defecto propio, el defecto del código == config/isolate.json" + distintos);
        const auto cfg = argus::irp::IsolateConfig{};
        check(propios.size() == 4 && cfg.isolate_interface.empty() && cfg.whitelist_ips.empty() &&
              cfg.whitelist_ports.empty() && cfg.auto_isolate_event_types.empty(),
              "TEST-23c: los 4 de defecto propio: interfaz \"\" y listas [] (decisión DAY355)");
        const auto c = cargar_con_log(ARGUS_ISOLATE_JSON);
        check(c.cfg.leido && c.cfg.por_defecto.empty() && c.resumen.empty() && c.lineas.size() == 16,
              "TEST-23d: config/isolate.json se lee entero, sin defectos: 16 líneas y ningún resumen");
        std::string sin_comentario;
        for (const auto& c : campos_codigo)
            if (!j.contains("_comment_" + c) || !j["_comment_" + c].is_string()) sin_comentario += " " + c;
        check(sin_comentario.empty(), "TEST-24: cada campo con su _comment_<campo>" + sin_comentario);
    }
    // ---- IRP-CARGADOR-D355 (fin) ----

    // ── TEST 25 [JSON-ESTRICTO-D369]: una clave repetida se aplica (la última) y se dice; el fichero limpio no dice nada ──
    {
        const std::string p = d + "/repetida.json";
        write_json(p, R"({"isolate_interface": "eth1", "auto_isolate": false, "isolate_interface": "eth2"})");
        const auto c = cargar_con_log(p);
        std::size_t dichas = 0;
        for (const auto& l : c.lineas)
            dichas += l.rfind("[CONFIG-AVISO] comp=prueba campo=isolate.isolate_interface ", 0) == 0 &&
                              l.find(" id=CFG_JSON_REPETIDA ") != std::string::npos ? 1u : 0u;
        check(c.cfg.leido && c.cfg.isolate_interface == "eth2" && dichas == 1,
              "TEST-25a: clave repetida: vale la última y se dice una vez");
        check(c.resumen.find(" avisos=1 ") != std::string::npos, "TEST-25b: y cuenta en el resumen: " + c.resumen);
    }

    std::error_code ec;
    fs::remove_all(dir, ec);

    std::cout << "\n";
    if (failures == 0)
        std::cout << "✅ test_isolate_config: ALL PASSED (" << total << "/" << total << ")\n";
    else
        std::cout << "❌ test_isolate_config: " << failures << " FAILED de " << total << "\n";

    return failures == 0 ? 0 : 1;
}
