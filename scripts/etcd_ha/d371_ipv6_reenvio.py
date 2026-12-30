#!/usr/bin/env python3
# d371_ipv6_reenvio.py - DAY371 (IPV6-REENVIO-D371). En la raiz del repo, sobre fix/d370-ddos-silencio:
#   python3 scripts/etcd_ha/d371_ipv6_reenvio.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            '5b803731163bc3b1960ade80907bd3affd904cef75e28d5398b7f50093b286ac',
            '991b6b6085e13738a1d69d4be5ca8106749cae1830f82e4fa3cb08c3a9b95b30', [
            (1339, 1339, [
                '# [IPV6-REENVIO-D371] aRGus no activa el reenv\xedo IPv6: ni el c\xf3digo lo pide ni el defender lo tiene con el sniffer en marcha.\n',
                '# Primero, la comprobaci\xf3n contra un vagrant falso (sin VMs); despu\xe9s, el defender de verdad (necesita el pipeline arriba).\n',
                '.PHONY: test-ipv6-sin-reenvio\n',
                'test-ipv6-sin-reenvio:\n',
                '\t@bash scripts/testing/test_ipv6_sin_reenvio.sh\n',
                '\t@bash scripts/testing/ipv6_sin_reenvio.sh ansible/inventory/group_vars/all.yml\n',
                '\n',
            ]),
            (1433, 1433, [
                '\t@# [IPV6-REENVIO-D371] con el pipeline en marcha: es el sniffer quien lo activaba\n',
                '\t@$(EMECAS_PASO) test-ipv6-sin-reenvio -- $(MAKE) test-ipv6-sin-reenvio\n',
            ]),
        ]),
        'Vagrantfile': (
            '729a877c03c49de4075bbdb6c25aa3dfe65bdbc4672b27a07b07c651c14b6c45',
            'e51d7b51f0149bc8b12b31083f5d967e41b170122732c99a64f413414de6b76e', [
            (318, 319, [
                '      # [IPV6-REENVIO-D371] solo IPv4: aRGus no activa el reenv\xedo IPv6\n',
            ]),
            (321, 322, [
            ]),
        ]),
        'provisioning/falco/argus_lab.yaml': (
            '5b8c549bf2907d1cdcbae2eebe87cbb5ce345d84d0b93169b6fdb4ec86c6cb5d',
            'cca9e33c348ffd905a8d8108864604cabcb77d722848632e660e3df23adcd6e8', [
            (70, 72, [
                '      proc.cmdline = "sh -c sysctl -w net.ipv4.ip_forward=1 > /dev/null 2>&1")\n',
            ]),
        ]),
        'scripts/testing/ipv6_sin_reenvio.sh': (
            None,
            '04d192b30cc64ce708fa0f4c8b521395f9eb01f0bbaa679078760d8ed80bbfeb', [
            (0, 0, [
                '#!/bin/bash\n',
                '# [IPV6-REENVIO-D371] (anfitri\xf3n, ra\xedz del repo) aRGus no activa el reenv\xedo IPv6. Dos comprobaciones:\n',
                '#   1. ning\xfan fichero trackeado (salvo documentaci\xf3n y estos dos scripts) lo pide;\n',
                '#   2. en el defender, con el sniffer en marcha, est\xe1 a 0 en todas las interfaces y no queda en /etc/sysctl.conf.\n',
                '# Uso: ipv6_sin_reenvio.sh <all.yml>   rc 0 bien; 1 est\xe1 activado o alguien lo pide; 3 sin medida.\n',
                '# IPV6_VAGRANT: el vagrant a usar (por defecto, vagrant; el test pone uno falso). Coste lineal.\n',
                'set -u\n',
                'Y=${1:?uso: ipv6_sin_reenvio.sh <all.yml>}\n',
                'VAGRANT=${IPV6_VAGRANT:-vagrant}\n',
                'LIM=$(ruby scripts/emecas/lab_comun.rb limite "$Y") || { echo "\u274c ipv6-sin-reenvio: no se puede leer el l\xedmite de $Y"; exit 3; }\n',
                '\n',
                "pedido=$(git grep -n -I -E 'ipv6[./]conf[./][^ ]*[./]forwarding' -- . ':!docs' ':!site' ':!*.md' ':!scripts/testing/*ipv6_sin_reenvio.sh')\n",
                'rc=$?\n',
                '[ "$rc" -le 1 ] || { echo "\u274c ipv6-sin-reenvio: git grep fall\xf3 (rc=$rc)"; exit 3; }\n',
                '[ -z "$pedido" ] || { echo "\u274c ipv6-sin-reenvio: hay c\xf3digo que toca el reenv\xedo IPv6:"; printf \'%s\\n\' "$pedido"; exit 1; }\n',
                'echo "PASA  ning\xfan fichero del repo activa el reenv\xedo IPv6"\n',
                '\n',
                'salida=$(perl scripts/emecas/con_limite.pl "$LIM" "$VAGRANT" ssh defender -c \'echo sniffer=$(pgrep -x -c sniffer); echo persistente=$(grep -c "^net.ipv6.*forwarding *= *[1-9]" /etc/sysctl.conf); grep -H . /proc/sys/net/ipv6/conf/*/forwarding; echo fin\' < /dev/null 2>/dev/null | tr -d \'\\r\')\n',
                'printf \'%s\\n\' "$salida" | grep -q \'^fin$\' || { echo "\u274c ipv6-sin-reenvio: SIN MEDIDA, el defender no contesta entero en ${LIM} s"; exit 3; }\n',
                'printf \'%s\\n\' "$salida" | grep -q -E \'^sniffer=[1-9]\' || { echo "\u274c ipv6-sin-reenvio: SIN MEDIDA, el sniffer no est\xe1 en marcha"; exit 3; }\n',
                'printf \'%s\\n\' "$salida" | grep -q \'/conf/all/forwarding:\' || { echo "\u274c ipv6-sin-reenvio: SIN MEDIDA, el defender no tiene IPv6"; exit 3; }\n',
                'activas=$(printf \'%s\\n\' "$salida" | grep -E \'/forwarding:[1-9]\')\n',
                '[ -z "$activas" ] || { echo "\u274c ipv6-sin-reenvio: activado en el defender:"; printf \'%s\\n\' "$activas"; exit 1; }\n',
                'printf \'%s\\n\' "$salida" | grep -q \'^persistente=0$\' || { echo "\u274c ipv6-sin-reenvio: /etc/sysctl.conf del defender lo activa al arrancar"; exit 1; }\n',
                'echo "PASA  defender: reenv\xedo IPv6 a 0 en $(printf \'%s\\n\' "$salida" | grep -c \'/forwarding:0$\') entradas, con el sniffer en marcha"\n',
            ]),
        ]),
        'scripts/testing/test_ipv6_sin_reenvio.sh': (
            None,
            'cabc2f3414fc5e767d2731e431f45c3613e1269f73f84f43ffdde28df029b7af', [
            (0, 0, [
                '#!/bin/bash\n',
                '# [IPV6-REENVIO-D371] (anfitri\xf3n, ra\xedz del repo, sin VMs) ipv6_sin_reenvio.sh con un vagrant falso: su c\xf3digo de salida\n',
                '# y su veredicto en cada caso; y que cae si un fichero trackeado vuelve a activar el reenv\xedo (en un repo de mentira).\n',
                'set -u\n',
                '[ -f Makefile ] && [ -f Vagrantfile ] || { echo "\u274c ejecutar desde la ra\xedz del repo"; exit 1; }\n',
                'R=$PWD\n',
                'T=$(mktemp -d)\n',
                'trap \'rm -rf "$T"\' EXIT\n',
                'casos=0; fallos=0\n',
                'dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "\u2705 $2"; else echo "\u274c $2"; fallos=$((fallos + 1)); fi; }\n',
                '\n',
                'cat > "$T/vagrant" <<\'FALSO\'\n',
                '#!/bin/bash\n',
                '[ "$1 $2 $3" = "ssh defender -c" ] || exit 99\n',
                '[ "$(cat "$IPV6_DIR/dice")" != colgar ] || exec sleep 60\n',
                'cat "$IPV6_DIR/dice"\n',
                'FALSO\n',
                'chmod +x "$T/vagrant"\n',
                'export IPV6_DIR="$T" IPV6_VAGRANT="$T/vagrant"\n',
                'printf \'argus_lab_llamada_vm_limite_s: 10\\n\' > "$T/all.yml"\n',
                'dice() {  # sniffer persistente all eth1\n',
                '  printf \'sniffer=%s\\r\\npersistente=%s\\r\\n\' "$1" "$2"\n',
                '  printf \'/proc/sys/net/ipv6/conf/%s/forwarding:%s\\r\\n\' all "$3" eth1 "$4"\n',
                "  printf 'fin\\r\\n'\n",
                '}\n',
                'comprobar() {  # nombre rc_esperado patr\xf3n\n',
                '  local s rc\n',
                '  s=$(bash scripts/testing/ipv6_sin_reenvio.sh "$T/all.yml" 2>&1); rc=$?\n',
                '  [ "$rc" -eq "$2" ] && printf \'%s\\n\' "$s" | grep -qF -- "$3"\n',
                '  dar $? "$1 (rc=$rc)"\n',
                '}\n',
                'dice 1 0 0 0 > "$T/dice"; comprobar "todo a 0" 0 "a 0 en 2 entradas"\n',
                'dice 1 0 1 1 > "$T/dice"; comprobar "activado, como hasta DAY370" 1 "activado en el defender"\n',
                'dice 1 0 0 1 > "$T/dice"; comprobar "activado solo en una interfaz" 1 "conf/eth1/forwarding:1"\n',
                'dice 1 1 0 0 > "$T/dice"; comprobar "apagado, pero vuelve al arrancar" 1 "/etc/sysctl.conf"\n',
                'dice 0 0 0 0 > "$T/dice"; comprobar "sin el sniffer no hay medida" 3 "el sniffer no est\xe1 en marcha"\n',
                'dice 1 0 0 0 | sed \'$d\' > "$T/dice"; comprobar "una respuesta a medias" 3 "no contesta entero"\n',
                'printf \'sniffer=1\\npersistente=0\\nfin\\n\' > "$T/dice"; comprobar "un defender sin IPv6" 3 "no tiene IPv6"\n',
                'echo colgar > "$T/dice"; comprobar "un defender que no contesta" 3 "SIN MEDIDA"\n',
                '\n',
                'dice 1 0 0 0 > "$T/dice"\n',
                'mkdir -p "$T/repo/scripts/testing" "$T/repo/docs"\n',
                'cp -R "$R/scripts/emecas" "$T/repo/scripts/"\n',
                'cp "$R/scripts/testing/ipv6_sin_reenvio.sh" "$T/repo/scripts/testing/"\n',
                'cd "$T/repo" && git init -q . || exit 1\n',
                "echo 'net.ipv6.conf.all.forwarding=1' > docs/nota.txt; git add -A\n",
                'comprobar "en la documentaci\xf3n se puede nombrar" 0 "ning\xfan fichero del repo"\n',
                'echo \'system("sysctl -w net.ipv6.conf.all.forwarding=1");\' > a.cpp; git add a.cpp\n',
                'comprobar "un c\xf3digo que lo activa con sysctl" 1 "a.cpp:1"\n',
                'echo \'open("/proc/sys/net/ipv6/conf/eth1/forwarding", O_WRONLY);\' > a.cpp\n',
                'comprobar "o por /proc" 1 "a.cpp:1"\n',
                '\n',
                'echo "$((casos - fallos))/$casos casos"\n',
                '[ "$fallos" -eq 0 ]\n',
            ]),
        ]),
        'sniffer/src/userspace/dual_nic_manager.cpp': (
            'b57f558871eb8c6e1a3a8b4d7bd12afcaf058fb9fe78bb18e5808e0637a3e1c5',
            '3437738dc66966ba86c37aff61de35cdb822246497913e7528532f8d009d045a', [
            (133, 138, [
                '    // [IPV6-REENVIO-D371] el reenv\xedo IPv6 no se activa aqu\xed (ni se apaga si lo encendi\xf3 el administrador)\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d371_ipv6_reenvio.py 1')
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
