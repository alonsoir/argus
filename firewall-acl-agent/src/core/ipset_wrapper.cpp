//===----------------------------------------------------------------------===//
// ML Defender - Firewall ACL Agent
// ipset_wrapper.cpp - System Commands Implementation
//
// Design Decision: Use system ipset commands instead of C API
// Rationale:
//   - ipset CLI commands are professionally optimized
//   - Automatic benefits from ipset version upgrades
//   - Simple, maintainable, auditable
//   - Batch operations (ipset restore) are equally fast
//   - "Don't reinvent the wheel" - Via Appia Quality
//
// Performance: ipset restore is THE optimal way for batch operations
//===----------------------------------------------------------------------===//

#include "firewall/ipset_wrapper.hpp"
#include "firewall/set_name_validator.hpp"
#include "firewall/comment_validator.hpp"
#include "argus/ip_cidr_validator.hpp"
#include "argus/safe_exec.hpp"   // [SAFE-EXEC-COMMON-D346] common/include
#include <cstring>
#include <cctype>
#include <sstream>
#include <fstream>
#include <regex>
#include <arpa/inet.h>
#include <iostream>
#include <sys/socket.h>
#include <unistd.h>

namespace mldefender::firewall {

//===----------------------------------------------------------------------===//
// PIMPL Implementation - Minimal (no libipset needed)
//===----------------------------------------------------------------------===//

struct IPSetWrapper::Impl {
    // No state needed - all operations via system commands
    Impl() = default;
    ~Impl() = default;
};

//===----------------------------------------------------------------------===//
// Constructor / Destructor
//===----------------------------------------------------------------------===//

IPSetWrapper::IPSetWrapper()
    : impl_(std::make_unique<Impl>()) {
}

IPSetWrapper::~IPSetWrapper() = default;

//===----------------------------------------------------------------------===//
// Helper Functions
//===----------------------------------------------------------------------===//

// H-2 DAY189: ipset vive en /sbin (no en PATH de usuario). execv NO usa PATH → ruta absoluta.
static constexpr const char* kIpsetBin = "/sbin/ipset";

const char* IPSetWrapper::type_to_string(IPSetType type) {
    switch (type) {
        case IPSetType::HASH_IP:      return "hash:ip";
        case IPSetType::HASH_NET:     return "hash:net";
        case IPSetType::HASH_IP_PORT: return "hash:ip,port";
        case IPSetType::HASH_NET_IFACE: return "hash:net,iface";  // [PROTEGIDOS-MANIFIESTO-D318]
        case IPSetType::HASH_IP_MAC:    return "hash:ip,mac";     // [PROTEGIDOS-ANTISPOOF-D320]
    }
    return "hash:ip";
}

const char* IPSetWrapper::family_to_string(IPSetFamily family) {
    switch (family) {
        case IPSetFamily::INET:  return "inet";
        case IPSetFamily::INET6: return "inet6";
    }
    return "inet";
}

// [H-2 DAY188 is_valid_ip hardened] — lógica MOVIDA a argus/ip_cidr_validator.hpp (common/include)
// (DAY190, DEBT-AUTONOMY-REACTOR-CWE78-001). Este método es ahora un alias de
// compatibilidad de la API pública; la implementación y su modelo de amenaza viven
// en el header compartido. NO BORRAR este marcador (idempotencia del parche).
bool IPSetWrapper::is_valid_ip(const std::string& ip) const { return ::argus::is_valid_ip_cidr(ip); }

//===----------------------------------------------------------------------===//
// System Command Execution
//===----------------------------------------------------------------------===//

// execute_command ELIMINADA (H-2 DAY189): toda ejecución pasa por safe_exec* (sin shell).

//===----------------------------------------------------------------------===//
// Set Management
//===----------------------------------------------------------------------===//

IPSetResult<void> IPSetWrapper::create_set(const IPSetConfig& config) {
    std::lock_guard<std::mutex> lock(mutex_);

    // Check if set already exists (use unlocked version - we already have the lock)
    if (set_exists_unlocked(config.name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::SET_ALREADY_EXISTS,
            "Set '" + config.name + "' already exists"
        });
    }

