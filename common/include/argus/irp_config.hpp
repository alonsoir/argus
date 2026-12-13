#pragma once
// common/include/argus/irp_config.hpp — [IRP-CARGADOR-D355] lectura única de isolate.json (ADR-042 IRP)
// DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001: antes, isolate.json tenía dos lectores con defectos distintos:
// argus-network-isolate (validado, con [CONFIG]/[CONFIG-DEFAULT]) y el firewall (jsoncpp, sin validar, en silencio, y
// sin arrancar si faltaba el fichero o auto_isolate). Ahora los dos usan esta cabecera (como safe_exec.hpp).
//
// El JSON es la ley: ningún campo se lee en silencio. Aplicado -> "[CONFIG] campo=valor (JSON)"; ausente, de otro tipo
// o fuera de formato -> "[CONFIG-DEFAULT] ... se usa <defecto>". cargar() no lanza nunca (regla de Alonso DAY291): un
// fichero ausente o ilegible da todos los defectos, avisa y el proceso arranca; el defecto de auto_isolate es false, así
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
#include <stdexcept>
#include <string>
#include <vector>

#include <nlohmann/json.hpp>

#include "argus/ip_cidr_validator.hpp"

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

    // [IRP-SIN-SHELL-D346] fichero del que se cargó y una línea por campo con el valor aplicado y su origen.
    std::string              config_path;
    std::vector<std::string> informe;
    // [IRP-CARGADOR-D355] false si el fichero no se pudo abrir o leer como objeto JSON (todos los defectos), y los
    // campos que tomaron su defecto (ausentes o mal formados; una lista con elementos descartados también cuenta).
    bool                     leido = false;
    std::vector<std::string> por_defecto;

    // Lanza si el fichero no se abre o no es JSON (comportamiento de siempre; lo usan los tests).
    static IsolateConfig from_file(const std::string& path);
    // [IRP-CARGADOR-D355] No lanza nunca: si el fichero no se abre o no es JSON, todos los defectos, leido=false y
    // una línea [CONFIG-DEFAULT] con la ruta y el motivo.
    static IsolateConfig cargar(const std::string& path);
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

inline std::string mostrar(const std::string& v) { return v.empty() ? "\"\" (sin valor)" : v; }

inline void cadena(const nlohmann::json& j, const char* campo, const char* formato,
                   bool (*valida)(const std::string&), std::string& dst, IsolateConfig& cfg) {
    if (!j.contains(campo)) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente (" + formato + "): se usa " +
                              mostrar(dst));
        cfg.por_defecto.push_back(campo);
        return;
    }
    const auto& v = j[campo];
    if (!v.is_string() || !valida(v.get<std::string>())) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " no es una cadena valida (" + formato +
                              "): se usa " + mostrar(dst));
        cfg.por_defecto.push_back(campo);
        return;
    }
    dst = v.get<std::string>();
    cfg.informe.push_back(std::string("[CONFIG] ") + campo + "=" + dst + " (JSON)");
}

inline void booleano(const nlohmann::json& j, const char* campo, bool& dst, IsolateConfig& cfg) {
    const char* def = dst ? "true" : "false";
    if (!j.contains(campo) || !j[campo].is_boolean()) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente o no booleano (true|false): se usa " +
                              def);
        cfg.por_defecto.push_back(campo);
        return;
    }
    dst = j[campo].get<bool>();
    cfg.informe.push_back(std::string("[CONFIG] ") + campo + "=" + (dst ? "true" : "false") + " (JSON)");
}

inline void entero(const nlohmann::json& j, const char* campo, int lo, int hi, int& dst, IsolateConfig& cfg) {
    if (!j.contains(campo) || !j[campo].is_number_integer() ||
        j[campo].get<long long>() < lo || j[campo].get<long long>() > hi) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo +
                              " ausente, no entero o fuera de rango (entero en [" + std::to_string(lo) + ", " +
                              std::to_string(hi) + "]): se usa " + std::to_string(dst));
        cfg.por_defecto.push_back(campo);
        return;
    }
    dst = static_cast<int>(j[campo].get<long long>());
    cfg.informe.push_back(std::string("[CONFIG] ") + campo + "=" + std::to_string(dst) + " (JSON)");
}

inline void real01(const nlohmann::json& j, const char* campo, double& dst, IsolateConfig& cfg) {
    if (!j.contains(campo) || !j[campo].is_number() ||
        !(j[campo].get<double>() >= 0.0 && j[campo].get<double>() <= 1.0)) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo +
                              " ausente, no numerico o fuera de rango (real en [0, 1]): se usa " +
                              std::to_string(dst));
        cfg.por_defecto.push_back(campo);
        return;
    }
    dst = j[campo].get<double>();
    cfg.informe.push_back(std::string("[CONFIG] ") + campo + "=" + std::to_string(dst) + " (JSON)");
}

