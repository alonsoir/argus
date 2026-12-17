#!/usr/bin/env python3
"""d359_docs.py - documentacion de DAY358 (tarde) y DAY359: seccion del BACKLOG y prompt de continuidad.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_docs.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import sys

FICHEROS = [{'antes': '9c9899f667e7f79684726ce9b041e5a3cf3700e446f5622f28e35cf4a260b40c',
  'despues': 'e2fc5218e18ba6700df10f22f1955b4764720cdfbd67c08bd6cc2639fc14573b',
  'f': 'docs/BACKLOG.md',
  'trozos': [(12370,
              ['### DEBT-VAULT-SMOKE-SIN-VAULT-001 (nueva, ABIERTA, la siguiente por decisión de Alonso DAY357)'],
              ['### DEBT-VAULT-SMOKE-SIN-VAULT-001 (nueva; CERRADA DAY359, #264 y #265)']),
             (12380,
              ['### DEBT-EMECAS-RUN-DOBLE-001 (nueva, menor, ABIERTA; OK de Alonso DAY358)'],
              ['### DEBT-EMECAS-RUN-DOBLE-001 (nueva, menor; CERRADA DAY359, #266)']),
             (12398,
              [],
              ['## DAY358 (tarde) y DAY359 — DEBT-VAULT-SMOKE-SIN-VAULT-001 (#264, #265) y DEBT-EMECAS-RUN-DOBLE-001 (#266), CERRADAS '
               '[VAULT-VIGIA-D358]',
               '',
               'Tres PR apilados con un EMECAS+++ **VERDE en 5h47m47s** sobre `ea8862f78` (del 16-dic 19:57:59 al 17-dic 01:45:46, 70 pasos,',
               '`emecas_20261216_195759.log`). El primer intento (`emecas_20261216_135530.log`) cayó tras 3h04m51s en `test-vault-acto3`,',
               'por un defecto del propio script: ver #265.',
               '',
               '### Hecho',
               '- **#264, Acto I de verdad** (`scripts/testing/vault_acto1.sh`, I1-I5): la `libcrypto_provider` con Vault se compila en',
               '  `/tmp/argus-vault-smoke`, sin instalarla, y se carga con `LD_LIBRARY_PATH`. Se exige `[VaultProvider]`, huella distinta',
               '  de la local, que cambie con otra semilla en Vault y que vuelva con la primera. `test-vault-acto1` (16 casos).',
               '- **#265, el etcd-server ve caer y volver a Vault.**',
               '  - Antes nadie llamaba a `refresh()` en producción: el bucle miraba `is_healthy()`, que solo cambia con `refresh()`. Y con',
               '    la caché válida, `refresh()` daba sano. Una caída de Vault no se veía nunca.',
               '  - Ahora pregunta cada `autonomy.vault_check_seconds` (30, [5, 3600]): NORMAL -> AUTONOMOUS con Vault caído aunque la caché',
               '    valga, lo guarda en disco, repite el aviso cada `autonomy.notice_seconds` (300, [10, 3600]) y vuelve a NORMAL. La',
               '    decisión, en una función pura (`etcd_server/vigia_vault.hpp`).',
               '  - Publica DEGRADED si falla la derivación de claves (antes no). Probado solo con tests unitarios, no en el lab.',
               '  - `started_with_cache` dice la verdad, y un AUTONOMOUS guardado en disco se deja en cuanto Vault responde.',
               '  - El firewall, en AUTONOMOUS, avisa y no corta conexiones.',
               '  - Acto III (`scripts/testing/vault_acto3.sh`, F1-F6): Vault colgado, de vuelta, token revocado, reinicio desde la caché',
               '    con la misma huella, y sin caché no arranca. `test-vault-acto3` (14 casos).',
               '- **#266**: `emecas_run.sh` no lanza con otro `make emecas` vivo aunque su lanzador haya muerto, y `emecas_watch.sh` lo dice.',
               '  `test-emecas-run` (12 casos; con el código anterior pasan 5).',
               '',
               '### Decisiones de Alonso DAY358',
               '- Con Vault caído y caché válida: detectar, avisar y guardar el estado; el firewall no corta nada. DEGRADED sigue cortando.',
               '- Un valor a cero o fuera de rango en `autonomy`: aviso en el log y el valor por defecto.',
               '',
               '### Medido',
               '- El `rc=141` del primer intento: SIGPIPE. El `printf` de bash hace una escritura por línea, y el servidor falso cerraba tras',
               '  leer la primera. Con la carga no tenía que ver: 5 de 3000 veces sin carga. Ahora la petición va en una sola escritura y',
               '  con SIGPIPE ignorada; el caso `salud_corta` fuerza el corte (el script anterior cae 3 de 3).',
               '- Con Vault de verdad, la huella tras reiniciar desde la caché es la misma (`f3815b8854cf2c79`, 16-dic).',
               '- El EMECAS tardó 42m12s más que el de `cddb31c00`. Los pasos con el firewall y el etcd-server en marcha, +6,4 %; el resto,',
               '  +18,6 %; los tres tests nuevos, 93 s. No viene del cambio; por qué el Mac fue más lento, sin medir.',
               '',
               '### Límites conocidos',
               '- Una semilla nueva en Vault no cambia la identidad en uso hasta reiniciar el etcd-server.',
               '- El aviso de autonomía al firewall va por un socket local, y en el lab el etcd-server está en control-N y el firewall en el',
               '  defender: leído en el código, sin medir. **DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001** (nueva, ABIERTA): medir si llega y, si no,',
               '  decidir por dónde.',
               '- ADR-047, fila D (token expirado con Vault caído), dice «firewall defensivo»; la decisión de DAY358 es no cortar. El ADR,',
               '  por poner al día.',
               '',
               '### Lecciones DAY358-359',
               '- **Un `rc` mayor que 128 es una señal (rc - 128)**: se mira antes de sospechar de los tiempos. Sospeché de una espera corta',
               '  por la carga, y era SIGPIPE.',
               '- **Un caso de test nuevo se prueba también contra el código de antes**: `salud_corta`, en su primera versión, pasaba con el',
               '  script roto.',
               '- **Para saber si un cambio frena, se compara con los pasos que no lo usan**, no solo con la corrida anterior.',
               '- **Lo que nadie llama no protege**: la máquina de autonomía tenía sus tests en verde y en producción no se movía.',
               ''])]},
 {'antes': '3b98b0c566dc23fbea67d54c0bc50195108156f8cd9a2dba047561feff041858',
  'despues': '32afd7b714bdecac053579e2f27ea31eb207a059f7c4270e9c3475e1c3590796',
  'f': 'docs/continuity/PROMPT_CONTINUE_CLAUDE.md',
  'trozos': [(0, ['# aRGus NDR — prompt de continuidad DAY358 (sigue de DAY357)'], ['# aRGus NDR — prompt de continuidad DAY359 (sigue de DAY358)']),
             (14,
              [],
              ['- **DAY358 tarde y DAY359** (detalle en `docs/BACKLOG.md`, sección «DAY358 (tarde) y DAY359»): main en el merge del PR de',
               '  docs de DAY359; antes, `d8c5c591f` (merge del #266). Tres PR apilados con un EMECAS+++ **VERDE en 5h47m47s** sobre',
               '  `ea8862f78` (70 pasos).',
               '  - **#264 y #265**: DEBT-VAULT-SMOKE-SIN-VAULT-001, CERRADA. Los Actos I y III usan Vault de verdad; el etcd-server pregunta',
               '    a Vault cada `autonomy.vault_check_seconds` y pasa a AUTONOMOUS si cae. Decisión de Alonso: en AUTONOMOUS el firewall',
               '    avisa y no corta; en DEGRADED, corta.',
               '  - **#266**: DEBT-EMECAS-RUN-DOBLE-001, CERRADA. `emecas_watch.sh` dice «VIVA SIN LANZADOR» si el `make` sigue solo.',
               '  - Al lanzar: `sleep 5; bash scripts/emecas/emecas_watch.sh 60`. Sin la pausa, la primera pantalla mezcla el log anterior.',
               '  - Ramas mergeadas (borrar en local): `fix/d358-vault-acto1`, `fix/d358-vault-vigia`, `fix/d358-emecas-doble`. Archivo:',
               '    `archivo/parcheadores-d359`. Medidas: `logs/lab/day358` (en el Mac).']),
             (219,
              ['0. **DEBT-VAULT-SMOKE-SIN-VAULT-001** (decisión de Alonso DAY357, por delante de las menores): `test-e2e-vault` y',
               '   `vault-fault-inject` salen verdes sin usar Vault. Tres partes, en el BACKLOG; la primera, que caigan con el código de',
               '   hoy. Con su EMECAS, DEBT-EMECAS-RUN-DOBLE-001 (OK de Alonso DAY358): `emecas_run.sh` no lanza si vive el `make` de otra',
               '   corrida.'],
              ['0. **DEBT-LAB-RUNTIME-STANDARD-001, partes d y e** (ver el punto 2). DEBT-VAULT-SMOKE-SIN-VAULT-001 y',
               '   DEBT-EMECAS-RUN-DOBLE-001, hechas DAY359 (#264-#266).']),
             (232,
              ['   (nueva DAY357), DEBT-TEST-PLANO-CONTROL-ROJO-001 (nueva DAY358), DEBT-LOG-I18N-001 (nueva DAY356: catálogo de'],
              ['   (nueva DAY357), DEBT-TEST-PLANO-CONTROL-ROJO-001 (nueva DAY358),',
               '   DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001 (nueva DAY359: medir si el aviso de autonomía llega de control-N al firewall), '
               'DEBT-LOG-I18N-001 (nueva DAY356: catálogo de']),
             (327,
              [],
              ['- **Un `rc` mayor que 128 es una señal (rc - 128)** (DAY358: 141 era SIGPIPE, no una espera corta): se mira antes que los',
               '  tiempos. El `printf` de bash a un socket hace una escritura por línea.',
               '- **Un caso de test nuevo se prueba también contra el código de antes** (DAY358: el primero pasaba con el script roto).'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_docs.py")
    escribir = []
    for x in FICHEROS:
        try:
            with open(x["f"], "rb") as g:
                b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        if hashlib.sha256(b).hexdigest() != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s no llega al sha256 esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n, x["despues"]))
    for f, n, d in escribir:
        with open(f, "r+b") as g:
            g.write(n)
            g.truncate()
        print(d, "", f)
    print("OK: %d ficheros" % len(escribir))


main()
