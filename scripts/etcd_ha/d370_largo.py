#!/usr/bin/env python3
# d370_largo.py - DAY370. Uso, en la raiz del repo y sobre fix/d369-sniffer-sin-analizar: python3 scripts/etcd_ha/d370_largo.py 1|2
#   1: la longitud del paquete, sin las etiquetas (TRAMAS-LARGO-D370)   2: la linea [SIN-ANALIZAR], con msg= como las demas
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'sniffer/src/kernel/sniffer.bpf.c': (
            '04c2798263311e5acff2c44af7af85464fd05d48319447b13e54809e46702808',
            '0be99916af4c779c949b68a9ac9a6461dcccd5b1d1d56ff8c0edc84cf4e9cf44', [
            (250, 250, [
                '    /* [TRAMAS-LARGO-D370] longitud de la trama sin sus etiquetas: el mismo paquete mide lo mismo las quite o no la tarjeta */\n',
                '    __u32 largo = (__u32)(data_end - ip_start) + ETH_HLEN;\n',
                '\n',
            ]),
            (265, 266, [
                '        __u64 wlen = largo;\n',
            ]),
            (307, 308, [
                '    event->packet_len = largo;\n',
            ]),
        ]),
        'sniffer/tests/test_tramas_visibles.cpp': (
            'a736257c68a33c4f23ddb4f0fefa0206f3da2d32fe80b74fe0a86509d9c5d97d',
            '3f41f4fc9ce758be59435d32955988b8fe3b3c55bea829cc14fcdae9fa852b1c', [
            (8, 9, [
                '//     control de nivel 2 (ARP, LLDP, 802.3) o sin analizar. Con todos los tipos de Ethernet, y con cabeceras IP imposibles;\n',
                '//   6 [TRAMAS-LARGO-D370] la longitud del evento (en 1) y los bytes de ddos_victims no cuentan las etiquetas.\n',
            ]),
            (103, 104, [
                '        const size_t largo = 14 + 20 + (proto == 6 ? 20 : 8) + carga;  // [TRAMAS-LARGO-D370] sin las etiquetas\n',
                '        return visto.eventos == 1 && e.packet_len == largo && e.protocol == proto && e.src_ip == 0xC6336407u && e.dst_ip == 0xC6336409u &&\n',
            ]),
            (142, 142, [
                '    struct Contado {\n',
                '        uint64_t paquetes, bytes;\n',
                '    };\n',
            ]),
            (146, 148, [
                '        Contado v{0, 0};\n',
                '        return bpf_map_lookup_elem(fd("ddos_victims"), &k, &v) == 0 ? v : Contado{0, 0};\n',
            ]),
            (160, 161, [
                '            const Contado antes = victima(proto);\n',
            ]),
            (162, 163, [
                '            const Contado ahora = victima(proto);\n',
                '            comprueba(ahora.paquetes == antes.paquetes + 1, "3 " + pr + nombre + ": contado una vez en ddos_victims");\n',
                '            comprueba(ahora.bytes == antes.bytes + trama({}, proto).size(), "6 " + pr + nombre + ": los bytes del paquete sin etiquetas");\n',
            ]),
        ]),
    },
    '2': {
        'sniffer/include/sin_analizar.hpp': (
            '6ea8b38009450cf1983bb872f8834f380b54220824369e71d103827afc09fc60',
            'a895d595f42b4960bc1de5b8d5a235b286abe418ce9bcbabbdc7b03424619c10', [
            (30, 31, [
                '               " msg=\\"han pasado tramas que el sniffer no analiza: ese tr\xe1fico no est\xe1 vigilado\\"";\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d370_largo.py 1|2')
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
