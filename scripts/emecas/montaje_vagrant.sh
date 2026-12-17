#!/bin/bash
# [MONTAJE-VAGRANT-D359] (anfitrión) DEBT-LAB-RUNTIME-STANDARD-001, parte e: /vagrant, igual en todas las VMs (dmode=775,
# fmode=775,exec en el Vagrantfile). Hasta DAY359 el client no lo declaraba: veía los permisos del Mac (644) y lanzar
# /vagrant/*.sh por su ruta daba Permission denied (medido DAY359). En cada VM se lanza montaje_vagrant_vm.sh por su ruta
# y se comprueba que él y su directorio son 775; con el tiempo límite de all.yml en cada llamada.
# Uso: montaje_vagrant.sh <all.yml> <vm>...   rc 0 solo si todas cumplen. Coste lineal en el número de VMs.
# MONTAJE_VAGRANT: el vagrant a usar (por defecto, vagrant; el test pone uno falso).
set -u
D=$(cd "$(dirname "$0")" && pwd)
Y=${1:?uso: montaje_vagrant.sh <all.yml> <vm>...}
shift
[ "$#" -ge 1 ] || { echo "❌ montaje-vagrant: sin VMs que comprobar"; exit 1; }
VAGRANT=${MONTAJE_VAGRANT:-vagrant}
LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "❌ montaje-vagrant: no se puede leer el límite de $Y"; exit 1; }
echo "[MONTAJE-VAGRANT-D359] límite por llamada ${LIM} s; $# VMs"

malas=0
for vm in "$@"; do
  salida=$(perl "$D/con_limite.pl" "$LIM" "$VAGRANT" ssh "$vm" -- /vagrant/scripts/emecas/montaje_vagrant_vm.sh < /dev/null 2>/dev/null)
  rc=$?
  f=$(printf '%s\n' "$salida" | sed -n 's/^fichero=//p' | head -n 1)
  d=$(printf '%s\n' "$salida" | sed -n 's/^dir=//p' | head -n 1)
  if [ "$rc" -eq 142 ]; then
    echo "  ❌ $vm: no contesta en ${LIM} s (cortado por el límite)"; malas=$((malas + 1))
  elif [ "$rc" -eq 126 ]; then
    echo "  ❌ $vm: /vagrant/*.sh no se puede ejecutar (Permission denied): falta mount_options en su synced_folder"; malas=$((malas + 1))
  elif [ "$rc" -ne 0 ]; then
    echo "  ❌ $vm: la consulta falló (rc=$rc)"; malas=$((malas + 1))
  elif [ "$f" != 775 ] || [ "$d" != 775 ]; then
    echo "  ❌ $vm: fichero=${f:-<nada>} dir=${d:-<nada>} (se espera 775 en los dos)"; malas=$((malas + 1))
  else
    echo "  ✅ $vm: /vagrant/*.sh se ejecuta (775)"
  fi
done

if [ "$malas" -eq 0 ]; then
  echo "✅ montaje-vagrant: $# VMs con el mismo montaje"
  exit 0
fi
echo "❌ montaje-vagrant: $malas de $# VMs no cumplen"
exit 1
