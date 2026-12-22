// firewall-acl-agent/include/firewall/comprobar_config.hpp — [CONFIG-CHECK-D364] firewall-acl-agent --check-config
// [-c RUTA]: lee el JSON con el cargador de verdad (ConfigLoader) y el bloque etcd con su lector
// (etcd_client::leer_bloque_etcd), sin arrancar nada (ni log, ni plugins, ni etcd, ni autonomía, ni ipset, ni iptables), y
// sale con 0 si se puede desplegar. La regla y la línea final, en common/include/argus/config_check.hpp (las mismas que el
// sniffer y el ml-detector).
//
// El firewall lee además el isolate.json al que apunta irp.isolate_json: sus campos (isolate.*) cuentan igual, porque al
// arrancar cuentan en el mismo [CONFIG-RESUMEN]. Se valida la pareja que se va a aplicar, así que isolate.json tiene que
// estar en su sitio antes de validar el firewall.json.
#pragma once

#include <ostream>
#include <string>

#include "argus/config_check.hpp"
#include "firewall/config_loader.hpp"

namespace mldefender::firewall::comprobar_config {

// El registro del cargador escribe en std::cout; `log` recibe las líneas del bloque etcd. No escribe la línea final.
// Acepta cualquier ruta, también relativa: Ansible valida el temporal antes de escribirlo en /etc/ml-defender/.
// prefijo_isolate: ver ConfigLoader::load_from_file (solo lo cambian los tests).
::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log,
                                           const std::string& prefijo_isolate = kPrefijoConfig);

// comprobar + la línea [CONFIG-CHECK]; devuelve el código de salida del proceso.
int ejecutar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate = kPrefijoConfig);

}  // namespace mldefender::firewall::comprobar_config
