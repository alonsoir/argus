#!/usr/bin/env python3
# d369_docs.py - DAY369. Uso, en la raiz del repo: python3 scripts/etcd_ha/d369_docs.py 1
#   1: BACKLOG de DAY369 y prompt de continuidad para DAY370
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada o None si se borra, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/BACKLOG.md': (
            '426d17303d4d33ebed4a793963852ca46aea3d2f206b97f742e65e5da0f69999',
            '034d3422fcf65bdec85a40d3f729e9b371b18f2fb136cb520d1fce8f6f1f635d', [
            (9797, 9798, [
                '### DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001 \u2014 CERRADA DAY369 (#322; nueva DAY327; ver \xabDAY369\xbb)\n',
            ]),
            (12389, 12390, [
                '- **DEBT-TEST-PLANO-CONTROL-ROJO-001 \u2014 CERRADA DAY369 (#324; ver \xabDAY369\xbb)** (menor): `make test-plano-control` falla tambi\xe9n en main limpio, por dos l\xedneas de\n',
            ]),
            (12712, 12713, [
                '  ninguno (**corregido DAY369**: `day288_esperar_estable.sh` s\xed corre, en `lab-e2e`); `scripts/timebase/lab_corrida.sh` y `lab_frio.sh` llaman por su ruta en la ra\xedz a `day288_esperar_estable.sh` y\n',
            ]),
            (12942, 12943, [
                '- **DEBT-CONFIG-JSON-ESTRICTO-001 \u2014 NUEVA DAY364, CERRADA DAY369 (#323; ver \xabDAY369\xbb)** (menor): jsoncpp, con su configuraci\xf3n por defecto, da por bueno un JSON\n',
            ]),
            (13207, 13208, [
                '- **DEBT-CONFIG-JSON-ESTRICTO-001, a medias (CERRADA DAY369)**: `argus-aplicar-config` ya rechaza claves repetidas y texto detr\xe1s del cierre, y todos los\n',
            ]),
            (13249, 13250, [
                '- **DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001 \u2014 NUEVA DAY368, HECHA en la rama, CERRADA DAY369 (#321)**; se cierra al mergearla con su EMECAS (decisi\xf3n de Alonso\n',
            ]),
            (13270, 13270, [
                '\n',
                '## DAY369 \u2014 un inicio por flujo, el JSON estricto y el sniffer mira todos los puertos [FLOW-START-D369] [JSON-ESTRICTO-D369] [PLANO-CONTROL-D369] [SIN-FILTRO-D369]\n',
                '\n',
                'Cinco PR en dos pilas, cada una con su EMECAS+++ verde:\n',
                '- **5h22m36s** sobre `7b31872c` (85 pasos): #321 (`fix/d368-tests-dormidos`) y #322 (`fix/d369-flow-start`).\n',
                '- **5h46m32s** sobre `a8403f2b` (87 pasos): #323 (`fix/d369-json-estricto`), #324 (`fix/d369-plano-control`) y #325\n',
                '  (`fix/d369-sniffer-filtro`). En las dos, main es id\xe9ntico a la punta probada (`diff` vac\xedo).\n',
                '\n',
                '### Hecho\n',
                '- **DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001, CERRADA** (#321): la rama de DAY368.\n',
                '- **DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001, CERRADA** (#322): `flow_start` llevaba la hora de cada evento, no la del primer paquete del flujo.\n',
                '  Ahora sale de la tabla de flujos (`sniffer/include/flow_start.hpp`), y un flujo tiene un solo `flow_uid` hasta que caduca. Opci\xf3n A de\n',
                '  Alonso; la B (juntar por tupla) mezclaba arranques. `mitre-check` exige que no haya flujos partidos (`scripts/flow_start_bronce.py`).\n',
                '- **DEBT-CONFIG-JSON-ESTRICTO-001, CERRADA** (#323): una clave repetida o texto detr\xe1s del cierre se avisa en el log y el proceso arranca;\n',
                '  `--check-config` lo rechaza (decisi\xf3n de Alonso DAY369). `common/include/argus/json_estricto.hpp`, en los cinco lectores; caso C13.\n',
                '- **DEBT-TEST-PLANO-CONTROL-ROJO-001, CERRADA** (#324): el test tomaba `argus-etcd.sha256` por el nombre de una VM. Estaba en rojo desde\n',
                '  DAY334 y fuera del EMECAS; ahora es un paso.\n',
                '- **DEBT-SNIFFER-FILTRO-PUERTOS-001, abierta y CERRADA** (#325; decisi\xf3n de Alonso DAY369): `capture.filter` dejaba al sensor sin ver los\n',
                '  paquetes con un puerto de la lista, tambi\xe9n si era el de origen, que lo elige quien env\xeda. Fuera el campo, los mapas y el c\xf3digo, sin\n',
                '  sustituto. Un JSON antiguo que lo traiga arranca con `[CONFIG-OBSOLETO]`. `test-sniffer-puertos`, en el EMECAS: el programa eBPF de verdad\n',
                '  con los 65 536 puertos, de origen y de destino, en TCP y en UDP.\n',
                '\n',
                '### Medido\n',
                '- Bronce antes del #322: 8 858 695 filas, 160 793 tuplas y 8 848 111 inicios distintos. Con la opci\xf3n A ser\xedan 520 484 nodos.\n',
                '- `mitre-check`: 33 996 filas, 1881 tuplas y 1881 inicios en la primera corrida; 30 317, 1839 y 1839 en la segunda. 0 flujos partidos.\n',
                '- Tras el #325, `mitre-check` da 1355 filas del ataque de argus (antes, 1265) y 1232 flujos corroborados (antes, 1197); las de Zeek, 1069 y\n',
                '  1068. Encaja con que el sensor vea ahora el SSH, sin comprobarlo fila a fila.\n',
                '- `test-sniffer-puertos`: 262 144 paquetes, 262 144 eventos, 0 perdidos y 0 descartados (47 s). Contra el programa anterior, falla.\n',
                '- El tr\xe1fico Raft entre los nodos de control es el 91,88 % de las filas del bronce (8 140 094).\n',
                '- El 98,98 % de las filas de NTP son de los pcap de prueba: no es un fallo del lab.\n',
                '\n',
                '### Deudas y notas\n',
                '- **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001 \u2014 NUEVA DAY369, prioridad ALTA, antes de ransomware** (decisi\xf3n de Alonso): el Raft llena el bronce.\n',
                '  Se resume, sin dejar de mirarlo: ni se excluye ni se conf\xeda en \xe9l. Dise\xf1o antes que c\xf3digo.\n',
                '- **Ning\xfan campo del JSON puede dejar al sensor sin ver parte del tr\xe1fico** (regla que sale del #325).\n',
                '- **Con el SSH a la vista, tambi\xe9n se puede puntuar y bloquear**: la red de administraci\xf3n tiene que estar en el manifiesto de protegidos.\n',
                '- `sniffer/src/userspace/ebpf_backend.cpp` no est\xe1 en ning\xfan `CMakeLists.txt`. Candidato a borrarse, sin decidir.\n',
                '- **ARTEX, descartado** como herramienta (decisi\xf3n de Alonso DAY368): ver `docs/backlog/BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001.md`.\n',
                '- Dependabot: siguen las 7 alertas (1 alta y 6 moderadas).\n',
                '\n',
                '### Lecciones DAY369\n',
                '- **Lo que un sensor deja de mirar lo acaba eligiendo el atacante**: una exclusi\xf3n \xabpor ruido\xbb es un hueco.\n',
                '- **Un test fuera del EMECAS se pudre**: `test-plano-control` llevaba en rojo desde DAY334.\n',
                '- **\xabMenor\xbb se dice despu\xe9s de leer el c\xf3digo**, no por el t\xedtulo de la deuda.\n',
                '- **El verificador del kernel se puede probar sin el lab**: qemu con el mismo paquete de kernel de Debian y clang 14; mismo resultado.\n',
                '- **Una hip\xf3tesis que la medida desmiente se dice y se cambia** (las reaperturas de flujo no ven\xedan de varios arranques).\n',
            ]),
        ]),
        'docs/continuity/PROMPT_CONTINUE_CLAUDE.md': (
            '742f429818faf01bbc92319362885496b361fb80b26e327578bffaff094cef2c',
            '473b703aedc9b67cb8baeab5520d7161a926ae833024540812dffc7a2031b0ec', [
            (0, 1, [
                '# aRGus NDR \u2014 prompt de continuidad DAY370 (sigue de DAY369)\n',
            ]),
            (17, 17, [
                '- **DAY369** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY369): main en el merge del PR de docs; antes, `61fcc0e5` (merge del #325). Cinco PR en dos\n',
                '  pilas, con dos EMECAS+++ **VERDES**: 5h22m36s sobre `7b31872c` (85 pasos) y **5h46m32s sobre `a8403f2b`** (87 pasos).\n',
                '  - **#321 y #322**: DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001 y DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001, **CERRADAS**. Un flujo, un `flow_uid`.\n',
                '  - **#323**: DEBT-CONFIG-JSON-ESTRICTO-001, **CERRADA**. Clave repetida o texto detr\xe1s del cierre: aviso en el log y arranca.\n',
                '  - **#324**: DEBT-TEST-PLANO-CONTROL-ROJO-001, **CERRADA**. El test, en el EMECAS.\n',
                '  - **#325**: DEBT-SNIFFER-FILTRO-PUERTOS-001, abierta y **CERRADA**. Fuera `capture.filter`: el sensor mira todos los puertos.\n',
                '  - Nueva: DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001 (**ALTA**): el Raft es el 91,88 % del bronce; se resume sin dejar de mirarlo.\n',
                '  - **Decisiones de Alonso**: los problemas de seguridad se cierran antes de ransomware, con prioridad ALTA; mientras uno siga abierto, su\n',
                '    detalle no va al repo (ni BACKLOG, ni commits, ni ramas subidas): la rama se sube con su EMECAS verde y se mergea seguido.\n',
                '  - Ramas mergeadas (borrar en local): `fix/d369-json-estricto`, `-plano-control` y `-sniffer-filtro`. Archivo: `archivo/parcheadores-d369`.\n',
                '    Lab: el del EMECAS verde de `a8403f2b`.\n',
            ]),
            (364, 364, [
                '-1. **Lo primero, con prioridad ALTA y antes de ransomware** (decisi\xf3n de Alonso DAY369):\n',
                '   a. **Lo que dice la nota privada de Alonso para DAY370** (fuera del repo; la pega \xe9l junto a este prompt). Si no la pega, ped\xedrsela.\n',
                '   b. **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001**: resumir el Raft sin dejar de verlo; dise\xf1o antes que c\xf3digo.\n',
            ]),
            (374, 377, [
                '   ransomware en enero. **Hechas DAY368**: el reload, los tests de `common/` y el bronce sint\xe9tico. **Hechas DAY369**: los tests de\n',
                '   `plugin-loader`, el punto 3 y el JSON estricto. **Queda**, justo antes\n',
            ]),
            (382, 383, [
                '   (nueva DAY357),\n',
            ]),
            (387, 388, [
            ]),
            (400, 402, [
                '3. **DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001: HECHA DAY369** (#322).\n',
            ]),
            (404, 406, [
                '5. **Cabezas** (decisi\xf3n de Alonso DAY337; datos etiquetados, BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001, con ARTEX descartado\n',
                '   DAY368, despu\xe9s del inventario): la siguiente es **ransomware**. Su ruta llena la ventana que lee DDoS\n',
            ]),
            (472, 473, [
                '## Lecciones medidas (DAY334-369)\n',
                '- **Lo que un sensor deja de mirar lo acaba eligiendo el atacante** (DAY369, `capture.filter`): una exclusi\xf3n \xabpor ruido\xbb es un hueco.\n',
                '- **Un test fuera del EMECAS se pudre** (DAY369: `test-plano-control`, en rojo desde DAY334).\n',
                '- **\xabMenor\xbb se dice despu\xe9s de leer el c\xf3digo**, no por el t\xedtulo de la deuda (DAY369, el JSON estricto).\n',
                '- **El eBPF se prueba en el entorno de Claude** (DAY369): qemu con el `linux-image` de Debian 12 del lab (bajado por apt, con su firma) y\n',
                '  clang 14; `test-sniffer-puertos` da all\xed lo mismo que en el defender. Hay que montarlo en cada sesi\xf3n.\n',
                '- **Un paso nuevo del EMECAS se comprueba en el `Makefile`**: `make -n emecas` se corta antes de llegar si no hay Vagrant (DAY369).\n',
            ]),
            (842, 843, [
                '- Duraciones EMECAS+++ (verdes): DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n',
            ]),
        ]),
    },

}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d369_docs.py 1')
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
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
