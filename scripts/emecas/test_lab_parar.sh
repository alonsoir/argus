#!/usr/bin/env bash
# scripts/emecas/test_lab_parar.sh — [LAB-PARAR-D331] [LAB-APAGAR-D374] (anfitrión, raíz del repo) prueba lab_parar.sh con
# un vagrant, un VBoxManage y un make falsos (no toca el lab): orden, apagado desde dentro sin `vagrant halt` ni consultas
# que abran sesión, pipeline-stop solo con el defender, VM que no se apaga -> --force, VBoxManage mudo -> rc 1. Alrededor de 1 min.
set -u
LC_ALL=C; export LC_ALL
[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
D=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
ok=0; mal=0
ver() { if [ "$1" = 0 ]; then ok=$((ok + 1)); else mal=$((mal + 1)); echo "FALLO: $2"; fi; }

sin_halt() {  # 0 si ninguna receta del Makefile apaga con vagrant halt y `make halt` usa lab_parar.sh
  ! grep -v '^[[:space:]]*@*#' "$1" | grep -q 'vagrant halt' && grep -A1 '^halt:' "$1" | grep -q 'lab_parar.sh client'
}
sin_halt Makefile; ver $? "0: el Makefile usa vagrant halt"
sed 's#bash scripts/emecas/lab_parar.sh client suricata#vagrant halt client suricata#' Makefile > "$T/mk"
! sin_halt "$T/mk"; ver $? "0: la comprobación del Makefile no caza vagrant halt"

cat > "$T/vagrant" <<'V'
#!/usr/bin/env bash
# on_VM existe = en marcha; terca_VM: no se apaga desde dentro; eterna_VM: ni con --force; muda_VM: el ssh falla
case "$1" in
  ssh) echo "apaga $2" >> "$V/registro"
       [ "$3" = -c ] && [ "$4" = "sudo systemd-run --quiet --on-active=3 systemctl poweroff" ] || exit 98
       [ -e "$V/muda_$2" ] && exit 255
       [ -e "$V/terca_$2" ] || { ( sleep 1; rm -f "$V/on_$2" ) > /dev/null 2>&1 & } ;;
  halt) [ "$2" = --force ] || { echo "HALT $2" >> "$V/registro"; exit 97; }
        echo "force $3" >> "$V/registro"; [ -e "$V/eterna_$3" ] || rm -f "$V/on_$3" ;;
  *) echo "OTRA $*" >> "$V/registro"; exit 99 ;;
esac
V
cat > "$T/vboxmanage" <<'B'
#!/usr/bin/env bash
[ "$*" = "list runningvms" ] || { echo "OTRA VBoxManage $*" >> "$V/registro"; exit 1; }
[ -e "$V/vbox_mal" ] && exit 1
for f in "$V"/on_*; do [ -e "$f" ] && printf '"argus-%s" {uuid-%s}\n' "${f##*/on_}" "${f##*/on_}"; done
exit 0
B
cat > "$T/make" <<'M'
#!/usr/bin/env bash
echo "make $*" >> "$V/registro"; exit "${LP_MAKE_RC:-0}"
M
chmod +x "$T/vagrant" "$T/vboxmanage" "$T/make"
printf 'argus_lab_llamada_vm_limite_s: 10\n' > "$T/all.yml"
export V="$T/v" LAB_PARAR_VAGRANT="$T/vagrant" LAB_PARAR_VBOXMANAGE="$T/vboxmanage" LAB_PARAR_MAKE="$T/make"
export LAB_PARAR_ALLYML="$T/all.yml" LAB_PARAR_MAQUINAS="$T/maquinas"
VMS="client suricata zeek wazuh defender control-3 control-2 control-1"
prepara() {  # VM en marcha...; las demás, creadas y apagadas
  local v; rm -rf "$V" "$T/maquinas"; mkdir -p "$V"; : > "$V/registro"
  for v in $VMS; do mkdir -p "$T/maquinas/$v/virtualbox"; printf 'uuid-%s' "$v" > "$T/maquinas/$v/virtualbox/id"; done
  for v in "$@"; do : > "$V/on_$v"; done
}
corre() { bash "$D/lab_parar.sh" "$@" > "$T/salida" 2>&1; echo $?; }
reg() { tr '\n' '|' < "$V/registro"; }
dice() { grep -qF -- "$1" "$T/salida"; }
TODO="make --no-print-directory pipeline-stop|apaga client|apaga suricata|apaga zeek|apaga wazuh|apaga defender|apaga control-3|apaga control-2|apaga control-1|"

prepara $VMS; rc=$(corre $VMS)
[ "$rc" = 0 ] && dice '✅ laboratorio parado en orden: 8 VMs'; ver $? "1: rc=$rc"
[ "$(reg)" = "$TODO" ]; ver $? "1: orden, o alguna consulta de más: $(reg)"

prepara; rc=$(corre $VMS)
[ "$rc" = 0 ] && [ -z "$(reg)" ] && dice 'no hay pipeline que parar'; ver $? "2: todo apagado: rc=$rc $(reg)"

prepara client; rm -rf "$T/maquinas/wazuh"; rc=$(corre $VMS)
[ "$rc" = 0 ] && [ "$(reg)" = "apaga client|" ] && dice 'wazuh: sin crear'; ver $? "3: solo client: rc=$rc $(reg)"

prepara $VMS; : > "$V/terca_zeek"; rc=$(corre $VMS)
case "$(reg)" in *"apaga zeek|force zeek|apaga wazuh|"*) [ "$rc" = 0 ] && dice 'zeek: sigue en marcha a los' ;; *) false ;; esac
ver $? "4: zeek no se apaga: rc=$rc $(reg)"

prepara $VMS; : > "$V/muda_suricata"; rc=$(corre $VMS)
case "$(reg)" in *"apaga suricata|force suricata|apaga zeek|"*) [ "$rc" = 0 ] && dice 'no se le ha podido pedir el apagado (rc=255)' ;; *) false ;; esac
ver $? "5: suricata no contesta: rc=$rc $(reg)"

prepara $VMS; rc=$(LP_MAKE_RC=3 corre $VMS)
[ "$rc" = 0 ] && dice 'AVISO pipeline-stop rc=3' && [ "$(reg)" = "$TODO" ]; ver $? "6: pipeline-stop falla: rc=$rc $(reg)"

prepara $VMS; : > "$V/muda_wazuh"; : > "$V/eterna_wazuh"; rc=$(corre $VMS)
[ "$rc" = 1 ] && dice '❌ wazuh sigue en marcha' && dice '1 de 8 VMs sin parar'; ver $? "7: wazuh eterna: rc=$rc"

prepara client; : > "$V/vbox_mal"; rc=$(corre client)
[ "$rc" = 1 ] && dice '❌ client: no se sabe'; ver $? "8: VBoxManage mudo: rc=$rc"

prepara client zeek defender; rc=$(corre client zeek)
[ "$rc" = 0 ] && [ "$(reg)" = "apaga client|apaga zeek|" ]; ver $? "9: sin defender en la lista no se toca el pipeline: $(reg)"

prepara client; rc=$(corre)
[ "$rc" = 2 ] && [ -z "$(reg)" ]; ver $? "10: sin VMs: rc=$rc"
rm -rf "$T/maquinas"; rc=$(corre client)
[ "$rc" = 1 ] && dice 'se lanza desde el directorio del Vagrantfile'; ver $? "11: fuera de sitio: rc=$rc"

echo "[TEST-LAB-PARAR] $ok bien, $mal mal"
[ "$mal" = 0 ]
