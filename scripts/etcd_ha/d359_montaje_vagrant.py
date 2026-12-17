#!/usr/bin/env python3
"""d359_montaje_vagrant.py - [MONTAJE-VAGRANT-D359] DEBT-LAB-RUNTIME-STANDARD-001, parte e: /vagrant igual en todas las VMs.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_montaje_vagrant.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'Vagrantfile',
  'antes': 'ffc9560bdc0e781baaf1a431462b833af6d92c589c4b0f1c800f01ac18d57591',
  'despues': 'cd05341c86b0dfd796bdd944f80959aec404559424e9a5c6551aa07c76facf39',
  'trozos': [(1118,
    [],
    ['    # [MONTAJE-VAGRANT-D359] como las dem\xe1s VMs: sin esto, los .sh en 644 del Mac daban Permission denied en el client',
     '    client.vm.synced_folder ".", "/vagrant", type: "virtualbox",',
     '      mount_options: ["dmode=775,fmode=775,exec"]',
     ''])]},
 {'f': 'Makefile',
  'antes': 'bdf866841342be10848137a4616627b500d4569f9ee9e36e713e472aa6299825',
  'despues': '89601adbd7f5833c452c2ead356c05d069496a2eda8615432f2ccd358fa4af55',
  'trozos': [(1340,
    [],
    ['\t@$(EMECAS_PASO) montaje-vagrant -- $(MAKE) montaje-vagrant']),
   (1363,
    [],
    ['\t@$(EMECAS_PASO) test-montaje-vagrant -- $(MAKE) test-montaje-vagrant']),
   (1453,
    [],
    ['',
     '# [MONTAJE-VAGRANT-D359] (Mac) DEBT-LAB-RUNTIME-STANDARD-001, parte e: en todas las VMs, /vagrant con dmode=775,fmode=775,',
     '# exec, y un .sh en 644 del repo se ejecuta por su ruta. test-montaje-vagrant (Mac, sin VMs): el Vagrantfile lo declara',
     '# igual en todas, y la comprobaci\xf3n con un vagrant falso.',
     '.PHONY: montaje-vagrant test-montaje-vagrant',
     'montaje-vagrant:',
     '\t@bash scripts/emecas/montaje_vagrant.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)',
     '',
     'test-montaje-vagrant:',
     '\t@bash scripts/emecas/test_montaje_vagrant.sh'])]},
 {'f': 'scripts/emecas/montaje_vagrant.sh',
  'antes': '',
  'despues': 'b4b118355b4af2bc67a43ea27f72a6c76942c3c41497ca947ab92e5608dbcdf0',
  'trozos': [(0,
    [''],
    ['#!/bin/bash',
     '# [MONTAJE-VAGRANT-D359] (anfitri\xf3n) DEBT-LAB-RUNTIME-STANDARD-001, parte e: /vagrant, igual en todas las VMs (dmode=775,',
     '# fmode=775,exec en el Vagrantfile). Hasta DAY359 el client no lo declaraba: ve\xeda los permisos del Mac (644) y lanzar',
     '# /vagrant/*.sh por su ruta daba Permission denied (medido DAY359). En cada VM se lanza montaje_vagrant_vm.sh por su ruta',
     '# y se comprueba que \xe9l y su directorio son 775; con el tiempo l\xedmite de all.yml en cada llamada.',
     '# Uso: montaje_vagrant.sh <all.yml> <vm>...   rc 0 solo si todas cumplen. Coste lineal en el n\xfamero de VMs.',
     '# MONTAJE_VAGRANT: el vagrant a usar (por defecto, vagrant; el test pone uno falso).',
     'set -u',
     'D=$(cd "$(dirname "$0")" && pwd)',
     'Y=${1:?uso: montaje_vagrant.sh <all.yml> <vm>...}',
     'shift',
     '[ "$#" -ge 1 ] || { echo "\u274c montaje-vagrant: sin VMs que comprobar"; exit 1; }',
     'VAGRANT=${MONTAJE_VAGRANT:-vagrant}',
     'LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "\u274c montaje-vagrant: no se puede leer el l\xedmite de $Y"; exit 1; }',
     'echo "[MONTAJE-VAGRANT-D359] l\xedmite por llamada ${LIM} s; $# VMs"',
     '',
     'malas=0',
     'for vm in "$@"; do',
     '  salida=$(perl "$D/con_limite.pl" "$LIM" "$VAGRANT" ssh "$vm" -- /vagrant/scripts/emecas/montaje_vagrant_vm.sh < /dev/null 2>/dev/null)',
     '  rc=$?',
     '  f=$(printf \'%s\\n\' "$salida" | sed -n \'s/^fichero=//p\' | head -n 1)',
     '  d=$(printf \'%s\\n\' "$salida" | sed -n \'s/^dir=//p\' | head -n 1)',
     '  if [ "$rc" -eq 142 ]; then',
     '    echo "  \u274c $vm: no contesta en ${LIM} s (cortado por el l\xedmite)"; malas=$((malas + 1))',
     '  elif [ "$rc" -eq 126 ]; then',
     '    echo "  \u274c $vm: /vagrant/*.sh no se puede ejecutar (Permission denied): falta mount_options en su synced_folder"; malas=$((malas + 1))',
     '  elif [ "$rc" -ne 0 ]; then',
     '    echo "  \u274c $vm: la consulta fall\xf3 (rc=$rc)"; malas=$((malas + 1))',
     '  elif [ "$f" != 775 ] || [ "$d" != 775 ]; then',
     '    echo "  \u274c $vm: fichero=${f:-<nada>} dir=${d:-<nada>} (se espera 775 en los dos)"; malas=$((malas + 1))',
     '  else',
     '    echo "  \u2705 $vm: /vagrant/*.sh se ejecuta (775)"',
     '  fi',
     'done',
     '',
     'if [ "$malas" -eq 0 ]; then',
     '  echo "\u2705 montaje-vagrant: $# VMs con el mismo montaje"',
     '  exit 0',
     'fi',
     'echo "\u274c montaje-vagrant: $malas de $# VMs no cumplen"',
     'exit 1',
     ''])]},
 {'f': 'scripts/emecas/montaje_vagrant_vm.sh',
  'antes': '',
  'despues': 'ed5610d67d56c7cd5a1efe8301e416905b3dfa331b19e5dca27bc78662b4098d',
  'trozos': [(0,
    [''],
    ['#!/bin/bash',
     '# [MONTAJE-VAGRANT-D359] (dentro de cada VM) montaje_vagrant.sh lo lanza por su ruta, sin bash delante: si el montaje no',
     '# da permiso de ejecuci\xf3n, ni arranca. En git va en 644 a prop\xf3sito: el permiso lo tiene que dar el montaje.',
     'set -u',
     'echo "fichero=$(stat -c %a "$0")"',
     'echo "dir=$(stat -c %a "$(dirname "$0")")"',
     ''])]},
 {'f': 'scripts/emecas/test_montaje_vagrant.sh',
  'antes': '',
  'despues': 'a5e331ade2a161f861cdc45250b43ae7fd65ca8560742b8eb087110c4577babd',
  'trozos': [(0,
    [''],
    ['#!/bin/bash',
     '# [MONTAJE-VAGRANT-D359] (Mac, ra\xedz del repo, sin VMs) dos cosas:',
     '#   1. el Vagrantfile declara /vagrant igual en todas sus VMs, y la comprobaci\xf3n cae si a una le falta o lo cambia;',
     '#   2. montaje_vagrant.sh con un vagrant falso: c\xf3digo de salida y veredicto de cada VM.',
     'set -u',
     '[ -f Makefile ] && [ -f Vagrantfile ] || { echo "\u274c ejecutar desde la ra\xedz del repo"; exit 1; }',
     'D=$(cd "$(dirname "$0")" && pwd)',
     'T=$(mktemp -d)',
     'trap \'rm -rf "$T"\' EXIT',
     'LIM=10   # el m\xednimo de all.yml: la VM colgada cuesta 10 s',
     'casos=0; fallos=0',
     'dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "\u2705 $2"; else echo "\u274c $2"; fallos=$((fallos + 1)); fi; }',
     '',
     '# 0 si cada bloque config.vm.define tiene una vez el synced_folder de /vagrant con sus mount_options; dice los que no',
     'vf_igual() {',
     "  awk '",
     '    function cierra() { if (vm != "" && !(m == 1 && o == 1)) { print "VM sin el montaje com\xfan: " vm; mal = 1 } }',
     '    /^[[:space:]]*#/ { next }',
     '    /config\\.vm\\.define / { cierra(); vm = $2; m = 0; o = 0; n++; next }',
     '    /\\.vm\\.synced_folder "\\.", "\\/vagrant", type: "virtualbox",[[:space:]]*$/ { m++; sigue = NR + 1; next }',
     '    NR == sigue && /^[[:space:]]*mount_options: \\["dmode=775,fmode=775,exec"\\][[:space:]]*$/ { o++ }',
     '    END { cierra(); if (n == 0) { print "sin VMs"; mal = 1 }; exit mal }\' "$1"',
     '}',
     'vf_igual Vagrantfile; dar $? "el Vagrantfile monta /vagrant igual en todas las VMs"',
     'awk \'/client\\.vm\\.synced_folder/ { getline; next } { print }\' Vagrantfile > "$T/vf_sin"',
     's=$(vf_igual "$T/vf_sin"); rc=$?',
     '[ "$rc" = 1 ] && [ "$s" = \'VM sin el montaje com\xfan: "client",\' ]; dar $? "sin el del client (como hasta DAY359), cae y lo nombra"',
     'sed \'s/fmode=775/fmode=644/\' Vagrantfile > "$T/vf_644"; ! vf_igual "$T/vf_644" > /dev/null; dar $? "con fmode=644, cae"',
     'sed \'s/,exec"\\]/"]/\' Vagrantfile > "$T/vf_noexec"; ! vf_igual "$T/vf_noexec" > /dev/null; dar $? "sin exec, cae"',
     ': > "$T/vf_vacio"; ! vf_igual "$T/vf_vacio" > /dev/null; dar $? "sin VMs, cae"',
     'grep -q -E \'^[[:space:]]+@\\$\\(EMECAS_PASO\\) montaje-vagrant -- \\$\\(MAKE\\) montaje-vagrant$\' Makefile; dar $? "montaje-vagrant est\xe1 en el EMECAS"',
     '',
     'cat > "$T/vagrant" <<\'FALSO\'',
     '#!/bin/bash',
     '# vagrant falso: "ssh <vm> -- <ruta>"; hace lo que diga $MV_DIR/vm_<vm>. Si la ruta no es la del script sola, rc 99',
     '[ "$#" = 4 ] && [ "$4" = /vagrant/scripts/emecas/montaje_vagrant_vm.sh ] || exit 99',
     'r="$MV_DIR/vm_$2"',
     '[ -f "$r" ] || exit 1',
     'case "$(cat "$r")" in',
     '  colgar) sleep 60 ;;',
     '  denegado) echo "bash: line 1: $4: Permission denied" >&2; exit 126 ;;',
     '  *) cat "$r" ;;',
     'esac',
     'FALSO',
     'chmod +x "$T/vagrant"',
     'export MV_DIR="$T" MONTAJE_VAGRANT="$T/vagrant"',
     'printf \'argus_lab_llamada_vm_limite_s: %s\\n\' "$LIM" > "$T/all.yml"',
     'pon() { printf \'fichero=%s\\ndir=%s\\n\' "$2" "$3" > "$T/vm_$1"; }',
     'comprobar() {  # nombre rc_esperado patr\xf3n n_ok_esperado vm...',
     '  local nombre=$1 rc_esp=$2 patron=$3 nok=$4; shift 4',
     '  local s rc n',
     '  s=$(bash "$D/montaje_vagrant.sh" "$T/all.yml" "$@" 2>&1); rc=$?',
     '  n=$(printf \'%s\\n\' "$s" | grep -c \'^  \u2705\')',
     '  [ "$rc" -eq "$rc_esp" ] && printf \'%s\\n\' "$s" | grep -qF -- "$patron" && [ "$n" -eq "$nok" ]',
     '  dar $? "$nombre (rc=$rc, $n \u2705)"',
     '}',
     'pon a 775 775; pon b 775 775; pon c 775 775',
     'comprobar "tres VMs bien" 0 "\u2705 montaje-vagrant: 3 VMs" 3 a b c',
     'echo denegado > "$T/vm_b"; comprobar "una con Permission denied" 1 "\u274c b: /vagrant/*.sh no se puede ejecutar" 2 a b c',
     'pon b 755 775; comprobar "una que ejecuta, pero con los permisos del Mac" 1 "\u274c b: fichero=755 dir=775" 2 a b c',
     'pon b 775 755; comprobar "una con el directorio en 755" 1 "\u274c b: fichero=775 dir=755" 2 a b c',
     ': > "$T/vm_b"; comprobar "una que no dice nada" 1 "\u274c b: fichero=<nada>" 2 a b c',
     'echo colgar > "$T/vm_b"; comprobar "una que no contesta" 1 "\u274c b: no contesta en ${LIM} s" 2 a b c',
     'comprobar "una que no existe" 1 "\u274c z: la consulta fall\xf3" 1 a z',
     'comprobar "sin VMs" 1 "sin VMs que comprobar" 0',
     '',
     '# el script de dentro, de verdad, con sus permisos puestos a mano',
     'mkdir "$T/d"; cp "$D/montaje_vagrant_vm.sh" "$T/d/"',
     'chmod 644 "$T/d/montaje_vagrant_vm.sh"; "$T/d/montaje_vagrant_vm.sh" > /dev/null 2>&1; [ $? = 126 ]; dar $? "en 644, lanzado por su ruta, rc 126"',
     '',
     'echo "$((casos - fallos))/$casos casos"',
     '[ "$fallos" -eq 0 ]',
     ''])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_montaje_vagrant.py")
    escribir = []
    for x in FICHEROS:
        if not x["antes"] and os.path.lexists(x["f"]):
            sys.exit("PARADA: %s ya existe (nada escrito)" % x["f"])
        try:
            b = b""
            if x["antes"]:
                with open(x["f"], "rb") as g:
                    b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        h = hashlib.sha256(b).hexdigest()
        if h == x["despues"]:
            sys.exit("PARADA: %s ya tiene el cambio (nada escrito)" % x["f"])
        if x["antes"] and h != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s: el resultado no es el esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n))
    for f, n in escribir:
        os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
        with open(f, "wb") as g:  # sobre el mismo fichero: conserva el modo
            g.write(n)
        print("OK %s  %s" % (hashlib.sha256(n).hexdigest(), f))


main()
