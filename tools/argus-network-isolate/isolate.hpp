#pragma once
// argus-network-isolate — ADR-042 Incident Response Protocol
// Aislamiento de red transaccional via nftables
// Via Appia Quality — DAY 142
// Authors: Alonso Isidoro Roman + Claude (Anthropic)
//
// [IRP-SIN-SHELL-D346] Ninguna orden pasa por una shell: todas van por safe_exec (fork+execv,
// common/include/argus/safe_exec.hpp) con un vector de argumentos.
// [IRP-CARGADOR-D355] IsolateConfig, su lectura de isolate.json y los validadores están en
// common/include/argus/irp_config.hpp: los comparte con el firewall (DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001).
// Allí se explica qué campos no toman como defecto el valor de config/isolate.json y por qué.

#include <string>
#include <vector>
#include <nlohmann/json.hpp>
#include <spdlog/spdlog.h>
#include "argus/irp_config.hpp"

namespace argus::irp {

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
