// common/include/argus/config_check.hpp — [CONFIG-CHECK-D363] la línea final de --check-config, igual en todos los
// componentes: lee el JSON con el cargador de verdad (cada campo sale con su [CONFIG]/[CONFIG-DEFAULT]/[CONFIG-AVISO],
// como al arrancar), no arranca nada y dice en una línea clave=valor si el fichero se puede desplegar.
//
//   [CONFIG-CHECK] comp=sniffer fichero=/tmp/x.json resultado=ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK msg="…"
//
// resultado: ok (sale con 0), con_defectos o ilegible (sale con 1). Se puede desplegar solo si el fichero se lee y ningún
// campo sale del defecto ni de un aviso: el JSON que escribe el despliegue tiene que ser el que se aplica, campo a campo.
// Los [CONFIG-OBSOLETO] no cuentan (solo avisan, como al arrancar). etcd_fatales es informativo: cada fatal del bloque
// etcd es también un aviso. Lo usa Ansible como `validate:` antes de escribir en /etc/ml-defender/ (deploy_configs.yml),
// así que no exige la ruta canónica: valida el temporal. Lo que no está en el fichero (claves de cifrado, el programa
// eBPF, el bind de la salida) es estado de la máquina y no se comprueba aquí. Las combinaciones entre campos (p. ej. el
// modo de ZeroMQ) las valida el despliegue, no el componente (decisión de Alonso DAY362).
#pragma once

#include <cstddef>
#include <string>

#include "argus/config_log.hpp"

namespace argus::config_check {

struct Resultado {
    bool leido = false;  // el fichero existe, se abre y es JSON
    std::size_t defectos = 0;
    std::size_t avisos = 0;
    std::size_t etcd_fatales = 0;
    bool limpio() const { return leido && defectos == 0 && avisos == 0; }
};

inline int salida(const Resultado& r) { return r.limpio() ? 0 : 1; }

// La línea, sin salto; se compone entera para escribirla de una vez (lección DAY352).
inline std::string linea(const std::string& comp, const std::string& fichero, const Resultado& r) {
    std::string s = "[CONFIG-CHECK] comp=";
    s += argus::config_log::valor(comp);
    s += " fichero=";
    s += argus::config_log::valor(fichero);
    if (!r.leido) {
        s += " resultado=ilegible id=CFG_CHECK_ILEGIBLE msg=";
        s += argus::config_log::entre_comillas("no se puede leer como JSON (el motivo, en la línea [CONFIG-ERROR] de arriba): no se despliega");
        return s;
    }
    s += r.limpio() ? " resultado=ok" : " resultado=con_defectos";
    s += " defectos=";
    s += std::to_string(r.defectos);
    s += " avisos=";
    s += std::to_string(r.avisos);
    s += " etcd_fatales=";
    s += std::to_string(r.etcd_fatales);
    if (r.limpio()) {
        s += " id=CFG_CHECK_OK msg=";
        s += argus::config_log::entre_comillas("cada campo sale del JSON: se puede desplegar");
    } else {
        s += " id=CFG_CHECK_DEFECTOS msg=";
        s += argus::config_log::entre_comillas("hay campos que no salen del JSON (arriba, uno por línea): no se despliega");
    }
    return s;
}

}  // namespace argus::config_check
