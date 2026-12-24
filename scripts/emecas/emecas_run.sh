#!/usr/bin/env bash
# DAY303 [ARGUS-EMECAS-RUN-D303]: lanza EMECAS con el anfitrión despierto y deja rastro para emecas_watch.sh
#  - log completo en logs/lab/emecas/emecas_<fecha>.log (enlace emecas_actual.log al ultimo)
#  - emecas_actual.pid (este script), emecas_actual.start (epoch de inicio), emecas_actual.rc (al terminar)
#  - macOS: caffeinate -dims: ni el Mac ni el disco duermen mientras dure (con tapa cerrada hace falta corriente)
#  - Linux [EMECAS-LINUX-D366]: systemd-inhibit, si deja (por SSH puede no dejar); si no, se dice en el log y se lanza igual.
#    Va aparte, no envolviendo a make: asi el pid de make sigue siendo el de su grupo, el que se usa para pararlo
# Uso (raiz del repo), en segundo plano para que cerrar la terminal no lo mate:
#   nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null 2>&1 &
set -u
OBJ="${1:-emecas+++}"
PERFIL="${2:-production}"
DIR=logs/lab/emecas
mkdir -p "$DIR"
TS=$(date +%Y%m%d_%H%M%S)
LOG="$DIR/emecas_${TS}.log"
# [EMECAS-RUN-DOBLE-D358] ni con el lanzador vivo ni con su make vivo. Lanzado con la salida a /dev/null este aviso no se
# ve: emecas_watch.sh muestra entonces la corrida que ya había.
. "$(dirname "$0")/emecas_vivo.sh"
if [[ ! -f "$DIR/emecas_actual.rc" ]] && lanzador_vivo "$(cat "$DIR/emecas_actual.pid" 2>/dev/null)"; then
  echo "[EMECAS-RUN] ya hay una corrida viva (pid $(cat "$DIR/emecas_actual.pid")); no lanzo otra"
  exit 1
fi
mk=$(make_emecas_vivo)
if [[ -n "$mk" ]]; then
  echo "[EMECAS-RUN] hay un make emecas vivo (pid ${mk}) sin su lanzador; no lanzo otra. Para pararlo: kill -TERM -${mk}"
  exit 1
fi
rm -f "$DIR/emecas_actual.rc"
echo "$$" > "$DIR/emecas_actual.pid"
date +%s > "$DIR/emecas_actual.start"
ln -sfn "emecas_${TS}.log" "$DIR/emecas_actual.log"
echo "[EMECAS-RUN] inicio $(date '+%F %T') objetivo=${OBJ} PROFILE=${PERFIL} log=${LOG}" > "$LOG"
# DAY303 M1: lanzado en segundo plano desde zsh, vagrant toco la terminal y el job quedo
# "suspended (tty output)" (estado T, sin avanzar). Se corta todo lazo con la terminal:
# stdin de /dev/null y nueva sesion (setsid, via python3: macOS no trae el comando setsid),
# asi no hay terminal de control y SIGTTOU/SIGTTIN no pueden pararlo.
DESPIERTO=()
if [[ "$(uname -s)" == "Darwin" ]]; then
  DESPIERTO=(caffeinate -dims)
else
  INHIBIR=(systemd-inhibit --what=idle:sleep --who=EMECAS --why="EMECAS en marcha" --mode=block)
  if "${INHIBIR[@]}" true < /dev/null > /dev/null 2>&1; then
    "${INHIBIR[@]}" tail --pid="$$" -f /dev/null < /dev/null > /dev/null 2>&1 &
    echo "[EMECAS-RUN] systemd-inhibit: la maquina no se dormira mientras dure" >> "$LOG"
  else
    echo "[EMECAS-RUN] AVISO: systemd-inhibit no deja o no esta; si esta maquina se duerme sola, la corrida se parara" >> "$LOG"
  fi
fi
# ${X[@]+...}: con set -u, el bash 3.2 del Mac falla con un array vacio
python3 -c 'import os, sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])' \
  ${DESPIERTO[@]+"${DESPIERTO[@]}"} make "$OBJ" PROFILE="$PERFIL" < /dev/null >> "$LOG" 2>&1
rc=$?
echo "[EMECAS-RUN] fin $(date '+%F %T') rc=${rc}" >> "$LOG"
echo "$rc" > "$DIR/emecas_actual.rc"
exit "$rc"