    // H-2 DAY189: validar nombre antes de construir argv (sin shell).
    if (!is_valid_set_name(config.name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,
            "Invalid set name: '" + config.name + "'"
        });
    }

    // Build ipset create argv (token a token, NUNCA concatenado en shell).
    std::vector<std::string> args = {
        kIpsetBin, "create", config.name, type_to_string(config.type),
        "family", family_to_string(config.family),
        "hashsize", std::to_string(config.hashsize),
        "maxelem", std::to_string(config.maxelem)
    };
    if (config.timeout > 0) {
        args.push_back("timeout");
        args.push_back(std::to_string(config.timeout));
    }
    if (config.counters) {
        args.push_back("counters");
    }
    if (config.comment) {
        args.push_back("comment");
    }
    // [ARGUS-CADENA-D301] medido DAY301: ipset 7.17 rechaza 'netmask' en hash:net (rc 2). Solo hash:ip, y solo si < 32.
    if (config.type == IPSetType::HASH_IP && config.netmask < 32) {
        args.push_back("netmask");
        args.push_back(std::to_string(config.netmask));
    }

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " create "
                  << config.name << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec(args);
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to create set"
        });
    }
    return IPSetResult<void>();
}

IPSetResult<void> IPSetWrapper::destroy_set(const std::string& set_name) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!is_valid_set_name(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,
            "Invalid set name: '" + set_name + "'"
        });
    }

    if (!set_exists_unlocked(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::SET_NOT_FOUND,
            "Set '" + set_name + "' does not exist"
        });
    }

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " destroy "
                  << set_name << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec({kIpsetBin, "destroy", set_name});
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to destroy set"
        });
    }
    return IPSetResult<void>();
}

bool IPSetWrapper::set_exists_unlocked(const std::string& set_name) const {
    // Internal version - assumes caller already holds mutex_
    // NO lock here
    // H-2 DAY189: nombre inválido → el set no puede existir. Sin shell.
    if (!is_valid_set_name(set_name)) {
        return false;
    }
    int ret = safe_exec({kIpsetBin, "list", set_name, "-n"});
    return (ret == 0);
}

bool IPSetWrapper::set_exists(const std::string& set_name) const {
    std::lock_guard<std::mutex> lock(mutex_);
    return set_exists_unlocked(set_name);
}

std::vector<std::string> IPSetWrapper::list_sets() const {
    std::lock_guard<std::mutex> lock(mutex_);

    std::vector<std::string> sets;

    auto [ret, output] = safe_exec_with_output({kIpsetBin, "list", "-n"});
    if (ret != 0) {
        return sets;
    }

    std::istringstream iss(output);
    std::string line;
    while (std::getline(iss, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (!line.empty()) {
            sets.push_back(line);
        }
    }

    return sets;
}

IPSetResult<void> IPSetWrapper::flush_set(const std::string& set_name) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!is_valid_set_name(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,
            "Invalid set name: '" + set_name + "'"
        });
    }

    if (!set_exists_unlocked(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::SET_NOT_FOUND,
            "Set '" + set_name + "' does not exist"
        });
    }

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " flush "
                  << set_name << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec({kIpsetBin, "flush", set_name});
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to flush set"
        });
    }
    return IPSetResult<void>();
}

//===----------------------------------------------------------------------===//
// Batch Operations - THE CRITICAL HOT PATH
//===----------------------------------------------------------------------===//

