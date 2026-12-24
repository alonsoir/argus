#!/usr/bin/env python3
# d366_emecas_linux.py - lo que ataba el EMECAS a macOS, tambien en Linux [EMECAS-LINUX-D366]
# Va detras de d366_argus_deploy.py.
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "65e91055e81286189643fafbb7110ecafd301ec5c7640fdfc90f1590c5afb738",
"llegada": "364c532bedf9d53207ec97e0c298907dc0df9fb23a95e5d37ed2ef186fadb51c",
"anclas": [
[
"\t@$(EMECAS_PASO) test-argus-deploy -- $(MAKE) test-argus-deploy\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n",
"\t@$(EMECAS_PASO) test-argus-deploy -- $(MAKE) test-argus-deploy\n\t@$(EMECAS_PASO) test-pki-nodos -- $(MAKE) test-pki-nodos\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n"
],
[
"\n# [RECURSOS-ANFITRION-D327] (Mac) recursos del anfitri\u00f3n antes de EMECAS y de lab-e2e: carga a 5 min, swap, presi\u00f3n y\n# nivel de memoria de macOS y disco libre contra los umbrales de scripts/emecas/recursos_anfitrion.json. Si falta\n# alguno (o no se puede medir) no se arranca. RECURSOS_PERFIL: emecas (el Mac sin el lab; en la receta emecas va tras\n# vagrant destroy) o lab_e2e (con el lab arriba; lo lanza lab-e2e cuando no viene de EMECAS).\n# test-anfitrion-recursos (Mac): unittest con las medidas simuladas.\n.PHONY: anfitrion-recursos test-anfitrion-recursos\n",
"\n# [RECURSOS-ANFITRION-D327] (Mac o Linux) recursos del anfitri\u00f3n antes de EMECAS y de lab-e2e: carga a 5 min, swap, presi\u00f3n y\n# nivel de memoria de macOS y disco libre contra los umbrales de scripts/emecas/recursos_anfitrion.json. Si falta\n# alguno (o no se puede medir) no se arranca. RECURSOS_PERFIL: emecas (el Mac sin el lab; en la receta emecas va tras\n# vagrant destroy) o lab_e2e (con el lab arriba; lo lanza lab-e2e cuando no viene de EMECAS).\n# test-anfitrion-recursos (Mac o Linux): unittest con las medidas simuladas.\n.PHONY: anfitrion-recursos test-anfitrion-recursos\n"
]
]
},
{
"ruta": "scripts/emecas/emecas_run.sh",
"partida": "07e3f615d4176fd0086c97356d274d34d316bf6a2f128920cd135f9a57564df5",
"llegada": "167b090962ebee964c8119e5b5d569998c8eba33c754ed07893ba860d9779410",
"anclas": [
[
"#!/usr/bin/env bash\n# DAY303 [ARGUS-EMECAS-RUN-D303]: lanza EMECAS con el Mac despierto y deja rastro para emecas_watch.sh\n#  - log completo en logs/lab/emecas/emecas_<fecha>.log (enlace emecas_actual.log al ultimo)\n#  - emecas_actual.pid (este script), emecas_actual.start (epoch de inicio), emecas_actual.rc (al terminar)\n#  - caffeinate -dims: ni el Mac ni el disco duermen mientras dure (con tapa cerrada hace falta corriente)\n# Uso (Mac, raiz del repo), en segundo plano para que cerrar la terminal no lo mate:\n#   nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null 2>&1 &\n",
"#!/usr/bin/env bash\n# DAY303 [ARGUS-EMECAS-RUN-D303]: lanza EMECAS con el anfitri\u00f3n despierto y deja rastro para emecas_watch.sh\n#  - log completo en logs/lab/emecas/emecas_<fecha>.log (enlace emecas_actual.log al ultimo)\n#  - emecas_actual.pid (este script), emecas_actual.start (epoch de inicio), emecas_actual.rc (al terminar)\n#  - macOS: caffeinate -dims: ni el Mac ni el disco duermen mientras dure (con tapa cerrada hace falta corriente)\n#  - Linux [EMECAS-LINUX-D366]: systemd-inhibit, si deja (por SSH puede no dejar); si no, se dice en el log y se lanza igual.\n#    Va aparte, no envolviendo a make: asi el pid de make sigue siendo el de su grupo, el que se usa para pararlo\n# Uso (raiz del repo), en segundo plano para que cerrar la terminal no lo mate:\n#   nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null 2>&1 &\n"
],
[
"# asi no hay terminal de control y SIGTTOU/SIGTTIN no pueden pararlo.\npython3 -c 'import os, sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])' \\\n  caffeinate -dims make \"$OBJ\" PROFILE=\"$PERFIL\" < /dev/null >> \"$LOG\" 2>&1\nrc=$?\n",
"# asi no hay terminal de control y SIGTTOU/SIGTTIN no pueden pararlo.\nDESPIERTO=()\nif [[ \"$(uname -s)\" == \"Darwin\" ]]; then\n  DESPIERTO=(caffeinate -dims)\nelse\n  INHIBIR=(systemd-inhibit --what=idle:sleep --who=EMECAS --why=\"EMECAS en marcha\" --mode=block)\n  if \"${INHIBIR[@]}\" true < /dev/null > /dev/null 2>&1; then\n    \"${INHIBIR[@]}\" tail --pid=\"$$\" -f /dev/null < /dev/null > /dev/null 2>&1 &\n    echo \"[EMECAS-RUN] systemd-inhibit: la maquina no se dormira mientras dure\" >> \"$LOG\"\n  else\n    echo \"[EMECAS-RUN] AVISO: systemd-inhibit no deja o no esta; si esta maquina se duerme sola, la corrida se parara\" >> \"$LOG\"\n  fi\nfi\n# ${X[@]+...}: con set -u, el bash 3.2 del Mac falla con un array vacio\npython3 -c 'import os, sys; os.setsid(); os.execvp(sys.argv[1], sys.argv[1:])' \\\n  ${DESPIERTO[@]+\"${DESPIERTO[@]}\"} make \"$OBJ\" PROFILE=\"$PERFIL\" < /dev/null >> \"$LOG\" 2>&1\nrc=$?\n"
]
]
},
{
"ruta": "scripts/emecas/recursos_anfitrion.json",
"partida": "ec188979d89d4f794f1cf4a47d6fcc86823a7536b499d37a29172243e0d596b5",
"llegada": "bb2210267ec984d0c4127502e6911841e93e65e088d8cda25ba1130d789852c2",
"anclas": [
[
"{\n  \"_doc\": \"[RECURSOS-ANFITRION-D327] Umbrales de recursos del Mac anfitri\u00f3n para arrancar EMECAS y lab-e2e (scripts/emecas/recursos_anfitrion.py). Si falta un recurso, no se arranca. Campo ausente o mal formado: se aplica el defecto del c\u00f3digo (estos mismos valores) con aviso.\",\n  \"_campos\": {\n    \"carga_5min_max\": \"entero en [1, 256]: media de carga a 5 minutos, como mucho\",\n    \"swap_usado_mb_max\": \"entero en [0, 65536]: swap en uso (MB), como mucho\",\n    \"presion_memoria_max\": \"entero en [1, 4]: nivel de presi\u00f3n de memoria de macOS (1 normal, 2 aviso, 4 cr\u00edtico), como mucho\",\n    \"nivel_memoria_min\": \"entero en [0, 100]: porcentaje de memoria disponible seg\u00fan macOS (kern.memorystatus_level), como poco\",\n    \"disco_libre_gb_min\": \"entero en [1, 100000]: GB libres en el disco del repo, como poco\"\n  },\n  \"_medido_day327\": \"MacBook Pro, 16 hilos, 32 GB. Sin lab (tras vagrant destroy): carga 3,3, swap 0,15 GB, nivel 84; nada m\u00e1s acabar una corrida: carga 7,8, swap 1,5 GB, nivel 81. Lab sano: carga hasta 8,2, swap hasta 7,2 GB, nivel m\u00ednimo 67, presi\u00f3n 1. Mac ahogado (DAY325): carga 46, swap 5,3 GB. El swap no separa sano de ahogado: su umbral es un techo; separan la carga y la presi\u00f3n.\",\n  \"emecas\": {\n",
"{\n  \"_doc\": \"[RECURSOS-ANFITRION-D327] Umbrales de recursos del anfitri\u00f3n (macOS o Linux [EMECAS-LINUX-D366]) para arrancar EMECAS y lab-e2e (scripts/emecas/recursos_anfitrion.py). Si falta un recurso, no se arranca. Campo ausente o mal formado: se aplica el defecto del c\u00f3digo (estos mismos valores) con aviso.\",\n  \"_campos\": {\n    \"carga_5min_max\": \"entero en [1, 256]: media de carga a 5 minutos, como mucho\",\n    \"swap_usado_mb_max\": \"entero en [0, 65536]: swap en uso (MB), como mucho\",\n    \"presion_memoria_max\": \"entero en [1, 4]: nivel de presi\u00f3n de memoria de macOS (1 normal, 2 aviso, 4 cr\u00edtico), como mucho; en Linux no aplica\",\n    \"nivel_memoria_min\": \"entero en [0, 100]: porcentaje de memoria disponible (macOS: kern.memorystatus_level; Linux: MemAvailable / MemTotal), como poco\",\n    \"disco_libre_gb_min\": \"entero en [1, 100000]: GB libres en el disco del repo, como poco\"\n  },\n  \"_medido_day327\": \"En Linux, sin medir todav\u00eda: con la m\u00e1quina delante se repiten estas medidas. MacBook Pro, 16 hilos, 32 GB. Sin lab (tras vagrant destroy): carga 3,3, swap 0,15 GB, nivel 84; nada m\u00e1s acabar una corrida: carga 7,8, swap 1,5 GB, nivel 81. Lab sano: carga hasta 8,2, swap hasta 7,2 GB, nivel m\u00ednimo 67, presi\u00f3n 1. Mac ahogado (DAY325): carga 46, swap 5,3 GB. El swap no separa sano de ahogado: su umbral es un techo; separan la carga y la presi\u00f3n.\",\n  \"emecas\": {\n"
]
]
},
{
"ruta": "scripts/emecas/recursos_anfitrion.py",
"partida": "c96063d694fde42ab92f1926c53fe60f64a32ca900299190a4a1b576aff6f396",
"llegada": "0544021b277ae9fbeb45b1610c4e118df2f6946db827bf5837bd43cc50adcb66",
"anclas": [
[
"#!/usr/bin/python3 -I\n# scripts/emecas/recursos_anfitrion.py \u2014 [RECURSOS-ANFITRION-D327] comprobaci\u00f3n de los recursos del Mac anfitri\u00f3n antes\n# de EMECAS y de lab-e2e (decisi\u00f3n de Alonso DAY325: \u00ablos recursos que permiten respirar al laboratorio\u00bb; si faltan,\n# avisa y NO arranca, diciendo que es por falta de recursos, para parar esos procesos o relanzar en otro momento).\n# Solo biblioteca est\u00e1ndar; macOS (sysctl). En otro sistema las medidas no se pueden leer: NO MEDIDO y no arranca.\n#   python3 -I scripts/emecas/recursos_anfitrion.py PERFIL [--config RUTA]      (make anfitrion-recursos)\n",
"#!/usr/bin/python3 -I\n# scripts/emecas/recursos_anfitrion.py \u2014 [RECURSOS-ANFITRION-D327] comprobaci\u00f3n de los recursos del anfitri\u00f3n antes\n# de EMECAS y de lab-e2e (decisi\u00f3n de Alonso DAY325: \u00ablos recursos que permiten respirar al laboratorio\u00bb; si faltan,\n# avisa y NO arranca, diciendo que es por falta de recursos, para parar esos procesos o relanzar en otro momento).\n# Solo biblioteca est\u00e1ndar; macOS (sysctl) y Linux (/proc) [EMECAS-LINUX-D366]. En otro sistema: NO MEDIDO y no arranca.\n#   python3 -I scripts/emecas/recursos_anfitrion.py PERFIL [--config RUTA]      (make anfitrion-recursos)\n"
],
[
"#   carga_5min        media de carga a 5 minutos (os.getloadavg)\n#   swap_usado_mb     swap en uso, MB (sysctl vm.swapusage)\n#   presion_memoria   nivel de presi\u00f3n de memoria de macOS: 1 normal, 2 aviso, 4 cr\u00edtico (kern.memorystatus_vm_pressure_level)\n#   nivel_memoria     porcentaje de memoria disponible seg\u00fan macOS, 0-100 (kern.memorystatus_level). Los GB \u00ablibres\u00bb de\n#                     vm_stat no sirven con VMs: su memoria sale como inactiva.\n#   disco_libre_gb    GB libres en el disco del repo\n# El JSON es la ley (scripts/emecas/recursos_anfitrion.json): un umbral por medida y perfil. Campo ausente o mal\n# formado: se aplica el defecto de aqu\u00ed (los mismos valores del JSON) avisando con campo, formato y l\u00edmites, y se\n# sigue. Cada umbral se escribe con su valor y de d\u00f3nde sale (JSON o defecto).\nimport json\nimport os\nimport re\n",
"#   carga_5min        media de carga a 5 minutos (os.getloadavg)\n#   swap_usado_mb     swap en uso, MB (macOS: sysctl vm.swapusage; Linux: SwapTotal - SwapFree de /proc/meminfo)\n#   presion_memoria   nivel de presi\u00f3n de memoria de macOS: 1 normal, 2 aviso, 4 cr\u00edtico (kern.memorystatus_vm_pressure_level).\n#                     Solo macOS: en Linux no hay equivalente (PSI es otra magnitud) y se dice \u00abno aplica\u00bb\n#   nivel_memoria     porcentaje de memoria disponible seg\u00fan macOS, 0-100 (kern.memorystatus_level). Los GB \u00ablibres\u00bb de\n#                     vm_stat no sirven con VMs: su memoria sale como inactiva. Linux: MemAvailable / MemTotal.\n#                     Los umbrales son los medidos en el Mac: en la m\u00e1quina Linux hay que volver a medirlos.\n#   disco_libre_gb    GB libres en el disco del repo\n# El JSON es la ley (scripts/emecas/recursos_anfitrion.json): un umbral por medida y perfil. Campo ausente o mal\n# formado: se aplica el defecto de aqu\u00ed (los mismos valores del JSON) avisando con campo, formato y l\u00edmites, y se\n# sigue. Cada umbral se escribe con su valor y de d\u00f3nde sale (JSON o defecto).\nimport json\nimport os\nimport platform\nimport re\n"
],
[
")\nUNIDADES = {\"K\": 1.0 / 1024, \"M\": 1.0, \"G\": 1024.0}\n\n\ndef pinta_(s):\n    print(\"[RECURSOS] \" + s)\n\n\ndef umbrales(perfil, ruta, pinta=pinta_):\n    \"\"\"{campo: valor} del perfil; lo que falte o est\u00e9 mal, el defecto, avisando. El proceso sigue siempre.\"\"\"\n",
")\nSOLO_MACOS = (\"presion_memoria_max\",)\nUNIDADES = {\"K\": 1.0 / 1024, \"M\": 1.0, \"G\": 1024.0}\n\n\ndef campos(sistema):\n    return [c for c in CAMPOS if sistema != \"Linux\" or c[0] not in SOLO_MACOS]\n\n\ndef pinta_(s):\n    print(\"[RECURSOS] \" + s)\n\n\ndef umbrales(perfil, ruta, pinta=pinta_, sistema=\"Darwin\"):\n    \"\"\"{campo: valor} del perfil; lo que falte o est\u00e9 mal, el defecto, avisando. El proceso sigue siempre.\"\"\"\n"
],
[
"    u = {}\n    for campo, _s, lo, hi, d_em, d_lab, _q in CAMPOS:\n        d = d_em if perfil == \"emecas\" else d_lab\n",
"    u = {}\n    for campo, _s, lo, hi, d_em, d_lab, _q in campos(sistema):\n        d = d_em if perfil == \"emecas\" else d_lab\n"
],
[
"\ndef entero(texto):\n    return int(texto) if texto is not None and re.match(r\"^[0-9]+$\", texto) else None\n\n\ndef medir(lee=sysctl, carga=os.getloadavg, disco=shutil.disk_usage, raiz=\".\"):\n    \"\"\"{medida: n\u00famero o None (no medido)}.\"\"\"\n    m = {}\n    try:\n        m[\"carga_5min\"] = float(carga()[1])\n    except (OSError, AttributeError, IndexError, TypeError, ValueError):\n        m[\"carga_5min\"] = None\n    m[\"swap_usado_mb\"] = swap_mb(lee(\"vm.swapusage\"))\n    m[\"presion_memoria\"] = entero(lee(\"kern.memorystatus_vm_pressure_level\"))\n    m[\"nivel_memoria\"] = entero(lee(\"kern.memorystatus_level\"))\n    try:\n        m[\"disco_libre_gb\"] = disco(raiz).free / float(1024 ** 3)\n    except (OSError, AttributeError):\n        m[\"disco_libre_gb\"] = None\n    return m\n\n\ndef comprobar(u, m, pinta=pinta_):\n    \"\"\"Lista de faltas (vac\u00eda = PASA). Una medida sin leer es una falta: un \u00abno lo s\u00e9\u00bb no deja arrancar.\"\"\"\n    faltas = []\n    for campo, sentido, _lo, _hi, _de, _dl, que in CAMPOS:\n        medida = campo.rsplit(\"_\", 1)[0]\n",
"\ndef meminfo(ruta=\"/proc/meminfo\"):\n    \"\"\"{campo: kB} de /proc/meminfo; {} si no se puede leer.\"\"\"\n    try:\n        with open(ruta, encoding=\"ascii\", errors=\"replace\") as f:\n            return {m.group(1): int(m.group(2)) for m in (re.match(r\"(\\w+):\\s+([0-9]+) kB$\", l.rstrip(\"\\n\")) for l in f) if m}\n    except OSError:\n        return {}\n\n\ndef entero(texto):\n    return int(texto) if texto is not None and re.match(r\"^[0-9]+$\", texto) else None\n\n\ndef medir(lee=sysctl, carga=os.getloadavg, disco=shutil.disk_usage, raiz=\".\", sistema=\"Darwin\", memoria=meminfo):\n    \"\"\"{medida: n\u00famero o None (no medido)}.\"\"\"\n    m = {}\n    try:\n        m[\"carga_5min\"] = float(carga()[1])\n    except (OSError, AttributeError, IndexError, TypeError, ValueError):\n        m[\"carga_5min\"] = None\n    if sistema == \"Linux\":\n        i = memoria()\n        m[\"swap_usado_mb\"] = (i[\"SwapTotal\"] - i[\"SwapFree\"]) / 1024.0 if \"SwapTotal\" in i and \"SwapFree\" in i else None\n        m[\"nivel_memoria\"] = 100 * i[\"MemAvailable\"] // i[\"MemTotal\"] if i.get(\"MemTotal\") and \"MemAvailable\" in i else None\n    else:\n        m[\"swap_usado_mb\"] = swap_mb(lee(\"vm.swapusage\"))\n        m[\"presion_memoria\"] = entero(lee(\"kern.memorystatus_vm_pressure_level\"))\n        m[\"nivel_memoria\"] = entero(lee(\"kern.memorystatus_level\"))\n    try:\n        m[\"disco_libre_gb\"] = disco(raiz).free / float(1024 ** 3)\n    except (OSError, AttributeError):\n        m[\"disco_libre_gb\"] = None\n    return m\n\n\ndef comprobar(u, m, pinta=pinta_, sistema=\"Darwin\"):\n    \"\"\"Lista de faltas (vac\u00eda = PASA). Una medida sin leer es una falta: un \u00abno lo s\u00e9\u00bb no deja arrancar.\"\"\"\n    faltas = []\n    for campo, sentido, _lo, _hi, _de, _dl, que in campos(sistema):\n        medida = campo.rsplit(\"_\", 1)[0]\n"
],
[
"\ndef glotones(pinta=pinta_):\n    \"\"\"Al fallar: los procesos que m\u00e1s CPU y m\u00e1s memoria usan, para saber qu\u00e9 parar. Si no se puede, nada.\"\"\"\n    for titulo, orden in ((\"m\u00e1s CPU\", \"-r\"), (\"m\u00e1s memoria\", \"-m\")):\n        try:\n",
"\ndef glotones(pinta=pinta_, sistema=None):\n    \"\"\"Al fallar: los procesos que m\u00e1s CPU y m\u00e1s memoria usan, para saber qu\u00e9 parar. Si no se puede, nada.\"\"\"\n    linux = (sistema or platform.system()) == \"Linux\"\n    for titulo, orden in ((\"m\u00e1s CPU\", \"--sort=-pcpu\" if linux else \"-r\"), (\"m\u00e1s memoria\", \"--sort=-rss\" if linux else \"-m\")):\n        try:\n"
],
[
"\ndef main(a, pinta=pinta_, medidor=medir, extra=glotones):\n    ruta = CONFIG\n    if len(a) == 3 and a[1] == \"--config\":\n        ruta, a = a[2], a[:1]\n    if len(a) != 1 or a[0] not in PERFILES:\n        pinta(\"uso: recursos_anfitrion.py %s [--config RUTA]\" % \"|\".join(PERFILES))\n        return 2\n    perfil = a[0]\n    pinta(\"perfil=%s (%s) config=%s\" % (perfil, \"el Mac sin el lab\" if perfil == \"emecas\" else \"el Mac con el lab arriba\", ruta))\n    u = umbrales(perfil, ruta, pinta)\n    faltas = comprobar(u, medidor(), pinta)\n    if not faltas:\n        pinta(\"RESULTADO PASA: el anfitri\u00f3n tiene recursos para el perfil %s\" % perfil)\n        return 0\n    pinta(\"RESULTADO FALLA: NO se arranca por falta de recursos disponibles en el anfitri\u00f3n: \" + \"; \".join(faltas))\n    pinta(\"cierra lo que est\u00e9 ocupando el Mac o relanza en un momento m\u00e1s tranquilo\")\n    extra(pinta)\n",
"\ndef main(a, pinta=pinta_, medidor=None, extra=glotones, sistema=None):\n    ruta = CONFIG\n    if len(a) == 3 and a[1] == \"--config\":\n        ruta, a = a[2], a[:1]\n    if len(a) != 1 or a[0] not in PERFILES:\n        pinta(\"uso: recursos_anfitrion.py %s [--config RUTA]\" % \"|\".join(PERFILES))\n        return 2\n    perfil = a[0]\n    sistema = sistema or platform.system()\n    pinta(\"perfil=%s (%s) sistema=%s config=%s\" % (\n        perfil, \"sin el lab\" if perfil == \"emecas\" else \"con el lab arriba\", sistema, ruta))\n    if sistema == \"Linux\":\n        pinta(\"%s: no aplica en Linux\" % \", \".join(SOLO_MACOS))\n    u = umbrales(perfil, ruta, pinta, sistema)\n    faltas = comprobar(u, medidor() if medidor else medir(sistema=sistema), pinta, sistema)\n    if not faltas:\n        pinta(\"RESULTADO PASA: el anfitri\u00f3n tiene recursos para el perfil %s\" % perfil)\n        return 0\n    pinta(\"RESULTADO FALLA: NO se arranca por falta de recursos disponibles en el anfitri\u00f3n: \" + \"; \".join(faltas))\n    pinta(\"cierra lo que est\u00e9 ocupando el anfitri\u00f3n o relanza en un momento m\u00e1s tranquilo\")\n    extra(pinta)\n"
]
]
},
{
"ruta": "scripts/emecas/test_emecas_run.sh",
"partida": "4e4d9f118dd852c67c5b954a63e4282f4f8c844a5d4887bf772172edf8dc2a26",
"llegada": "6b1c277098a73a842800019c21734c816d0d58653a7820881164ee0439a23141",
"anclas": [
[
"printf '#!/bin/bash\\ncat \"$T/ps.txt\"\\n' > \"$T/bin/ps\"\nprintf '#!/bin/bash\\nshift\\nexec \"$@\"\\n' > \"$T/bin/caffeinate\"\nprintf '#!/bin/bash\\necho \"$*\" >> \"$T/make.txt\"\\necho corrida falsa\\nexit 3\\n' > \"$T/bin/make\"\n",
"printf '#!/bin/bash\\ncat \"$T/ps.txt\"\\n' > \"$T/bin/ps\"\nprintf '#!/bin/bash\\necho \"caffeinate $1\" >> \"$T/despierto.txt\"\\nshift\\nexec \"$@\"\\n' > \"$T/bin/caffeinate\"\nprintf '#!/bin/bash\\n[ \"$1\" = -s ] && cat \"$T/sistema\"\\n' > \"$T/bin/uname\"; echo Darwin > \"$T/sistema\"\n# systemd-inhibit de mentira: rc de $T/inhibe_rc; apunta la orden que le mandan sostener\nprintf '#!/bin/bash\\nwhile [[ \"$1\" == --* ]]; do shift; done\\n[ \"$(cat \"$T/inhibe_rc\")\" = 0 ] || exit 1\\necho \"inhibe $1\" >> \"$T/despierto.txt\"\\n' > \"$T/bin/systemd-inhibit\"\nprintf '#!/bin/bash\\necho \"$*\" >> \"$T/make.txt\"\\necho corrida falsa\\nexit 3\\n' > \"$T/bin/make\"\n"
],
[
"\nprepara \"$MAKE_VIVO\"; mira; [[ \"$out\" == *\"VIVA SIN LANZADOR (make pid 900)\"* ]]; caso \"watch: make vivo sin lanzador\" $?\n",
"\n# [EMECAS-LINUX-D366]\nlimpio() { rm -f \"$T/despierto.txt\"; prepara \"    1 /sbin/init\" 0; }\nregistro() { cat \"$D/emecas_actual.log\"; }\nlimpio; corre; lanza && [ \"$(cat \"$T/despierto.txt\")\" = \"caffeinate -dims\" ]; caso \"macOS: make bajo caffeinate\" $?\necho Linux > \"$T/sistema\"; echo 0 > \"$T/inhibe_rc\"\nlimpio; corre; for _ in 1 2 3 4 5 6 7 8 9 10; do [ \"$(wc -l < \"$T/despierto.txt\")\" -ge 2 ] && break; /bin/sleep 0.2; done\nlanza && [ \"$(xargs < \"$T/despierto.txt\")\" = \"inhibe true inhibe tail\" ] && registro | grep -q 'no se dormira'; caso \"Linux: systemd-inhibit aparte y make sin caffeinate\" $?\necho 1 > \"$T/inhibe_rc\"; limpio; corre; lanza && [ ! -e \"$T/despierto.txt\" ] && registro | grep -q 'AVISO: systemd-inhibit'; caso \"Linux sin permiso para inhibir: lo dice y lanza\" $?\nrm \"$T/bin/systemd-inhibit\"; echo Darwin > \"$T/sistema\"\n\nprepara \"$MAKE_VIVO\"; mira; [[ \"$out\" == *\"VIVA SIN LANZADOR (make pid 900)\"* ]]; caso \"watch: make vivo sin lanzador\" $?\n"
]
]
},
{
"ruta": "scripts/emecas/test_recursos_anfitrion.py",
"partida": "382508f3c27eb6fc3e8594f631ecf17765a20dd6c3b26d631127e760828638e6",
"llegada": "60b7db9d2c6872dcbb75f29f7eb466dfed1e9bc6207b4db6db246689b447eeea",
"anclas": [
[
"\ndef corre(perfil, medidas, ruta=None):\n    lineas = []\n    rc = ra.main([perfil, \"--config\", ruta or ra.CONFIG], pinta=lineas.append, medidor=lambda: dict(medidas),\n                 extra=lambda p: p(\"GLOTONES\"))\n    return rc, \"\\n\".join(lineas)\n",
"\ndef corre(perfil, medidas, ruta=None, sistema=\"Darwin\"):\n    lineas = []\n    rc = ra.main([perfil, \"--config\", ruta or ra.CONFIG], pinta=lineas.append, medidor=lambda: dict(medidas),\n                 extra=lambda p: p(\"GLOTONES\"), sistema=sistema)\n    return rc, \"\\n\".join(lineas)\n"
],
[
"\nclass Medidas(unittest.TestCase):\n",
"\nclass Linux(unittest.TestCase):\n    \"\"\"[EMECAS-LINUX-D366] las mismas reglas con las medidas de /proc y sin la presi\u00f3n de macOS.\"\"\"\n    INFO = {\"MemTotal\": 65000000, \"MemAvailable\": 58500000, \"SwapTotal\": 8388608, \"SwapFree\": 8130560}\n\n    def mide(self, info):\n        return ra.medir(lee=lambda k: self.fail(\"sysctl en Linux\"), carga=lambda: (1.0, 3.5, 2.0), sistema=\"Linux\",\n                        disco=lambda r: type(\"D\", (), {\"free\": 700 * 1024 ** 3})(), memoria=lambda: info)\n\n    def test_medidas(self):\n        self.assertEqual(self.mide(self.INFO), {\"carga_5min\": 3.5, \"swap_usado_mb\": 252.0, \"nivel_memoria\": 90, \"disco_libre_gb\": 700.0})\n        self.assertEqual(self.mide(dict(self.INFO, SwapTotal=0, SwapFree=0))[\"swap_usado_mb\"], 0.0)  # sin swap: 0, medido\n\n    def test_pasa_y_dice_lo_que_no_aplica(self):\n        rc, txt = corre(\"emecas\", self.mide(self.INFO), sistema=\"Linux\")\n        self.assertEqual(rc, 0, txt)\n        self.assertIn(\"presion_memoria_max: no aplica en Linux\", txt)\n        self.assertEqual(txt.count(\"\\nPASA \"), 4)\n\n    def test_sin_memoria_o_sin_poder_medirla_no_arranca(self):\n        rc, txt = corre(\"emecas\", self.mide(dict(self.INFO, MemAvailable=45000000)), sistema=\"Linux\")\n        self.assertEqual(rc, 1)\n        self.assertIn(\"nivel de memoria disponible (%): 69.00 (m\u00ednimo 70)\", txt)\n        for falta in self.INFO:\n            i = {k: v for k, v in self.INFO.items() if k != falta}\n            self.assertEqual(corre(\"emecas\", self.mide(i), sistema=\"Linux\")[0], 1, falta)\n        self.assertEqual(corre(\"emecas\", self.mide({}), sistema=\"Linux\")[1].count(\"NO MEDIDO (umbral\"), 2)\n\n    def test_leer_meminfo(self):\n        ruta = config(\"MemTotal:       65000000 kB\\nMemAvailable:   58500000 kB\\nHugePages_Total:       0\\nActive(anon): 5 kB\\n\")\n        self.assertEqual(ra.meminfo(ruta), {\"MemTotal\": 65000000, \"MemAvailable\": 58500000})\n        self.assertEqual(ra.meminfo(\"/no/existe\"), {})\n\n    def test_en_macos_la_presion_sigue_contando(self):\n        self.assertEqual(corre(\"emecas\", dict(SANO_SIN_LAB, presion_memoria=2))[0], 1)\n\n    @unittest.skipUnless(sys.platform.startswith(\"linux\"), \"solo en Linux\")\n    def test_esta_maquina_se_puede_medir(self):\n        self.assertNotIn(None, ra.medir(sistema=\"Linux\").values())\n        lineas = []\n        ra.glotones(lineas.append)\n        self.assertGreater(len(lineas), 2)\n\n\nclass Medidas(unittest.TestCase):\n"
]
]
},
{
"ruta": "scripts/etcd_ha/d312_pki.sh",
"partida": "8d5e842c266ba38426ff6721e692e24410152e86badee0652676581c3530f64d",
"llegada": "22c5d2332e7940a6779c343f4d4a427bcbf24176cfe69718c44c7abe419aa2f1",
"anclas": [
[
"    # Clientes: una instancia por rol en el PR1 (CN = OU = nombre con el que cada componente se registra hoy)\n    for r in sniffer ml-detector firewall-acl-agent admin argus-infra argus-vault-unseal; do firmar \"$r\" \"$r\" \"$r\" clientAuth \"\"; done\n    comprobar\n",
"    # Clientes: una instancia por rol en el PR1 (CN = OU = nombre con el que cada componente se registra hoy)\n    # [EMECAS-LINUX-D366] todos los que pide el Vagrantfile (test_pki_nodos.sh, T5): el del conversor solo se creaba a mano\n    for r in sniffer ml-detector firewall-acl-agent bronze-to-gold-converter admin argus-infra argus-vault-unseal; do firmar \"$r\" \"$r\" \"$r\" clientAuth \"\"; done\n    comprobar\n"
]
]
},
{
"ruta": "scripts/etcd_ha/test_pki_nodos.sh",
"partida": "7b64a52474af361daa3186715b8905878aa8835baa7d2b026bf1632801003aec",
"llegada": "e3747b06fae8ec92d2f98202d2c64a64c7fa7653079fa7d8585d9b078a2adb18",
"anclas": [
[
"#   T4 falla cuando debe (CA): un certificado de nodo firmado por OTRA CA hace fallar 'nodos' (comprobar: verify).\nset -u\n",
"#   T4 falla cuando debe (CA): un certificado de nodo firmado por OTRA CA hace fallar 'nodos' (comprobar: verify).\n#   T5 una PKI reci\u00e9n creada (init y nodos) tiene todos los ficheros que el Vagrantfile copia de ARGUS_PKI_DIR\n#      [EMECAS-LINUX-D366]: en una m\u00e1quina nueva no hay otra. Y si falta uno, lo ve.\nset -u\n"
],
[
"echo \"[TEST-PKI-NODOS] T4 PASA: un certificado de otra CA hace fallar (verify=FALLA en vault-control-1.crt)\"\necho \"[TEST-PKI-NODOS] RESULTADO PASA\"\n",
"echo \"[TEST-PKI-NODOS] T4 PASA: un certificado de otra CA hace fallar (verify=FALLA en vault-control-1.crt)\"\n\n# T5\nruby -e 'puts File.binread(\"Vagrantfile\").scan(/%w\\[([^\\]]*)\\]\\.each do \\|f\\|(.*?)^\\s*end\\b/m).select { |_, c| c.include?(\"ARGUS_PKI_DIR\") }.flat_map { |l, _| l.split }.uniq' > \"$T/pide.txt\"\nawk -F'\\t' '$1 == \"nodo\" {print \"etcd-\" $2 \".crt\"; print \"etcd-\" $2 \".key\"}' \"$T/lista.txt\" >> \"$T/pide.txt\"\ngrep -qx 'sniffer.key' \"$T/pide.txt\" && grep -qx 'vault.crt' \"$T/pide.txt\" && grep -qx 'argus-vault-unseal.key' \"$T/pide.txt\" \\\n  || { cat \"$T/pide.txt\"; falla \"T5: no se ha le\u00eddo la lista del Vagrantfile\"; }\nfaltan() { while read -r f; do [ -s \"$1/$f\" ] || echo \"$f\"; done < \"$T/pide.txt\"; }\nF=$(faltan \"$T/otra\"); [ -z \"$F\" ] || falla \"T5: el Vagrantfile pide y la PKI nueva no tiene: $(echo $F)\"\nrm \"$T/otra/sniffer.key\"; [ \"$(faltan \"$T/otra\")\" = sniffer.key ] || falla \"T5: no ve que falta sniffer.key\"\necho \"[TEST-PKI-NODOS] T5 PASA: una PKI nueva tiene los $(wc -l < \"$T/pide.txt\" | tr -d ' ') ficheros que pide el Vagrantfile\"\necho \"[TEST-PKI-NODOS] RESULTADO PASA\"\n"
]
]
},
{
"ruta": "docs/EMECAS_LINUX.md",
"partida": null,
"llegada": "387b70ce5bf770b899305e5b7baca8886f790e336dbb291f9cc25249f1ec452c",
"contenido": "# El EMECAS en una m\u00e1quina Linux propia\n\n[EMECAS-LINUX-D366] DEBT-EMECAS-MAQUINA-PROPIA-001. La m\u00e1quina todav\u00eda no existe: lo que aqu\u00ed dice \u00abmedido\u00bb se midi\u00f3 el DAY366 en un\nLinux sin VirtualBox; lo dem\u00e1s se mide con ella delante.\n\n## La m\u00e1quina\nx86-64 (las VMs son amd64: ni ARM ni Apple Silicon), 8 n\u00facleos o m\u00e1s, 64 GB de RAM (m\u00ednimo 32: las 8 VMs suman 20 GB), NVMe de\n1 TB con buen TBW. Debian o similar, con: `git`, `make`, `perl`, `ruby`, `python3`, `openssl`, `ssh`, VirtualBox y Vagrant de sus\nmantenedores, en las versiones del Mac (VirtualBox 7.2.10; `vagrant --version` all\u00ed).\n\n## Lo que no viaja en el clon\n| Qu\u00e9 | Hace falta | C\u00f3mo |\n|---|---|---|\n| PKI del lab, `~/argus-pki` (o `ARGUS_PKI_DIR`) | S\u00ed | Una propia de esta m\u00e1quina; las claves del Mac no se copian: `bash scripts/etcd_ha/d312_pki.sh init ~/argus-pki` y, desde la ra\u00edz del repo, `bash scripts/etcd_ha/d312_pki.sh nodos ~/argus-pki` |\n| `dist/cache-debian/` (unos 620 MB) | No, pero evita volver a ped\u00edrselos a Debian | `rsync` desde el Mac; cada VM comprueba cada paquete con el SHA256 del \u00edndice firmado |\n| `ml-detector/models/production/level1/level1_attack_detector.onnx` | Hoy no: `ml.level1.enabled` es `false` | `*.onnx` est\u00e1 en `.gitignore`: al encender esa cabeza hay que decidir de d\u00f3nde sale |\n| `logs/`, `datasets/` | No para el EMECAS | |\n| El arreglo de puertos de Vagrant (hashicorp/vagrant#13845) | No: es un fallo de macOS | |\n\n## Lanzarlo y vigilarlo por SSH\nSobre su propio clon y en un commit fijo, para que el Mac siga libre:\n```\ngit fetch && git switch --detach COMMIT && git status --short\nnohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null 2>&1 &\nsleep 5; bash scripts/emecas/emecas_watch.sh 60\n```\nCerrar la sesi\u00f3n SSH no lo para. `emecas_run.sh` pide a systemd que la m\u00e1quina no se duerma; por SSH puede no dejarle, y entonces lo\ndice al principio del log.\n\n## Qu\u00e9 cambia respecto a macOS\n- `anfitrion-recursos` mide el swap y la memoria en `/proc/meminfo`. La presi\u00f3n de memoria es solo de macOS: \u00abno aplica\u00bb. Los umbrales\n  son los del Mac; los de `lab_e2e` suelto pueden no valer con 32 GB, porque las VMs dejan libre menos del 60 %.\n- Los tests del anfitri\u00f3n que no usan VMs pasan en Linux (medido DAY366).\n- Ning\u00fan fichero ni `#include` depende de que el disco no distinga may\u00fasculas (medido DAY366: 3259 `#include`).\n\n## Por medir con la m\u00e1quina\n1. VirtualBox con KVM cargado: si las VMs no arrancan, `lsmod | grep kvm`.\n2. La red solo-anfitri\u00f3n `192.168.56.0/24` y los permisos de `/vagrant` (`make test-montaje-vagrant`, `make montaje-vagrant`).\n3. Un EMECAS+++ completo, como referencia de tiempos, y con \u00e9l los umbrales de `recursos_anfitrion.json`.\n4. Lo que escribe en el disco: `smartctl -A` antes y despu\u00e9s.\n"
}
]
""")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo, modo = c["contenido"], 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + " no tiene el sha256 de partida (" + sha(datos) + ")")
        if c["llegada"] is None:
            salida.append((ruta, None, None))
            continue
        nuevo, modo = datos.decode("utf-8"), stat.S_IMODE(os.stat(ruta).st_mode)
        for viejo, puesto in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces")
            nuevo = nuevo.replace(viejo, puesto)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + " no llega a su sha256")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    if nuevo is None:
        os.remove(ruta)
        print("borrado " + ruta)
        continue
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    tmp = ruta + ".d366"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print("escrito " + ruta + "  " + sha(nuevo))
print("HECHO: " + str(len(salida)) + " ficheros")
