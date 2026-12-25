#!/usr/bin/env bash
# scripts/despliegue/test_argus_deploy_vm.sh — [ARGUS-DEPLOY-LIMITADO-D366] en un nodo del plano de control o, con el
# argumento «defender», en el defender [DEPLOY-DEFENDER-D367]: argus-deploy solo puede ejecutar como root las órdenes del
# despliegue. Root; make test-argus-deploy lo pasa en cada máquina. Solo lectura.
#   D1 lo que sudo le deja es exactamente la lista esperada (en el nodo del etcd-server, también argus-aplicar-config);
#   D2 una orden permitida funciona, y ni un argumento de más ni ninguna otra orden pasan;
#   D3 no está en ningún grupo aparte del suyo, y las órdenes y lo que ejecutan como root solo los puede escribir root.
#   D4 (defender) Ansible, como jenkins, entra con el inventario del lab y es argus-deploy; con otra huella, no entra.
# En el defender del lab los binarios están en /vagrant (son del usuario vagrant, que ya es administrador): de ellos se exige
# que argus-deploy no los pueda escribir. D1 y D3 se prueban también contra datos malos: una comprobación que los diera por buenos es un fallo.
set -u
LC_ALL=C; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
case "${1:-nodo}" in nodo|defender) MAQUINA=${1:-nodo};; *) echo "uso: $0 [defender]"; exit 2;; esac
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
no() { ! "$@"; }
S=/usr/local/sbin
R='(root) NOPASSWD:'  # aparte: ggshield toma por contraseña lo que sigue a «PASSWD:»
if [ "$MAQUINA" = defender ]; then
  ESPERADO=$(for c in sniffer ml-detector isolate firewall-acl-agent; do echo "$R $S/argus-aplicar-config $c"; done)
  EJECUTA="$S/argus-aplicar-config /etc/argus-aplicar-config /etc/argus-aplicar-config/config.json"
  QUITA=' isolate$'
else
  ESPERADO=$(for v in estado aplicar arrancar reiniciar miembros salud rbac comprobar; do echo "$R $S/argus-etcd-nodo $v"; done)
  EJECUTA="$S/argus-etcd-nodo /usr/local/bin/etcd /usr/local/bin/etcdctl"
  QUITA=' salud$'
fi
if [ "$MAQUINA" = nodo ] && [ -e /opt/argus/etcd-server ]; then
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
no permisos_bien "$(printf '%s\n' "$L" | grep -v "$QUITA")"; ver $? "D1 rechaza que falte una"

prohibido() { local s r; s=$(como "$@"); r=$?; [ "$r" = 1 ] && grep -q 'sudo: a password is required' <<< "$s"; ver $? "D2 sudo no le deja: $*"; }
prohibido /bin/sh -c id
if [ "$MAQUINA" = defender ]; then
  # sin JSON por la entrada la orden no llega a mirar ningún fichero: prueba el sudo sin desplegar nada
  O=$(como "$S/argus-aplicar-config" sniffer); R=$?
  [ "$R" = 1 ] && grep -q 'comp=sniffer resultado=rechazado .* usuario=argus-deploy .*no ha llegado ningún JSON' <<< "$O"
  ver $? "D2 argus-aplicar-config sniffer se ejecuta y, sin JSON, lo rechaza (rc $R)"
  prohibido "$S/argus-aplicar-config"
  prohibido "$S/argus-aplicar-config" etcd-server
  prohibido "$S/argus-aplicar-config" sniffer otro
  prohibido /usr/bin/systemctl stop falco-modern-bpf
  prohibido /usr/bin/cat /etc/argus-pki/firewall-acl-agent.key
else
  O=$(como "$S/argus-etcd-nodo" estado); R=$?
  [ "$R" = 0 ] && [ "$O" = '{"faltan": [], "datos": true}' ]; ver $? "D2 argus-etcd-nodo estado (rc $R): $O"
  prohibido "$S/argus-etcd-nodo"
  prohibido "$S/argus-etcd-nodo" salud otro
  prohibido /usr/bin/systemctl restart etcd
  prohibido /usr/local/bin/etcdctl version
  prohibido /usr/bin/cat /etc/etcd/tls/etcd.key
