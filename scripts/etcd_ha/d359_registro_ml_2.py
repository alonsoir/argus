#!/usr/bin/env python3
"""d359_registro_ml_2.py - [CONFIG-REGISTRO-D359] test-config-resumen: el directorio del binario, el del Makefile segun PROFILE.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_registro_ml_2.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'Makefile',
  'antes': '31eb35afbf3cab00959fdfe0126d3ef6ca120163d44f16305e94523bd14cf685',
  'despues': '42093c14c393134b558e32f7771d850a363bb494f015a8a3f84c027959a41c58',
  'trozos': [(1062,
    ['\t@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh ml-detector"'],
    ['\t@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh ml-detector $(ML_DETECTOR_BUILD_DIR)"'])]},
 {'f': 'scripts/testing/config_resumen_vm.sh',
  'antes': '6ffdc390ee3438e969c118d79145c8a59a51af83c282e09a7a0a43c8d737ff35',
  'despues': 'ba94abe74477406cc597fa8f48dfad94253aa0611aaf576e8accd43654ebdd64',
  'trozos': [(7,
    ['# Uso: config_resumen_vm.sh ml-detector'],
    ['# Uso: config_resumen_vm.sh ml-detector <directorio del binario>   (el de make ml-detector-start, seg\xfan PROFILE)']),
   (9,
    ['COMP=${1:?uso: config_resumen_vm.sh ml-detector}'],
    ['COMP=${1:?uso: config_resumen_vm.sh <componente> <directorio del binario>}',
     'DIR=${2:?uso: config_resumen_vm.sh <componente> <directorio del binario>}']),
   (12,
    ['    DIR=/vagrant/ml-detector/build'],
    [])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_registro_ml_2.py")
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
