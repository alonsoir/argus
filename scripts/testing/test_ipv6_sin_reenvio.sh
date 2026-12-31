#!/bin/bash
# [IPV6-REENVIO-D371] (anfitrión, raíz del repo, sin VMs) ipv6_sin_reenvio.sh con un vagrant falso: su código de salida
# y su veredicto en cada caso; y que cae si un fichero trackeado vuelve a activar el reenvío (en un repo de mentira).
set -u
[ -f Makefile ] && [ -f Vagrantfile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
R=$PWD
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }

cat > "$T/vagrant" <<'FALSO'
#!/bin/bash
[ "$1 $2 $3" = "ssh defender -c" ] || exit 99
[ "$(cat "$IPV6_DIR/dice")" != colgar ] || exec sleep 60
cat "$IPV6_DIR/dice"
FALSO
chmod +x "$T/vagrant"
export IPV6_DIR="$T" IPV6_VAGRANT="$T/vagrant"
printf 'argus_lab_llamada_vm_limite_s: 10\n' > "$T/all.yml"
dice() {  # sniffer persistente all eth1 [accept_ra_eth2] [persistente_eth2]
  printf 'sniffer=%s\r\npersistente=%s\r\n' "$1" "$2"
  printf '/proc/sys/net/ipv6/conf/%s/forwarding:%s\r\n' all "$3" eth1 "$4"
  printf '/proc/sys/net/ipv6/conf/%s/accept_ra:%s\r\n' eth1 0 eth2 "${5:-0}"
  printf 'net/ipv6/conf/%s/accept_ra = %s\r\n' eth1 0 eth2 "${6:-0}"
  printf 'fin\r\n'
}
comprobar() {  # nombre rc_esperado patrón
  local s rc
  s=$(bash scripts/testing/ipv6_sin_reenvio.sh "$T/all.yml" 2>&1); rc=$?
  [ "$rc" -eq "$2" ] && printf '%s\n' "$s" | grep -qF -- "$3"
  dar $? "$1 (rc=$rc)"
}
dice 1 0 0 0 > "$T/dice"; comprobar "todo a 0" 0 "a 0 en 2 entradas"
dice 1 0 1 1 > "$T/dice"; comprobar "activado, como hasta DAY370" 1 "activado en el defender"
dice 1 0 0 1 > "$T/dice"; comprobar "activado solo en una interfaz" 1 "conf/eth1/forwarding:1"
dice 1 1 0 0 > "$T/dice"; comprobar "apagado, pero vuelve al arrancar" 1 "/etc/sysctl.conf"
dice 1 0 0 0 > "$T/dice"; comprobar "sin anuncios de router" 0 "eth1 eth2 no aceptan"
dice 1 0 0 0 1 > "$T/dice"; comprobar "una interfaz los acepta" 1 "eth2 acepta anuncios"
dice 1 0 0 0 0 1 > "$T/dice"; comprobar "los aceptaría al reiniciar" 1 "eth2 los aceptaría"
dice 0 0 0 0 > "$T/dice"; comprobar "sin el sniffer no hay medida" 3 "el sniffer no está en marcha"
dice 1 0 0 0 | sed '$d' > "$T/dice"; comprobar "una respuesta a medias" 3 "no contesta entero"
printf 'sniffer=1\npersistente=0\nfin\n' > "$T/dice"; comprobar "un defender sin IPv6" 3 "no tiene IPv6"
echo colgar > "$T/dice"; comprobar "un defender que no contesta" 3 "SIN MEDIDA"

dice 1 0 0 0 > "$T/dice"
mkdir -p "$T/repo/scripts/testing" "$T/repo/docs" "$T/repo/sniffer/config"
cp "$R/sniffer/config/sniffer.json" "$T/repo/sniffer/config/"
cp -R "$R/scripts/emecas" "$T/repo/scripts/"
cp "$R/scripts/testing/ipv6_sin_reenvio.sh" "$T/repo/scripts/testing/"
cd "$T/repo" && git init -q . || exit 1
echo 'net.ipv6.conf.all.forwarding=1' > docs/nota.txt; git add -A
comprobar "en la documentación se puede nombrar" 0 "ningún fichero del repo"
echo 'system("sysctl -w net.ipv6.conf.all.forwarding=1");' > a.cpp; git add a.cpp
comprobar "un código que lo activa con sysctl" 1 "a.cpp:1"
echo 'open("/proc/sys/net/ipv6/conf/eth1/forwarding", O_WRONLY);' > a.cpp
comprobar "o por /proc" 1 "a.cpp:1"

echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