fi

[ "$(id -nG argus-deploy)" = argus-deploy ]; ver $? "D3 sin más grupos que el suyo ($(id -nG argus-deploy))"
# shellcheck disable=SC2086
de_root $EJECUTA; ver $? "D3 lo que se ejecuta como root es de root y nadie más lo escribe ($(wc -w <<< "$EJECUTA") rutas)"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
chmod 0755 "$T"  # argus-deploy y jenkins tienen que llegar a lo de dentro
: > "$T/x"; chmod 0775 "$T/x"; no de_root "$T/x" > /dev/null; ver $? "D3 rechaza un fichero que escribe el grupo"
chmod 0755 "$T/x"; chown argus-deploy "$T/x"; no de_root "$T/x" > /dev/null; ver $? "D3 rechaza un fichero de otro usuario"
if [ "$MAQUINA" = defender ]; then
  cmp -s "$RAIZ/scripts/despliegue/argus_aplicar_config.py" "$S/argus-aplicar-config" \
    && cmp -s "$RAIZ/provisioning/aplicar-config/defender.json" /etc/argus-aplicar-config/config.json
  ver $? "D3 la orden y su configuración son las del repo"
  # se miran también los directorios: quien escribe en uno puede cambiar el fichero
  B=$(python3 -I -c '
import json, os, sys
r = set()
for p in json.load(open(sys.argv[1]))["componentes"].values():
    b = p["binario"]
    while b != "/":
        r.add(b); b = os.path.dirname(b)
print("\n".join(sorted(r)))' /etc/argus-aplicar-config/config.json)
  escribibles() { local f; while read -r f; do [ -e "$f" ] || echo "falta $f"; runuser -u argus-deploy -- test -w "$f" && echo "$f"; done <<< "$1"; return 0; }
  X=$(escribibles "$B"); [ -n "$B" ] && [ -z "$X" ]; ver $? "D3 argus-deploy no puede escribir los binarios ni sus directorios ($(wc -l <<< "$B") rutas)${X:+: $X}"
  [ -n "$(escribibles "$T/x")" ]; ver $? "D3 rechaza un binario que argus-deploy puede escribir"

  # ANSIBLE_SSH_ARGS vacío: sin conexión compartida, que la segunda llamada reutilizaría sin mirar la huella
  ansible_como_jenkins() { (cd "$RAIZ" && runuser -u jenkins -- env HOME=/var/lib/jenkins LC_ALL=C.UTF-8 ANSIBLE_SSH_ARGS= ansible defender -i ansible/inventory/dev.yml -m command -a whoami "$@" < /dev/null 2>&1); }
  O=$(ansible_como_jenkins); R=$?
  [ "$R" = 0 ] && grep -qx argus-deploy <<< "$O"; ver $? "D4 Ansible, como jenkins, entra en el defender como argus-deploy (rc $R)"
  [ "$R" = 0 ] || printf '%s\n' "$O" | sed 's/^/      | /'
  ssh-keygen -q -t ed25519 -N "" -f "$T/otra"
  echo "192.168.100.1 $(cut -d' ' -f1,2 "$T/otra.pub")" > "$T/known_hosts"; chmod 0644 "$T/known_hosts"
  O=$(ansible_como_jenkins -e "{\"ansible_ssh_common_args\": \"-o UserKnownHostsFile=$T/known_hosts -o StrictHostKeyChecking=yes\"}"); R=$?
  [ "$R" != 0 ] && grep -qi 'host key verification failed' <<< "$O"; ver $? "D4 con otra huella no entra (rc $R)"
else
  cmp -s "$RAIZ/scripts/despliegue/argus_etcd_nodo.py" "$S/argus-etcd-nodo"; ver $? "D3 la orden es la del repo"
fi

if [ "$fallos" = 0 ]; then echo "[ARGUS-DEPLOY] $(hostname) RESULTADO PASA"; exit 0; fi
echo "[ARGUS-DEPLOY] $(hostname) RESULTADO FALLA ($fallos)"
exit 1
