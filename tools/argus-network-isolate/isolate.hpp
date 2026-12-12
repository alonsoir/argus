#pragma once
// argus-network-isolate — ADR-042 Incident Response Protocol
// Aislamiento de red transaccional via nftables
// Via Appia Quality — DAY 142
// Authors: Alonso Isidoro Roman + Claude (Anthropic)
//
// [IRP-SIN-SHELL-D346] Ninguna orden pasa por una shell: todas van por safe_exec (fork+execv,
// common/include/argus/safe_exec.hpp) con un vector de argumentos. Cada campo del JSON se valida
// al cargarlo (el JSON es la ley): un campo ausente, de otro tipo o fuera de su formato se
// sustituye por su defecto y se avisa con [CONFIG-DEFAULT]; los aplicados se escriben con
// [CONFIG]. Los defectos del código son los valores de config/isolate.json.

#include <string>
#include <vector>
#include <nlohmann/json.hpp>
#include <spdlog/spdlog.h>

namespace argus::irp {

struct IsolateConfig {
    std::string nft_path          = "/usr/sbin/nft";
    std::string sudo_path         = "/usr/bin/sudo";          // [IRP-SIN-SHELL-D346]
    std::string systemctl_path    = "/usr/bin/systemctl";     // [IRP-SIN-SHELL-D346]
    std::string systemd_run_path  = "/usr/bin/systemd-run";   // [IRP-SIN-SHELL-D346]
    std::string ip_path           = "/usr/sbin/ip";           // [IRP-SIN-SHELL-D346]
    std::string backup_dir        = "/run/argus/irp";  // DEBT-IRP-BACKUP-DIR-001
    std::string table_name        = "argus_isolate";
    std::string log_path          = "/var/log/argus/network-isolate.log";
    std::string forensic_log_path = "/var/log/argus/network-isolate-forensic.jsonl";
    int         rollback_timeout_sec = 300;
    std::vector<std::string> whitelist_ips;
    std::vector<int>         whitelist_ports;
    // [D354] DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001: el valor de config/isolate.json (DEBT-IRP-AUTOISO-FALSE-001).
    bool                     auto_isolate           = false;
    double                   threat_score_threshold = 0.95;
    std::vector<std::string> auto_isolate_event_types;
    std::string              isolate_interface      = "eth0";

    // [IRP-SIN-SHELL-D346] fichero del que se cargó (se pasa al rollback programado) y una línea por
    // campo con el valor aplicado y su origen; main() las escribe en el log en cuanto lo abre.
    std::string              config_path;
    std::vector<std::string> informe;

    static IsolateConfig from_file(const std::string& path);
};

// [IRP-SIN-SHELL-D346] Validadores (lista blanca; complejidad lineal en la longitud).
// Interfaz: [A-Za-z0-9_.-], 1..15 caracteres (IFNAMSIZ-1), ni "." ni "..".
bool interfaz_valida(const std::string& s);
// Tabla de nftables: empieza por letra; [A-Za-z0-9_], 1..32 caracteres.
bool tabla_nft_valida(const std::string& s);
// Ruta absoluta sin "..", sin "//" y solo [A-Za-z0-9_.-/], 2..4096 caracteres.
bool ruta_absoluta_valida(const std::string& s);
// IPv4 o IPv4/prefijo (la tabla es "ip": IPv6 no vale).
bool ipv4_o_cidr_valida(const std::string& s);
// Copia de seguridad que puede restaurar el rollback: exactamente
// <backup_dir>/argus-backup-<1..20 dígitos>.nft. Vacía = sin copia (solo se borra la tabla).
bool backup_valido(const IsolateConfig& cfg, const std::string& ruta);

enum class IsolateResult {
    OK, DRY_RUN_OK, VALIDATION_FAILED, SNAPSHOT_FAILED,
    APPLY_FAILED, ROLLBACK_OK, ROLLBACK_FAILED,
    ALREADY_ISOLATED, NOT_ISOLATED, ERROR
};

std::string to_string(IsolateResult r);

class NetworkIsolator {
public:
    explicit NetworkIsolator(const IsolateConfig& cfg);

    IsolateResult snapshot(std::string& backup_path_out);
    IsolateResult generate_rules(const std::string& interface,
                                 std::string& rules_path_out);
    IsolateResult validate_dry_run(const std::string& rules_path);
    IsolateResult apply(const std::string& rules_path);
    IsolateResult arm_rollback_timer(const std::string& backup_path);
    IsolateResult rollback(const std::string& backup_path);
    IsolateResult emergency_link_down(const std::string& interface);
    IsolateResult status();
    bool is_isolated() const;

private:
    IsolateConfig cfg_;
    // [IRP-SIN-SHELL-D346] antes run_cmd(string) por popen (sh -c); ahora execv con argumentos.
    std::pair<int,std::string> ejecutar(const std::vector<std::string>& args) const;
    void log_forensic(const std::string& event, const nlohmann::json& details);
    std::string build_nft_ruleset(const std::string& interface);
};

} // namespace argus::irp
