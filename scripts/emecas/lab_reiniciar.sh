#!/bin/bash
# [RELOAD-VBOXSVC-D372] (anfitrión) DEBT-EMECAS-RELOAD-VBOXSVC-001: reinicia las VMs sin tumbar VBoxSVC. Lo que hacía
# `vagrant reload --no-provision`, que mientras una VM se apaga la consulta cada segundo con `VBoxManage showvminfo`: esa
# consulta abre una sesión y, si la VM termina de apagarse en medio, VBoxSVC se cae y se lleva las demás (tres EMECAS:
# DAY356, DAY361 y DAY371; issue #1078 de VirtualBox). Aquí:
#   1. de una en una, cada VM se apaga sola desde dentro, unos segundos después de cerrar el ssh, y se espera mirando
#      `VBoxManage list runningvms`, que no abre sesión (medido DAY372: 5 consultas, 0 sesiones; con showvminfo, 5);
#      si vence el límite, `vagrant halt --force` de esa VM, con aviso;
#   2. `vagrant up --no-provision` de todas;
#   3. red de seguridad (decisión de Alonso DAY371): si tras el up falta alguna, UN solo intento más con las que faltan, y
#      se dice. Si vuelve a faltar alguna, rc 1. El veredicto lo da después vms_en_marcha.sh.
# Cada llamada a una VM o a VBoxManage, con el límite argus_lab_llamada_vm_limite_s; los `vagrant up`, sin él, como el
# reload de antes (arrancan 8 VMs, unos 6 min). Coste lineal en el número de VMs.
# Uso: lab_reiniciar.sh <all.yml> <vm>...   rc 0 solo si todas acaban en marcha.
# FUERA del EMECAS, después `make up`: con --no-provision no corren los aprovisionadores «always» y el Vault dev del
# defender se queda parado (medido DAY372: el pipeline no arranca). En el EMECAS lo levantan los pasos siguientes.
# Para el test: LAB_REINICIAR_VAGRANT, LAB_REINICIAR_VBOXMANAGE y LAB_REINICIAR_MAQUINAS (.vagrant/machines).
set -u
LC_ALL=C; export LC_ALL
D=$(cd "$(dirname "$0")" && pwd)
Y=${1:?uso: lab_reiniciar.sh <all.yml> <vm>...}
shift
[ "$#" -ge 1 ] || { echo "❌ lab-reiniciar: sin VMs que reiniciar"; exit 1; }
VAGRANT=${LAB_REINICIAR_VAGRANT:-vagrant}
VBOXMANAGE=${LAB_REINICIAR_VBOXMANAGE:-VBoxManage}
MAQUINAS=${LAB_REINICIAR_MAQUINAS:-.vagrant/machines}
LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "❌ lab-reiniciar: no se puede leer el límite de $Y"; exit 1; }
log() { echo "[LAB-REINICIAR] $*"; }
con_limite() { perl "$D/con_limite.pl" "$LIM" "$@" < /dev/null; }

# en_marcha VM -> 0 en marcha; 1 apagada; 2 no se sabe (VBoxManage no contesta o la VM no tiene id)
en_marcha() {
  local id lista
  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null)
  [ -n "$id" ] || return 2
  lista=$(con_limite "$VBOXMANAGE" list runningvms 2>/dev/null) || return 2
  case "$lista" in *"{$id}"*) return 0 ;; *) return 1 ;; esac
}

# las que no están en marcha seguro, en FALTAN
buscar_faltan() {
  local vm
  FALTAN=()
  for vm in "$@"; do en_marcha "$vm" || FALTAN+=("$vm"); done
}

log "límite por llamada ${LIM} s; $# VMs: $*"
for vm in "$@"; do
  en_marcha "$vm"; e=$?
  if [ "$e" = 1 ]; then log "$vm: ya estaba apagada"; continue; fi
  t0=$SECONDS
  con_limite "$VAGRANT" ssh "$vm" -c "sudo systemd-run --quiet --on-active=3 systemctl poweroff" > /dev/null 2>&1; rc=$?
  [ "$rc" = 0 ] || log "⚠️  AVISO $vm: no se le ha podido pedir el apagado (rc=$rc)"
  while en_marcha "$vm"; e=$?; [ "$e" != 1 ] && [ "$rc" = 0 ] && [ $((SECONDS - t0)) -lt "$LIM" ]; do sleep 1; done
  if [ "$e" = 1 ]; then log "$vm: apagada en $((SECONDS - t0)) s"; continue; fi
  log "⚠️  AVISO $vm: sigue en marcha a los $((SECONDS - t0)) s: vagrant halt --force"
  con_limite "$VAGRANT" halt --force "$vm" || log "⚠️  AVISO $vm: vagrant halt --force rc=$?"
done

log "vagrant up --no-provision"
"$VAGRANT" up --no-provision "$@" < /dev/null || log "⚠️  AVISO vagrant up rc=$?"
buscar_faltan "$@"
if [ "${#FALTAN[@]}" -gt 0 ]; then
  log "⚠️  RECUPERACIÓN (única): sin arrancar ${FALTAN[*]}; otro vagrant up. Si hay un informe nuevo de VBoxSVC en"
  log "    ~/Library/Logs/DiagnosticReports, guardarlo: esta caída no debería pasar ya"
  "$VAGRANT" up --no-provision "${FALTAN[@]}" < /dev/null || log "⚠️  AVISO vagrant up rc=$?"
  buscar_faltan "$@"
  [ "${#FALTAN[@]}" = 0 ] || { echo "❌ lab-reiniciar: tras la recuperación siguen sin arrancar ${FALTAN[*]}"; exit 1; }
  echo "✅ lab-reiniciar: $# VMs en marcha, con la recuperación"
  exit 0
fi
echo "✅ lab-reiniciar: $# VMs reiniciadas"
