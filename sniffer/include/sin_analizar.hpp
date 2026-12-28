#pragma once
// sniffer/include/sin_analizar.hpp — [SIN-ANALIZAR-D369] ningún hueco en silencio: el programa eBPF cuenta las tramas que deja
// pasar sin analizar y el sniffer lo dice en el log, como mucho una vez cada config_avisos.repetir_segundos y solo si ha
// habido más desde la última vez. No detiene nada: el tráfico pasa igual.
#include <cstdint>
#include <string>

namespace sniffer {

// Claves del mapa stats (STAT_* en src/kernel/sniffer.bpf.c)
enum class ClaveStat : uint32_t {
    eventos = 0,
    sin_hueco = 1,
    l4_truncado = 2,
    fragmentos = 3,
    control_l2 = 4,
    sin_analizar = 5,
};

class AvisoSinAnalizar {
public:
    // La línea que toca escribir con el contador en 'total', o vacía si no ha crecido desde la última
    std::string linea(uint64_t total) {
        if (total <= dicho_) {
            dicho_ = total;  // si ha retrocedido, el programa se volvió a cargar: se cuenta desde ahí
            return {};
        }
        const uint64_t nuevas = total - dicho_;
        dicho_ = total;
        return "[SIN-ANALIZAR] comp=sniffer nuevas=" + std::to_string(nuevas) + " total=" + std::to_string(total) +
               " mensaje=\"han pasado tramas que el sniffer no analiza: ese tráfico no está vigilado\"";
    }

private:
    uint64_t dicho_ = 0;
};

}  // namespace sniffer
