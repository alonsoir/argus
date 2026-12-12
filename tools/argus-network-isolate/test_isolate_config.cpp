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

// from_file sin lanzar: un JSON con un campo de tipo erróneo no debe tumbar la carga
static bool cargar(const std::string& p, argus::irp::IsolateConfig& cfg) {
    try { cfg = argus::irp::IsolateConfig::from_file(p); return true; }
    catch (const std::exception& e) { std::cerr << "   from_file lanzo: " << e.what() << "\n"; return false; }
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
        check(cfg.isolate_interface == "eth0", "TEST-2d: default isolate_interface=eth0");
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
        check(cfg.isolate_interface == "eth0", "TEST-4: isolate_interface maliciosa -> eth0");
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
        write_json(p, R"({"isolate_interface": "x;y", "table_name": "argus_isolate"})");
        auto cfg = argus::irp::IsolateConfig::from_file(p);
        bool aviso = false, aplicado = false, ausente = false;
        for (const auto& l : cfg.informe) {
            if (l.rfind("[CONFIG-DEFAULT] isolate_interface", 0) == 0) aviso = true;
            if (l == "[CONFIG] table_name=argus_isolate (JSON)") aplicado = true;
            if (l.rfind("[CONFIG-DEFAULT] nft_path ausente", 0) == 0) ausente = true;
        }
        check(aviso && aplicado && ausente && cfg.config_path == p,
              "TEST-15: el informe dice valor y origen de cada campo");
    }
    // ---- API-D346 (fin) ----

    std::error_code ec;
    fs::remove_all(dir, ec);

    std::cout << "\n";
    if (failures == 0)
        std::cout << "✅ test_isolate_config: ALL PASSED (" << total << "/" << total << ")\n";
    else
        std::cout << "❌ test_isolate_config: " << failures << " FAILED de " << total << "\n";

    return failures == 0 ? 0 : 1;
}
