#!/usr/bin/env python3
# d371_docs.py - DAY371 (DOCS-D371). En la raiz del repo, sobre main (dd63a6202):
#   python3 scripts/etcd_ha/d371_docs.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/BACKLOG.md': (
            '619b03c50e277b750b29a230c09f8068d51051d9955d325075c56c77a55b1c07',
            'f9f2aa403c071be058fea3291a43e6e0e71ebfc0d4f985257881c21ccc522732', [
            (13353, 13353, [
                '\n',
                '## DAY371 \u2014 el silencio no baja la base, 35 d\xedas de memoria por v\xedctima y sin reenv\xedo IPv6 [DDOS-SILENCIO-D370] [IPV6-REENVIO-D371] [DDOS-MEMORIA-D371]\n',
                '\n',
                'Tres PR apilados con un EMECAS+++ **VERDE en 5h48m** sobre `f49a2aebf` (89 pasos): #332 (`fix/d370-ddos-silencio`), #333\n',
                '(`fix/d371-ipv6-reenvio`) y #334 (`fix/d371-ddos-memoria`). Main es id\xe9ntico a la punta probada (`diff` vac\xedo).\n',
                '\n',
                '### Hecho\n',
                '- **DEBT-DDOS-BASE-SILENCIO-001, abierta y CERRADA** (#332): un segundo sin tr\xe1fico contaba como 0 y bajaba la base de la v\xedctima. Tras un\n',
                '  corte de unos segundos, un servicio estable volv\xeda pareciendo un ataque y se quedaba bajo presi\xf3n. Ahora, sin tr\xe1fico, la base no cambia.\n',
                '- **DEBT-DDOS-MEMORIA-VICTIMA-001, abierta y CERRADA** (#334): el sniffer olvidaba una v\xedctima tras una hora sin tr\xe1fico. Ahora recuerda 35\n',
                '  d\xedas las que tienen historia (30 ventanas con tr\xe1fico) y una hora las dem\xe1s, con un tope de 200 000. Campos `ddos_victim_memoria_ventanas`\n',
                '  y `ddos_victim_memoria_max`. El fichero de estado pasa al formato v2, con la columna `silencio`.\n',
                '- **DEBT-IPV6-REENVIO-001, abierta y CERRADA** (#333): ni el sniffer ni el lab activan el reenv\xedo IPv6; fuera su excepci\xf3n de Falco. Las\n',
                '  interfaces de captura del lab no aceptan anuncios de router. `test-ipv6-sin-reenvio`, en el EMECAS (45 s).\n',
                '\n',
                '### Medido\n',
                '- **Corte real en el lab** (DAY372, 180 s con `eth2` del defender desconectada en VirtualBox, `setlinkstate3 off`): con la regla anterior,\n',
                '  `.20`, `.21` y `.22` entran bajo presi\xf3n al volver el enlace y no salen (892-893 ventanas); con la nueva, 0 ventanas. De las 113 936 filas\n',
                '  Raft que dej\xf3 el sniffer desde entonces, DDoS v2 da por ataque 0.\n',
                '- La ma\xf1ana de DAY370, con el c\xf3digo anterior y otro corte, fueron 66 341 de 113 059 (58,7 %).\n',
                '- En el EMECAS, sin cortes: 1110 de 1 737 677 filas Raft (0,064 %) y del 0,1 % al 0,2 % de las ventanas de los nodos de control. Son picos\n',
                '  de unos segundos. Caso para el examen fijo de las cabezas.\n',
                '- **Memoria**: con el lab apagado 29 156 s, el sniffer restaur\xf3 sus 13 v\xedctimas.\n',
                '- **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001**: el Raft es el 89,36 % del bronce de este EMECAS. Con la regla acordada, simulada, de 1 944 560\n',
                '  filas quedan 173 546 (8,92 %).\n',
                '\n',
                '### Notas y deudas\n',
                '- **Primera corrida, en rojo por VirtualBox**: `VBoxSVC` se cay\xf3 en `vagrant-reload` y apag\xf3 el defender. Tercera vez (14, 19 y 29-dic), con\n',
                '  la misma pila: al apagarse una VM mientras Vagrant la consulta con `showvminfo`. Encaja con el issue #1078 de VirtualBox, abierto contra la\n',
                '  7.2.24; comentado por Alonso con los datos. Actualizar no deber\xeda arreglarlo, pero conviene por seguridad (el Mac tiene la 7.2.10).\n',
                '- **DEBT-EMECAS-RELOAD-VBOXSVC-001 \u2014 NUEVA**: en el EMECAS, apagar las VMs desde dentro y esperar sin `showvminfo`; y, como red de\n',
                '  seguridad, una sola recuperaci\xf3n autom\xe1tica si `VBoxSVC` se cae (decisi\xf3n de Alonso DAY371).\n',
                '- **Segunda corrida, en rojo por el veredicto del reinicio**: exig\xeda 5 columnas en el fichero de estado y el v2 tiene 6. Ahora las busca por\n',
                '  su nombre, y su test lee el formato del c\xf3digo del sniffer.\n',
                '- **DEBT-SNIFFER-IP-FORWARD-001, medido**: el `Vagrantfile` busca `net.ipv4.ip_forward=1` en `/etc/sysctl.conf` y casa con la l\xednea comentada\n',
                '  de f\xe1brica, as\xed que en el lab ni el reenv\xedo IPv4 ni `rp_filter` quedan guardados para el siguiente arranque.\n',
                '- **Avisos de Dependabot** (7, uno alto): todos en `mcp` y `wcmatch`, dependencias de semgrep, que solo audita en el lab. semgrep 1.190.0\n',
                '  sigue exigiendo `mcp==1.29.0` y `wcmatch~=8.3`: no se pueden subir.\n',
                '\n',
                '### Lecciones DAY371\n',
                '- **Al cambiar un formato, el test lee el del c\xf3digo; no lleva su propia copia.** Se cambi\xf3 la cabecera del test y no sus columnas: sigui\xf3 en\n',
                '  verde y el fallo sali\xf3 tres horas y media despu\xe9s, en `lab-e2e`.\n',
                '- **Un n\xfamero bajo no prueba un arreglo si no ha pasado lo que lo provocaba**: hizo falta un corte de verdad.\n',
                '- **Al vigilar una corrida, mirar primero si el log crece**: la segunda llevaba 48 minutos parada.\n',
                '- **Antes de relanzar un EMECAS, los pasos que no llegaron a correr y dependen del cambio, sueltos.**\n',
            ]),
        ]),
        'docs/continuity/PROMPT_CONTINUE_CLAUDE.md': (
            '201d83749b53e4fd67357482c746213f5c3c453966e9a933fe0c46960cde2179',
            'd55e510088e5c2add094a0c773a3b4a6e46a6477f371db63f7a0af0e3a0b8ccd', [
            (0, 1, [
                '# aRGus NDR \u2014 prompt de continuidad DAY372 (sigue de DAY371)\n',
            ]),
            (17, 17, [
                '- **DAY371** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY371): main en el merge del PR de docs; antes, `dd63a6202` (merge del #334). Tres PR\n',
                '  apilados con un EMECAS+++ **VERDE en 5h48m** sobre `f49a2aebf` (89 pasos).\n',
                '  - **#332**: DEBT-DDOS-BASE-SILENCIO-001, abierta y **CERRADA**. Sin tr\xe1fico, la base de una v\xedctima no cambia. Probado con un corte real.\n',
                '  - **#333**: DEBT-IPV6-REENVIO-001, abierta y **CERRADA**. aRGus no activa el reenv\xedo IPv6.\n',
                '  - **#334**: DEBT-DDOS-MEMORIA-VICTIMA-001, abierta y **CERRADA**. 35 d\xedas de memoria por v\xedctima; estado en formato v2.\n',
                '  - Nueva: DEBT-EMECAS-RELOAD-VBOXSVC-001 (tercera ca\xedda de `VBoxSVC`; issue #1078 de VirtualBox).\n',
                '  - Ramas mergeadas (ya borradas): `fix/d370-ddos-silencio`, `fix/d371-ipv6-reenvio` y `fix/d371-ddos-memoria`. Archivo:\n',
                '    `archivo/parcheadores-d371`. Lab: el del EMECAS verde de `f49a2aebf`.\n',
            ]),
            (384, 385, [
                '   a. **Lo que dice la nota privada de Alonso para DAY372** (fuera del repo; la pega \xe9l junto a este prompt). Si no la pega, ped\xedrsela.\n',
            ]),
            (386, 386, [
                '      Con el bronce de DAY371 quedar\xeda el 8,92 % de las filas.\n',
                '   c. **DEBT-EMECAS-RELOAD-VBOXSVC-001**, en la pila siguiente: que apagar las VMs en el EMECAS no tumbe `VBoxSVC`. VirtualBox, a la 7.2.24.\n',
            ]),
            (491, 492, [
                '## Lecciones medidas (DAY334-371)\n',
                '- **Al cambiar un formato, el test lee el del c\xf3digo; no lleva su propia copia** (DAY371, el fichero de estado v2 y el veredicto del reinicio).\n',
                '- **Un n\xfamero bajo no prueba un arreglo si no ha pasado lo que lo provocaba** (DAY371-372): el corte se provoc\xf3 con `setlinkstate3 off`.\n',
                '- **Al vigilar una corrida, mirar primero si el log crece** y si existe `emecas_actual.rc` (DAY371: 48 minutos parada sin verlo).\n',
                '- **Antes de relanzar un EMECAS, sueltos los pasos que no llegaron a correr y dependen del cambio** (DAY371).\n',
            ]),
            (870, 871, [
                '- Duraciones EMECAS+++ (verdes): DAY371 #332+#333+#334 5h48m (89 pasos); DAY370 #327+#328+#329 5h51m (88 pasos); DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d371_docs.py 1')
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
