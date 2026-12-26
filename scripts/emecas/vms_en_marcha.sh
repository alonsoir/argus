#!/bin/bash
# [RELOAD-ESTADO-D368] (anfitrión) DEBT-EMECAS-RELOAD-ESTADO-001: tras vagrant reload, todas las VMs en running. `vagrant
# reload` sale con 0 aunque VBoxSVC se haya caído a mitad y se haya llevado por delante las VMs ya arrancadas (DAY356 y
# DAY361): el fallo salía minutos después, en vagrant-provision, como uno de NTP. Aquí para en su sitio, dice qué VMs no
# están y desde cuándo, y cuándo arrancó el VBoxSVC de ahora (si es posterior al reload, se reinició).
# Es una sola lectura por VM: no ve una caída posterior.
# Uso: vms_en_marcha.sh <all.yml> <vm>...   rc 0 solo si todas están en running. Coste lineal en el número de VMs.
# Para el test: VMS_VAGRANT, VMS_VBOXMANAGE, VMS_MAQUINAS (.vagrant/machines), VMS_VBOX_DIR (donde está VBoxSVC.log) y
# VMS_INFORMES (los .ips de macOS).
set -u
LC_ALL=C; export LC_ALL
D=$(cd "$(dirname "$0")" && pwd)
Y=${1:?uso: vms_en_marcha.sh <all.yml> <vm>...}
shift
[ "$#" -ge 1 ] || { echo "❌ vms-en-marcha: sin VMs que comprobar"; exit 1; }
VAGRANT=${VMS_VAGRANT:-vagrant}
VBOXMANAGE=${VMS_VBOXMANAGE:-VBoxManage}
MAQUINAS=${VMS_MAQUINAS:-.vagrant/machines}
INFORMES=${VMS_INFORMES:-$HOME/Library/Logs/DiagnosticReports}
if [ -n "${VMS_VBOX_DIR:-}" ]; then VBOX_DIR=$VMS_VBOX_DIR
elif [ -n "${VBOX_USER_HOME:-}" ]; then VBOX_DIR=$VBOX_USER_HOME
elif [ -d "$HOME/Library/VirtualBox" ]; then VBOX_DIR=$HOME/Library/VirtualBox
else VBOX_DIR=$HOME/.config/VirtualBox
fi
LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "❌ vms-en-marcha: no se puede leer el límite de $Y"; exit 1; }
echo "[RELOAD-ESTADO-D368] límite por llamada ${LIM} s; $# VMs"

# desde cuándo está así, según VirtualBox (UTC); «sin dato» si no contesta: es información, no decide nada
desde() {
  local id t
  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null) || id=""
  [ -n "$id" ] || { echo "sin dato"; return; }
  t=$(perl "$D/con_limite.pl" "$LIM" "$VBOXMANAGE" showvminfo "$id" --machinereadable < /dev/null 2>/dev/null \
      | sed -n 's/^VMStateChangeTime="\([^".]*\).*/\1 UTC/p' | sed -n '1p')
  echo "${t:-sin dato}"
}

malas=0
for vm in "$@"; do
  salida=$(perl "$D/con_limite.pl" "$LIM" "$VAGRANT" status "$vm" --machine-readable < /dev/null 2>/dev/null)
  rc=$?
  estado=$(printf '%s\n' "$salida" | awk -F, -v vm="$vm" '$2 == vm && $3 == "state" && e == "" { e = $4 } END { print e }')
  if [ "$rc" -eq 142 ]; then
    echo "  ❌ $vm: vagrant status no contesta en ${LIM} s (cortado por el límite)"; malas=$((malas + 1))
  elif [ "$rc" -ne 0 ]; then
    echo "  ❌ $vm: vagrant status falló (rc=$rc)"; malas=$((malas + 1))
  elif [ "$estado" != running ]; then
    echo "  ❌ $vm: ${estado:-<sin estado>}, no running (desde $(desde "$vm"))"; malas=$((malas + 1))
  else
    echo "  ✅ $vm: running"
  fi
done

if [ "$malas" -eq 0 ]; then
  echo "✅ vms-en-marcha: $# VMs en running"
  exit 0
fi

abierto=$(sed -n 's/.*Log opened \([0-9T:-]*\).*/\1 UTC/p' "$VBOX_DIR/VBoxSVC.log" 2>/dev/null | sed -n '1p')
echo "  VBoxSVC de ahora, arrancado: ${abierto:-sin dato ($VBOX_DIR/VBoxSVC.log)}; hora actual: $(date -u +%Y-%m-%dT%H:%M:%S) UTC"
n=0; ultimo=""
for f in "$INFORMES"/VBoxSVC-*.ips; do   # el nombre lleva la fecha (hora local): el último en orden es el más reciente
  [ -e "$f" ] || continue
  n=$((n + 1)); ultimo=$f
done
if [ "$n" -gt 0 ]; then echo "  informes de caída de VBoxSVC: $n; el último: $ultimo (la hora del nombre, local)"
else echo "  informes de caída de VBoxSVC en $INFORMES: ninguno"; fi
echo "❌ vms-en-marcha: $malas de $# VMs sin arrancar tras el reload"
exit 1
