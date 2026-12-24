#!/usr/bin/env bash
# scripts/emecas/test_emecas_run.sh — [EMECAS-RUN-DOBLE-D358] test de emecas_run.sh y emecas_watch.sh con ps, make,
# caffeinate y sleep falsos, en un temporal. Las líneas de ps son las del Mac del 16-dic. No lanza nada ni toca logs/.
# Uso (Mac o Linux): bash scripts/emecas/test_emecas_run.sh [CARPETA]   (por defecto, la de este test)
set -u
A=$(cd "${1:-$(dirname "$0")}" && pwd) || exit 2
T=$(mktemp -d) || exit 2
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/repo/logs/lab/emecas"; D=$T/repo/logs/lab/emecas; export T
printf '#!/bin/bash\ncat "$T/ps.txt"\n' > "$T/bin/ps"
printf '#!/bin/bash\necho "caffeinate $1" >> "$T/despierto.txt"\nshift\nexec "$@"\n' > "$T/bin/caffeinate"
printf '#!/bin/bash\n[ "$1" = -s ] && cat "$T/sistema"\n' > "$T/bin/uname"; echo Darwin > "$T/sistema"
# systemd-inhibit de mentira: rc de $T/inhibe_rc; apunta la orden que le mandan sostener
printf '#!/bin/bash\nwhile [[ "$1" == --* ]]; do shift; done\n[ "$(cat "$T/inhibe_rc")" = 0 ] || exit 1\necho "inhibe $1" >> "$T/despierto.txt"\n' > "$T/bin/systemd-inhibit"
printf '#!/bin/bash\necho "$*" >> "$T/make.txt"\necho corrida falsa\nexit 3\n' > "$T/bin/make"
printf '#!/bin/bash\nkill -TERM "$PPID"\n' > "$T/bin/sleep"   # el watch no acaba solo con una corrida viva
chmod +x "$T"/bin/*; PATH=$T/bin:$PATH
MAKE_VIVO='  900 /Library/Developer/CommandLineTools/usr/bin/make emecas+++ PROFILE=production'
LANZADOR='  777 bash scripts/emecas/emecas_run.sh emecas+++ production'
total=0; bien=0
caso() { total=$((total + 1)); if [ "$2" = 0 ]; then bien=$((bien + 1)); echo "PASA  $1"; else echo "FALLA $1"; printf '%s\n' "$out" | sed 's/^/      /'; fi; }
prepara() {  # LINEAS_PS [RC]: una corrida anterior con el lanzador 777
  rm -rf "$D" "$T/make.txt"; mkdir -p "$D"; printf '%s\n' "$1" > "$T/ps.txt"
  echo 777 > "$D/emecas_actual.pid"; echo 1 > "$D/emecas_actual.start"; echo "la de antes" > "$D/emecas_vieja.log"
  ln -sfn emecas_vieja.log "$D/emecas_actual.log"; [ -z "${2:-}" ] || echo "$2" > "$D/emecas_actual.rc"
}
corre() { out=$(cd "$T/repo" && bash "$A/emecas_run.sh" emecas+++ production 2>&1); rc=$?; }
mira() { out=$(cd "$T/repo" && bash "$A/emecas_watch.sh" 1 2>&1); }
rechaza() { [ "$rc" = 1 ] && [ ! -e "$T/make.txt" ] && [ "$(cat "$D/emecas_actual.pid")" = 777 ] \
  && [ "$(readlink "$D/emecas_actual.log")" = emecas_vieja.log ] && [[ "$out" == *"$1"* ]]; }
lanza() { [ "$rc" = 3 ] && grep -q '^emecas+++ PROFILE=production$' "$T/make.txt" && [ "$(cat "$D/emecas_actual.rc")" = 3 ]; }

prepara "$LANZADOR"$'\n'"$MAKE_VIVO"; corre; rechaza "ya hay una corrida viva (pid 777)"; caso "lanzador y make vivos: no lanza" $?
prepara "$MAKE_VIVO"; corre; rechaza "make emecas vivo (pid 900) sin su lanzador"; caso "lanzador muerto y make vivo (16-dic): no lanza" $?
prepara "$MAKE_VIVO" 2; corre; rechaza "make emecas vivo (pid 900)"; caso "make vivo aunque haya rc de otra: no lanza" $?
prepara "  901 make emecas"; corre; rechaza "(pid 901)"; caso "make emecas a secas: no lanza" $?
prepara "  777 /usr/sbin/otra_cosa"; corre; lanza; caso "pid reutilizado por otro proceso: lanza" $?
prepara "  902 make emecas-progreso"$'\n'"  903 vim notas make emecas+++"$'\n'"  904 make lab-e2e"; corre; lanza; caso "otros objetivos y otros procesos: lanza" $?
prepara "    1 /sbin/launchd" 0; corre; lanza; caso "nada vivo: lanza" $?

# [EMECAS-LINUX-D366]
limpio() { rm -f "$T/despierto.txt"; prepara "    1 /sbin/init" 0; }
registro() { cat "$D/emecas_actual.log"; }
limpio; corre; lanza && [ "$(cat "$T/despierto.txt")" = "caffeinate -dims" ]; caso "macOS: make bajo caffeinate" $?
echo Linux > "$T/sistema"; echo 0 > "$T/inhibe_rc"
limpio; corre; for _ in 1 2 3 4 5 6 7 8 9 10; do [ "$(wc -l < "$T/despierto.txt")" -ge 2 ] && break; /bin/sleep 0.2; done
lanza && [ "$(xargs < "$T/despierto.txt")" = "inhibe true inhibe tail" ] && registro | grep -q 'no se dormira'; caso "Linux: systemd-inhibit aparte y make sin caffeinate" $?
echo 1 > "$T/inhibe_rc"; limpio; corre; lanza && [ ! -e "$T/despierto.txt" ] && registro | grep -q 'AVISO: systemd-inhibit'; caso "Linux sin permiso para inhibir: lo dice y lanza" $?
rm "$T/bin/systemd-inhibit"; echo Darwin > "$T/sistema"

prepara "$MAKE_VIVO"; mira; [[ "$out" == *"VIVA SIN LANZADOR (make pid 900)"* ]]; caso "watch: make vivo sin lanzador" $?
prepara "$MAKE_VIVO" 2; mira; [[ "$out" == *"rc=2"* && "$out" == *"hay otro make emecas vivo (pid 900)"* ]]; caso "watch: terminada, con otra viva" $?
prepara "    1 /sbin/launchd" 0; mira; [[ "$out" == *"VERDE"* && "$out" != *OJO* ]]; caso "watch: verde" $?
prepara "    1 /sbin/launchd"; mira; [[ "$out" == *"MUERTA sin rc"* ]]; caso "watch: muerta" $?
prepara "$LANZADOR"$'\n'"$MAKE_VIVO"; mira; [[ "$out" == *"VIVA (pid 777)"* ]]; caso "watch: viva" $?
echo "test_emecas_run: $bien/$total casos"
[ "$bien" -eq "$total" ]
