// ADR-046 P0 — NTP health gate implementation
// DAY 167 — DEBT-ARGUSPP-NTP-001

#include "include/ntp_health_check.hpp"
#include "argus/safe_exec.hpp"   // [NTP-SIN-SHELL-D346] fork+execv sin shell
#include <cstdio>
#include <cmath>
#include <sstream>
#include <stdexcept>

namespace argus {

double NtpHealthCheck::measure_offset_seconds() {
    // [NTP-SIN-SHELL-D346] antes popen("chronyc tracking 2>/dev/null") (sh -c, chronyc por el PATH).
    // Ahora execv de la ruta de Debian, sin shell. stderr se mezcla con la salida, pero solo se lee la
    // línea "System time"; sin chronyc (exit 127) no hay esa línea y se lanza como antes.
    const auto [rc, salida] = safe_exec_with_output({"/usr/bin/chronyc", "tracking"});
    (void)rc;

    std::istringstream pipe(salida);
    std::string linea;
    double offset = 0.0;
    bool found = false;

    while (std::getline(pipe, linea)) {
        const char* line = linea.c_str();
        // Formato esperado:
        // "System time     :    0.000123456 seconds fast of NTP time"
        // "System time     :    0.000123456 seconds slow of NTP time"
        double val = 0.0;
        if (sscanf(line, " System time : %lf", &val) == 1) {
            offset = std::abs(val);
            found = true;
            break;
        }
    }

    if (!found) {
        throw std::runtime_error(
            "chronyc tracking: campo 'System time' no encontrado — "
            "chrony sin fuente NTP activa o no sincronizado todavia");
    }

    return offset;
}

bool NtpHealthCheck::is_synchronized(double threshold_seconds) noexcept {
    try {
        return measure_offset_seconds() <= threshold_seconds;
    } catch (...) {
        return false;
    }
}

} // namespace argus
