#!/bin/bash
# [IPV6-REENVIO-D371] (anfitrión, raíz del repo) aRGus no activa el reenvío IPv6. Dos comprobaciones:
#   1. ningún fichero trackeado (salvo documentación y estos dos scripts) lo pide;
#   2. en el defender, con el sniffer en marcha, está a 0 en todas las interfaces y no queda en /etc/sysctl.conf; y las
#      interfaces de captura (deployment en sniffer.json) no aceptan anuncios de router, tampoco tras un reinicio (lo pone argus-aplicar-config, CAPTURA-IPV6-D373).
# Uso: ipv6_sin_reenvio.sh <all.yml>   rc 0 bien; 1 está activado o alguien lo pide; 3 sin medida.
# IPV6_VAGRANT: el vagrant a usar (por defecto, vagrant; el test pone uno falso). Coste lineal.
set -u
Y=${1:?uso: ipv6_sin_reenvio.sh <all.yml>}
VAGRANT=${IPV6_VAGRANT:-vagrant}
LIM=$(ruby scripts/emecas/lab_comun.rb limite "$Y") || { echo "❌ ipv6-sin-reenvio: no se puede leer el límite de $Y"; exit 3; }

IFACES=$(python3 -I -c '
import json, re
d = json.load(open("sniffer/config/sniffer.json", encoding="utf-8"))["deployment"]
n = [d[k]["name"] for k in ("host_interface", "gateway_interface")]
assert all(re.fullmatch(r"[A-Za-z0-9_-]{1,15}", x) for x in n)
print(*n)' 2>/dev/null) || { echo "❌ ipv6-sin-reenvio: sniffer.json no da las interfaces de captura"; exit 3; }

pedido=$(git grep -n -I -E 'ipv6[./]conf[./][^ ]*[./]forwarding' -- . ':!docs' ':!site' ':!*.md' ':!scripts/testing/*ipv6_sin_reenvio.sh')
rc=$?
[ "$rc" -le 1 ] || { echo "❌ ipv6-sin-reenvio: git grep falló (rc=$rc)"; exit 3; }
[ -z "$pedido" ] || { echo "❌ ipv6-sin-reenvio: hay código que toca el reenvío IPv6:"; printf '%s\n' "$pedido"; exit 1; }
echo "PASA  ningún fichero del repo activa el reenvío IPv6"

salida=$(perl scripts/emecas/con_limite.pl "$LIM" "$VAGRANT" ssh defender -c 'echo sniffer=$(pgrep -x -c sniffer); echo persistente=$(grep -c "^net.ipv6.*forwarding *= *[1-9]" /etc/sysctl.conf); grep -H . /proc/sys/net/ipv6/conf/*/forwarding /proc/sys/net/ipv6/conf/*/accept_ra; grep "^net/ipv6/conf/.*accept_ra" /etc/sysctl.d/99-z-argus-captura.conf; echo fin' < /dev/null 2>/dev/null | tr -d '\r')
printf '%s\n' "$salida" | grep -q '^fin$' || { echo "❌ ipv6-sin-reenvio: SIN MEDIDA, el defender no contesta entero en ${LIM} s"; exit 3; }
printf '%s\n' "$salida" | grep -q -E '^sniffer=[1-9]' || { echo "❌ ipv6-sin-reenvio: SIN MEDIDA, el sniffer no está en marcha"; exit 3; }
printf '%s\n' "$salida" | grep -q '/conf/all/forwarding:' || { echo "❌ ipv6-sin-reenvio: SIN MEDIDA, el defender no tiene IPv6"; exit 3; }
activas=$(printf '%s\n' "$salida" | grep -E '/forwarding:[1-9]')
[ -z "$activas" ] || { echo "❌ ipv6-sin-reenvio: activado en el defender:"; printf '%s\n' "$activas"; exit 1; }
printf '%s\n' "$salida" | grep -q '^persistente=0$' || { echo "❌ ipv6-sin-reenvio: /etc/sysctl.conf del defender lo activa al arrancar"; exit 1; }
echo "PASA  defender: reenvío IPv6 a 0 en $(printf '%s\n' "$salida" | grep -c '/forwarding:0$') entradas, con el sniffer en marcha"
for i in $IFACES; do
  printf '%s\n' "$salida" | grep -qF "/conf/$i/accept_ra:0" || { echo "❌ ipv6-sin-reenvio: $i acepta anuncios de router"; exit 1; }
  printf '%s\n' "$salida" | grep -qxF "net/ipv6/conf/$i/accept_ra = 0" || { echo "❌ ipv6-sin-reenvio: $i los aceptaría al reiniciar (falta en 99-z-argus-captura.conf: lo pone argus-aplicar-config al desplegar sniffer.json)"; exit 1; }
done
echo "PASA  defender: $IFACES no aceptan anuncios de router, tampoco tras un reinicio"
