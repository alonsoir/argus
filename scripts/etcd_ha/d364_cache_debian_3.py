#!/usr/bin/env python3
# d364_cache_debian_3.py - la cache crea /var/cache/apt/archives, que la caja nueva no trae [D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "scripts/emecas/cache_debian.sh",
"partida": "cee314eb72bdef29b661816b1b3df85a5bca9078e9a22ebed54ef4105f7debb3",
"llegada": "f6338ca1252eb1b1c1b7a2cc069a53c006f7a923a92a2e1d23045412704a9ad5",
"anclas": [
[
"    /^Package: / { p = $2 } /^Version: / { v = $2 } /^Architecture: / { a = $2 } /^Size: / { z = $2 } /^SHA256: / { s = $2 }\n    END { fin() }' > \"$nuevo\" && mv \"$nuevo\" \"$INDICE\" || { rm -f \"$nuevo\"; return 0; }\n  # nombre y tama\u00f1o de lo que hay en la cach\u00e9, contra el \u00edndice\n  n=0\n",
"    /^Package: / { p = $2 } /^Version: / { v = $2 } /^Architecture: / { a = $2 } /^Size: / { z = $2 } /^SHA256: / { s = $2 }\n    END { fin() }' > \"$nuevo\" && mv \"$nuevo\" \"$INDICE\" || { rm -f \"$nuevo\"; return 0; }\n  # la caja reci\u00e9n creada no trae /var/cache/apt/archives: lo crea apt en la primera instalaci\u00f3n, tarde para los enlaces\n  mkdir -p \"$ARCHIVOS\" || { echo \"$TAG \u26a0\ufe0f  no se puede crear $ARCHIVOS: apt lo bajar\u00e1 todo\"; return 0; }\n  # nombre y tama\u00f1o de lo que hay en la cach\u00e9, contra el \u00edndice\n  n=0\n"
]
]
},
{
"ruta": "scripts/emecas/test_cache_debian.sh",
"partida": "bd488d2ddc79a15a66a9c8ad016c7dd7da8d2341bd546bb3e76632b0066f6f28",
"llegada": "aa936ce55a133e7eb44068b27672bdb3091d9f4fe8d0d9702d9a3252f9efacee",
"anclas": [
[
"cmp -s \"$T/uno\" \"$C/$UNO\" && cmp -s \"$T/dos\" \"$C/$DOS\"; ver $? \"y los de Debian quedan en la cach\u00e9\"\n[ ! -e \"$C/$TRES\" ]; ver $? \"el de otro repositorio no\"\nrm -f \"${CD_ARCHIVOS:?}\"/*.deb; bash \"$S\" indice \"$C\" > /dev/null\n[ -L \"$CD_ARCHIVOS/$UNO\" ] && [ -L \"$CD_ARCHIVOS/$DOS\" ]; ver $? \"otra VM: enlazados para que apt no los baje\"\nprintf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"y buenos: se instala\"\nprintf 'paquete unO' > \"$C/$UNO\"\n",
"cmp -s \"$T/uno\" \"$C/$UNO\" && cmp -s \"$T/dos\" \"$C/$DOS\"; ver $? \"y los de Debian quedan en la cach\u00e9\"\n[ ! -e \"$C/$TRES\" ]; ver $? \"el de otro repositorio no\"\nrm -f \"${CD_ARCHIVOS:?}\"/*.deb; rmdir \"$CD_ARCHIVOS\"; bash \"$S\" indice \"$C\" > /dev/null\n[ -L \"$CD_ARCHIVOS/$UNO\" ] && [ -L \"$CD_ARCHIVOS/$DOS\" ]; ver $? \"otra VM, reci\u00e9n creada y sin el directorio de apt: enlazados para que no los baje\"\nprintf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"y buenos: se instala\"\nprintf 'paquete unO' > \"$C/$UNO\"\n"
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
