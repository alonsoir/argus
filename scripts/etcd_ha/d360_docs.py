#!/usr/bin/env python3
"""d360_docs.py - DAY360 docs: BACKLOG (DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 hecha en ml-detector, EMECAS+++ verde 5h30m53s, deudas nuevas) y prompt de continuidad para DAY361

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d360_docs.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'docs/BACKLOG.md',
  'antes': '5416cf8669845255f2ae8127fb92252937a11963e7a0a01cbf26f2a78088b18c',
  'despues': '98254584e39db244a53991ccb4c32d8740f9eeedc5f048ec99645765749d55e3',
  'trozos': [(12548,
    [],
    ['## DAY360 \u2014 DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en ml-detector: fuera lo que no se usa y ning\xfan campo impide arrancar [CONFIG-RETIRADOS-D360]',
     '',
     'Seis PR apilados (ramas `fix/d360-retirados-1` a `-6`) con un EMECAS+++ **VERDE en 5h30m53s** sobre `c27240046` (18-dic, de',
     '15:57 a 21:28, 74 pasos, carpeta `logs/lab/emecas/20261218T155710_emecas+++`): 13m45s menos que el de DAY359.',
     '',
     '### La regla (decisiones de Alonso DAY360)',
     '- Lo que usa el c\xf3digo y est\xe1 en el JSON, se queda. Lo que est\xe1 en el JSON y no usa el c\xf3digo, sale del JSON; si un JSON',
     '  antiguo lo trae, `[CONFIG-OBSOLETO]` dice que es candidato inmediato a borrarse y ruega abrir una PR contra la plantilla de',
     '  la que sale. Salir solo en el log o en el banner no cuenta como uso.',
     '- Si el valor del JSON falta o no vale (tipo, rango, formato), se aplica el defecto del c\xf3digo (el mismo valor que trae el',
     '  JSON de referencia) con `[CONFIG-DEFAULT]`, y el proceso arranca igual. En el log, cada campo con el valor que se aplica.',
     '- **La \xfanica excepci\xf3n, las cabezas**: o est\xe1n en el JSON con todo lo suyo (enabled, threshold y, en level1, rutas e',
     '  inferencia) o no est\xe1n. Sin bloque no se configura, no se le aplica ning\xfan defecto y no participa en la inferencia: una',
     '  instalaci\xf3n puede llevar DDoS y ransomware, y otra internal y web. Una ruta de modelo no tiene defecto: `enabled: true` sin',
     '  ruta v\xe1lida es como `enabled: false`, y se avisa.',
     '- Los rangos del c\xf3digo son l\xedmites de cordura, provisionales (\xabvalores naive\xbb). El valor de cada instalaci\xf3n, y que la',
     '  combinaci\xf3n funcione, lo eligen y comprueban la provisi\xf3n (Jenkins/Jinja/Ansible) y, antes, la experimentaci\xf3n.',
     '- ZeroMQ se queda como funciona en el lab, y esos son los defectos: entrada PULL `connect` a `tcp://127.0.0.1:5571`,',
     '  salida PUB `bind` en `tcp://0.0.0.0:5572`, HWM 1000, linger 100 ms. El tipo de socket lo fija el c\xf3digo.',
     '- Booleanos y `logging.level`: lo que acepten la librer\xeda de configuraci\xf3n y la de log (may\xfasculas o min\xfasculas).',
     '',
     '### Hecho',
     '- **Medido con el compilador**: los miembros de la configuraci\xf3n, marcados `[[deprecated]]`: 0 usos de 116 fuera del',
     '  cargador (control: 892 avisos; `main.cpp.o`, `zmq_handler.cpp.o` y `config_loader.cpp.o` recompilados).',
     '- **Retirados del JSON** (ramas 1-5): `print_config`; 34 campos de `zmq`, `transport` y `threading`; los metadatos de las',
     '  cabezas embebidas (volver\xe1n con su v2); `processing`, `backpressure` y la mayor parte de `monitoring`; `profiles`,',
     '  `logging` sobrante, `protobuf`, `security`, `performance`, `onnx_runtime_version`, las copias de la ra\xedz (`inference`,',
     '  `feature_extraction`, `degraded_mode`, con valores distintos de los de `ml`) y tres rutas de `identity`;',
     '  `scripts/apply_detector_config_corrected.sh`. El banner ya no imprime valores del JSON que nadie usa: dice PULL/PUB,',
     '  ChaCha20-Poly1305 + LZ4 siempre (CryptoTransport, ADR-013) y las cabezas embebidas como tales. `kRetiradosD360`: 87',
     '  entradas, cada una con su `[CONFIG-OBSOLETO]`.',
     '- **Cada cabeza en su bloque** (rama 6): el umbral entra en el bloque de su cabeza; `models_base_dir` e `inference`, en',
     '  `ml.level1`. Los campos en el sitio antiguo (8, en `campos_movidos()`) salen con `[CONFIG-OBSOLETO]` y de ah\xed no se leen.',
     '  `ml.level1.features_count` sale del JSON: el n\xfamero de rasgos lo dice el modelo ONNX (`get_num_features()`).',
     '  `[CONFIG] \u2026 id=CFG_NO_CONFIGURADO` para una cabeza sin bloque; `[CONFIG-AVISO] motivo=sin_cabezas` si no queda ninguna.',
     '  `Registro::no_configurado()` es nuevo en `config_registro.hpp` (solo a\xf1ade).',
     '- **Fuera `get_required` y `get_optional`** (rama 6): los 17 campos que, si faltaban, no dejaban arrancar siguen la regla',
     '  com\xfan, con su formato, rango y defecto documentados en el `_doc` de su bloque. `ddos_dataset_writer` ya no se lee en',
     '  silencio. Con el JSON del lab, ml-detector dice 35 campos con `[CONFIG] origen=json` (DAY359: 18) y 0 defectos.',
     '- **Dos fallos escondidos, arreglados**: un `mode` distinto de `connect` hac\xeda `bind` sin avisar (\xabConnect\xbb, \xabconect\xbb); y',
     '  `logging.level: "INFO"` ca\xeda en silencio al defecto, as\xed que un `"DEBUG"` no habr\xeda hecho nada.',
     '- **Tests**: `test_config_retirados` (186 casos), `test_config_cabezas` (58) y `test_config_campos` (96), con GCC y clang;',
     '  cuatro mutaciones a prop\xf3sito, las cuatro detectadas. La suite de ml-detector pasa de 15 a 17.',
     '',
     '### Abierto',
     '- **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 \u2014 ABIERTA, GRAVE**: ml-detector, HECHO. Quedan el firewall y el sniffer, con el mismo',
     '  m\xe9todo. En el firewall no hay `get_required`: sus paradas son `autonomy`/`whitelist_cidrs` y las 5 comprobaciones de',
     '  `validate_config`. `autonomy.whitelist_cidrs`, por defecto las tres redes privadas, con esas m\xe1quinas bien vigiladas.',
     '  Por mirar: `identity.public_key`, `private_key` y `seed_bin`, probablemente tambi\xe9n en los JSON de los otros componentes.',
     '- **DEBT-ZMQ-TOPOLOGIA-DISTRIBUIDA-001 \u2014 NUEVA DAY360 (decisi\xf3n de Alonso), cuando haya un lab con m\xe1quinas reales**: solo',
     '  se ha probado el modo pseudodistribuido (VMs en el mismo hardware). Para el distribuido de verdad (1:N, N:M): construir el',
     '  endpoint con tres campos (transporte, IP y puerto), con el endpoint completo como prioridad si viene; tipos de socket',
     '  configurables (SUB o PULL de entrada, PUB o PUSH de salida); `ipc://`, que dio problemas en su d\xeda, sin saber bien por qu\xe9;',
     '  y los valores dulces de cada combinaci\xf3n. Se averigua experimentando; la combinaci\xf3n la elige y comprueba la provisi\xf3n.',
     '- **Rangos provisionales**: los de los JSON son de cordura. Los buenos saldr\xe1n de experimentar en un lab mayor; van con el',
     '  ADR de los valores optimizados por hardware, que sigue sin existir y va despu\xe9s de esta deuda.',
     '- **Un fichero que no es JSON impide arrancar** (decisi\xf3n de Alonso DAY360: se queda as\xed). Validarlo, con reglas, es cosa',
     '  del despliegue: va con DEBT-CONFIG-CHECK-001 (`--check-config`) y DEBT-CONFIG-JINJA2-PIPELINE-001.',
     '- **DEBT-ML-SIN-CONTRAPRESION-001 \u2014 NUEVA DAY360**: el JSON promet\xeda `backpressure` (cortacircuitos, reintentos) y',
     '  `security.input_validation`, pero el c\xf3digo no tiene nada de eso; se quitaron del JSON. ml-detector no tiene hoy',
     '  contrapresi\xf3n, cortacircuitos ni validaci\xf3n de entrada configurable. Hermana de DEBT-SNIFFER-UNBOUNDED-QUEUES-001.',
     '- **Cabezas embebidas sin certificar**: ransomware, traffic (web) e internal van compiladas en el binario; del JSON solo',
     '  leen `enabled` y `threshold`. Sus metadatos estaban mal y se quitaron; los necesarios se decidir\xe1n con su v2.',
     '- **DEBT-SNIFFER-VALIDACION-MUERTA-001 \u2014 NUEVA DAY360**: `validate_config`, `validate()` e `is_valid()` del sniffer no los',
     '  llama nadie. Se mira con el recuento del sniffer.',
     '',
     '### Lecciones DAY360',
     '- **El compilador mide el uso mejor que un grep**: `[[deprecated]]` en cada miembro y contar los avisos, con un control',
     '  que demuestre que el aviso salta. Un grep por nombre se equivoca con nombres repetidos y con lo que solo sale en el log.',
     '- **Un nombre retirado puede volver con otro significado**: `ml.level2.ransomware.threshold` era un umbral falso (rama 2) y',
     '  ahora es el de verdad; si se hubiera quedado en la lista de retirados, habr\xeda avisado de un campo bueno.',
     '- **Un test se prueba rompiendo el c\xf3digo**: cada test nuevo, con una mutaci\xf3n que debe detectar.',
     '- **\xabSi no es A, es B\xbb es un defecto silencioso**: el modo de ZeroMQ y el nivel de log lo ten\xedan.',
     ''])]},
 {'f': 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md',
  'antes': '7cf43a737e265b3387b6f83e75e627460d409ac8eebe07cc24b6867f474be99d',
  'despues': '908a4545bc1376398b6268489ac5853644c19adb9cbeb2c0032ba66b8950e073',
  'trozos': [(0,
    ['# aRGus NDR \u2014 prompt de continuidad DAY360 (sigue de la tarde de DAY359)'],
    ['# aRGus NDR \u2014 prompt de continuidad DAY361 (sigue de DAY360)']),
   (14,
    [],
    ['- **DAY360** (detalle en `docs/BACKLOG.md`, secci\xf3n \xabDAY360 \u2014 DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en ml-detector\xbb): main en',
     '  el merge del PR de docs. Seis PR apilados (`fix/d360-retirados-1` a `-6`) con un EMECAS+++ **VERDE en 5h30m53s** sobre',
     '  `c27240046` (74 pasos). **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, HECHA en ml-detector**: fuera del JSON lo que ning\xfan c\xf3digo',
     '  usa (medido con `[[deprecated]]`: 0 usos de 116), con `[CONFIG-OBSOLETO]` si un JSON antiguo lo trae (87 entradas); cada',
     '  cabeza en su bloque con todo lo suyo o sin bloque (no configurada, sin defectos; una ruta de modelo no tiene defecto); fuera',
     '  `get_required`: ning\xfan campo impide arrancar. Arreglados el `bind` silencioso de ZeroMQ y el `logging.level` en may\xfasculas.',
     '  - Nuevas: DEBT-ZMQ-TOPOLOGIA-DISTRIBUIDA-001, DEBT-ML-SIN-CONTRAPRESION-001 y DEBT-SNIFFER-VALIDACION-MUERTA-001.',
     '  - Ramas mergeadas (borrar en local): `fix/d360-retirados-1` a `-6`. Archivo: `archivo/parcheadores-d360`. Lab: el del',
     '    EMECAS verde de `c27240046`.']),
   (248,
    ['0. **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 (grave, decisi\xf3n de Alonso DAY359; \xabcambio sensible\xbb, despacio)**: recuento en',
     '   ml-detector, firewall y sniffer (qu\xe9 campos, cu\xe1les se usan, si tienen defecto, rango y aviso); los que no usa nadie',
     '   salen del c\xf3digo y de los JSON; los dem\xe1s, con defecto, rango y aviso, y sus valores actuales en las plantillas;',
     '   `autonomy.whitelist_cidrs` por defecto, las tres redes privadas. **Despu\xe9s, y no antes**: un ADR nuevo para calcular los',
     '   valores optimizados seg\xfan el hardware de destino (Jenkins/Jinja/Ansible, no el c\xf3digo); juntar\xe1 ADR-041, ADR-034,',
     '   ADR-006, BACKLOG-BENCHMARK-CAPACITY-001, la calculadora de despliegue y el barrido de `flow_table`.',
     '   DEBT-LAB-RUNTIME-STANDARD-001, partes d (#273-#278) y e (#271), hechas DAY359.'],
    ['0. **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 (grave; ml-detector HECHO DAY360)**: el firewall y el sniffer, con el mismo m\xe9todo',
     '   y las mismas reglas (secci\xf3n DAY360 del BACKLOG): recuento medido con el compilador; lo que no usa nadie sale del JSON con',
     '   `[CONFIG-OBSOLETO]`; lo dem\xe1s, defecto, rango y aviso, y arranca igual. En el firewall, `autonomy.whitelist_cidrs` por',
     '   defecto las tres redes privadas, y las 5 comprobaciones de `validate_config`; en el sniffer, su validaci\xf3n muerta',
     '   (DEBT-SNIFFER-VALIDACION-MUERTA-001). Mirar tambi\xe9n las rutas de `identity` en los JSON de los otros componentes.',
     '   **Despu\xe9s, y no antes**: un ADR nuevo para calcular los valores optimizados seg\xfan el hardware de destino',
     '   (Jenkins/Jinja/Ansible, no el c\xf3digo); juntar\xe1 ADR-041, ADR-034, ADR-006, BACKLOG-BENCHMARK-CAPACITY-001, la calculadora',
     '   de despliegue, el barrido de `flow_table` y los rangos provisionales de DAY360.']),
   (337,
    ['## Lecciones medidas (DAY334-359)'],
    ['## Lecciones medidas (DAY334-360)',
     '- **El compilador mide el uso mejor que un grep** (DAY360): `[[deprecated]]` en cada miembro, con un control que lo dispare.',
     '- **Un test se prueba rompiendo el c\xf3digo** (DAY360): una mutaci\xf3n por test nuevo, y debe detectarla.',
     '- **Un nombre retirado puede volver con otro significado** (DAY360): `ml.level2.ransomware.threshold`, falso y luego el bueno.']),
   (666,
    ['- Duraciones EMECAS+++ (verdes): DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y'],
    ['- Duraciones EMECAS+++ (verdes): DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d360_docs.py")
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
