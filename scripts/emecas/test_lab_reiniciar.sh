#!/bin/bash
# [RELOAD-VBOXSVC-D372] (anfitrión, raíz del repo, sin VMs) lab_reiniciar.sh con un vagrant y un VBoxManage falsos: apaga
# desde dentro, espera sin showvminfo ni vagrant status/halt/reload, arranca todas y recupera una sola vez.
set -u
[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
D=$(cd "$(dirname "$0")" && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
LIM=10   # el mínimo de all.yml: la VM que no se apaga cuesta 10 s
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }

en_makefile() {  # 0 si el paso vagrant-reload del EMECAS usa lab_reiniciar.sh y ninguna receta usa vagrant reload
  grep -q 'EMECAS_PASO) vagrant-reload -- bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)$' "$1" &&
    ! grep -v '^[[:space:]]*@*#' "$1" | grep -q 'vagrant reload'
}
en_makefile Makefile; dar $? "el EMECAS reinicia con lab_reiniciar.sh"
sed 's#bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml#vagrant reload --no-provision#' Makefile > "$T/mk"
! en_makefile "$T/mk"; dar $? "con vagrant reload, la comprobación cae"

cat > "$T/vagrant" <<'FALSO'
#!/bin/bash
# vagrant falso. Estado: $V/on_<vm> existe = en marcha. $V/terca_<vm>: no se apaga desde dentro. $V/ups_<vm>: cuántos up falla
echo "vagrant $*" >> "$V/ordenes"
case "$1" in
  ssh) [ "$3" = -c ] && case "$4" in *"--on-active="*" systemctl poweroff") ;; *) exit 98 ;; esac
       [ -f "$V/on_$2" ] || exit 1
       [ -f "$V/muda_$2" ] && exit 255
       [ -f "$V/terca_$2" ] || { ( sleep 1; rm -f "$V/on_$2" ) > /dev/null 2>&1 & } ;;
  halt) [ "$2" = --force ] || exit 97; rm -f "$V/on_$3" ;;
  up) [ "$2" = --no-provision ] || exit 96; shift 2
      for vm in "$@"; do
        n=$(cat "$V/ups_$vm" 2>/dev/null || echo 0)
        if [ "$n" -gt 0 ]; then echo $((n - 1)) > "$V/ups_$vm"; else : > "$V/on_$vm"; fi
      done ;;
  *) exit 99 ;;
esac
FALSO
cat > "$T/vboxmanage" <<'FALSO'
#!/bin/bash
echo "VBoxManage $*" >> "$V/ordenes"
[ "$*" = "list runningvms" ] || exit 1
[ -f "$V/vbox_mal" ] && exit 1
for f in "$V"/on_*; do [ -e "$f" ] && printf '"argus-%s" {uuid-%s}\n' "${f##*/on_}" "${f##*/on_}"; done
exit 0
FALSO
chmod +x "$T/vagrant" "$T/vboxmanage"
export V="$T/v" LAB_REINICIAR_VAGRANT="$T/vagrant" LAB_REINICIAR_VBOXMANAGE="$T/vboxmanage" LAB_REINICIAR_MAQUINAS="$T/maquinas"
printf 'argus_lab_llamada_vm_limite_s: %s\n' "$LIM" > "$T/all.yml"
preparar() {
  rm -rf "$V" "$T/maquinas"; mkdir -p "$V"
  for v in a b c; do mkdir -p "$T/maquinas/$v/virtualbox"; printf 'uuid-%s' "$v" > "$T/maquinas/$v/virtualbox/id"; : > "$V/on_$v"; done
}
comprobar() {  # nombre rc_esperado patrón
  local s rc
  s=$(bash "$D/lab_reiniciar.sh" "$T/all.yml" a b c 2>&1); rc=$?
  [ "$rc" -eq "$2" ] && printf '%s\n' "$s" | grep -qF -- "$3"; dar $? "$1 (rc=$rc)"
}
orden() { grep -c -- "$1" "$V/ordenes"; }

preparar; comprobar "tres VMs" 0 "✅ lab-reiniciar: 3 VMs reiniciadas"
[ "$(orden 'showvminfo\|vagrant status\|vagrant halt\|vagrant reload')" = 0 ]; dar $? "sin showvminfo, status, halt ni reload"
[ "$(orden 'vagrant ssh')" = 3 ] && [ "$(orden 'vagrant up')" = 1 ]; dar $? "tres apagados desde dentro y un solo up"
awk '/vagrant ssh b/ { b = NR } /vagrant up/ { u = NR } END { exit !(b && u > b) }' "$V/ordenes"; dar $? "arranca cuando ya se han apagado"
preparar; rm "$V/on_b"; comprobar "una ya apagada" 0 "b: ya estaba apagada"
[ "$(orden 'vagrant ssh b')" = 0 ]; dar $? "a la apagada no se le pide nada"
preparar; : > "$V/terca_b"; comprobar "una que no se apaga" 0 "b: sigue en marcha a los"
[ "$(orden 'vagrant halt --force b')" = 1 ] && [ "$(orden 'vagrant halt')" = 1 ]; dar $? "forzada solo esa"
preparar; : > "$V/muda_b"; comprobar "una que no contesta" 0 "b: no se le ha podido pedir el apagado (rc=255)"
preparar; echo 1 > "$V/ups_a"; echo 1 > "$V/ups_c"; comprobar "dos caídas en el up" 0 "✅ lab-reiniciar: 3 VMs en marcha, con la recuperación"
[ "$(orden 'vagrant up --no-provision a c$')" = 1 ] && [ "$(orden 'vagrant up')" = 2 ]; dar $? "recupera solo las que faltan, una vez"
preparar; echo 5 > "$V/ups_b"; comprobar "no se recupera" 1 "❌ lab-reiniciar: tras la recuperación siguen sin arrancar b"
[ "$(orden 'vagrant up')" = 2 ]; dar $? "un solo intento de recuperación"
preparar; : > "$V/vbox_mal"; comprobar "VBoxManage no contesta: no se da por bueno" 1 "siguen sin arrancar a b c"
bash "$D/lab_reiniciar.sh" "$T/all.yml" > /dev/null 2>&1; [ $? = 1 ]; dar $? "sin VMs"

echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
