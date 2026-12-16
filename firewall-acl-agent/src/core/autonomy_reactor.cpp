// ============================================================================
// autonomy_reactor.cpp — DEBT-FIREWALL-DENY-SELECTIVE-001 (DAY 155)
// [SAFEEXEC-002-D347] DEBT-AUTONOMY-REACTOR-SAFEEXEC-002: iptables por fork+execv, sin shell.
// ============================================================================
#include "firewall/autonomy_reactor.hpp"
#include "argus/safe_exec.hpp"   // [SAFEEXEC-002-D347] fork+execv sin shell (common/include)
#include <initializer_list>
#include <iostream>

namespace mldefender::firewall {

std::string unir_argv(const IptablesArgv& argv) {
    std::string s;
    for (const auto& a : argv) {
        if (!s.empty()) s += ' ';
        s += a;
    }
    return s;
}

int ejecutar_sin_shell(const IptablesArgv& argv) {
    // [SAFEEXEC-002-D347] antes std::system(cmd) con la orden pegada (sh -c; CWE-78 mitigada solo en la
    // frontera de config, con un nosemgrep interino desde DAY190). Ahora cada argumento llega tal cual a
    // execv. La salida se recoge y, si la orden falla, va al log con la orden y el código de salida.
    const auto [rc, salida] = safe_exec_with_output(argv);
    if (rc != 0) {
        std::cerr << "[autonomy_reactor] rc=" << rc << ": " << unir_argv(argv);
        if (!salida.empty()) {
            std::cerr << " → " << salida;
            if (salida.back() != '\n') std::cerr << '\n';
        } else {
            std::cerr << '\n';
        }
    }
    return rc;
}

namespace {
    // iptables + sus argumentos, como argv.
    IptablesArgv ipt(std::initializer_list<std::string> args) {
        IptablesArgv a{FirewallAutonomyReactor::IPTABLES_BIN};
        a.insert(a.end(), args);
        return a;
    }
} // namespace

FirewallAutonomyReactor::FirewallAutonomyReactor(
            std::vector<std::string> whitelist_cidrs,
            bool dry_run,
            IptablesExecutor executor)
        : dry_run_(dry_run)
        , executor_(executor ? std::move(executor) : IptablesExecutor(ejecutar_sin_shell))
        , whitelist_cidrs_(std::move(whitelist_cidrs))
{
    if (whitelist_cidrs_.empty()) {
        throw std::invalid_argument(
            "[FirewallAutonomyReactor] whitelist_cidrs vacío — "
            "operación rechazada. Especifique al menos un CIDR "
            "en firewall.json[\"autonomy\"][\"whitelist_cidrs\"]."
        );
    }
}

// ── run(): exec con soporte dry_run unificado ────────────────────────────────
int FirewallAutonomyReactor::run(const IptablesArgv& argv) {
    if (dry_run_) {
        std::cerr << "[autonomy_reactor] DRY-RUN: " << unir_argv(argv) << "\n";
        return 0;
    }
    return exec(argv);
}

void FirewallAutonomyReactor::set_mode(FirewallAutonomyMode new_mode) {
    const auto old_mode = mode_.exchange(new_mode, std::memory_order_acq_rel);
    if (old_mode == new_mode) return;

    std::cerr << "[autonomy_reactor] modo: "
              << autonomy_mode_str(old_mode) << " → "
              << autonomy_mode_str(new_mode) << "\n";

    switch (new_mode) {
        case FirewallAutonomyMode::AUTONOMOUS:
            // [VAULT-VIGIA-D358] decisión de Alonso DAY358: que caiga Vault no es un ataque; se avisa y no se corta nada
            std::cerr << "[autonomy_reactor] AVISO: Vault no responde y se sigue con las claves ya cargadas; "
                         "no se corta ninguna conexión\n";
            break;
        case FirewallAutonomyMode::DEGRADED:
            if (!deny_active_.load()) apply_default_deny();
            break;
        case FirewallAutonomyMode::NORMAL:
            if (deny_active_.load()) lift_default_deny();
            break;
    }
}

void FirewallAutonomyReactor::apply_default_deny() {
    const std::string ch = CHAIN_NAME;
    // Sin shell, el comentario es un argumento más y va sin comillas.

    // ── 1. Limpiar cadena preexistente (idempotencia ante restart) ───────────
    // Estos comandos pueden fallar legítimamente si la cadena no existe — OK.
    run(ipt({"-D", "INPUT", "-j", ch}));
    run(ipt({"-F", ch}));
    run(ipt({"-X", ch}));

    // ── 2. Crear cadena fresca ───────────────────────────────────────────────
    if (run(ipt({"-N", ch})) != 0 && !dry_run_) {
        std::cerr << "[autonomy_reactor] ERROR: no se pudo crear cadena "
                  << ch << " — default-deny NO activado\n";
        return;
    }

    // ── 3. Loopback — siempre ACCEPT ─────────────────────────────────────────
    run(ipt({"-A", ch, "-i", "lo", "-j", "ACCEPT",
             "-m", "comment", "--comment", COMMENT_LO}));

    // ── 4. Conexiones establecidas / relacionadas ─────────────────────────────
    run(ipt({"-A", ch, "-m", "conntrack", "--ctstate", "ESTABLISHED,RELATED", "-j", "ACCEPT",
             "-m", "comment", "--comment", COMMENT_ESTABLISHED}));

    // ── 5. Subredes permitidas (whitelist desde JSON) ─────────────────────────
    for (const auto& cidr : whitelist_cidrs_) {
        run(ipt({"-A", ch, "-s", cidr, "-j", "ACCEPT",
                 "-m", "comment", "--comment", COMMENT_PERMIT}));
    }

    // ── 6. DROP final — garantizado último por estructura de cadena ───────────
    run(ipt({"-A", ch, "-j", "DROP",
             "-m", "comment", "--comment", COMMENT_DENY}));

    // ── 7. Enganchar cadena en INPUT posición 1 ───────────────────────────────
    const int rc = run(ipt({"-I", "INPUT", "1", "-j", ch}));
    if (rc == 0 || dry_run_) {
        deny_active_.store(true);
        std::cerr << "[autonomy_reactor] WARN: default-deny ACTIVADO"
                     " (modo autónomo) — whitelist="
                  << whitelist_cidrs_.size() << " CIDRs\n";
    } else {
        std::cerr << "[autonomy_reactor] ERROR: no se pudo activar cadena"
                     " en INPUT — rollback\n";
        run(ipt({"-F", ch}));
        run(ipt({"-X", ch}));
    }
}

void FirewallAutonomyReactor::lift_default_deny() {
    const std::string ch = CHAIN_NAME;

    // Orden crítico: retirar salto primero, luego vaciar, luego eliminar.
    const int rc1 = run(ipt({"-D", "INPUT", "-j", ch}));
    const int rc2 = run(ipt({"-F", ch}));
    const int rc3 = run(ipt({"-X", ch}));

    if (rc1 != 0 && !dry_run_)
        std::cerr << "[autonomy_reactor] WARN: salto INPUT→" << ch
                  << " no encontrado (¿ya retirado?)\n";
    if ((rc2 != 0 || rc3 != 0) && !dry_run_)
        std::cerr << "[autonomy_reactor] WARN: limpieza parcial de cadena "
                  << ch << "\n";

    // Siempre marcamos deny_active_ = false — hemos hecho lo posible.
    deny_active_.store(false);
    std::cerr << "[autonomy_reactor] INFO: default-deny RETIRADO (modo normal)\n";
}

int FirewallAutonomyReactor::exec(const IptablesArgv& argv) {
    return executor_(argv);
}

} // namespace mldefender::firewall
