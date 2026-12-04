#!/usr/bin/env bash
# scripts/etcd_ha/d346_comparar_loader_host.sh — DAY346 [HOST-CYPHER-PREPARADO-D346]: ¿el loader de host con
# sentencias preparadas deja el MISMO grafo que el de 626d38d8 (cy() + query())? Se ejecuta en el defender.
# Compila el loader antiguo a /tmp desde el fuente que se le da, carga el mismo oro con los dos en dos BD nuevas en
# /tmp, vuelca con kuzu_query los 4 tipos de nodo y las 3 aristas (todas las propiedades, ORDER BY) y compara.
# Uso: d346_comparar_loader_host.sh FUENTE_ANTIGUO ORO_PARQUET
# Requiere: /vagrant/host-engine/build/host_parquet_to_kuzu_loader (el nuevo, de make host-engine-test) y
# /vagrant/correlation-engine/build/kuzu_query. No toca el repo: todo lo que escribe va a /tmp/d346_cmp y lo borra
# al final salvo los volcados (/tmp/d346_cmp/volcados).
set -euo pipefail
ANTIGUO=$1
ORO=$2
NUEVO=/vagrant/host-engine/build/host_parquet_to_kuzu_loader
KQ=/vagrant/correlation-engine/build/kuzu_query
SCHEMA=/vagrant/host-engine/schema/host_domain_v1.cypher
W=/tmp/d346_cmp
for f in "$ANTIGUO" "$ORO" "$NUEVO" "$KQ" "$SCHEMA"; do
  [ -e "$f" ] || { echo "FALTA $f"; exit 2; }
done
rm -rf "$W"
mkdir -p "$W/volcados"

echo "== compilando el loader antiguo"
# shellcheck disable=SC2046  # los flags de pkg-config se parten en palabras a propósito
g++ -std=c++20 -O2 -I/vagrant/host-engine/include $(pkg-config --cflags arrow parquet) \
  "$ANTIGUO" /vagrant/host-engine/src/host_row.cpp -o "$W/loader_antiguo" \
  -lkuzu $(pkg-config --libs arrow parquet)

echo "== cargando el mismo oro con los dos"
"$W/loader_antiguo" "$ORO" "$W/antiguo.kuzu" "$SCHEMA" > "$W/volcados/carga_antiguo.txt" 2>&1
"$NUEVO"            "$ORO" "$W/nuevo.kuzu"   "$SCHEMA" > "$W/volcados/carga_nuevo.txt" 2>&1
grep -h -e 'filas=' -e 'cargadas=' -e 'fallo' "$W/volcados/carga_antiguo.txt" | sed 's/^/antiguo: /'
grep -h -e 'filas=' -e 'cargadas=' -e 'fallo' "$W/volcados/carga_nuevo.txt" | sed 's/^/nuevo:   /'

CONSULTAS=(
  "host|MATCH (h:Host) RETURN h.host_id, h.name, h.ip, h.os_hostname ORDER BY h.host_id;"
  "evento|MATCH (e:HostEvent) RETURN e.event_id, e.timestamp, e.rule_id, e.level, e.decoder, e.location, e.full_log, e.srcuser, e.dstuser, e.srcip, e.srcport, e.uid, e.command, e.data_json, e.wazuh_alert_id ORDER BY e.event_id;"
  "regla|MATCH (r:Rule) RETURN r.rule_id, r.level, r.description, r.groups, r.tactics ORDER BY r.rule_id;"
  "tecnica|MATCH (m:MitreTechnique) RETURN m.technique_id, m.name ORDER BY m.technique_id;"
  "on_host|MATCH (e:HostEvent)-[:ON_HOST]->(h:Host) RETURN e.event_id, h.host_id ORDER BY e.event_id;"
  "matched|MATCH (e:HostEvent)-[:MATCHED]->(r:Rule) RETURN e.event_id, r.rule_id ORDER BY e.event_id;"
  "maps_to|MATCH (r:Rule)-[:MAPS_TO]->(m:MitreTechnique) RETURN r.rule_id, m.technique_id ORDER BY r.rule_id, m.technique_id;"
)
distintos=0
for c in "${CONSULTAS[@]}"; do
  n=${c%%|*}
  q=${c#*|}
  "$KQ" "$W/antiguo.kuzu" "$q" > "$W/volcados/$n.antiguo.txt" 2>&1
  "$KQ" "$W/nuevo.kuzu"   "$q" > "$W/volcados/$n.nuevo.txt" 2>&1
  filas=$(tail -1 "$W/volcados/$n.nuevo.txt")
  if cmp -s "$W/volcados/$n.antiguo.txt" "$W/volcados/$n.nuevo.txt"; then
    echo "IGUAL    $n $filas"
  else
    echo "DISTINTO $n (antiguo: $(tail -1 "$W/volcados/$n.antiguo.txt"), nuevo: $filas)"
    distintos=$((distintos + 1))
  fi
done
rm -rf "$W/antiguo.kuzu" "$W/nuevo.kuzu" "$W/loader_antiguo"
echo "== $distintos volcados distintos de ${#CONSULTAS[@]} (volcados en $W/volcados)"
[ "$distintos" -eq 0 ]
