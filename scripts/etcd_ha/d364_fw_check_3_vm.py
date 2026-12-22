#!/usr/bin/env python3
# d364_fw_check_3_vm.py - C7-C10 y C12 de config_resumen_vm.sh en el firewall [CONFIG-CHECK-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "scripts/testing/config_resumen_vm.sh",
"partida": "1fecbed1cb0b91e1cc9bf350316190bd7ad3ee0680cd7905a38ab3f1e34e9f9c",
"llegada": "5176775057b0eb5e09e7af3101662faa2199e8dd0df3bdcbdc96775e2ae9aabc",
"anclas": [
[
"#   C5 y C6 (sniffer) [ARRANQUE-ERROR-D362] sin claves de cifrado, o con el puerto de salida ya ocupado, no arranca y lo dice\n#      en una sola l\u00ednea [CONFIG-ERROR] (motivo sin_claves / bind);\n#   C7-C10 (sniffer y ml-detector) [CONFIG-CHECK-D363] --check-config no arranca nada (ni plugins, ni eBPF, ni modelos) y\n#      dice en una l\u00ednea si el JSON se puede desplegar: con su JSON, 0 y resultado=ok; con los tres campos mal, 1 y\n#      con_defectos; un JSON fuera de /etc/ml-defender/ (el temporal que valida Ansible), 0; un fichero que no existe, 1,\n#      ilegible y su l\u00ednea [CONFIG-ERROR] motivo=no_existe;\n#   C11 (ml-detector) sin ninguna cabeza (modo solo captura, decisi\u00f3n de Alonso DAY363): 0, resultado=ok y su l\u00ednea\n#      CFG_SOLO_CAPTURA.\n# El JSON de prueba va en un directorio propio bajo /etc/ml-defender/ y con etcd.endpoints en un puerto local cerrado: as\u00ed lee\n# el bloque etcd entero, pero no se registra en el etcd-server ni le sube esa configuraci\u00f3n. Se borra al salir. Tarda unos\n",
"#   C5 y C6 (sniffer) [ARRANQUE-ERROR-D362] sin claves de cifrado, o con el puerto de salida ya ocupado, no arranca y lo dice\n#      en una sola l\u00ednea [CONFIG-ERROR] (motivo sin_claves / bind);\n#   C7-C10 (sniffer, ml-detector y firewall) [CONFIG-CHECK-D363] --check-config no arranca nada (ni plugins, ni eBPF, ni\n#      modelos, ni autonom\u00eda) y dice en una l\u00ednea si el JSON se puede desplegar: con su JSON, 0 y resultado=ok; con los campos mal, 1 y\n#      con_defectos; un JSON fuera de /etc/ml-defender/ (el temporal que valida Ansible), 0; un fichero que no existe, 1,\n#      ilegible y su l\u00ednea [CONFIG-ERROR] motivo=no_existe;\n#   C11 (ml-detector) sin ninguna cabeza (modo solo captura, decisi\u00f3n de Alonso DAY363): 0, resultado=ok y su l\u00ednea\n#      CFG_SOLO_CAPTURA;\n#   C12 (firewall) [CONFIG-CHECK-D364] un argumento que no conoce no se ignora: 1, y sin arrancar.\n# El JSON de prueba va en un directorio propio bajo /etc/ml-defender/ y con etcd.endpoints en un puerto local cerrado: as\u00ed lee\n# el bloque etcd entero, pero no se registra en el etcd-server ni le sube esa configuraci\u00f3n. Se borra al salir. Tarda unos\n"
],
[
"  kill \"$BLOQUEO\" 2>/dev/null; wait \"$BLOQUEO\" 2>/dev/null\nfi\nif [ \"$COMP\" = sniffer ] || [ \"$COMP\" = ml-detector ]; then\n  # [CONFIG-CHECK-D363] chequear(json, log): el c\u00f3digo de salida de --check-config (timeout: 124 si no sale solo en 30 s)\n  chequear() { (cd \"$DIR\" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib \"./$COMP\" --check-config -c \"$1\") > \"$2\" 2>&1 < /dev/null; }\n  linea_check() { grep -c \"^\\[CONFIG-CHECK\\] comp=$COMP fichero=$1 resultado=$2 \" \"$3\"; }\n  chequear \"$P/bien.json\" \"$T/check_bien.log\"; rc=$?\n  [ \"$rc\" = 0 ]; ver $? \"C7 --check-config con su JSON sale con 0 ($rc)\"\n  n=$(linea_check \"$P/bien.json\" \"ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK\" \"$T/check_bien.log\"); [ \"$n\" = 1 ]; ver $? \"C7 y lo dice en una l\u00ednea resultado=ok ($n)\"\n  n=$(grep -cE 'Loading and attaching eBPF|\\[plugin-loader\\]|Loading .*model' \"$T/check_bien.log\"); [ \"$n\" = 0 ]; ver $? \"C7 sin cargar plugins, eBPF ni modelos ($n)\"\n  chequear \"$P/mal.json\" \"$T/check_mal.log\"; rc=$?\n  [ \"$rc\" = 1 ]; ver $? \"C8 con los tres campos mal sale con 1 ($rc)\"\n  n=$(linea_check \"$P/mal.json\" \"con_defectos defectos=3 avisos=0 etcd_fatales=0 id=CFG_CHECK_DEFECTOS\" \"$T/check_mal.log\"); [ \"$n\" = 1 ]; ver $? \"C8 y lo dice en una l\u00ednea resultado=con_defectos ($n)\"\n  cp \"$P/bien.json\" \"$T/fuera.json\"\n  chequear \"$T/fuera.json\" \"$T/check_fuera.log\"; rc=$?\n",
"  kill \"$BLOQUEO\" 2>/dev/null; wait \"$BLOQUEO\" 2>/dev/null\nfi\nif [ \"$COMP\" != etcd-server ]; then\n  # [CONFIG-CHECK-D363] chequear(json, log): el c\u00f3digo de salida de --check-config (timeout: 124 si no sale solo en 30 s)\n  chequear() { (cd \"$DIR\" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib \"./$COMP\" --check-config -c \"$1\") > \"$2\" 2>&1 < /dev/null; }\n  rm -f \"$P/firewall.log\"  # el de los arranques de C1-C3: --check-config no debe crear otro\n  linea_check() { grep -c \"^\\[CONFIG-CHECK\\] comp=$COMP fichero=$1 resultado=$2 \" \"$3\"; }\n  chequear \"$P/bien.json\" \"$T/check_bien.log\"; rc=$?\n  [ \"$rc\" = 0 ]; ver $? \"C7 --check-config con su JSON sale con 0 ($rc)\"\n  n=$(linea_check \"$P/bien.json\" \"ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK\" \"$T/check_bien.log\"); [ \"$n\" = 1 ]; ver $? \"C7 y lo dice en una l\u00ednea resultado=ok ($n)\"\n  n=$(grep -cE 'Loading and attaching eBPF|\\[plugin-loader\\]|Loading .*model|\\[autonomy_subscriber\\]|Initializing logger' \"$T/check_bien.log\"); [ \"$n\" = 0 ]; ver $? \"C7 sin cargar plugins, eBPF ni modelos, ni abrir el log o la autonom\u00eda ($n)\"\n  chequear \"$P/mal.json\" \"$T/check_mal.log\"; rc=$?\n  [ \"$rc\" = 1 ]; ver $? \"C8 con los campos mal sale con 1 ($rc)\"\n  n=$(linea_check \"$P/mal.json\" \"con_defectos defectos=3 avisos=$AVISOS etcd_fatales=0 id=CFG_CHECK_DEFECTOS\" \"$T/check_mal.log\"); [ \"$n\" = 1 ]; ver $? \"C8 y lo dice en una l\u00ednea resultado=con_defectos ($n)\"\n  cp \"$P/bien.json\" \"$T/fuera.json\"\n  chequear \"$T/fuera.json\" \"$T/check_fuera.log\"; rc=$?\n"
],
[
"  n=$(linea_check \"$P/no-existe.json\" \"ilegible id=CFG_CHECK_ILEGIBLE\" \"$T/check_no.log\"); [ \"$n\" = 1 ]; ver $? \"C10 y lo dice en una l\u00ednea resultado=ilegible ($n)\"\n  n=$(grep -c \"^\\[CONFIG-ERROR\\] comp=$COMP campo=fichero .* motivo=no_existe \" \"$T/check_no.log\"); [ \"$n\" = 1 ]; ver $? \"C10 con su l\u00ednea [CONFIG-ERROR] motivo=no_existe ($n)\"\nfi\nif [ \"$COMP\" = ml-detector ]; then\n",
"  n=$(linea_check \"$P/no-existe.json\" \"ilegible id=CFG_CHECK_ILEGIBLE\" \"$T/check_no.log\"); [ \"$n\" = 1 ]; ver $? \"C10 y lo dice en una l\u00ednea resultado=ilegible ($n)\"\n  n=$(grep -c \"^\\[CONFIG-ERROR\\] comp=$COMP campo=fichero .* motivo=no_existe \" \"$T/check_no.log\"); [ \"$n\" = 1 ]; ver $? \"C10 con su l\u00ednea [CONFIG-ERROR] motivo=no_existe ($n)\"\nfi\nif [ \"$COMP\" = firewall-acl-agent ]; then\n  # [CONFIG-CHECK-D364] ning\u00fan --check-config de C7-C10 abri\u00f3 el log del agente; y un argumento desconocido no arranca\n  [ ! -e \"$P/firewall.log\" ]; ver $? \"C10 y ninguno de los cuatro cre\u00f3 el log del agente\"\n  (cd \"$DIR\" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib \"./$COMP\" --chek-config -c \"$P/bien.json\") > \"$T/check_arg.log\" 2>&1 < /dev/null; rc=$?\n  [ \"$rc\" = 1 ]; ver $? \"C12 con un argumento desconocido sale con 1 ($rc)\"\n  n=$(grep -c '^\\[ERROR\\] argumento desconocido: --chek-config$' \"$T/check_arg.log\"); [ \"$n\" = 1 ] && [ ! -e \"$P/firewall.log\" ]; ver $? \"C12 lo dice en una l\u00ednea y no arranca ($n)\"\nfi\nif [ \"$COMP\" = ml-detector ]; then\n"
]
]
}
]
""")
REQUIERE = {
    "firewall-acl-agent/CMakeLists.txt": "3927f358de7dfe0ea2c097432e82235bf348786df533009fe5baa7a28264862d",
    "firewall-acl-agent/apply_fixes.sh": "eb4084707ec80bf1c969dee4e55d18c5d32b122b080d38a2d174e232dea4f0c0",
    "firewall-acl-agent/include/firewall/comprobar_config.hpp": "c9106e7541ffd134ba85e5ebcdbd637900265dd4706217732952fabc7368fce7",
    "firewall-acl-agent/src/core/comprobar_config.cpp": "4c549b4c9cbd306cd5dcead3d3bed7b9d99cba948425c21173cd4c5775b90ad0",
    "firewall-acl-agent/src/main.cpp": "d1fe42b08d1bb4ae1b2bc9df6687188f2d294c5d411b20f003b4f0b071ab3b63",
    "firewall-acl-agent/tests/unit/test_config_check.cpp": "eb32a9e12427236f22c962d527d9fb28e67ab8ff7fdb3ea25c4189153c7ced4b"
}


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
