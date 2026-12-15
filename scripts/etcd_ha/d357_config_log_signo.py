#!/usr/bin/env python3
"""d357_config_log_signo.py - [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2 (sniffer y ml-detector).

config_log.hpp compila con -Wsign-conversion (los avisos de ml-detector) y test_ruta_config lo comprueba.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_config_log_signo.py
Comprueba el sha256 de partida de cada fichero, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'common/include/argus/config_log.hpp', "antes": 'd156ac9aa51d9f2e2f380f7dedc30b15c4a40a81ab028578abb685372a593a45', "despues": '3d0c20b4059219878851202fc8afd305bae872cb9eacbdc4b7479b0ded240971',
         "trozos": [
             (39, [
                 '    for (const unsigned char c : v) {',
             ], [
                 '    for (const char ch : v) {',
                 '        const auto c = static_cast<unsigned char>(ch);  // expl\xedcito: ml-detector compila con -Wsign-conversion [D357]',
             ]),
             (50, [
                 '    for (const unsigned char c : v) {',
             ], [
                 '    for (const char ch : v) {',
                 '        const auto c = static_cast<unsigned char>(ch);',
             ]),
             (63, [
                 '                    s += static_cast<char>(c);',
             ], [
                 '                    s += ch;',
             ]),
         ]},
        {"f": 'firewall-acl-agent/CMakeLists.txt', "antes": '7df43040a466764e800010168d30dd818bd493be5da21a5578ff17f858081cd0', "despues": '89ba1f3eceab10e11ad2c9ed40f861ff884d4c46520cbebaaa56a7bb5a02ae57',
         "trozos": [
             (505, [
             ], [
                 '    # los avisos m\xe1s estrictos de los componentes que la incluyen (ml-detector): el 1.er build de DAY357 cay\xf3 en',
                 '    # ml-detector por un -Wsign-conversion de config_log.hpp que los tests del firewall no ve\xedan',
                 '    target_compile_options(test_ruta_config PRIVATE -Wconversion -Wsign-conversion)',
             ]),
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[1]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: %d ficheros" % len(escribir))


if __name__ == "__main__":
    main()