IPSetResult<void> IPSetWrapper::add_batch(
    const std::string& set_name,
    const std::vector<IPSetEntry>& entries
) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (entries.empty()) {
        return IPSetResult<void>();
    }

	if (!is_valid_set_name(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,  // ¿hay un código mejor? ver nota
            "Invalid set name (rejected by allowlist): '" + set_name + "'"
        });
    }

    // [DRYRUN-ADD-BATCH-D302] en dry_run no se consulta el kernel: el set no se crea en dry_run, y antes
    // esto hacia fallar TODO flush en dry_run (SET_NOT_FOUND) aunque la validacion fuera correcta.
    if (!m_dry_run && !set_exists_unlocked(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::SET_NOT_FOUND,
            "Set '" + set_name + "' does not exist"
        });
    }

    // Validate and build restore input
    std::ostringstream restore_input;
    std::vector<std::string> failed_ips;
    std::vector<std::string> failed_comments;

    for (const auto& entry : entries) {
        if (!is_valid_ip(entry.ip)) {
            failed_ips.push_back(entry.ip);
            continue;
        }

        // DAY191 H-2 NÚCLEO 2: comment con \n/"/\ -> inyección en 'ipset restore' (CWE-93)
        if (entry.comment && !is_valid_comment(*entry.comment)) {
            failed_comments.push_back(entry.ip);
            continue;
        }

        restore_input << "add " << set_name << " " << entry.ip;

        if (entry.timeout) {
            // DAY277-NEVER-PERMANENT: 'timeout 0' = PERMANENTE en ipset, y un
            // valor > kIpsetMaxTimeoutSec tumba el 'restore' entero. Cinturon:
            // ningun camino automatico deja una IP bloqueada para siempre.
            // El drop permanente es una accion MANUAL del admin, por otro camino.
            uint32_t t = *entry.timeout;
            if (t == 0 || t > kIpsetMaxTimeoutSec) {
                std::cerr << "[WARN][ipset_wrapper] add_batch: timeout fuera de [1, "
                          << kIpsetMaxTimeoutSec << "] (nunca permanente) ip=" << entry.ip
                          << " requested=" << *entry.timeout
                          << " applied=" << kIpsetMaxTimeoutSec << std::endl;
                t = kIpsetMaxTimeoutSec;
            }
            restore_input << " timeout " << t;
        }

        if (entry.comment) {
            // DAY191 H-2: comment ya validado por is_valid_comment (sin \n/"/\).
            // NO escapar: '"' es delimitador del tokenizer de 'ipset restore', no un
            // carácter embebible -- escapar dejaría basura. Whitelist fail-fast arriba.
            restore_input << " comment \"" << *entry.comment << "\"";
        }

        restore_input << "\n";
    }

    if (!failed_ips.empty()) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_IP_FORMAT,
            "Some IPs have invalid format",
            failed_ips
        });
    }

    if (!failed_comments.empty()) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_COMMENT,
            "Some comments rejected (CWE-93 ipset restore newline/quote injection)",
            failed_comments
        });
    }

    // [DRYRUN-ADD-BATCH-D302] dry_run: validacion ya hecha (set, IPs, comentarios, timeout). No se escribe el
    // fichero temporal (/run/argus/irp puede no existir o no ser escribible) ni se toca el kernel: se imprimen
    // las ordenes y se devuelve exito. Limite de detalle de log (no de comportamiento).
    if (m_dry_run) {
        constexpr size_t kDryRunDetalleMax = 20;
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " restore -exist (" << entries.size()
                  << " entradas, set " << set_name << ")" << std::endl;
        std::istringstream ordenes(restore_input.str());
        std::string linea;
        size_t n = 0;
        while (std::getline(ordenes, linea)) {
            if (n++ < kDryRunDetalleMax) {
                std::cout << "[DRY-RUN]   " << linea << std::endl;
            }
        }
        if (n > kDryRunDetalleMax) {
            std::cout << "[DRY-RUN]   ... (+" << (n - kDryRunDetalleMax) << " ordenes)" << std::endl;
        }
        return IPSetResult<void>();
    }

    // Write to temporary file
    const char* tmpfile = "/run/argus/irp/ipset_restore.tmp";  // DEBT-IRP-IPSET-TMP-001
    std::ofstream outfile(tmpfile);
    if (!outfile) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Failed to create temporary restore file"
        });
    }
    outfile << restore_input.str();
    outfile.close();

    // Execute ipset restore (SINGLE SYSCALL for entire batch)
    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin
                  << " restore -exist < " << tmpfile << std::endl;
        return IPSetResult<void>();
    }
    // HOTFIX-IPSET-ADD-EXIST-001: sin -exist, ipset restore rechaza
    // el add de una IP que ya es miembro del set (p.ej. reincidencia:
    // la misma IP vuelve a aparecer antes de que expire su timeout
    // previo). Con -exist, el add sobre un elemento existente
    // ACTUALIZA su timeout/comment en vez de fallar. delete_batch()
    // ya usaba -exist; add_batch() se equipara aqui.
    int ret = safe_exec_with_file_in({kIpsetBin, "restore", "-exist"}, tmpfile);
    std::remove(tmpfile);
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Batch add failed (ipset restore exit=" + std::to_string(ret) + ")"
        });
    }
    return IPSetResult<void>();
}

