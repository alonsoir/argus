#!/usr/bin/env python3
# d374_gtest_debian.py - DAY374 (GTEST-DEBIAN-D374). En la raiz del repo, rama fix/d374-gtest-debian, sobre fix/d374-halt-seguro:
#   python3 scripts/etcd_ha/d374_gtest_debian.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'etcd-server/CMakeLists.txt': (
            'cb759e329d5bfbc9619379dde5408cd9b932a3651b5683015f4d263b76aac6d4',
            '102ddafc063977f27f884fd49e50db5c9912afb864f67cd3d6ad719af564e620', [
            (256, 256, [
                '# [GTEST-DEBIAN-D374] solo el de Debian: si falta, error; no se baja de GitHub al compilar\n',
            ]),
            (257, 267, [
                'if(BUILD_TESTS AND NOT GTest_FOUND)\n',
                '    message(FATAL_ERROR "GoogleTest not found. Install: sudo apt-get install libgtest-dev libgmock-dev")\n',
            ]),
        ]),
        'firewall-acl-agent/CMakeLists.txt': (
            '7cd0d965021e00159f082c1585073d71889fc742539c61d4a1a2a4bbdb05d243',
            '504539f28123dc60846cc866c8d7829f99145a912094fc435ae1dbcb7e6e76ca', [
            (336, 336, [
                '    # [GTEST-DEBIAN-D374] solo el de Debian: si falta, error; no se baja de GitHub al compilar\n',
            ]),
            (338, 346, [
                '        message(FATAL_ERROR "GoogleTest not found. Install: sudo apt-get install libgtest-dev libgmock-dev")\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d374_gtest_debian.py 1')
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
