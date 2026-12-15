#!/usr/bin/env python3
"""d357_docs.py - documentacion de DAY357.

Seccion DAY357 del BACKLOG y prompt de continuidad de DAY358.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_docs.py
Comprueba el sha256 de partida de cada fichero, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'docs/BACKLOG.md', "antes": '956e09c4640570098d6bc638e89f744a996e407c757de7c22ccc77979a7c05ac', "despues": 'b3c743243a20325e2e506c1b66701f9d25fefefe5f6aa1d3569fbfa7e776fa7c',
         "trozos": [
             (12269, [
             ], [
                 '',
                 '## DAY357 \u2014 DEBT-LAB-RUNTIME-STANDARD-001, parte c2 (#258), y fuera el cron de 72 h (#259) [RUTA-CONFIG-D357]',
                 '',
                 'Dos PR apilados con un EMECAS+++ **VERDE en 4h56m34s** sobre `0cb6d4740` (66 pasos, `emecas_20261215_105858.log`);',
                 '`git diff --stat 0cb6d4740 main`, vac\xedo tras los dos merges (`f51fe6bbd` y `4cc61da8f`). El primer intento',
                 '(`emecas_20261215_074702.log`) cay\xf3 a las 2h44m en `falco-silencio`, ajeno a los PR: ver abajo.',
                 '',
                 '### Hecho DAY357',
                 '- **#258, c2: sniffer (eBPF y libpcap) y ml-detector arrancan con el JSON de `-c` y nada lo contradice.**',
                 '  - Antes: cargaban la configuraci\xf3n por una ruta y la semilla por otra, fija en el c\xf3digo; ml-detector arrancaba sin',
                 '    `-c` en tmux y en su unidad (`../config/\u2026`, seg\xfan el directorio de trabajo); las unidades de `/opt` apuntaban a',
                 '    `/etc/ml-defender/<fichero>` sin la carpeta del componente; el target de TSAN, a un `detector.json` que no existe.',
                 '  - `common/include/argus/ruta_config.hpp`, la regla com\xfan (tambi\xe9n del firewall): con `-c`, ese JSON; sin `-c`, el de',
                 '    defecto con `[CONFIG-DEFAULT] \u2026 motivo=ausente`; `-c` vac\xedo o fuera de `/etc/ml-defender/`, `[CONFIG-ERROR]` (nivel',
                 '    nuevo de `config_log.hpp`) y no arranca. La ruta resuelta llega al cargador, plugins, etcd y SeedClient.',
                 '  - Los inyectores de `tools/`, con la ruta de la misma cabecera. Fuera `CommandLineArgs` del sniffer (sin uso) y',
                 '    `scripts/run_sniffer_with_iface.sh` (nadie lo nombraba). `run-detector` y `run-lab-dev`, con sudo para ml-detector.',
                 '  - Tests: `test_ruta_config` (33 comprobaciones; 8 cabeceras rotas, caen) y `make test-ruta-config`, paso nuevo del',
                 '    EMECAS: busca los arranques en todos los ficheros trackeados (25), no en una lista, y prueba 16 variantes rotas.',
                 '- **#259: fuera el cron de 72 h** que reiniciaba ml-detector (`restart_ml_defender.sh`, DAY30). Desde DAY128',
                 '  (`33c54d61`) ml-detector corre como root y el cron corr\xeda como `vagrant`: ni lo paraba ni pod\xeda leer `seed.bin`. Sus',
                 '  \xab\u2705\xbb no probaban un reinicio: solo miraba que hubiera alg\xfan `ml-detector` vivo.',
                 '',
                 '### Medido DAY357',
                 '- Los tres JSON de `/etc/ml-defender/` son enlaces a los de `/vagrant` (`-ef`); `seed.bin`, 0400 de root.',
                 '- En el defender: `test-firewall` 99/99 (antes, 98); los tres procesos, con `origen=-c` en su log; en el lab nuevo,',
                 '  `no crontab for vagrant`.',
                 '- El 1.er `pipeline-build` cay\xf3: ml-detector compila con `-Wsign-conversion` y `config_log.hpp` (de c1) convert\xeda `char`',
                 '  a `unsigned char` sin decirlo. Ahora es expl\xedcito y `test_ruta_config` compila con esos avisos.',
                 '',
                 '### DEBT-FALCO-FIM-COMO-SYSTEMD-001 (nueva, menor, ABIERTA)',
                 '- Falco 0.43.1 puede atribuir a `systemd` las lecturas de `wazuh-syscheckd` (el FIM de Wazuh) justo despu\xe9s de recargarse',
                 '  el agente: 12 CRITICAL falsos de `argus_lab_clave_leida_ajeno` en 4,3 ms (15-dic, 07:56:06 UTC) y `falco-silencio` en',
                 '  rojo. La regla reconoce al FIM por su ejecutable, y Falco le puso el de otro proceso.',
                 '- Medido: 1 de 41 corridas; Falco llevaba 22 min en marcha; 0 eventos perdidos en las 6 CPU (`counter_maps`, 13 425 514',
                 '  eventos); sin reproducir (600 procesos demonio, 300 con carga, todos bien). Pruebas: `logs/lab/day357` (en el Mac).',
                 '- Causa probable, le\xedda en el c\xf3digo de Falco y no demostrada: en el informe a sus mantenedores. Aqu\xed, sin detalle hasta',
                 '  que respondan.',
                 '- Falco no para el pipeline: solo avisa, y nada del repo act\xfaa a partir de sus alertas.',
                 '- La regla no se toca mientras no se sepa reproducir. Si se repite, antes de destruir el lab: `journalctl` de',
                 '  `falco-modern-bpf` y `wazuh-agent`, `bpftool map dump name counter_maps` y comparar.',
                 '',
                 '### Correcci\xf3n a DAY356',
                 '- **El bloque `scoring` de ml-detector NO es obsoleto**: `zmq_handler.cpp` usa `divergence_warn_threshold` y',
                 '  `malicious_threshold`, y el cargador los exige; sin el bloque, ml-detector no arranca. Lo obsoleto son dos campos de',
                 '  dentro (`divergence_high_threshold`, `requires_rag_threshold`) y `rag_logger`, y ninguno est\xe1 ya en los JSON del repo.',
                 '  De DEBT-CONFIG-OBSOLETOS-RETIRAR-001 solo queda `alerting` del firewall.',
                 '',
                 '### Decisiones de Alonso (DAY357)',
                 '- Todos los componentes arrancan con su JSON, el que fabrica Jenkins para cada instalaci\xf3n, desde que nacen. Arrancar sin',
                 '  `-c` es solo para una prueba r\xe1pida: un admin no arranca sin el JSON de su entorno.',
                 '- Ninguna acci\xf3n autom\xe1tica (matar, aislar, bloquear) se basa solo en una alerta de Falco.',
                 '- Avisar a los mantenedores de Falco.',
                 '',
                 '### Nuevas',
                 '- **DEBT-FALCO-FIM-COMO-SYSTEMD-001** (menor): arriba.',
                 '- **DEBT-TSAN-INTEGRACION-SIN-SUDO-001** (menor): el paso de integraci\xf3n de TSAN del `Makefile` lanza sniffer y',
                 '  ml-detector sin sudo y con `|| true`; con `seed.bin` 0400 de root no deber\xedan poder arrancar (le\xeddo, sin medir).',
                 '',
                 '### Lecciones DAY357',
                 '- **Comprobar un `.cpp` con los avisos de SU CMake** (`target_compile_options`), adem\xe1s de los del perfil: una cabecera',
                 '  com\xfan se prueba con los m\xe1s estrictos de quienes la incluyen.',
                 '- **Una lista de sitios hecha con un `grep` del patr\xf3n bueno no ve los malos** (los arranques sin `-c`): buscar el binario',
                 '  en posici\xf3n de orden, y que el test lo busque en todo el repo.',
                 '- **Si Falco da un CRITICAL, mirar `proc.cmdline` adem\xe1s de `proc.exepath`**, y leer la regla antes de culpar al PR.',
                 '- **Antes de destruir un lab con un fallo raro, los contadores del kernel**: desaparecen con \xe9l.',
             ]),
         ]},
        {"f": 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md', "antes": '4e802365d8ebe8a9e8f5fa46d59cb84dec1f2a61bffd90f43fd0b715e7e7252d', "despues": '0e4ecc0c5d1d8ff536784f0f48a9e4f9cf652e3f13cca63bc7719d72832d6d7b',
         "trozos": [
             (0, [
                 '# aRGus NDR \u2014 prompt de continuidad DAY357 (sigue de DAY356)',
             ], [
                 '# aRGus NDR \u2014 prompt de continuidad DAY358 (sigue de DAY357)',
             ]),
             (14, [
             ], [
                 '- **DAY357** (detalle en `docs/BACKLOG.md`, secci\xf3n DAY357): main en el merge del PR de docs de DAY357; antes,',
                 '  `4cc61da8f` (merge del #259). Dos PR apilados con un EMECAS+++ **VERDE en 4h56m34s** sobre `0cb6d4740` (66 pasos); el 1.er',
                 '  intento cay\xf3 en `falco-silencio` por un falso CRITICAL de Falco, ajeno a los PR (DEBT-FALCO-FIM-COMO-SYSTEMD-001).',
                 '  - **#258**: DEBT-LAB-RUNTIME-STANDARD-001, parte c2. `common/include/argus/ruta_config.hpp`, la regla com\xfan de firewall,',
                 '    sniffer, sniffer-libpcap y ml-detector: `-c` manda; sin `-c`, defecto con `[CONFIG-DEFAULT]`; vac\xedo o fuera de',
                 '    `/etc/ml-defender/`, `[CONFIG-ERROR]` y no arranca. Una sola ruta para cargador, plugins, etcd y SeedClient; los',
                 '    inyectores de `tools/`, tambi\xe9n. `test_ruta_config` (33) y `test-ruta-config` (25 arranques, en el EMECAS).',
                 '  - **#259**: fuera el cron de 72 h que reiniciaba ml-detector (DAY30; no pod\xeda funcionar desde DAY128).',
                 '  - Decisiones de Alonso DAY357: todos los componentes arrancan con el JSON que fabrica Jenkins para cada instalaci\xf3n; sin',
                 '    `-c`, solo una prueba r\xe1pida. Ninguna acci\xf3n autom\xe1tica se basa solo en una alerta de Falco.',
                 '  - Pendiente de Alonso: enviar el informe a los mantenedores de Falco (copia en `logs/lab/day357` del Mac). Hasta que',
                 '    respondan, el detalle no va al repo ni a las ramas de archivo.',
                 '  - Ramas mergeadas (borrar en local): `fix/d357-ruta-config-c2`, `fix/d357-cron-reinicio`. Archivo:',
                 '    `archivo/parcheadores-d357`. Pruebas del caso de Falco: `logs/lab/day357` (en el Mac, con su script de medida).',
                 '  - Lab al cerrar DAY357: el del EMECAS verde de `0cb6d4740`.',
             ]),
             (193, [
                 '## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY356)',
             ], [
                 '## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY357)',
             ]),
             (198, [
                 '   DAY356; quedan **c2** sniffer y ml-detector con la regla de c1, tambi\xe9n el prefijo `/etc/ml-defender/` que hoy solo',
                 '   comprueba el firewall y los inyectores de `tools/`; **c3** etcd-server; **d** las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
             ], [
                 '   DAY356, c2 DAY357; quedan **c3** etcd-server con `ruta_config.hpp` (ya recibe `-c`, pero `main.cpp:215` tiene fija',
                 '   `/etc/ml-defender/etcd-server/` para su identidad Ed25519); **d** las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
             ]),
             (201, [
                 '   por medir en la VM), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: `alerting` del firewall, `rag_logger` y',
                 '   `scoring` de ml-detector, cuando las plantillas de Jenkins est\xe9n al d\xeda), DEBT-LOG-I18N-001 (nueva DAY356: cat\xe1logo de',
             ], [
                 '   por medir en la VM), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las',
                 '   plantillas de Jenkins est\xe9n al d\xeda; `scoring` de ml-detector NO es obsoleto, correcci\xf3n DAY357),',
                 '   DEBT-FALCO-FIM-COMO-SYSTEMD-001 (nueva DAY357: la regla no se toca sin reproducirlo), DEBT-TSAN-INTEGRACION-SIN-SUDO-001',
                 '   (nueva DAY357), DEBT-LOG-I18N-001 (nueva DAY356: cat\xe1logo de',
             ]),
             (274, [
                 '    (el firewall ya, DAY356; sniffer y ml-detector, con c2).',
             ], [
                 '    (el `-c`, hecho DAY356 y DAY357; los logs, por comprobar).',
             ]),
             (276, [
                 '## Lecciones medidas (DAY334-356)',
             ], [
                 '## Lecciones medidas (DAY334-357)',
                 '- **Comprobar un `.cpp` con los avisos de SU CMake** (`target_compile_options`; ml-detector lleva `-Wconversion',
                 '  -Wsign-conversion`), adem\xe1s de `-O3 -flto -Werror` (DAY357: el 1.er build cay\xf3 por `config_log.hpp`).',
                 '- **Una lista de sitios hecha con un `grep` del patr\xf3n bueno no ve los malos** (DAY357: los arranques sin `-c`): buscar el',
                 '  binario en posici\xf3n de orden, en todo el repo.',
                 '- **Un CRITICAL de Falco: mirar `proc.cmdline` adem\xe1s de `proc.exepath`** y leer la regla antes de culpar al PR (DAY357:',
                 '  `wazuh-syscheckd` sali\xf3 como `systemd`). Antes de destruir el lab: `journalctl` de los dos servicios y',
                 '  `sudo bpftool map dump name counter_maps` (eventos perdidos por Falco).',
             ]),
             (547, [
                 '- **Config del firewall** (DAY356): `-c` o el defecto `kRutaConfigDefecto` (`firewall/config_loader.hpp`), siempre',
                 '  bajo `/etc/ml-defender/` (`safe_path::resolve_config`, Consejo DAY125; el sniffer y ml-detector a\xfan no lo exigen);',
                 '  `irp.isolate_json` en `firewall.json`. L\xedneas de config: `[CONFIG]`/`[CONFIG-DEFAULT]`/`[CONFIG-OBSOLETO]` con',
             ], [
                 '- **Config de firewall, sniffer y ml-detector** (DAY356-357): la ruta, con `argus/ruta_config.hpp` (defectos de sniffer y',
                 '  ml-detector ah\xed; el del firewall, `kRutaConfigDefecto` en `firewall/config_loader.hpp`), siempre bajo `/etc/ml-defender/`',
                 '  (Consejo DAY125). En el `Makefile`: `SNIFFER_CFG`, `SNIFFER_LIBPCAP_CFG`, `ML_DETECTOR_CFG`. El del firewall lleva',
                 '  `irp.isolate_json` en `firewall.json`. L\xedneas de config: `[CONFIG]`/`[CONFIG-DEFAULT]`/`[CONFIG-OBSOLETO]`/`[CONFIG-ERROR]` con',
             ]),
             (588, [
                 '- Duraciones EMECAS+++ (verdes): DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y',
             ], [
                 '- Duraciones EMECAS+++ (verdes): DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y',
             ]),
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[1]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: %d ficheros" % len(escribir))


if __name__ == "__main__":
    main()
