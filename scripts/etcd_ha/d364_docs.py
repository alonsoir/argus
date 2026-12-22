#!/usr/bin/env python3
# d364_docs.py - seccion DAY364 del BACKLOG y prompt de continuidad para DAY365 [CONFIG-CHECK-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "docs/BACKLOG.md",
"partida": "c94f45955ea1f2c453eccef0d91e6064ebed600230aee2be0358eb7ba8b99c4e",
"llegada": "cc2f837432080ba636d8172c1be3deadcc2c0e01efd95088f49b770347c94a66",
"anclas": [
[
"  una a una hora: \u00abpaso 61 frente a paso 16\u00bb parec\u00eda un retraso enorme y eran 21 minutos.\n- **Un commit en un comando se nombra sin ambig\u00fcedad**: \u00abel commit del paso 1\u00bb pod\u00eda ser el del parcheador o el de la lista.\n",
"  una a una hora: \u00abpaso 61 frente a paso 16\u00bb parec\u00eda un retraso enorme y eran 21 minutos.\n- **Un commit en un comando se nombra sin ambig\u00fcedad**: \u00abel commit del paso 1\u00bb pod\u00eda ser el del parcheador o el de la lista.\n\n## DAY364 \u2014 mantenimiento de `deploy-configs`, parte 2: `--check-config` en el firewall [CONFIG-CHECK-D364]\n\nUn PR, **#300** (`fix/d364-fw-check-config`), con su EMECAS+++ **VERDE en 5h15m36s** sobre `dc24bc58` (74 pasos,\n`emecas_20261222_093906.log`); main en `7e8782b5` (merge del #300). `git diff --stat dc24bc58 main`, vac\u00edo. Con \u00e9l, los\ncuatro componentes tienen `--check-config`.\n\n### Medido antes de empezar (binario de main `5e60e5e8`, compilado fuera del lab con g++ 12.4 y los flags de production)\n- El firewall ignoraba en silencio cualquier argumento desconocido y arrancaba: con `--check-config`, tambi\u00e9n (`timeout`,\n  124). Usado como `validate:` de Ansible habr\u00eda puesto en marcha el agente.\n- `-t/--test-config` ya exist\u00eda y daba por bueno un JSON con 3 defectos y 1 aviso (\u00abConfiguration test passed\u00bb, 0). Antes de\n  salir abr\u00eda el log, cargaba los plugins, creaba el cliente de etcd y arrancaba la autonom\u00eda. Solo lo nombraba un `echo`\n  de `firewall-acl-agent/apply_fixes.sh`.\n- Un fichero que es una lista (`[]`) no arrancaba, con un error interno de jsoncpp.\n\n### Decisiones de Alonso (DAY364)\n- Los defectos de `isolate.json` cuentan en el `--check-config` del firewall, como al arrancar (mismo registro y mismo\n  `[CONFIG-RESUMEN]`): tiene que estar en su sitio antes de validar `firewall.json`, y **vigilado por Falco como los dem\u00e1s**.\n- Fuera `--test-config`.\n\n### Hecho (tres commits)\n- El cargador, sin fichero, sin permiso o sin un objeto JSON, escribe una l\u00ednea `[CONFIG-ERROR] campo=fichero\n  motivo=vacio|no_existe|no_abre|no_json` y lanza, como el sniffer (DAY362) y el ml-detector (DAY363).\n- `firewall-acl-agent --check-config [-c RUTA]` (`comprobar_config.{hpp,cpp}`): el cargador de verdad, su `isolate.json` y el\n  bloque etcd, sin arrancar nada; la regla y la l\u00ednea, las de `argus/config_check.hpp`. Acepta cualquier ruta, tambi\u00e9n\n  relativa. Un argumento desconocido sale con 1. `test_config_check` (25 casos; 11 mutaciones, detectadas).\n- `config_resumen_vm.sh`: C7-C10 tambi\u00e9n en el firewall (y que ninguno crea el log del agente) y C12, el argumento\n  desconocido. 27 PASA; contra el binario de main, 11 fallos, todos en C7-C12.\n- `test_firewall_ruta_config.sh`: su variante `isolate_a_mano` buscaba una l\u00ednea cuya firma cambi\u00f3 (el `sed` no cambiaba\n  nada); corregida en el mismo commit que el cargador.\n\n### La corrida, comparada con las dos de DAY363\n- 21m52s y 41m11s menos. En `vagrant-up`, `vagrant-provision` y `bootstrap`, 726 s de los 1276 de diferencia con la primera\n  y 1879 de los 2491 con la segunda (sumas de las l\u00edneas `\u2705`).\n- Las mismas descargas de apt (54 l\u00edneas `Fetched`, 3348 MB) a 5,71 MB/s: 586 s, frente a 1132 s (2,96) y 1629 s (2,06).\n\n### Abierto\n- **Para el punto b (DEBT-DESPLIEGUE-SIN-ROOT-001)**: sin root, el mismo JSON bueno sale con 1 en el firewall: `avisos=2\n  etcd_fatales=1`, porque no se leen `etcd.key_file` ni `isolate.json`. Medido fuera del lab con los modos del lab: clave\n  `0600 root:root` (`Vagrantfile`, `pki-defender`; adem\u00e1s, `/etc/argus-pki` es `0700`) e `isolate.json` `0640 root:vagrant`\n  (`tools/provision.sh`). El sniffer y el ml-detector leen el bloque etcd con el mismo lector: se espera lo mismo por la\n  clave, sin medir. Hay que decidir con qu\u00e9 usuario se valida.\n- **Un campo mal en `isolate.json` impide desplegar un `firewall.json` perfecto**: se aplican juntos. Consecuencia para el\n  orden del despliegue (punto c): primero `isolate.json`.\n- **Para el punto d (Falco)**: hoy `provisioning/falco/argus_lab.yaml` no vigila la escritura de ning\u00fan JSON de\n  `/etc/ml-defender/` (solo lecturas de `seed.bin` y `private.pem`); la regla de escritura solo est\u00e1 en\n  `vagrant/hardened-*/scripts/setup-falco.sh`. La nueva, para los cuatro JSON y `isolate.json`, con un test que escriba en\n  cada uno y compruebe la alerta. El FIM de Wazuh tiene `/etc/ml-defender` en tiempo real en el defender; sin probar con\n  estos ficheros, y en el lab los de los componentes son enlaces a `/vagrant`.\n- **DEBT-CONFIG-JSON-ESTRICTO-001 \u2014 NUEVA DAY364** (menor): jsoncpp, con su configuraci\u00f3n por defecto, da por bueno un JSON\n  con texto detr\u00e1s del cierre, dos objetos seguidos, comentarios, una coma final o una clave repetida (medido con jsoncpp\n  1.9.5; el firewall arranca con texto detr\u00e1s del cierre). El sniffer usa el mismo lector, sin medir. Un fichero pegado dos\n  veces pasar\u00eda `--check-config`. Decidir si se exige el modo estricto solo ah\u00ed o tambi\u00e9n al arrancar.\n\n### Lecciones DAY364\n- **Un binario que ignora los argumentos que no conoce convierte una errata en un arranque**: se prueba con una errata (C12).\n- **Antes de a\u00f1adir una opci\u00f3n, mirar si ya hay otra que diga hacer lo mismo**, y medir si lo hace (`--test-config`).\n- **Un test que rompe el c\u00f3digo con `sed` depende del texto de esa l\u00ednea**: al cambiar una firma, `git grep` de la l\u00ednea\n  tambi\u00e9n en `scripts/testing/`.\n- **Una explicaci\u00f3n tambi\u00e9n se calcula**: dije que \u00abcasi toda\u00bb la diferencia de tiempo estaba en levantar, provisionar y\n  compilar; con la primera corrida es algo m\u00e1s de la mitad.\n"
]
]
},
{
"ruta": "docs/continuity/PROMPT_CONTINUE_CLAUDE.md",
"partida": "ae7c24bf971e8c26affb7f66048a018e2b6276195f344c4885323dc766ffd4f2",
"llegada": "8868c8b991ce8813620f731ba6f08feb9e3bf15cf8ebff5e163c61ec67eefcd3",
"anclas": [
[
"# aRGus NDR \u2014 prompt de continuidad DAY364 (sigue de DAY363)\n\nResponde siempre en espa\u00f1ol. Alonso es el \u00fanico desarrollador de aRGus NDR (C++20, NDR para infraestructura cr\u00edtica,\n",
"# aRGus NDR \u2014 prompt de continuidad DAY365 (sigue de DAY364)\n\nResponde siempre en espa\u00f1ol. Alonso es el \u00fanico desarrollador de aRGus NDR (C++20, NDR para infraestructura cr\u00edtica,\n"
],
[
"\n## D\u00f3nde estamos\n- **DAY363** (detalle en `docs/BACKLOG.md`, secci\u00f3n \u00abDAY363 \u2014 mantenimiento de `deploy-configs`, parte 1\u00bb): main en el\n  merge del PR de docs; antes, `c0ffb8aa` (merge del #298). Dos PR, cada uno con su EMECAS+++ verde: **#297**\n",
"\n## D\u00f3nde estamos\n- **DAY364** (detalle en `docs/BACKLOG.md`, secci\u00f3n \u00abDAY364 \u2014 mantenimiento de `deploy-configs`, parte 2\u00bb): main en el\n  merge del PR de docs; antes, `7e8782b5` (merge del #300). **#300**: `firewall-acl-agent --check-config` (con su\n  `isolate.json`), fuera `--test-config`, un argumento desconocido sale con 1 y `[CONFIG-ERROR]` de fichero; C7-C10 y C12 de\n  `config_resumen_vm.sh`. EMECAS+++ **VERDE en 5h15m36s** sobre `dc24bc58` (74 pasos).\n  - Decisiones de Alonso: los defectos de `isolate.json` cuentan, as\u00ed que va en su sitio antes de validar `firewall.json`, y\n    vigilado por Falco como los dem\u00e1s; fuera `--test-config`.\n  - Medido: sin root, el mismo JSON bueno sale con 1 (no se leen la clave PEM, `0600 root`, ni `isolate.json`, `0640\n    root:vagrant`): es lo primero que hay que resolver en el punto b. Falco no vigila hoy la escritura de ning\u00fan JSON.\n  - Nueva: DEBT-CONFIG-JSON-ESTRICTO-001 (menor).\n  - Rama mergeada y borrada en local. Archivo: `archivo/parcheadores-d364`. Lab: el del EMECAS verde de `dc24bc58`.\n- **DAY363** (detalle en `docs/BACKLOG.md`, secci\u00f3n \u00abDAY363 \u2014 mantenimiento de `deploy-configs`, parte 1\u00bb): main en el\n  merge del PR de docs; antes, `c0ffb8aa` (merge del #298). Dos PR, cada uno con su EMECAS+++ verde: **#297**\n"
],
[
"## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY362)\n0. **Mantenimiento de `deploy-configs` (decisi\u00f3n de Alonso DAY362; empezado DAY363)**. Hecho: `--check-config` en el sniffer\n   (#297) y en el ml-detector (#298). Sigue, en este orden y un PR por pieza:\n   a. `--check-config` del firewall, igual (`argus/config_check.hpp`, test unitario con mutaciones, C7-C10 en la VM).\n   b. DEBT-DESPLIEGUE-SIN-ROOT-001: Jenkins como `jenkins` y `argus-deploy` con privilegios m\u00ednimos (el `become` de Ansible\n      es `sudo /bin/sh -c`: escribir sin sudo, reinicio con la orden exacta en sudoers). Antes, medir qu\u00e9 falla.\n   c. `deploy_configs.yml` escribe los tres JSON, validados con su `--check-config`, con `_despliegue`, `0440` y de `jenkins`.\n   d. Fuera los enlaces de `tools/provision.sh` (el lab usa lo que despliega Ansible) y la regla de Falco sobre esos ficheros.\n   e. Reescribir o cerrar `docs/debt/DEBT-CONFIG-JINJA2-PIPELINE-001.md` (describe el dise\u00f1o de DAY161).\n   Las combinaciones entre campos (primer caso: `bind` con `push_sockets` > 1) las valida el despliegue, no los componentes.\n",
"## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY362)\n0. **Mantenimiento de `deploy-configs` (decisi\u00f3n de Alonso DAY362; empezado DAY363)**. Hecho: `--check-config` en el sniffer\n   (#297), en el ml-detector (#298) y en el firewall (#300, punto a). Sigue, en este orden y un PR por pieza:\n   b. DEBT-DESPLIEGUE-SIN-ROOT-001: Jenkins como `jenkins` y `argus-deploy` con privilegios m\u00ednimos (el `become` de Ansible\n      es `sudo /bin/sh -c`: escribir sin sudo, reinicio con la orden exacta en sudoers). Antes, medir qu\u00e9 falla y decidir con qu\u00e9\n      usuario corre `--check-config`: sin root no lee las claves PEM ni `isolate.json` (medido DAY364).\n   c. `deploy_configs.yml` escribe los tres JSON, validados con su `--check-config`, con `_despliegue`, `0440` y de `jenkins`;\n      `isolate.json`, antes que `firewall.json` (DAY364).\n   d. Fuera los enlaces de `tools/provision.sh` (el lab usa lo que despliega Ansible) y la regla de Falco sobre esos ficheros\n      e `isolate.json` (decisi\u00f3n de Alonso DAY364; hoy no hay ninguna de escritura), con su test.\n   e. Reescribir o cerrar `docs/debt/DEBT-CONFIG-JINJA2-PIPELINE-001.md` (describe el dise\u00f1o de DAY161).\n   Las combinaciones entre campos (primer caso: `bind` con `push_sockets` > 1) las valida el despliegue, no los componentes.\n"
],
[
"   limpieza de los ficheros ignorados `.orig`/`.backup`/`.bak` del Mac (28 solo en `firewall-acl-agent`, `git status --ignored`; los borra\n   Alonso),\n   DEBT-COMPONENTES-SIN-ROOT-001 (nueva DAY363: el sniffer necesita `CAP_BPF` y `CAP_NET_ADMIN`, no root),\n   DEBT-EMECAS-ANFITRION-POR-PASO-001 (nueva DAY363: carga, swap, `pmset -g therm` y MB escritos por paso; preocupa el\n",
"   limpieza de los ficheros ignorados `.orig`/`.backup`/`.bak` del Mac (28 solo en `firewall-acl-agent`, `git status --ignored`; los borra\n   Alonso),\n   DEBT-CONFIG-JSON-ESTRICTO-001 (nueva DAY364: jsoncpp acepta texto detr\u00e1s del cierre y claves repetidas),\n   DEBT-COMPONENTES-SIN-ROOT-001 (nueva DAY363: el sniffer necesita `CAP_BPF` y `CAP_NET_ADMIN`, no root),\n   DEBT-EMECAS-ANFITRION-POR-PASO-001 (nueva DAY363: carga, swap, `pmset -g therm` y MB escritos por paso; preocupa el\n"
],
[
"    (el `-c`, hecho DAY356 y DAY357; los logs, por comprobar).\n\n## Lecciones medidas (DAY334-363)\n- **Las cuentas se ejecutan, tambi\u00e9n las de las predicciones** (DAY363: \u00ab9 l\u00edneas PASA\u00bb de un desglose que sumaba 8).\n- **Un test que busca un texto en el log lo encuentra en el nombre del fichero de prueba** (DAY363, `sin_cabezas.json`):\n",
"    (el `-c`, hecho DAY356 y DAY357; los logs, por comprobar).\n\n## Lecciones medidas (DAY334-364)\n- **Un binario que ignora los argumentos que no conoce convierte una errata en un arranque** (DAY364, firewall): se prueba\n  con una errata.\n- **Antes de a\u00f1adir una opci\u00f3n, mirar si ya hay otra que diga hacer lo mismo** y medir si lo hace (DAY364, `--test-config`).\n- **Un test que rompe el c\u00f3digo con `sed` depende del texto de esa l\u00ednea** (DAY364): al cambiar una firma, `git grep` de la\n  l\u00ednea tambi\u00e9n en `scripts/testing/`.\n- **Las cuentas se ejecutan, tambi\u00e9n las de las predicciones** (DAY363: \u00ab9 l\u00edneas PASA\u00bb de un desglose que sumaba 8).\n- **Un test que busca un texto en el log lo encuentra en el nombre del fichero de prueba** (DAY363, `sin_cabezas.json`):\n"
],
[
"  Coste medido con J=6: checks por defecto, 825 s de reloj en los 12 componentes (318 s, el `.pb.cc` de `protobuf/`,\n  que queda fuera); `bugprone-*`, 334 s. El defender tiene 6 hilos.\n- Duraciones EMECAS+++ (verdes): DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\u00eda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n  4h39m; DAY341 #207 4h33m;\n  DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:\n",
"  Coste medido con J=6: checks por defecto, 825 s de reloj en los 12 componentes (318 s, el `.pb.cc` de `protobuf/`,\n  que queda fuera); `bugprone-*`, 334 s. El defender tiene 6 hilos.\n- Duraciones EMECAS+++ (verdes): DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\u00eda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n  4h39m; DAY341 #207 4h33m;\n  DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:\n"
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