// Lista: un elemento mal formado se descarta (y se avisa); los demás se aplican.
template <typename T, typename Valida, typename Leer>
inline void lista_de(const nlohmann::json& j, const char* campo, const char* formato, Valida valida, Leer leer,
                     std::vector<T>& dst, IsolateConfig& cfg) {
    if (!j.contains(campo) || !j[campo].is_array()) {
        cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo + " ausente o no es una lista (" + formato +
                              "): se usa " + lista(dst));
        cfg.por_defecto.push_back(campo);
        return;
    }
    std::vector<T> leidos;
    bool descartado = false;
    size_t i = 0;
    for (const auto& v : j[campo]) {
        if (valida(v)) {
            leidos.push_back(leer(v));
        } else {
            cfg.informe.push_back(std::string("[CONFIG-DEFAULT] ") + campo + "[" + std::to_string(i) +
                                  "] descartado: no es " + formato);
            descartado = true;
        }
        ++i;
    }
    dst = std::move(leidos);
    if (descartado) cfg.por_defecto.push_back(campo);
    cfg.informe.push_back(std::string("[CONFIG] ") + campo + "=" + lista(dst) + " (JSON)");
}

inline void aplicar(const nlohmann::json& j, IsolateConfig& cfg) {
    if (!j.is_object()) {
        cfg.informe.push_back("[CONFIG-DEFAULT] " + cfg.config_path + " no es un objeto JSON: se usan todos los defectos");
        cfg.por_defecto.push_back("(todos)");
        return;
    }
    cfg.leido = true;
    const char* fr = "ruta absoluta, [A-Za-z0-9_.-/], sin '..' ni '//', 2..4096";
    cadena(j, "nft_path",          fr, ruta_absoluta_valida, cfg.nft_path, cfg);
    cadena(j, "sudo_path",         fr, ruta_absoluta_valida, cfg.sudo_path, cfg);
    cadena(j, "systemctl_path",    fr, ruta_absoluta_valida, cfg.systemctl_path, cfg);
    cadena(j, "systemd_run_path",  fr, ruta_absoluta_valida, cfg.systemd_run_path, cfg);
    cadena(j, "ip_path",           fr, ruta_absoluta_valida, cfg.ip_path, cfg);
    cadena(j, "backup_dir",        fr, ruta_absoluta_valida, cfg.backup_dir, cfg);
    cadena(j, "log_path",          fr, ruta_absoluta_valida, cfg.log_path, cfg);
    cadena(j, "forensic_log_path", fr, ruta_absoluta_valida, cfg.forensic_log_path, cfg);
    cadena(j, "table_name", "empieza por letra, [A-Za-z0-9_], 1..32", tabla_nft_valida, cfg.table_name, cfg);
    cadena(j, "isolate_interface", "[A-Za-z0-9_.-], 1..15, ni '.' ni '..'", interfaz_valida,
           cfg.isolate_interface, cfg);
    entero(j, "rollback_timeout_sec", 30, 3600, cfg.rollback_timeout_sec, cfg);
    booleano(j, "auto_isolate", cfg.auto_isolate, cfg);
    real01(j, "threat_score_threshold", cfg.threat_score_threshold, cfg);

    lista_de<std::string>(j, "whitelist_ips", "IPv4 o IPv4/prefijo",
        [](const nlohmann::json& v) { return v.is_string() && ipv4_o_cidr_valida(v.get<std::string>()); },
        [](const nlohmann::json& v) { return v.get<std::string>(); }, cfg.whitelist_ips, cfg);
    lista_de<int>(j, "whitelist_ports", "un entero en [1, 65535]",
        [](const nlohmann::json& v) {
            return v.is_number_integer() && v.get<long long>() >= 1 && v.get<long long>() <= 65535;
        },
        [](const nlohmann::json& v) { return static_cast<int>(v.get<long long>()); }, cfg.whitelist_ports, cfg);
    lista_de<std::string>(j, "auto_isolate_event_types", "ransomware|lateral_movement|c2_beacon",
        [](const nlohmann::json& v) {
            if (!v.is_string()) return false;
            const auto& t = tipos_evento_conocidos();
            return std::find(t.begin(), t.end(), v.get<std::string>()) != t.end();
        },
        [](const nlohmann::json& v) { return v.get<std::string>(); }, cfg.auto_isolate_event_types, cfg);
}

}  // namespace detalle

inline IsolateConfig IsolateConfig::from_file(const std::string& path) {
    std::ifstream f(path);
    if (!f.is_open())
        throw std::runtime_error("Cannot open config: " + path);
    nlohmann::json j = nlohmann::json::parse(f);
    IsolateConfig cfg;
    cfg.config_path = path;
    detalle::aplicar(j, cfg);
    return cfg;
}

inline IsolateConfig IsolateConfig::cargar(const std::string& path) {
    try {
        return from_file(path);
    } catch (const std::exception& e) {
        IsolateConfig cfg;
        cfg.config_path = path;
        cfg.informe.push_back("[CONFIG-DEFAULT] " + path + " no se pudo leer (" + e.what() +
                              "): se usan todos los defectos (auto_isolate=false: sin aislamiento automatico)");
        cfg.por_defecto.push_back("(todos)");
        return cfg;
    }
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
