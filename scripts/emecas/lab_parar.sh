#!/usr/bin/env bash
# scripts/emecas/lab_parar.sh — [LAB-PARAR-D331] (anfitrión) parada ordenada del laboratorio para cerrar el día y
# empezar al siguiente sin sobresaltos (decisión de Alonso DAY331). Es lo que hace `make halt`:
#   1. si el defender es una de las VMs y está en marcha, `make pipeline-stop` (sniffer ordenado; después ml-detector y
#      firewall); si no para bien, se avisa y se sigue: la VM se apaga igual;
#   2. de una en una, en el orden de los argumentos (el Makefile pasa client, sensores, defender y los nodos de control al
#      revés: etcd y Vault, los últimos), cada VM se apaga desde dentro, sin `vagrant halt`, que tumba VBoxSVC
#      [LAB-APAGAR-D374] (lab_apagar.sh); las apagadas o sin crear, se saltan;
#   3. si una no se apaga en el límite, `vagrant halt --force` de esa VM, con aviso;
#   4. comprobación: ninguna en marcha; si no, o si VBoxManage no contesta, rc 1 diciendo cuál.
# Cada llamada, con scripts/emecas/con_limite.pl y el límite argus_lab_llamada_vm_limite_s de all.yml, leído y
# validado por scripts/emecas/lab_comun.rb (entero [10, 600]; falta o mal -> 60, con aviso).
# Uso, desde el directorio del Vagrantfile: bash scripts/emecas/lab_parar.sh <vm>...
#   (rc 0 todo parado; 1 alguna sin parar o sin límite; 2 sin VMs)
# Para el test: LAB_PARAR_VAGRANT, LAB_PARAR_VBOXMANAGE, LAB_PARAR_MAKE, LAB_PARAR_ALLYML y LAB_PARAR_MAQUINAS.
set -u
LC_ALL=C; export LC_ALL
D=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
VAGRANT=${LAB_PARAR_VAGRANT:-vagrant}
VBOXMANAGE=${LAB_PARAR_VBOXMANAGE:-VBoxManage}
MAKE_ORDEN=${LAB_PARAR_MAKE:-make}
Y=${LAB_PARAR_ALLYML:-$D/../../ansible/inventory/group_vars/all.yml}
MAQUINAS=${LAB_PARAR_MAQUINAS:-.vagrant/machines}
log() { echo "[LAB-PARAR] $*"; }
. "$D/lab_apagar.sh"

[ $# -gt 0 ] || { echo "uso: bash scripts/emecas/lab_parar.sh <vm>..."; exit 2; }
[ -d "$MAQUINAS" ] || { log "❌ no existe $MAQUINAS: se lanza desde el directorio del Vagrantfile"; exit 1; }
LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { log "❌ sin límite de llamada a la VM ($Y)"; exit 1; }
t0=$SECONDS; mal=0
log "orden de parada: $*; límite por llamada ${LIM} s"
case " $* " in
  *" defender "*)
    if en_marcha defender; then
      log "defender en marcha: pipeline-stop"
      con_limite "$MAKE_ORDEN" --no-print-directory pipeline-stop; rc=$?
      [ "$rc" = 0 ] || log "⚠️  AVISO pipeline-stop rc=$rc$([ "$rc" = 142 ] && echo " (venció el límite de ${LIM} s)"); se sigue: la VM se apaga igual"
    else
      log "defender no está en marcha: no hay pipeline que parar"
    fi ;;
esac
for vm in "$@"; do
  en_marcha "$vm"
  if [ $? = 3 ]; then log "$vm: sin crear"; else apagar_vm "$vm"; fi
done
for vm in "$@"; do
  en_marcha "$vm"
  case $? in
    1|3) ;;
    0) log "❌ $vm sigue en marcha"; mal=$((mal + 1)) ;;
    *) log "❌ $vm: no se sabe, VBoxManage no contesta"; mal=$((mal + 1)) ;;
  esac
done
[ "$mal" = 0 ] || { log "❌ $mal de $# VMs sin parar"; exit 1; }
log "✅ laboratorio parado en orden: $# VMs apagadas o sin crear, en $((SECONDS - t0)) s"
