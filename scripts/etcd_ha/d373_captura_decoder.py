#!/usr/bin/env python3
# d373_captura_decoder.py - DAY373 (CAPTURA-IPV6-D373). En la raiz del repo, rama fix/d373-captura-ipv6, despues de d373_captura_ipv6.py:
#   python3 scripts/etcd_ha/d373_captura_decoder.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'provisioning/wazuh/argus/decoders/argus_decoders.xml': (
            'f5a945ff5abe5e38a6b78fda48bb8a8e819e983c1e1836916aa5ffdc8573d388',
            'b5d4d2abd745ded1587b3d5165c10e931be367a9d3b8cabb54eef8fa9ee677bf', [
            (34, 34, [
                '<!-- con dos hijos hace falta prematch: Wazuh se queda con el primero que no lo tenga, case o no su regex (decoder.c, 4.14.10) -->\n',
            ]),
            (36, 36, [
                '  <prematch>^[APLICAR-CONFIG] </prematch>\n',
            ]),
            (42, 43, [
                '  <prematch>^[CAPTURA-IPV6] </prematch>\n',
                '  <regex>comp=(\\S+) tarjeta=(\\S+) captura=(\\S+) </regex>\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_captura_decoder.py 1')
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
