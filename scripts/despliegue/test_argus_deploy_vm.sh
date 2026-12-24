#!/usr/bin/env bash
# scripts/despliegue/test_argus_deploy_vm.sh — [ARGUS-DEPLOY-LIMITADO-D366] en un nodo del plano de control: argus-deploy solo
# puede ejecutar como root las órdenes del despliegue. Root; make test-argus-deploy lo pasa en cada nodo. Solo lectura.
#   D1 lo que sudo le deja es exactamente la lista esperada (en el nodo del etcd-server, también argus-aplicar-config);
#   D2 una orden permitida funciona, y ni un argumento de más ni ninguna otra orden pasan;
#   D3 no está en ningún grupo aparte del suyo, y las órdenes y lo que ejecutan como root solo los puede escribir root.
# D1 y D3 se prueban también contra datos malos: una comprobación que los diera por buenos es un fallo.
set -u
LC_ALL=C; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
no() { ! "$@"; }
S=/usr/local/sbin
R='(root) NOPASSWD:'  # aparte: ggshield toma por contraseña lo que sigue a «PASSWD:»
ESPERADO=$(for v in estado aplicar arrancar reiniciar miembros salud rbac comprobar; do echo "$R $S/argus-etcd-nodo $v"; done)
EJECUTA="$S/argus-etcd-nodo /usr/local/bin/etcd /usr/local/bin/etcdctl"
if [ -e /opt/argus/etcd-server ]; then
  ESPERADO="$ESPERADO
$R $S/argus-aplicar-config etcd-server"
  EJECUTA="$EJECUTA $S/argus-aplicar-config $(find /opt/argus/etcd-server | xargs)"
fi
permisos_bien() { [ "$(printf '%s\n' "$1" | sed -n 's/^ *\((.*\)$/\1/p' | sort)" = "$(printf '%s\n' "$ESPERADO" | sort)" ]; }  # salida de sudo -l -U
de_root() { local f; for f in "$@"; do [ -z "$(find -L "$f" -maxdepth 0 \( ! -user root -o -perm /022 \) 2>&1)" ] || { echo "      $(stat -Lc '%U %a %n' "$f")"; return 1; }; done; }
como() { runuser -u argus-deploy -- sudo -n "$@" < /dev/null 2>&1; }

L=$(sudo -l -U argus-deploy 2>&1)
permisos_bien "$L"; ver $? "D1 sudo le deja exactamente $(printf '%s\n' "$ESPERADO" | wc -l) órdenes"
no permisos_bien "$L
    (ALL) NOPASSWD: ALL"; ver $? "D1 rechaza un sudo para todo"
no permisos_bien "$(printf '%s\n' "$L" | grep -v ' salud$')"; ver $? "D1 rechaza que falte una"

O=$(como "$S/argus-etcd-nodo" estado); R=$?
[ "$R" = 0 ] && [ "$O" = '{"faltan": [], "datos": true}' ]; ver $? "D2 argus-etcd-nodo estado (rc $R): $O"
prohibido() { local s r; s=$(como "$@"); r=$?; [ "$r" = 1 ] && grep -q 'sudo: a password is required' <<< "$s"; ver $? "D2 sudo no le deja: $*"; }
prohibido /bin/sh -c id
prohibido "$S/argus-etcd-nodo"
prohibido "$S/argus-etcd-nodo" salud otro
prohibido /usr/bin/systemctl restart etcd
prohibido /usr/local/bin/etcdctl version
prohibido /usr/bin/cat /etc/etcd/tls/etcd.key

[ "$(id -nG argus-deploy)" = argus-deploy ]; ver $? "D3 sin más grupos que el suyo ($(id -nG argus-deploy))"
# shellcheck disable=SC2086
de_root $EJECUTA; ver $? "D3 lo que se ejecuta como root es de root y nadie más lo escribe ($(wc -w <<< "$EJECUTA") rutas)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
: > "$T/x"; chmod 0775 "$T/x"; no de_root "$T/x" > /dev/null; ver $? "D3 rechaza un fichero que escribe el grupo"
chmod 0755 "$T/x"; chown argus-deploy "$T/x"; no de_root "$T/x" > /dev/null; ver $? "D3 rechaza un fichero de otro usuario"
cmp -s "$RAIZ/scripts/despliegue/argus_etcd_nodo.py" "$S/argus-etcd-nodo"; ver $? "D3 la orden es la del repo"

if [ "$fallos" = 0 ]; then echo "[ARGUS-DEPLOY] $(hostname) RESULTADO PASA"; exit 0; fi
echo "[ARGUS-DEPLOY] $(hostname) RESULTADO FALLA ($fallos)"
exit 1