IPSetResult<void> IPSetWrapper::delete_batch(
    const std::string& set_name,
    const std::vector<std::string>& ips
) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (ips.empty()) {
        return IPSetResult<void>();
    }

	if (!is_valid_set_name(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,  // ¿hay un código mejor? ver nota
            "Invalid set name (rejected by allowlist): '" + set_name + "'"
        });
    }

    if (!set_exists_unlocked(set_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::SET_NOT_FOUND,
            "Set '" + set_name + "' does not exist"
        });
    }

    // Build restore input for deletions
    std::ostringstream restore_input;
    std::vector<std::string> failed_ips;

    for (const auto& ip : ips) {
        if (!is_valid_ip(ip)) {
            failed_ips.push_back(ip);
            continue;
        }

        restore_input << "del " << set_name << " " << ip << "\n";
    }

    if (!failed_ips.empty()) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_IP_FORMAT,
            "Some IPs have invalid format",
            failed_ips
        });
    }

    const char* tmpfile = "/run/argus/irp/ipset_delete.tmp";  // DEBT-IRP-IPSET-TMP-001
    std::ofstream outfile(tmpfile);
    if (!outfile) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Failed to create temporary restore file"
        });
    }
    outfile << restore_input.str();
    outfile.close();

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin
                  << " restore -exist < " << tmpfile << std::endl;
        return IPSetResult<void>();
    }
    int ret = safe_exec_with_file_in({kIpsetBin, "restore", "-exist"}, tmpfile);
    std::remove(tmpfile);
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Batch delete failed (ipset restore exit=" + std::to_string(ret) + ")"
        });
    }
    return IPSetResult<void>();
}

//===----------------------------------------------------------------------===//
// Single Operations
//===----------------------------------------------------------------------===//

IPSetResult<void> IPSetWrapper::add(
    const std::string& set_name,
    const IPSetEntry& entry
) {
    return add_batch(set_name, {entry});
}

IPSetResult<void> IPSetWrapper::delete_ip(
    const std::string& set_name,
    const std::string& ip
) {
    return delete_batch(set_name, {ip});
}

bool IPSetWrapper::test(
    const std::string& set_name,
    const std::string& ip
) const {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!is_valid_set_name(set_name)) {
        return false;
    }
    if (!is_valid_ip(ip)) {
        return false;
    }
    int ret = safe_exec({kIpsetBin, "test", set_name, ip});
    return (ret == 0);
}

//===----------------------------------------------------------------------===//
// Statistics and Monitoring
//===----------------------------------------------------------------------===//

uint64_t IPSetWrapper::get_entry_count(const std::string& set_name) const {
    auto stats = get_stats(set_name, false);
    if (stats.has_value()) {
        return stats->entry_count;
    }
    return 0;
}

IPSetResult<IPSetStats> IPSetWrapper::get_stats(
    const std::string& set_name,
    bool include_entries
) const {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!set_exists_unlocked(set_name)) {
        return IPSetResult<IPSetStats>(IPSetError{
            IPSetErrorCode::SET_NOT_FOUND,
            "Set '" + set_name + "' does not exist"
        });
    }

    IPSetStats stats;
    stats.name = set_name;

    // Get stats via ipset list (sin shell). set_name ya validado por set_exists_unlocked arriba.
    auto [ret, output] = safe_exec_with_output({kIpsetBin, "list", set_name});

    if (ret != 0) {
        return IPSetResult<IPSetStats>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to get stats"
        });
    }

    // Parse output
    std::istringstream iss(output);
    std::string line;
    while (std::getline(iss, line)) {
        if (line.find("Number of entries:") != std::string::npos) {
            std::istringstream line_ss(line);
            std::string dummy;
            line_ss >> dummy >> dummy >> dummy >> stats.entry_count;
        } else if (line.find("References:") != std::string::npos) {
            std::istringstream line_ss(line);
            std::string dummy;
            line_ss >> dummy >> stats.references;
        } else if (line.find("Size in memory:") != std::string::npos) {
            std::istringstream line_ss(line);
            std::string dummy;
            line_ss >> dummy >> dummy >> dummy >> stats.size_in_memory;
        }
    }

    if (include_entries) {
        // TODO: Parse individual entries if needed
        // For now, entries vector remains empty
    }

    return IPSetResult<IPSetStats>(stats);
}

