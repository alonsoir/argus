// etcd-client/src/config_loader.cpp — [ETCD-CLIENTE-D316] lector único del bloque "etcd" (DEBT-ETCD-HA-TLS-RAFT-001
// paso 5, decisión F1 de Alonso, DAY316). Sustituye a Config::from_json/from_json_file (sin usuarios, F2).
// El JSON es la ley: cada campo va al registro de quien llama, con su valor y su origen [CONFIG-REGISTRO-D359]. endpoints,
// ca_file, cert_file y key_file los rellena el aprovisionamiento (D1): sin defecto, fatales para etcd ([CONFIG-AVISO]: el
// componente sigue, sin etcd). El resto: defecto + aviso.
#include "etcd_client/etcd_client.hpp"

#include "argus/config_nlohmann.hpp"

#include <fstream>
#include <nlohmann/json.hpp>
#include <regex>
#include <set>

namespace etcd_client {

namespace {

namespace cn = argus::config_nlohmann;
using argus::config_log::Registro;

constexpr int kMaxEndpoints = 7;

void fatal(LecturaBloque& r, Registro& reg, const std::string& clave, const std::string& motivo, const std::string& que,
           const std::string& formato) {
    std::string campo = "etcd";
    if (!clave.empty()) {
        campo += '.';
        campo += clave;
    }
    std::string msg = que;
    msg += "; formato: ";
    msg += formato;
    msg += "; sin él, el componente no puede hablar con el etcd-server; lo rellena el aprovisionamiento (inventario/Jenkins)";
    reg.aviso(campo, motivo, msg);
    r.fatales.push_back(campo + ": " + msg);
}

std::string no_vale(const std::string& crudo) { return "valor no válido en el JSON: " + argus::config_log::acotado(crudo); }

// Ruta absoluta de un fichero que se puede leer; sin defecto
void ruta(const nlohmann::json& b, const char* clave, std::string& out, LecturaBloque& r, Registro& reg) {
    const char* formato = "ruta absoluta de un fichero PEM legible";
    const auto l = cn::texto(b, clave);
    if (!l.hay) return fatal(r, reg, clave, "ausente", "falta en el JSON", formato);
    if (!l.valor) return fatal(r, reg, clave, "tipo", no_vale(l.crudo), formato);
    if (l.valor->empty() || l.valor->front() != '/') return fatal(r, reg, clave, "formato", no_vale(l.crudo), formato);
    std::ifstream f(*l.valor);
    if (!f.is_open()) return fatal(r, reg, clave, "ilegible", "no se puede leer " + *l.valor, formato);
    out = *l.valor;
    reg.json(std::string("etcd.") + clave, out);
}

// https://<host>:<puerto>; host = IPv4 o nombre DNS; puerto 1-65535
bool url_valida(const std::string& u) {
    static const std::regex re(R"(^https://([A-Za-z0-9]([A-Za-z0-9.-]{0,251}[A-Za-z0-9])?):([0-9]{1,5})$)");
    std::smatch m;
    if (!std::regex_match(u, m, re)) return false;
    const long p = std::stol(m[3].str());
    return p >= 1 && p <= 65535;
}

void endpoints(const nlohmann::json& b, std::vector<std::string>& out, LecturaBloque& r, Registro& reg) {
    const std::string formato = "lista de 1 a " + std::to_string(kMaxEndpoints) +
                                " URL https://<host>:<puerto> sin repetir, puerto en [1, 65535] (http:// no vale: solo TLS)";
    const auto* v = cn::campo(b, "endpoints");
    if (v == nullptr) return fatal(r, reg, "endpoints", "ausente", "falta en el JSON", formato);
    if (!v->is_array()) return fatal(r, reg, "endpoints", "tipo", no_vale(v->dump()), formato);
    if (v->empty() || v->size() > static_cast<size_t>(kMaxEndpoints))
        return fatal(r, reg, "endpoints", "formato", no_vale(v->dump()), formato);
    std::set<std::string> vistos;
    std::vector<std::string> l;
    for (const auto& e : *v) {
        if (!e.is_string() || !url_valida(e.get<std::string>()) || !vistos.insert(e.get<std::string>()).second)
            return fatal(r, reg, "endpoints", "formato", no_vale(e.dump()), formato);
        l.push_back(e.get<std::string>());
    }
    out = l;
    reg.json("etcd.endpoints", v->dump());
}

}  // namespace

LecturaBloque leer_bloque_etcd(const nlohmann::json& b, Registro& reg, std::ostream& log) {
    LecturaBloque r;
    Config& c = r.config;
    const Config d{};
    if (!b.is_object()) {
        fatal(r, reg, "", b.is_null() ? "ausente" : "tipo", b.is_null() ? "falta en el JSON" : no_vale(b.dump()), "objeto JSON");
        return r;
    }
    const auto antes = reg.defectos();
    endpoints(b, c.endpoints, r, reg);
    ruta(b, "ca_file", c.ca_file, r, reg);
    ruta(b, "cert_file", c.cert_file, r, reg);
    ruta(b, "key_file", c.key_file, r, reg);
    // solo enteros JSON: un 300.0, un "300" o un true no valen
    const auto entero = [&](const char* clave, int def, int mn, int mx) {
        return static_cast<int>(reg.entero(std::string("etcd.") + clave, cn::entero(b, clave), def, mn, mx));
    };
    c.connection_timeout_ms = entero("connection_timeout_ms", d.connection_timeout_ms, 100, 60000);
    c.retry_attempts = entero("retry_attempts", d.retry_attempts, 1, 10);
    c.retry_interval_ms = entero("retry_interval_ms", d.retry_interval_ms, 100, 60000);
    c.heartbeat_interval_seconds = entero("heartbeat_interval_seconds", d.heartbeat_interval_seconds, 5, 300);
    r.defectos = static_cast<int>(reg.defectos() - antes);
    // C3, D2, E3 (DAY316): campos que ya no hacen nada
    for (const char* k : {"enabled", "crypto_token_path", "config_sync_path", "required_for_encryption",
                          "service_registration_path", "fallback_mode", "lease_ttl_seconds"}) {
        if (cn::campo(b, k) != nullptr) {
            reg.obsoleto(std::string("etcd.") + k,
                         "el campo no se usa desde DAY316 (DEBT-ETCD-HA-TLS-RAFT-001 paso 5); quítalo del JSON");
            ++r.obsoletos;
        }
    }
    log << "[ETCD-CLIENTE-CONFIG] bloque etcd leído: " << c.endpoints.size() << " direcciones, " << r.defectos
        << " campos con defecto, " << r.obsoletos << " obsoletos, " << r.fatales.size() << " fatales" << std::endl;
    return r;
}

LecturaBloque leer_bloque_etcd(const std::string& bloque_json, Registro& reg, std::ostream& log) {
    if (bloque_json.empty()) return leer_bloque_etcd(nlohmann::json(), reg, log);
    try {
        return leer_bloque_etcd(nlohmann::json::parse(bloque_json), reg, log);
    } catch (const nlohmann::json::exception& e) {
        LecturaBloque r;
        fatal(r, reg, "", "formato", std::string("JSON ilegible: ") + e.what(), "objeto JSON");
        return r;
    }
}

}  // namespace etcd_client
