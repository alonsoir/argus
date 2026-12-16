#!/usr/bin/env python3
"""d358_docs.py - documentacion de DAY357 (noche) y DAY358.

Seccion del BACKLOG y prompt de continuidad.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_docs.py
Comprueba el sha256 de partida de cada fichero, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'docs/BACKLOG.md', "antes": 'b3c743243a20325e2e506c1b66701f9d25fefefe5f6aa1d3569fbfa7e776fa7c', "despues": '9c9899f667e7f79684726ce9b041e5a3cf3700e446f5622f28e35cf4a260b40c',
         "trozos": [
             (12335, [
             ], [
                 '',
                 '## DAY357 (noche) y DAY358 \u2014 DEBT-LAB-RUNTIME-STANDARD-001, parte c3 (#262), y el R2 del reinicio (#261) [REINICIO-R2-VICTIMA-D357]',
                 '',
                 'Dos PR apilados con un EMECAS+++ **VERDE en 5h05m35s** sobre `cddb31c00` (16-dic, de 04:25:26 a 09:31:01,',
                 '`emecas_20261216_042526.log`). El primer intento de c3 (`emecas_20261215_191025.log`) cay\xf3 tras 3h19m en',
                 '`lab-e2e-reinicio-ordenada`, por un criterio del veredicto y no por c3: ver #261.',
                 '',
                 '### Hecho DAY357 (noche)',
                 '- **#262, c3: etcd-server con la regla com\xfan de ruta de config** (`argus/ruta_config.hpp`): `-c` manda; sin `-c`, defecto',
                 '  con `[CONFIG-DEFAULT]`; vac\xedo o fuera de `/etc/ml-defender/`, `[CONFIG-ERROR]` y no arranca. `--check-config` acepta',
                 '  cualquier ruta, porque Ansible valida un temporal.',
                 '  - Su identidad Ed25519 sale del mismo fichero que `-c`. Antes, `component_config_path` era un directorio al que se le',
                 '    a\xf1ad\xeda `<componente>.json`, e ignoraba `-c`.',
                 '  - Todos los arranques del repo, con su `-c`; el JSON del smoke enterprise, en `/etc/ml-defender/smoke-enterprise/` solo',
                 '    mientras dura la prueba. Tests: `test_etcd_server_ruta` (12), `test_uses_the_given_file`, y `test-ruta-config` cubre',
                 '    etcd-server.',
                 '  - Con c3, los cuatro componentes (firewall, sniffer, ml-detector, etcd-server) cumplen la regla. De la deuda quedan d y e.',
                 '- **#261, el R2 del reinicio** (`d303_veredicto_reinicio.sh`, `ordenada` y `kill9`): exig\xeda \xab1 bajo presion\xbb a secas,',
                 '  suponiendo que en el lab solo lo estar\xeda la v\xedctima del ataque. Ahora `d300_reinicio_e2e.sh` copia el CSV de estado con',
                 '  el sniffer parado (`ddos_victim_estado_parada.csv`) y el R2 exige que se restauren las mismas cifras de la copia y que',
                 '  la v\xedctima del ataque (192.168.100.1 proto 17) est\xe9 bajo presi\xf3n en ella. Otra v\xedctima bajo presi\xf3n sale como dato, con',
                 '  su IP. `test_d303_veredicto_r2.sh` (17 casos; con el c\xf3digo anterior pasan 4), dentro de `test-veredicto-reinicio`.',
                 '',
                 '### Medido DAY357 (noche) y DAY358',
                 '- La corrida ca\xedda: volcado de parada 11 v\xedctimas (2 bajo presi\xf3n) y restauradas 11 (2 bajo presi\xf3n); R1 18633 = 18633;',
                 '  R3 raz\xf3n 1,162. El sniffer hizo lo correcto.',
                 '- El R2 en los EMECAS guardados, hasta esa corrida: `ordenada`, 47 PASA y 2 FALLA (esta, y otra que perdi\xf3 la cifra al',
                 '  restaurar, como la l\xednea partida de DAY352); `kill9`, 47 PASA.',
                 '- **Sin saber: qui\xe9n era la segunda v\xedctima.** Se predijo .12 -> .1 TCP y no se confirm\xf3: sus alertas son de unos 40 s',
                 '  despu\xe9s del reinicio. No se ha repetido en las dos corridas sueltas ni en el EMECAS.',
                 '- Con el R2 nuevo, en el EMECAS: `ordenada` 11/1 (volcado, csv y restauradas); `kill9` 10/1 (csv y restauradas).',
                 '- Una corrida suelta de `ordenada` dio en el R3 raz\xf3n 1,088, por debajo de la banda orientativa de DAY300 (1,15-1,40, no',
                 '  decide; el criterio es 0,5).',
                 '- La huella de identidad del etcd-server de control-1, la misma antes y despu\xe9s de desplegar c3.',
                 '',
                 '### DEBT-VAULT-SMOKE-SIN-VAULT-001 (nueva, ABIERTA, la siguiente por decisi\xf3n de Alonso DAY357)',
                 '- `test-e2e-vault` (Acto I) y `vault-fault-inject` (Acto III) salen verdes **sin usar Vault**: el etcd-server de',
                 '  `build-vault` carga la `libcrypto_provider` community de `/usr/local/lib`; su huella es la de la semilla local en dos',
                 '  corridas con semillas distintas en Vault; y la fase 4 de `vault-fault-inject` acaba en `; true`. Anterior a c3.',
                 '- Por partes:',
                 '  1. que los pasos fallen si no es Vault de verdad: exigir `[VaultProvider]`, huella distinta de la local y la fase 4 sin',
                 '     `; true`. Tienen que caer con el c\xf3digo de hoy;',
                 '  2. que el binario cargue la biblioteca con Vault sin instalarla encima de la normal;',
                 '  3. medir si la identidad sale de Vault y si aguanta su ca\xedda.',
                 '',
                 '### DEBT-EMECAS-RUN-DOBLE-001 (nueva, menor, ABIERTA; OK de Alonso DAY358)',
                 '- `emecas_run.sh` impide lanzar dos corridas a la vez mirando solo si vive el lanzador, no el `make`. El 16-dic el',
                 '  lanzador de una corrida (04:10:04) hab\xeda muerto con su `make` vivo, y a las 04:20:25 se lanz\xf3 otra: cay\xf3 en',
                 '  `vagrant-destroy` porque Vagrant ten\xeda bloqueada `zeek`. Adem\xe1s la segunda se qued\xf3 con el registro de la primera',
                 '  (`emecas_progreso.txt`). Por qu\xe9 muri\xf3 el lanzador, sin medir.',
                 '- Arreglo: no lanzar si hay un `make emecas` vivo, y que `emecas_watch.sh` lo diga (con `nohup \u2026 > /dev/null`, el aviso',
                 '  del lanzador no se ve). Con su test.',
                 '',
                 '### Otras nuevas',
                 '- **DEBT-TEST-PLANO-CONTROL-ROJO-001** (menor): `make test-plano-control` falla tambi\xe9n en main limpio, por dos l\xedneas de',
                 '  `scripts/terceros/etcd_instalar.sh` (14 y 91), falso positivo aparente. No est\xe1 en el EMECAS.',
                 '',
                 '### Lecciones DAY357-358',
                 '- **Un criterio de E2E comprueba lo que debe cumplirse siempre, no lo que suele pasar** (\xablo restaurado es lo guardado, y',
                 '  la v\xedctima del ataque est\xe1 ah\xed\xbb, no \xabhay una\xbb). As\xed tolera el ruido del lab y adem\xe1s es m\xe1s estricto.',
                 '- **\xabEs indeterminismo\xbb solo vale despu\xe9s de mirar los datos**; no se relanza hasta que salga verde.',
                 "- **Antes de lanzar un EMECAS**: `ps -axo pid,ppid,pgid,lstart,command | grep '[m]ake emecas'` vac\xedo.",
             ]),
         ]},
        {"f": 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md', "antes": '0e4ecc0c5d1d8ff536784f0f48a9e4f9cf652e3f13cca63bc7719d72832d6d7b', "despues": '3b98b0c566dc23fbea67d54c0bc50195108156f8cd9a2dba047561feff041858',
         "trozos": [
             (14, [
             ], [
                 '- **DAY357 noche y DAY358** (detalle en `docs/BACKLOG.md`, secci\xf3n \xabDAY357 (noche) y DAY358\xbb): main en el merge del PR de',
                 '  docs de DAY358; antes, el merge del #262. Dos PR apilados con un EMECAS+++ **VERDE en 5h05m35s** sobre `cddb31c00`.',
                 '  - **#262**: DEBT-LAB-RUNTIME-STANDARD-001, parte c3: etcd-server con `ruta_config.hpp`, y su identidad Ed25519 del mismo',
                 '    fichero que `-c`. Los cuatro componentes cumplen ya la regla.',
                 '  - **#261**: el R2 del reinicio compara con el CSV de estado copiado con el sniffer parado y exige la v\xedctima del ataque;',
                 '    \xab1 bajo presion\xbb a secas tir\xf3 el 1.er EMECAS de c3 con el estado bien restaurado. Qui\xe9n era la segunda v\xedctima, sin',
                 '    saber: si se repite, el veredicto lo dice (`dato \u2026 otra victima bajo presion al parar`).',
                 '  - Ramas mergeadas (borrar en local): `fix/d357-veredicto-r2`, `fix/d357-ruta-config-c3`. Archivo:',
                 '    `archivo/parcheadores-d358`. Corridas: `logs/lab/day357/lab_reinicio_*` (en el Mac).',
                 '  - Lab: el del EMECAS verde de `cddb31c00`.',
             ]),
             (208, [
                 '## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY357)',
             ], [
                 '## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY358)',
                 '0. **DEBT-VAULT-SMOKE-SIN-VAULT-001** (decisi\xf3n de Alonso DAY357, por delante de las menores): `test-e2e-vault` y',
                 '   `vault-fault-inject` salen verdes sin usar Vault. Tres partes, en el BACKLOG; la primera, que caigan con el c\xf3digo de',
                 '   hoy. Con su EMECAS, DEBT-EMECAS-RUN-DOBLE-001 (OK de Alonso DAY358): `emecas_run.sh` no lanza si vive el `make` de otra',
                 '   corrida.',
             ]),
             (213, [
                 '   DAY356, c2 DAY357; quedan **c3** etcd-server con `ruta_config.hpp` (ya recibe `-c`, pero `main.cpp:215` tiene fija',
                 '   `/etc/ml-defender/etcd-server/` para su identidad Ed25519); **d** las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
             ], [
                 '   DAY356, c2 y c3 DAY357; quedan **d** las ~110 l\xedneas `[CONFIG-DEFAULT]` al',
             ]),
             (219, [
                 '   (nueva DAY357), DEBT-LOG-I18N-001 (nueva DAY356: cat\xe1logo de',
             ], [
                 '   (nueva DAY357), DEBT-TEST-PLANO-CONTROL-ROJO-001 (nueva DAY358), DEBT-LOG-I18N-001 (nueva DAY356: cat\xe1logo de',
             ]),
             (293, [
                 '## Lecciones medidas (DAY334-357)',
             ], [
                 '## Lecciones medidas (DAY334-358)',
                 '- **Un criterio de E2E comprueba lo que debe cumplirse siempre, no lo que suele pasar** (DAY357: \xab1 bajo presion\xbb). \xabEs',
                 '  indeterminismo\xbb solo vale despu\xe9s de mirar los datos; no se relanza hasta que salga verde.',
                 "- **Antes de lanzar un EMECAS, `ps -axo pid,ppid,pgid,lstart,command | grep '[m]ake emecas'` vac\xedo** (DAY358: el lanzador",
                 '  de una corrida muri\xf3 con su `make` vivo, y se lanz\xf3 otra encima).',
             ]),
             (571, [
                 '- **Config de firewall, sniffer y ml-detector** (DAY356-357): la ruta, con `argus/ruta_config.hpp` (defectos de sniffer y',
                 '  ml-detector ah\xed; el del firewall, `kRutaConfigDefecto` en `firewall/config_loader.hpp`), siempre bajo `/etc/ml-defender/`',
                 '  (Consejo DAY125). En el `Makefile`: `SNIFFER_CFG`, `SNIFFER_LIBPCAP_CFG`, `ML_DETECTOR_CFG`. El del firewall lleva',
             ], [
                 '- **Config de firewall, sniffer, ml-detector y etcd-server** (DAY356-357): la ruta, con `argus/ruta_config.hpp` (defectos',
                 '  de sniffer, ml-detector y etcd-server ah\xed; el del firewall, `kRutaConfigDefecto` en `firewall/config_loader.hpp`), siempre bajo `/etc/ml-defender/`',
                 '  (Consejo DAY125). En el `Makefile`: `SNIFFER_CFG`, `SNIFFER_LIBPCAP_CFG`, `ML_DETECTOR_CFG`, `ETCD_SERVER_CFG`. El del firewall lleva',
             ]),
             (613, [
                 '- Duraciones EMECAS+++ (verdes): DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y',
             ], [
                 '- Duraciones EMECAS+++ (verdes): DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditor\xeda: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y',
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
