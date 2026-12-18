#!/usr/bin/env python3
"""d359_guia_protegidos.py - Guia de operaciones: los rangos protegidos salen del manifiesto firmado (ADR-060), no de ddos_protegidos

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_guia_protegidos.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'docs/operaciones/GUIA_OPERACIONES.md',
  'antes': '5632ed53c608bb1105b0c3d3d9117f0dc27ac5301d5c6247200afe489ed70a41',
  'despues': '2426f1f23b123433ef817a22590a86d8ad46caa31954315f35266a6b91c21e2c',
  'trozos': [(131,
    ['## DDOS-PROTEGIDOS [PROTEGIDOS-D300]'],
    ['## DDOS-PROTEGIDOS [PROTEGIDOS-MANIFIESTO-D318]']),
   (133,
    ['Rangos protegidos de la cabeza DDoS (`firewall.json`, bloque `ddos_protegidos`: `dmz`, `intranet`,',
     '`externos_criticos`). Un DROP de la cabeza DDoS cuyo ORIGEN cae en uno de ellos nunca se convierte en bloqueo',
     'automatico.'],
    ['Los rangos que aRGus no bloquea nunca (el plano de control, la intranet, la DMZ y los externos cr\xedticos) salen **solo del',
     'manifiesto firmado del hospital** (ADR-060). En `firewall.json` no hay rangos: solo qu\xe9 hospital y qu\xe9 planta es este firewall',
     '(`protegidos.hospital_id` y `protegidos.despliegue_id`).']),
   (137,
    ['| Linea en el log del firewall | Que significa | Que hacer |'],
    ['> **El bloque `ddos_protegidos` de `firewall.json` ya no se lee.** Los rangos escritos ah\xed **no protegen nada**, y tampoco hay',
     '> ya unos rangos privados protegidos por defecto: sin manifiesto verificado no hay ninguno. Si el bloque sigue en el JSON, el',
     '> firewall lo dice al arrancar con `[CONFIG-OBSOLETO] ... campo=ddos_protegidos`. Pasar esos rangos al manifiesto y quitarlo.',
     '',
     '**Ver y cambiar los rangos.** Con `argus-infra`, en un nodo de control (en el laboratorio, `vagrant ssh control-1`). Cada cambio',
     'es una versi\xf3n nueva firmada en Vault; los firewalls la recogen solos en `protegidos.consulta_sec` segundos (defecto 30), sin',
     'reiniciar.',
     '',
     '```',
     'sudo argus-infra list',
     'sudo argus-infra add --planta <despliegue_id> --categoria intranet --cidr 10.20.30.0/24 --interfaz <interfaz> \\',
     '     --motivo-entrada "<qu\xe9 es>" --motivo "<por qu\xe9 se cambia>"',
     'sudo argus-infra del --planta <despliegue_id> --cidr 10.20.30.0/24 --interfaz <interfaz> --motivo "<por qu\xe9>"',
     'sudo argus-infra diff',
     'sudo argus-infra deshacer <versi\xf3n> --motivo "<por qu\xe9>"',
     '```',
     '',
     '`--comun` en lugar de `--planta` pone la entrada en todas las plantas. `--interfaz` es aquella del firewall por la que entra ese',
     'origen. Categor\xedas: `infraestructura` (solo hosts), `intranet`, `dmz` y `externos_criticos`. El rango m\xe1s amplio que se puede firmar',
     'en cada una lo fija `limites` en `/etc/argus-infra/argus-infra.json`; en IPv6, solo /128.',
     '',
     '**Comprobar que protege:** `[SOMBRA-DDOS] protegidos: ... manifiesto=version N` en el log del firewall, con la N de',
     '`argus-infra list`.',
     '',
     '| L\xednea en el log del firewall | Qu\xe9 significa | Qu\xe9 hacer |']),
   (139,
    ['| `[SOMBRA-DDOS] rangos protegidos (JSON): ...` | Rangos efectivos al arrancar | Comprobar que son los de esta instalacion |',
     '| `[SOMBRA-DDOS] rangos protegidos (DEFECTO RFC 1918 + fc00::/7)` y `[CONFIG-DEFAULT] ddos_protegidos: rigen los rangos privados por defecto` en cada resumen | El JSON no tiene ningun rango valido; se protege todo el espacio privado | Configurar `dmz`, `intranet` y `externos_criticos` reales y reiniciar el firewall-acl-agent. Mientras tanto ningun origen privado se bloquea |',
     "| `[CONFIG-DEFAULT] ddos_protegidos.<lista>: entrada '...' descartada` | Entrada mal formada; el resto sigue protegiendo | Corregir el formato (CIDR IPv4 o IPv6, p. ej. `10.20.0.0/16`) |",
     '| `[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=... categoria=...` | Un host protegido se comporta como origen de un ataque segun la cabeza DDoS. No se bloquea | Investigar ese host con el evento y la victima: comprometido (bot interno, posible movimiento lateral), reflector legitimo mal configurado (DNS/NTP propio o de un proveedor critico) o error del modelo. Si es un externo critico, avisar al proveedor |',
     '| `[SOMBRA-DDOS] protegidos: alertas=N dmz=.. intranet=.. externos_criticos=.. por_defecto=0/1` | Contadores acumulados en cada resumen | Una cifra que crece de forma sostenida merece investigacion aunque no haya bloqueo |'],
    ['| `[PROTEGIDOS-MANIFIESTO] verificado version=N ... entradas=...` | Manifiesto verificado y aplicado, con sus entradas por categor\xeda | Comprobar que son las de esta instalaci\xf3n |',
     '| `[SOMBRA-DDOS] rangos protegidos (manifiesto version N): ...` | Rangos activos al arrancar | Lo mismo |',
     '| `[INFRA-CAMBIO] version A -> B firmante=... motivo=...` | Alguien ha cambiado los rangos | Confirmar que el cambio es leg\xedtimo. Si no lo es, `argus-infra deshacer A` e investigar el firmante |',
     '| `[PROTEGIDOS-SIN-MANIFIESTO] ...` al arrancar y cada `protegidos.aviso_sec` | **Ning\xfan rango protegido.** La mitigaci\xf3n real de la cabeza DDoS queda bloqueada (candado) | Urgente. Si faltan `hospital_id` o `despliegue_id` (`[CONFIG-AVISO]`), ponerlos. Si no hay manifiesto publicado, firmar el primero con `argus-infra init` |',
     '| `[PROTEGIDOS-MANIFIESTO-RECHAZADO] motivo=...` | Ha llegado un manifiesto que no vale: `formato`, `firma`, `version` (m\xe1s antiguo que el aplicado), `hospital`, `planta` o `limite`. Se conserva lo que hab\xeda | `firma` o `version` pueden ser un ataque: investigar qui\xe9n lo ha publicado. En los dem\xe1s, `argus-infra verificar` y firmar una versi\xf3n correcta |',
     '| `[PROTEGIDOS-CONSULTA] ... (fallidas=N; se conserva lo vigente)` | El etcd-server no responde o no tiene manifiesto. Los rangos vigentes siguen protegiendo | Mirar el etcd-server: `make pipeline-status` |',
     '| `[PROTEGIDOS-CACHE] la cach\xe9 ya no verifica ...` | La copia en disco del manifiesto est\xe1 da\xf1ada o la han tocado. En memoria sigue la buena | Investigar qui\xe9n ha escrito en el fichero antes de reiniciar el firewall |',
     '| `[PROTEGIDOS-INFRA-INCOMPLETA] ...` | El manifiesto no cubre los nodos de control de `etcd.endpoints`: un DDoS podr\xeda acabar bloque\xe1ndolos | A\xf1adirlos con `--categoria infraestructura` |',
     '| `[PROTEGIDOS-RUTA] <red>: ...` | La interfaz de esa entrada no es por la que llega esa red | Corregir la interfaz en el manifiesto |',
     '| `[PROTEGIDOS-SPOOFING] origen protegido falsificado: ...` | Llegan paquetes que se hacen pasar por un host protegido | Ataque o red mal configurada. Evidencia: `journalctl -k \\| grep ARGUS-SPOOF` |',
     '| `[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=... categoria=...` | Un host protegido se comporta como origen de un ataque, seg\xfan la cabeza DDoS. No se bloquea | Investigar ese host con el evento y la v\xedctima: comprometido (bot interno, posible movimiento lateral), reflector leg\xedtimo mal configurado (DNS/NTP propio o de un proveedor cr\xedtico) o error del modelo. Si es un externo cr\xedtico, avisar al proveedor |',
     '| `[SOMBRA-DDOS] protegidos: alertas=N dmz=.. intranet=.. externos_criticos=.. infraestructura=.. manifiesto=...` | Contadores acumulados y versi\xf3n vigente, en cada resumen | `manifiesto=ninguno`: como `[PROTEGIDOS-SIN-MANIFIESTO]`. Una cifra que crece de forma sostenida merece investigaci\xf3n aunque no haya bloqueo |']),
   (145,
    ['El detalle `ALERTA_PROTEGIDO` se limita a `ddos_shadow.anomalias_detalle_max` lineas por periodo de resumen; el',
     'resto se cuenta en la linea `protegidos:`.'],
    ['El detalle `ALERTA_PROTEGIDO` se limita a `ddos_shadow.anomalias_detalle_max` l\xedneas por periodo de resumen; el resto se cuenta',
     'en la l\xednea `protegidos:`.'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_guia_protegidos.py")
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
