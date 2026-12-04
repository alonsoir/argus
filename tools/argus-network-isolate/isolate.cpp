// argus-network-isolate — implementacion
// ADR-042 Incident Response Protocol — DAY 142
// Authors: Alonso Isidoro Roman + Claude (Anthropic)
//
// [IRP-SIN-SHELL-D346] Antes cada orden era una cadena pegada que iba a popen() (sh -c) y casi
// siempre con sudo: un campo del JSON o un argumento con ; | $ ` acababa en una shell de root, y
// whitelist_ips, table_name y la interfaz entraban sin validar en el fichero de reglas de nft.
// Ahora: execv con vector de argumentos (safe_exec) y validación de cada campo al cargarlo.

#include "isolate.hpp"
#include "argus/safe_exec.hpp"   // [IRP-SIN-SHELL-D346] fork+execv sin shell, compartido con el firewall
#include "argus/ip_cidr_validator.hpp"
#include <fstream>
#include <sstream>
#include <chrono>
#include <cstdio>
#include <stdexcept>
#include <filesystem>
#include <unordered_set>

namespace fs = std::filesystem;
namespace argus::irp {

// ── Validadores [IRP-SIN-SHELL-D346] ─────────────────────────────────────
// Bucles de caracteres, sin std::regex: lineales en la longitud y sin sorpresas de backtracking.
static bool alnum_ascii(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9');
}

bool interfaz_valida(const std::string& s) {
    if (s.empty() || s.size() > 15 || s == "." || s == "..") return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_' || c == '.' || c == '-')) return false;
    return true;
}

bool tabla_nft_valida(const std::string& s) {
    if (s.empty() || s.size() > 32) return false;
    if (!((s[0] >= 'a' && s[0] <= 'z') || (s[0] >= 'A' && s[0] <= 'Z'))) return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_')) return false;
    return true;
}

bool ruta_absoluta_valida(const std::string& s) {
    if (s.size() < 2 || s.size() > 4096 || s[0] != '/') return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_' || c == '.' || c == '-' || c == '/')) return false;
    if (s.find("..") != std::string::npos || s.find("//") != std::string::npos) return false;
    return true;
}

bool ipv4_o_cidr_valida(const std::string& s) {
    return s.find(':') == std::string::npos && argus::is_valid_ip_cidr(s);
}

bool backup_valido(const IsolateConfig& cfg, const std::string& ruta) {
    if (ruta.empty()) return true;
    const std::string pre = cfg.backup_dir + "/argus-backup-";
    const std::string suf = ".nft";
    if (ruta.size() <= pre.size() + suf.size()) return false;
    if (ruta.compare(0, pre.size(), pre) != 0) return false;
    if (ruta.compare(ruta.size() - suf.size(), suf.size(), suf) != 0) return false;
    const std::string num = ruta.substr(pre.size(), ruta.size() - pre.size() - suf.size());
    if (num.size() > 20) return false;
    for (char c : num)
        if (c < '0' || c > '9') return false;
    return true;
}

// ── IsolateConfig::from_file ──────────────────────────────────────────────
// [IRP-SIN-SHELL-D346] Ningún campo se lee en silencio: aplicado -> "[CONFIG] campo=valor (JSON)";
// ausente, de otro tipo o fuera de formato -> "[CONFIG-DEFAULT] ... se usa <defecto>". Un JSON
// ilegible sigue lanzando (main avisa y usa todos los defectos, como antes).
namespace {

std::string lista(const std::vector<std::string>& v) {
    std::string s = "[";
    for (size_t i = 0; i < v.size(); ++i) s += (i ? "," : "") + v[i];
    return s + "]";
}

std::string lista(const std::vector<int>& v) {
    std::string s = "[";
    for (size_t i = 0; i < v.size(); ++i) s += (i ? "," : "") + std::to_string(v[i]);
    return s + "]";
}

void cadena(const nlohmann::json& j, const char* campo, const char* formato,
            bool (*valida)(const std::string&), std::string& dst, std::vector<std::string>& inf) {
    if (!j.contains(campo)) {
        inf.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente (" + formato + "): se usa " + dst);
        return;
    }
    const auto& v = j[campo];
    if (!v.is_string() || !valida(v.get<std::string>())) {
        inf.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " no es una cadena valida (" + formato +
                      "): se usa " + dst);
        return;
    }
    dst = v.get<std::string>();
    inf.push_back(std::string("[CONFIG] ") + campo + "=" + dst + " (JSON)");
}

void booleano(const nlohmann::json& j, const char* campo, bool& dst, std::vector<std::string>& inf) {
    const char* def = dst ? "true" : "false";
    if (!j.contains(campo) || !j[campo].is_boolean()) {
        inf.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente o no booleano (true|false): se usa " + def);
        return;
    }
    dst = j[campo].get<bool>();
    inf.push_back(std::string("[CONFIG] ") + campo + "=" + (dst ? "true" : "false") + " (JSON)");
}

void entero(const nlohmann::json& j, const char* campo, int lo, int hi, int& dst, std::vector<std::string>& inf) {
    if (!j.contains(campo) || !j[campo].is_number_integer() ||
        j[campo].get<long long>() < lo || j[campo].get<long long>() > hi) {
        inf.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente, no entero o fuera de rango (entero en [" +
                      std::to_string(lo) + ", " + std::to_string(hi) + "]): se usa " + std::to_string(dst));
        return;
    }
    dst = static_cast<int>(j[campo].get<long long>());
    inf.push_back(std::string("[CONFIG] ") + campo + "=" + std::to_string(dst) + " (JSON)");
}

void real01(const nlohmann::json& j, const char* campo, double& dst, std::vector<std::string>& inf) {
    if (!j.contains(campo) || !j[campo].is_number() ||
        !(j[campo].get<double>() >= 0.0 && j[campo].get<double>() <= 1.0)) {
        inf.push_back(std::string("[CONFIG-DEFAULT] ") + campo +
                      " ausente, no numerico o fuera de rango (real en [0, 1]): se usa " + std::to_string(dst));
        return;
    }
    dst = j[campo].get<double>();
    inf.push_back(std::string("[CONFIG] ") + campo + "=" + std::to_string(dst) + " (JSON)");
}

}  // namespace

IsolateConfig IsolateConfig::from_file(const std::string& path) {
    std::ifstream f(path);
    if (!f.is_open())
        throw std::runtime_error("Cannot open config: " + path);
    nlohmann::json j = nlohmann::json::parse(f);
    IsolateConfig cfg;
    cfg.config_path = path;
    auto& inf = cfg.informe;
    if (!j.is_object()) {
        inf.push_back("[CONFIG-DEFAULT] " + path + " no es un objeto JSON: se usan todos los defectos");
        return cfg;
    }
    const char* fr = "ruta absoluta, [A-Za-z0-9_.-/], sin '..' ni '//', 2..4096";
    cadena(j, "nft_path",          fr, ruta_absoluta_valida, cfg.nft_path, inf);
    cadena(j, "sudo_path",         fr, ruta_absoluta_valida, cfg.sudo_path, inf);
    cadena(j, "systemctl_path",    fr, ruta_absoluta_valida, cfg.systemctl_path, inf);
    cadena(j, "systemd_run_path",  fr, ruta_absoluta_valida, cfg.systemd_run_path, inf);
    cadena(j, "ip_path",           fr, ruta_absoluta_valida, cfg.ip_path, inf);
    cadena(j, "backup_dir",        fr, ruta_absoluta_valida, cfg.backup_dir, inf);
    cadena(j, "log_path",          fr, ruta_absoluta_valida, cfg.log_path, inf);
    cadena(j, "forensic_log_path", fr, ruta_absoluta_valida, cfg.forensic_log_path, inf);
    cadena(j, "table_name", "empieza por letra, [A-Za-z0-9_], 1..32", tabla_nft_valida, cfg.table_name, inf);
    cadena(j, "isolate_interface", "[A-Za-z0-9_.-], 1..15, ni '.' ni '..'", interfaz_valida,
           cfg.isolate_interface, inf);
    entero(j, "rollback_timeout_sec", 30, 3600, cfg.rollback_timeout_sec, inf);
    booleano(j, "auto_isolate", cfg.auto_isolate, inf);
    real01(j, "threat_score_threshold", cfg.threat_score_threshold, inf);

    // Listas: un elemento mal formado se descarta (y se avisa); los demás se aplican.
    if (!j.contains("whitelist_ips") || !j["whitelist_ips"].is_array()) {
        inf.push_back("[CONFIG-DEFAULT] whitelist_ips ausente o no es una lista (IPv4 o IPv4/prefijo): se usa []");
    } else {
        size_t i = 0;
        for (const auto& v : j["whitelist_ips"]) {
            if (v.is_string() && ipv4_o_cidr_valida(v.get<std::string>()))
                cfg.whitelist_ips.push_back(v.get<std::string>());
            else
                inf.push_back("[CONFIG-DEFAULT] whitelist_ips[" + std::to_string(i) +
                              "] descartada: no es IPv4 ni IPv4/prefijo");
            ++i;
        }
        inf.push_back("[CONFIG] whitelist_ips=" + lista(cfg.whitelist_ips) + " (JSON)");
    }
    if (!j.contains("whitelist_ports") || !j["whitelist_ports"].is_array()) {
        inf.push_back("[CONFIG-DEFAULT] whitelist_ports ausente o no es una lista (enteros en [1, 65535]): se usa []");
    } else {
        size_t i = 0;
        for (const auto& v : j["whitelist_ports"]) {
            if (v.is_number_integer() && v.get<long long>() >= 1 && v.get<long long>() <= 65535)
                cfg.whitelist_ports.push_back(static_cast<int>(v.get<long long>()));
            else
                inf.push_back("[CONFIG-DEFAULT] whitelist_ports[" + std::to_string(i) +
                              "] descartado: no es un entero en [1, 65535]");
            ++i;
        }
        inf.push_back("[CONFIG] whitelist_ports=" + lista(cfg.whitelist_ports) + " (JSON)");
    }
    static const std::unordered_set<std::string> tipos{"ransomware", "lateral_movement", "c2_beacon"};
    if (!j.contains("auto_isolate_event_types") || !j["auto_isolate_event_types"].is_array()) {
        inf.push_back("[CONFIG-DEFAULT] auto_isolate_event_types ausente o no es una lista "
                      "(ransomware|lateral_movement|c2_beacon): se usa []");
    } else {
        size_t i = 0;
        for (const auto& v : j["auto_isolate_event_types"]) {
            if (v.is_string() && tipos.count(v.get<std::string>()))
                cfg.auto_isolate_event_types.push_back(v.get<std::string>());
            else
                inf.push_back("[CONFIG-DEFAULT] auto_isolate_event_types[" + std::to_string(i) +
                              "] descartado: no es ransomware|lateral_movement|c2_beacon");
            ++i;
        }
        inf.push_back("[CONFIG] auto_isolate_event_types=" + lista(cfg.auto_isolate_event_types) + " (JSON)");
    }
    return cfg;
}

// ── to_string ─────────────────────────────────────────────────────────────
std::string to_string(IsolateResult r) {
    switch (r) {
        case IsolateResult::OK:               return "OK";
        case IsolateResult::DRY_RUN_OK:       return "DRY_RUN_OK";
        case IsolateResult::VALIDATION_FAILED:return "VALIDATION_FAILED";
        case IsolateResult::SNAPSHOT_FAILED:  return "SNAPSHOT_FAILED";
        case IsolateResult::APPLY_FAILED:     return "APPLY_FAILED";
        case IsolateResult::ROLLBACK_OK:      return "ROLLBACK_OK";
        case IsolateResult::ROLLBACK_FAILED:  return "ROLLBACK_FAILED";
        case IsolateResult::ALREADY_ISOLATED: return "ALREADY_ISOLATED";
        case IsolateResult::NOT_ISOLATED:     return "NOT_ISOLATED";
        default:                              return "ERROR";
    }
}

// ── Constructor ───────────────────────────────────────────────────────────
NetworkIsolator::NetworkIsolator(const IsolateConfig& cfg) : cfg_(cfg) {
    try {
        fs::path log_dir = fs::path(cfg_.log_path).parent_path();
        if (!log_dir.empty()) fs::create_directories(log_dir);
    } catch (...) {}
    spdlog::info("[argus-isolate] NetworkIsolator inicializado");
    spdlog::info("[argus-isolate]   tabla:            {}", cfg_.table_name);
    spdlog::info("[argus-isolate]   nft:              {}", cfg_.nft_path);
    spdlog::info("[argus-isolate]   rollback_timeout: {}s", cfg_.rollback_timeout_sec);
}

// ── ejecutar [IRP-SIN-SHELL-D346] ─────────────────────────────────────────
// fork+execv con vector de argumentos: ningún argumento se interpreta (; | $ ` llegan literales).
std::pair<int,std::string> NetworkIsolator::ejecutar(const std::vector<std::string>& args) const {
    std::string linea;
    for (const auto& a : args) linea += (linea.empty() ? "" : " ") + a;
    spdlog::debug("[argus-isolate] CMD (execv): {}", linea);
    auto [exit_code, output] = safe_exec_with_output(args);
    if (exit_code != 0)
        spdlog::warn("[argus-isolate] CMD exit={} out={}", exit_code, output);
    return {exit_code, output};
}

// ── log_forensic ──────────────────────────────────────────────────────────
void NetworkIsolator::log_forensic(const std::string& event,
                                   const nlohmann::json& details) {
    auto ts = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
    nlohmann::json entry;
    entry["ts"]      = ts;
    entry["event"]   = event;
    entry["details"] = details;
    // TODO DAY 143: Ed25519 de cada entrada (cadena forense ADR-042)
    std::ofstream f(cfg_.forensic_log_path, std::ios::app);
    if (f.is_open()) f << entry.dump() << "\n";
    spdlog::info("[argus-isolate] FORENSIC event={} details={}",
                 event, details.dump());
}

// ── build_nft_ruleset ─────────────────────────────────────────────────────
// [IRP-SIN-SHELL-D346] table_name, whitelist_ips y whitelist_ports llegan validados de from_file;
// la interfaz, de generate_rules (interfaz_valida). Nada de lo que se escribe aquí puede cerrar
// una comilla ni abrir otra regla.
std::string NetworkIsolator::build_nft_ruleset(const std::string& interface) {
    std::ostringstream nft;
    nft << "# argus-network-isolate — tabla de aislamiento\n"
        << "# ADR-042 IRP — DAY 142\n"
        << "# NUNCA editar manualmente\n\n"
        << "table ip " << cfg_.table_name << " {\n\n"
        << "    chain ARGUS_INPUT {\n"
        << "        type filter hook input priority -100; policy drop;\n"
        << "        iifname \"lo\" accept\n"
        << "        ct state established,related accept\n";
    for (const auto& ip   : cfg_.whitelist_ips)
        nft << "        ip saddr " << ip << " accept\n";
    for (const int port   : cfg_.whitelist_ports)
        nft << "        tcp dport " << port << " accept\n";
    nft << "        iifname \"" << interface << "\" drop\n"
        << "    }\n\n"
        << "    chain ARGUS_OUTPUT {\n"
        << "        type filter hook output priority -100; policy drop;\n"
        << "        oifname \"lo\" accept\n"
        << "        ct state established,related accept\n";
    for (const auto& ip   : cfg_.whitelist_ips)
        nft << "        ip daddr " << ip << " accept\n";
    for (const int port   : cfg_.whitelist_ports)
        nft << "        tcp sport " << port << " accept\n";
    nft << "        oifname \"" << interface << "\" drop\n"
        << "    }\n}\n";
    return nft.str();
}

// ── PASO 1: snapshot ──────────────────────────────────────────────────────
IsolateResult NetworkIsolator::snapshot(std::string& backup_path_out) {
    spdlog::info("[argus-isolate] === PASO 1: snapshot del ruleset ===");
    auto ts = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
    backup_path_out = cfg_.backup_dir + "/argus-backup-" + std::to_string(ts) + ".nft";
    // Snapshot solo de argus_isolate — excluimos tablas iptables-managed (xt match incompatible)
    // Si la tabla no existe aun, backup queda vacio — rollback solo elimina tabla.
    // [IRP-SIN-SHELL-D346] antes "... > backup 2>/dev/null || true" por sh; ahora stdout -> fichero (0600)
    // con execv. Un rc != 0 (tabla inexistente) sigue sin ser error: lo decide el tamaño del fichero.
    const int rc_snap = safe_exec_with_file_out(
        {cfg_.sudo_path, cfg_.nft_path, "list", "table", "ip", cfg_.table_name}, backup_path_out);
    spdlog::debug("[argus-isolate] PASO 1: nft list table exit={}", rc_snap);
    std::error_code ec;
    auto size = fs::file_size(backup_path_out, ec);
    // Backup vacio es OK en primera ejecucion — argus_isolate aun no existe
    if (ec) {
        spdlog::error("[argus-isolate] PASO 1 FAILED: no se puede leer backup {}", backup_path_out);
        return IsolateResult::SNAPSHOT_FAILED;
    }
    spdlog::info("[argus-isolate] PASO 1 OK: backup={} ({} bytes{})",
                 backup_path_out, size, size == 0 ? " — primera ejecucion" : "");
    log_forensic("snapshot_ok", {{"path", backup_path_out}, {"size_bytes", size}, {"first_run", size == 0}});
    return IsolateResult::OK;
}

// ── PASO 2: generate_rules ────────────────────────────────────────────────
IsolateResult NetworkIsolator::generate_rules(const std::string& interface,
                                              std::string& rules_path_out) {
    spdlog::info("[argus-isolate] === PASO 2: generando reglas (iface={}) ===", interface);
    if (!interfaz_valida(interface)) {  // [IRP-SIN-SHELL-D346]
        spdlog::error("[argus-isolate] PASO 2 FAILED: interfaz no valida ([A-Za-z0-9_.-], 1..15)");
        return IsolateResult::ERROR;
    }
    auto ts = std::chrono::duration_cast<std::chrono::seconds>(
        std::chrono::system_clock::now().time_since_epoch()).count();
    rules_path_out = cfg_.backup_dir + "/argus-isolate-" + std::to_string(ts) + ".nft";
    std::ofstream f(rules_path_out);
    if (!f.is_open()) {
        spdlog::error("[argus-isolate] PASO 2 FAILED: no se puede escribir {}", rules_path_out);
        return IsolateResult::ERROR;
    }
    f << build_nft_ruleset(interface);
    f.close();
    spdlog::info("[argus-isolate] PASO 2 OK: reglas={}", rules_path_out);
    log_forensic("rules_generated", {
        {"path", rules_path_out}, {"interface", interface},
        {"whitelist_ips", cfg_.whitelist_ips},
        {"whitelist_ports", cfg_.whitelist_ports}
    });
    return IsolateResult::OK;
}

// ── PASO 3: validate_dry_run ──────────────────────────────────────────────
IsolateResult NetworkIsolator::validate_dry_run(const std::string& rules_path) {
    spdlog::info("[argus-isolate] === PASO 3: validacion en seco (nft -c) ===");
    auto [rc, out] = ejecutar({cfg_.sudo_path, cfg_.nft_path, "-c", "-f", rules_path});
    if (rc != 0) {
        spdlog::error("[argus-isolate] PASO 3 FAILED (exit={}): {}", rc, out);
        log_forensic("dry_run_failed", {{"exit_code", rc}, {"output", out}});
        return IsolateResult::VALIDATION_FAILED;
    }
    spdlog::info("[argus-isolate] PASO 3 OK: reglas validas (nft -c exit=0)");
    log_forensic("dry_run_ok", {{"rules_path", rules_path}});
    return IsolateResult::DRY_RUN_OK;
}

// ── PASO 4: apply ─────────────────────────────────────────────────────────
IsolateResult NetworkIsolator::apply(const std::string& rules_path) {
    spdlog::info("[argus-isolate] === PASO 4: aplicando aislamiento atomico ===");
    spdlog::warn("[argus-isolate] ACCION IRREVERSIBLE SIN ROLLBACK — iniciando");
    auto [rc, out] = ejecutar({cfg_.sudo_path, cfg_.nft_path, "-f", rules_path});
    if (rc != 0) {
        spdlog::error("[argus-isolate] PASO 4 FAILED (exit={}): {}", rc, out);
        log_forensic("apply_failed", {{"exit_code", rc}, {"output", out}});
        return IsolateResult::APPLY_FAILED;
    }
    spdlog::info("[argus-isolate] PASO 4 OK: aislamiento ACTIVO");
    log_forensic("apply_ok", {{"rules_path", rules_path}});
    return IsolateResult::OK;
}

// ── PASO 5: arm_rollback_timer ────────────────────────────────────────────
IsolateResult NetworkIsolator::arm_rollback_timer(const std::string& backup_path) {
    spdlog::info("[argus-isolate] === PASO 5: armando timer rollback ({}s) ===",
                 cfg_.rollback_timeout_sec);
    // systemd-run: timer de rollback automatico si nadie confirma el aislamiento
    // Limpiar timer anterior si existe (idempotente; un rc != 0 aquí no es error)
    // [IRP-SIN-SHELL-D346] antes "2>/dev/null || true" por sh: safe_exec descarta la salida y el rc.
    (void)safe_exec({cfg_.sudo_path, cfg_.systemctl_path, "stop", "argus-rollback-timer.timer"});
    (void)safe_exec({cfg_.sudo_path, cfg_.systemctl_path, "reset-failed", "argus-rollback-timer.timer"});

    std::vector<std::string> timer_cmd{
        cfg_.sudo_path, cfg_.systemd_run_path,
        "--on-active=" + std::to_string(cfg_.rollback_timeout_sec) + "s",
        "--unit=argus-rollback-timer",
        "/usr/local/bin/argus-network-isolate", "rollback", "--backup", backup_path};
    // [IRP-SIN-SHELL-D346] el rollback programado lee el mismo JSON (su backup_dir valida la copia)
    if (ruta_absoluta_valida(cfg_.config_path)) {
        timer_cmd.push_back("--config");
        timer_cmd.push_back(cfg_.config_path);
    }

    auto [rc, out] = ejecutar(timer_cmd);
    if (rc != 0) {
        spdlog::warn("[argus-isolate] PASO 5 WARN: systemd-run fallido ({}): {}", rc, out);
        spdlog::warn("[argus-isolate]   rollback manual requerido: argus-network-isolate rollback --backup {}", backup_path);
        log_forensic("rollback_timer_failed", {
            {"timeout_sec", cfg_.rollback_timeout_sec},
            {"backup_path", backup_path},
            {"error", out}
        });
        // No es fatal — el aislamiento sigue activo, solo sin timer automatico
        return IsolateResult::OK;
    }

    spdlog::info("[argus-isolate] PASO 5 OK: timer rollback armado ({}s)", cfg_.rollback_timeout_sec);
    spdlog::info("[argus-isolate]   backup: {}", backup_path);
    spdlog::info("[argus-isolate]   unidad: argus-rollback-timer");
    log_forensic("rollback_timer_armed", {
        {"timeout_sec", cfg_.rollback_timeout_sec},
        {"backup_path", backup_path},
        {"systemd_unit", "argus-rollback-timer"}
    });
    return IsolateResult::OK;
}

// ── PASO 6: rollback ──────────────────────────────────────────────────────
IsolateResult NetworkIsolator::rollback(const std::string& backup_path) {
    spdlog::info("[argus-isolate] === PASO 6: rollback desde {} ===", backup_path);
    // [IRP-SIN-SHELL-D346] solo una copia de este backup_dir con el nombre que escribe snapshot():
    // antes cualquier ruta llegaba a "sudo nft -f".
    if (!backup_valido(cfg_, backup_path)) {
        spdlog::error("[argus-isolate] PASO 6 FAILED: copia no valida (se espera {}/argus-backup-<digitos>.nft)",
                      cfg_.backup_dir);
        log_forensic("rollback_rechazado", {{"backup_path", backup_path}});
        return IsolateResult::ROLLBACK_FAILED;
    }
    (void)safe_exec({cfg_.sudo_path, cfg_.nft_path, "delete", "table", "ip", cfg_.table_name});  // antes "|| true"
    // Las tablas nat/filter de iptables-nft persisten solas — no restaurar.
    // Solo restauramos argus_isolate si el backup tiene contenido propio.
    if (!backup_path.empty() && fs::exists(backup_path)) {
        std::error_code ec;
        auto sz = fs::file_size(backup_path, ec);
        if (!ec && sz > 10) {
            auto [rc_r, out_r] = ejecutar({cfg_.sudo_path, cfg_.nft_path, "-f", backup_path});
            if (rc_r != 0)
                spdlog::warn("[argus-isolate] PASO 6 WARN: restauracion backup (ignorada): {}", out_r);
        } else {
            spdlog::info("[argus-isolate] PASO 6: backup vacio — solo tabla eliminada");
        }
    }
    spdlog::info("[argus-isolate] PASO 6 OK: rollback completado");
    log_forensic("rollback_ok", {{"backup_path", backup_path}});
    return IsolateResult::ROLLBACK_OK;
}

// ── emergency_link_down ───────────────────────────────────────────────────
IsolateResult NetworkIsolator::emergency_link_down(const std::string& interface) {
    spdlog::error("[argus-isolate] FALLBACK EMERGENCIA: ip link set {} down", interface);
    if (!interfaz_valida(interface)) {  // [IRP-SIN-SHELL-D346]
        spdlog::error("[argus-isolate] FALLBACK: interfaz no valida, no se ejecuta nada");
        return IsolateResult::ERROR;
    }
    log_forensic("emergency_link_down", {{"interface", interface}});
    auto [rc, out] = ejecutar({cfg_.sudo_path, cfg_.ip_path, "link", "set", interface, "down"});
    return rc == 0 ? IsolateResult::OK : IsolateResult::ERROR;
}

// ── status ────────────────────────────────────────────────────────────────
bool NetworkIsolator::is_isolated() const {
    // [IRP-SIN-SHELL-D346] antes "2>/dev/null" por sh; ahora stderr va a la salida capturada, pero
    // con la tabla inexistente nft sale con rc != 0 y el resultado es el mismo (false).
    auto [rc, out] = ejecutar({cfg_.nft_path, "list", "table", "ip", cfg_.table_name});
    return rc == 0 && !out.empty();
}

IsolateResult NetworkIsolator::status() {
    bool isolated = is_isolated();
    spdlog::info("[argus-isolate] STATUS: {}",
        isolated ? "ISOLATED (tabla argus_isolate activa)" : "NORMAL (sin aislamiento)");
    return isolated ? IsolateResult::ALREADY_ISOLATED : IsolateResult::NOT_ISOLATED;
}

} // namespace argus::irp
