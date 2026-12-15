// common/include/argus/ruta_config.hpp — [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, partes c2 y c3: qué JSON usa cada
// proceso, con la misma regla en todos (antes, un bloque en el main del firewall y rutas a mano en los demás).
//
//  - Con -c: ese JSON, el que Jenkins/Jinja/Ansible fabrican para cada instalación. Es la forma normal de arrancar.
//        [CONFIG] comp=sniffer campo=fichero valor=/etc/ml-defender/… origen=-c id=CFG_FICHERO_C msg="…"
//  - Sin -c: el JSON por defecto del componente, solo para una prueba rápida (decisión de Alonso DAY357: un admin no
//    arranca sin el JSON de su entorno). Se dice con [CONFIG-DEFAULT] … origen=defecto motivo=ausente.
//  - Con un -c vacío o fuera de /etc/ml-defender/: [CONFIG-ERROR] … motivo=vacio|prefijo y el proceso no arranca. No se
//    cambia por el defecto: arrancaría con una configuración que nadie pidió.
//
// El prefijo se mira en la ruta absoluta y normalizada, sin seguir enlaces, como safe_path::resolve_config (Consejo
// DAY125): en el lab los JSON de /etc/ml-defender/ son enlaces a /vagrant. Header-only; su test, en
// firewall-acl-agent/tests/unit/test_ruta_config.cpp (los de common/ no se lanzan: DEBT-COMMON-CTEST-SIN-LANZAR-001).
#pragma once

#include "argus/config_log.hpp"

#include <filesystem>
#include <optional>
#include <ostream>
#include <string>
#include <system_error>

namespace argus::ruta_config {

inline constexpr const char* kPrefijo = "/etc/ml-defender/";

// Los defectos, uno por componente y en un único sitio (el del firewall sigue en firewall/config_loader.hpp, DAY356).
inline constexpr const char* kSniffer        = "/etc/ml-defender/sniffer/sniffer.json";
inline constexpr const char* kSnifferLibpcap = "/etc/ml-defender/sniffer/sniffer-libpcap.json";
inline constexpr const char* kMlDetector     = "/etc/ml-defender/ml-detector/ml_detector_config.json";
inline constexpr const char* kEtcdServer     = "/etc/ml-defender/etcd-server/etcd-server.json";  // c3

// Devuelve la ruta absoluta y normalizada con la que arranca el proceso, o nullopt si no debe arrancar. arg_c: lo que
// llegó con -c (nullopt si no llegó -c). Escribe siempre una línea en log. No mira si el fichero existe: eso lo dice
// el cargador de cada componente. No lanza por la ruta.
inline std::optional<std::string> resolver(const std::string& comp, const std::optional<std::string>& arg_c,
                                           const char* defecto, std::ostream& log) {
    namespace cl = argus::config_log;
    cl::Campo c;
    c.comp = comp;
    c.campo = "fichero";
    if (!arg_c) {
        c.nivel = cl::Nivel::defecto;
        c.valor = defecto;
        c.origen = "defecto";
        c.motivo = "ausente";
        c.id = "CFG_FICHERO_DEFECTO";
        c.msg = "sin -c: JSON de configuración por defecto, solo para una prueba rápida; en una instalación, arrancar "
                "con -c y el JSON fabricado para ella";
        cl::escribir(log, c);
        return std::string(defecto);
    }
    c.origen = "-c";
    const auto rechazar = [&](const char* motivo, const char* id, const std::string& msg) -> std::optional<std::string> {
        c.nivel = cl::Nivel::error;
        c.motivo = motivo;
        c.id = id;
        c.msg = msg;
        cl::escribir(log, c);
        return std::nullopt;
    };
    // con += y no con const char* + std::string: GCC 12.2 con -O3 -flto da stringop-overflow (lección DAY355)
    std::string formato = "el proceso no arranca (formato: ruta de un fichero JSON bajo ";
    formato += kPrefijo;
    formato += ')';
    if (arg_c->empty()) {
        std::string msg = "-c llegó vacío; ";
        msg += formato;
        return rechazar("vacio", "CFG_FICHERO_VACIO", msg);
    }
    std::error_code ec;
    const auto absoluta = std::filesystem::absolute(*arg_c, ec);
    c.valor = (ec ? std::filesystem::path(*arg_c) : absoluta).lexically_normal().string();
    if (c.valor.rfind(kPrefijo, 0) != 0) {
        std::string msg = "el JSON de -c está fuera de ";
        msg += kPrefijo;
        msg += "; ";
        msg += formato;
        return rechazar("prefijo", "CFG_FICHERO_PREFIJO", msg);
    }
    c.nivel = cl::Nivel::config;
    c.id = "CFG_FICHERO_C";
    c.msg = "JSON de configuración recibido con -c";
    cl::escribir(log, c);
    return c.valor;
}

}  // namespace argus::ruta_config
