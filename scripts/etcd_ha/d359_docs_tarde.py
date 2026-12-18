#!/usr/bin/env python3
"""d359_docs_tarde.py - docs: DAY359 tarde, parte d de DEBT-LAB-RUNTIME-STANDARD-001 (#273-#278), EMECAS+++ verde; campos obligatorios y ADR de valores optimizados en el prompt [CONFIG-REGISTRO-D359]

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_docs_tarde.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'docs/BACKLOG.md',
  'antes': 'ee194822728514c6da625e333a360ddf4b0f18cb833f907c451de456050c8fee',
  'despues': '5416cf8669845255f2ae8127fb92252937a11963e7a0a01cbf26f2a78088b18c',
  'trozos': [(12508,
    [],
    ['## DAY359 \u2014 DEBT-LAB-RUNTIME-STANDARD-001, parte d: la configuraci\xf3n, en clave=valor y con resumen [CONFIG-REGISTRO-D359]',
     '',
     'Seis PR apilados (#273-#278) con un EMECAS+++ **VERDE en 5h44m38s** sobre `bedc7dbbe` (17-dic, de 15:59:35 a 21:44:13, 74 pasos,',
     '`emecas_20261217_155934.log`). El anterior, de 72 pasos, tard\xf3 5h19m50s; los dos pasos nuevos son `test-nombre-proceso` y',
     '`emecas-config-resumen` (6m48s).',
     '',
     '### Hecho',
     '- **La regla del JSON, una sola vez**: `common/include/argus/config_registro.hpp`, con un lector para nlohmann y otro para',
     '  jsoncpp. Cada campo se dice una vez, con su origen: `[CONFIG] origen=json`, `[CONFIG-DEFAULT] origen=defecto motivo=...` o,',
     '  si no hay defecto posible, `[CONFIG-AVISO] origen=ninguno` (decisi\xf3n de Alonso DAY359). Mientras quede algo por arreglar, una',
     '  l\xednea `[CONFIG-RESUMEN]` al arrancar y cada `config_avisos.repetir_segundos` (defecto 3600, en [60, 86400]).',
     '- **Campos dichos con el JSON del lab** (`make test-config-resumen`): ml-detector 18, sniffer 36, firewall 56 y etcd-server 40.',
     '  En los tres primeros, 8 son del bloque `etcd`; en el firewall, 16 son de `isolate.json` (`isolate.*`).',
     '- **etcd-server**: los campos que fija cada despliegue siguen siendo fatales; `--check-config` rechaza tambi\xe9n los avisos.',
     '- **Dos defectos de operaci\xf3n, arreglados**: `status-lab` buscaba `firewall-acl-agent` con un nombre de m\xe1s de 15 caracteres, y',
     '  hab\xeda patrones que se encontraban a s\xed mismos (`test-nombre-proceso`, en el EMECAS); la secci\xf3n DDOS-PROTEGIDOS de la gu\xeda.',
     '- **EMECAS**: paso nuevo `emecas-config-resumen`, antes de `mitre-check`. Y `test-libs` lanza los 5 tests de `etcd-client`:',
     '  hasta hoy solo `test_hmac_client`; el transporte mTLS y el lector del bloque `etcd` quedaban fuera.',
     '',
     '### Abierto',
     '- **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 \u2014 ABIERTA, GRAVE (nueva DAY359, decisi\xf3n de Alonso)**: hay campos que, si faltan, no',
     '  dejan arrancar, contra la regla de DAY291, y muchos no parecen usarse. ml-detector tiene 182 obligatorios; 116 no aparecen',
     '  por nombre en ning\xfan otro fichero (recuento por nombre, por confirmar uno a uno). Firewall y sniffer, sin contar. En orden:',
     '  1. Recuento en ml-detector, firewall y sniffer: qu\xe9 campos, cu\xe1les se usan, y si tienen defecto, rango y aviso.',
     '  2. Los que no usa nadie desaparecen del c\xf3digo y de los JSON.',
     '  3. Los que quedan, con defecto, rango y aviso; en las plantillas conservan sus valores actuales.',
     '  4. `autonomy.whitelist_cidrs`: por defecto, las tres redes privadas, con esas m\xe1quinas bien vigiladas.',
     '- **Valores optimizados seg\xfan el hardware \u2014 SIN ADR; despu\xe9s de la anterior (decisi\xf3n de Alonso DAY359)**: los calculan',
     '  Jenkins/Jinja/Ansible, no el c\xf3digo. Ning\xfan ADR trata ese plan. Piezas que debe juntar: ADR-041 (aceptaci\xf3n de hardware),',
     '  ADR-034 (topolog\xeda declarativa), ADR-006 (umbrales al JSON), BACKLOG-BENCHMARK-CAPACITY-001, la calculadora de despliegue y',
     '  el barrido de `flow_table` por instalaci\xf3n. Por ahora solo hay un hardware medido: el laboratorio.',
     '- **DEBT-VAULT-ENTERPRISE-SMOKE-VM-001**: el etcd-server `build-vault` de los Actos I y III provoca CRITICAL de Falco despu\xe9s',
     '  del paso `falco-silencio`, as\xed que el EMECAS no los ve. Se mira con esa deuda.',
     '',
     '### Lecciones DAY359 (tarde)',
     '- **Seis PR abiertos a la vez contra main y mergeados en orden** (#273-#278): bien; al mergear uno, el siguiente',
     '  muestra solo lo suyo. Al final, el \xe1rbol de main es el del commit del EMECAS.',
     '- **Comparar siempre el `--stat` del commit con el esperado**: el commit del sniffer faltaba y lo delat\xf3 el del firewall.',
     '- **Tener un test no es pasarlo**: los de `etcd-client` exist\xedan y el EMECAS no los lanzaba.',
     ''])]},
 {'f': 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md',
  'antes': 'a223bab0ebe706c80d0033f3816417bd98c0e03b225c94b3c138798a3477b738',
  'despues': '7cf43a737e265b3387b6f83e75e627460d409ac8eebe07cc24b6867f474be99d',
  'trozos': [(0,
    ['# aRGus NDR \u2014 prompt de continuidad DAY359, ma\xf1ana (sigue de la madrugada de DAY359)'],
    ['# aRGus NDR \u2014 prompt de continuidad DAY360 (sigue de la tarde de DAY359)']),
   (14,
    [],
    ['- **DAY359, tarde** (detalle en `docs/BACKLOG.md`, secci\xf3n \xabDAY359 \u2014 DEBT-LAB-RUNTIME-STANDARD-001, parte d\xbb): main en el',
     '  merge del PR de docs; antes, `9a83df0e` (merge del #278). Seis PR apilados (#273-#278) con un EMECAS+++ **VERDE en',
     '  5h44m38s** sobre `bedc7dbbe` (74 pasos). **DEBT-LAB-RUNTIME-STANDARD-001, parte d, HECHA**: `config_registro.hpp`, la regla',
     '  com\xfan del JSON; ml-detector, sniffer, firewall, etcd-server, el bloque `etcd` de etcd-client e `isolate.json` en',
     '  clave=valor con su origen y `[CONFIG-RESUMEN]` peri\xf3dico; `emecas-config-resumen` y los 5 tests de etcd-client, en el',
     '  EMECAS. Arreglados `status-lab` con `firewall-acl-agent` y la gu\xeda de los rangos protegidos.',
     '  - Nueva DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 (**grave**, punto 0) y, despu\xe9s, el ADR de los valores optimizados seg\xfan el',
     '    hardware, que **no existe** (punto 0).',
     '  - Ramas mergeadas (borrar en local): `fix/d359-registro-ml`, `-registro-firewall`, `-defectos-operacion`,',
     '    `-registro-etcd-server`, `-registro-etcd-client`, `-registro-irp`. Archivo: `archivo/parcheadores-d359-c`. Lab: el del',
     '    EMECAS verde de `bedc7dbbe`, parado con `make halt`.']),
   (237,
    ['0. **DEBT-LAB-RUNTIME-STANDARD-001, parte d** (ver el punto 2); la e, hecha DAY359 (#271). DEBT-VAULT-SMOKE-SIN-VAULT-001 y',
     '   DEBT-EMECAS-RUN-DOBLE-001, hechas DAY359 (#264-#266).'],
    ['0. **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 (grave, decisi\xf3n de Alonso DAY359; \xabcambio sensible\xbb, despacio)**: recuento en',
     '   ml-detector, firewall y sniffer (qu\xe9 campos, cu\xe1les se usan, si tienen defecto, rango y aviso); los que no usa nadie',
     '   salen del c\xf3digo y de los JSON; los dem\xe1s, con defecto, rango y aviso, y sus valores actuales en las plantillas;',
     '   `autonomy.whitelist_cidrs` por defecto, las tres redes privadas. **Despu\xe9s, y no antes**: un ADR nuevo para calcular los',
     '   valores optimizados seg\xfan el hardware de destino (Jenkins/Jinja/Ansible, no el c\xf3digo); juntar\xe1 ADR-041, ADR-034,',
     '   ADR-006, BACKLOG-BENCHMARK-CAPACITY-001, la calculadora de despliegue y el barrido de `flow_table`.',
     '   DEBT-LAB-RUNTIME-STANDARD-001, partes d (#273-#278) y e (#271), hechas DAY359.']),
   (243,
    ['   DAY356, c2 y c3 DAY357, e DAY359; queda **d**: las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
     '   formato clave=valor y su aviso peri\xf3dico, regla DAY291), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las'],
    ['   DAY356, c2 y c3 DAY357, d y e DAY359: **CERRADA**), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las']),
   (322,
    ['## Lecciones medidas (DAY334-358)'],
    ['## Lecciones medidas (DAY334-359)',
     '- **Comparar el `--stat` de cada commit con el esperado** (DAY359): un commit que faltaba lo delat\xf3 el siguiente.',
     '- **Tener un test no es pasarlo** (DAY359): los tests de etcd-client exist\xedan y el EMECAS no los lanzaba.']),
   (649,
    ['- Duraciones EMECAS+++ (verdes): DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y'],
    ['- Duraciones EMECAS+++ (verdes): DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_docs_tarde.py")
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
