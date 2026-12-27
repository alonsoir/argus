// common/include/argus/json_estricto.hpp — [JSON-ESTRICTO-D369] DEBT-CONFIG-JSON-ESTRICTO-001: lo que un lector de JSON
// acepta sin decir nada y casi siempre es una errata. Una clave repetida la aceptan jsoncpp y nlohmann (vale la última);
// texto detrás del cierre, jsoncpp y el >> de nlohmann; comentarios y comas de más, jsoncpp (medido DAY364 y DAY369).
//
// Decisión de Alonso DAY369: se avisa y se arranca igual, con los mismos valores que antes. Cada hallazgo es un
// [CONFIG-AVISO] y cuenta para [CONFIG-RESUMEN], que se repite; y como cuenta, --check-config sale con 1 y no se
// despliega. No sustituye al lector del componente: se llama después, cuando él ya ha dado el fichero por bueno.
//
// Una pasada del analizador de nlohmann por eventos (SAX), sin construir el documento: lineal en el tamaño del fichero,
// solo al arrancar. Header-only; su test, en ml-detector/tests/unit/test_json_estricto.cpp.
#pragma once

#include "argus/config_registro.hpp"

#include <nlohmann/json.hpp>

#include <cstddef>
#include <istream>
#include <string>
#include <unordered_map>
#include <vector>

namespace argus::json_estricto {

inline constexpr std::size_t kMaxRepetidas = 20;  // las que se nombran; de las demás, cuántas son

struct Hallazgos {
    std::vector<std::string> repetidas;  // ruta de cada clave repetida (zmq.topic, lista[2].puerto), una vez cada una
    std::size_t repetidas_de_mas = 0;    // las que pasan de kMaxRepetidas
    std::string error;                   // por qué no es JSON estricto; ahí se para, y lo de detrás no se ha mirado
    bool limpio() const { return repetidas.empty() && error.empty(); }
};

namespace detalle {

class Eventos {
public:
    explicit Eventos(Hallazgos& h) : h_(h) {}

    bool null() { return valor(); }
    bool boolean(bool) { return valor(); }
    bool number_integer(nlohmann::json::number_integer_t) { return valor(); }
    bool number_unsigned(nlohmann::json::number_unsigned_t) { return valor(); }
    bool number_float(nlohmann::json::number_float_t, const std::string&) { return valor(); }
    bool string(std::string&) { return valor(); }
    bool binary(nlohmann::json::binary_t&) { return valor(); }
    bool start_object(std::size_t) { return abrir(false); }
    bool end_object() { return cerrar(); }
    bool start_array(std::size_t) { return abrir(true); }
    bool end_array() { return cerrar(); }
    bool key(std::string& k) {
        Nivel& n = pila_.back();
        n.clave = k;
        if (++n.veces[k] == 2) {
            if (h_.repetidas.size() < kMaxRepetidas) h_.repetidas.push_back(ruta());
            else ++h_.repetidas_de_mas;
        }
        return true;
    }
    bool parse_error(std::size_t, const std::string&, const nlohmann::json::exception& e) {
        h_.error = e.what();
        return false;
    }

private:
    struct Nivel {
        bool lista = false;
        std::size_t elementos = 0;                   // en una lista, los empezados
        std::string clave;                           // en un objeto, la última
        std::unordered_map<std::string, int> veces;  // en un objeto, sus claves
    };
    Hallazgos& h_;
    std::vector<Nivel> pila_;

    bool valor() {
        if (!pila_.empty() && pila_.back().lista) ++pila_.back().elementos;
        return true;
    }
    bool abrir(bool lista) {
        valor();
        pila_.emplace_back();
        pila_.back().lista = lista;
        return true;
    }
    bool cerrar() {
        pila_.pop_back();
        return true;
    }
    std::string ruta() const {
        std::string r;
        for (const Nivel& n : pila_) {
            if (n.lista) {
                r += '[';
                r += std::to_string(n.elementos - 1);
                r += ']';
            } else {
                if (!r.empty()) r += '.';
                r += n.clave;
            }
        }
        return r;
    }
};

}  // namespace detalle

inline Hallazgos revisar(std::istream& in) {
    Hallazgos h;
    detalle::Eventos ev(h);
    if (!nlohmann::json::sax_parse(in, &ev) && h.error.empty()) h.error = "sin detalle";
    return h;
}

// f: el fichero que el componente acaba de leer; se vuelve a leer desde el principio, por el mismo descriptor.
// prefijo: "" en el JSON del componente; "isolate." en isolate.json.
inline void avisar(std::istream& f, argus::config_log::Registro& reg, const std::string& prefijo = "") {
    f.clear();
    f.seekg(0);
    if (!f) {
        reg.aviso(prefijo + "fichero", "ilegible", "no se puede releer para comprobar si es JSON estricto");
        return;
    }
    const Hallazgos h = revisar(f);
    for (const std::string& r : h.repetidas) {
        reg.aviso_json(prefijo + argus::config_log::acotado(r, 120), "formato", "CFG_JSON_REPETIDA",
                       "clave repetida en el mismo objeto: se aplica la última y las anteriores no cuentan; deja solo una");
    }
    if (h.repetidas_de_mas > 0) {
        std::string msg = "y otras ";
        msg += std::to_string(h.repetidas_de_mas);
        msg += " claves repetidas más";
        reg.aviso_json(prefijo + "fichero", "formato", "CFG_JSON_REPETIDA", msg);
    }
    if (!h.error.empty()) {
        std::string msg = "no es JSON estricto (texto detrás del cierre, un comentario o una coma de más); se aplica lo que "
                          "el lector ha entendido, y de ahí en adelante no se han buscado claves repetidas: ";
        msg += argus::config_log::acotado(h.error, 200);
        reg.aviso_json(prefijo + "fichero", "formato", "CFG_JSON_NO_ESTRICTO", msg);
    }
}

}  // namespace argus::json_estricto
