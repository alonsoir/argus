#!/usr/bin/env bash
# scripts/vigilancia/argus_aviso_instalar.sh — [AVISO-ADMIN-D367] argus-aviso (las alertas urgentes de Wazuh, a Discord) en
# la VM wazuh. Se ejecuta EN la VM wazuh como root: aprovisionador "argus-aviso" del Vagrantfile (run: always).
# Del repo (nada en el código):
#   scripts/vigilancia/argus_aviso.py            -> /opt/argus/vigilancia/argus_aviso.py
#   provisioning/vigilancia/aviso.json           -> /etc/argus-vigilancia/aviso.json (campos y rangos: argus_aviso.py)
#   provisioning/vigilancia/argus-aviso.service  -> /etc/systemd/system/argus-aviso.service
#   scripts/vigilancia/argus_aviso_webhook.sh    -> /usr/local/sbin/argus-aviso-webhook   (poner | prueba | quitar)
#   provisioning/vigilancia/90-argus-aviso       -> /etc/update-motd.d/90-argus-aviso     (cartel si no hay a quién avisar)
# El webhook no se toca: lo pone make aviso-webhook. Sin él, el servicio funciona y registra resultado=sin_destino.
# Pasos: 1 pone lo que cambie (con copia de lo anterior); 2 reinicia si algo cambió o no está en marcha; 3 exige que lea su
# JSON entero (ningún defecto ni aviso de configuración, salvo el del webhook) y que dé su [AVISO-ESTADO]. Si algo falla,
# restaura lo anterior y rc 1 (todo o nada).
set -u
LC_ALL=C; export LC_ALL
RAIZ=${VIGILANCIA_RAIZ:-/vagrant}
UNIDAD=argus-aviso.service
SCRIPT=/opt/argus/vigilancia/argus_aviso.py
CONF=/etc/argus-vigilancia/aviso.json
UNIT=/etc/systemd/system/$UNIDAD
ORDEN=/usr/local/sbin/argus-aviso-webhook
CARTEL=/etc/update-motd.d/90-argus-aviso
log() { echo "[VIGILANCIA-AVISO] $*"; }
fallo() { echo "[VIGILANCIA-AVISO] FALLA: $*"; exit 1; }

[ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
command -v python3 >/dev/null || fallo "falta python3"
getent group wazuh >/dev/null || fallo "no existe el grupo wazuh (¿wazuh-manager instalado?)"
for f in scripts/vigilancia/argus_aviso.py provisioning/vigilancia/aviso.json provisioning/vigilancia/argus-aviso.service \
         scripts/vigilancia/argus_aviso_webhook.sh provisioning/vigilancia/90-argus-aviso; do
  [ -r "$RAIZ/$f" ] || fallo "no leo $RAIZ/$f"
done

BK=$(mktemp -d /tmp/argus_aviso_bk.XXXXXX)
CAMBIOS=0
declare -a PUESTOS=()
restaurar() {
  local d
  for d in "${PUESTOS[@]}"; do
    if [ -f "$BK$d" ]; then cp -p "$BK$d" "$d"; else rm -f "$d"; fi
    log "restaurado $d"
  done
  systemctl daemon-reload
  if [ -f "$UNIT" ]; then systemctl restart "$UNIDAD"; else systemctl stop "$UNIDAD" 2>/dev/null; fi
}
poner() {  # origen destino modo
  local o=$1 d=$2 m=$3
  if [ -f "$d" ] && cmp -s "$o" "$d"; then return 0; fi
  mkdir -p "$BK$(dirname "$d")"
  install -d -m 0755 -o root -g root "$(dirname "$d")"
  if [ -f "$d" ]; then cp -p "$d" "$BK$d"; fi
  PUESTOS+=("$d")
  install -m "$m" -o root -g root "$o" "$d" || { restaurar; fallo "no se pudo poner $d: restaurado lo anterior"; }
  CAMBIOS=$((CAMBIOS + 1)); log "puesto $d"
}
poner "$RAIZ/scripts/vigilancia/argus_aviso.py" "$SCRIPT" 0755
poner "$RAIZ/provisioning/vigilancia/aviso.json" "$CONF" 0644
poner "$RAIZ/provisioning/vigilancia/argus-aviso.service" "$UNIT" 0644
poner "$RAIZ/scripts/vigilancia/argus_aviso_webhook.sh" "$ORDEN" 0755
poner "$RAIZ/provisioning/vigilancia/90-argus-aviso" "$CARTEL" 0755

if [ "$CAMBIOS" = 0 ] && systemctl is-active --quiet "$UNIDAD"; then
  rm -rf "$BK"; log "OK: sin cambios y en marcha"; sh "$CARTEL"; exit 0
fi
systemctl daemon-reload
systemctl enable "$UNIDAD" >/dev/null 2>&1 || { restaurar; fallo "systemctl enable $UNIDAD: restaurado lo anterior"; }
systemctl reset-failed "$UNIDAD" 2>/dev/null  # varios arranques seguidos: que no salte el límite de systemd
systemctl restart "$UNIDAD" || { restaurar; fallo "systemctl restart $UNIDAD: restaurado lo anterior"; }
INV=$(systemctl show -p InvocationID --value "$UNIDAD")
SALIDA=""
for _ in $(seq 1 20); do  # lo escrito por ESTE arranque
  SALIDA=$(journalctl "_SYSTEMD_INVOCATION_ID=$INV" -o cat 2>/dev/null)
  grep -q '^\[AVISO-ESTADO\]' <<< "$SALIDA" && break
  sleep 1
done
MALAS=$(grep -E '^\[(CONFIG-DEFAULT|CONFIG-AVISO|AVISO-ERROR)\]' <<< "$SALIDA" | grep -v 'campo=discord-webhook ')
if ! grep -q '^\[AVISO-ESTADO\]' <<< "$SALIDA" || [ -n "$MALAS" ] || ! systemctl is-active --quiet "$UNIDAD"; then
  echo "$SALIDA"
  restaurar
  fallo "$UNIDAD no arranca limpio (arriba, su salida): restaurado lo anterior"
fi
rm -rf "$BK"
log "OK: $UNIDAD en marcha ($CAMBIOS cambios); $(grep '^\[AVISO-ESTADO\]' <<< "$SALIDA" | tail -n 1)"
sh "$CARTEL"  # [AVISO-DESTINO-D373] lo último que se lee al instalar
exit 0
