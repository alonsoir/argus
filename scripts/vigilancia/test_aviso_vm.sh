#!/usr/bin/env bash
# scripts/vigilancia/test_aviso_vm.sh — [AVISO-ADMIN-D367] argus-aviso.service de verdad, EN la VM wazuh como root (make
# test-vigilancia-aviso). No manda nada a Discord: si hay un webhook puesto, lo aparta durante la prueba y lo repone.
#   V1 en marcha y sin root                     V2 sin fichero de webhook arranca igual y lo dice (SetCredential)
#   V3 con un fichero que no es un webhook lo dice, y su contenido no está en el journal, el entorno ni los argumentos
#   V6 sin webhook: el cartel de entrada lo dice, la alerta 100581 está en alerts.json y argus-aviso-webhook es la del repo
#   V4 lee alerts.json: mismo inodo y su posición llega al tamaño medido     V5 tras un reinicio sigue por donde iba
set -u
LC_ALL=C; export LC_ALL
U=argus-aviso.service
W=/etc/argus-vigilancia/discord.webhook
E=/var/lib/argus-aviso/estado.json
A=/var/ossec/logs/alerts/alerts.json
MARCA="no-es-un-webhook-$RANDOM$RANDOM"
FALLOS=0
pasa() { echo "PASA  $*"; }
mal() { echo "FALLA $*"; FALLOS=$((FALLOS + 1)); }
[ "$(id -u)" = 0 ] || { echo "FALLA hay que ejecutarlo como root"; exit 1; }
fin() {
  rm -f "$W"
  if [ -f "$W.test" ]; then mv -f "$W.test" "$W"; fi
  systemctl reset-failed "$U" 2>/dev/null; systemctl restart "$U"
}
reinicia() {  # deja en J lo escrito por el arranque nuevo
  systemctl reset-failed "$U" 2>/dev/null  # varios arranques seguidos: que no salte el límite de systemd
  systemctl restart "$U"
  local inv; inv=$(systemctl show -p InvocationID --value "$U"); J=""
  for _ in $(seq 1 15); do
    J=$(journalctl "_SYSTEMD_INVOCATION_ID=$inv" -o cat 2>/dev/null)
    grep -q '^\[AVISO-ESTADO\]' <<< "$J" && return 0
    sleep 1
  done
  return 1
}
estado() { python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["lectura"].get(sys.argv[2], ""))' "$E" "$1" 2>/dev/null; }

# un corte anterior pudo dejar el webhook apartado: ese es el bueno
# [AVISO-DESTINO-D373] parado a la fuerza antes de apartarlo: si no, mandaría a Discord que lo han borrado
systemctl kill -s KILL "$U"
if [ ! -f "$W.test" ] && [ -f "$W" ]; then mv "$W" "$W.test"; fi
rm -f "$W"
RAIZ=${VIGILANCIA_RAIZ:-/vagrant}
MARCA_T=$(stat -c %s "$A"); MARCA_I=$(stat -c %i "$A")
python3 -I - "$E" <<'PY'
# que vuelva a decirlo en esta corrida, aunque lo haya dicho hace menos de 24 h
import json, os, sys
try:
    e = json.load(open(sys.argv[1]))
except (OSError, ValueError):
    sys.exit(0)
e.pop("destino", None)
st = os.stat(sys.argv[1])
with open(sys.argv[1] + ".t", "w") as f:
    json.dump(e, f)
os.chown(sys.argv[1] + ".t", st.st_uid, st.st_gid)
os.chmod(sys.argv[1] + ".t", st.st_mode & 0o777)
os.replace(sys.argv[1] + ".t", sys.argv[1])
PY
trap fin EXIT
trap 'exit 130' INT TERM

if reinicia && grep -q 'campo=discord-webhook valor=ninguno .*motivo=ausente' <<< "$J" && grep -q '^\[AVISO-ESTADO\] destino=ninguno ' <<< "$J"; then
  pasa "V2 sin webhook arranca y lo dice"
