#!/usr/bin/env bash
# scripts/vigilancia/wazuh_agente_instalar.sh — [VIGILANCIA-D321] ADR-060 8e.4d: el agente de Wazuh, desde el repositorio
# apt firmado de Wazuh y en la versión fija de provisioning/wazuh/VERSION (la misma que el manager). Sustituye a la
# instalación por dpkg de un .deb guardado en el repo (DAY321: su origen no constaba; un hospital exige que todo el
# software de terceros venga de su mantenedor, con su firma).
# Se ejecuta EN cada VM con agente, como root: aprovisionador "wazuh-agent" del Vagrantfile (run: always), con
# AGENT_NAME (nombre con el que se registra; su grupo sale de provisioning/wazuh/argus/grupos.tsv en el manager).
# Uso: wazuh_agente_instalar.sh ORIGEN [NOTA]
#   ORIGEN  de dónde sale el .deb ([CACHE-DESCARGAS-D342] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, ao_deb_obtener de
#           lib_apt_oficial.sh, como en falco_instalar.sh): descarga en el defender (lo baja una vez por corrida a la
#           caché dist/vendor/, que el EMECAS vacía al empezar); en las demás VMs, cache con argus_lab_cache_descargas
#           encendido (all.yml; sin el .deb en la caché, FALLA) y directo apagado (cada VM lo baja del repositorio de
#           Wazuh). Medido DAY342: el EMECAS verde de DAY341 lo bajaba 7 veces, una por VM.
#   NOTA    línea para el log: el valor aplicado de argus_lab_cache_descargas y de dónde sale (la pone el Vagrantfile).
# Lee de provisioning/wazuh/ (nada en el código):
#   VERSION   versión exacta (X.Y.Z-N)
#   SHA256    sha256 del .deb de esa versión: no se instala otro, venga de donde venga
#   MANAGER   IPv4 del manager
#   CLAVE     huella de la clave de firma de Wazuh (lib_apt_oficial.sh)
# Pasos: 1 consigue el .deb de VERSION comprobado con SHA256 (en el defender, siempre: la caché sirve a las demás VMs; en
# las demás, solo si hay que instalar); si ya está esa versión, fijada, apuntando a MANAGER y en marcha, nada más que
# hacer (rc 0); 2 el repositorio oficial con la clave comprobada, solo si hay que bajar el .deb; 3 instala (o
# actualiza/baja) a VERSION desde el .deb y hold; 4 el agente apunta a MANAGER y está en marcha; 5 espera
# a que conecte con el manager (hasta ESPERA_S, 120 s por defecto: medido DAY321, al actualizar el manager los agentes
# tardaron ~80 s en volver). Que no conecte se avisa pero no es fallo: la VM wazuh es autostart: false y puede estar
# parada; el agente se conecta solo cuando el manager vuelve.
# Una actualización conserva client.keys y ossec.conf (el registro sigue siendo el mismo agente).
# [VIGILANCIA-GRUPO-D322] (decisión de Alonso) el agente PIDE su grupo al registrarse: lo busca por AGENT_NAME en
# provisioning/wazuh/argus/grupos.tsv (la única fuente, la misma que lee el manager) y se instala con la variable
# oficial WAZUH_AGENT_GROUP (el postinst del paquete la pone en <enrollment><groups> de ossec.conf). Medido DAY322 en
# EMECAS+++ desde cero: la VM etcd se crea después que la wazuh, el manager asignaba los grupos al aprovisionarse y el
# agente etcd se quedaba en "default" (sin FIM de /etc/argus-pki ni eventos de Falco). Un agente que no está en
# grupos.tsv va a "default". Conectado al manager, su agent.conf tiene que ser el de su grupo; si no, FALLA.
set -u
LC_ALL=C; export LC_ALL
SRC=${VIGILANCIA_SRC:-/vagrant/provisioning/wazuh}
LIB=$(dirname "$0")/lib_apt_oficial.sh
O=/var/ossec
ESPERA_S=${ESPERA_S:-120}
log() { echo "[VIGILANCIA-AGENTE] $*"; }
fallo() { echo "[VIGILANCIA-AGENTE] FALLA: $*"; exit 1; }

[ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
ORIGEN=${1:-}
NOTA=${2:-}
case "$ORIGEN" in
  descarga|cache|directo) ;;
  *) fallo "origen del .deb '$ORIGEN' (descarga en el defender; cache o directo en las demás VMs, según argus_lab_cache_descargas)" ;;
esac
CACHE=${VIGILANCIA_WAZUH_CACHE:-/vagrant/dist/vendor}
NOMBRE=${AGENT_NAME:-}
[[ "$NOMBRE" =~ ^[a-z0-9-]{1,64}$ ]] || fallo "AGENT_NAME '$NOMBRE' ausente o mal formado ([a-z0-9-], de 1 a 64)"
[[ "$ESPERA_S" =~ ^[0-9]+$ ]] && [ "$ESPERA_S" -le 600 ] || fallo "ESPERA_S '$ESPERA_S' fuera de rango [0, 600]"
for f in VERSION SHA256 MANAGER CLAVE; do [ -r "$SRC/$f" ] || fallo "no leo $SRC/$f"; done
V=$(tr -d '[:space:]' < "$SRC/VERSION")
[[ "$V" =~ ^[0-9]+\.[0-9]+\.[0-9]+-[0-9]+$ ]] || fallo "$SRC/VERSION mal formado ('$V'; formato X.Y.Z-N)"
M=$(tr -d '[:space:]' < "$SRC/MANAGER")
[[ "$M" =~ ^([0-9]{1,3}\.){3}[0-9]{1,3}$ ]] || fallo "$SRC/MANAGER mal formado ('$M'; una IPv4)"
GT=$SRC/argus/grupos.tsv
[ -r "$GT" ] || fallo "no leo $GT"
GRUPO=$(awk -F'\t' -v n="$NOMBRE" '!/^#/ && NF == 2 && $1 == n {print $2; exit}' "$GT")
[ -z "$GRUPO" ] || [[ "$GRUPO" =~ ^[a-z0-9-]{1,64}$ ]] || fallo "grupo '$GRUPO' de '$NOMBRE' mal formado en $GT ([a-z0-9-], de 1 a 64)"
# shellcheck source=lib_apt_oficial.sh
. "$LIB" || fallo "no cargo $LIB"
log "agente '$NOMBRE', versión $V ($SRC/VERSION), manager $M ($SRC/MANAGER), grupo ${GRUPO:-default (no está en $GT)}"
log "origen del .deb: $ORIGEN; caché $CACHE"
[ -z "$NOTA" ] || log "$NOTA"

apunta() { grep -q "<address>$M</address>" "$O/etc/ossec.conf" 2>/dev/null; }
en_marcha() { systemctl is-active --quiet wazuh-agent; }
pide_grupo() { [ -z "$GRUPO" ] || grep -q "<groups>$GRUPO</groups>" "$O/etc/ossec.conf" 2>/dev/null; }
tiene_grupo() { [ -z "$GRUPO" ] || grep -qF "Configuración centralizada del grupo $GRUPO" "$O/etc/shared/agent.conf" 2>/dev/null; }

# 2 (solo si hay que bajar el .deb) el repositorio de Wazuh con su clave comprobada y los índices al día.
preparar_repo() {
  repo_oficial wazuh https://packages.wazuh.com/key/GPG-KEY-WAZUH "$SRC/CLAVE" \
    https://packages.wazuh.com/4.x/apt/ "stable main" || { log "FALLA: repositorio de Wazuh"; return 1; }
  actualizar_indices || { log "FALLA: apt-get update"; return 1; }
}
borrar_tmp() { [ -z "$AO_DEB_TMP" ] || rm -rf "$AO_DEB_TMP"; }

