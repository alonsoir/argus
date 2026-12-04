// test_kuzu_host_writer.cpp — [HOST-CYPHER-PREPARADO-D346] KuzuHostWriter contra Kuzu y el schema real, en una BD
// efímera (sin Arrow). Uso: test_kuzu_host_writer <host_domain_v1.cypher>
// Los 14 valores de TEST-3 son los de la medida de DAY346; con el escape cy() anterior falla el de UTF-8 inválido
// (la fila entera no entra en el grafo). Todo lo que escribe va a un directorio propio que se borra al final.
#include "host_engine/kuzu_host_writer.hpp"

#include <kuzu.hpp>

#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unistd.h>
#include <vector>

namespace fs = std::filesystem;
using host_engine::HostRow;
using host_engine::KuzuHostWriter;
using host_engine::Technique;

static int failures = 0;
static int total = 0;

static void check(bool ok, const std::string& nombre) {
    ++total;
    if (ok) std::cout << "PASS " << nombre << "\n";
    else  { std::cerr << "FAIL " << nombre << "\n"; ++failures; }
}

// Mismo troceo que el loader: por ';', sin comentarios //.
static void aplicar_schema(kuzu::main::Connection& c, const std::string& path) {
    std::ifstream in(path);
    std::string limpio, linea;
    while (std::getline(in, linea)) {
        const auto p = linea.find("//");
        limpio += (p == std::string::npos ? linea : linea.substr(0, p)) + "\n";
    }
    std::istringstream partes(limpio);
    std::string seg;
    while (std::getline(partes, seg, ';')) {
        if (seg.find_first_not_of(" \t\r\n") == std::string::npos) continue;
        auto r = c.query(seg + ";");
        if (!r->isSuccess()) std::cerr << "schema: " << r->getErrorMessage() << "\n";
    }
}

static int64_t contar(kuzu::main::Connection& c, const std::string& q) {
    auto r = c.query(q);
    if (!r->isSuccess() || !r->hasNext()) return -1;
    return r->getNext()->getValue(0)->getValue<int64_t>();
}

// Propiedades de un HostEvent, leídas con sentencia preparada (el id de prueba puede llevar cualquier cosa).
static bool leer_evento(kuzu::main::Connection& c, const std::string& id, std::vector<std::string>& v,
                        int32_t& level) {
    auto p = c.prepare("MATCH (e:HostEvent {event_id: $id}) RETURN e.full_log, e.srcuser, e.command, e.data_json,"
                       " e.timestamp, e.rule_id, e.decoder, e.location, e.dstuser, e.srcip, e.srcport, e.uid,"
                       " e.wazuh_alert_id, e.level;");
    auto r = c.execute(p.get(), std::pair{std::string("id"), std::string(id)});
    if (!r->isSuccess() || !r->hasNext()) return false;
    auto t = r->getNext();
    v.clear();
    for (uint32_t i = 0; i < 13; ++i) v.push_back(t->getValue(i)->getValue<std::string>());
    level = t->getValue(13)->getValue<int32_t>();
    return true;
}

static HostRow fila_base(const std::string& event_id) {
    HostRow r;
    r.event_id = event_id;
    r.host_id = "host-001";
    r.agent_name = "client";
    r.agent_ip = "192.168.100.10";
    r.os_hostname = "client.lab";
    r.timestamp = "2026-12-04T05:00:00.000+0000";
    r.rule_id = "5710";
    r.level = 5;
    r.rule_description = "sshd: Attempt to login using a non-existent user";
    r.decoder = "sshd";
    r.location = "/var/log/auth.log";
    r.full_log = "sshd[1]: Invalid user admin from 10.0.0.5";
    r.srcuser = "admin";
    r.dstuser = "";
    r.srcip = "10.0.0.5";
    r.srcport = "51515";
    r.uid = "";
    r.command = "";
    r.data_json = "{\"srcip\":\"10.0.0.5\"}";
    r.wazuh_alert_id = "1764824400.123";
    r.groups_json = "[\"syslog\",\"sshd\"]";
    r.tactics_json = "[\"Initial Access\"]";
    return r;
}

