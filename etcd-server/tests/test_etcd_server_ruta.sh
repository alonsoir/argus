#!/usr/bin/env bash
# etcd-server/tests/test_etcd_server_ruta.sh BINARIO JSON — [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c3.
# Lanza el binario y mira qué hace con -c. Todos los casos terminan antes de escuchar en un puerto:
#   fuera de /etc/ml-defender/ o vacío: [CONFIG-ERROR], código 1 y ni llega a leer el JSON
#   ruta buena que no existe, con --check-config: la lee (no la encuentra) y lo dice
#   --check-config con un JSON fuera del prefijo: lo valida (Ansible comprueba así el temporal antes de instalarlo)
#   [JSON-ESTRICTO-D369] una clave repetida se dice, y --check-config sale con 1; el JSON del repo, sin avisos de ese tipo
# No ejecuta como root ni escribe fuera de su temporal.
set -uo pipefail
BIN=${1:?falta el binario}; JSON=${2:?falta el JSON}
T=$(mktemp -d) || exit 1
trap 'rm -rf "$T"' EXIT
cp "$JSON" "$T/candidato.json" || exit 1
N=0; MAL=0
lanzar() { LD_LIBRARY_PATH="/usr/local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" timeout 10 "$BIN" "$@" > "$T/sal.txt" 2>&1; RC=$?; }
comprobar() {  # descripción orden...
    local d=$1; shift; N=$((N+1))
    if "$@"; then echo "✅ $d"; else MAL=$((MAL+1)); echo "❌ $d (código $RC)"; head -n 15 "$T/sal.txt"; fi
}
sale() { [ "$RC" -eq "$1" ]; }
dice() { grep -qF -- "$1" "$T/sal.txt"; }
calla() { ! grep -qF -- "$1" "$T/sal.txt"; }

lanzar -c "$T/candidato.json"
comprobar "fuera del prefijo: código 1" sale 1
comprobar "fuera del prefijo: motivo=prefijo" dice "[CONFIG-ERROR] comp=etcd-server campo=fichero valor=$T/candidato.json origen=-c motivo=prefijo"
comprobar "fuera del prefijo: no lee el JSON" calla "[ETCD-CONFIG]"

lanzar -c ""
comprobar "-c vacío: código 1" sale 1
comprobar "-c vacío: motivo=vacio" dice " origen=-c motivo=vacio "

lanzar -c /etc/ml-defender/../../etc/hostname
comprobar "salir del prefijo con ..: código 1" sale 1
comprobar "salir del prefijo con ..: motivo=prefijo" dice "valor=/etc/hostname origen=-c motivo=prefijo"

lanzar --check-config -c "$T/candidato.json"
comprobar "--check-config fuera del prefijo: valida ese fichero" dice "[ETCD-CONFIG-CHECK] $T/candidato.json: "
comprobar "--check-config fuera del prefijo: sin [CONFIG-ERROR]" calla "[CONFIG-ERROR]"
comprobar "JSON del repo: ninguna clave repetida" calla "CFG_JSON_"

lanzar --check-config -c "$T/no-existe.json"
comprobar "--check-config de un fichero que no existe: código 1" sale 1
comprobar "--check-config de un fichero que no existe: lo dice" dice "no se puede abrir $T/no-existe.json"

{ printf '{"heartbeat": {"interval_seconds": 77}, '; tail -c +2 "$T/candidato.json"; } > "$T/repetida.json"
lanzar --check-config -c "$T/repetida.json"
comprobar "clave repetida: código 1" sale 1
comprobar "clave repetida: la dice" dice "[CONFIG-AVISO] comp=etcd-server campo=heartbeat valor=\"\" origen=json motivo=formato id=CFG_JSON_REPETIDA "
comprobar "clave repetida: vale la última" calla "campo=heartbeat.interval_seconds valor=77 "

lanzar -c
comprobar "-c sin ruta: código 2" sale 2

echo "[ETCD-RUTA] comprobaciones=$N fallos=$MAL"
[ "$MAL" -eq 0 ]