std::vector<std::string> IPSetWrapper::list_entries(
    const std::string& set_name
) const {
    std::lock_guard<std::mutex> lock(mutex_);

    std::vector<std::string> entries;

    // H-2 DAY189: validar nombre antes de pasarlo a ipset (sin shell, grep → C++).
    if (!is_valid_set_name(set_name)) {
        return entries;
    }

    auto [ret, output] = safe_exec_with_output({kIpsetBin, "save", set_name});
    if (ret != 0) {
        return entries;
    }

    std::istringstream iss(output);
    std::string line;
    while (std::getline(iss, line)) {
        // Filtro equivalente al antiguo '| grep ^add', ahora en C++.
        if (line.rfind("add ", 0) != 0) {
            continue;
        }
        std::istringstream line_ss(line);
        std::string cmd_word, setname, ip;
        line_ss >> cmd_word >> setname >> ip;
        if (!ip.empty()) {
            entries.push_back(ip);
        }
    }

    return entries;
}

//===----------------------------------------------------------------------===//
// Advanced Operations
//===----------------------------------------------------------------------===//

IPSetResult<void> IPSetWrapper::rename_set(
    const std::string& old_name,
    const std::string& new_name
) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!is_valid_set_name(old_name) || !is_valid_set_name(new_name)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,
            "Invalid set name in rename"
        });
    }

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " rename "
                  << old_name << " " << new_name << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec({kIpsetBin, "rename", old_name, new_name});
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to rename set"
        });
    }
    return IPSetResult<void>();
}

IPSetResult<void> IPSetWrapper::swap_sets(
    const std::string& set1,
    const std::string& set2
) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!is_valid_set_name(set1) || !is_valid_set_name(set2)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::INVALID_SET_NAME,
            "Invalid set name in swap"
        });
    }

    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " swap "
                  << set1 << " " << set2 << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec({kIpsetBin, "swap", set1, set2});
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to swap sets"
        });
    }
    return IPSetResult<void>();
}

// [PROTEGIDOS-MANIFIESTO-D318] tipo de un set existente, leído de 'ipset list -t' (línea "Type: ...").
std::optional<std::string> IPSetWrapper::set_type(const std::string& set_name) const {
    std::lock_guard<std::mutex> lock(mutex_);
    if (!is_valid_set_name(set_name)) return std::nullopt;
    auto [ret, output] = safe_exec_with_output({kIpsetBin, "list", "-t", set_name});
    if (ret != 0) return std::nullopt;
    std::istringstream is(output);
    std::string l;
    while (std::getline(is, l)) {
        if (l.rfind("Type: ", 0) == 0) return l.substr(6);
    }
    return std::nullopt;
}

namespace {
// [A-Za-z0-9._-]{1,15} (IFNAMSIZ - 1): lo mismo que exige el manifiesto
bool es_interfaz_ipset(const std::string& s) {
    if (s.empty() || s.size() > 15) return false;
    for (char c : s) {
        if (!std::isalnum(static_cast<unsigned char>(c)) && c != '.' && c != '_' && c != '-') return false;
    }
    return true;
}
}  // namespace

