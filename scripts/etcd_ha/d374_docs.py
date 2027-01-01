#!/usr/bin/env python3
# d374_docs.py - DAY373 y DAY374, documentos. En la raiz del repo, rama docs/d374, sobre main con las tres ramas de DAY374 mergeadas:
#   python3 scripts/etcd_ha/d374_docs.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/BACKLOG.md': (
            '2e85fa56f4604e9218295392c5d97b48bb3e4bcc474091207712dbdf9aa8d90d',
            '7005837d733b93bcf5e1b1883333a20ac09224f78b032bf2b5ad2dee2fd9896d', [
            (11167, 11168, [
                '- **DEBT-CRYPTO-POSTCUANTICA-001 \u2014 ABIERTA, prioridad subida en DAY373 (antes, BAJA; primer paso e inventario en la secci\xf3n DAY373)**: inventariar d\xf3nde aRGus negocia\n',
            ]),
            (13448, 13448, [
                '\n',
                '## DAY373 \u2014 que los avisos no le lleguen a nadie se nota, y las curvas peque\xf1as se van [AVISO-DESTINO-D373] [CAPTURA-IPV6-D373] [CURVAS-D373]\n',
                '\n',
                'Tres PR apilados con un EMECAS+++ **VERDE en 5h44m** sobre `49511266f` (91 pasos): #344 (`fix/d373-aviso-destino`), #345\n',
                '(`fix/d373-captura-ipv6`) y #346 (`fix/d373-curvas-p521`). Main es id\xe9ntico a la punta probada (`diff` vac\xedo).\n',
                '\n',
                '### Hecho\n',
                '- **DEBT-VIGILANCIA-SIN-WEBHOOK-001, CERRADA** (#344): `argus-aviso` comprueba cada hora que el webhook sigue vivo, sin mandar nada. Sin\n',
                '  destino (no hay webhook, no vale, Discord lo ha borrado o una hora sin llegar): alerta 100581, nivel 12, al momento y cada 24 h, y un\n',
                '  cartel al entrar en la m\xe1quina. Si borran o cambian el fichero (decisi\xf3n de Alonso), un \xfaltimo mensaje por el webhook que hab\xeda, con la\n',
                '  orden para ver qui\xe9n ha entrado, y la alerta 100582, nivel 14.\n',
                '- **DEBT-CAPTURA-ANUNCIOS-ROUTER-001, abierta y CERRADA** (#345): al desplegar `sniffer.json`, `argus-aplicar-config` pone `accept_ra=0` en\n',
                '  las tarjetas de captura, tambi\xe9n tras un reinicio. Opci\xf3n A de Alonso: si una ya usa IPv6 aprendido as\xed, no se toca y se avisa (100566). El\n',
                '  `Vagrantfile` ya no lo pone: el lab prueba lo mismo que producci\xf3n.\n',
                '- **Certificados y claves de sesi\xf3n con P-521** (#346), primer paso de DEBT-CRYPTO-POSTCUANTICA-001. Motivo: el aviso de la NSA, CISA y NIST\n',
                '  del 30-dic-2026, que pide dejar P-256, X25519 y Ed25519. La PKI emite P-521 con SHA-512; el etcd-client, el etcd-server y las\n',
                '  herramientas Python negocian la clave de la sesi\xf3n solo con P-521. T6 de `test-etcd-cluster` lo comprueba en las m\xe1quinas.\n',
                '\n',
                '### Medido\n',
                '- **Por qu\xe9 P-521 y no P-384** (pregunta de Alonso): firmas por segundo en OpenSSL, 3567 frente a 1122; en Go, 1751 frente a 4093. Mismo\n',
                '  plazo en NIST y m\xe1s margen. P-521 no es postcu\xe1ntica.\n',
                '- **Cambiar el certificado no basta**: con uno P-521, la clave de la sesi\xf3n se segu\xeda negociando con X25519.\n',
                '- Entre dos programas en Go 1.27, sin configurar nada, la clave sale h\xedbrida (X25519 + ML-KEM). Entre los etcd del lab (Go 1.26), sin medir.\n',
                '- Un borrado del webhook lleg\xf3 a Discord en unos 5 s, dos veces.\n',
                '\n',
                '### Deudas\n',
                '- **DEBT-GRPC-CURVA-P256-001 \u2014 NUEVA**: el gRPC de Debian (1.51.1) fija P-256 en su c\xf3digo, as\xed que el etcd-server negocia con etcd en P-256.\n',
                '  La identidad va con P-521; el riesgo es que alguien grabe ese tr\xe1fico y lo descifre m\xe1s adelante. Por ah\xed va el registro de componentes.\n',
                '- **DEBT-FIRMAS-ED25519-001 \u2014 NUEVA**: siguen con Ed25519 el manifiesto de protegidos (Vault transit), las firmas de plugins, la identidad del\n',
                '  etcd-server y la clave SSH de despliegue. Con DEBT-CRYPTO-POSTCUANTICA-001.\n',
                '- **DEBT-LENTE-SE\xd1UELOS-001 \u2014 apuntada (idea de Alonso del 6-dic; prioridad baja, al final)**: se\xf1uelos dentro del hospital. Sin contraataque ni\n',
                '  ficheros troyanos. Versi\xf3n peque\xf1a, a valorar con las cabezas `internal` y `lateral`: unas pocas direcciones que nadie usa; quien las toca\n',
                '  est\xe1 husmeando. Hay que descontar los esc\xe1neres leg\xedtimos del hospital. Trapman (31-dic), mirado: solo sirve la idea.\n',
                '\n',
                '### Lecciones DAY373\n',
                '- **Un cartel con una orden dice en qu\xe9 m\xe1quina va**: el primero no lo dec\xeda, y Alonso la lanz\xf3 en el defender.\n',
                '- **Wazuh se queda con el primer decodificador hijo que no lleve `prematch`**, case o no su `regex`: con dos hijos, los dos lo llevan.\n',
                '- **Un test no lee una clave privada si puede evitarlo**: con `openssl`, Falco habr\xeda dado CRITICAL en mitad del EMECAS.\n',
                '- **Un comando que mergea lo dice antes de que se pegue.**\n',
                '\n',
                '## DAY374 \u2014 apagar sin sustos y saber cu\xe1nto se frena el Mac [LAB-APAGAR-D374] [GTEST-DEBIAN-D374] [EMECAS-TERMICO-D374]\n',
                '\n',
                'Tres PR apilados con un EMECAS+++ **VERDE en 5h57m** sobre `389259000` (93 pasos): `fix/d374-halt-seguro`, `fix/d374-gtest-debian` y\n',
                '`feat/d374-freno-termico`.\n',
                '\n',
                '### Hecho\n',
                '- **`make halt` apaga las VMs desde dentro** (petici\xf3n de Alonso), de una en una y sin `vagrant halt`, que puede tumbar `VBoxSVC`. El\n',
                '  apagado vive en `lab_apagar.sh` y lo usan tambi\xe9n `lab_reiniciar.sh`, `halt-argus` y los experimentos. En el lab: 8 VMs en 178 s, sin\n',
                '  forzar ninguna. `test-lab-parar`, en el EMECAS.\n',
                '- **GoogleTest, solo el de Debian**: el etcd-server y el firewall lo bajaban de GitHub, por etiqueta y sin comprobar nada, si faltaba. Ahora\n',
                '  es un error que dice qu\xe9 instalar.\n',
                '- **El resumen del EMECAS dice a qu\xe9 velocidad ha ido el procesador**: una lectura por minuto de `CPU_Speed_Limit` (`pmset -g therm`), media y\n',
                '  m\xednima por paso, y de los pasos m\xe1s lentos que la \xfaltima vez, si el freno lo explica. Solo informa. `test-emecas-paso`, en el EMECAS.\n',
                '\n',
                '### Notas\n',
                '- **El EMECAS lento de DAY372, sin causa demostrada**: ese d\xeda hubo aire acondicionado en modo calor, y la lentitud se concentr\xf3 en compilar y\n',
                '  auditar. Pero el Mac ya se frenaba en diciembre (medias del 61,0, 66,6 y 62,7 %). Desde hoy se mide en cada corrida.\n',
                '- **Primera corrida con la medida** (casa fr\xeda, sin calefacci\xf3n; 426 lecturas, 416 por debajo de 100): media del 61,6 %, m\xednima del 48 %. Lo\n',
                '  m\xe1s frenado, `bootstrap`: media del 56 %. Es su ritmo normal, y la referencia para las siguientes.\n',
                '- **Los 7 avisos de Dependabot**, los mismos que explica la secci\xf3n DAY371: `mcp` y `wcmatch`, de semgrep.\n',
                '\n',
                '### Lecciones DAY374\n',
                '- **Antes de dar una causa por nueva, buscarla en el BACKLOG**: el freno del Mac ya estaba medido en tres corridas de diciembre.\n',
            ]),
        ]),
        'docs/continuity/PROMPT_CONTINUE_CLAUDE.md': (
            '5d181fa486b08b38b28bb7f03183dd7bccd564a11466d566118677d3a8c6da7b',
            '84b1db2e2c5d03a1828924942bc5221f1013979b1c82a12d7ec56375248de21c', [
            (0, 1, [
                '# aRGus NDR \u2014 prompt de continuidad DAY375 (sigue de DAY374)\n',
            ]),
            (17, 17, [
                '- **DAY374** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY374): main en el merge del PR de docs. Tres PR apilados con un EMECAS+++ **VERDE en 5h57m** sobre\n',
                '  `389259000` (93 pasos).\n',
                '  - `fix/d374-halt-seguro`: **`make halt` ya es seguro** para apagar el lab: desde dentro y de una en una. `make up` para levantarlo.\n',
                '  - `fix/d374-gtest-debian`: GoogleTest solo de Debian. `feat/d374-freno-termico`: el `resumen.md` lleva la velocidad del procesador.\n',
                '  - Archivo: `archivo/parcheadores-d374`. Lab: el del EMECAS verde de `389259000`; tras \xe9l, `make aviso-webhook`.\n',
                '- **DAY373** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY373): `f306f74a` (merge del #346). Tres PR apilados con un EMECAS+++ **VERDE en 5h44m**\n',
                '  sobre `49511266f` (91 pasos).\n',
                '  - **#344**: DEBT-VIGILANCIA-SIN-WEBHOOK-001 **CERRADA**: sin destino, alerta y cartel; si tocan el webhook, \xfaltimo mensaje y alerta.\n',
                '  - **#345**: DEBT-CAPTURA-ANUNCIOS-ROUTER-001, abierta y **CERRADA**: `accept_ra=0` en las tarjetas de captura, desde el despliegue.\n',
                '  - **#346**: PKI y claves de sesi\xf3n con P-521. La PKI es nueva (`~/argus-pki`, 31-dic). Quedan DEBT-GRPC-CURVA-P256-001 y\n',
                '    DEBT-FIRMAS-ED25519-001. Archivo: `archivo/parcheadores-d373`.\n',
            ]),
            (400, 401, [
                '   a. **Lo que dice la nota privada de Alonso para DAY375** (fuera del repo; la pega \xe9l junto a este prompt). Si no la pega, ped\xedrsela.\n',
            ]),
            (508, 509, [
                '## Lecciones medidas (DAY334-374)\n',
                '- **Antes de dar una causa por nueva, buscarla en el BACKLOG** (DAY374, el freno del Mac).\n',
                '- **Un cartel con una orden dice en qu\xe9 m\xe1quina va** (DAY373).\n',
                '- **Con dos decodificadores hijos en Wazuh, los dos llevan `prematch`** (DAY373): si no, el segundo no se prueba nunca.\n',
                '- **Un comando que mergea lo dice antes de que se pegue** (DAY373). Alonso prefiere el que crea el PR y lo mergea de una vez, con el EMECAS verde.\n',
            ]),
            (895, 896, [
                '- Duraciones EMECAS+++ (verdes): DAY374 (tres ramas) 5h57m (93 pasos); DAY373 #344+#345+#346 5h44m (91 pasos); DAY372 #336-#342 7h05m (91 pasos; 75 min m\xe1s en los pasos comunes, sin explicar); DAY371 #332+#333+#334 5h48m (89 pasos); DAY370 #327+#328+#329 5h51m (88 pasos); DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d374_docs.py 1')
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
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
