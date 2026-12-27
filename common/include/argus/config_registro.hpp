// common/include/argus/config_registro.hpp — [CONFIG-REGISTRO-D359] DEBT-LAB-RUNTIME-STANDARD-001, parte d: la regla del JSON
// (DAY291, DAY308), una sola vez para todos los componentes.
//
//  - Un campo del JSON válido se aplica y se dice: [CONFIG] … origen=json.
//  - Ausente, de otro tipo o fuera de rango: se aplica el defecto del código, se dice con [CONFIG-DEFAULT] … origen=defecto
//    motivo=ausente|tipo|rango|formato|regla (vacio y prefijo, en las rutas), con el formato y los límites en msg, y el proceso arranca igual.
//    regla: el campo vale por sí solo pero no con otro (idle_timeout_s y cleanup_interval_ms, en el sniffer).
//  - Si falta algo que no tiene defecto posible: [CONFIG-AVISO] … origen=ninguno (decisión de Alonso DAY359).
//  - Mientras quede algo de lo anterior, una línea por proceso al arrancar y cada config_avisos.repetir_segundos:
//        [CONFIG-RESUMEN] comp=ml-detector defectos=1 avisos=0 campos=ml.ddos_v2.k_ratio id=CFG_RESUMEN msg="…"
//    Sin nada que arreglar, ninguna. Los campos obsoletos se dicen una vez y no se repiten: no cambian nada.
//
// No conoce ninguna biblioteca de JSON: cada componente lee su campo y lo pasa en un Leido (con nlohmann,
// argus/config_nlohmann.hpp; con jsoncpp, argus/config_jsoncpp.hpp). Coste lineal en el número de campos, solo al arrancar; repetir el resumen no recorre nada.
// Header-only; su test, en ml-detector/tests/unit/test_config_registro.cpp.
#pragma once

#include "argus/config_log.hpp"

#include <algorithm>
#include <chrono>
#include <cstddef>
#include <cstdio>
#include <optional>
#include <ostream>
#include <string>
#include <utility>
#include <vector>

namespace argus::config_log {

// Lo que había en el JSON para un campo.
template <typename T>
struct Leido {
    bool hay = false;         // el campo está
    std::optional<T> valor;   // vacío si no es del tipo pedido
    std::string crudo;        // tal como venía, para el aviso
};

inline constexpr const char* kCampoRepetir = "config_avisos.repetir_segundos";
inline constexpr long long kRepetirDefecto = 3600;
inline constexpr long long kRepetirMin = 60;
inline constexpr long long kRepetirMax = 86400;

inline std::string numero(double x) {
    char b[32];
    std::snprintf(b, sizeof b, "%g", x);
    return b;
}

// Lo recibido, acotado: un JSON mal hecho no llena el log. No parte un carácter UTF-8.
inline std::string acotado(const std::string& s, std::size_t max = 80) {
    if (s.size() <= max) return s;
    std::size_t n = max;
    while (n > 0 && (static_cast<unsigned char>(s[n]) & 0xC0) == 0x80) --n;
    std::string r = s.substr(0, n);
    r += "...";
    return r;
}

class Registro {
public:
    Registro(std::string comp, std::ostream& log) : comp_(std::move(comp)), log_(&log) {}

    // ¿El JSON trae un valor del tipo pedido y en [mn, mx]? No escribe nada: sirve para mirar una regla entre campos antes
    // de registrarlos, y así cada campo se dice una sola vez.
    template <typename T>
    static bool vale(const Leido<T>& l, T mn, T mx) { return l.valor && *l.valor >= mn && *l.valor <= mx; }

    // detalle: lo que significa el defecto para quien lo lee ("cabeza APAGADA"); puede ir vacío.
    // regla: si no va vacía, el valor del JSON incumple esa regla con otro campo y se aplica el defecto.
    long long entero(const std::string& campo, const Leido<long long>& l, long long def, long long mn, long long mx,
                     const std::string& detalle = "", const std::string& regla = "") {
        std::string f = "entero en [";
        f += std::to_string(mn);
        f += ", ";
        f += std::to_string(mx);
        f += ']';
        const bool bien = vale(l, mn, mx);
        if (bien && regla.empty()) return json(campo, std::to_string(*l.valor)), *l.valor;
        return defecto(campo, std::to_string(def), bien ? "regla" : motivo(l), bien ? regla : f, l.crudo, detalle), def;
    }

