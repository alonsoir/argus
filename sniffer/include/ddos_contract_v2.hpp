// sniffer/include/ddos_contract_v2.hpp
// [DDOS-V2-D286] Contrato DDoS v2: funciones puras, sin dependencias.
// Rasgos que dependen del paquete o de la ventana del kernel (no de FlowStatistics).
#pragma once
#include <string>  // [DDOS-ESTADO-PERSIST-D299]
#include <cstdint>

namespace argus::ddos {

// Puertos de servicio UDP explotados en reflexion/amplificacion.
inline constexpr bool is_reflection_service_port(uint16_t p) noexcept {
    switch (p) {
        case 17: case 19: case 53: case 69: case 111: case 123: case 137: case 138:
        case 161: case 389: case 1434: case 1900: case 3702: case 5683: case 11211:
            return true;
        default:
            return false;
    }
}

// 1 si el paquete es UDP desde un puerto de servicio reflejable hacia un puerto alto.
inline constexpr float reflection_signature(uint8_t proto, uint16_t sport, uint16_t dport) noexcept {
    return (proto == 17 && is_reflection_service_port(sport) && dport >= 1024) ? 1.0f : 0.0f;
}

// Paquetes por segundo de la victima en la ventana del kernel. window_ms debe ser > 0.
inline constexpr float victim_pps(uint64_t d_pkts, uint64_t window_ms) noexcept {
    return static_cast<float>(static_cast<double>(d_pkts) * 1000.0 / static_cast<double>(window_ms));
}

// Tests en compilacion.
static_assert(reflection_signature(17, 53, 40000) == 1.0f, "DNS reflejado");
static_assert(reflection_signature(17, 123, 1024) == 1.0f, "NTP reflejado, limite 1024");
static_assert(reflection_signature(17, 40000, 53) == 0.0f, "consulta DNS legitima");
static_assert(reflection_signature(6, 53, 40000) == 0.0f, "TCP no cuenta");
static_assert(reflection_signature(17, 53, 1023) == 0.0f, "destino no alto");
static_assert(reflection_signature(17, 8080, 40000) == 0.0f, "puerto no reflejable");
static_assert(victim_pps(100, 1000) == 100.0f, "100 pkts en 1 s");
static_assert(victim_pps(50, 500) == 100.0f, "50 pkts en 0,5 s");

// [DDOS-H2-D286] H2: escalada por victima = pps_ventana / max(EWMA previa, suelo).
// [DDOS-HYST-D291] Histeresis: estado bajo_presion por victima. Entra con ratio >= k_in
// (solo clave caliente), sale con ratio < k_out. [DDOS-ETAPA1-D298] Dentro, la EWMA se CONGELA (antes
// aprendia con alfa lento 1/tau_s y absorbia un ataque sostenido en ~15-25 min, medido DAY297-298); una
// clave FRIA entra con pps >= abs_pps; una ventana sin trafico termina el episodio y no toca la EWMA. Medido DAY291: sin
// histeresis un flood de 7x
// desaparecia en ~5 s por UNA ventana de jitter (ratio 4,95 < 5). Offline (18 dias, 83
// arranques): k_in=3, k_out=1,5, tau=3600 s sostienen 30 y 60 pps los 90 s y cuestan 33
// episodios de ambiente (max 10 s). Los valores vivos vienen de sniffer.json; estos son los
// DEFECTOS validados, que se usan con aviso [CONFIG-DEFAULT] si el JSON falta o es invalido.
struct VictimEwmaParams {
    double alpha = 0.1;             // por ventana, fuera de bajo_presion
    double abs_pps = 200.0;         // [DDOS-ETAPA1-D298] clave fria entra en bajo_presion con pps >= abs_pps
    double k_in = 3.0;              // entra con ratio >= k_in
    double k_out = 1.5;             // sale con ratio < k_out
    uint64_t warm_windows = 30;     // ventanas vistas para poder entrar (clave caliente)
    double floor_pps = 10.0;        // suelo del denominador
    uint64_t evict_windows = 3600;  // ventanas sin aparecer -> la clave se olvida, si no tiene historia
    uint64_t memoria_ventanas = 3024000;  // [DDOS-MEMORIA-D371] idem para una victima con historia (35 dias a 1000 ms)
    uint64_t memoria_max = 200000;        // [DDOS-MEMORIA-D371] victimas recordadas como mucho
    double interval_ms = 1000.0;    // ventana nominal del lector (ddos_kernel_agg_interval_ms)
    double niveles_margen = 1.5;                // [DDOS-NIVELES-D371] ver ddos_niveles.hpp
    uint64_t niveles_max = 1000;                // [DDOS-NIVELES-D371] victimas apuntadas para el administrador, como mucho
    uint64_t niveles_caducidad_dias = 35;       // [DDOS-CADUCIDAD-D372] dias sin usarse hasta que un nivel deja de valer
    std::string niveles_ruta = "/var/lib/argus/sniffer/ddos_niveles.csv";            // [DDOS-NIVELES-D371] lo escribe argus-ddos
    std::string presion_ruta = "/var/lib/argus/sniffer/ddos_presion.csv";            // [DDOS-NIVELES-D371] lo escribe el sniffer
    uint64_t arranque_ventanas = 5; // [DDOS-ESTADO-ARRANQUE-D299] plazo sin foto del agregador aceptado como arranque
    std::string estado_ruta = "/var/lib/argus/sniffer/ddos_victim_estado.csv";  // [DDOS-ESTADO-PERSIST-D299]
    uint64_t estado_volcado_ventanas = 60;      // [DDOS-ESTADO-PERSIST-D299] volcado periodico del estado
    uint64_t estado_max_edad_ventanas = 3024000;  // [DDOS-ESTADO-PERSIST-D299] [DDOS-MEMORIA-D371] caducidad al restaurar
};

// Rangos aceptados (inclusive). Documentados tambien en sniffer.json.
inline constexpr double kVictimEwmaAlphaMin = 0.001, kVictimEwmaAlphaMax = 1.0;
inline constexpr double kVictimEwmaAbsPpsMin = 1.0, kVictimEwmaAbsPpsMax = 1.0e6;  // [DDOS-ETAPA1-D298]
inline constexpr double kVictimEwmaKInMin = 1.1, kVictimEwmaKInMax = 100.0;
inline constexpr double kVictimEwmaKOutMin = 1.0, kVictimEwmaKOutMax = 99.0;
inline constexpr double kVictimEwmaWarmMin = 0.0, kVictimEwmaWarmMax = 3600.0;
inline constexpr double kVictimEwmaFloorMin = 0.1, kVictimEwmaFloorMax = 1.0e6;
inline constexpr double kVictimEwmaEvictMin = 60.0, kVictimEwmaEvictMax = 86400.0;
inline constexpr double kVictimMemoriaMin = 3600.0, kVictimMemoriaMax = 31536000.0;      // [DDOS-MEMORIA-D371]
inline constexpr double kVictimNivelesMargenMin = 1.1, kVictimNivelesMargenMax = 10.0;     // [DDOS-NIVELES-D371]
inline constexpr double kVictimNivelesMaxMin = 10.0, kVictimNivelesMaxMax = 100000.0;     // [DDOS-NIVELES-D371]
inline constexpr double kVictimNivelesCaducidadMin = 1.0, kVictimNivelesCaducidadMax = 365.0;  // [DDOS-CADUCIDAD-D372]
inline constexpr double kVictimMemoriaTopeMin = 1000.0, kVictimMemoriaTopeMax = 1000000.0;  // [DDOS-MEMORIA-D371]
inline constexpr double kVictimArranqueVentanasMin = 2.0, kVictimArranqueVentanasMax = 60.0;  // [DDOS-ESTADO-ARRANQUE-D299]
inline constexpr double kVictimEstadoVolcadoMin = 5.0, kVictimEstadoVolcadoMax = 3600.0;   // [DDOS-ESTADO-PERSIST-D299]
inline constexpr double kVictimEstadoEdadMin = 60.0, kVictimEstadoEdadMax = 31536000.0;    // [DDOS-ESTADO-PERSIST-D299]

inline bool victim_ewma_in_range(double x, double lo, double hi) noexcept { return x >= lo && x <= hi; }

// [DDOS-ESTADO-PERSIST-D299] ruta absoluta de fichero: empieza por '/', no acaba en '/', sin saltos de linea.
inline bool victim_estado_ruta_ok(const std::string& r) noexcept {
    return r.size() > 1 && r.front() == '/' && r.back() != '/' && r.find('\n') == std::string::npos;
}

// Validacion completa: rangos + regla cruzada (k_out < k_in).
inline bool victim_ewma_params_ok(const VictimEwmaParams& p) noexcept {
    return victim_ewma_in_range(p.alpha, kVictimEwmaAlphaMin, kVictimEwmaAlphaMax) &&
           victim_ewma_in_range(p.abs_pps, kVictimEwmaAbsPpsMin, kVictimEwmaAbsPpsMax) &&
           victim_ewma_in_range(p.k_in, kVictimEwmaKInMin, kVictimEwmaKInMax) &&
           victim_ewma_in_range(p.k_out, kVictimEwmaKOutMin, kVictimEwmaKOutMax) &&
           victim_ewma_in_range(static_cast<double>(p.warm_windows), kVictimEwmaWarmMin, kVictimEwmaWarmMax) &&
           victim_ewma_in_range(p.floor_pps, kVictimEwmaFloorMin, kVictimEwmaFloorMax) &&
           victim_ewma_in_range(static_cast<double>(p.evict_windows), kVictimEwmaEvictMin, kVictimEwmaEvictMax) &&
           victim_ewma_in_range(static_cast<double>(p.memoria_ventanas), kVictimMemoriaMin, kVictimMemoriaMax) &&
           victim_ewma_in_range(p.niveles_margen, kVictimNivelesMargenMin, kVictimNivelesMargenMax) &&
           victim_ewma_in_range(static_cast<double>(p.niveles_max), kVictimNivelesMaxMin, kVictimNivelesMaxMax) &&
           victim_ewma_in_range(static_cast<double>(p.niveles_caducidad_dias), kVictimNivelesCaducidadMin,
                                kVictimNivelesCaducidadMax) &&
           victim_estado_ruta_ok(p.niveles_ruta) && victim_estado_ruta_ok(p.presion_ruta) &&
           victim_ewma_in_range(static_cast<double>(p.memoria_max), kVictimMemoriaTopeMin, kVictimMemoriaTopeMax) &&
           victim_ewma_in_range(static_cast<double>(p.arranque_ventanas), kVictimArranqueVentanasMin,
                                kVictimArranqueVentanasMax) &&  // [DDOS-ESTADO-ARRANQUE-D299]
           victim_ewma_in_range(static_cast<double>(p.estado_volcado_ventanas), kVictimEstadoVolcadoMin,
                                kVictimEstadoVolcadoMax) &&  // [DDOS-ESTADO-PERSIST-D299]
           victim_ewma_in_range(static_cast<double>(p.estado_max_edad_ventanas), kVictimEstadoEdadMin,
                                kVictimEstadoEdadMax) &&
           victim_estado_ruta_ok(p.estado_ruta) &&
           p.interval_ms > 0.0 && p.k_out < p.k_in;
}

struct VictimEwmaState {
    double ewma = 0.0;
    uint64_t last_seq = 0;
    uint64_t seen = 0;          // ventanas en que la victima aparecio (delta > 0)
    bool bajo_presion = false;  // [DDOS-HYST-D291]
    // [DDOS-MEMORIA-D371] lo que trae una restauracion, para que un reinicio no alargue la memoria de nadie:
    uint32_t prestadas = 0;        // ventanas de seen que no son suyas (al restaurar, seen sube a warm_windows)
    uint64_t silencio_previo = 0;  // ventanas sin trafico que ya llevaba al arrancar
};

// [DDOS-MEMORIA-D371] con historia = vista de verdad en warm_windows ventanas o mas
inline bool victim_ewma_con_historia(const VictimEwmaState& s, const VictimEwmaParams& p) noexcept {
    return s.seen >= p.warm_windows + s.prestadas;
}

// Ventanas seguidas sin trafico de la victima, contadas en la ventana seq
inline uint64_t victim_ewma_silencio(const VictimEwmaState& s, uint64_t seq) noexcept {
    return s.silencio_previo + (seq > s.last_seq ? seq - s.last_seq : 0);
}

// Una victima con historia se recuerda memoria_ventanas aunque calle; las demas, evict_windows
inline bool victim_ewma_olvidada(const VictimEwmaState& s, uint64_t seq, const VictimEwmaParams& p) noexcept {
    const uint64_t larga = p.memoria_ventanas > p.evict_windows ? p.memoria_ventanas : p.evict_windows;
    return victim_ewma_silencio(s, seq) > (victim_ewma_con_historia(s, p) ? larga : p.evict_windows);
}

// [DDOS-ETAPA1-D298] Estado de la victima. Valores alineados con protobuf VictimState (0 = sin estado).
// Aceptada [DDOS-NIVELES-D371]: bajo presion, pero dentro de lo que el administrador acepto para esa hora.
enum class VictimEwmaEstado : uint8_t { Frio = 1, Normal = 2, BajoPresion = 3, Aceptada = 4 };

inline VictimEwmaEstado victim_ewma_estado(const VictimEwmaState& s, const VictimEwmaParams& p) noexcept {
    if (s.bajo_presion) return VictimEwmaEstado::BajoPresion;
    return (s.seen < p.warm_windows) ? VictimEwmaEstado::Frio : VictimEwmaEstado::Normal;
}

// Un paso por ventana en que la victima aparece. Devuelve el ratio de ESTA ventana contra la EWMA previa.
// [DDOS-SILENCIO-D370] Las ventanas sin trafico terminan el episodio, si lo habia, y no ensenan nada: la EWMA se queda como
// estaba. Antes contaban como pps 0 y la bajaban: tras un corte de 11 s, una victima estable de 30 pps o mas volvia con
// ratio >= k_in, entraba en bajo_presion con la base por los suelos y ya no salia (medido DAY370).
// [DDOS-ETAPA1-D298] Dentro de bajo_presion la EWMA no cambia (congelada: no aprende del trafico de presion). Entrada: clave caliente con
// ratio >= k_in; clave fria (seen < warm_windows) con pps >= abs_pps.
// Si la clave reaparece cuando ya estaba olvidada (victim_ewma_olvidada), empieza de cero.
inline double victim_ewma_step(VictimEwmaState& s, uint64_t seq, double pps,
                               const VictimEwmaParams& p) noexcept {
    if (s.seen > 0 && victim_ewma_olvidada(s, seq, p)) s = VictimEwmaState{};
    double prior = 0.0;
    if (s.seen > 0) {
        const uint64_t gap = (seq > s.last_seq) ? (seq - s.last_seq) : 1;
        prior = s.ewma;
        if (gap > 1) s.bajo_presion = false;  // ventanas sin trafico = pps 0 < k_out: el episodio termino
    }
    const double ratio = pps / (prior > p.floor_pps ? prior : p.floor_pps);
    const bool fria = s.seen < p.warm_windows;
    if (!s.bajo_presion && ((!fria && ratio >= p.k_in) || (fria && pps >= p.abs_pps))) s.bajo_presion = true;
    else if (s.bajo_presion && ratio < p.k_out) s.bajo_presion = false;
    s.ewma = s.bajo_presion ? prior : (1.0 - p.alpha) * prior + p.alpha * pps;
    s.last_seq = seq;
    s.silencio_previo = 0;
    s.seen += 1;
    return ratio;
}

}  // namespace argus::ddos
