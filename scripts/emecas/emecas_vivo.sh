#!/usr/bin/env bash
# scripts/emecas/emecas_vivo.sh — [EMECAS-RUN-DOBLE-D358] lo usan emecas_run.sh y emecas_watch.sh (source), Mac.
# El 16-dic el lanzador de una corrida murió con su make vivo; emecas_run.sh solo miraba el lanzador y dejó lanzar otra
# encima, que cayó en vagrant-destroy y se quedó con el registro de la primera (DEBT-EMECAS-RUN-DOBLE-001).

# make_emecas_vivo: pid del primer «make emecas», «emecas++» o «emecas+++» en marcha; nada si no hay. No cuentan los demás
# objetivos (emecas-progreso, emecas-frescura...).
make_emecas_vivo() {
  ps -A -o pid=,command= | LC_ALL=C awk '$2 ~ /(^|\/)g?make$/ && $3 ~ /^emecas\+*$/ { print $1; exit }'
}

# lanzador_vivo PID: el pid sigue siendo un emecas_run.sh (tras reiniciar el Mac puede ser otro proceso)
lanzador_vivo() {
  [ -n "${1:-}" ] || return 1
  ps -A -o pid=,command= | LC_ALL=C awk -v p="$1" '$1 == p && /emecas_run\.sh/ { e = 1 } END { exit !e }'
}