# 1 el .deb comprobado y si queda algo que hacer
TENGO=$(dpkg-query -W -f='${Version}' wazuh-agent 2>/dev/null || true)
FIJADO=$(apt-mark showhold wazuh-agent 2>/dev/null)
HECHO=0
if [ "$TENGO" = "$V" ] && [ "$FIJADO" = wazuh-agent ] && apunta && en_marcha; then HECHO=1; fi
AO_DEB_TMP=""
if [ "$ORIGEN" = descarga ] || [ "$HECHO" = 0 ]; then
  ao_deb_obtener "$ORIGEN" wazuh-agent "$V" "$SRC/SHA256" "$CACHE" preparar_repo \
    || { borrar_tmp; fallo "sin .deb de wazuh-agent $V comprobado con $SRC/SHA256 (origen $ORIGEN)"; }
fi
if [ "$HECHO" = 1 ]; then
  borrar_tmp
  log "OK: wazuh-agent $V ya instalado, fijado, apuntando a $M y en marcha; nada que hacer"
  pide_grupo || log "AVISO: registrado antes de [VIGILANCIA-GRUPO-D322], sin pedir el grupo $GRUPO: lo asigna make vigilancia-manager-deploy"
  tiene_grupo || log "AVISO: su agent.conf aún no es el del grupo $GRUPO (¿manager parado o sin asignar? make vigilancia-manager-deploy)"
  exit 0
fi
log "estado: instalado '${TENGO:-ninguno}', hold '${FIJADO:-no}'"

# 3 instalación fijada desde el .deb comprobado (las dependencias, de los índices de Debian que dejó debian-fecha)
# WAZUH_MANAGER/WAZUH_AGENT_NAME/WAZUH_AGENT_GROUP solo los usa una instalación nueva; una actualización conserva
# ossec.conf (vacía, WAZUH_AGENT_GROUP no pide grupo).
WAZUH_MANAGER="$M" WAZUH_AGENT_NAME="$NOMBRE" WAZUH_AGENT_GROUP="$GRUPO" \
  ao_instalar_deb_fijado wazuh-agent "$V" "$AO_DEB" \
  || { borrar_tmp; fallo "instalación de wazuh-agent $V desde $AO_DEB"; }
borrar_tmp
if [ -z "$TENGO" ]; then
  pide_grupo || fallo "instalación nueva sin <groups>$GRUPO</groups> en $O/etc/ossec.conf (WAZUH_AGENT_GROUP no llegó)"
else
  pide_grupo || log "AVISO: actualización de un agente registrado sin pedir el grupo $GRUPO: lo asigna make vigilancia-manager-deploy"
fi

# 4 apunta a MANAGER y en marcha
apunta || fallo "$O/etc/ossec.conf no apunta a $M (¿agente registrado antes con otro manager? revisar <client><server>)"
systemctl daemon-reload
systemctl enable wazuh-agent >/dev/null 2>&1 || fallo "systemctl enable wazuh-agent"
systemctl restart wazuh-agent || fallo "systemctl restart wazuh-agent"
en_marcha || fallo "wazuh-agent no queda en marcha (journalctl -u wazuh-agent)"

# 5 conexión con el manager (aviso, no fallo)
EST=$O/var/run/wazuh-agentd.state
for ((i = 0; i < ESPERA_S; i += 5)); do
  grep -q "^status='connected'" "$EST" 2>/dev/null && break
  sleep 5
done
if grep -q "^status='connected'" "$EST" 2>/dev/null; then
  log "OK: wazuh-agent $V en marcha y conectado a $M"
  # el manager manda el agent.conf del grupo tras conectar (medido DAY321: el reparto tarda unos segundos)
  for ((i = 0; i < ESPERA_S; i += 5)); do tiene_grupo && break; sleep 5; done
  tiene_grupo || fallo "conectado a $M pero su agent.conf no es el del grupo $GRUPO en ${ESPERA_S} s (manager: agent_groups -s -i <id>)"
  [ -z "$GRUPO" ] || log "OK: agent.conf del grupo $GRUPO recibido del manager"
else
  log "AVISO: wazuh-agent $V en marcha pero sin conectar con $M en ${ESPERA_S} s ($(grep '^status=' "$EST" 2>/dev/null || echo "sin $EST")); ¿VM wazuh parada?"
fi
exit 0
