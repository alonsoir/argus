#pragma once
// sniffer/include/espera_senal.hpp — [CONFIG-REGISTRO-D359] la espera del hilo principal ([SIGWAIT-D300]) que, mientras tanto,
// hace algo cada cierto tiempo: repetir [CONFIG-RESUMEN]. Las senales tienen que estar ya bloqueadas en todos los hilos.
// Sin sondeo: el hilo duerme en sigtimedwait y solo despierta con la senal o al cumplirse el plazo.
#include <cerrno>
#include <chrono>
#include <csignal>
#include <ctime>

namespace sniffer {

// Devuelve 0 y la senal en 'sig', o el errno si falla. Con cada_ms <= 0 no hay nada que repetir: espera sin plazo.
// Plazos contra el reloj monotono: un salto de hora no los mueve, y una interrupcion (EINTR) no los reinicia.
template <typename Accion>
int esperar_senal(const sigset_t& senales, long long cada_ms, Accion accion, int& sig) {
    if (cada_ms <= 0) return sigwait(&senales, &sig);
    using Reloj = std::chrono::steady_clock;
    const auto cada = std::chrono::milliseconds(cada_ms);
    auto plazo = Reloj::now() + cada;
    for (;;) {
        auto falta = std::chrono::duration_cast<std::chrono::nanoseconds>(plazo - Reloj::now()).count();
        if (falta < 0) falta = 0;
        timespec ts{};
        ts.tv_sec = static_cast<time_t>(falta / 1000000000);
        ts.tv_nsec = static_cast<long>(falta % 1000000000);
        const int r = sigtimedwait(&senales, nullptr, &ts);
        if (r > 0) {
            sig = r;
            return 0;
        }
        if (errno == EAGAIN) {
            accion();
            plazo = Reloj::now() + cada;
        } else if (errno != EINTR) {
            return errno;
        }
    }
}

}  // namespace sniffer
