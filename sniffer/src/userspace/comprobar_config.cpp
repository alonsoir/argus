// sniffer/src/userspace/comprobar_config.cpp — [CONFIG-CHECK-D363] ver include/comprobar_config.hpp
#include "comprobar_config.hpp"

#include "config_types.h"
#include "etcd_client/etcd_client.hpp"

namespace sniffer::comprobar_config {

::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log) {
    ::argus::config_check::Resultado r;
    StrictSnifferConfig c;
    r.leido = strict_load_json_config(ruta, c, false);
    if (!r.leido) return r;
    // el mismo orden que al arrancar (main.cpp): el bloque etcd entra en el mismo registro, y después el resumen
    const auto etcd = etcd_client::leer_bloque_etcd(c.etcd.bloque_json, c.registro, log);
    c.registro.escribir_resumen();
    r.defectos = c.registro.defectos();
    r.avisos = c.registro.avisos();
    r.etcd_fatales = etcd.fatales.size();
    return r;
}

int ejecutar(const std::string& ruta, std::ostream& log) {
    const auto r = comprobar(ruta, log);
    std::string s = ::argus::config_check::linea("sniffer", ruta, r);
    s += '\n';
    log.write(s.data(), static_cast<std::streamsize>(s.size()));
    log.flush();
    return ::argus::config_check::salida(r);
}

}  // namespace sniffer::comprobar_config
