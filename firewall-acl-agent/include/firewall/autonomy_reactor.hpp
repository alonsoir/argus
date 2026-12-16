#pragma once
// ============================================================================
// autonomy_reactor.hpp — DEBT-FIREWALL-DENY-SELECTIVE-001 (DAY 155)
// ============================================================================
// CORRECCIÓN P0: la regla anterior (-I INPUT 1 -j DROP) bloqueaba loopback,
// sesiones activas y subredes clínicas. Ahora se usa cadena dedicada
// "argus-autonomy" con whitelist OBLIGATORIA desde firewall.json.
//
// [VAULT-VIGIA-D358] AUTONOMOUS (Vault caído, claves válidas) solo avisa: no corta nada (decisión de Alonso DAY358).
//
// Apply (DEGRADED):
//   iptables -N argus-autonomy
//   iptables -A argus-autonomy -i lo -j ACCEPT              [argus-autonomy-lo]
//   iptables -A argus-autonomy -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
//   iptables -A argus-autonomy -s <cidr> -j ACCEPT          [argus-autonomy-permit] × N
//   iptables -A argus-autonomy -j DROP                      [argus-autonomy-deny]
//   iptables -I INPUT 1 -j argus-autonomy
//
// Lift (NORMAL):
//   iptables -D INPUT -j argus-autonomy
//   iptables -F argus-autonomy
//   iptables -X argus-autonomy
//
// whitelist_cidrs viene SIEMPRE de firewall.json["autonomy"]["whitelist_cidrs"].
// Constructor lanza std::invalid_argument si el vector está vacío.
// ============================================================================
#include <atomic>
#include <functional>
#include <stdexcept>
#include <string>
#include <vector>

namespace mldefender::firewall {

enum class FirewallAutonomyMode {
    NORMAL,      // Vault OK — reglas normales
    AUTONOMOUS,  // Vault KO, cache válida — solo aviso (DAY358)
    DEGRADED,    // Tampering/revocación — fail-closed total
};

inline const char* autonomy_mode_str(FirewallAutonomyMode m) {
    switch (m) {
        case FirewallAutonomyMode::NORMAL:     return "NORMAL";
        case FirewallAutonomyMode::AUTONOMOUS: return "AUTONOMOUS";
        case FirewallAutonomyMode::DEGRADED:   return "DEGRADED";
    }
    return "UNKNOWN";
}

// [SAFEEXEC-002-D347] Una orden de iptables es un argv: cada elemento llega tal cual a execv, sin
// shell. Antes era una cadena para std::system() (sh -c); un argumento ya no puede partirse en dos
// ni encadenar otra orden, y los comentarios van sin comillas (no hay shell que las quite).
using IptablesArgv     = std::vector<std::string>;
using IptablesExecutor = std::function<int(const IptablesArgv&)>;

// La orden unida con espacios, solo para el log (DRY-RUN y errores); nunca se ejecuta así.
std::string unir_argv(const IptablesArgv& argv);

// Ejecutor por defecto: fork+execv sin shell (safe_exec_with_output de common/). Devuelve el código
// de salida (-1 si fork/execv no pudieron; 127 si el binario no existe). Si no es 0, escribe en
// std::cerr la orden, el código y la salida recogida (stdout+stderr): no se pierde nada.
int ejecutar_sin_shell(const IptablesArgv& argv);

class FirewallAutonomyReactor {
public:
    // ── Identificadores de cadena y comentarios ──────────────────────────────
    static constexpr const char* CHAIN_NAME          = "argus-autonomy";
    static constexpr const char* RULE_COMMENT        = "argus-autonomy-deny"; // compat DAY 154
    static constexpr const char* COMMENT_LO          = "argus-autonomy-lo";
    static constexpr const char* COMMENT_ESTABLISHED = "argus-autonomy-established";
    static constexpr const char* COMMENT_PERMIT      = "argus-autonomy-permit";
    static constexpr const char* COMMENT_DENY        = "argus-autonomy-deny";
    // Ruta absoluta (execv no busca en el PATH); la misma que usa iptables_wrapper.cpp.
    static constexpr const char* IPTABLES_BIN        = "/usr/sbin/iptables";

    // whitelist_cidrs es OBLIGATORIO — vacío lanza std::invalid_argument.
    // Sin defaults: quien construye este objeto debe haber leído firewall.json.
    explicit FirewallAutonomyReactor(
        std::vector<std::string> whitelist_cidrs,
        bool             dry_run  = false,
        IptablesExecutor executor = nullptr
    );

    void set_mode(FirewallAutonomyMode mode);

    FirewallAutonomyMode current_mode() const noexcept {
        return mode_.load(std::memory_order_acquire);
    }
    bool is_deny_active() const noexcept { return deny_active_.load(); }

    const std::vector<std::string>& whitelist_cidrs() const noexcept {
        return whitelist_cidrs_;
    }

private:
    void apply_default_deny();
    void lift_default_deny();
    int  exec(const IptablesArgv& argv);
    int  run(const IptablesArgv& argv);

    std::atomic<FirewallAutonomyMode> mode_{FirewallAutonomyMode::NORMAL};
    std::atomic<bool>                 deny_active_{false};
    bool                              dry_run_;
    IptablesExecutor                  executor_;
    std::vector<std::string>          whitelist_cidrs_;
};

} // namespace mldefender::firewall