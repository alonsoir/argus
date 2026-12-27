#pragma once
// common/include/argus/irp_config.hpp — [IRP-CARGADOR-D355] lectura única de isolate.json (ADR-042 IRP)
// DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001: antes, isolate.json tenía dos lectores con defectos distintos:
// argus-network-isolate (validado y dicho en el log) y el firewall (jsoncpp, sin validar, en silencio, y
// sin arrancar si faltaba el fichero o auto_isolate). Ahora los dos usan esta cabecera (como safe_exec.hpp).
//
// El JSON es la ley: ningún campo se lee en silencio. Cada uno va al registro de quien llama como isolate.<campo>, en una
// sola línea, con su valor y su origen (argus/config_registro.hpp), y así entra en su [CONFIG-RESUMEN]
// [CONFIG-REGISTRO-D359]. cargar() no lanza nunca (regla de Alonso DAY291): un fichero ausente o ilegible da todos los
// defectos, lo dice con [CONFIG-AVISO] campo=isolate.fichero y el proceso arranca; el defecto de auto_isolate es false, así
// que sin configuración no hay aislamiento automático.
//
// Los defectos del código son los valores de config/isolate.json (DAY308), salvo los campos de
// kCamposConDefectoPropio (decisión de Alonso DAY355): el JSON del repo es el del lab y trae datos que solo valen allí
// (la interfaz WAN del defender, IPs de VirtualBox), así que el código no los copia:
//   isolate_interface        ""  = sin interfaz: el firewall no lanza el aislamiento y avisa (no hay una que valga
//                                  para todas las instalaciones); argus-network-isolate exige --interface igual que antes.
//   whitelist_ips, whitelist_ports  [] = el aislamiento lo corta todo, también SSH, hasta el rollback.
//   auto_isolate_event_types        [] = el aislamiento automático no salta nunca.
// Complejidad lineal en el tamaño del JSON. Sin std::regex.

#include <algorithm>
#include <fstream>
#include <ostream>
#include <stdexcept>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "argus/config_nlohmann.hpp"
#include "argus/ip_cidr_validator.hpp"
#include "argus/json_estricto.hpp"  // [JSON-ESTRICTO-D369]

namespace argus::irp {

// ── Validadores [IRP-SIN-SHELL-D346] (lista blanca; lineales en la longitud) ──────────────────────────────────────
inline bool alnum_ascii(char c) {
    return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || (c >= '0' && c <= '9');
}

// Interfaz: [A-Za-z0-9_.-], 1..15 caracteres (IFNAMSIZ-1), ni "." ni "..".
inline bool interfaz_valida(const std::string& s) {
    if (s.empty() || s.size() > 15 || s == "." || s == "..") return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_' || c == '.' || c == '-')) return false;
    return true;
}

// Tabla de nftables: empieza por letra; [A-Za-z0-9_], 1..32 caracteres.
inline bool tabla_nft_valida(const std::string& s) {
    if (s.empty() || s.size() > 32) return false;
    if (!((s[0] >= 'a' && s[0] <= 'z') || (s[0] >= 'A' && s[0] <= 'Z'))) return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_')) return false;
    return true;
}

// Ruta absoluta sin "..", sin "//" y solo [A-Za-z0-9_.-/], 2..4096 caracteres.
inline bool ruta_absoluta_valida(const std::string& s) {
    if (s.size() < 2 || s.size() > 4096 || s[0] != '/') return false;
    for (char c : s)
        if (!(alnum_ascii(c) || c == '_' || c == '.' || c == '-' || c == '/')) return false;
    if (s.find("..") != std::string::npos || s.find("//") != std::string::npos) return false;
    return true;
}

// IPv4 o IPv4/prefijo (la tabla es "ip": IPv6 no vale).
inline bool ipv4_o_cidr_valida(const std::string& s) {
    return s.find(':') == std::string::npos && argus::is_valid_ip_cidr(s);
}

// Tipos de evento que puede aislar el firewall (los de su should_auto_isolate).
inline const std::vector<std::string>& tipos_evento_conocidos() {
    static const std::vector<std::string> t{"ransomware", "lateral_movement", "c2_beacon"};
    return t;
}

// [IRP-CARGADOR-D355] campos cuyo defecto NO es el valor de config/isolate.json (ver la cabecera). Lo comprueba
// test_isolate_config: cualquier otro campo con defecto distinto del JSON es un fallo.
inline const std::vector<std::string>& campos_con_defecto_propio() {
    static const std::vector<std::string> c{"isolate_interface", "whitelist_ips", "whitelist_ports",
                                            "auto_isolate_event_types"};
    return c;
}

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
    std::vector<std::string> whitelist_ips;                   // [IRP-CARGADOR-D355] defecto propio: []
    std::vector<int>         whitelist_ports;                 // [IRP-CARGADOR-D355] defecto propio: []
    // [D354] DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001: el valor de config/isolate.json (DEBT-IRP-AUTOISO-FALSE-001).
    bool                     auto_isolate           = false;
    double                   threat_score_threshold = 0.95;
    std::vector<std::string> auto_isolate_event_types;        // [IRP-CARGADOR-D355] defecto propio: []
    std::string              isolate_interface;               // [IRP-CARGADOR-D355] defecto propio: "" (sin interfaz)

