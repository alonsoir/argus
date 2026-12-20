// sniffer/include/arranque_error.hpp — [ARRANQUE-ERROR-D362] cuando el sniffer no puede arrancar, lo dice en una sola línea
// [CONFIG-ERROR] (argus/config_log.hpp): qué campo, con qué valor, por qué y qué hacer. Solo hay cuatro casos (decisión de
// Alonso DAY362): el fichero de configuración, el programa eBPF, las claves de cifrado y el bind de la salida ZeroMQ. Lo
// demás arranca con el defecto y aviso. Su test, en tests/test_config_arranque_error.cpp.
#pragma once

#include "argus/config_log.hpp"

#include <iostream>
#include <string>

namespace sniffer::arranque {

// origen: json (el valor sale del JSON), -c (la ruta del fichero) o ninguno (no sale de ningún campo).
inline void no_arranca(const std::string& campo, const std::string& valor, const std::string& origen,
                       const std::string& motivo, const std::string& id, const std::string& msg,
                       std::ostream& os = std::cout) {
    namespace cl = ::argus::config_log;
    cl::Campo c;
    c.nivel = cl::Nivel::error;
    c.comp = "sniffer";
    c.campo = campo;
    c.valor = valor;
    c.origen = origen;
    c.motivo = motivo;
    c.id = id;
    c.msg = msg;
    c.msg += "; el sniffer no arranca";
    cl::escribir(os, c);
}

}  // namespace sniffer::arranque
