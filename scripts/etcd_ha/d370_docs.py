#!/usr/bin/env python3
# d370_docs.py - documentacion de DAY370. En la raiz del repo, en una rama desde main: python3 scripts/etcd_ha/d370_docs.py 1
import hashlib
import os
import sys

PASOS = {
    '1': {
        'docs/BACKLOG.md': (
            '034d3422fcf65bdec85a40d3f729e9b371b18f2fb136cb520d1fce8f6f1f635d',
            '619b03c50e277b750b29a230c09f8068d51051d9955d325075c56c77a55b1c07', [
            (13316, 13316, [
                '\n',
                '## DAY370 \u2014 el sniffer ve las tramas con VLAN, dice lo que no analiza y pone su modo promiscuo [TRAMAS-D369] [SIN-ANALIZAR-D369] [TRAMAS-LARGO-D370] [PROMISCUO-D370]\n',
                '\n',
                'Tres PR apilados con un EMECAS+++ **VERDE en 5h51m21s** sobre `77a07fedb` (88 pasos): #327 (`fix/d369-sniffer-tramas`), #328\n',
                '(`fix/d369-sniffer-sin-analizar`) y #329 (`fix/d370-sniffer-promiscuo`). Main es id\xe9ntico a la punta probada (`diff` vac\xedo).\n',
                '\n',
                '### Hecho\n',
                '- **DEBT-SNIFFER-TRAMAS-001, abierta y CERRADA** (#327, #328): el programa eBPF no saltaba las etiquetas VLAN. Ahora analiza igual una trama\n',
                '  IPv4 con ninguna, una o dos, y la longitud del paquete no cuenta las etiquetas: alimenta el tama\xf1o medio que usa DDoS v2.\n',
                '- **Ninguna trama se pierde en silencio** (#328): cada una suma en un contador. Las que no se analizan salen en el log con `[SIN-ANALIZAR]`,\n',
                '  cada `config_avisos.repetir_segundos` y al parar. ARP, LLDP y 802.3, aparte y sin aviso. Solo al log, no a Wazuh (decisi\xf3n de Alonso).\n',
                '- **DEBT-SNIFFER-PROMISCUO-001, abierta y CERRADA** (#329): el modo promiscuo lo pon\xeda el `Vagrantfile`; ahora lo pide el sniffer y lo\n',
                '  mantiene el kernel mientras viva. Si no puede, arranca y avisa con `[PROMISCUO]`. Sin campo en el JSON.\n',
                '- `test-sniffer-tramas`, en el EMECAS (38 s): el programa eBPF de verdad y el modo promiscuo contra el kernel.\n',
                '\n',
                '### Medido\n',
                '- En el lab, 50 tramas por caso de `client` a `defender`: con VLAN 100, doble etiqueta y VLAN 0, el sensor ve\xeda 0 de 50; ahora, 50 de 50.\n',
                '- Sin modo promiscuo, la tarjeta (virtio, `rx-vlan-filter: on [fixed]`) descarta la VLAN 100 y la 0; la doble con 802.1ad por fuera, no.\n',
                '- El 95 % de los flujos Raft (756 de 796) son sondeos de etcd: cada nodo abre una conexi\xf3n nueva a cada vecino cada 4 s\n',
                '  (`proberInterval`, comprobado en el c\xf3digo de la 3.6.16). Suman el 19,5 % de las filas Raft.\n',
                '- `mitre-check` del EMECAS: 30 045 filas, 1818 tuplas y 1818 inicios, 0 flujos partidos y 1221 flujos corroborados.\n',
                '\n',
                '### Deudas y notas\n',
                '- **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001, dise\xf1o acordado** (decisiones de Alonso DAY370): resumir por flujo, igual para todo el tr\xe1fico y sin\n',
                '  nombrar puertos. Una fila al abrirse el flujo, si cambia el veredicto y cada 60 s; entero lo `MALICIOUS` y lo que DDoS v2 da por ataque\n',
                '  (puntuaci\xf3n mayor que 0,5; su `DROP` no cambia la clasificaci\xf3n del bronce). El contrato de 19 columnas no se toca. Simulado con el\n',
                '  bronce del EMECAS: de 1 730 628 filas quedan 167 677 (9,69 %); del Raft, 44 218 de 1 530 370 (2,89 %). Falta programarlo.\n',
                '- **DEBT-LOG-HORA-001 \u2014 NUEVA DAY370**: muchas l\xedneas del sniffer y del firewall no llevan hora. Todas, con hora UTC en ISO 8601 y\n',
                '  nanosegundos, componente y m\xe1quina. Va con DEBT-LOG-ARQUITECTURA-001; orden, por decidir por Alonso.\n',
                '- **BACKLOG-RESEARCH-HERRAMIENTAS-INCIDENTE-001 \u2014 NUEVA, prioridad baja, despu\xe9s de ransomware**: Wazuh, Timesketch y lnav para que el\n',
                '  administrador investigue con nuestros logs; la consola propia, para lo que ninguna sabe.\n',
                '\n',
                '### Lecciones DAY370\n',
                '- **Una regla simulada se prueba con un ataque de verdad antes de darla por buena**: la primera perd\xeda filas de DDoS y la segunda no resum\xeda.\n',
                '- **Lo que hace el lab por el sniffer esconde lo que le falta en producci\xf3n** (el modo promiscuo del `Vagrantfile`).\n',
                '- **Un test de \xabel mismo paquete\xbb compara tambi\xe9n su longitud.**\n',
                '- **Una medida que cambia el lab puede provocar lo que se mide despu\xe9s**: apuntar la hora de cada cambio.\n',
            ]),
        ]),
        'docs/continuity/PROMPT_CONTINUE_CLAUDE.md': (
            '473b703aedc9b67cb8baeab5520d7161a926ae833024540812dffc7a2031b0ec',
            '201d83749b53e4fd67357482c746213f5c3c453966e9a933fe0c46960cde2179', [
            (0, 1, [
                '# aRGus NDR \u2014 prompt de continuidad DAY371 (sigue de DAY370)\n',
            ]),
            (17, 17, [
                '- **DAY370** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY370): main en el merge del PR de docs; antes, `f57c22f2` (merge del #329). Tres PR\n',
                '  apilados con un EMECAS+++ **VERDE en 5h51m21s** sobre `77a07fedb` (88 pasos).\n',
                '  - **#327 y #328**: DEBT-SNIFFER-TRAMAS-001, abierta y **CERRADA**. El sensor ve las tramas con VLAN; lo que no analiza, `[SIN-ANALIZAR]`.\n',
                '  - **#329**: DEBT-SNIFFER-PROMISCUO-001, abierta y **CERRADA**. El modo promiscuo lo pone el sniffer.\n',
                '  - DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001: dise\xf1o acordado y simulado (queda el 9,69 % de las filas); falta programarlo.\n',
                '  - Nuevas: DEBT-LOG-HORA-001 y BACKLOG-RESEARCH-HERRAMIENTAS-INCIDENTE-001 (baja).\n',
                '  - Ramas mergeadas (borrar en local): `fix/d369-sniffer-tramas`, `fix/d369-sniffer-sin-analizar` y `fix/d370-sniffer-promiscuo`. Archivo:\n',
                '    `archivo/parcheadores-d370`. Lab: el del EMECAS verde de `77a07fedb`.\n',
            ]),
            (376, 378, [
                '   a. **Lo que dice la nota privada de Alonso para DAY371** (fuera del repo; la pega \xe9l junto a este prompt). Si no la pega, ped\xedrsela.\n',
                '   b. **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001**: resumir el Raft sin dejar de verlo; dise\xf1o acordado DAY370, falta el c\xf3digo (en ml-detector).\n',
            ]),
            (483, 484, [
                '## Lecciones medidas (DAY334-370)\n',
                '- **Una regla simulada se prueba con un ataque de verdad antes de darla por buena** (DAY370, el resumen del bronce: dos versiones fallidas).\n',
                '- **Lo que hace el lab por el sniffer esconde lo que le falta en producci\xf3n** (DAY370, el modo promiscuo).\n',
                '- **Una medida que cambia el lab puede provocar lo que se mide despu\xe9s** (DAY370): apuntar la hora de cada cambio.\n',
            ]),
            (859, 860, [
                '- Duraciones EMECAS+++ (verdes): DAY370 #327+#328+#329 5h51m (88 pasos); DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d370_docs.py 1')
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
