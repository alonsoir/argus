#!/usr/bin/env python3
"""d368_reload_estado.py — rama fix/d368-reload-estado [RELOAD-ESTADO-D368] (DEBT-EMECAS-RELOAD-ESTADO-001)

Uso (Mac, raíz del repo, apilada sobre fix/d368-common-ctest):  python3 scripts/etcd_ha/d368_reload_estado.py
Crea scripts/emecas/{vms_en_marcha,test_vms_en_marcha}.sh y mete los dos pasos en el Makefile. Si un sha256 o un ancla no
cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

PARTIDA = "184a2c7b40ed281ce06b95b4add7c2b80476c3455eca5586d1f34a9fdffc367b"
LLEGADA = "ec6bab581ebc8c469ff0237a1094dc0886376121b6a20ef07be2dfb5d31bcea2"
CAMBIOS = [('\t@$(EMECAS_PASO) vagrant-reload -- vagrant reload --no-provision $(EMECAS_VMS)\n',
  '\t@$(EMECAS_PASO) vagrant-reload -- vagrant reload --no-provision $(EMECAS_VMS)\n'
  '\t@# [RELOAD-ESTADO-D368] el reload sale con 0 aunque se caiga VBoxSVC y deje VMs apagadas (DAY356 y DAY361)\n'
  '\t@$(EMECAS_PASO) vms-en-marcha -- $(MAKE) vms-en-marcha\n'),
 ('\t@$(EMECAS_PASO) test-montaje-vagrant -- $(MAKE) test-montaje-vagrant\n',
  '\t@$(EMECAS_PASO) test-montaje-vagrant -- $(MAKE) test-montaje-vagrant\n'
  '\t@$(EMECAS_PASO) test-vms-en-marcha -- $(MAKE) test-vms-en-marcha\n'),
 ('test-montaje-vagrant:\n\t@bash scripts/emecas/test_montaje_vagrant.sh\n',
  'test-montaje-vagrant:\n'
  '\t@bash scripts/emecas/test_montaje_vagrant.sh\n'
  '\n'
  '# [RELOAD-ESTADO-D368] (Mac o Linux) DEBT-EMECAS-RELOAD-ESTADO-001: todas las VMs del lab en running; si no, cuáles, desde\n'
  '# cuándo y cuándo arrancó VBoxSVC. test-vms-en-marcha (Mac o Linux, sin VMs): con un vagrant y un VBoxManage falsos.\n'
  '.PHONY: vms-en-marcha test-vms-en-marcha\n'
  'vms-en-marcha:\n'
  '\t@bash scripts/emecas/vms_en_marcha.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)\n'
  '\n'
  'test-vms-en-marcha:\n'
  '\t@bash scripts/emecas/test_vms_en_marcha.sh\n')]
NUEVOS = {'scripts/emecas/test_vms_en_marcha.sh': ('12c8c70195183abf2aa8ede158dddde64c811396a6a675b7509ead67f06e617e',
                                          '#!/bin/bash\n'
                                          '# [RELOAD-ESTADO-D368] (anfitrión, raíz del repo, sin VMs) vms_en_marcha.sh con un '
                                          'vagrant y un VBoxManage falsos: código\n'
                                          '# de salida, veredicto de cada VM y qué dice de VBoxSVC; y que en el EMECAS va justo '
                                          'detrás del reload.\n'
                                          'set -u\n'
                                          '[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }\n'
                                          'D=$(cd "$(dirname "$0")" && pwd)\n'
                                          'T=$(mktemp -d)\n'
                                          'trap \'rm -rf "$T"\' EXIT\n'
                                          'LIM=10   # el mínimo de all.yml: la VM colgada cuesta 10 s\n'
                                          'casos=0; fallos=0\n'
                                          'dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; '
                                          'fallos=$((fallos + 1)); fi; }\n'
                                          '\n'
                                          'tras_reload() {  # 0 si el paso que sigue al reload en la receta es vms-en-marcha\n'
                                          "  awk '/EMECAS_PASO\\) / { if (r) { ok = ($0 ~ /EMECAS_PASO\\) vms-en-marcha -- "
                                          '\\$\\(MAKE\\) vms-en-marcha$/); exit }\n'
                                          '                          if ($0 ~ /EMECAS_PASO\\) vagrant-reload /) r = 1 } END { '
                                          'exit !ok }\' "$1"\n'
                                          '}\n'
                                          'tras_reload Makefile; dar $? "vms-en-marcha es el paso siguiente a vagrant-reload"\n'
                                          'grep -v \'EMECAS_PASO) vms-en-marcha\' Makefile > "$T/mk"; ! tras_reload "$T/mk"; dar '
                                          '$? "sin ese paso, la comprobación cae"\n'
                                          '\n'
                                          'mkdir -p "$T/maquinas" "$T/vbox" "$T/ips"\n'
                                          'cat > "$T/vagrant" <<\'FALSO\'\n'
                                          '#!/bin/bash\n'
                                          '# vagrant falso: solo "status <vm> --machine-readable"; hace lo que diga '
                                          '$V_DIR/vm_<vm>\n'
                                          '[ "$#" = 3 ] && [ "$1" = status ] && [ "$3" = --machine-readable ] || exit 99\n'
                                          '[ -f "$V_DIR/vm_$2" ] || exit 1\n'
                                          'e=$(cat "$V_DIR/vm_$2")\n'
                                          '[ "$e" = colgar ] && sleep 60\n'
                                          'echo "[argus] port-check fix ACTIVO"\n'
                                          'echo "1,$2,metadata,provider,virtualbox"\n'
                                          '[ -n "$e" ] && echo "1,$2,state,$e"\n'
                                          'echo "1,$2,state-human-short,$e"\n'
                                          'FALSO\n'
                                          'cat > "$T/vboxmanage" <<\'FALSO\'\n'
                                          '#!/bin/bash\n'
                                          '[ "$1" = showvminfo ] && [ "$2" = uuid-b ] && [ "$3" = --machinereadable ] || exit 1\n'
                                          'printf '
                                          '\'name="argus-b"\\nVMState="poweroff"\\nVMStateChangeTime="2026-12-14T16:55:29.000000000"\\n\'\n'
                                          'FALSO\n'
                                          'chmod +x "$T/vagrant" "$T/vboxmanage"\n'
                                          'export V_DIR="$T" VMS_VAGRANT="$T/vagrant" VMS_VBOXMANAGE="$T/vboxmanage" '
                                          'VMS_MAQUINAS="$T/maquinas"\n'
                                          'export VMS_VBOX_DIR="$T/vbox" VMS_INFORMES="$T/ips"\n'
                                          'printf \'argus_lab_llamada_vm_limite_s: %s\\n\' "$LIM" > "$T/all.yml"\n'
                                          'comprobar() {  # nombre rc_esperado patrón n_ok_esperado vm...\n'
                                          '  local nombre=$1 rc_esp=$2 patron=$3 nok=$4; shift 4\n'
                                          '  local s rc n\n'
                                          '  s=$(bash "$D/vms_en_marcha.sh" "$T/all.yml" "$@" 2>&1); rc=$?\n'
                                          '  n=$(printf \'%s\\n\' "$s" | grep -c \'^  ✅\')\n'
                                          '  [ "$rc" -eq "$rc_esp" ] && printf \'%s\\n\' "$s" | grep -qF -- "$patron" && [ "$n" '
                                          '-eq "$nok" ]\n'
                                          '  dar $? "$nombre (rc=$rc, $n ✅)"\n'
                                          '}\n'
                                          'for v in a b c; do echo running > "$T/vm_$v"; done\n'
                                          'comprobar "tres VMs en marcha" 0 "✅ vms-en-marcha: 3 VMs en running" 3 a b c\n'
                                          'echo poweroff > "$T/vm_b"\n'
                                          'comprobar "una apagada" 1 "❌ b: poweroff, no running (desde sin dato)" 2 a b c\n'
                                          'comprobar "sin VBoxSVC.log" 1 "arrancado: sin dato" 2 a b c\n'
                                          'comprobar "sin informes de caída" 1 "VBoxSVC en $T/ips: ninguno" 2 a b c\n'
                                          'mkdir -p "$T/maquinas/b/virtualbox"; printf uuid-b > "$T/maquinas/b/virtualbox/id"\n'
                                          'comprobar "dice desde cuándo" 1 "❌ b: poweroff, no running (desde 2026-12-14T16:55:29 '
                                          'UTC)" 2 a b c\n'
                                          "echo '00:00:00.000000 main     Log opened 2026-12-14T16:55:30.123456000Z' > "
                                          '"$T/vbox/VBoxSVC.log"\n'
                                          'comprobar "dice cuándo arrancó VBoxSVC" 1 "arrancado: 2026-12-14T16:55:30 UTC;" 2 a b '
                                          'c\n'
                                          ': > "$T/ips/VBoxSVC-2026-12-14-175509.ips"; : > '
                                          '"$T/ips/VBoxSVC-2026-12-19-105806.ips"; : > "$T/ips/Otro-2026-12-20-000000.ips"\n'
                                          'comprobar "nombra el último informe" 1 "VBoxSVC: 2; el último: '
                                          '$T/ips/VBoxSVC-2026-12-19-105806.ips" 2 a b c\n'
                                          'for e in aborted saved not_created stopping; do echo "$e" > "$T/vm_b"; comprobar "una '
                                          'en $e" 1 "❌ b: $e, no running" 2 a b c; done\n'
                                          ': > "$T/vm_b"; comprobar "una sin estado" 1 "❌ b: <sin estado>, no running" 2 a b c\n'
                                          'echo colgar > "$T/vm_b"; comprobar "una que no contesta" 1 "❌ b: vagrant status no '
                                          'contesta en ${LIM} s" 2 a b c\n'
                                          'comprobar "una que no existe" 1 "❌ z: vagrant status falló (rc=1)" 1 a z\n'
                                          'for v in a b c; do echo poweroff > "$T/vm_$v"; done; comprobar "todas apagadas" 1 "❌ '
                                          'vms-en-marcha: 3 de 3 VMs" 0 a b c\n'
                                          'comprobar "sin VMs" 1 "sin VMs que comprobar" 0\n'
                                          '\n'
                                          'echo "$((casos - fallos))/$casos casos"\n'
                                          '[ "$fallos" -eq 0 ]\n'),
 'scripts/emecas/vms_en_marcha.sh': ('61674a2cf2c69ccd957d4507099571cbc7fb67db2971edd0a618545ad644e49c',
                                     '#!/bin/bash\n'
                                     '# [RELOAD-ESTADO-D368] (anfitrión) DEBT-EMECAS-RELOAD-ESTADO-001: tras vagrant reload, '
                                     'todas las VMs en running. `vagrant\n'
                                     '# reload` sale con 0 aunque VBoxSVC se haya caído a mitad y se haya llevado por delante '
                                     'las VMs ya arrancadas (DAY356 y\n'
                                     '# DAY361): el fallo salía minutos después, en vagrant-provision, como uno de NTP. Aquí '
                                     'para en su sitio, dice qué VMs no\n'
                                     '# están y desde cuándo, y cuándo arrancó el VBoxSVC de ahora (si es posterior al reload, '
                                     'se reinició).\n'
                                     '# Es una sola lectura por VM: no ve una caída posterior.\n'
                                     '# Uso: vms_en_marcha.sh <all.yml> <vm>...   rc 0 solo si todas están en running. Coste '
                                     'lineal en el número de VMs.\n'
                                     '# Para el test: VMS_VAGRANT, VMS_VBOXMANAGE, VMS_MAQUINAS (.vagrant/machines), '
                                     'VMS_VBOX_DIR (donde está VBoxSVC.log) y\n'
                                     '# VMS_INFORMES (los .ips de macOS).\n'
                                     'set -u\n'
                                     'LC_ALL=C; export LC_ALL\n'
                                     'D=$(cd "$(dirname "$0")" && pwd)\n'
                                     'Y=${1:?uso: vms_en_marcha.sh <all.yml> <vm>...}\n'
                                     'shift\n'
                                     '[ "$#" -ge 1 ] || { echo "❌ vms-en-marcha: sin VMs que comprobar"; exit 1; }\n'
                                     'VAGRANT=${VMS_VAGRANT:-vagrant}\n'
                                     'VBOXMANAGE=${VMS_VBOXMANAGE:-VBoxManage}\n'
                                     'MAQUINAS=${VMS_MAQUINAS:-.vagrant/machines}\n'
                                     'INFORMES=${VMS_INFORMES:-$HOME/Library/Logs/DiagnosticReports}\n'
                                     'if [ -n "${VMS_VBOX_DIR:-}" ]; then VBOX_DIR=$VMS_VBOX_DIR\n'
                                     'elif [ -n "${VBOX_USER_HOME:-}" ]; then VBOX_DIR=$VBOX_USER_HOME\n'
                                     'elif [ -d "$HOME/Library/VirtualBox" ]; then VBOX_DIR=$HOME/Library/VirtualBox\n'
                                     'else VBOX_DIR=$HOME/.config/VirtualBox\n'
                                     'fi\n'
                                     'LIM=$(ruby "$D/lab_comun.rb" limite "$Y") || { echo "❌ vms-en-marcha: no se puede leer el '
                                     'límite de $Y"; exit 1; }\n'
                                     'echo "[RELOAD-ESTADO-D368] límite por llamada ${LIM} s; $# VMs"\n'
                                     '\n'
                                     '# desde cuándo está así, según VirtualBox (UTC); «sin dato» si no contesta: es '
                                     'información, no decide nada\n'
                                     'desde() {\n'
                                     '  local id t\n'
                                     '  id=$(cat "$MAQUINAS/$1/virtualbox/id" 2>/dev/null) || id=""\n'
                                     '  [ -n "$id" ] || { echo "sin dato"; return; }\n'
                                     '  t=$(perl "$D/con_limite.pl" "$LIM" "$VBOXMANAGE" showvminfo "$id" --machinereadable < '
                                     '/dev/null 2>/dev/null \\\n'
                                     '      | sed -n \'s/^VMStateChangeTime="\\([^".]*\\).*/\\1 UTC/p\' | sed -n \'1p\')\n'
                                     '  echo "${t:-sin dato}"\n'
                                     '}\n'
                                     '\n'
                                     'malas=0\n'
                                     'for vm in "$@"; do\n'
                                     '  salida=$(perl "$D/con_limite.pl" "$LIM" "$VAGRANT" status "$vm" --machine-readable < '
                                     '/dev/null 2>/dev/null)\n'
                                     '  rc=$?\n'
                                     '  estado=$(printf \'%s\\n\' "$salida" | awk -F, -v vm="$vm" \'$2 == vm && $3 == "state" && '
                                     'e == "" { e = $4 } END { print e }\')\n'
                                     '  if [ "$rc" -eq 142 ]; then\n'
                                     '    echo "  ❌ $vm: vagrant status no contesta en ${LIM} s (cortado por el límite)"; '
                                     'malas=$((malas + 1))\n'
                                     '  elif [ "$rc" -ne 0 ]; then\n'
                                     '    echo "  ❌ $vm: vagrant status falló (rc=$rc)"; malas=$((malas + 1))\n'
                                     '  elif [ "$estado" != running ]; then\n'
                                     '    echo "  ❌ $vm: ${estado:-<sin estado>}, no running (desde $(desde "$vm"))"; '
                                     'malas=$((malas + 1))\n'
                                     '  else\n'
                                     '    echo "  ✅ $vm: running"\n'
                                     '  fi\n'
                                     'done\n'
                                     '\n'
                                     'if [ "$malas" -eq 0 ]; then\n'
                                     '  echo "✅ vms-en-marcha: $# VMs en running"\n'
                                     '  exit 0\n'
                                     'fi\n'
                                     '\n'
                                     'abierto=$(sed -n \'s/.*Log opened \\([0-9T:-]*\\).*/\\1 UTC/p\' "$VBOX_DIR/VBoxSVC.log" '
                                     "2>/dev/null | sed -n '1p')\n"
                                     'echo "  VBoxSVC de ahora, arrancado: ${abierto:-sin dato ($VBOX_DIR/VBoxSVC.log)}; hora '
                                     'actual: $(date -u +%Y-%m-%dT%H:%M:%S) UTC"\n'
                                     'n=0; ultimo=""\n'
                                     'for f in "$INFORMES"/VBoxSVC-*.ips; do   # el nombre lleva la fecha (hora local): el '
                                     'último en orden es el más reciente\n'
                                     '  [ -e "$f" ] || continue\n'
                                     '  n=$((n + 1)); ultimo=$f\n'
                                     'done\n'
                                     'if [ "$n" -gt 0 ]; then echo "  informes de caída de VBoxSVC: $n; el último: $ultimo (la '
                                     'hora del nombre, local)"\n'
                                     'else echo "  informes de caída de VBoxSVC en $INFORMES: ninguno"; fi\n'
                                     'echo "❌ vms-en-marcha: $malas de $# VMs sin arrancar tras el reload"\n'
                                     'exit 1\n')}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def escribe(ruta, datos, modo):
    tmp = ruta + ".d368tmp"
    with open(tmp, "wb") as f:
        f.write(datos)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    with open("Makefile", "rb") as f:
        datos = f.read()
    if sha(datos) != PARTIDA:
        fin("Makefile: sha256 %s, esperaba %s%s" % (sha(datos), PARTIDA,
            " (ya está aplicado)" if sha(datos) == LLEGADA else ""))
    texto = datos.decode("utf-8")
    for viejo, nuevo in CAMBIOS:
        if texto.count(viejo) != 1:
            fin("Makefile: ancla %d veces: %r" % (texto.count(viejo), viejo[:70]))
        texto = texto.replace(viejo, nuevo)
    if sha(texto.encode("utf-8")) != LLEGADA:
        fin("Makefile: el resultado no da el sha256 de llegada")
    for ruta, (esperado, contenido) in NUEVOS.items():
        if os.path.exists(ruta):
            fin(ruta + " ya existe")
        if sha(contenido.encode("utf-8")) != esperado:
            fin(ruta + ": contenido dañado")
    for ruta, (_, contenido) in NUEVOS.items():
        escribe(ruta, contenido.encode("utf-8"), 0o644)
    escribe("Makefile", texto.encode("utf-8"), stat.S_IMODE(os.stat("Makefile").st_mode))
    for ruta in ["Makefile"] + sorted(NUEVOS):
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] aplicado")


main()
