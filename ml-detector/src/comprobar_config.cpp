// ml-detector/src/comprobar_config.cpp — [CONFIG-CHECK-D363] ver include/comprobar_config.hpp
#include "comprobar_config.hpp"

#include <exception>

#include <etcd_client/etcd_client.hpp>

#include "config_loader.hpp"

namespace ml_detector::comprobar_config {

::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log) {
    ::argus::config_check::Resultado r;
    ConfigLoader loader(ruta);
    DetectorConfig config;
    try {
        config = loader.load();  // sin fichero o sin JSON, la línea [CONFIG-ERROR] ya está escrita
    } catch (const std::exception&) {
        return r;
    }
    r.leido = true;
    // el mismo orden que al arrancar (main.cpp): el bloque etcd entra en el mismo registro, y después el resumen
    const auto etcd = etcd_client::leer_bloque_etcd(config.etcd.bloque, loader.registro(), log);
    loader.registro().escribir_resumen();
    r.defectos = loader.registro().defectos();
    r.avisos = loader.registro().avisos();
    r.etcd_fatales = etcd.fatales.size();
    return r;
}

int ejecutar(const std::string& ruta, std::ostream& log) {
    const auto r = comprobar(ruta, log);
    std::string s = ::argus::config_check::linea("ml-detector", ruta, r);
    s += '\n';
    log.write(s.data(), static_cast<std::streamsize>(s.size()));
    log.flush();
    return ::argus::config_check::salida(r);
}

}  // namespace ml_detector::comprobar_config
