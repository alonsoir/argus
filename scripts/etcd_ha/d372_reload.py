#!/usr/bin/env python3
# d372_reload.py - DAY372 (RELOAD-VBOXSVC-D372). En la raiz del repo, sobre main (99818c9e9):
#   python3 scripts/etcd_ha/d372_reload.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            '991b6b6085e13738a1d69d4be5ca8106749cae1830f82e4fa3cb08c3a9b95b30',
            '427abae8cdc822ee74e8cf2a44f9756aa518c0c74a6dfc3eaf2454f20cc6a779', [
            (1415, 1417, [
                '\t@# [RELOAD-VBOXSVC-D372] no con `vagrant` + `reload`: consultaba a cada VM mientras se apagaba y tumbaba VBoxSVC\n',
                '\t@$(EMECAS_PASO) vagrant-reload -- bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)\n',
                '\t@# [RELOAD-ESTADO-D368] el veredicto, aparte: todas las VMs en running (DAY356 y DAY361)\n',
            ]),
            (1456, 1456, [
                '\t@$(EMECAS_PASO) test-lab-reiniciar -- $(MAKE) test-lab-reiniciar\n',
            ]),
            (1575, 1575, [
                '# [RELOAD-VBOXSVC-D372] (Mac o Linux, sin VMs) DEBT-EMECAS-RELOAD-VBOXSVC-001: lab_reiniciar.sh, el paso vagrant-reload del\n',
                '# EMECAS, con un vagrant y un VBoxManage falsos. Alrededor de 1 min (dos casos esperan el l\xedmite).\n',
                '.PHONY: test-lab-reiniciar\n',
                'test-lab-reiniciar:\n',
                '\t@bash scripts/emecas/test_lab_reiniciar.sh\n',
                '\n',
            ]),
        ]),
        'scripts/emecas/lab_reiniciar.sh': (
            None,
            '8730571448e83d0e1b343fc362d2d1d211ae438c5bf0b30cd9d188f93c31f3a1', [
            (0, 0, [
                '#!/bin/bash\n',
                '# [RELOAD-VBOXSVC-D372] (anfitri\xf3n) DEBT-EMECAS-RELOAD-VBOXSVC-001: reinicia las VMs sin tumbar VBoxSVC. Lo que hac\xeda\n',
                '# `vagrant reload --no-provision`, que mientras una VM se apaga la consulta cada segundo con `VBoxManage showvminfo`: esa\n',
                '# consulta abre una sesi\xf3n y, si la VM termina de apagarse en medio, VBoxSVC se cae y se lleva las dem\xe1s (tres EMECAS:\n',
                '# DAY356, DAY361 y DAY371; issue #1078 de VirtualBox). Aqu\xed:\n',
                '#   1. de una en una, cada VM se apaga sola desde dentro, unos segundos despu\xe9s de cerrar el ssh, y se espera mirando\n',
                '#      `VBoxManage list runningvms`, que no abre sesi\xf3n (medido DAY372: 5 consultas, 0 sesiones; con showvminfo, 5);\n',
                '#      si vence el l\xedmite, `vagrant halt --force` de esa VM, con aviso;\n',
                '#   2. `vagrant up --no-provision` de todas;\n',
                '#   3. red de seguridad (decisi\xf3n de Alonso DAY371): si tras el up falta alguna, UN solo intento m\xe1s con las que faltan, y\n',
                '#      se dice. Si vuelve a faltar alguna, rc 1. El veredicto lo da despu\xe9s vms_en_marcha.sh.\n',
                '# Cada llamada a una VM o a VBoxManage, con el l\xedmite argus_lab_llamada_vm_limite_s; los `vagrant up`, sin \xe9l, como el\n',
                '# reload de antes (arrancan 8 VMs, unos 6 min). Coste lineal en el n\xfamero de VMs.\n',
                '# Uso: lab_reiniciar.sh <all.yml> <vm>...   rc 0 solo si todas acaban en marcha.\n',
                '# Para el test: LAB_REINICIAR_VAGRANT, LAB_REINICIAR_VBOXMANAGE y LAB_REINICIAR_MAQUINAS (.vagrant/machines).\n',
                'set -u\n',
                'LC_ALL=C; export LC_ALL\n',
                'D=$(cd "$(dirname "$0")" && pwd)\n',
                'Y=${1:?uso: lab_reiniciar.sh <all.yml> <vm>...}\n',
                'shift\n',
                '[ "$#" -ge 1 ] || { echo "\u274c lab-reiniciar: sin VMs que reiniciar"; exit 1; }\n',
                'VAGRANT=${LAB_REINICIAR_VAGRANT:-vagrant}\n',
                'VBOXMANAGE=${LAB_REINICIAR_VBOXMANAGE:-VBoxManage}\n',
                'MAQUINAS=${LAB_REINICIAR_MAQUINAS:-.vagrant/machines}\n',
                'LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "\u274c lab-reiniciar: no se puede leer el l\xedmite de $Y"; exit 1; }\n',
                'log() { echo "[LAB-REINICIAR] $*"; }\n',
                'con_limite() { perl "$D/con_limite.pl" "$LIM" "$@" < /dev/null; }\n',
                '\n',
                '# en_marcha VM -> 0 en marcha; 1 apagada; 2 no se sabe (VBoxManage no contesta o la VM no tiene id)\n',
                'en_marcha() {\n',
                '  local id lista\n',
                '  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null)\n',
                '  [ -n "$id" ] || return 2\n',
                '  lista=$(con_limite "$VBOXMANAGE" list runningvms 2>/dev/null) || return 2\n',
                '  case "$lista" in *"{$id}"*) return 0 ;; *) return 1 ;; esac\n',
                '}\n',
                '\n',
                '# las que no est\xe1n en marcha seguro, en FALTAN\n',
                'buscar_faltan() {\n',
                '  local vm\n',
                '  FALTAN=()\n',
                '  for vm in "$@"; do en_marcha "$vm" || FALTAN+=("$vm"); done\n',
                '}\n',
                '\n',
                'log "l\xedmite por llamada ${LIM} s; $# VMs: $*"\n',
                'for vm in "$@"; do\n',
                '  en_marcha "$vm"; e=$?\n',
                '  if [ "$e" = 1 ]; then log "$vm: ya estaba apagada"; continue; fi\n',
                '  t0=$SECONDS\n',
                '  con_limite "$VAGRANT" ssh "$vm" -c "sudo systemd-run --quiet --on-active=3 systemctl poweroff" > /dev/null 2>&1; rc=$?\n',
                '  [ "$rc" = 0 ] || log "\u26a0\ufe0f  AVISO $vm: no se le ha podido pedir el apagado (rc=$rc)"\n',
                '  while en_marcha "$vm"; e=$?; [ "$e" != 1 ] && [ "$rc" = 0 ] && [ $((SECONDS - t0)) -lt "$LIM" ]; do sleep 1; done\n',
                '  if [ "$e" = 1 ]; then log "$vm: apagada en $((SECONDS - t0)) s"; continue; fi\n',
                '  log "\u26a0\ufe0f  AVISO $vm: sigue en marcha a los $((SECONDS - t0)) s: vagrant halt --force"\n',
                '  con_limite "$VAGRANT" halt --force "$vm" || log "\u26a0\ufe0f  AVISO $vm: vagrant halt --force rc=$?"\n',
                'done\n',
                '\n',
                'log "vagrant up --no-provision"\n',
                '"$VAGRANT" up --no-provision "$@" < /dev/null || log "\u26a0\ufe0f  AVISO vagrant up rc=$?"\n',
                'buscar_faltan "$@"\n',
                'if [ "${#FALTAN[@]}" -gt 0 ]; then\n',
                '  log "\u26a0\ufe0f  RECUPERACI\xd3N (\xfanica): sin arrancar ${FALTAN[*]}; otro vagrant up. Si hay un informe nuevo de VBoxSVC en"\n',
                '  log "    ~/Library/Logs/DiagnosticReports, guardarlo: esta ca\xedda no deber\xeda pasar ya"\n',
                '  "$VAGRANT" up --no-provision "${FALTAN[@]}" < /dev/null || log "\u26a0\ufe0f  AVISO vagrant up rc=$?"\n',
                '  buscar_faltan "$@"\n',
                '  [ "${#FALTAN[@]}" = 0 ] || { echo "\u274c lab-reiniciar: tras la recuperaci\xf3n siguen sin arrancar ${FALTAN[*]}"; exit 1; }\n',
                '  echo "\u2705 lab-reiniciar: $# VMs en marcha, con la recuperaci\xf3n"\n',
                '  exit 0\n',
                'fi\n',
                'echo "\u2705 lab-reiniciar: $# VMs reiniciadas"\n',
            ]),
        ]),
        'scripts/emecas/test_lab_reiniciar.sh': (
            None,
            '34e975bfa3af68d9c2d56656c4ecc93b87cff2bbe1023b7c3cda72c6b2c9606d', [
            (0, 0, [
                '#!/bin/bash\n',
                '# [RELOAD-VBOXSVC-D372] (anfitri\xf3n, ra\xedz del repo, sin VMs) lab_reiniciar.sh con un vagrant y un VBoxManage falsos: apaga\n',
                '# desde dentro, espera sin showvminfo ni vagrant status/halt/reload, arranca todas y recupera una sola vez.\n',
                'set -u\n',
                '[ -f Makefile ] || { echo "\u274c ejecutar desde la ra\xedz del repo"; exit 1; }\n',
                'D=$(cd "$(dirname "$0")" && pwd)\n',
                'T=$(mktemp -d)\n',
                'trap \'rm -rf "$T"\' EXIT\n',
                'LIM=10   # el m\xednimo de all.yml: la VM que no se apaga cuesta 10 s\n',
                'casos=0; fallos=0\n',
                'dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "\u2705 $2"; else echo "\u274c $2"; fallos=$((fallos + 1)); fi; }\n',
                '\n',
                'en_makefile() {  # 0 si el paso vagrant-reload del EMECAS usa lab_reiniciar.sh y ninguna receta usa vagrant reload\n',
                '  grep -q \'EMECAS_PASO) vagrant-reload -- bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)$\' "$1" &&\n',
                '    ! grep -v \'^[[:space:]]*@*#\' "$1" | grep -q \'vagrant reload\'\n',
                '}\n',
                'en_makefile Makefile; dar $? "el EMECAS reinicia con lab_reiniciar.sh"\n',
                'sed \'s#bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml#vagrant reload --no-provision#\' Makefile > "$T/mk"\n',
                '! en_makefile "$T/mk"; dar $? "con vagrant reload, la comprobaci\xf3n cae"\n',
                '\n',
                'cat > "$T/vagrant" <<\'FALSO\'\n',
                '#!/bin/bash\n',
                '# vagrant falso. Estado: $V/on_<vm> existe = en marcha. $V/terca_<vm>: no se apaga desde dentro. $V/ups_<vm>: cu\xe1ntos up falla\n',
                'echo "vagrant $*" >> "$V/ordenes"\n',
                'case "$1" in\n',
                '  ssh) [ "$3" = -c ] && case "$4" in *"--on-active="*" systemctl poweroff") ;; *) exit 98 ;; esac\n',
                '       [ -f "$V/on_$2" ] || exit 1\n',
                '       [ -f "$V/muda_$2" ] && exit 255\n',
                '       [ -f "$V/terca_$2" ] || { ( sleep 1; rm -f "$V/on_$2" ) > /dev/null 2>&1 & } ;;\n',
                '  halt) [ "$2" = --force ] || exit 97; rm -f "$V/on_$3" ;;\n',
                '  up) [ "$2" = --no-provision ] || exit 96; shift 2\n',
                '      for vm in "$@"; do\n',
                '        n=$(cat "$V/ups_$vm" 2>/dev/null || echo 0)\n',
                '        if [ "$n" -gt 0 ]; then echo $((n - 1)) > "$V/ups_$vm"; else : > "$V/on_$vm"; fi\n',
                '      done ;;\n',
                '  *) exit 99 ;;\n',
                'esac\n',
                'FALSO\n',
                'cat > "$T/vboxmanage" <<\'FALSO\'\n',
                '#!/bin/bash\n',
                'echo "VBoxManage $*" >> "$V/ordenes"\n',
                '[ "$*" = "list runningvms" ] || exit 1\n',
                '[ -f "$V/vbox_mal" ] && exit 1\n',
                'for f in "$V"/on_*; do [ -e "$f" ] && printf \'"argus-%s" {uuid-%s}\\n\' "${f##*/on_}" "${f##*/on_}"; done\n',
                'exit 0\n',
                'FALSO\n',
                'chmod +x "$T/vagrant" "$T/vboxmanage"\n',
                'export V="$T/v" LAB_REINICIAR_VAGRANT="$T/vagrant" LAB_REINICIAR_VBOXMANAGE="$T/vboxmanage" LAB_REINICIAR_MAQUINAS="$T/maquinas"\n',
                'printf \'argus_lab_llamada_vm_limite_s: %s\\n\' "$LIM" > "$T/all.yml"\n',
                'preparar() {\n',
                '  rm -rf "$V" "$T/maquinas"; mkdir -p "$V"\n',
                '  for v in a b c; do mkdir -p "$T/maquinas/$v/virtualbox"; printf \'uuid-%s\' "$v" > "$T/maquinas/$v/virtualbox/id"; : > "$V/on_$v"; done\n',
                '}\n',
                'comprobar() {  # nombre rc_esperado patr\xf3n\n',
                '  local s rc\n',
                '  s=$(bash "$D/lab_reiniciar.sh" "$T/all.yml" a b c 2>&1); rc=$?\n',
                '  [ "$rc" -eq "$2" ] && printf \'%s\\n\' "$s" | grep -qF -- "$3"; dar $? "$1 (rc=$rc)"\n',
                '}\n',
                'orden() { grep -c -- "$1" "$V/ordenes"; }\n',
                '\n',
                'preparar; comprobar "tres VMs" 0 "\u2705 lab-reiniciar: 3 VMs reiniciadas"\n',
                '[ "$(orden \'showvminfo\\|vagrant status\\|vagrant halt\\|vagrant reload\')" = 0 ]; dar $? "sin showvminfo, status, halt ni reload"\n',
                '[ "$(orden \'vagrant ssh\')" = 3 ] && [ "$(orden \'vagrant up\')" = 1 ]; dar $? "tres apagados desde dentro y un solo up"\n',
                'awk \'/vagrant ssh b/ { b = NR } /vagrant up/ { u = NR } END { exit !(b && u > b) }\' "$V/ordenes"; dar $? "arranca cuando ya se han apagado"\n',
                'preparar; rm "$V/on_b"; comprobar "una ya apagada" 0 "b: ya estaba apagada"\n',
                '[ "$(orden \'vagrant ssh b\')" = 0 ]; dar $? "a la apagada no se le pide nada"\n',
                'preparar; : > "$V/terca_b"; comprobar "una que no se apaga" 0 "b: sigue en marcha a los"\n',
                '[ "$(orden \'vagrant halt --force b\')" = 1 ] && [ "$(orden \'vagrant halt\')" = 1 ]; dar $? "forzada solo esa"\n',
                'preparar; : > "$V/muda_b"; comprobar "una que no contesta" 0 "b: no se le ha podido pedir el apagado (rc=255)"\n',
                'preparar; echo 1 > "$V/ups_a"; echo 1 > "$V/ups_c"; comprobar "dos ca\xeddas en el up" 0 "\u2705 lab-reiniciar: 3 VMs en marcha, con la recuperaci\xf3n"\n',
                '[ "$(orden \'vagrant up --no-provision a c$\')" = 1 ] && [ "$(orden \'vagrant up\')" = 2 ]; dar $? "recupera solo las que faltan, una vez"\n',
                'preparar; echo 5 > "$V/ups_b"; comprobar "no se recupera" 1 "\u274c lab-reiniciar: tras la recuperaci\xf3n siguen sin arrancar b"\n',
                '[ "$(orden \'vagrant up\')" = 2 ]; dar $? "un solo intento de recuperaci\xf3n"\n',
                'preparar; : > "$V/vbox_mal"; comprobar "VBoxManage no contesta: no se da por bueno" 1 "siguen sin arrancar a b c"\n',
                'bash "$D/lab_reiniciar.sh" "$T/all.yml" > /dev/null 2>&1; [ $? = 1 ]; dar $? "sin VMs"\n',
                '\n',
                'echo "$((casos - fallos))/$casos casos"\n',
                '[ "$fallos" -eq 0 ]\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_reload.py 1')
    if not os.path.exists('.git') or not os.path.exists('Vagrantfile'):
        sys.exit('NO: esto no es la raiz del repo')
    listos = []
    for ruta, (partida, llegada, trozos) in PASOS[sys.argv[1]].items():
        if partida is None:
            if os.path.exists(ruta):
                sys.exit('NO: ya existe %s (nada escrito)' % ruta)
            lineas = []
        else:
            with open(ruta, 'rb') as f:
                datos = f.read()
            if sha(datos) != partida:
                sys.exit('NO: %s no es el de partida: %s (nada escrito)' % (ruta, sha(datos)))
            lineas = datos.decode('utf-8').splitlines(True)
        if llegada is None:
            listos.append((ruta, None))
            continue
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        if salida is None:
            os.remove(ruta)
            print('BORRADO %s' % ruta)
            continue
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