    double real(const std::string& campo, const Leido<double>& l, double def, double mn, double mx,
                const std::string& detalle = "", const std::string& regla = "") {
        std::string f = "número en [";
        f += numero(mn);
        f += ", ";
        f += numero(mx);
        f += ']';
        const bool bien = vale(l, mn, mx);
        if (bien && regla.empty()) return json(campo, numero(*l.valor)), *l.valor;
        return defecto(campo, numero(def), bien ? "regla" : motivo(l), bien ? regla : f, l.crudo, detalle), def;
    }

    bool booleano(const std::string& campo, const Leido<bool>& l, bool def, const std::string& detalle = "") {
        if (l.valor) return json(campo, *l.valor ? "true" : "false"), *l.valor;
        return defecto(campo, def ? "true" : "false", motivo(l), "true|false", l.crudo, detalle), def;
    }

    // Texto: 'sirve' lo decide quien llama (una ruta, una lista de valores); 'formato' se lo explica a la persona.
    std::string texto(const std::string& campo, const Leido<std::string>& l, const std::string& def, bool sirve,
                      const std::string& formato, const std::string& detalle = "") {
        if (l.valor && sirve) return json(campo, *l.valor), *l.valor;
        return defecto(campo, def, l.valor ? "formato" : motivo(l), formato, l.crudo, detalle), def;
    }

    void json(const std::string& campo, const std::string& valor) {
        Campo c = base(Nivel::config, campo, valor, "json", "", "CFG_JSON");
        c.msg = "valor del JSON";
        escribir(*log_, c);
    }

    void defecto(const std::string& campo, const std::string& valor, const std::string& motivo, const std::string& formato,
                 const std::string& crudo = "", const std::string& detalle = "") {
        std::string id = "CFG_DEFECTO_";  // CFG_DEFECTO_AUSENTE, _TIPO, _RANGO, _FORMATO, _REGLA, _VACIO, _PREFIJO
        for (const char ch : motivo) id += ch >= 'a' && ch <= 'z' ? static_cast<char>(ch - 'a' + 'A') : ch;
        Campo c = base(Nivel::defecto, campo, valor, "defecto", motivo, id);
        if (motivo == "ausente") {
            c.msg = "falta en el JSON";
        } else {
            c.msg = "valor no válido en el JSON: ";
            c.msg += acotado(crudo);
        }
        c.msg += motivo == "regla" ? "; no cumple la regla: " : "; formato: ";
        c.msg += formato;
        c.msg += "; se aplica el valor por defecto";
        if (!detalle.empty()) {
            c.msg += ": ";
            c.msg += detalle;
        }
        escribir(*log_, c);
        contar(defectos_, campo);
    }

    // Una lista del JSON con elementos que no valen: se aplican los demás y cuenta como defecto, porque hay que arreglarla.
    void parcial(const std::string& campo, const std::string& valor, const std::string& formato, const std::string& crudo) {
        Campo c = base(Nivel::defecto, campo, valor, "json", "formato", "CFG_LISTA_PARCIAL");
        c.msg = "elementos no válidos, descartados: ";
        c.msg += acotado(crudo);
        c.msg += "; formato: ";
        c.msg += formato;
        c.msg += "; se aplican los demás";
        escribir(*log_, c);
        contar(defectos_, campo);
    }

    void obsoleto(const std::string& campo, const std::string& msg) {
        Campo c = base(Nivel::obsoleto, campo, "", "json", "sin_uso", "CFG_OBSOLETO");
        c.msg = msg;
        escribir(*log_, c);
    }

