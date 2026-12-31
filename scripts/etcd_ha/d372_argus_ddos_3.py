#!/usr/bin/env python3
# d372_argus_ddos_3.py - DAY372 (ARGUS-DDOS-D372). En la raiz del repo, sobre fix/d372-argus-ddos con d372_argus_ddos_2.py aplicado:
#   python3 scripts/etcd_ha/d372_argus_ddos_3.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'tools/argus-ddos/argus_ddos.py': (
            'ea3a286b422de1a42ae5f1dc4c0aa09b0249847de90e8bcb6a838831de6f0abd',
            'eaa7d46b563840368637598985ba3e1ac849ba862870af82e87ee9677465d0e5', [
            (269, 269, [
                'EN_PANTALLA = 50  # en revisar, para que la pregunta no se pierda; mirar los ense\xf1a todos\n',
            ]),
            (366, 367, [
                '    return {"ip": limpio(ip), "proto": proto, "equipos": len(lista), "origenes": lista, "eventos_de_otros": otros, "ataque": round(ataque, 1),\n',
            ]),
            (500, 501, [
                '            self._ensenar(c, None)\n',
            ]),
            (510, 511, [
                '    def _ensenar(self, clave, tope=EN_PANTALLA):\n',
            ]),
            (524, 526, [
                '        for o in i["origenes"][:tope]:\n',
                '            parte = f"{o[\'parte\']:.0f}" if o["parte"] >= 1 else "<1"\n',
                '            self.di(f"    {o[\'ip\']:<15} {parte:>4} %   {o[\'servicio\']}   {\'de tu red\' if o[\'de_tu_red\'] else \'DE FUERA DE TU RED\'}"\n',
            ]),
            (529, 531, [
                '        if tope and i["equipos"] > tope:\n',
                '            self.di(f"    y {i[\'equipos\'] - tope} m\xe1s. La lista entera: sudo argus-ddos mirar {i[\'ip\']} | less")\n',
                '        if i["eventos_de_otros"]:\n',
                '            self.di(f"    y m\xe1s equipos que ya no caben: {i[\'eventos_de_otros\']} eventos")\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos.py': (
            'fdc47baa0935e238ff479a4d2cddda8617f1a2ff77db933468569b566ddc4495',
            'a4f013f4c95aa601d8f6c75a24da1c25ac9b8bced2613aa89eb872a73f99cd4b', [
            (293, 293, [
                '    def test_se_ven_todos(self):\n',
                '        """Decisi\xf3n de Alonso DAY372: todas las IP. revisar ense\xf1a 50 y dice c\xf3mo ver el resto."""\n',
                '        self.una()\n',
                '        self.bronce_de((1000, "10.2.0.0", 0, 5, 9, IP, 6), *((1, f"10.1.0.{k}", 0, 5, 9, IP, 6) for k in range(60)))\n',
                '        self.orden("mirar", IP)\n',
                '        self.assertEqual(len(re.findall(r"^    10\\.[12]\\.0\\.\\d+ +(?:94|<1) %", self.out, re.M)), 61)\n',
                '        self.orden("revisar", IP)\n',
                '        self.assertEqual(len(re.findall(r"^    10\\.[12]\\.0\\.\\d+ ", self.out, re.M)), 50)\n',
                '        self.assertIn(f"y 11 m\xe1s. La lista entera: sudo argus-ddos mirar {IP} | less", self.out)\n',
                '        self.orden("mirar", IP, "--json")\n',
                '        self.assertEqual(len(json.loads(self.out)["pendiente"][0]["origenes"]), 61)\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_argus_ddos_3.py 1')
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
