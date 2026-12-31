#!/usr/bin/env python3
# d373_aviso_tocado.py - DAY373 (AVISO-DESTINO-D373). En la raiz del repo, rama fix/d373-aviso-destino, despues de d373_aviso_cartel.py:
#   python3 scripts/etcd_ha/d373_aviso_tocado.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'provisioning/vigilancia/90-argus-aviso': (
            '8246d5fe0287349d9016ceec9eb5f786789de92ca5e5248a57f18cc93ffd9176',
            '73b43ce74198346dcd592733e28b98ada2db50e9699762f15b539afe9f50959c', [
            (4, 4, [
                'T="LOS AVISOS URGENTES DE aRGus NO LE LLEGAN A NADIE"\n',
                'Q="Si pasa algo grave, nadie se va a enterar"\n',
            ]),
            (11, 11, [
                '  borrado|cambiado)\n',
                '    T="HAN TOCADO EL WEBHOOK DE LOS AVISOS URGENTES DE aRGus"\n',
                '    Q="En cuanto se reinicie argus-aviso, dejar\xe1n de llegar a donde llegaban.\\n  Si no has sido t\xfa, tr\xe1talo como una intrusi\xf3n: sudo journalctl _COMM=sudo --since -1d"\n',
                '    M="han $M el fichero /etc/argus-vigilancia/discord.webhook";;\n',
            ]),
            (13, 15, [
                'printf \'\\n  \\033[1;41;97m  %s  \\033[0m\\n\' "$T"\n',
                'printf \'  Motivo: %s.\\n  %b.\\n  Para arreglarlo,\\n  en esta m\xe1quina (%s, la del wazuh-manager), no en otra:\\n\\n\' "$M" "$Q" "$(uname -n)"\n',
            ]),
        ]),
        'scripts/vigilancia/argus_aviso.py': (
            '80c5b7bbe04db49a4971e05a66fe1d0e3b8248e63af77ec5fea0f3e89f188d3e',
            '81349e31a946b454fadd004d4dfddda027d7dadee2b7876ea6f6997544c59625', [
            (431, 432, [
                '        self.escrito = self.tocado = None\n',
            ]),
            (453, 453, [
                '        self.tocado = que  # el servicio sigue avisando por el de antes hasta que se reinicie: el cartel lo dice\n',
            ]),
            (456, 457, [
                '                 + ("Este puede ser el \xfaltimo mensaje que llega: en cuanto se reinicie el servicio, este canal deja de recibir avisos."\n',
                '                    if que == "borrado" else "En cuanto se reinicie el servicio, ir\xe1n a otro sitio y no a este canal.") +\n',
            ]),
            (487, 488, [
                '        publico = motivo or self.tocado or "discord"\n',
                '        if self.publico and self.escrito != publico:\n',
            ]),
            (490, 491, [
                '                    f.write(publico + "\\n")\n',
            ]),
            (493, 494, [
                '                self.escrito = publico\n',
            ]),
        ]),
        'scripts/vigilancia/test_argus_aviso.py': (
            '8d625dbfacaf04645f6920e1dfa7550a3e5ad79e6b650ac0e993016d7a2aa452',
            '681879a972ab1c967c450460cadfe27709bc57a577b75d29a35adb99a7fd50fa', [
            (360, 361, [
                '        for x in ("han borrado el webhook", "puede ser el \xfaltimo mensaje", "Si has sido t\xfa", "sudo journalctl _COMM=sudo", "UTC"):\n',
            ]),
            (363, 363, [
                '        self.assertEqual(self.publico(), "borrado\\n")  # y el cartel de entrada, mientras no se reinicie\n',
                '        self.escribe(alerta()); s.vuelta()\n',
                '        self.assertEqual(len(self.textos()), 2)  # el servicio a\xfan recuerda el webhook: por eso \xabpuede ser\xbb\n',
            ]),
            (369, 370, [
                '        self.assertIn("ir\xe1n a otro sitio", self.textos()[0])\n',
            ]),
            (394, 395, [
                '                               ("formato", "no vale"), ("borrado", "han borrado el fichero"), ("cambiado", "han cambiado el fichero"), (None, "no est\xe1 en marcha")):\n',
            ]),
            (403, 404, [
                '            self.assertEqual("NO LE LLEGAN A NADIE" in s, texto is not None and escrito not in ("borrado", "cambiado"), escrito)\n',
                '            self.assertEqual("HAN TOCADO EL WEBHOOK" in s, escrito in ("borrado", "cambiado"), escrito)\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_aviso_tocado.py 1')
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
