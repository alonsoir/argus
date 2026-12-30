// Cabeza DDoS v2 FACTORIZADA (DAY293, bloque 1 en docs/ml-heads/bloque1_day293.md).
// Etapa 1: victim_rate_ratio >= K (K global, en el JSON del ml-detector). Etapa 2: RandomForest sobre los 6 rasgos de flujo
// del contrato v2 (ddos_embedded), generado en ddos_v2_forest_inline.hpp. Rasgos CRUDOS, sin escalado.
// Paridad con sklearn: rasgo float promovido a double frente a umbral double; p = suma en orden de árbol / kNumTrees;
// clase 1 si p1 > p0 (empate -> 0). Si la etapa 1 no pasa: p0 = p1 = 0 y clase 0.
#pragma once

#include <cstddef>
#include <cstdint>

#include "ml_defender/ddos_v2_forest_inline.hpp"

namespace ml_defender::ddos_v2 {

// [DDOS-V2-D293] identidad del modelo (consolidado f3d6b261, bloque 1 DAY293). Mantener en sintonía con la cabecera
// de ddos_v2_forest_inline.hpp al regenerarlo (deuda: que lo emita el exportador).
inline constexpr const char* kModelName = "ddos_v2_fact_rf";
inline constexpr const char* kModelVersion = "day293-f3d6b261";

// [DDOS-ETAPA1-D298] Estado de la victima segun la histeresis del sniffer (DDoSFeatures.victim_state). Valores
// alineados con protobuf::VictimState (zmq_handler.cpp lo comprueba con static_assert); la cabecera no depende del proto.
enum class EstadoVictima : int { Desconocido = 0, Frio = 1, Normal = 2, BajoPresion = 3, Aceptada = 4 };

// Etapa 1. BajoPresion: pasa siempre (la EWMA del sniffer esta congelada y el episodio sigue). Frio: nunca (ratio
// sin base). Aceptada [DDOS-NIVELES-D371]: pasa siempre, para saber que opina el modelo; actua() no actua. Normal: ratio >= k. Desconocido o valor no previsto: regla antigua (ratio >= k).
inline bool etapa1_pasa(EstadoVictima e, float ratio, double k) noexcept {
    switch (e) {
        case EstadoVictima::BajoPresion:
        case EstadoVictima::Aceptada: return true;
        case EstadoVictima::Frio: return false;
        default: return static_cast<double>(ratio) >= k;
    }
}

struct Input {
    float syn_ack_ratio;
    float mean_packet_size;
    float reflection_signature;
    float packet_size_entropy;
    float flow_packet_count;
    float flow_completion_rate;
    float victim_rate_ratio;
};

struct Result {
    bool stage1 = false;
    double p0 = 0.0;
    double p1 = 0.0;
    int clase = 0;
};

inline Result evaluate(const Input& in, double k,
                       EstadoVictima estado = EstadoVictima::Desconocido) noexcept {  // [DDOS-ETAPA1-D298]
    Result r;
    r.stage1 = etapa1_pasa(estado, in.victim_rate_ratio, k);
    if (!r.stage1) {
        return r;
    }
    const float x[kNumFeatures] = {in.syn_ack_ratio, in.mean_packet_size, in.reflection_signature,
                                   in.packet_size_entropy, in.flow_packet_count, in.flow_completion_rate};
    double s0 = 0.0;
    double s1 = 0.0;
    for (std::size_t t = 0; t < kNumTrees; ++t) {
        const Node* tree = kTrees[t];
        int32_t i = 0;
        while (tree[i].feature >= 0) {
            i = (static_cast<double>(x[tree[i].feature]) <= tree[i].threshold) ? tree[i].left : tree[i].right;
        }
        s0 += tree[i].p0;
        s1 += tree[i].p1;
    }
    r.p0 = s0 / static_cast<double>(kNumTrees);
    r.p1 = s1 / static_cast<double>(kNumTrees);
    r.clase = (r.p1 > r.p0) ? 1 : 0;
    return r;
}

// [DDOS-NIVELES-D371] ¿Hay que actuar? El modelo ve ataque y el trafico de la victima no esta entre lo que acepto el administrador.
inline bool actua(const Result& r, EstadoVictima estado) noexcept {
    return r.clase == 1 && estado != EstadoVictima::Aceptada;
}

}  // namespace ml_defender::ddos_v2