// [PROTEGIDOS-MANIFIESTO-D318] ADR-060 D-A: sustitución atómica (temporal + swap) de un set hash:net,iface.
// [PROTEGIDOS-VIGIA-D320] ADR-060 D8: entradas con opciones y sin contadores (ver la cabecera).
std::vector<std::string> IPSetWrapper::list_entries_opciones(const std::string& set_name) const {
    std::lock_guard<std::mutex> lock(mutex_);
    std::vector<std::string> entries;
    if (!is_valid_set_name(set_name)) {
        return entries;
    }
    auto [ret, output] = safe_exec_with_output({kIpsetBin, "save", set_name});
    if (ret != 0) {
        return entries;
    }
    std::istringstream iss(output);
    std::string line;
    while (std::getline(iss, line)) {
        if (line.rfind("add ", 0) != 0) {
            continue;
        }
        std::istringstream ls(line);
        std::string cmd_word, setname, tok;
        ls >> cmd_word >> setname;
        std::string out;
        bool primero = true;
        while (ls >> tok) {
            if (!primero && (tok == "packets" || tok == "bytes")) {
                std::string valor;
                ls >> valor;  // el número del contador
                continue;
            }
            out += (primero ? "" : " ") + tok;
            primero = false;
        }
        if (!out.empty()) {
            entries.push_back(out);
        }
    }
    return entries;
}

IPSetResult<void> IPSetWrapper::replace_net_iface(const std::string& set_name,
                                                  const std::vector<std::pair<std::string, std::string>>& entradas,
                                                  uint32_t maxelem) {
    std::lock_guard<std::mutex> lock(mutex_);
    std::vector<std::string> lineas;
    std::vector<std::string> malas;
    for (const auto& [cidr, iface] : entradas) {
        if (!::argus::is_valid_ip_cidr(cidr) || cidr.find(':') != std::string::npos || !es_interfaz_ipset(iface)) {
            malas.push_back(cidr + "," + iface);
            continue;
        }
        lineas.push_back(cidr + "," + iface);
    }
    if (!malas.empty()) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::INVALID_IP_FORMAT,
                                            "Invalid cidr,iface entries (IPv4 only)", malas});
    }
    return reemplazar_unlocked(set_name, "hash:net,iface", lineas, maxelem);
}

// [PROTEGIDOS-ANTISPOOF-D320] MAC de ipset: xx:xx:xx:xx:xx:xx en hexadecimal (el manifiesto la exige en minúsculas).
static bool es_mac_ipset(const std::string& m) {
    if (m.size() != 17) return false;
    for (std::size_t i = 0; i < m.size(); ++i) {
        const char c = m[i];
        if (i % 3 == 2) {
            if (c != ':') return false;
        } else if (!std::isxdigit(static_cast<unsigned char>(c))) {
            return false;
        }
    }
    return true;
}

static bool es_ipv4_sola(const std::string& ip) {
    in_addr a{};
    return ip.find('/') == std::string::npos && inet_pton(AF_INET, ip.c_str(), &a) == 1;
}

IPSetResult<void> IPSetWrapper::replace_set(const std::string& set_name, IPSetType tipo,
                                            const std::vector<std::string>& entradas, uint32_t maxelem) {
    std::lock_guard<std::mutex> lock(mutex_);
    if (tipo != IPSetType::HASH_NET && tipo != IPSetType::HASH_IP && tipo != IPSetType::HASH_IP_MAC) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::KERNEL_ERROR,
                                            std::string("replace_set: tipo no admitido ") + type_to_string(tipo)});
    }
    std::vector<std::string> malas;
    for (const auto& e : entradas) {
        bool ok = false;
        if (tipo == IPSetType::HASH_NET) {
            ok = ::argus::is_valid_ip_cidr(e) && e.find(':') == std::string::npos;
        } else if (tipo == IPSetType::HASH_IP) {
            ok = es_ipv4_sola(e);
        } else {
            const auto coma = e.find(',');
            ok = coma != std::string::npos && es_ipv4_sola(e.substr(0, coma)) && es_mac_ipset(e.substr(coma + 1));
        }
        if (!ok) malas.push_back(e);
    }
    if (!malas.empty()) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::INVALID_IP_FORMAT,
                                            std::string("Invalid entries for ") + type_to_string(tipo), malas});
    }
    return reemplazar_unlocked(set_name, type_to_string(tipo), entradas, maxelem);
}

