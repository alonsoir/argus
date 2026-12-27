#!/usr/bin/env python3
# flow_start_bronce.py - [FLOW-START-D369] DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001: comprueba en un bronce de aRGus que
# flow_start (columnas 6 y 7) es la hora del flujo y no la de cada paquete.
# El bronce tiene que ser de un solo arranque del pipeline (event_id lleva la hora MONOTONIC, que vuelve a empezar).
# Lo que debe cumplirse siempre: dos filas seguidas de la misma tupla (un sentido)
# separadas menos de la mitad de flow_table.idle_timeout_s, son del mismo flujo y llevan el mismo flow_start. La mitad,
# y no el tiempo entero, porque la limpieza mira el reloj y no la marca del paquete.
# Lo rompería sin ser un fallo: un tope active_timeout_s distinto de 0 (se rechaza: no se puede comprobar), un reinicio
# del sniffer dentro del fichero o un desalojo con la tabla llena.
# La hora de cada paquete sale de event_id (<mono_ns>_<xor>); las filas con otro event_id (sintéticas) no se miran.
# Una pasada: lineal.
# Uso: python3 -I scripts/flow_start_bronce.py --config sniffer/config/sniffer.json BRONCE
# Salida: una línea «[FLOW-START] filas=N otras=O tuplas=T pares=P partidos=X inicios=I».
# rc: 0 bien; 1 hay pares partidos; 3 ningún par que comparar; 2 uso o configuración; 4 no se puede leer.
import argparse
import csv
import json
import re
import sys

CAMPOS = 19
NS = 1000000000
ID_FLUJO = re.compile(r'^(\d+)_\d+$')


def leer_inactividad_ns(ruta):
    with open(ruta, encoding='utf-8') as f:
        tabla = json.load(f)['flow_table']
    idle, tope = tabla['idle_timeout_s'], tabla['active_timeout_s']
    if isinstance(idle, bool) or not isinstance(idle, int) or not 1 <= idle <= 86400:
        raise ValueError('flow_table.idle_timeout_s=%r: entero en [1, 86400]' % (idle,))
    if tope != 0:
        raise ValueError('flow_table.active_timeout_s=%r: con tope de duración no se puede comprobar' % (tope,))
    return idle * NS


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument('--config', required=True)
    ap.add_argument('bronce')
    try:
        a = ap.parse_args(argv)
    except SystemExit:
        return 2
    try:
        margen = leer_inactividad_ns(a.config) // 2
    except (OSError, ValueError, KeyError, TypeError) as e:
        print('[FLOW-START] FALLA: configuración %s: %s: %s' % (a.config, type(e).__name__, e))
        return 2
    ultima = {}
    filas = otras = pares = partidos = inicios = 0
    ejemplo = ''
    try:
        with open(a.bronce, encoding='utf-8', newline='') as ent:
            for f in csv.reader(ent):
                m = ID_FLUJO.match(f[2]) if len(f) == CAMPOS and f[1] == 'argus' else None
                if m is None or not (f[5].isdigit() and f[6].isdigit()):
                    otras += 1
                    continue
                filas += 1
                mono, inicio = int(m.group(1)), int(f[5]) * NS + int(f[6])
                tupla = (f[7], f[9], f[8], f[10], f[11])
                previa = ultima.get(tupla)
                ultima[tupla] = (mono, inicio)
                if previa is None:
                    inicios += 1
                    continue
                inicios += previa[1] != inicio
                if abs(mono - previa[0]) >= margen:
                    continue
                pares += 1
                if previa[1] != inicio:
                    partidos += 1
                    if not ejemplo:
                        ejemplo = '%s:%s > %s:%s %s: %d y %d ns' % (tupla + (previa[1], inicio))
    except (OSError, UnicodeDecodeError, csv.Error) as e:
        print('[FLOW-START] FALLA: %s: %s' % (a.bronce, e))
        return 4
    print('[FLOW-START] filas=%d otras=%d tuplas=%d pares=%d partidos=%d inicios=%d'
          % (filas, otras, len(ultima), pares, partidos, inicios))
    if partidos:
        print('[FLOW-START] FALLA: el mismo flujo con dos inicios; el primero, ' + ejemplo)
        return 1
    return 0 if pares else 3


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
