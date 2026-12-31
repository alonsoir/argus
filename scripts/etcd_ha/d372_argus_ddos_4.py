#!/usr/bin/env python3
# d372_argus_ddos_4.py - DAY372 (ARGUS-DDOS-D372 y RELOAD-VBOXSVC-D372). En la raiz del repo, sobre fix/d372-argus-ddos (commit 0ba3c4f5d):
#   python3 scripts/etcd_ha/d372_argus_ddos_4.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'tools/argus-ddos/argus_ddos.py': (
            'eaa7d46b563840368637598985ba3e1ac849ba862870af82e87ee9677465d0e5',
            'cebb6baf1661d95f70a7445afcb13c78f5162bba4aade3b7a75f0f507b1445c9', [
            (561, 562, [
                '        # en min\xfasculas tambi\xe9n vale (Alonso, DAY372): lo que protege de un descuido es teclear la IP despu\xe9s\n',
                '        r = (self.pregunta("  Escribe ACEPTAR o RECHAZAR: ") or "").upper()\n',
            ]),
            (566, 567, [
                '            self.di("  No se ha cambiado nada: hab\xeda que escribir ACEPTAR o RECHAZAR.")\n',
                '            self.di(f"  Para volver a intentarlo: sudo argus-ddos revisar {limpio(ip)}")\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos.py': (
            'a4f013f4c95aa601d8f6c75a24da1c25ac9b8bced2613aa89eb872a73f99cd4b',
            '4b3cccfa2c8101c9643a97e2434b8f973f3b0af9b7eef368f7a937745f142aa6', [
            (175, 175, [
                '    def test_en_minusculas_tambien_vale(self):\n',
                '        """DAY372: a Alonso le pas\xf3 en la primera prueba. Protege la IP tecleada, no las may\xfasculas."""\n',
                '        self.una()\n',
                '        self.assertEqual(self.orden("revisar", IP, teclea="acepto\\n"), 1)\n',
                '        self.assertIn(f"Para volver a intentarlo: sudo argus-ddos revisar {IP}", self.out)\n',
                '        self.assertEqual(self.orden("revisar", IP, teclea=f"aceptar\\n{IP}\\n"), 0)\n',
                '        self.assertEqual([r["accion"] for r in self.registro()], ["aceptar", "aceptar"])\n',
                '\n',
            ]),
            (177, 178, [
                '        for teclea in (f"ACEPTAR\\n{OTRA}\\n", "ACEPTAR\\n\\n", "ACEPTAR\\n", f"aceptar\\n{OTRA}\\n", f"acepto\\n{IP}\\n", f"si\\n{IP}\\n", "", f"RECHAZAR\\n{OTRA}\\n"):\n',
            ]),
        ]),
        'scripts/emecas/lab_reiniciar.sh': (
            '8730571448e83d0e1b343fc362d2d1d211ae438c5bf0b30cd9d188f93c31f3a1',
            'eb37a3f741d65df69796d3355019da5599964838f3b570bd5d113e211007780e', [
            (14, 14, [
                '# FUERA del EMECAS, despu\xe9s `make up`: con --no-provision no corren los aprovisionadores \xabalways\xbb y el Vault dev del\n',
                '# defender se queda parado (medido DAY372: el pipeline no arranca). En el EMECAS lo levantan los pasos siguientes.\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_argus_ddos_4.py 1')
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
