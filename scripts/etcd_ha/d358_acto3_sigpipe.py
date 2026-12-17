#!/usr/bin/env python3
"""d358_acto3_sigpipe.py - [SALUD-SIGPIPE-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001, parte 3.

salud() de vault_acto3.sh pide /health en una sola escritura y con SIGPIPE ignorada; su test, con el caso salud_corta.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_acto3_sigpipe.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import sys

FICHEROS = [{'antes': 'a0918ddc40fd8c119ef3e0aeddbcc5bb0c7aca1f58b700cb66122d49b3a3c412',
  'despues': '9b64f2b227fa71f7701bdf532b6275f2eb2bcde68f15e4b00933099e035ba95b',
  'f': 'scripts/testing/vault_acto3.sh',
  'trozos': [(54,
              ['salud() {  # sin herramientas de descarga: el /dev/tcp de bash',
               '  local l=""',
               '  exec 9<>"/dev/tcp/127.0.0.1/$puerto" || return 1',
               "  printf 'GET /health HTTP/1.0\\r\\nHost: 127.0.0.1\\r\\n\\r\\n' >&9"],
              ['# [SALUD-SIGPIPE-D358] La petición va en una sola escritura y con SIGPIPE ignorada. El printf de bash hace una escritura por',
               '# línea: si el otro lado cierra entre medias, SIGPIPE mataba el script con rc=141 y sin decir FALLA (medido DAY358).',
               'salud() (  # sin herramientas de descarga: el /dev/tcp de bash',
               "  trap '' PIPE",
               '  l=""',
               '  exec 9<>"/dev/tcp/127.0.0.1/$puerto" || exit 1',
               "  cat <<< $'GET /health HTTP/1.0\\r\\nHost: 127.0.0.1\\r\\n\\r' >&9   # <<< añade el \\n final"]),
             (59, ['  exec 9<&- 9>&-'], []),
             (61, ['}'], [')'])]},
 {'antes': '81f22d6efb051c8ae1e6bf725309c8fefbd08026b15d3475dfeab96317450dc8',
  'despues': '7bdbd29b62d8484e6f7fe8c0cd4484735cbf0777013ef8f9610940322aff2562',
  'f': 'scripts/testing/test_vault_acto3.sh',
  'trozos': [(22, ['import hashlib, os, signal, socket, sys, threading, time'], ['import hashlib, os, signal, socket, struct, sys, threading, time']),
             (55,
              ['        c, _ = s.accept(); c.recv(1000)'],
              ['        c, _ = s.accept()',
               '        if MODO == "salud_corta":  # corta sin leer ni contestar (RST): el script debe decir FALLA, no morir de SIGPIPE',
               '            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close(); continue',
               '        p = b""',
               '        while b"\\r\\n\\r\\n" not in p:  # la petición entera, como el etcd-server de verdad, antes de contestar y cerrar',
               '            q = c.recv(1000)',
               '            if not q: break',
               '            p += q']),
             (73,
              [],
              ['# para salud_corta: la petición sale 0,3 s después de conectar, con el corte ya recibido. Sin esto, la muerte por SIGPIPE',
               '# solo se ve unas pocas veces de cada mil (medido DAY358).',
               'echo "set -T; trap \'[[ \\$BASH_COMMAND == *\\"GET /health\\"* ]] && sleep 0.3\' DEBUG" > "$T/tarde.sh"']),
             (93, [], ['BASH_ENV=$T/tarde.sh caso salud_corta 1 "FALLA F2 /health"'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d358_acto3_sigpipe.py")
    escribir = []
    for x in FICHEROS:
        try:
            with open(x["f"], "rb") as g:
                b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        if hashlib.sha256(b).hexdigest() != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s no llega al sha256 esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n, x["despues"]))
    for f, n, d in escribir:
        with open(f, "r+b") as g:
            g.write(n)
            g.truncate()
        print(d, "", f)
    print("OK: %d ficheros" % len(escribir))


main()
