#!/usr/bin/env python3
# d374_halt_seguro.py - DAY374 (LAB-APAGAR-D374). En la raiz del repo, rama fix/d374-halt-seguro, sobre main (f306f74a):
#   python3 scripts/etcd_ha/d374_halt_seguro.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            'a9f7fbea1efab97fcd397f01a6ba4091ddd4f2a51e8436ab4389df5933e132ba',
            '577fa96420a9ffafa6aff70ba1152ed75a7109aa52a30f3b119ed7803421aa23', [
            (358, 359, [
                '\t@bash scripts/emecas/lab_parar.sh client defender $(CONTROL_NODOS_INVERSO)\n',
            ]),
            (361, 362, [
                '\t@cd experiments/suricata-comparative && bash $(CURDIR)/scripts/emecas/lab_parar.sh client suricata\n',
            ]),
            (365, 367, [
                '# control (al rev\xe9s de CONTROL_NODOS: etcd y Vault, los \xfaltimos); cada VM, desde dentro: `vagrant halt` tumba VBoxSVC\n',
                '# [LAB-APAGAR-D374]; cada llamada con el l\xedmite argus_lab_llamada_vm_limite_s de all.yml y --force de reserva; falla\n',
                '# diciendo qu\xe9 VM no qued\xf3 parada.\n',
            ]),
            (372, 372, [
                '.PHONY: halt test-lab-parar\n',
            ]),
            (1461, 1461, [
                '\t@$(EMECAS_PASO) test-lab-parar -- $(MAKE) test-lab-parar\n',
            ]),
            (2716, 2717, [
                '\t@cd $(SURICATA_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client suricata\n',
            ]),
            (3237, 3238, [
                '\t@cd $(HARDENED_X86_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh default\n',
            ]),
            (3551, 3552, [
                '\t@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek\n',
            ]),
            (3564, 3565, [
                '\t@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek\n',
            ]),
        ]),
        'experiments/zeek-comparative/makefile_targets.mk': (
            '200d6b0acfb82d97ef745213b9e91071646896732014218b2dab5c9c382d7286',
            '1ab451fdcde53f8881bcc9781d4977f2951a700d76abdd2185b6f4206af000fe', [
            (27, 28, [
                '\t@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek\n',
            ]),
            (40, 41, [
                '\t@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek\n',
            ]),
        ]),
        'scripts/emecas/lab_parar.sh': (
            '267b096d75bd37feb81407880058cfc0d6b4968ced6ecf5c665917ffdeb44f31',
            '911ffa8176dc3a465220e261aac341cf1d5c2485d02fd1e254a6bb5e39aa2122', [
            (3, 9, [
                '#   1. si el defender es una de las VMs y est\xe1 en marcha, `make pipeline-stop` (sniffer ordenado; despu\xe9s ml-detector y\n',
                '#      firewall); si no para bien, se avisa y se sigue: la VM se apaga igual;\n',
                '#   2. de una en una, en el orden de los argumentos (el Makefile pasa client, sensores, defender y los nodos de control al\n',
                '#      rev\xe9s: etcd y Vault, los \xfaltimos), cada VM se apaga desde dentro, sin `vagrant halt`, que tumba VBoxSVC\n',
                '#      [LAB-APAGAR-D374] (lab_apagar.sh); las apagadas o sin crear, se saltan;\n',
                '#   3. si una no se apaga en el l\xedmite, `vagrant halt --force` de esa VM, con aviso;\n',
                '#   4. comprobaci\xf3n: ninguna en marcha; si no, o si VBoxManage no contesta, rc 1 diciendo cu\xe1l.\n',
            ]),
            (11, 13, [
                '# Uso, desde el directorio del Vagrantfile: bash scripts/emecas/lab_parar.sh <vm>...\n',
                '#   (rc 0 todo parado; 1 alguna sin parar o sin l\xedmite; 2 sin VMs)\n',
                '# Para el test: LAB_PARAR_VAGRANT, LAB_PARAR_VBOXMANAGE, LAB_PARAR_MAKE, LAB_PARAR_ALLYML y LAB_PARAR_MAQUINAS.\n',
            ]),
            (17, 17, [
                'VBOXMANAGE=${LAB_PARAR_VBOXMANAGE:-VBoxManage}\n',
            ]),
            (19, 20, [
                'MAQUINAS=${LAB_PARAR_MAQUINAS:-.vagrant/machines}\n',
            ]),
            (21, 21, [
                '. "$D/lab_apagar.sh"\n',
            ]),
            (22, 63, [
                '[ $# -gt 0 ] || { echo "uso: bash scripts/emecas/lab_parar.sh <vm>..."; exit 2; }\n',
                '[ -d "$MAQUINAS" ] || { log "\u274c no existe $MAQUINAS: se lanza desde el directorio del Vagrantfile"; exit 1; }\n',
                'LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { log "\u274c sin l\xedmite de llamada a la VM ($Y)"; exit 1; }\n',
                't0=$SECONDS; mal=0\n',
                'log "orden de parada: $*; l\xedmite por llamada ${LIM} s"\n',
                'case " $* " in\n',
                '  *" defender "*)\n',
                '    if en_marcha defender; then\n',
                '      log "defender en marcha: pipeline-stop"\n',
                '      con_limite "$MAKE_ORDEN" --no-print-directory pipeline-stop; rc=$?\n',
                '      [ "$rc" = 0 ] || log "\u26a0\ufe0f  AVISO pipeline-stop rc=$rc$([ "$rc" = 142 ] && echo " (venci\xf3 el l\xedmite de ${LIM} s)"); se sigue: la VM se apaga igual"\n',
                '    else\n',
                '      log "defender no est\xe1 en marcha: no hay pipeline que parar"\n',
                '    fi ;;\n',
                'esac\n',
                'for vm in "$@"; do\n',
                '  en_marcha "$vm"\n',
                '  if [ $? = 3 ]; then log "$vm: sin crear"; else apagar_vm "$vm"; fi\n',
                'done\n',
                'for vm in "$@"; do\n',
                '  en_marcha "$vm"\n',
                '  case $? in\n',
                '    1|3) ;;\n',
                '    0) log "\u274c $vm sigue en marcha"; mal=$((mal + 1)) ;;\n',
                '    *) log "\u274c $vm: no se sabe, VBoxManage no contesta"; mal=$((mal + 1)) ;;\n',
                '  esac\n',
                'done\n',
                '[ "$mal" = 0 ] || { log "\u274c $mal de $# VMs sin parar"; exit 1; }\n',
                'log "\u2705 laboratorio parado en orden: $# VMs apagadas o sin crear, en $((SECONDS - t0)) s"\n',
            ]),
        ]),
        'scripts/emecas/lab_reiniciar.sh': (
            'eb37a3f741d65df69796d3355019da5599964838f3b570bd5d113e211007780e',
            '70f04ef4de516133e964d94c74d64140d85b8099e768652cfdbdca131051d29f', [
            (28, 38, [
                '. "$D/lab_apagar.sh"  # con_limite, en_marcha y apagar_vm [LAB-APAGAR-D374]\n',
            ]),
            (47, 58, [
                'for vm in "$@"; do apagar_vm "$vm"; done\n',
            ]),
        ]),
        'scripts/emecas/test_lab_parar.sh': (
            '3a9e33d83d8cc22529bf89365a7fd0c26cd8887086be3df5d742e2567477a2a9',
            '99014f184c7516ac30d29dc02257d8d74c3f5430502071c61d1427468d04affa', [
            (1, 5, [
                '# scripts/emecas/test_lab_parar.sh \u2014 [LAB-PARAR-D331] [LAB-APAGAR-D374] (anfitri\xf3n, ra\xedz del repo) prueba lab_parar.sh con\n',
                '# un vagrant, un VBoxManage y un make falsos (no toca el lab): orden, apagado desde dentro sin `vagrant halt` ni consultas\n',
                '# que abran sesi\xf3n, pipeline-stop solo con el defender, VM que no se apaga -> --force, VBoxManage mudo -> rc 1. Alrededor de 1 min.\n',
            ]),
            (7, 7, [
                '[ -f Makefile ] || { echo "\u274c ejecutar desde la ra\xedz del repo"; exit 1; }\n',
            ]),
            (10, 12, [
                'ver() { if [ "$1" = 0 ]; then ok=$((ok + 1)); else mal=$((mal + 1)); echo "FALLO: $2"; fi; }\n',
                '\n',
                'sin_halt() {  # 0 si ninguna receta del Makefile apaga con vagrant halt y `make halt` usa lab_parar.sh\n',
                '  ! grep -v \'^[[:space:]]*@*#\' "$1" | grep -q \'vagrant halt\' && grep -A1 \'^halt:\' "$1" | grep -q \'lab_parar.sh client\'\n',
                '}\n',
                'sin_halt Makefile; ver $? "0: el Makefile usa vagrant halt"\n',
                'sed \'s#bash scripts/emecas/lab_parar.sh client suricata#vagrant halt client suricata#\' Makefile > "$T/mk"\n',
                '! sin_halt "$T/mk"; ver $? "0: la comprobaci\xf3n del Makefile no caza vagrant halt"\n',
            ]),
            (15, 16, [
                '# on_VM existe = en marcha; terca_VM: no se apaga desde dentro; eterna_VM: ni con --force; muda_VM: el ssh falla\n',
            ]),
            (17, 26, [
                '  ssh) echo "apaga $2" >> "$V/registro"\n',
                '       [ "$3" = -c ] && [ "$4" = "sudo systemd-run --quiet --on-active=3 systemctl poweroff" ] || exit 98\n',
                '       [ -e "$V/muda_$2" ] && exit 255\n',
                '       [ -e "$V/terca_$2" ] || { ( sleep 1; rm -f "$V/on_$2" ) > /dev/null 2>&1 & } ;;\n',
                '  halt) [ "$2" = --force ] || { echo "HALT $2" >> "$V/registro"; exit 97; }\n',
                '        echo "force $3" >> "$V/registro"; [ -e "$V/eterna_$3" ] || rm -f "$V/on_$3" ;;\n',
                '  *) echo "OTRA $*" >> "$V/registro"; exit 99 ;;\n',
            ]),
            (28, 28, [
                'cat > "$T/vboxmanage" <<\'B\'\n',
                '#!/usr/bin/env bash\n',
                '[ "$*" = "list runningvms" ] || { echo "OTRA VBoxManage $*" >> "$V/registro"; exit 1; }\n',
                '[ -e "$V/vbox_mal" ] && exit 1\n',
                'for f in "$V"/on_*; do [ -e "$f" ] && printf \'"argus-%s" {uuid-%s}\\n\' "${f##*/on_}" "${f##*/on_}"; done\n',
                'exit 0\n',
                'B\n',
            ]),
            (30, 31, [
                'echo "make $*" >> "$V/registro"; exit "${LP_MAKE_RC:-0}"\n',
            ]),
            (32, 35, [
                'chmod +x "$T/vagrant" "$T/vboxmanage" "$T/make"\n',
                'printf \'argus_lab_llamada_vm_limite_s: 10\\n\' > "$T/all.yml"\n',
                'export V="$T/v" LAB_PARAR_VAGRANT="$T/vagrant" LAB_PARAR_VBOXMANAGE="$T/vboxmanage" LAB_PARAR_MAKE="$T/make"\n',
                'export LAB_PARAR_ALLYML="$T/all.yml" LAB_PARAR_MAQUINAS="$T/maquinas"\n',
            ]),
            (36, 42, [
                'prepara() {  # VM en marcha...; las dem\xe1s, creadas y apagadas\n',
                '  local v; rm -rf "$V" "$T/maquinas"; mkdir -p "$V"; : > "$V/registro"\n',
                '  for v in $VMS; do mkdir -p "$T/maquinas/$v/virtualbox"; printf \'uuid-%s\' "$v" > "$T/maquinas/$v/virtualbox/id"; done\n',
                '  for v in "$@"; do : > "$V/on_$v"; done\n',
            ]),
            (44, 45, [
                'reg() { tr \'\\n\' \'|\' < "$V/registro"; }\n',
                'dice() { grep -qF -- "$1" "$T/salida"; }\n',
                'TODO="make --no-print-directory pipeline-stop|apaga client|apaga suricata|apaga zeek|apaga wazuh|apaga defender|apaga control-3|apaga control-2|apaga control-1|"\n',
            ]),
            (46, 53, [
                'prepara $VMS; rc=$(corre $VMS)\n',
                '[ "$rc" = 0 ] && dice \'\u2705 laboratorio parado en orden: 8 VMs\'; ver $? "1: rc=$rc"\n',
                '[ "$(reg)" = "$TODO" ]; ver $? "1: orden, o alguna consulta de m\xe1s: $(reg)"\n',
            ]),
            (54, 60, [
                'prepara; rc=$(corre $VMS)\n',
                '[ "$rc" = 0 ] && [ -z "$(reg)" ] && dice \'no hay pipeline que parar\'; ver $? "2: todo apagado: rc=$rc $(reg)"\n',
            ]),
            (61, 68, [
                'prepara client; rm -rf "$T/maquinas/wazuh"; rc=$(corre $VMS)\n',
                '[ "$rc" = 0 ] && [ "$(reg)" = "apaga client|" ] && dice \'wazuh: sin crear\'; ver $? "3: solo client: rc=$rc $(reg)"\n',
            ]),
            (69, 75, [
                'prepara $VMS; : > "$V/terca_zeek"; rc=$(corre $VMS)\n',
                'case "$(reg)" in *"apaga zeek|force zeek|apaga wazuh|"*) [ "$rc" = 0 ] && dice \'zeek: sigue en marcha a los\' ;; *) false ;; esac\n',
                'ver $? "4: zeek no se apaga: rc=$rc $(reg)"\n',
            ]),
            (76, 81, [
                'prepara $VMS; : > "$V/muda_suricata"; rc=$(corre $VMS)\n',
                'case "$(reg)" in *"apaga suricata|force suricata|apaga zeek|"*) [ "$rc" = 0 ] && dice \'no se le ha podido pedir el apagado (rc=255)\' ;; *) false ;; esac\n',
                'ver $? "5: suricata no contesta: rc=$rc $(reg)"\n',
            ]),
            (82, 88, [
                'prepara $VMS; rc=$(LP_MAKE_RC=3 corre $VMS)\n',
                '[ "$rc" = 0 ] && dice \'AVISO pipeline-stop rc=3\' && [ "$(reg)" = "$TODO" ]; ver $? "6: pipeline-stop falla: rc=$rc $(reg)"\n',
            ]),
            (89, 95, [
                'prepara $VMS; : > "$V/muda_wazuh"; : > "$V/eterna_wazuh"; rc=$(corre $VMS)\n',
                '[ "$rc" = 1 ] && dice \'\u274c wazuh sigue en marcha\' && dice \'1 de 8 VMs sin parar\'; ver $? "7: wazuh eterna: rc=$rc"\n',
            ]),
            (96, 101, [
                'prepara client; : > "$V/vbox_mal"; rc=$(corre client)\n',
                '[ "$rc" = 1 ] && dice \'\u274c client: no se sabe\'; ver $? "8: VBoxManage mudo: rc=$rc"\n',
                '\n',
                'prepara client zeek defender; rc=$(corre client zeek)\n',
                '[ "$rc" = 0 ] && [ "$(reg)" = "apaga client|apaga zeek|" ]; ver $? "9: sin defender en la lista no se toca el pipeline: $(reg)"\n',
                '\n',
                'prepara client; rc=$(corre)\n',
                '[ "$rc" = 2 ] && [ -z "$(reg)" ]; ver $? "10: sin VMs: rc=$rc"\n',
                'rm -rf "$T/maquinas"; rc=$(corre client)\n',
                '[ "$rc" = 1 ] && dice \'se lanza desde el directorio del Vagrantfile\'; ver $? "11: fuera de sitio: rc=$rc"\n',
            ]),
        ]),
        'scripts/emecas/lab_apagar.sh': (
            None,
            '122231c0c1d3470bac1afe2e9f4b4224a03e509587aac1b02e75e3002b6c0cb4', [
            (0, 0, [
                '# scripts/emecas/lab_apagar.sh \u2014 [LAB-APAGAR-D374] (anfitri\xf3n) c\xf3mo se apaga una VM sin tumbar VBoxSVC. Lo cargan (source)\n',
                '# lab_parar.sh (`make halt`) y lab_reiniciar.sh (el EMECAS); no se ejecuta solo. Mientras una VM se apaga, `vagrant halt` y\n',
                '# `vagrant reload` la consultan cada segundo con `VBoxManage showvminfo`, que abre una sesi\xf3n: si la VM termina de apagarse en\n',
                '# medio, VBoxSVC se cae y se lleva las dem\xe1s (issue #1078 de VirtualBox). Aqu\xed la VM se apaga sola desde dentro y se espera\n',
                '# mirando `VBoxManage list runningvms`, que no abre sesi\xf3n (medido DAY372).\n',
                '# Quien lo carga pone D, LIM (s), VAGRANT, VBOXMANAGE, MAQUINAS (.vagrant/machines) y la funci\xf3n log.\n',
                'con_limite() { perl "$D/con_limite.pl" "$LIM" "$@" < /dev/null; }\n',
                '\n',
                '# en_marcha VM -> 0 en marcha; 1 apagada; 2 no se sabe (VBoxManage no contesta); 3 sin crear (Vagrant no tiene su id)\n',
                'en_marcha() {\n',
                '  local id lista\n',
                '  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null)\n',
                '  [ -n "$id" ] || return 3\n',
                '  lista=$(con_limite "$VBOXMANAGE" list runningvms 2>/dev/null) || return 2\n',
                '  case "$lista" in *"{$id}"*) return 0 ;; *) return 1 ;; esac\n',
                '}\n',
                '\n',
                '# apagar_vm VM: desde dentro y, si vence el l\xedmite o no contesta, `vagrant halt --force` de esa VM, con aviso. Una sin id\n',
                '# tambi\xe9n lo intenta: quien llama decide si se la salta\n',
                'apagar_vm() {\n',
                '  local vm=$1 e rc t0=$SECONDS\n',
                '  en_marcha "$vm"; e=$?\n',
                '  if [ "$e" = 1 ]; then log "$vm: ya estaba apagada"; return 0; fi\n',
                '  con_limite "$VAGRANT" ssh "$vm" -c "sudo systemd-run --quiet --on-active=3 systemctl poweroff" > /dev/null 2>&1; rc=$?\n',
                '  [ "$rc" = 0 ] || log "\u26a0\ufe0f  AVISO $vm: no se le ha podido pedir el apagado (rc=$rc)"\n',
                '  while en_marcha "$vm"; e=$?; [ "$e" != 1 ] && [ "$rc" = 0 ] && [ $((SECONDS - t0)) -lt "$LIM" ]; do sleep 1; done\n',
                '  if [ "$e" = 1 ]; then log "$vm: apagada en $((SECONDS - t0)) s"; return 0; fi\n',
                '  log "\u26a0\ufe0f  AVISO $vm: sigue en marcha a los $((SECONDS - t0)) s: vagrant halt --force"\n',
                '  con_limite "$VAGRANT" halt --force "$vm" || log "\u26a0\ufe0f  AVISO $vm: vagrant halt --force rc=$?"\n',
                '}\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d374_halt_seguro.py 1')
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
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
