// common/include/argus/config_jsoncpp.hpp — [CONFIG-REGISTRO-D359] campos de un JSON de jsoncpp para
// argus::config_log::Registro, con las mismas reglas que argus/config_nlohmann.hpp. No lanzan por el valor: lo que no es del
// tipo pedido llega con 'valor' vacío (los as…() de jsoncpp sí lanzan, y un texto en un entero dejaba sin arrancar).
// Su test, en sniffer/tests/test_config_sniffer.cpp.
#pragma once

#include "argus/config_registro.hpp"

#include <json/json.h>

#include <cctype>
#include <limits>
#include <string>

namespace argus::config_jsoncpp {

using argus::config_log::Leido;

// El campo, o nullptr si el bloque no es un objeto o no lo trae.
inline const Json::Value* campo(const Json::Value& bloque, const std::string& clave) {
    if (!bloque.isObject()) return nullptr;
    return bloque.find(clave.data(), clave.data() + clave.size());
}

// El bloque, o un objeto vacío si falta o no es un objeto: todos sus campos salen entonces como ausentes.
inline Json::Value bloque(const Json::Value& raiz, const std::string& clave) {
    const auto* b = campo(raiz, clave);
    return b != nullptr && b->isObject() ? *b : Json::Value(Json::objectValue);
}

// Tal como venía, en una línea.
inline std::string crudo(const Json::Value& v) {
    Json::StreamWriterBuilder w;
    w["indentation"] = "";
    w["emitUTF8"] = true;
    w["precision"] = 15;  // con los 17 por defecto, 3.1 sale 3.1000000000000001
    return Json::writeString(w, v);
}

// Entero JSON (60.0 no lo es). Un uint64 que no cabe se satura: dará fuera de rango.
inline Leido<long long> entero(const Json::Value& bloque, const std::string& clave) {
    Leido<long long> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = crudo(*v);
    if (v->type() == Json::uintValue) {
        constexpr auto kMax = std::numeric_limits<long long>::max();
        const auto u = v->asLargestUInt();
        l.valor = u > static_cast<Json::LargestUInt>(kMax) ? kMax : static_cast<long long>(u);
    } else if (v->type() == Json::intValue) {
        l.valor = static_cast<long long>(v->asLargestInt());
    }
    return l;
}

inline Leido<double> real(const Json::Value& bloque, const std::string& clave) {
    Leido<double> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = crudo(*v);
    if (v->type() == Json::realValue || v->type() == Json::intValue || v->type() == Json::uintValue) l.valor = v->asDouble();
    return l;
}

// con_texto: admite además "true"/"false" como texto, sin distinguir mayúsculas (regla de las cabezas, DAY305).
inline Leido<bool> booleano(const Json::Value& bloque, const std::string& clave, bool con_texto = false) {
    Leido<bool> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = crudo(*v);
    if (v->isBool()) {
        l.valor = v->asBool();
    } else if (con_texto && v->isString()) {
        auto s = v->asString();
        for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
        if (s == "true") l.valor = true;
        if (s == "false") l.valor = false;
    }
    return l;
}

inline Leido<std::string> texto(const Json::Value& bloque, const std::string& clave) {
    Leido<std::string> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = crudo(*v);
    if (v->isString()) l.valor = v->asString();
    return l;
}

// config_avisos.repetir_segundos, con la misma regla y los mismos límites en todos los componentes.
inline long long repetir_segundos(const Json::Value& raiz, argus::config_log::Registro& reg) {
    namespace cl = argus::config_log;
    return reg.entero(cl::kCampoRepetir, entero(bloque(raiz, "config_avisos"), "repetir_segundos"), cl::kRepetirDefecto,
                      cl::kRepetirMin, cl::kRepetirMax);
}

}  // namespace argus::config_jsoncpp
