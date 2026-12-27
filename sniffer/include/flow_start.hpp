// sniffer/include/flow_start.hpp - [FLOW-START-D369] DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001
// flow_start_time es la hora en que se abrio el FLUJO, no la del paquete: con ella se calcula flow_uid (ADR-052), y con
// la del paquete cada paquete era un flujo nuevo en el grafo (medido DAY369: 8 848 111 inicios en 8 858 695 filas).
// La hora la fija ShardedFlowManager::add_packet, en epoch y una sola vez, al abrir el flujo.
#pragma once

#include <cstdint>

namespace argus::flowstart {

// inicio_ns: lo que devolvio add_packet. 0 = el paquete no paso por la tabla (sin inicializar, que ya lo dice con un
// ERROR): se escribe la hora del paquete.
template <typename Features>
void escribir(Features& features, uint64_t inicio_ns, uint64_t paquete_ns) {
    const uint64_t ns = inicio_ns != 0 ? inicio_ns : paquete_ns;
    auto* ts = features.mutable_flow_start_time();
    ts->set_seconds(static_cast<int64_t>(ns / 1'000'000'000ULL));
    ts->set_nanos(static_cast<int32_t>(ns % 1'000'000'000ULL));
}

}  // namespace argus::flowstart
