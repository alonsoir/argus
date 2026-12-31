#!/usr/bin/env python3
# d372_niveles_test.py - DAY372 (DDOS-NIVELES-D371). En la raiz del repo, sobre fix/d371-ddos-niveles:
#   python3 scripts/etcd_ha/d372_niveles_test.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'sniffer/tests/test_ddos_victim_board.cpp': (
            '2709b01809dda5394bfa643acb166f72d29e4875e389c1cd379f493acd54acbd',
            '1417fe008b9c2c3e54e6c3a0240e05096977e54d100591b0df13dedb5ef07a9f', [
            (709, 709, [
                '        // Al lado y renombrado, como argus-ddos: inodo nuevo. Reescrito en su sitio, con el mismo tamano y en el mismo tic del\n',
                '        // kernel (4 ms en la VM), la huella no cambia y el sniffer no puede verlo: asi fallaba en DAY372.\n',
            ]),
            (710, 710, [
                '            const std::string tmp = ruta + ".tmp";\n',
            ]),
            (711, 712, [
                '                std::ofstream o(tmp, std::ios::trunc);\n',
            ]),
            (714, 715, [
                '            ::chmod(tmp.c_str(), modo);\n',
                '            std::filesystem::rename(tmp, ruta);\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_niveles_test.py 1')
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
