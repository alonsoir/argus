#!/usr/bin/env python3
"""d359_docs_madrugada.py - docs de la madrugada de DAY359: BACKLOG y prompt de continuidad (#268-#271).

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_docs_madrugada.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'docs/BACKLOG.md',
  'antes': '5cb93ef8dae181434061dc6ea7e95b990c402aa3f2dfd5ebe5a5cde0c8e3c7c5',
  'despues': 'ee194822728514c6da625e333a360ddf4b0f18cb833f907c451de456050c8fee',
  'trozos': [(12477,
    [],
    ['## DAY359 (madrugada) \u2014 semgrep 1.189.0 (#270) y `/vagrant` igual en todas las VMs (#271) [MONTAJE-VAGRANT-D359]',
     '',
     'Dos PR apilados con un EMECAS+++ **VERDE en 5h19m50s** sobre `3225ee7b0` (17-dic, de 03:36:19 a 08:56:09, 72 pasos,',
     '`emecas_20261217_033618.log`). El anterior, de 70 pasos, tard\xf3 5h47m47s.',
     '',
     '### Hecho',
     '- **#270, DEBT-AUDIT-SEMGREP-DEPENDABOT-001, sigue ABIERTA** [SEMGREP-1189-D359]: semgrep 1.187.0 -> 1.189.0 y',
     '  opentelemetry 1.37.0 -> 1.45.3. Corrige 2 de las 8 alertas; quedan 6 (5 de `mcp`, 1 de `wcmatch`), porque semgrep a\xfan fija',
     '  esas versiones. El resto del lock sigue en las versiones de DAY340; salen `importlib-metadata`, `zipp` y',
     '  `ruamel-yaml-clib`. La cabecera del lock ya dice que `audit-semgrep` es un paso del EMECAS.',
     '- **#271, DEBT-LAB-RUNTIME-STANDARD-001, parte e, HECHA**: el `client` era la \xfanica VM sin `mount_options` en su',
     '  `synced_folder`. Ahora monta `/vagrant` como las dem\xe1s (`dmode=775,fmode=775,exec`).',
     '  - `montaje-vagrant`, en el EMECAS tras `kernel-homogeneo` (30 s): en las 8 VMs lanza por su ruta un `.sh` que en git va en',
     '    644, y exige 775 en \xe9l y en su directorio.',
     '  - `test-montaje-vagrant` (Mac, 15 casos, 15 s): el `Vagrantfile` lo declara igual en todas, y la comprobaci\xf3n con un vagrant',
     '    falso. Cae con el `Vagrantfile` anterior.',
     '',
     '### Medido',
     '- En el `client`, `scripts/fetch_neris.sh` se ve\xeda en 644 y no se pod\xeda ejecutar; en `suricata`, en 775. Los dos, `vboxsf`.',
     '- `make montaje-vagrant` en el lab: el `client` en rojo y 7 en verde; tras el cambio y `vagrant reload client`, las 8 en verde.',
     '- `audit-taint` con semgrep 1.187.0 y 1.189.0, fuera del lab: lo mismo con los dos (0 hallazgos con `argus-taint.yml` y con las',
     '  reglas de C), y los dos cazan un fichero malo puesto a prop\xf3sito. Con 1.189.0, limpio tambi\xe9n en el defender.',
     '- Los 67 hashes del lock, iguales a los de la API de PyPI. Ninguno retirado.',
     '',
     '### Lecciones DAY359',
     '- **Un lock se sube con el anterior como restricci\xf3n** (`pip download -c`): resolver desde cero sub\xeda adem\xe1s paquetes que',
     '  semgrep no ped\xeda cambiar.',
     '- **El cierre se resuelve con el Python de destino**: con un Python 3.13 y `--python-version 3.11` sali\xf3 otra versi\xf3n de',
     '  `bracex` que con un Python 3.11.',
     '- **Un montaje se comprueba ejecutando algo en \xe9l**, no leyendo el `Vagrantfile`.',
     ''])]},
 {'f': 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md',
  'antes': '32afd7b714bdecac053579e2f27ea31eb207a059f7c4270e9c3475e1c3590796',
  'despues': 'a223bab0ebe706c80d0033f3816417bd98c0e03b225c94b3c138798a3477b738',
  'trozos': [(0,
    ['# aRGus NDR \u2014 prompt de continuidad DAY359 (sigue de DAY358)'],
    ['# aRGus NDR \u2014 prompt de continuidad DAY359, ma\xf1ana (sigue de la madrugada de DAY359)']),
   (14,
    [],
    ['- **DAY359, madrugada** (detalle en `docs/BACKLOG.md`, secci\xf3n \xabDAY359 (madrugada)\xbb): main en el merge del PR de docs; antes,',
     '  `9dd5012e0` (merge del #271). Dos PR apilados con un EMECAS+++ **VERDE en 5h19m50s** sobre `3225ee7b0` (72 pasos).',
     '  - **#270**: semgrep 1.189.0 y opentelemetry 1.45.3; de las 8 alertas de Dependabot quedan 6 (`mcp` y `wcmatch`).',
     '  - **#271**: DEBT-LAB-RUNTIME-STANDARD-001, parte e. El `client` monta `/vagrant` como las dem\xe1s VMs; `montaje-vagrant` lo',
     '    comprueba en las 8 dentro del EMECAS. Queda la parte **d**.',
     '  - Sin EMECAS, solo docs: #268 (dos investigaciones para despu\xe9s del n\xfacleo, no antes de agosto de 2027:',
     '    `docs/backlog/BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001.md` y `BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001.md`) y #269.',
     '  - Ramas mergeadas y borradas en local. Archivo: `archivo/parcheadores-d359`. Lab: el del EMECAS verde de `3225ee7b0`.']),
   (44,
    ['  - Pendiente de Alonso: enviar el informe a los mantenedores de Falco (copia en `logs/lab/day357` del Mac). Hasta que',
     '    respondan, el detalle no va al repo ni a las ramas de archivo.'],
    ['  - El informe a los mantenedores de Falco se envi\xf3 el 15-dic-2026 (copia en `logs/lab/day357` del Mac); a 17-dic, sin',
     '    respuesta. Hasta que respondan, el detalle no va al repo ni a las ramas de archivo.']),
   (215,
    ['- **Dependabot**: las 8 alertas del lock de semgrep siguen (DEBT-AUDIT-SEMGREP-DEPENDABOT-001; el push del 3-dic: 1',
     '  high, 7 moderate); decisi\xf3n de Alonso.'],
    ['- **Dependabot**: del lock de semgrep quedan 6 alertas (DEBT-AUDIT-SEMGREP-DEPENDABOT-001; 1 high, 5 moderate) desde el #270.',
     '  No mergear sus PR sobre ese lock: rompen la versi\xf3n exacta que pide semgrep y los hashes medidos.']),
   (228,
    ['## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY358)',
     '0. **DEBT-LAB-RUNTIME-STANDARD-001, partes d y e** (ver el punto 2). DEBT-VAULT-SMOKE-SIN-VAULT-001 y'],
    ['## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY359)',
     '0. **DEBT-LAB-RUNTIME-STANDARD-001, parte d** (ver el punto 2); la e, hecha DAY359 (#271). DEBT-VAULT-SMOKE-SIN-VAULT-001 y']),
   (235,
    ['   DAY356, c2 y c3 DAY357; quedan **d** las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
     '   formato clave=valor y su aviso peri\xf3dico, regla DAY291; **e** el `Permission denied` de `/vagrant/*.sh` en el client,',
     '   por medir en la VM), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las'],
    ['   DAY356, c2 y c3 DAY357, e DAY359; queda **d**: las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
     '   formato clave=valor y su aviso peri\xf3dico, regla DAY291), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las']),
   (577,
    ['  (`provisioning/ml-entreno/requirements.txt`, 10 wheels cp311 con sha256) y semgrep 1.187.0'],
    ['  (`provisioning/ml-entreno/requirements.txt`, 10 wheels cp311 con sha256) y semgrep 1.189.0']),
   (590,
    ['  apt ni hace falta (nadie importa `network_security_pb2.py`). semgrep, solo en su venv opcional'],
    ['  apt ni hace falta (nadie importa `network_security_pb2.py`). semgrep, solo en su venv'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_docs_madrugada.py")
    escribir = []
    for x in FICHEROS:
        if not x["antes"] and os.path.lexists(x["f"]):
            sys.exit("PARADA: %s ya existe (nada escrito)" % x["f"])
        try:
            b = b""
            if x["antes"]:
                with open(x["f"], "rb") as g:
                    b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        h = hashlib.sha256(b).hexdigest()
        if h == x["despues"]:
            sys.exit("PARADA: %s ya tiene el cambio (nada escrito)" % x["f"])
        if x["antes"] and h != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s: el resultado no es el esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n))
    for f, n in escribir:
        os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
        with open(f, "wb") as g:  # sobre el mismo fichero: conserva el modo
            g.write(n)
        print("OK %s  %s" % (hashlib.sha256(n).hexdigest(), f))


main()
