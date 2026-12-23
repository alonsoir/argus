#!/usr/bin/env bash
# scripts/test_parar_componente.sh — [PARADA-ORDENADA-D364] parar_componente.sh con procesos de mentira (defender: make
# test-parar-componente). No toca el pipeline: los nombres llevan el PID de este test.
set -u
S=$(cd "$(dirname "$0")" && pwd)/parar_componente.sh
T=$(mktemp -d) || exit 1
N="prueba-componente-$$"  # más de 15 caracteres, como firewall-acl-agent
trap 'pkill -KILL -f "^$T/" 2> /dev/null; rm -rf "${T:?}"' EXIT
fallos=0; casos=0
ver() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
no() { ! "$@"; }
vive() { pgrep -f "^$T/$1( |\$)" > /dev/null; }
lanza() { (exec -a "$T/$1" sleep 300) > /dev/null 2>&1 & for _ in $(seq 50); do vive "$1" && return 0; sleep 0.1; done; return 1; }

bash "$S" "$N" 5 > "$T/log"; ver $? "no estaba en marcha: rc 0"
grep -q "➖ $N no estaba" "$T/log"; ver $? "y lo dice"
lanza "$N"; lanza "$N-otro"
bash "$S" "$N" 5 > "$T/log"; ver $? "atiende SIGTERM: rc 0"
grep -q "✅ $N parado de forma ordenada" "$T/log" && no vive "$N"; ver $? "parado, sin SIGKILL"
vive "$N-otro"; ver $? "otro proceso con el nombre más largo no se toca"
(trap '' TERM; exec -a "$T/$N" sleep 300) > /dev/null 2>&1 &
for _ in $(seq 50); do vive "$N" && break; sleep 0.1; done
bash "$S" "$N" 1 > "$T/log" 2>&1; ver $? "no atiende SIGTERM: acaba con SIGKILL, rc 0"
grep -q "⚠️  $N no paró en 1 s: SIGKILL" "$T/log" && no vive "$N"; ver $? "y avisa de lo que se pierde"
no bash "$S" 'x; id' 5 > /dev/null; ver $? "rechaza un nombre con otra orden dentro"
no bash "$S" "$N" 0 > /dev/null; ver $? "rechaza un plazo de 0"
if [ "$fallos" = 0 ]; then echo "[PARAR-COMPONENTE] RESULTADO PASA ($casos casos)"; exit 0; fi
echo "[PARAR-COMPONENTE] RESULTADO FALLA ($fallos de $casos)"; exit 1
