// firewall-acl-agent/src/core/comprobar_config.cpp — [CONFIG-CHECK-D364] ver include/firewall/comprobar_config.hpp
#include "firewall/comprobar_config.hpp"

#include <exception>
#include <filesystem>
#include <system_error>

#include <etcd_client/etcd_client.hpp>

namespace mldefender::firewall::comprobar_config {

::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate) {
    ::argus::config_check::Resultado r;
    FirewallAgentConfig config;
    try {
        // el cargador mira el prefijo en una ruta absoluta; con "/" vale cualquiera
        std::error_code ec;
        const auto absoluta = std::filesystem::absolute(ruta, ec);
        config = ConfigLoader::load_from_file(ec ? ruta : absoluta.string(), "/", prefijo_isolate);
    } catch (const std::exception&) {  // sin fichero o sin JSON, la línea [CONFIG-ERROR] ya está escrita
        return r;
    }
    r.leido = true;
    // el mismo orden que al arrancar (main.cpp): el bloque etcd entra en el mismo registro, y después el resumen
    const auto etcd = etcd_client::leer_bloque_etcd(config.etcd.bloque_json, config.registro, log);
    config.registro.escribir_resumen();
    r.defectos = config.registro.defectos();
    r.avisos = config.registro.avisos();
    r.etcd_fatales = etcd.fatales.size();
    return r;
}

int ejecutar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate) {
    const auto r = comprobar(ruta, log, prefijo_isolate);
    std::string s = ::argus::config_check::linea("firewall-acl-agent", ruta, r);
    s += '\n';
    log.write(s.data(), static_cast<std::streamsize>(s.size()));
    log.flush();
    return ::argus::config_check::salida(r);
}

}  // namespace mldefender::firewall::comprobar_config