    std::string              config_path;  // [IRP-SIN-SHELL-D346] fichero del que se cargó
    // [IRP-CARGADOR-D355] false si el fichero no se pudo abrir o leer como objeto JSON (todos los defectos), y los
    // campos que tomaron su defecto (ausentes o mal formados; una lista con elementos descartados también cuenta).
    bool                     leido = false;
    std::vector<std::string> por_defecto;

    // Lanza si el fichero no se abre o no es JSON (comportamiento de siempre; lo usan los tests). Sin registro, no dice nada.
    static IsolateConfig from_file(const std::string& path);
    static IsolateConfig from_file(const std::string& path, argus::config_log::Registro& reg);
    // [IRP-CARGADOR-D355] No lanza nunca: si el fichero no se abre o no es JSON, todos los defectos, leido=false y
    // [CONFIG-AVISO] con la ruta y el motivo.
    static IsolateConfig cargar(const std::string& path, argus::config_log::Registro& reg);
};

// ── Lectura campo a campo ────────────────────────────────────────────────────────────────────────────────────────
namespace detalle {

inline std::string lista(const std::vector<std::string>& v) {
    std::string s = "[";
    for (size_t i = 0; i < v.size(); ++i) {  // sin const char* + string: GCC 12 -O3 -flto daba stringop-overflow
        if (i) s += ',';
        s += v[i];
    }
    return s + "]";
}

inline std::string lista(const std::vector<int>& v) {
    std::string s = "[";
    for (size_t i = 0; i < v.size(); ++i) {  // ídem
        if (i) s += ',';
        s += std::to_string(v[i]);
    }
    return s + "]";
}

// Cada campo, al registro; los que toman su defecto, además, a cfg.por_defecto.
class Lector {
public:
    Lector(const nlohmann::json& j, IsolateConfig& cfg, argus::config_log::Registro& reg) : j_(j), cfg_(cfg), reg_(reg) {}

    void cadena(const char* campo, const char* formato, bool (*valida)(const std::string&), std::string& dst,
                const char* detalle = "") {
        const auto l = argus::config_nlohmann::texto(j_, campo);
        const bool sirve = l.valor && valida(*l.valor);
        dst = reg_.texto(nombre(campo), l, dst, sirve, formato, detalle);
        anotar(campo, sirve);
    }
    void booleano(const char* campo, bool& dst, const char* detalle) {
        const auto l = argus::config_nlohmann::booleano(j_, campo);
        dst = reg_.booleano(nombre(campo), l, dst, detalle);
        anotar(campo, l.valor.has_value());
    }
    void entero(const char* campo, int lo, int hi, int& dst) {
        const auto l = argus::config_nlohmann::entero(j_, campo);
        dst = static_cast<int>(reg_.entero(nombre(campo), l, dst, lo, hi));
        anotar(campo, argus::config_log::Registro::vale<long long>(l, lo, hi));
    }
    void real(const char* campo, double lo, double hi, double& dst) {
        const auto l = argus::config_nlohmann::real(j_, campo);
        dst = reg_.real(nombre(campo), l, dst, lo, hi);
        anotar(campo, argus::config_log::Registro::vale(l, lo, hi));
    }
    // Lista: un elemento mal formado se descarta (y se dice cuál); los demás se aplican.
    template <typename T, typename Valida>
    void lista_de(const char* campo, const char* formato, Valida valida, std::vector<T>& dst, const char* detalle) {
        const auto* v = argus::config_nlohmann::campo(j_, campo);
        if (v == nullptr || !v->is_array()) {
            reg_.defecto(nombre(campo), lista(dst), v == nullptr ? "ausente" : "tipo", formato, v == nullptr ? "" : v->dump(),
                         detalle);
            return anotar(campo, false);
        }
        std::vector<T> leidos;
        auto malos = nlohmann::json::array();
        for (const auto& e : *v) {
            if (valida(e)) leidos.push_back(e.template get<T>());
            else malos.push_back(e);
        }
        dst = std::move(leidos);
        if (malos.empty()) reg_.json(nombre(campo), lista(dst));
        else reg_.parcial(nombre(campo), lista(dst), formato, malos.dump());
        anotar(campo, malos.empty());
    }

private:
    const nlohmann::json& j_;
    IsolateConfig& cfg_;
    argus::config_log::Registro& reg_;

