#!/usr/bin/env python3
# d369_plano_control.py - DAY369 [PLANO-CONTROL-D369]. Uso, en la raiz del repo: python3 scripts/etcd_ha/d369_plano_control.py 1|2
#   1: el detector de test-plano-control no confunde argus-etcd.sha256 con la VM   2: test-plano-control, en el EMECAS
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'scripts/etcd_ha/test_plano_control.py': (
            '4b7797f8b4af1de7d918b0d69c33d258a3899df54f482018a53db0f502c7c67a',
            'f72ff587f223600111a1911a4396022119f4d00c6e9c7127748277342d18863d', [
            (39, 40, [
                '    r"|argus-etcd(?![\\w-]|\\.sha256\\b)"  # la marca de etcd_instalar.sh, argus-etcd.sha256, no es la VM\n',
            ]),
            (61, 61, [
                "    'el agente sigue en el grupo argus-etcd.',\n",
            ]),
            (76, 76, [
                "    '  local marca=/usr/local/lib/argus-etcd.sha256',\n",
            ]),
        ]),
    },
    '2': {
        'Makefile': (
            '40043320f715e23f21e30d28252e003fa55bd136db9a226bfe78c8390ff41c77',
            'e65731c7f95bbba9f2634656a1bc1e21f1aa39929815467f78f306bde8a3ba32', [
            (1473, 1473, [
                '\t@$(EMECAS_PASO) test-plano-control -- $(MAKE) test-plano-control\n',
            ]),
            (2836, 2836, [
                '# En el EMECAS desde DAY369: estuvo en rojo desde DAY334 sin que nadie lo viera (DEBT-TEST-PLANO-CONTROL-ROJO-001).\n',
            ]),
        ]),
    },

}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d369_plano_control.py 1|2')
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
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