else mal "V2 sin webhook: $J"; fi
P=$(systemctl show -p MainPID --value "$U")
UIDP=$(awk '/^Uid:/ {print $2}' "/proc/$P/status" 2>/dev/null)
if systemctl is-active --quiet "$U" && [ -n "$UIDP" ] && [ "$UIDP" != 0 ]; then pasa "V1 en marcha con uid $UIDP"; else mal "V1 uid '$UIDP'"; fi

C=$(run-parts /etc/update-motd.d 2>/dev/null)
if grep -q 'NO LE LLEGAN A NADIE' <<< "$C" && grep -q 'no hay webhook de Discord' <<< "$C"; then pasa "V6 el cartel de entrada lo dice"
else mal "V6 el cartel: $C"; fi
if cmp -s "$RAIZ/scripts/vigilancia/argus_aviso_webhook.sh" /usr/local/sbin/argus-aviso-webhook && [ "$(stat -c '%U %a' /usr/local/sbin/argus-aviso-webhook)" = "root 755" ]; then
  pasa "V6 argus-aviso-webhook es la del repo, de root"
else mal "V6 /usr/local/sbin/argus-aviso-webhook no es la del repo"; fi
L=""
for _ in $(seq 1 30); do
  [ "$(stat -c %i "$A")" = "$MARCA_I" ] || MARCA_T=0  # medianoche: alerts.json es otro
  L=$(tail -c +$((MARCA_T + 1)) "$A" | grep -m 1 '"id":"100581"') && break
  sleep 1
done
if [ -n "$L" ]; then pasa "V6 la alerta 100581 está en el manager"; else mal "V6 la alerta 100581 no llega a alerts.json en 30 s"; fi

printf '%s\n' "$MARCA" > "$W"; chmod 0600 "$W"
reinicia; P=$(systemctl show -p MainPID --value "$U")
if grep -q 'campo=discord-webhook valor=ninguno .*motivo=formato' <<< "$J"; then pasa "V3 un webhook mal formado se dice"; else mal "V3 mal formado: $J"; fi
if [ -r "/proc/$P/environ" ] && ! grep -qF "$MARCA" <<< "$J" && ! tr '\0' '\n' < "/proc/$P/environ" | grep -qF "$MARCA" \
   && ! tr '\0' ' ' < "/proc/$P/cmdline" | grep -qF "$MARCA" && ! systemctl show "$U" | grep -qF "$MARCA"; then
  pasa "V3 el contenido no está en el journal, el entorno, los argumentos ni systemctl show"
else mal "V3 el contenido del fichero se ve fuera"; fi
rm -f "$W"

T=$(stat -c %s "$A"); I=$(stat -c %i "$A"); X=""
for _ in $(seq 1 15); do X=$(estado posicion); [[ "$X" =~ ^[0-9]+$ ]] && [ "$X" -ge "$T" ] && break; sleep 1; done
if [ "$(estado inodo)" = "$I" ] && [[ "$X" =~ ^[0-9]+$ ]] && [ "$X" -ge "$T" ]; then pasa "V4 alerts.json leído hasta el byte $X (medido $T)"
else mal "V4 inodo $(estado inodo) (alerts.json $I), posición '$X' (medido $T)"; fi

ANTES=$X; reinicia; X=$(estado posicion)
if ! grep -q 'resultado=inicio' <<< "$J" && ! grep -q '^\[AVISO-ERROR\]' <<< "$J" && [[ "$X" =~ ^[0-9]+$ ]] && [ "$X" -ge "${ANTES:-0}" ]; then
  pasa "V5 tras el reinicio sigue por donde iba ($ANTES -> $X)"
else mal "V5 posición $ANTES -> '$X': $J"; fi
[ "$FALLOS" = 0 ] && echo "PASA test_aviso_vm" || { echo "NO PASA: $FALLOS fallo(s)"; exit 1; }