    static std::string nombre(const char* campo) {
        std::string n = "isolate.";
        n += campo;
        return n;
    }
    void anotar(const char* campo, bool del_json) {
        if (!del_json) cfg_.por_defecto.push_back(campo);
    }
};

// El fichero entero no sirve: todos los defectos, y se dice una vez.
inline void sin_fichero(IsolateConfig& cfg, argus::config_log::Registro& reg, const char* motivo, const std::string& que) {
    std::string msg = cfg.config_path;
    msg += ": ";
    msg += que;
    msg += "; se aplican todos los valores por defecto (auto_isolate=false: sin aislamiento automático)";
    reg.aviso("isolate.fichero", motivo, msg);
    cfg.por_defecto.push_back("(todos)");
}

inline void aplicar(const nlohmann::json& j, IsolateConfig& cfg, argus::config_log::Registro& reg) {
    if (!j.is_object()) return sin_fichero(cfg, reg, "tipo", "no es un objeto JSON");
    cfg.leido = true;
    Lector l(j, cfg, reg);
    const char* fr = "ruta absoluta, [A-Za-z0-9_.-/], sin '..' ni '//', 2..4096";
    l.cadena("nft_path",          fr, ruta_absoluta_valida, cfg.nft_path);
    l.cadena("sudo_path",         fr, ruta_absoluta_valida, cfg.sudo_path);
    l.cadena("systemctl_path",    fr, ruta_absoluta_valida, cfg.systemctl_path);
    l.cadena("systemd_run_path",  fr, ruta_absoluta_valida, cfg.systemd_run_path);
    l.cadena("ip_path",           fr, ruta_absoluta_valida, cfg.ip_path);
    l.cadena("backup_dir",        fr, ruta_absoluta_valida, cfg.backup_dir);
    l.cadena("log_path",          fr, ruta_absoluta_valida, cfg.log_path);
    l.cadena("forensic_log_path", fr, ruta_absoluta_valida, cfg.forensic_log_path);
    l.cadena("table_name", "empieza por letra, [A-Za-z0-9_], 1..32", tabla_nft_valida, cfg.table_name);
    l.cadena("isolate_interface", "[A-Za-z0-9_.-], 1..15, ni '.' ni '..'", interfaz_valida, cfg.isolate_interface,
             "sin interfaz, el firewall no lanza el aislamiento");
    l.entero("rollback_timeout_sec", 30, 3600, cfg.rollback_timeout_sec);
    l.booleano("auto_isolate", cfg.auto_isolate, "sin aislamiento automático");
    l.real("threat_score_threshold", 0.0, 1.0, cfg.threat_score_threshold);
    const char* corta = "un aislamiento lo corta todo, también SSH, hasta el rollback";
    l.lista_de("whitelist_ips", "lista de IPv4 o IPv4/prefijo",
               [](const nlohmann::json& v) { return v.is_string() && ipv4_o_cidr_valida(v.get<std::string>()); },
               cfg.whitelist_ips, corta);
    l.lista_de("whitelist_ports", "lista de enteros en [1, 65535]",
               [](const nlohmann::json& v) {
                   return v.is_number_integer() && v.get<long long>() >= 1 && v.get<long long>() <= 65535;
               },
               cfg.whitelist_ports, corta);
    l.lista_de("auto_isolate_event_types", "lista de ransomware|lateral_movement|c2_beacon",
               [](const nlohmann::json& v) {
                   if (!v.is_string()) return false;
                   const auto& t = tipos_evento_conocidos();
                   return std::find(t.begin(), t.end(), v.get<std::string>()) != t.end();
               },
               cfg.auto_isolate_event_types, "el aislamiento automático no salta nunca");
}

}  // namespace detalle

