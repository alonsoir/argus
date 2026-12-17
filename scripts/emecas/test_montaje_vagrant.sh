#!/bin/bash
# [MONTAJE-VAGRANT-D359] (Mac, raíz del repo, sin VMs) dos cosas:
#   1. el Vagrantfile declara /vagrant igual en todas sus VMs, y la comprobación cae si a una le falta o lo cambia;
#   2. montaje_vagrant.sh con un vagrant falso: código de salida y veredicto de cada VM.
set -u
[ -f Makefile ] && [ -f Vagrantfile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
D=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
LIM=10   # el mínimo de all.yml: la VM colgada cuesta 10 s
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }

# 0 si cada bloque config.vm.define tiene una vez el synced_folder de /vagrant con sus mount_options; dice los que no
vf_igual() {
  awk '
    function cierra() { if (vm != "" && !(m == 1 && o == 1)) { print "VM sin el montaje común: " vm; mal = 1 } }
    /^[[:space:]]*#/ { next }
    /config\.vm\.define / { cierra(); vm = $2; m = 0; o = 0; n++; next }
    /\.vm\.synced_folder "\.", "\/vagrant", type: "virtualbox",[[:space:]]*$/ { m++; sigue = NR + 1; next }
    NR == sigue && /^[[:space:]]*mount_options: \["dmode=775,fmode=775,exec"\][[:space:]]*$/ { o++ }
    END { cierra(); if (n == 0) { print "sin VMs"; mal = 1 }; exit mal }' "$1"
}
vf_igual Vagrantfile; dar $? "el Vagrantfile monta /vagrant igual en todas las VMs"
awk '/client\.vm\.synced_folder/ { getline; next } { print }' Vagrantfile > "$T/vf_sin"
s=$(vf_igual "$T/vf_sin"); rc=$?
[ "$rc" = 1 ] && [ "$s" = 'VM sin el montaje común: "client",' ]; dar $? "sin el del client (como hasta DAY359), cae y lo nombra"
sed 's/fmode=775/fmode=644/' Vagrantfile > "$T/vf_644"; ! vf_igual "$T/vf_644" > /dev/null; dar $? "con fmode=644, cae"
sed 's/,exec"\]/"]/' Vagrantfile > "$T/vf_noexec"; ! vf_igual "$T/vf_noexec" > /dev/null; dar $? "sin exec, cae"
: > "$T/vf_vacio"; ! vf_igual "$T/vf_vacio" > /dev/null; dar $? "sin VMs, cae"
grep -q -E '^[[:space:]]+@\$\(EMECAS_PASO\) montaje-vagrant -- \$\(MAKE\) montaje-vagrant$' Makefile; dar $? "montaje-vagrant está en el EMECAS"

cat > "$T/vagrant" <<'FALSO'
#!/bin/bash
# vagrant falso: "ssh <vm> -- <ruta>"; hace lo que diga $MV_DIR/vm_<vm>. Si la ruta no es la del script sola, rc 99
[ "$#" = 4 ] && [ "$4" = /vagrant/scripts/emecas/montaje_vagrant_vm.sh ] || exit 99
r="$MV_DIR/vm_$2"
[ -f "$r" ] || exit 1
case "$(cat "$r")" in
  colgar) sleep 60 ;;
  denegado) echo "bash: line 1: $4: Permission denied" >&2; exit 126 ;;
  *) cat "$r" ;;
esac
FALSO
chmod +x "$T/vagrant"
export MV_DIR="$T" MONTAJE_VAGRANT="$T/vagrant"
printf 'argus_lab_llamada_vm_limite_s: %s\n' "$LIM" > "$T/all.yml"
pon() { printf 'fichero=%s\ndir=%s\n' "$2" "$3" > "$T/vm_$1"; }
comprobar() {  # nombre rc_esperado patrón n_ok_esperado vm...
  local nombre=$1 rc_esp=$2 patron=$3 nok=$4; shift 4
  local s rc n
  s=$(bash "$D/montaje_vagrant.sh" "$T/all.yml" "$@" 2>&1); rc=$?
  n=$(printf '%s\n' "$s" | grep -c '^  ✅')
  [ "$rc" -eq "$rc_esp" ] && printf '%s\n' "$s" | grep -qF -- "$patron" && [ "$n" -eq "$nok" ]
  dar $? "$nombre (rc=$rc, $n ✅)"
}
pon a 775 775; pon b 775 775; pon c 775 775
comprobar "tres VMs bien" 0 "✅ montaje-vagrant: 3 VMs" 3 a b c
echo denegado > "$T/vm_b"; comprobar "una con Permission denied" 1 "❌ b: /vagrant/*.sh no se puede ejecutar" 2 a b c
pon b 755 775; comprobar "una que ejecuta, pero con los permisos del Mac" 1 "❌ b: fichero=755 dir=775" 2 a b c
pon b 775 755; comprobar "una con el directorio en 755" 1 "❌ b: fichero=775 dir=755" 2 a b c
: > "$T/vm_b"; comprobar "una que no dice nada" 1 "❌ b: fichero=<nada>" 2 a b c
echo colgar > "$T/vm_b"; comprobar "una que no contesta" 1 "❌ b: no contesta en ${LIM} s" 2 a b c
comprobar "una que no existe" 1 "❌ z: la consulta falló" 1 a z
comprobar "sin VMs" 1 "sin VMs que comprobar" 0

# el script de dentro, de verdad, con sus permisos puestos a mano
mkdir "$T/d"; cp "$D/montaje_vagrant_vm.sh" "$T/d/"
chmod 644 "$T/d/montaje_vagrant_vm.sh"; "$T/d/montaje_vagrant_vm.sh" > /dev/null 2>&1; [ $? = 126 ]; dar $? "en 644, lanzado por su ruta, rc 126"

echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
