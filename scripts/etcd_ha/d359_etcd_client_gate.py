#!/usr/bin/env python3
"""d359_etcd_client_gate.py - test-libs (y con el, EMECAS) lanza los 5 tests de etcd-client, no solo test_hmac_client [ETCD-CLIENTE-GATE-D359]

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_etcd_client_gate.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'Makefile',
  'antes': 'f1f299670cbfffec7b49cb61aceeeacb5183e795838d085cf1c8b52198426e0d',
  'despues': '3ba98a09205d26c2ef9f1b18c5f96dbc7615fbbfed25552252bfc9d2669fba43',
  'trozos': [(1230,
    ['\t@echo "Testing etcd-client (HMAC only)..."',
     '\t@vagrant ssh -c "cd /vagrant/etcd-client/build/tests && ./test_hmac_client"'],
    ['\t@echo "Testing etcd-client..."',
     '\t@$(MAKE) etcd-client-test  # [ETCD-CLIENTE-GATE-D359] los 5, tambi\xe9n el transporte mTLS y el lector del bloque etcd'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_etcd_client_gate.py")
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