inline IsolateConfig IsolateConfig::from_file(const std::string& path, argus::config_log::Registro& reg) {
    std::ifstream f(path);
    if (!f.is_open())
        throw std::runtime_error("no se puede abrir " + path);
    nlohmann::json j = nlohmann::json::parse(f);
    IsolateConfig cfg;
    cfg.config_path = path;
    if (j.is_object()) argus::json_estricto::avisar(f, reg, "isolate.");  // [JSON-ESTRICTO-D369]
    detalle::aplicar(j, cfg, reg);
    return cfg;
}

inline IsolateConfig IsolateConfig::from_file(const std::string& path) {
    std::ostream nada(nullptr);
    argus::config_log::Registro reg("isolate", nada);
    return from_file(path, reg);
}

inline IsolateConfig IsolateConfig::cargar(const std::string& path, argus::config_log::Registro& reg) {
    IsolateConfig cfg;
    cfg.config_path = path;
    try {
        return from_file(path, reg);
    } catch (const nlohmann::json::exception& e) {
        detalle::sin_fichero(cfg, reg, "formato", std::string("no es un JSON válido: ") + e.what());
    } catch (const std::exception& e) {
        detalle::sin_fichero(cfg, reg, "ilegible", e.what());
    }
    return cfg;
}

// ── Avisos periódicos [IRP-CARGADOR-D355] ────────────────────────────────────────────────────────────────────────
// Lo que el administrador tiene que ver mientras no lo arregle (regla DAY291: el proceso sigue y avisa cada periodo).
// Vacío si la configuración se leyó entera y el aislamiento automático, si está activo, puede lanzarse.
inline std::vector<std::string> avisos(const IsolateConfig& cfg) {
    std::vector<std::string> a;
    if (!cfg.leido) {
        a.push_back("[IRP-AVISO] " + cfg.config_path + " no se pudo leer: el IRP usa todos sus defectos "
                    "(auto_isolate=false, sin aislamiento automatico)");
    } else if (!cfg.por_defecto.empty()) {
        std::string c;
        for (size_t i = 0; i < cfg.por_defecto.size(); ++i) {  // ídem
            if (i) c += ", ";
            c += cfg.por_defecto[i];
        }
        a.push_back("[IRP-AVISO] " + cfg.config_path + ": campos con su defecto (ausentes o mal formados): " + c);
    }
    if (cfg.auto_isolate && cfg.isolate_interface.empty())
        a.push_back("[IRP-AVISO] auto_isolate=true sin isolate_interface: el aislamiento automatico NO se lanzara");
    if (cfg.auto_isolate && cfg.auto_isolate_event_types.empty())
        a.push_back("[IRP-AVISO] auto_isolate=true sin auto_isolate_event_types: el aislamiento automatico NO se "
                    "lanzara");
    return a;
}

// ── Decisión de aislar [IRP-CARGADOR-D355] (pura; la usa el should_auto_isolate del firewall) ────────────────────
// Por orden: sin aislamiento automático; tipo que no se aísla; confianza bajo el umbral; sin interfaz; aislar.
// SIN_INTERFAZ solo sale cuando todo lo demás pedía aislar: es un aislamiento que no se lanza y hay que avisar.
enum class Decision { NO_ACTIVADO, TIPO_NO_ACTIVO, BAJO_UMBRAL, SIN_INTERFAZ, AISLAR };

inline const char* to_string(Decision d) {
    switch (d) {
        case Decision::NO_ACTIVADO:    return "NO_ACTIVADO";
        case Decision::TIPO_NO_ACTIVO: return "TIPO_NO_ACTIVO";
        case Decision::BAJO_UMBRAL:    return "BAJO_UMBRAL";
        case Decision::SIN_INTERFAZ:   return "SIN_INTERFAZ";
        case Decision::AISLAR:         return "AISLAR";
    }
    return "?";
}

// umbral y confianza en float: el firewall compara con Detection::confidence (protobuf float), sin cast ni tolerancia.
inline Decision decidir(bool auto_isolate, float umbral, const std::vector<std::string>& tipos,
                        const std::string& interfaz, const std::string& tipo, float confianza) {
    if (!auto_isolate) return Decision::NO_ACTIVADO;
    if (tipo.empty() || std::find(tipos.begin(), tipos.end(), tipo) == tipos.end()) return Decision::TIPO_NO_ACTIVO;
    if (confianza < umbral) return Decision::BAJO_UMBRAL;
    if (interfaz.empty()) return Decision::SIN_INTERFAZ;
    return Decision::AISLAR;
}

}  // namespace argus::irp
