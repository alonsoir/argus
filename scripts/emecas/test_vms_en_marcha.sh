#!/bin/bash
# [RELOAD-ESTADO-D368] (anfitrión, raíz del repo, sin VMs) vms_en_marcha.sh con un vagrant y un VBoxManage falsos: código
# de salida, veredicto de cada VM y qué dice de VBoxSVC; y que en el EMECAS va justo detrás del reload.
set -u
[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
D=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
LIM=10   # el mínimo de all.yml: la VM colgada cuesta 10 s
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }

tras_reload() {  # 0 si el paso que sigue al reload en la receta es vms-en-marcha
  awk '/EMECAS_PASO\) / { if (r) { ok = ($0 ~ /EMECAS_PASO\) vms-en-marcha -- \$\(MAKE\) vms-en-marcha$/); exit }
                          if ($0 ~ /EMECAS_PASO\) vagrant-reload /) r = 1 } END { exit !ok }' "$1"
}
tras_reload Makefile; dar $? "vms-en-marcha es el paso siguiente a vagrant-reload"
grep -v 'EMECAS_PASO) vms-en-marcha' Makefile > "$T/mk"; ! tras_reload "$T/mk"; dar $? "sin ese paso, la comprobación cae"

mkdir -p "$T/maquinas" "$T/vbox" "$T/ips"
cat > "$T/vagrant" <<'FALSO'
#!/bin/bash
# vagrant falso: solo "status <vm> --machine-readable"; hace lo que diga $V_DIR/vm_<vm>
[ "$#" = 3 ] && [ "$1" = status ] && [ "$3" = --machine-readable ] || exit 99
[ -f "$V_DIR/vm_$2" ] || exit 1
e=$(cat "$V_DIR/vm_$2")
[ "$e" = colgar ] && sleep 60
echo "[argus] port-check fix ACTIVO"
echo "1,$2,metadata,provider,virtualbox"
[ -n "$e" ] && echo "1,$2,state,$e"
echo "1,$2,state-human-short,$e"
FALSO
cat > "$T/vboxmanage" <<'FALSO'
#!/bin/bash
[ "$1" = showvminfo ] && [ "$2" = uuid-b ] && [ "$3" = --machinereadable ] || exit 1
printf 'name="argus-b"\nVMState="poweroff"\nVMStateChangeTime="2026-12-14T16:55:29.000000000"\n'
FALSO
chmod +x "$T/vagrant" "$T/vboxmanage"
export V_DIR="$T" VMS_VAGRANT="$T/vagrant" VMS_VBOXMANAGE="$T/vboxmanage" VMS_MAQUINAS="$T/maquinas"
export VMS_VBOX_DIR="$T/vbox" VMS_INFORMES="$T/ips"
printf 'argus_lab_llamada_vm_limite_s: %s\n' "$LIM" > "$T/all.yml"
comprobar() {  # nombre rc_esperado patrón n_ok_esperado vm...
  local nombre=$1 rc_esp=$2 patron=$3 nok=$4; shift 4
  local s rc n
  s=$(bash "$D/vms_en_marcha.sh" "$T/all.yml" "$@" 2>&1); rc=$?
  n=$(printf '%s\n' "$s" | grep -c '^  ✅')
  [ "$rc" -eq "$rc_esp" ] && printf '%s\n' "$s" | grep -qF -- "$patron" && [ "$n" -eq "$nok" ]
  dar $? "$nombre (rc=$rc, $n ✅)"
}
for v in a b c; do echo running > "$T/vm_$v"; done
comprobar "tres VMs en marcha" 0 "✅ vms-en-marcha: 3 VMs en running" 3 a b c
echo poweroff > "$T/vm_b"
comprobar "una apagada" 1 "❌ b: poweroff, no running (desde sin dato)" 2 a b c
comprobar "sin VBoxSVC.log" 1 "arrancado: sin dato" 2 a b c
comprobar "sin informes de caída" 1 "VBoxSVC en $T/ips: ninguno" 2 a b c
mkdir -p "$T/maquinas/b/virtualbox"; printf uuid-b > "$T/maquinas/b/virtualbox/id"
comprobar "dice desde cuándo" 1 "❌ b: poweroff, no running (desde 2026-12-14T16:55:29 UTC)" 2 a b c
echo '00:00:00.000000 main     Log opened 2026-12-14T16:55:30.123456000Z' > "$T/vbox/VBoxSVC.log"
comprobar "dice cuándo arrancó VBoxSVC" 1 "arrancado: 2026-12-14T16:55:30 UTC;" 2 a b c
: > "$T/ips/VBoxSVC-2026-12-14-175509.ips"; : > "$T/ips/VBoxSVC-2026-12-19-105806.ips"; : > "$T/ips/Otro-2026-12-20-000000.ips"
comprobar "nombra el último informe" 1 "VBoxSVC: 2; el último: $T/ips/VBoxSVC-2026-12-19-105806.ips" 2 a b c
for e in aborted saved not_created stopping; do echo "$e" > "$T/vm_b"; comprobar "una en $e" 1 "❌ b: $e, no running" 2 a b c; done
: > "$T/vm_b"; comprobar "una sin estado" 1 "❌ b: <sin estado>, no running" 2 a b c
echo colgar > "$T/vm_b"; comprobar "una que no contesta" 1 "❌ b: vagrant status no contesta en ${LIM} s" 2 a b c
comprobar "una que no existe" 1 "❌ z: vagrant status falló (rc=1)" 1 a z
for v in a b c; do echo poweroff > "$T/vm_$v"; done; comprobar "todas apagadas" 1 "❌ vms-en-marcha: 3 de 3 VMs" 0 a b c
comprobar "sin VMs" 1 "sin VMs que comprobar" 0

echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
