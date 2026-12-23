#!/usr/bin/env bash
# scripts/parar_componente.sh — [PARADA-ORDENADA-D364] DEBT-PIPELINE-STOP-GRACEFUL-001 (decisión de Alonso DAY299): para
# un componente del pipeline con SIGTERM y espera a que acabe, para que escriba su último resumen y se dé de baja. Antes,
# pipeline-stop cerraba su sesión de tmux y moría sin hacerlo (DAY364: 6 DROP del firewall recibidos y sin contar).
# SIGKILL solo si no acaba en GRACIA_S, y lo dice. Lo llama pipeline-stop en el defender.
# Uso: parar_componente.sh NOMBRE GRACIA_S    rc 0 = parado (o no estaba); 1 = sigue vivo tras SIGKILL; 2 = mal llamado
set -u
[ $# = 2 ] && [[ "$1" =~ ^[a-z][a-z0-9-]*$ ]] && [[ "$2" =~ ^[1-9][0-9]*$ ]] || { echo "uso: $0 NOMBRE GRACIA_S"; exit 2; }
# el binario como primera palabra de la línea de órdenes (como en_marcha, en el Makefile): ni el sudo ni el tmux que lo
# lanzan, y sin el corte a 15 caracteres de pgrep -x
P="^[^ ]*$1( |\$)"
vivo() { pgrep -f -- "$P" > /dev/null; }
senal() { if [ "$(id -u)" = 0 ]; then pkill "-$1" -f -- "$P"; else sudo -n pkill "-$1" -f -- "$P"; fi; }
espera() { local n=$(($1 * 10)); while [ "$n" -gt 0 ] && vivo; do sleep 0.1; n=$((n - 1)); done; ! vivo; }

vivo || { echo "➖ $1 no estaba en marcha"; exit 0; }
senal TERM
if espera "$2"; then echo "✅ $1 parado de forma ordenada"; exit 0; fi
echo "⚠️  $1 no paró en $2 s: SIGKILL. Se pierde lo que llevara contado desde su último resumen"
senal KILL
espera 5 || { echo "❌ $1 sigue vivo tras SIGKILL"; exit 1; }
