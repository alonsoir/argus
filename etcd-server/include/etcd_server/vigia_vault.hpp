#pragma once
// etcd-server/include/etcd_server/vigia_vault.hpp — [VAULT-VIGIA-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001
// Qué hace el bucle del etcd-server con el resultado de volver a preguntar a Vault (ICryptoProvider::refresh()). Antes
// miraba is_healthy() cada 5 s, y ese valor solo cambia al llamar a refresh(), que nadie llamaba: una caída de Vault no se
// veía nunca (medido DAY358). Se decide con el modo actual y no con el resultado anterior: si se arranca con un estado
// AUTONOMOUS guardado y Vault ya está bien, se vuelve a NORMAL.
// Función pura, sin reloj ni red, para probarla suelta (tests/test_vigia_vault.cpp).
#include <vault_client/crypto_autonomy.h>

namespace argus::vigia {

enum class Accion {
    Nada,
    Entrar,    // NORMAL -> AUTONOMOUS: Vault no responde, se sigue con las claves que ya se tienen
    Salir,     // AUTONOMOUS -> NORMAL: Vault responde otra vez
    Degradar,  // cualquiera -> DEGRADED: la derivación falla (posible manipulación); terminal
    Avisar,    // sigue en AUTONOMOUS o DEGRADED y toca repetir el aviso
};

// modo: el de la máquina de estados del etcd-server. vault_ok: lo que devolvió refresh(). proveedor: el modo del
// proveedor (DEGRADED si falló la derivación). s_desde_aviso y aviso_s: segundos.
inline Accion decidir(ml_defender::OperationalMode modo, bool vault_ok, ml_defender::OperationalMode proveedor,
                      long long s_desde_aviso, int aviso_s) {
    using M = ml_defender::OperationalMode;
    if (proveedor == M::DEGRADED && modo != M::DEGRADED) return Accion::Degradar;
    if (modo == M::NORMAL && !vault_ok) return Accion::Entrar;
    if (modo == M::AUTONOMOUS && vault_ok) return Accion::Salir;
    if (modo != M::NORMAL && s_desde_aviso >= aviso_s) return Accion::Avisar;
    return Accion::Nada;
}

}  // namespace argus::vigia
