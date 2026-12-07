#!/usr/bin/env bash
# d347_antispoof_bucle.sh - DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 (DAY347): test_protegidos_antispoof_root en
# bucle, con o sin carga de CPU dentro del defender, para provocar el intermitente y leer el diagnostico de cada fallo.
# Se ejecuta DENTRO del defender (vagrant ssh defender -c ...). No toca el repo: escribe en /tmp/d347_as/FASE/ y deja
# el resumen en /vagrant/logs/lab/d347_antispoof/FASE.txt.
# Uso: bash d347_antispoof_bucle.sh FASE N CARGA_GUEST(0|1)
# BIN (entorno) cambia el binario, solo para probar este script fuera del defender.
set -u
FASE=${1:?fase}
N=${2:?numero de corridas}
CARGA=${3:?carga en el defender: 0 o 1}
case "$N" in ''|*[!0-9]*) echo "N no es un entero: $N"; exit 2;; esac
case "$CARGA" in 0|1) ;; *) echo "CARGA tiene que ser 0 o 1: $CARGA"; exit 2;; esac
BIN=${BIN:-/vagrant/firewall-acl-agent/build-production/test_protegidos_antispoof_root}
DIR=/tmp/d347_as/$FASE
OUT_DIR=${OUT_DIR:-/vagrant/logs/lab/d347_antispoof}
[ -x "$BIN" ] || { echo "no existe o no es ejecutable: $BIN"; exit 2; }
rm -rf "$DIR" && mkdir -p "$DIR" "$OUT_DIR" || exit 2
CARGA_PIDS=()
parar_carga() { for p in "${CARGA_PIDS[@]}"; do kill "$p" 2>/dev/null; done; }
trap parar_carga EXIT
if [ "$CARGA" = 1 ]; then
  for i in $(seq 1 "$(nproc)"); do yes > /dev/null & CARGA_PIDS+=($!); done
fi
inicio=$(date +%s)
fallos=0
for i in $(seq 1 "$N"); do
  if ! sudo env LD_LIBRARY_PATH=/usr/local/lib "$BIN" > "$DIR/$i.txt" 2>&1; then
    fallos=$((fallos + 1))
  fi
done
fin=$(date +%s)
parar_carga
CARGA_PIDS=()
R=$OUT_DIR/$FASE.txt
{
  echo "fase=$FASE corridas=$N carga_defender=$CARGA procesos_carga=$([ "$CARGA" = 1 ] && nproc || echo 0) duracion_s=$((fin - inicio))"
  echo "fallos $fallos de $N"
  echo "== comprobaciones que fallan (veces)"
  grep -h 'FALLA linea' "$DIR"/*.txt | sed 's/: esperado.*//' | sort | uniq -c
  echo "== detalle de cada fallo (corrida: linea)"
  grep -H 'FALLA linea' "$DIR"/*.txt | sed "s|^$DIR/||; s|\.txt:|: |"
  echo "== corridas sin la linea final de resumen (el test no termino)"
  for f in "$DIR"/*.txt; do grep -q 'comprobaciones' "$f" || echo "${f##*/}"; done
} > "$R"
cat "$R"