    // Un bloque que el JSON no trae a propósito (una cabeza que esta instalación no usa): no hay defecto ni nada que
    // arreglar, así que no cuenta para [CONFIG-RESUMEN]. [CONFIG-RETIRADOS-D360]
    void no_configurado(const std::string& campo, const std::string& msg) {
        Campo c = base(Nivel::config, campo, "", "ninguno", "", "CFG_NO_CONFIGURADO");
        c.msg = msg;
        escribir(*log_, c);
    }

    // Falta, o no vale, y no hay defecto posible: el proceso sigue sin ello.
    void aviso(const std::string& campo, const std::string& motivo, const std::string& msg) {
        Campo c = base(Nivel::aviso, campo, "", "ninguno", motivo, "CFG_SIN_DEFECTO");
        c.msg = msg;
        escribir(*log_, c);
        contar(avisos_, campo);
    }

    // [JSON-ESTRICTO-D369] El valor está en el JSON y se aplica, pero el fichero tiene algo que arreglar (una clave repetida,
    // argus/json_estricto.hpp). Cuenta como aviso: se repite en el resumen y --check-config lo rechaza.
    void aviso_json(const std::string& campo, const std::string& motivo, const std::string& id, const std::string& msg) {
        Campo c = base(Nivel::aviso, campo, "", "json", motivo, id);
        c.msg = msg;
        escribir(*log_, c);
        contar(avisos_, campo);
    }

    // Un defecto que ya ha escrito otro (la ruta del JSON sin -c, argus/ruta_config.hpp): solo cuenta para el resumen.
    void contar_defecto(const std::string& campo) { contar(defectos_, campo); }

    std::size_t defectos() const { return defectos_; }
    std::size_t avisos() const { return avisos_; }

    // La línea del resumen, sin salto; vacía si no hay nada que arreglar.
    std::string resumen() const {
        if (defectos_ + avisos_ == 0) return "";
        std::string s = "[CONFIG-RESUMEN] comp=";
        s += argus::config_log::valor(comp_);
        s += " defectos=";
        s += std::to_string(defectos_);
        s += " avisos=";
        s += std::to_string(avisos_);
        s += " campos=";
        s += argus::config_log::valor(campos_);
        s += " id=CFG_RESUMEN msg=";
        s += entre_comillas("hay campos que no salen del JSON: revísalos; al arrancar se dijo el motivo de cada uno");
        return s;
    }

    void escribir_resumen() const {
        std::string s = resumen();
        if (s.empty()) return;
        s += '\n';
        log_->write(s.data(), static_cast<std::streamsize>(s.size()));
        log_->flush();
    }

private:
    std::string comp_;
    std::ostream* log_;
    std::size_t defectos_ = 0;
    std::size_t avisos_ = 0;
    std::string campos_;  // separados por comas, en el orden en que se leyeron

    template <typename T>
    static const char* motivo(const Leido<T>& l) {
        return !l.hay ? "ausente" : !l.valor ? "tipo" : "rango";
    }

    Campo base(Nivel n, const std::string& campo, const std::string& valor, const char* origen, const std::string& motivo,
               const std::string& id) const {
        Campo c;
        c.nivel = n;
        c.comp = comp_;
        c.campo = campo;
        c.valor = valor;
        c.origen = origen;
        c.motivo = motivo;
        c.id = id;
        return c;
    }

    void contar(std::size_t& n, const std::string& campo) {
        ++n;
        if (!campos_.empty()) campos_ += ',';
        campos_ += campo;
    }
};

// Cuándo toca repetir el resumen. Reloj monótono: un salto de hora no lo adelanta ni lo retrasa.
class Repetidor {
public:
    using Reloj = std::chrono::steady_clock;
    Repetidor(long long segundos, Reloj::time_point ahora)
        : cada_(std::max(segundos, 1LL)), ultima_(ahora) {}
    bool toca(Reloj::time_point ahora) {
        if (ahora - ultima_ < cada_) return false;
        ultima_ = ahora;
        return true;
    }

private:
    std::chrono::seconds cada_;
    Reloj::time_point ultima_;
};

}  // namespace argus::config_log
