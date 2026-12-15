#!/usr/bin/env python3
"""d357_cron_reinicio.py - fuera el cron de 72 h que reiniciaba ml-detector (DAY30).

Quita del Vagrantfile el provisionador configure-cron-restart y baja a 25 el minimo de arranques de test_ruta_config.py.
El script scripts/restart_ml_defender.sh se borra aparte, con git rm.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_cron_reinicio.py
Comprueba el sha256 de partida de cada fichero, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'Vagrantfile', "antes": '2f4b6b5b5ff5e640fcb80253315dfdf5b3682757bd4a6096cc75f1a2d9af55f9', "despues": 'ffc9560bdc0e781baaf1a431462b833af6d92c589c4b0f1c800f01ac18d57591',
         "trozos": [
             (868, [
                 '    # \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550',
                 '    # Provisioning: Cron restart every 72h (memory leak mitigation)',
                 '    # \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550',
                 '    defender.vm.provision "shell", name: "configure-cron-restart", run: "once", inline: <<-CRON',
                 '      echo "\u23f0 Configurando cron para restart autom\xe1tico cada 72h..."',
                 '      CRON_ENTRY="0 3 */3 * * /vagrant/scripts/restart_ml_defender.sh"',
                 '      if ! crontab -u vagrant -l 2>/dev/null | grep -q "restart_ml_defender"; then',
                 '        (crontab -u vagrant -l 2>/dev/null; echo "# ML Defender restart every 72h (memory leak mitigation)") | crontab -u vagrant -',
                 '        (crontab -u vagrant -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -u vagrant -',
                 '        echo "\u2705 Cron configurado: Restart cada 3 d\xedas a las 3:00 AM"',
                 '      else',
                 '        echo "\u2705 Cron ya configurado"',
                 '      fi',
                 '      crontab -u vagrant -l',
                 '    CRON',
                 '',
             ], [
             ]),
         ]},
        {"f": 'scripts/testing/test_ruta_config.py', "antes": '200a9e2a8483cfcf94fe766affdfc64be8c8b4e214507b63789049a946ab0c74', "despues": '068f8f37ee518a18e5d68f9e36b02c56ec352c3db629f0ed814682419ca5349c',
         "trozos": [
             (28, [
                 'MINIMO = 26',
             ], [
                 'MINIMO = 25',
             ]),
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[1]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: %d ficheros" % len(escribir))


if __name__ == "__main__":
    main()
