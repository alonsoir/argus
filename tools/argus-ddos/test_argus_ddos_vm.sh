#!/usr/bin/env bash
# tools/argus-ddos/test_argus_ddos_vm.sh — [ARGUS-DDOS-D372] (defender, root) la orden instalada: es la del repo, lee la
# configuración desplegada sin avisos, sin terminal no decide y sin root no hace nada. No cambia lo aceptado.
set -u
LC_ALL=C.UTF-8; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
O=/usr/local/sbin/argus-ddos
N=$(python3 -I -c 'import json; print(json.load(open("/etc/ml-defender/sniffer/sniffer.json"))["kernel_space"]["ddos_victim_niveles_ruta"])') || exit 1
huella() { sha256sum "$N" /var/lib/argus/ddos/decisiones.jsonl 2>/dev/null; }
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }
antes=$(huella)
cmp -s "$O" "$RAIZ/tools/argus-ddos/argus_ddos.py" && [ "$(stat -c '%U %a' "$O")" = "root 755" ]; dar $? "la orden instalada es la del repo, de root"
cmp -s /etc/argus-ddos/config.json "$RAIZ/provisioning/argus-ddos/config.json"; dar $? "su configuración, también"
s=$("$O" estado --json) && python3 -I -c 'import json, sys; d = json.loads(sys.argv[1]); print(d["notas"]); sys.exit(bool(d["notas"]))' "$s"
dar $? "estado --json, sin avisos de configuración"
printf 'ACEPTAR\n192.168.100.1\n' | "$O" revisar 192.168.100.1 > /dev/null 2>&1; [ $? = 2 ]; dar $? "sin terminal no se decide (revisar)"
printf '192.168.100.1\n' | "$O" retirar 192.168.100.1 > /dev/null 2>&1; [ $? = 2 ]; dar $? "sin terminal no se decide (retirar)"
sudo -u nobody "$O" estado > /dev/null 2>&1; [ $? = 3 ]; dar $? "sin root, nada"
for u in service timer; do cmp -s "/etc/systemd/system/argus-ddos-avisar.$u" "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.$u" || break; done \
  && cmp -s /etc/systemd/system/argus-ddos-avisar.timer "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.timer" \
  && systemctl is-active --quiet argus-ddos-avisar.timer; dar $? "el temporizador de los avisos está en marcha"
timeout 60 systemctl start argus-ddos-avisar.service; dar $? "una pasada de los avisos, con la unidad de verdad"
[ "$(huella)" = "$antes" ]; dar $? "no ha cambiado ni lo aceptado ni el registro"
echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
