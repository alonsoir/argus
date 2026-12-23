#!/usr/bin/env python3
# d364_cache_debian_2.py - cache-debian-sembrar sin usar la red [D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "0ac11c7a207c6c9c353fd1308e963a23a6efee705b0ab214fc8ce8caff97605e",
"llegada": "f839c31048edee8e6ef01b9e26ba78e104f642a9a858b4385712a9c77c2b4d60",
"anclas": [
[
"# scripts/emecas/cache_debian.sh. El EMECAS no la vac\u00eda.\n#   cache-debian-vaciar   la vac\u00eda: al subir argus_debian_snapshot (los de la fecha vieja sobran) o para probar sin cach\u00e9\n#   cache-debian-sembrar  la llena con lo que ya tienen las VMs encendidas, sin bajar nada\n#   test-cache-debian     (defender) la comprobaci\u00f3n, con ficheros de juguete: tambi\u00e9n que rechaza un paquete manipulado\n.PHONY: cache-debian-vaciar cache-debian-sembrar test-cache-debian\n",
"# scripts/emecas/cache_debian.sh. El EMECAS no la vac\u00eda.\n#   cache-debian-vaciar   la vac\u00eda: al subir argus_debian_snapshot (los de la fecha vieja sobran) o para probar sin cach\u00e9\n#   cache-debian-sembrar  la llena con lo que ya tienen las VMs encendidas, sin usar la red\n#   test-cache-debian     (defender) la comprobaci\u00f3n, con ficheros de juguete: tambi\u00e9n que rechaza un paquete manipulado\n.PHONY: cache-debian-vaciar cache-debian-sembrar test-cache-debian\n"
],
[
"cache-debian-sembrar:\n\t@for v in $(CACHE_DEBIAN_VMS); do echo \"\u2500\u2500 $$v\"; \\\n\t  vagrant ssh $$v -c \"sudo bash /vagrant/scripts/emecas/cache_debian.sh instalar /vagrant/dist/cache-debian && sudo apt-get update -qq && sudo bash /vagrant/scripts/emecas/cache_debian.sh recoger /vagrant/dist/cache-debian\" < /dev/null || exit 1; \\\n\tdone\n\t@echo \"[CACHE-DEBIAN-D364] $$(find dist/cache-debian -name '*.deb' | wc -l | tr -d ' ') paquetes, $$(du -sh dist/cache-debian | cut -f1)\"\n",
"cache-debian-sembrar:\n\t@for v in $(CACHE_DEBIAN_VMS); do echo \"\u2500\u2500 $$v\"; \\\n\t  vagrant ssh $$v -c \"sudo bash /vagrant/scripts/emecas/cache_debian.sh instalar /vagrant/dist/cache-debian && sudo bash /vagrant/scripts/emecas/cache_debian.sh recoger /vagrant/dist/cache-debian\" < /dev/null || exit 1; \\\n\tdone\n\t@echo \"[CACHE-DEBIAN-D364] $$(find dist/cache-debian -name '*.deb' | wc -l | tr -d ' ') paquetes, $$(du -sh dist/cache-debian | cut -f1)\"\n"
]
]
},
{
"ruta": "scripts/emecas/cache_debian.sh",
"partida": "76cc205cfb71a89f5b5fe93317de371c124f722ec0cb50b640a957fd4869b842",
"llegada": "cee314eb72bdef29b661816b1b3df85a5bca9078e9a22ebed54ef4105f7debb3",
"anclas": [
[
"}\n\nrecoger() { find \"$ARCHIVOS\" -maxdepth 1 -type f -name '*.deb' | comprobar \"$1\"; }\n\ncase \"${1:-}\" in\n",
"}\n\n# el \u00edndice, de las listas que la VM ya tiene: sembrar no usa la red (client sale por el defender y puede no tenerla)\nrecoger() { indice \"$1\"; find \"$ARCHIVOS\" -maxdepth 1 -type f -name '*.deb' | comprobar \"$1\"; }\n\ncase \"${1:-}\" in\n"
]
]
},
{
"ruta": "scripts/emecas/test_cache_debian.sh",
"partida": "dce47a4abc22573a4df175090b78aa358b526c32b5dfd0d166e5a941e73f8e00",
"llegada": "bd488d2ddc79a15a66a9c8ad016c7dd7da8d2341bd546bb3e76632b0066f6f28",
"anclas": [
[
"[ ! -e \"$CD_ARCHIVOS/$UNO\" ]; ver $? \"uno de otro tama\u00f1o no se enlaza\"\ncp \"$T/uno\" \"$CD_ARCHIVOS/$UNO\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"y al bajar el bueno, lo sustituye\"\nrm -f \"$C/$UNO\"; bash \"$S\" recoger \"$C\" > /dev/null; cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"recoger: lo que la VM ya ten\u00eda, a la cach\u00e9\"\nrm -f \"$CD_INDICE\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | no bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"sin \u00edndice no se da nada por bueno\"\nno bash \"$S\" instalar relativa > /dev/null; ver $? \"instalar rechaza una ruta relativa\"\n",
"[ ! -e \"$CD_ARCHIVOS/$UNO\" ]; ver $? \"uno de otro tama\u00f1o no se enlaza\"\ncp \"$T/uno\" \"$CD_ARCHIVOS/$UNO\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"y al bajar el bueno, lo sustituye\"\nrm -f \"$C/$UNO\" \"$CD_INDICE\"; bash \"$S\" recoger \"$C\" > /dev/null && cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"recoger, sin apt-get update previo: lo que la VM ya ten\u00eda, a la cach\u00e9\"\nmkdir \"$T/vacia\"; CD_LISTAS=$T/vacia CD_INDICE=$T/indice2 no bash \"$S\" recoger \"$C\" > /dev/null; ver $? \"recoger sin listas de Debian: falla, no da nada por bueno\"\nrm -f \"$CD_INDICE\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | no bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"sin \u00edndice no se da nada por bueno\"\nno bash \"$S\" instalar relativa > /dev/null; ver $? \"instalar rechaza una ruta relativa\"\n"
]
]
}
]
""")
REQUIERE = {}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
for ruta, esperado in REQUIERE.items():
    if not os.path.isfile(ruta) or sha(open(ruta, "rb").read()) != esperado:
        fuera("antes va el parcheador anterior (" + ruta + " no tiene su sha256 de llegada)")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo = c["contenido"]
        modo = 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + ": sha256 " + sha(datos) + (" (ya aplicado)" if sha(datos) == c["llegada"] else ", esperado " + c["partida"]))
        nuevo = datos.decode("utf-8")
        for viejo, pone in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces: " + ascii(viejo[:60]))
            nuevo = nuevo.replace(viejo, pone)
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + ": el resultado no da el sha256 de llegada")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    tmp = ruta + ".d364.tmp"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print(sha(nuevo) + "  " + ruta)
print("OK: " + str(len(salida)) + " ficheros")
