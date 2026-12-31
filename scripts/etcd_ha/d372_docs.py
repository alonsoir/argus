#!/usr/bin/env python3
# d372_docs.py - DAY372 (DOCS-D372). En la raiz del repo, rama docs/d372, sobre main (1b7e345cc):
#   python3 scripts/etcd_ha/d372_docs.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/BACKLOG.md': (
            'f9f2aa403c071be058fea3291a43e6e0e71ebfc0d4f985257881c21ccc522732',
            '2e85fa56f4604e9218295392c5d97b48bb3e4bcc474091207712dbdf9aa8d90d', [
            (13398, 13398, [
                '\n',
                '## DAY372 \u2014 una v\xedctima bajo presi\xf3n tiene salida: el administrador decide [DDOS-NIVELES-D371] [ARGUS-DDOS-D372] [AVISO-DDOS-D372]\n',
                '\n',
                'Siete PR apilados con un EMECAS+++ **VERDE en 7h05m** sobre `a98266f36` (91 pasos), ya con VirtualBox 7.2.24: #336\n',
                '(`fix/d371-ddos-niveles`), #337 (`fix/d372-reload`), #338 (`fix/d372-ddos-caducidad`), #339 (`fix/d372-argus-ddos`), #340\n',
                '(`fix/d372-veredicto-r3`), #341 (`fix/d372-aviso-ddos`) y #342 (`fix/d372-aceptado-e2e`). Main es id\xe9ntico a la punta probada (`diff` vac\xedo).\n',
                '\n',
                '### Hecho\n',
                '- **DEBT-DDOS-PRESION-SIN-SALIDA-001, abierta y CERRADA** (#336, #338, #339, #341): un servicio que crece de forma leg\xedtima y se queda ah\xed se\n',
                '  quedaba bajo presi\xf3n para siempre. Decisiones de Alonso (DAY371 y DAY372):\n',
                '  - Bajo presi\xf3n, la base sigue congelada. Encima, el sniffer apunta cu\xe1nto dura y cu\xe1nto llega por v\xedctima, protocolo y hora local, y\n',
                '    **el administrador acepta o rechaza**. Nunca se acepta sola.\n',
                '  - Lo aceptado vale a su hora, una m\xe1s o una menos, y hasta 1,5 veces el nivel **medio**. Aceptada: DDoS v2 la analiza y no se act\xfaa.\n',
                '  - Caduca a los 35 d\xedas sin usarse. Tras rechazar, vuelve a preguntar al d\xeda siguiente si sigue.\n',
                '- **`argus-ddos`** (#339), en la m\xe1quina del sniffer: `estado`, `mirar IP`, `revisar IP`, `retirar IP`. Se trabaja siempre con la IP,\n',
                '  tecleada dos veces. Ense\xf1a qui\xe9n lo env\xeda (del bronce, todas las IP), qu\xe9 piensa aRGus y qu\xe9 comprobar; aconseja rechazar o comprobar,\n',
                '  nunca aceptar. Es una sola lente: el grafo, Suricata y Zeek, en la admin-gui, que puede leer su `--json`.\n',
                '- **Aviso por Discord** (#341): al momento y cada 24 h hasta que alguien decida, 10 por hora como mucho, con la IP y la orden exacta. Cada\n',
                '  decisi\xf3n tambi\xe9n se avisa, con qui\xe9n la tom\xf3. Reglas de Wazuh 100570-100573. Excepci\xf3n aprobada a los avisos sin IP (DAY371).\n',
                '- **DEBT-EMECAS-RELOAD-VBOXSVC-001, CERRADA** (#337): `lab_reiniciar.sh` apaga las VMs desde dentro, de una en una y sin `showvminfo`, con\n',
                '  una sola recuperaci\xf3n. En el EMECAS, 8 VMs apagadas en 12-20 s cada una, sin forzar ni recuperar. Fuera del EMECAS, despu\xe9s `make up`.\n',
                '- **DEBT-LAB-REINICIO-R3-OTROS-FLUJOS-001, abierta y CERRADA** (#340): el R3 del reinicio contaba las marcas de todos los flujos y pod\xeda\n',
                '  aprobar sin haber detectado el ataque. Ahora cuenta los episodios del ataque.\n',
                '- **`lab-e2e-aceptado`** (#342), en el EMECAS (unos 11 min): aceptar, atacar, ver que no se act\xfaa, retirar y ver que se vuelve a actuar.\n',
                '\n',
                '### Medido\n',
                '- **Ataque aceptado en el lab**: 21 600 paquetes de ataque y 0 episodios del firewall contra la v\xedctima, con el modelo dando por ataque unos\n',
                '  600 de cada 700 eventos. Las 109 marcas eran de or\xedgenes protegidos (con detalle, 40 de `.12` y 8 de `.20`): DEBT-DDOS-COLATERAL-LEGITIMO-001.\n',
                '- Con esa corrida, el R3 anterior daba `PASA` (69 y 40 marcas); el nuevo, `FALLA` (0 y 0). En el EMECAS: `ordenada` 8953 y 9009; `kill9`\n',
                '  8509 y 9406.\n',
                '- **En el EMECAS**, retirado lo aceptado, el firewall vuelve a actuar a los 4 s.\n',
                '- **`revisar` tardaba de 32 a 40 s**: preguntaba la fecha de los 57 823 ficheros del bronce. Ahora mira solo los de esas horas, por su nombre,\n',
                '  10 s como mucho y con la prioridad m\xe1s baja: 3 s. En el EMECAS, 11 s: agot\xf3 el tiempo y lo dijo.\n',
                '\n',
                '### Notas y deudas\n',
                '- **EMECAS m\xe1s lento, sin explicar**: los pasos comunes tardaron 75 min m\xe1s que en DAY371 (el E2E nuevo son unos 11), y la compilaci\xf3n, 1h06m\n',
                '  en vez de 37m56s. El Mac estaba solo para el EMECAS. Por medir: calor (`pmset -g therm`) o VirtualBox 7.2.24.\n',
                '- **DEBT-VIGILANCIA-SIN-WEBHOOK-001 \u2014 NUEVA**: sin webhook, los avisos se registran y no llegan a nadie. Una instalaci\xf3n as\xed tiene que notarse\n',
                '  el primer d\xeda. En el lab, el EMECAS borra el webhook con la VM: despu\xe9s, `make aviso-webhook`.\n',
                '- **DEBT-LAB-BRONCE-ACUMULADO-001 \u2014 NUEVA**: `logs/correlation` guarda el bronce de todas las corridas (57 823 ficheros). Decidir cu\xe1nto se\n',
                '  conserva, en el lab y en producci\xf3n.\n',
                '- **Bloquear or\xedgenes desde `argus-ddos`**: en rama aparte; nunca la v\xedctima ni un protegido.\n',
                '\n',
                '### Lecciones DAY372\n',
                '- **Una herramienta para el administrador la prueba quien no sabe usarla**: \xab\xbfc\xf3mo podr\xeda averiguarlo antes de aceptar?\xbb cambi\xf3 la pantalla\n',
                '  entera, y un `aceptar` en min\xfasculas quit\xf3 un tropiezo.\n',
                '- **aRGus puede decir que algo parece un ataque, no que sea leg\xedtimo**: eso lo sabe una persona.\n',
                '- **Un test que fabrica sus datos con el mismo error que el c\xf3digo pasa igual**: el protocolo del bronce es un nombre, no un n\xfamero.\n',
                '- **Una predicci\xf3n fallida se investiga aunque salga `PASA`**: as\xed apareci\xf3 el fallo del R3.\n',
                '- **Mirar las horas de una salida en verde**: 40 s en una l\xednea habr\xedan tumbado el EMECAS cinco horas despu\xe9s.\n',
            ]),
        ]),
        'docs/continuity/PROMPT_CONTINUE_CLAUDE.md': (
            'd55e510088e5c2add094a0c773a3b4a6e46a6477f371db63f7a0af0e3a0b8ccd',
            '5d181fa486b08b38b28bb7f03183dd7bccd564a11466d566118677d3a8c6da7b', [
            (0, 1, [
                '# aRGus NDR \u2014 prompt de continuidad DAY373 (sigue de DAY372)\n',
            ]),
            (17, 17, [
                '- **DAY372** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY372): main en el merge del PR de docs; antes, `1b7e345cc` (merge del #342). Siete PR\n',
                '  apilados con un EMECAS+++ **VERDE en 7h05m** sobre `a98266f36` (91 pasos), con VirtualBox 7.2.24.\n',
                '  - **#336, #338, #339 y #341**: DEBT-DDOS-PRESION-SIN-SALIDA-001, abierta y **CERRADA**. El administrador acepta o rechaza con `argus-ddos`\n',
                '    el tr\xe1fico que se queda bajo presi\xf3n; le avisa Discord con la IP y la orden exacta.\n',
                '  - **#337**: DEBT-EMECAS-RELOAD-VBOXSVC-001 **CERRADA**. Para apagar el lab a mano, tampoco `vagrant halt`: desde dentro y de una en una.\n',
                '  - **#340**: el R3 del reinicio cuenta solo el ataque. **#342**: `lab-e2e-aceptado`, en el EMECAS.\n',
                '  - Nuevas: DEBT-VIGILANCIA-SIN-WEBHOOK-001 y DEBT-LAB-BRONCE-ACUMULADO-001. Por medir: por qu\xe9 el EMECAS fue 75 min m\xe1s lento.\n',
                '  - Archivo: `archivo/parcheadores-d372`. Lab: el del EMECAS verde de `a98266f36`; tras \xe9l, `make aviso-webhook`.\n',
            ]),
            (392, 393, [
                '   a. **Lo que dice la nota privada de Alonso para DAY373** (fuera del repo; la pega \xe9l junto a este prompt). Si no la pega, ped\xedrsela.\n',
            ]),
            (395, 396, [
            ]),
            (501, 502, [
                '## Lecciones medidas (DAY334-372)\n',
                '- **Una predicci\xf3n fallida se investiga aunque salga `PASA`** (DAY372, el R3 aprobaba sin haber visto el ataque).\n',
                '- **Mirar las horas de una salida en verde** (DAY372): 40 s en una l\xednea habr\xedan tumbado el EMECAS cinco horas despu\xe9s.\n',
                '- **Un test que fabrica sus datos con el mismo error que el c\xf3digo pasa igual** (DAY372): leer el formato del c\xf3digo que los escribe.\n',
                '- **Las \xf3rdenes para una VM se dan enteras, para pegarlas en el Mac** (DAY372): `vagrant ssh defender -- -t "sudo \u2026"`.\n',
            ]),
            (884, 885, [
                '- Duraciones EMECAS+++ (verdes): DAY372 #336-#342 7h05m (91 pasos; 75 min m\xe1s en los pasos comunes, sin explicar); DAY371 #332+#333+#334 5h48m (89 pasos); DAY370 #327+#328+#329 5h51m (88 pasos); DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_docs.py 1')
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
