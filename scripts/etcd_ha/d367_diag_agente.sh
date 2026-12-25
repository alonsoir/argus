#!/usr/bin/env bash
# d367_diag_agente.sh — [DEPLOY-DEFENDER-D367] por qué no llegó la 100562 del defender. EN el defender, como root.
# Lee el agent.conf recibido, ossec.log y el journal; después provoca UN despliegue sin JSON (rechazado, nivel 8, no toca nada).
set -u
LC_ALL=C; export LC_ALL
O=${OSSEC:-/var/ossec}
echo "AHORA $(date '+%F %T %Z')"
echo "== agent.conf recibido del manager"
stat -c '%y %n' "$O/etc/shared/agent.conf"
echo "filtros argus-aplicar-config: $(grep -c 'argus-aplicar-config\$' "$O/etc/shared/agent.conf")"
echo "== ossec.log de hoy: conexion y recarga del agente"
grep "^$(date '+%Y/%m/%d')" "$O/logs/ossec.log" | grep -iE 'reload|shared|unable to connect|connected to the server|server unavailable|journald' | tail -n 25
echo "== lineas de argus-aplicar-config en el journal, de hoy"
journalctl -t argus-aplicar-config --since today -o short-iso --no-pager | cut -c1-170
echo "== una orden nueva"
runuser -u argus-deploy -- sudo -n /usr/local/sbin/argus-aplicar-config sniffer < /dev/null; echo "rc $? a las $(date '+%T')"
