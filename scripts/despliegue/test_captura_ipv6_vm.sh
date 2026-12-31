#!/usr/bin/env bash
# scripts/despliegue/test_captura_ipv6_vm.sh — [CAPTURA-IPV6-D373] argus-aplicar-config y el IPv6 de las tarjetas de captura, con
# el núcleo y el ip de verdad. Root, en el defender (make test-ipv6-sin-reenvio). Todo pasa en un espacio de red propio, con dos
# tarjetas virtuales que desaparecen al acabar: ni la red de la máquina ni /etc/sysctl.d cambian, y nada va a syslog.
#   C1 lo instalado es lo del repo;   C2 una tarjeta sin nada aprendido: puesto, y después ya_estaba;
#   C3 con una ruta aprendida: en_uso y no se toca;   C4 tras las órdenes que da el aviso: ya_estaba.
set -u
LC_ALL=C; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
ORDEN=/usr/local/sbin/argus-aplicar-config
if [ "${1:-}" != dentro ]; then
  D=$(mktemp -d); trap 'rm -rf "$D"' EXIT
  D=$D timeout 60 unshare -n bash "$0" dentro
  exit $?
fi
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
A=/proc/sys/net/ipv6/conf/argusc0/accept_ra
probar() {
  python3 -I -c '
import importlib.machinery, importlib.util, json, sys
sys.dont_write_bytecode = True
c = importlib.machinery.SourceFileLoader("orden", sys.argv[1])
m = importlib.util.module_from_spec(importlib.util.spec_from_loader("orden", c))
c.exec_module(m)
j = json.dumps({"deployment": {"mode": "host-only", "host_interface": {"name": "argusc0"}}}).encode()
for r in m.Captura(persistente=sys.argv[2]).ejecutar(j):
    print(*r)' "$ORDEN" "$D/c.conf"
}
caso() {  # nombre, resultado esperado, accept_ra que tiene que quedar
  local s; s=$(probar 2>&1)
  if grep -q "^argusc0 $2 " <<< "$s" && [ "$(cat $A)" = "$3" ]; then ver 0 "$1"; else ver 1 "$1 (accept_ra=$(cat $A)): $s"; fi
}
cmp -s "$RAIZ/scripts/despliegue/argus_aplicar_config.py" "$ORDEN"; ver $? "C1 la orden es la del repo"
ip link add argusc0 type veth peer name argusc1 && ip link set argusc1 up && ip link set argusc0 up || { echo "❌ sin tarjetas de prueba"; exit 1; }
echo 1 > $A
caso "C2 sin nada aprendido, se pone a 0" puesto 0
grep -qxF "net/ipv6/conf/argusc0/accept_ra = 0" "$D/c.conf"; ver $? "C2 y queda para el reinicio"
caso "C2 la segunda vez ya estaba" ya_estaba 0
rm "$D/c.conf"; echo 1 > $A
ip -6 route add default via fe80::1 dev argusc0 proto ra || { echo "❌ sin ruta de prueba"; exit 1; }
caso "C3 con una ruta aprendida no se toca" en_uso 1
[ ! -e "$D/c.conf" ]; ver $? "C3 ni queda para el reinicio"
M=$(probar)
grep -q 'sudo sysctl -w net/ipv6/conf/argusc0/accept_ra=0 ; sudo ip -6 route flush dev argusc0 proto ra ; sudo ip -6 addr flush dev argusc0 scope global dynamic ;' <<< "$M"
ver $? "C4 el aviso da las órdenes"
sysctl -q -w net/ipv6/conf/argusc0/accept_ra=0; ip -6 route flush dev argusc0 proto ra; ip -6 addr flush dev argusc0 scope global dynamic
caso "C4 y después de ellas, protegida" ya_estaba 0
if [ "$fallos" = 0 ]; then echo "PASA test_captura_ipv6_vm"; exit 0; fi
echo "FALLA test_captura_ipv6_vm ($fallos)"; exit 1
