#!/usr/bin/env python3
# d373_aviso_cartel.py - DAY373 (AVISO-DESTINO-D373). En la raiz del repo, rama fix/d373-aviso-destino, despues de d373_aviso_destino.py:
#   python3 scripts/etcd_ha/d373_aviso_cartel.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'provisioning/vigilancia/90-argus-aviso': (
            '956952338ad008bd555078fe492e915e56b133196daf5d7b9fc1d456beef605a',
            '8246d5fe0287349d9016ceec9eb5f786789de92ca5e5248a57f18cc93ffd9176', [
            (14, 15, [
                'printf \'  Motivo: %s.\\n  Si pasa algo grave, nadie se va a enterar. Para arreglarlo,\\n  en esta m\xe1quina (%s, la del wazuh-manager), no en otra:\\n\\n\' "$M" "$(uname -n)"\n',
            ]),
        ]),
        'scripts/vigilancia/test_argus_aviso.py': (
            'f9b7b63106caca05bf6b6164a2fd0caaa39320d534fb282de3291739710e2d92',
            '8d625dbfacaf04645f6920e1dfa7550a3e5ad79e6b650ac0e993016d7a2aa452', [
            (405, 405, [
                '            self.assertEqual(f"en esta m\xe1quina ({os.uname().nodename}, " in s, texto is not None)  # la orden solo existe aqu\xed\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_aviso_cartel.py 1')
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
