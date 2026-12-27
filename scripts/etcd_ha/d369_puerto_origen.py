#!/usr/bin/env python3
# d369_puerto_origen.py - DAY369. Ve aRGus un paquete segun su puerto de ORIGEN? Prueba propia del lab, trafico inocuo.
#   enviar (client, root): 50 UDP de 8 bytes a 192.168.100.1:39369 desde el puerto 22 y 50 desde el 10022, alternados
#   contar (Mac, solo lee): filas de aRGus en el bronce con ese destino, por puerto de origen; ficheros por stdin
import socket
import sys
import time

DESTINO, PUERTO, ORIGENES, N = "192.168.100.1", 39369, (22, 10022), 50


def enviar():
    socks = {}
    for p in ORIGENES:
        socks[p] = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        socks[p].bind(("192.168.100.50", p))
    enviados = dict.fromkeys(ORIGENES, 0)
    for _ in range(N):
        for p, s in socks.items():
            try:
                s.sendto(b"argus369", (DESTINO, PUERTO))
                enviados[p] += 1
            except OSError as e:  # un ICMP de puerto cerrado del envio anterior: se repite una vez
                s.sendto(b"argus369", (DESTINO, PUERTO))
                enviados[p] += 1
                del e
            time.sleep(0.05)
    print("[PUERTO-ORIGEN] enviados " + " ".join("desde_%d=%d" % x for x in enviados.items()))


def contar():
    vistas, ficheros = dict.fromkeys(ORIGENES, 0), 0
    for ruta in sys.stdin.read().split("\n"):
        if not ruta:
            continue
        ficheros += 1
        with open(ruta, encoding="utf-8", errors="replace") as f:
            for l in f:
                c = l.split(",")
                if len(c) >= 19 and c[1] == "argus" and c[10] == str(PUERTO) and c[9].isdigit() and int(c[9]) in vistas:
                    vistas[int(c[9])] += 1
    print("[PUERTO-ORIGEN] ficheros=%d vistas " % ficheros + " ".join("desde_%d=%d" % x for x in vistas.items()))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("enviar", "contar"):
        sys.exit("uso: d369_puerto_origen.py enviar|contar")
    enviar() if sys.argv[1] == "enviar" else contar()
