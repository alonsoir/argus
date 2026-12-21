// sniffer/include/comprobar_config.hpp — [CONFIG-CHECK-D363] sniffer --check-config [-c RUTA]: lee el JSON con el
// cargador de verdad y el bloque etcd con su lector (etcd_client::leer_bloque_etcd), sin arrancar nada (ni plugins, ni
// eBPF, ni ZeroMQ, ni claves), y sale con 0 si se puede desplegar. La regla y la línea final, en
// common/include/argus/config_check.hpp.
#pragma once

#include <ostream>
#include <string>

#include "argus/config_check.hpp"

namespace sniffer::comprobar_config {

// Escribe en `log` las líneas de cada campo y el [CONFIG-RESUMEN]; no escribe la línea final.
::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log);

// comprobar + la línea [CONFIG-CHECK]; devuelve el código de salida del proceso.
int ejecutar(const std::string& ruta, std::ostream& log);

}  // namespace sniffer::comprobar_config
