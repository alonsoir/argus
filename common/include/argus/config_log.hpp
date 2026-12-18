// common/include/argus/config_log.hpp — [CONFIG-CLAVE-VALOR-D356] una línea de configuración por campo, en formato
// clave=valor, para que un recolector (Kibana o lo que venga, DEBT-LOG-ARQUITECTURA-001) la parta sin reglas a mano.
//
//   [CONFIG] comp=firewall-acl-agent campo=irp.isolate_json valor=/etc/… origen=json id=CFG_JSON msg="…"
//   [CONFIG-DEFAULT] comp=… campo=… valor=… origen=defecto motivo=ausente id=CFG_DEFECTO_AUSENTE msg="…"
//
// Decisiones de Alonso (DAY356): claves y códigos fijos y en español (comp, campo, valor, origen, motivo, id; origen
// json|defecto|-c|ninguno; motivo ausente|tipo|vacio|prefijo|rango|formato|regla|ilegible|sin_uso), iguales en todos los idiomas para poder buscar en
// los logs de todas las instalaciones a la vez; solo msg es texto para la persona y se traducirá algún día con un
// catálogo por id (DEBT-LOG-I18N-001). Hoy msg va en español y escrito aquí.
//
// Un valor sin espacios, comillas, '=', '\' ni caracteres de control va tal cual; si no (y msg siempre), entre
// comillas, con \" \\ \n \r \t y \xHH escapados: una línea de log es siempre una línea. La línea se compone entera y
// se escribe de una vez (lección DAY352: una línea escrita con varios << la parte otro hilo). Header-only; su test, en
// firewall-acl-agent/tests/unit/test_config_log.cpp (los de common/ no se lanzan: DEBT-COMMON-CTEST-SIN-LANZAR-001).
#pragma once

#include <cstdio>
#include <ostream>
#include <string>
#include <string_view>

namespace argus::config_log {

// error: el proceso no arranca [RUTA-CONFIG-D357]. aviso: falta algo sin defecto posible y sigue sin ello [D359]
enum class Nivel { config, defecto, obsoleto, error, aviso };

inline const char* etiqueta(Nivel n) {
    switch (n) {
        case Nivel::config:   return "[CONFIG]";
        case Nivel::defecto:  return "[CONFIG-DEFAULT]";
        case Nivel::obsoleto: return "[CONFIG-OBSOLETO]";
        case Nivel::error:    return "[CONFIG-ERROR]";
        case Nivel::aviso:    return "[CONFIG-AVISO]";
    }
    return "[CONFIG]";
}

// ¿Hace falta comillas? Vacío, espacio, comillas, '=', '\' o cualquier byte de control.
inline bool necesita_comillas(std::string_view v) {
    if (v.empty()) return true;
    for (const char ch : v) {
        const auto c = static_cast<unsigned char>(ch);  // explícito: ml-detector compila con -Wsign-conversion [D357]
        if (c <= 0x20 || c == 0x7f || c == '"' || c == '=' || c == '\\') return true;
    }
    return false;
}

// Siempre entre comillas, con los escapes de arriba (msg va siempre así).
inline std::string entre_comillas(std::string_view v) {
    std::string s;
    s.reserve(v.size() + 2);
    s += '"';
    for (const char ch : v) {
        const auto c = static_cast<unsigned char>(ch);
        switch (c) {
            case '"':  s += "\\\""; break;
            case '\\': s += "\\\\"; break;
            case '\n': s += "\\n";  break;
            case '\r': s += "\\r";  break;
            case '\t': s += "\\t";  break;
            default:
                if (c < 0x20 || c == 0x7f) {
                    char b[5];
                    std::snprintf(b, sizeof b, "\\x%02x", c);
                    s += b;
                } else {
                    s += ch;
                }
        }
    }
    s += '"';
    return s;
}

inline std::string valor(std::string_view v) {
    return necesita_comillas(v) ? entre_comillas(v) : std::string(v);
}

struct Campo {
    Nivel nivel = Nivel::config;
    std::string comp;
    std::string campo;
    std::string valor;
    std::string origen;   // json | defecto | -c | ninguno
    std::string motivo;   // vacío en [CONFIG]; en los demás niveles, obligatorio
    std::string id;       // CFG_…: clave del texto en el catálogo de idiomas (DEBT-LOG-I18N-001)
    std::string msg;      // texto para la persona
};

inline std::string linea(const Campo& c) {
    std::string s = etiqueta(c.nivel);
    s += " comp=" + valor(c.comp);
    s += " campo=" + valor(c.campo);
    s += " valor=" + valor(c.valor);
    s += " origen=" + valor(c.origen);
    if (!c.motivo.empty()) s += " motivo=" + valor(c.motivo);
    s += " id=" + valor(c.id);
    s += " msg=" + entre_comillas(c.msg);
    return s;
}

inline void escribir(std::ostream& os, const Campo& c);

// [CONFIG-AVISO] … origen=json: el valor está en el JSON y es válido, pero conviene revisarlo (un castigo de pruebas, algo que
// se pide y no se hace). No es un defecto: no cuenta para [CONFIG-RESUMEN] [CONFIG-REGISTRO-D359].
inline void avisar_json(std::ostream& os, const std::string& comp, const std::string& campo, const std::string& valor,
                        const std::string& motivo, const std::string& id, const std::string& msg) {
    Campo c;
    c.nivel = Nivel::aviso;
    c.comp = comp;
    c.campo = campo;
    c.valor = valor;
    c.origen = "json";
    c.motivo = motivo;
    c.id = id;
    c.msg = msg;
    escribir(os, c);
}

// Compone la línea entera y la escribe con una sola llamada (sputn) más el salto, y vacía.
inline void escribir(std::ostream& os, const Campo& c) {
    const std::string s = linea(c) + '\n';
    os.write(s.data(), static_cast<std::streamsize>(s.size()));
    os.flush();
}

}  // namespace argus::config_log