IPSetResult<void> IPSetWrapper::reemplazar_unlocked(const std::string& set_name, const char* tipo,
                                                    const std::vector<std::string>& lineas, uint32_t maxelem) {
    const std::string tmp = set_name + "_n";
    if (!is_valid_set_name(set_name) || !is_valid_set_name(tmp)) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::INVALID_SET_NAME,
                                            "Invalid set name (or temporary '" + tmp + "'): '" + set_name + "'"});
    }
    if (maxelem == 0 || lineas.size() > maxelem) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::KERNEL_ERROR,
                                            "Too many entries: " + std::to_string(lineas.size()) + " > maxelem " +
                                                std::to_string(maxelem)});
    }
    std::ostringstream in;
    for (const auto& l : lineas) in << "add " << tmp << " " << l << "\n";
    const std::vector<std::string> crear = {kIpsetBin, "create", tmp, tipo, "family", "inet",
                                            "hashsize", "1024", "maxelem", std::to_string(maxelem), "counters"};
    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " create " << tmp << " " << tipo << " family inet" << std::endl;
        std::istringstream o(in.str());
        std::string linea;
        std::size_t n = 0;
        while (std::getline(o, linea)) {
            if (n++ < 20) std::cout << "[DRY-RUN]   " << linea << std::endl;
        }
        if (n > 20) std::cout << "[DRY-RUN]   ... (+" << (n - 20) << " ordenes)" << std::endl;
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " swap " << tmp << " " << set_name
                  << " && " << kIpsetBin << " destroy " << tmp << std::endl;
        return IPSetResult<void>();
    }
    if (!set_exists_unlocked(set_name)) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::SET_NOT_FOUND, "Set '" + set_name + "' does not exist"});
    }
    if (set_exists_unlocked(tmp)) safe_exec({kIpsetBin, "destroy", tmp});
    if (safe_exec(crear) != 0) {
        return IPSetResult<void>(IPSetError{IPSetErrorCode::KERNEL_ERROR, "Failed to create temporary set " + tmp});
    }
    auto falla = [&](const std::string& que) {
        safe_exec({kIpsetBin, "destroy", tmp});
        return IPSetResult<void>(IPSetError{IPSetErrorCode::KERNEL_ERROR, que + " (set '" + set_name + "' unchanged)"});
    };
    if (!lineas.empty()) {
        const char* fichero = "/run/argus/irp/ipset_protegidos.tmp";  // como add_batch (DEBT-IRP-IPSET-TMP-001)
        std::ofstream f(fichero);
        if (!f) return falla("Failed to create temporary restore file");
        f << in.str();
        f.close();
        const int r = safe_exec_with_file_in({kIpsetBin, "restore"}, fichero);
        std::remove(fichero);
        if (r != 0) return falla("ipset restore exit=" + std::to_string(r));
    }
    if (safe_exec({kIpsetBin, "swap", tmp, set_name}) != 0) return falla("ipset swap failed (types differ?)");
    safe_exec({kIpsetBin, "destroy", tmp});
    return IPSetResult<void>();
}

IPSetResult<void> IPSetWrapper::save(const std::string& filepath) const {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!validate_filepath(filepath)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Invalid filepath for save"
        });
    }
    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " save > "
                  << filepath << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec_with_file_out({kIpsetBin, "save"}, filepath);
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to save ipsets"
        });
    }
    return IPSetResult<void>();
}

IPSetResult<void> IPSetWrapper::restore(const std::string& filepath) {
    std::lock_guard<std::mutex> lock(mutex_);

    if (!validate_filepath(filepath)) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR,
            "Invalid filepath for restore"
        });
    }
    if (m_dry_run) {
        std::cout << "[DRY-RUN] Would execute: " << kIpsetBin << " restore < "
                  << filepath << std::endl;
        return IPSetResult<void>(); // Success in dry-run
    }
    int ret = safe_exec_with_file_in({kIpsetBin, "restore"}, filepath);
    if (ret != 0) {
        return IPSetResult<void>(IPSetError{
            IPSetErrorCode::KERNEL_ERROR, "Failed to restore ipsets"
        });
    }
    return IPSetResult<void>();
}

} // namespace mldefender::firewall