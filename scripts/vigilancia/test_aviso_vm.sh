#!/usr/bin/env bash
# scripts/vigilancia/test_aviso_vm.sh — [AVISO-ADMIN-D367] argus-aviso.service de verdad, EN la VM wazuh como root (make
# test-vigilancia-aviso). No manda nada a Discord: si hay un webhook puesto, lo aparta durante la prueba y lo repone.
#   V1 en marcha y sin root                     V2 sin fichero de webhook arranca igual y lo dice (SetCredential)
#   V3 con un fichero que no es un webhook lo dice, y su contenido no está en el journal, el entorno ni los argumentos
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
if [ ! -f "$W.test" ] && [ -f "$W" ]; then mv "$W" "$W.test"; fi
rm -f "$W"
trap fin EXIT
trap 'exit 130' INT TERM

if reinicia && grep -q 'campo=discord-webhook valor=ninguno .*motivo=ausente' <<< "$J" && grep -q '^\[AVISO-ESTADO\] destino=ninguno ' <<< "$J"; then
  pasa "V2 sin webhook arranca y lo dice"
else mal "V2 sin webhook: $J"; fi
P=$(systemctl show -p MainPID --value "$U")
UIDP=$(awk '/^Uid:/ {print $2}' "/proc/$P/status" 2>/dev/null)
if systemctl is-active --quiet "$U" && [ -n "$UIDP" ] && [ "$UIDP" != 0 ]; then pasa "V1 en marcha con uid $UIDP"; else mal "V1 uid '$UIDP'"; fi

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