int main(int argc, char** argv) {
    if (argc != 2) {
        std::cerr << "uso: " << argv[0] << " <host_domain_v1.cypher>\n";
        return 2;
    }
    const fs::path dir = fs::temp_directory_path() / ("argus_test_kuzu_host_" + std::to_string(::getpid()));
    fs::remove_all(dir);
    fs::create_directories(dir);
    {
        // ── TEST-0: sin schema, el writer no nace (fail-closed) ──────────────────────────────
        {
            kuzu::main::SystemConfig cfg;
            kuzu::main::Database db((dir / "sin_schema").string(), cfg);
            kuzu::main::Connection conn(&db);
            bool lanzo = false;
            try { KuzuHostWriter w(conn); } catch (const std::runtime_error&) { lanzo = true; }
            check(lanzo, "TEST-0: sin schema, KuzuHostWriter lanza (prepare falla)");
        }

        kuzu::main::SystemConfig cfg;
        kuzu::main::Database db((dir / "host").string(), cfg);
        kuzu::main::Connection conn(&db);
        aplicar_schema(conn, argv[1]);
        KuzuHostWriter w(conn);
        std::string err;

        // ── TEST-1: una fila normal; cada propiedad se lee igual ─────────────────────────────
        const HostRow f1 = fila_base("ev-1");
        check(w.fila(f1, err), "TEST-1a: fila normal escrita " + err);
        std::vector<std::string> v;
        int32_t level = -1;
        check(leer_evento(conn, "ev-1", v, level) &&
              v == std::vector<std::string>{f1.full_log, f1.srcuser, f1.command, f1.data_json, f1.timestamp,
                                            f1.rule_id, f1.decoder, f1.location, f1.dstuser, f1.srcip, f1.srcport,
                                            f1.uid, f1.wazuh_alert_id} && level == 5,
              "TEST-1b: las 14 propiedades de HostEvent, iguales");
        check(contar(conn, "MATCH (h:Host {host_id:'host-001'}) WHERE h.name='client' AND h.ip='192.168.100.10'"
                           " AND h.os_hostname='client.lab' RETURN count(h);") == 1,
              "TEST-1c: Host con sus propiedades");
        check(contar(conn, "MATCH (r:Rule {rule_id:'5710'}) WHERE r.level=5 AND r.groups='[\"syslog\",\"sshd\"]'"
                           " AND r.tactics='[\"Initial Access\"]' RETURN count(r);") == 1,
              "TEST-1d: Rule con sus propiedades");
        check(contar(conn, "MATCH (:HostEvent {event_id:'ev-1'})-[:ON_HOST]->(:Host {host_id:'host-001'})"
                           " RETURN count(*);") == 1 &&
              contar(conn, "MATCH (:HostEvent {event_id:'ev-1'})-[:MATCHED]->(:Rule {rule_id:'5710'})"
                           " RETURN count(*);") == 1,
              "TEST-1e: aristas ON_HOST y MATCHED");

        // ── TEST-2: la misma fila otra vez no duplica nada (MERGE) ───────────────────────────
        check(w.fila(f1, err), "TEST-2a: fila repetida escrita " + err);
        check(contar(conn, "MATCH (e:HostEvent) RETURN count(e);") == 1 &&
              contar(conn, "MATCH (h:Host) RETURN count(h);") == 1 &&
              contar(conn, "MATCH (r:Rule) RETURN count(r);") == 1 &&
              contar(conn, "MATCH ()-[x:ON_HOST]->() RETURN count(x);") == 1,
              "TEST-2b: idempotente (1 HostEvent, 1 Host, 1 Rule, 1 ON_HOST)");

        // ── TEST-3: los 14 valores de la medida DAY346, tal cual, sin nodos inyectados ───────
        const std::vector<std::pair<std::string, std::string>> casos = {
            {"normal",        "sshd: Failed password for root from 10.0.0.5"},
            {"comilla",       "user O'Brien"},
            {"inyeccion",     "x', e.srcuser='pwn' MERGE (z:Host {host_id:'inyectado'}) SET e.full_log='"},
            {"barra_final",   "C:\\dir\\"},
            {"barra_comilla", "a\\' b"},
            {"salto_linea",   "linea1\nlinea2"},
            {"retorno",       "a\rb"},
            {"tabulador",     "a\tb"},
            {"doble_comilla", "say \"hi\""},
            {"secuencia_u",   "\\u0027 literal"},
            {"utf8",          "usuario \xc3\xb1" "and\xc3\xba"},
            {"utf8_invalido", std::string("bad \xff\xfe bytes")},
            {"nulo",          std::string("a\0b", 3)},
            {"llaves",        "} ) ; MATCH (n) DETACH DELETE n; //"},
        };
        for (const auto& [nombre, valor] : casos) {
            HostRow f = fila_base("ev-" + nombre);
            f.full_log = valor;
            f.srcuser = valor;
            f.command = valor;
            const bool ok = w.fila(f, err);
            const bool leido = ok && leer_evento(conn, f.event_id, v, level);
            check(ok && leido && v[0] == valor && v[1] == valor && v[2] == valor,
                  "TEST-3 " + nombre + ": se guarda tal cual" + (ok ? "" : " (" + err + ")"));
        }
        check(contar(conn, "MATCH (h:Host {host_id:'inyectado'}) RETURN count(h);") == 0 &&
              contar(conn, "MATCH (h:Host) RETURN count(h);") == 1 &&
              contar(conn, "MATCH (e:HostEvent) RETURN count(e);") == 1 + static_cast<int64_t>(casos.size()),
              "TEST-3z: ningun nodo inyectado y ningun evento perdido");

        // ── TEST-4: técnicas MITRE y su arista desde la regla ────────────────────────────────
        check(w.tecnica("5710", Technique{"T1110", "Brute Force"}, err), "TEST-4a: tecnica escrita " + err);
        check(w.tecnica("5710", Technique{"T1078", "Valid Accounts') DETACH DELETE m //"}, err),
              "TEST-4b: tecnica con nombre malicioso escrita " + err);
        check(contar(conn, "MATCH (:Rule {rule_id:'5710'})-[:MAPS_TO]->(m:MitreTechnique) RETURN count(m);") == 2 &&
              contar(conn, "MATCH (m:MitreTechnique {technique_id:'T1078'})"
                           " WHERE m.name = 'Valid Accounts\\') DETACH DELETE m //' RETURN count(m);") == 1,
              "TEST-4c: dos MAPS_TO y el nombre guardado tal cual");
        check(w.tecnica("5710", Technique{"T1110", "Brute Force"}, err) &&
              contar(conn, "MATCH ()-[x:MAPS_TO]->() RETURN count(x);") == 2,
              "TEST-4d: tecnica repetida no duplica la arista");
    }
    std::error_code ec;
    fs::remove_all(dir, ec);

    std::cout << "\n";
    if (failures == 0)
        std::cout << "✅ test_kuzu_host_writer: ALL PASSED (" << total << "/" << total << ")\n";
    else
        std::cout << "❌ test_kuzu_host_writer: " << failures << " FAILED de " << total << "\n";
    return failures == 0 ? 0 : 1;
}
