#pragma once
// kuzu_host_writer.hpp — [HOST-CYPHER-PREPARADO-D346] escritura de una fila del oro host en Kuzu con sentencias
// preparadas: cero interpolación de datos en el Cypher (mismo principio que KuzuGraphSink, H-1 DAY180).
// Antes el loader pegaba cada campo entre comillas con un escape a mano (cy()); medido DAY346 contra Kuzu 0.11.3:
// no era inyectable, pero una fila con UTF-8 inválido fallaba entera y el evento no entraba en el grafo.
// ISLA: solo la BD del host; no enlaza correlation_engine.
#include "host_engine/host_row.hpp"

#include <kuzu.hpp>

#include <memory>
#include <string>

namespace host_engine {

class KuzuHostWriter {
public:
    // Prepara las dos sentencias contra el catálogo ya creado (el schema se aplica antes).
    // Fail-closed: si una no prepara, lanza std::runtime_error con el mensaje de Kuzu.
    explicit KuzuHostWriter(kuzu::main::Connection& conn);

    // Host, HostEvent y Rule con MERGE (idempotente) y las aristas ON_HOST y MATCHED.
    // false y `error` con el mensaje de Kuzu si la sentencia falla.
    bool fila(const HostRow& r, std::string& error);

    // MitreTechnique con MERGE y la arista MAPS_TO desde la regla `rule_id`.
    bool tecnica(const std::string& rule_id, const Technique& t, std::string& error);

private:
    kuzu::main::Connection& conn_;
    std::unique_ptr<kuzu::main::PreparedStatement> prep_fila_;
    std::unique_ptr<kuzu::main::PreparedStatement> prep_tecnica_;
};

}  // namespace host_engine
