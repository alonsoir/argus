// Tests NtpHealthCheck — ADR-046 P0 (DAY 167)
// NTP-1: offset nominal en VM con chrony activo → no lanza, offset < 1s
// NTP-2: threshold=-1.0 → siempre false (el offset es >= 0)
// NTP-3: threshold=1.0 nominal → true en VM sincronizada

#include <cassert>
#include <cmath>
#include <iostream>
#include <stdexcept>
#include "../include/ntp_health_check.hpp"

int main() {
    int passed = 0;
    int failed = 0;

    // ── NTP-1: measure_offset_seconds no lanza en entorno normal ─────────
    {
        bool ok = false;
        double offset = 0.0;
        try {
            offset = argus::NtpHealthCheck::measure_offset_seconds();
            ok = true;
        } catch (const std::exception& e) {
            std::cerr << "[NTP-1] FAIL: exception: " << e.what() << "\n";
        }

        if (ok && offset < 1.0) {
            std::cout << "[NTP-1] PASS — offset=" << offset << "s\n";
            ++passed;
        } else if (ok) {
            // Offset alto — la VM tiene problemas NTP reales
            std::cerr << "[NTP-1] FAIL — offset=" << offset
                      << "s >= 1.0s (VM sin sync NTP)\n";
            ++failed;
        } else {
            ++failed;
        }
    }

    // ── NTP-2: threshold=-1.0 → is_synchronized siempre false ────────────
    // No necesita mock: el offset es siempre >= 0. [COMMON-CTEST-D368] antes, 0.0, y fallaba con un offset de
    // 0.000000000, que es lo que da chrony cuando tira de su reloj local (local stratum, como en el defender).
    // Cubre el caso de arranque abortado correctamente.
    {
        bool result = argus::NtpHealthCheck::is_synchronized(-1.0);
        if (!result) {
            std::cout << "[NTP-2] PASS — threshold=-1.0 correctamente rechazado\n";
            ++passed;
        } else {
            std::cerr << "[NTP-2] FAIL — aceptado un offset por encima del umbral\n";
            ++failed;
        }
    }

    // ── NTP-3: threshold=1.0 nominal → true en VM sincronizada ───────────
    {
        bool result = argus::NtpHealthCheck::is_synchronized(1.0);
        if (result) {
            std::cout << "[NTP-3] PASS — is_synchronized(1.0)=true\n";
            ++passed;
        } else {
            std::cerr << "[NTP-3] FAIL — VM no sincronizada o chrony no disponible\n";
            ++failed;
        }
    }

    std::cout << "\nResultado: " << passed << " passed, "
              << failed << " failed\n";
    return (failed == 0) ? 0 : 1;
}
