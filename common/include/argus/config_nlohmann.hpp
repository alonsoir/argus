// common/include/argus/config_nlohmann.hpp — [CONFIG-REGISTRO-D359] campos de un JSON de nlohmann para
// argus::config_log::Registro. No lanzan por el valor: lo que no es del tipo pedido llega con 'valor' vacío.
#pragma once

#include "argus/config_registro.hpp"

#include <nlohmann/json.hpp>

#include <cctype>
#include <limits>
#include <string>

namespace argus::config_nlohmann {

using argus::config_log::Leido;

// El campo, o nullptr si el bloque no es un objeto o no lo trae.
inline const nlohmann::json* campo(const nlohmann::json& bloque, const std::string& clave) {
    if (!bloque.is_object()) return nullptr;
    const auto it = bloque.find(clave);
    return it == bloque.end() ? nullptr : &*it;
}

// El bloque, o un objeto vacío si falta o no es un objeto: todos sus campos salen entonces como ausentes.
inline nlohmann::json bloque(const nlohmann::json& raiz, const std::string& clave) {
    const auto* b = campo(raiz, clave);
    return b != nullptr && b->is_object() ? *b : nlohmann::json::object();
}

// Entero JSON (60.0 no lo es). Un uint64 que no cabe se satura: dará fuera de rango.
inline Leido<long long> entero(const nlohmann::json& bloque, const std::string& clave) {
    Leido<long long> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = v->dump();
    if (v->is_number_unsigned()) {
        constexpr auto kMax = std::numeric_limits<long long>::max();
        const auto u = v->get<unsigned long long>();
        l.valor = u > static_cast<unsigned long long>(kMax) ? kMax : static_cast<long long>(u);
    } else if (v->is_number_integer()) {
        l.valor = v->get<long long>();
    }
    return l;
}

inline Leido<double> real(const nlohmann::json& bloque, const std::string& clave) {
    Leido<double> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = v->dump();
    if (v->is_number()) l.valor = v->get<double>();
    return l;
}

// con_texto: admite además "true"/"false" como texto, sin distinguir mayúsculas (regla de las cabezas, DAY305).
inline Leido<bool> booleano(const nlohmann::json& bloque, const std::string& clave, bool con_texto = false) {
    Leido<bool> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = v->dump();
    if (v->is_boolean()) {
        l.valor = v->get<bool>();
    } else if (con_texto && v->is_string()) {
        auto s = v->get<std::string>();
        for (auto& ch : s) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
        if (s == "true") l.valor = true;
        if (s == "false") l.valor = false;
    }
    return l;
}

inline Leido<std::string> texto(const nlohmann::json& bloque, const std::string& clave) {
    Leido<std::string> l;
    const auto* v = campo(bloque, clave);
    if (v == nullptr) return l;
    l.hay = true;
    l.crudo = v->dump();
    if (v->is_string()) l.valor = v->get<std::string>();
    return l;
}

// config_avisos.repetir_segundos, con la misma regla y los mismos límites en todos los componentes.
inline long long repetir_segundos(const nlohmann::json& raiz, argus::config_log::Registro& reg) {
    namespace cl = argus::config_log;
    return reg.entero(cl::kCampoRepetir, entero(bloque(raiz, "config_avisos"), "repetir_segundos"), cl::kRepetirDefecto,
                      cl::kRepetirMin, cl::kRepetirMax);
}

}  // namespace argus::config_nlohmann
