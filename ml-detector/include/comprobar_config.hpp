// ml-detector/include/comprobar_config.hpp — [CONFIG-CHECK-D363] ml-detector --check-config [-c RUTA]: lee el JSON con el
// cargador de verdad (ConfigLoader) y el bloque etcd con su lector (etcd_client::leer_bloque_etcd), sin arrancar nada (ni
// plugins, ni modelos, ni ZeroMQ, ni etcd), y sale con 0 si se puede desplegar. La regla y la línea final, en
// common/include/argus/config_check.hpp (las mismas que el sniffer).
#pragma once

#include <ostream>
#include <string>

#include "argus/config_check.hpp"

namespace ml_detector::comprobar_config {

// El registro del cargador escribe en std::cerr; `log` recibe las líneas del bloque etcd. No escribe la línea final.
::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log);

// comprobar + la línea [CONFIG-CHECK]; devuelve el código de salida del proceso.
int ejecutar(const std::string& ruta, std::ostream& log);

}  // namespace ml_detector::comprobar_config
