#!/usr/bin/env python3
# d371_accept_ra.py - DAY371 (IPV6-REENVIO-D371). En la raiz del repo, sobre fix/d371-ipv6-reenvio con d371_ipv6_reenvio.py 1:
#   python3 scripts/etcd_ha/d371_accept_ra.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Vagrantfile': (
            'e51d7b51f0149bc8b12b31083f5d967e41b170122732c99a64f413414de6b76e',
            '82ad154c4f7a496f0e54f7e1336cecfa0fac353eb0bf3b8a3d3ea137a7f6019d', [
            (318, 319, [
                '      # [IPV6-REENVIO-D371] solo IPv4: aRGus no activa el reenv\xedo IPv6. Sin reenv\xedo, Linux aceptar\xeda los anuncios de\n',
                '      # router: en las interfaces de captura, no (nadie de la red le da al defender una direcci\xf3n ni una ruta)\n',
                '      for IFACE in eth1 eth2; do\n',
                '        sysctl -w net.ipv6.conf.$IFACE.accept_ra=0\n',
                '        grep -q "^net.ipv6.conf.$IFACE.accept_ra=0$" /etc/sysctl.conf || echo "net.ipv6.conf.$IFACE.accept_ra=0" >> /etc/sysctl.conf\n',
                '      done\n',
            ]),
        ]),
        'scripts/testing/ipv6_sin_reenvio.sh': (
            '04d192b30cc64ce708fa0f4c8b521395f9eb01f0bbaa679078760d8ed80bbfeb',
            '54cf435e89ff04d3db280c69442f9224f322d1e69ee7b09e77a9fd5f07b4640c', [
            (3, 4, [
                '#   2. en el defender, con el sniffer en marcha, est\xe1 a 0 en todas las interfaces y no queda en /etc/sysctl.conf; y las\n',
                '#      interfaces de captura (deployment en sniffer.json) no aceptan anuncios de router, tampoco tras un reinicio.\n',
            ]),
            (11, 11, [
                "IFACES=$(python3 -I -c '\n",
                'import json, re\n',
                'd = json.load(open("sniffer/config/sniffer.json", encoding="utf-8"))["deployment"]\n',
                'n = [d[k]["name"] for k in ("host_interface", "gateway_interface")]\n',
                'assert all(re.fullmatch(r"[A-Za-z0-9_-]{1,15}", x) for x in n)\n',
                'print(*n)\' 2>/dev/null) || { echo "\u274c ipv6-sin-reenvio: sniffer.json no da las interfaces de captura"; exit 3; }\n',
                '\n',
            ]),
            (17, 18, [
                'salida=$(perl scripts/emecas/con_limite.pl "$LIM" "$VAGRANT" ssh defender -c \'echo sniffer=$(pgrep -x -c sniffer); echo persistente=$(grep -c "^net.ipv6.*forwarding *= *[1-9]" /etc/sysctl.conf); grep -H . /proc/sys/net/ipv6/conf/*/forwarding /proc/sys/net/ipv6/conf/*/accept_ra; grep "^net.ipv6.conf.*accept_ra=" /etc/sysctl.conf; echo fin\' < /dev/null 2>/dev/null | tr -d \'\\r\')\n',
            ]),
            (25, 25, [
                'for i in $IFACES; do\n',
                '  printf \'%s\\n\' "$salida" | grep -qF "/conf/$i/accept_ra:0" || { echo "\u274c ipv6-sin-reenvio: $i acepta anuncios de router"; exit 1; }\n',
                '  printf \'%s\\n\' "$salida" | grep -qx "net.ipv6.conf.$i.accept_ra=0" || { echo "\u274c ipv6-sin-reenvio: $i los aceptar\xeda al reiniciar (falta en /etc/sysctl.conf)"; exit 1; }\n',
                'done\n',
                'echo "PASA  defender: $IFACES no aceptan anuncios de router, tampoco tras un reinicio"\n',
            ]),
        ]),
        'scripts/testing/test_ipv6_sin_reenvio.sh': (
            'cabc2f3414fc5e767d2731e431f45c3613e1269f73f84f43ffdde28df029b7af',
            '576b292d45c5522f512a656651d92f6c992cd75c8791f37fc19c2f54e07c89d8', [
            (20, 21, [
                'dice() {  # sniffer persistente all eth1 [accept_ra_eth2] [persistente_eth2]\n',
            ]),
            (23, 23, [
                '  printf \'/proc/sys/net/ipv6/conf/%s/accept_ra:%s\\r\\n\' eth1 0 eth2 "${5:-0}"\n',
                '  printf \'net.ipv6.conf.%s.accept_ra=%s\\r\\n\' eth1 0 eth2 "${6:-0}"\n',
            ]),
            (35, 35, [
                'dice 1 0 0 0 > "$T/dice"; comprobar "sin anuncios de router" 0 "eth1 eth2 no aceptan"\n',
                'dice 1 0 0 0 1 > "$T/dice"; comprobar "una interfaz los acepta" 1 "eth2 acepta anuncios"\n',
                'dice 1 0 0 0 0 1 > "$T/dice"; comprobar "los aceptar\xeda al reiniciar" 1 "eth2 los aceptar\xeda"\n',
            ]),
            (41, 42, [
                'mkdir -p "$T/repo/scripts/testing" "$T/repo/docs" "$T/repo/sniffer/config"\n',
                'cp "$R/sniffer/config/sniffer.json" "$T/repo/sniffer/config/"\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d371_accept_ra.py 1')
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
