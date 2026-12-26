#!/usr/bin/env python3
"""d368_docs.py — rama docs/d368 [DOCS-D368]: sección DAY368 del BACKLOG y prompt de continuidad para DAY369.

Uso (Mac, raíz del repo, desde main):  python3 scripts/etcd_ha/d368_docs.py
Si un sha256 o un ancla no cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

# (fichero, sha256 de partida, sha256 de llegada, [(viejo, nuevo)])
CAMBIOS = [('docs/BACKLOG.md',
  'aa55552a9061d86f8d1bee038f6ca79c2cdbed7c7696e5590d251db5da10163c',
  '426d17303d4d33ebed4a793963852ca46aea3d2f206b97f742e65e5da0f69999',
  [('- **DEBT-BRONCE-SINTETICO-EN-LAB-001 — ABIERTA (nueva DAY339)**: medir',
    '- **DEBT-BRONCE-SINTETICO-EN-LAB-001 — CERRADA DAY368 (nueva DAY339; ver «DAY368»)**: medir'),
   ('- **DEBT-COMMON-CTEST-SIN-LANZAR-001 — ABIERTA (nueva DAY346, menor)**: los',
    '- **DEBT-COMMON-CTEST-SIN-LANZAR-001 — CERRADA DAY368 (nueva DAY346, menor; ver «DAY368»)**: los'),
   ('- **DEBT-EMECAS-RELOAD-ESTADO-001** (nueva, menor): tras', '- **DEBT-EMECAS-RELOAD-ESTADO-001** (nueva, menor; **CERRADA DAY368**): tras'),
   ('- **Ansible 2.14 convierte en objeto una variable con texto JSON**: se lee con `lookup` dentro de cada expresión.\n',
    '- **Ansible 2.14 convierte en objeto una variable con texto JSON**: se lee con `lookup` dentro de cada expresión.\n'
    '\n'
    '## DAY368 — tests que nadie corría, el reload comprobado y el bronce sin filas sintéticas [COMMON-CTEST-D368] [RELOAD-ESTADO-D368] '
    '[BRONCE-SINTETICO-D368]\n'
    '\n'
    'Tres ramas apiladas, un PR por tema: #317 (`fix/d368-common-ctest`), #318 (`fix/d368-reload-estado`) y #319\n'
    '(`fix/d368-bronce-sintetico`). Un EMECAS+++ **VERDE en 5h26m03s** sobre `15f9208a` (85 pasos). main, tras los tres merges, es\n'
    'idéntico a ese commit (`diff` vacío).\n'
    '\n'
    '### Hecho\n'
    '- **DEBT-COMMON-CTEST-SIN-LANZAR-001, CERRADA** (#317): los 14 tests de `common/` entran en `test-libs`, y con ello en el EMECAS.\n'
    '  - `test_ntp_health_check` solo se registraba con `ARGUS_VAULT_ENABLED=ON`: el pipeline no lo compilaba (el BACKLOG de DAY346 decía que\n'
    '    sí). NTP-2 exigía un offset distinto de 0, y chrony da `0.000000000` cuando tira de su reloj local: habría sido un intermitente.\n'
    '  - `test_alert_client` (10 casos) pasa al etcd-server, el único que usa `alert_client.hpp`. `ff67ee16` lo registró y `40f1b75f` lo quitó\n'
    '    sin decirlo (DAY158). No abre conexiones (medido con `strace`).\n'
    '  - Un `common/tests/test_*.cpp` sin `add_test` no deja configurar. `ctest` sin tests sale con 0: ahora, `--no-tests=error`.\n'
    '  - 6 llamadas fuera del `assert`: cppcheck pasa de 12 avisos a 6 en todo el repo, con 0 `[error]`.\n'
    '- **DEBT-EMECAS-RELOAD-ESTADO-001, CERRADA** (#318): paso `vms-en-marcha` detrás de `vagrant-reload`. Si una VM no está `running`, el EMECAS\n'
    '  para ahí y dice cuál, desde cuándo, y cuándo arrancó `VBoxSVC`. Lee cada VM una vez: no ve una caída posterior.\n'
    '- **DEBT-BRONCE-SINTETICO-EN-LAB-001, CERRADA** (#319): las filas las escribía `synthetic_sniffer_injector`, lanzado dos veces por EMECAS+++.\n'
    '  Con `ARGUS_CID_MODE=none` no pone `community_id`: el evento llega al ml-detector y al firewall, pero no al bronce. El test lo comprueba\n'
    '  al acabar; en el EMECAS, limpio las dos veces.\n'
    '- Tres pasos nuevos en el EMECAS (85): `vms-en-marcha`, `test-vms-en-marcha` (18 casos) y `test-bronce-sin-sinteticos` (15).\n'
    '\n'
    '### Medido\n'
    '- El bronce tenía 193 ficheros con filas sintéticas: 183 solo con ellas y 10 mezclados, 19 704 filas sintéticas y 17 543 reales. Alonso\n'
    '  borró los 183 (4,9 MB). Quedan los 10: al entrenar se descartan las filas cuyo `event_id` empieza por `synthetic-`.\n'
    '- Los `.csv.tmp` abandonados eran 1314 (245 vacíos), ninguno posterior al 22-dic: el #303 (DAY365) los cortó de raíz.\n'
    '- `mitre-check` 12m41s, frente a 18m46s en DAY367, que quedó sin explicar: hoy, 14 610 eventos de argus en el grafo (allí, 18 096), 31 de\n'
    '  suricata y 1244 de zeek; 1220 flujos corroborados, invariante 0. La causa sigue sin medirse.\n'
    '- `lab-e2e` 2h00m, `audit` 30m56s (25m13s en DAY367), `bootstrap` 26m58s, `test-all` 16m07s.\n'
    '- El Mac (`medir_mac.sh`): CPU limitada por macOS en 314 de 325 muestras, media del 62,7 %; 293 771 MB escritos en disco.\n'
    '\n'
    '### Rama lista para la siguiente pila: `fix/d368-tests-dormidos` (`96b34deb`, en GitHub, sin PR)\n'
    '- **DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001 — NUEVA DAY368, HECHA en la rama**; se cierra al mergearla con su EMECAS (decisión de Alonso\n'
    '  DAY368). El `ctest` de `plugin-loader` decía `No tests were found!!!` y el paso salía verde: `BUILD_TESTS` estaba en `OFF`, y\n'
    '  `test_invoke_all` pedía `libplugin_hello.so`, que el lab no instala.\n'
    '- Ahora se compila, usa `libplugin_test_message.so` y exige su firma: cae sin firma, con ella alterada y con tres defectos provocados.\n'
    '- Fuera cuatro ficheros de test que nadie compila (tres vacíos del firewall y `test_payload_analyzer_no_gtest.cpp`, un duplicado) y\n'
    '  `--no-tests=error` en los otros 21 `ctest` del `Makefile`; los de tsan, no.\n'
    '- Probada en el lab: `pipeline-build`, `sign-plugins`, `test-libs`, `test-components` y los tres adaptadores, todo en verde.\n'
    '\n'
    '### Deudas y notas\n'
    '- **DEBT-SNIFFER-PAYLOAD-ANALYZER-001, sigue ABIERTA** (DAY309): `test_payload_analyzer` se compila y nadie lo ejecuta; falla 4 de 18, los\n'
    '  mismos. Se decide con la cabeza de ransomware.\n'
    '- **Por decidir por Alonso**: qué hacer con los 1314 `.csv.tmp` antiguos del bronce.\n'
    '- Dependabot: siguen las 7 alertas (1 alta y 6 moderadas) de DAY367.\n'
    '\n'
    '### Lecciones DAY368\n'
    '- **Un paso verde no prueba que se ejecutara un test**: `ctest` sin tests sale con 0; se busca el número de tests en la salida.\n'
    '- **Un test dormido se lee antes de despertarlo**: dos de los tres traían un fallo propio (el offset 0 y el plugin que no existe).\n'
    '- **Antes de proponer un cambio, buscar su deuda en el BACKLOG**: `test_payload_analyzer` ya la tenía desde DAY309.\n'
    '- **`pipeline-build` reinstala el plugin e invalida su firma**: `make sign-plugins` antes de los tests.\n'
    '- **`vagrant up --no-provision` no arranca el Vault de desarrollo del defender**: `pipeline-status` lo da por parado, y no es un fallo.\n'
    '- **`paso N/M`: la M sale de la última corrida verde**, no del `Makefile` actual.\n')]),
 ('docs/continuity/PROMPT_CONTINUE_CLAUDE.md',
  '8b3e55055f9ed7f968f0f60f41c32e462d654b6f912ea671725c5f1a55600968',
  '742f429818faf01bbc92319362885496b361fb80b26e327578bffaff094cef2c',
  [('# aRGus NDR — prompt de continuidad DAY368 (sigue de DAY367)', '# aRGus NDR — prompt de continuidad DAY369 (sigue de DAY368)'),
   ('## Dónde estamos\n',
    '## Dónde estamos\n'
    '- **DAY368** (detalle en `docs/BACKLOG.md`, sección DAY368): main en el merge del PR de docs; antes, `46906385` (merge del #319). Tres PR\n'
    '  apilados con un EMECAS+++ **VERDE en 5h26m03s** sobre `15f9208a` (85 pasos).\n'
    '  - **#317**: DEBT-COMMON-CTEST-SIN-LANZAR-001, **CERRADA**. Los 14 tests de `common/` van en `test-libs`; `test_alert_client`, en el '
    'etcd-server.\n'
    '  - **#318**: DEBT-EMECAS-RELOAD-ESTADO-001, **CERRADA**. Paso `vms-en-marcha` detrás de `vagrant-reload`.\n'
    '  - **#319**: DEBT-BRONCE-SINTETICO-EN-LAB-001, **CERRADA**. El inyector del EMECAS ya no escribe en el bronce (`ARGUS_CID_MODE=none`). '
    'Borrados\n'
    '    los 183 ficheros solo sintéticos; quedan 10 mezclados: al entrenar, fuera las filas con `event_id` `synthetic-*`.\n'
    '  - **Rama lista, sin PR, para abrir la siguiente pila**: `fix/d368-tests-dormidos` (`96b34deb`): el test de `plugin-loader`, cuatro ficheros\n'
    '    de test muertos fuera y `--no-tests=error` en los `ctest`. Probada en el lab; le falta su EMECAS (decisión de Alonso DAY368).\n'
    '  - **Por decidir por Alonso**: los 1314 `.csv.tmp` antiguos del bronce (ninguno posterior al 22-dic; los cortó el #303).\n'
    '  - Ramas mergeadas (borrar en local): `fix/d368-common-ctest`, `-reload-estado` y `-bronce-sintetico`. Archivo: `archivo/parcheadores-d368`.\n'
    '    Lab: el del EMECAS verde de `15f9208a`, con `fix/d368-tests-dormidos` compilada encima.\n'),
   ('ransomware en enero: DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001 (medir; toca Vault, como el PR2c), DEBT-EMECAS-RELOAD-ESTADO-001 (ya ha\n'
    '   tirado dos EMECAS), DEBT-COMMON-CTEST-SIN-LANZAR-001 (tests que nadie corre), DEBT-BRONCE-SINTETICO-EN-LAB-001 y el punto 3\n'
    '   (los datos con los que se entrenará ransomware) y DEBT-CONFIG-JSON-ESTRICTO-001 (en el despliegue ya se\n'
    '   comprueba, DAY367; falta en los componentes). Lista completa:',
    'ransomware en enero. **Hechas DAY368**: el reload, los tests de `common/` y el bronce sintético. **Quedan**: la rama\n'
    '   `fix/d368-tests-dormidos` (DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001, primera de la siguiente pila), el punto 3 (los datos con los que se\n'
    '   entrenará ransomware), DEBT-CONFIG-JSON-ESTRICTO-001 (en el despliegue ya se comprueba, DAY367; falta en los componentes) y, justo antes\n'
    '   del PR2c, DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001 (medir; toca Vault, como el PR2c). Lista completa:'),
   (' sin prisa), DEBT-EMECAS-RELOAD-ESTADO-001 (nueva\n'
    '   DAY356: tras `vagrant-reload`, todas las VMs `running` o fallo que diga cuáles y si `VBoxSVC` se reinició), la\n'
    '   limpieza',
    ' sin prisa), la\n   limpieza'),
   ('   DAY347), DEBT-COMMON-CTEST-SIN-LANZAR-001 (nueva DAY346), DEBT-LAB-APT', '   DAY347), DEBT-LAB-APT'),
   ('   DEBT-BRONCE-SINTETICO-EN-LAB-001 (medir qué generador escribe `synthetic-*` en el bronce real),\n', ''),
   ('  DAY339, DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n',
    '  DAY339, DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001.\n'),
   ('## Lecciones medidas (DAY334-367)\n',
    '## Lecciones medidas (DAY334-368)\n'
    '- **Un paso verde no prueba que se ejecutara un test** (DAY368, `plugin-loader`): `ctest` sin tests sale con 0; mirar cuántos ha corrido.\n'
    '- **Un test dormido se lee antes de despertarlo** (DAY368): dos de tres traían un fallo propio.\n'
    '- **Antes de proponer un cambio, buscar su deuda en el BACKLOG** (DAY368: `test_payload_analyzer`, abierta desde DAY309).\n'
    '- **`vagrant up --no-provision` no arranca el Vault de desarrollo del defender** (DAY368): `vault: STOPPED` ahí no es un fallo.\n'
    '- **`paso N/M` del EMECAS: la M es la de la última corrida verde** (DAY368: `/82` con 85 pasos).\n'),
   ('- Duraciones EMECAS+++ (verdes): DAY367', '- Duraciones EMECAS+++ (verdes): DAY368 #317+#318+#319 5h26m (85 pasos); DAY367')])]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def main():
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    listos = []
    for ruta, partida, llegada, pares in CAMBIOS:
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != partida:
            fin("%s: sha256 %s, esperaba %s%s" % (ruta, sha(datos), partida, " (ya está aplicado)" if sha(datos) == llegada else ""))
        texto = datos.decode("utf-8")
        for viejo, nuevo in pares:
            if texto.count(viejo) != 1:
                fin("%s: ancla %d veces: %r" % (ruta, texto.count(viejo), viejo[:70]))
            texto = texto.replace(viejo, nuevo)
        salida = texto.encode("utf-8")
        if sha(salida) != llegada:
            fin(ruta + ": el resultado no da el sha256 de llegada")
        listos.append((ruta, salida))
    for ruta, salida in listos:
        tmp = ruta + ".d368tmp"
        with open(tmp, "wb") as f:
            f.write(salida)
        os.chmod(tmp, stat.S_IMODE(os.stat(ruta).st_mode))
        os.replace(tmp, ruta)
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] documentación aplicada")


main()
