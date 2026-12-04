// kuzu_host_writer.cpp — [HOST-CYPHER-PREPARADO-D346] ver la cabecera.
#include "host_engine/kuzu_host_writer.hpp"

#include <stdexcept>
#include <utility>

namespace host_engine {

namespace {

// Las mismas cláusulas que el loader construía por fila (DAY245), con parámetros en vez de literales.
// $rule_id y $level aparecen dos veces y se enlazan una (como ingested_at en KuzuGraphSink).
constexpr const char* kFila =
    "MERGE (h:Host {host_id: $host_id})"
    " ON CREATE SET h.name = $name, h.ip = $ip, h.os_hostname = $os_hostname"
    " MERGE (e:HostEvent {event_id: $event_id})"
    " ON CREATE SET e.timestamp = $timestamp, e.rule_id = $rule_id, e.level = $level,"
    " e.decoder = $decoder, e.location = $location, e.full_log = $full_log,"
    " e.srcuser = $srcuser, e.dstuser = $dstuser, e.srcip = $srcip, e.srcport = $srcport,"
    " e.uid = $uid, e.command = $command, e.data_json = $data_json,"
    " e.wazuh_alert_id = $wazuh_alert_id"
    " MERGE (r:Rule {rule_id: $rule_id})"
    " ON CREATE SET r.level = $level, r.description = $description, r.groups = $groups,"
    " r.tactics = $tactics"
    " MERGE (e)-[:ON_HOST]->(h)"
    " MERGE (e)-[:MATCHED]->(r);";

constexpr const char* kTecnica =
    "MERGE (m:MitreTechnique {technique_id: $technique_id})"
    " ON CREATE SET m.name = $name"
    " WITH m MATCH (r:Rule {rule_id: $rule_id})"
    " MERGE (r)-[:MAPS_TO]->(m);";

std::unique_ptr<kuzu::main::PreparedStatement> preparar(kuzu::main::Connection& c, const char* q,
                                                        const char* nombre) {
    auto p = c.prepare(q);
    if (!p || !p->isSuccess())
        throw std::runtime_error(std::string("KuzuHostWriter: prepare(") + nombre + ") fallo: " +
                                 (p ? p->getErrorMessage() : std::string("null")));
    return p;
}

}  // namespace

KuzuHostWriter::KuzuHostWriter(kuzu::main::Connection& conn)
    : conn_(conn),
      prep_fila_(preparar(conn, kFila, "fila")),
      prep_tecnica_(preparar(conn, kTecnica, "tecnica")) {}

bool KuzuHostWriter::fila(const HostRow& r, std::string& error) {
    // Los std::string temporales viven hasta que execute() retorna (misma full-expression).
    auto res = conn_.execute(prep_fila_.get(),
        std::pair{std::string("host_id"),        std::string(r.host_id)},
        std::pair{std::string("name"),           std::string(r.agent_name)},
        std::pair{std::string("ip"),             std::string(r.agent_ip)},
        std::pair{std::string("os_hostname"),    std::string(r.os_hostname)},
        std::pair{std::string("event_id"),       std::string(r.event_id)},
        std::pair{std::string("timestamp"),      std::string(r.timestamp)},
        std::pair{std::string("rule_id"),        std::string(r.rule_id)},
        std::pair{std::string("level"),          r.level},  // int32_t (INT32 en el schema)
        std::pair{std::string("decoder"),        std::string(r.decoder)},
        std::pair{std::string("location"),       std::string(r.location)},
        std::pair{std::string("full_log"),       std::string(r.full_log)},
        std::pair{std::string("srcuser"),        std::string(r.srcuser)},
        std::pair{std::string("dstuser"),        std::string(r.dstuser)},
        std::pair{std::string("srcip"),          std::string(r.srcip)},
        std::pair{std::string("srcport"),        std::string(r.srcport)},
        std::pair{std::string("uid"),            std::string(r.uid)},
        std::pair{std::string("command"),        std::string(r.command)},
        std::pair{std::string("data_json"),      std::string(r.data_json)},
        std::pair{std::string("wazuh_alert_id"), std::string(r.wazuh_alert_id)},
        std::pair{std::string("description"),    std::string(r.rule_description)},
        std::pair{std::string("groups"),         std::string(r.groups_json)},
        std::pair{std::string("tactics"),        std::string(r.tactics_json)});
    if (!res->isSuccess()) {
        error = res->getErrorMessage();
        return false;
    }
    return true;
}

bool KuzuHostWriter::tecnica(const std::string& rule_id, const Technique& t, std::string& error) {
    auto res = conn_.execute(prep_tecnica_.get(),
        std::pair{std::string("technique_id"), std::string(t.id)},
        std::pair{std::string("name"),         std::string(t.name)},
        std::pair{std::string("rule_id"),      std::string(rule_id)});
    if (!res->isSuccess()) {
        error = res->getErrorMessage();
        return false;
    }
    return true;
}

}  // namespace host_engine
