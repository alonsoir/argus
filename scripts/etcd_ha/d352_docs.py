#!/usr/bin/env python3
# d352_docs.py — documentación de DAY352: sección DAY352 al final de docs/BACKLOG.md y continuidad DAY353
# (docs/continuity/PROMPT_CONTINUE_CLAUDE.md).
#
# Uso, desde la raíz del repo, en una rama sacada de main (e13b2dfc9): python3 scripts/etcd_ha/d352_docs.py
# Comprueba el sha256 de partida de cada fichero, que cada ancla aparece una vez y el sha256 de llegada; si algo falla
# no escribe nada. Conserva el modo de los ficheros.
import hashlib
import os
import stat
import sys

BACKLOG_FIN = ("- **`git commit -m … -- <ruta>` confirma solo esa ruta**: el `git rm` que estaba en el índice siguió ahí para el\n"
               "  commit siguiente.\n")

BACKLOG_D352 = r"""
## DAY352 — `make audit` en el EMECAS (#233) y la línea partida del sniffer (#232): DEBT-AUDIT-EN-EMECAS-001 y DEBT-SNIFFER-LOG-LINEA-PARTIDA-001 CERRADAS [AUDIT-EMECAS-D352] [DDOS-LINEA-ENTERA-D352]

### Hecho DAY352 (dos PR apilados, un EMECAS)
- **#233** `fix/d352-audit-emecas` (merge `e13b2dfc9`) [AUDIT-EMECAS-D352], decisiones de Alonso DAY352: la auditoría,
  pasos propios del EMECAS justo tras `test-all` (`audit-semgrep`, `audit-clang-tidy-instalar`, `audit`) y
  `test-audit-limites`; las herramientas, en el defender de cada corrida (siguen fuera de la provisión base); en
  `contrib/audit/audit.mk`, toda llamada al defender con su nombre y con límite.
  - `6fb3e6e5f`: `argus_audit_llamada_limite_s` en `all.yml` (entero [60, 7200]), validado por `lab_comun.rb
    audit-limite` (deja en la salida el valor aplicado y su origen); `test_lab_comun.rb` de 23 a 32 casos.
  - `1b0c4e6a2`: las 13 llamadas de `audit.mk` por `$(EN_DEFENDER)` (largas) o `$(EN_DEFENDER_CORTA)` (las 4 cortas,
    con `argus_lab_llamada_vm_limite_s`): `perl scripts/emecas/con_limite.pl <límite> vagrant ssh defender -c`. Antes,
    `vagrant ssh -c` sin VM (iba a la `primary`) y sin límite. Los cuatro pasos en el EMECAS (59 → 63);
    `contrib/audit/test_audit_limites.sh` (26 casos, Mac, sin VMs: cableado; un vagrant falso colgado, cortado por el
    límite; uno que contesta, pasa; el orden en el EMECAS; cada comprobación contra un fichero roto a propósito); los
    dos tests de semgrep, con la línea nueva de `audit-semgrep`.
  - `416e8e416`: el límite, de 1800 a 3600 (ver Medido).
  - `e715b6f83`: `git merge` de `fix/d352-sniffer-linea-entera` en esta rama (la pila).
- **#232** `fix/d352-sniffer-linea-entera` (`50d42322a`; merge `71717932f`) [DDOS-LINEA-ENTERA-D352]:
  `escribir_linea(os, linea)` en `sniffer/include/ddos_victim_board.hpp` (la línea con su `\n`, en un solo
  `os.write`: un `sputn`, un `fwrite` con el `FILE` bloqueado; el sniffer no llama a `sync_with_stdio`); las cinco
  líneas `[DDOS-ESTADO]` (tres a `cout`, dos a `cerr`), compuestas en un `std::ostringstream` y escritas con ella.
  `test_ddos_victim_board.cpp`, bloque 16 (5 casos: cuenta las escrituras en el `streambuf` de `cout` y `cerr`).
- **EMECAS+++ de `e715b6f83` (la punta de la pila): VERDE en 5h06m** (`emecas_20261210_133702.log`). Después, #232
  contra main y mergeado; #233, abierto después, contra main y mergeado. `git diff --stat e715b6f83 main`, vacío.
- Parcheadores: `archivo/parcheadores-d352` (`d352_audit_en_emecas.py`, `d352_audit_limite_3600.py`,
  `d352_sniffer_linea_entera.py` y el de esta documentación).

### Medido DAY352
- **Antes de tocar nada**, en el defender del EMECAS de `c29c4d9dd` (recién encendido; predicción escrita y cumplida:
  sin semgrep, sin sus reglas y sin clang-tidy; cppcheck, sí). Desde el Mac, con `time`: `make audit-semgrep` desde
  cero 42,7 s (67 paquetes; la rueda de semgrep, 74,7 MB de PyPI), `make audit-clang-tidy-instalar` 11,8 s,
  `make audit-static` 48,0 s, `make audit-taint` 43,8 s.
- **`make audit` con el cableado nuevo, fuera del EMECAS** (pipeline parado): salida 0 en 12m23,9s; clang-tidy 70
  diagnósticos, 0 del analyzer, 679 s (DAY351: 686 s).
- **1.er EMECAS+++ (`1b0c4e6a2`, límite 1800): FALLA en 3h06m**, paso 55 `lab-e2e` (`emecas_20261210_063934.log`).
  Antes, en verde: `audit-semgrep` 1m02s, `audit-clang-tidy-instalar` 18s, `audit` 23m48s (clang-tidy 1320 s, con el
  pipeline arrancado: 1,94 veces lo de fuera), `test-audit-limites` 13s.
  - Cayó en `lab-e2e-reinicio-ordenada`: **R2** (restauración) `restauradas=1 (1_bajo_presion=0)` con un volcado de
    parada de 1 bajo presión. R1 y R3 pasaron. En `logs/lab/day303/lab_reinicio_ordenada/sniffer.log`, líneas 615-616:
    `[DDOS-ESTADO] restauradas ✅ [etcd-client] Config uploaded successfully!` y, en la siguiente, `10 victimas (1 bajo
    presion) de …, volcado de hace 45 s`: la línea del sniffer, partida por la de etcd-client
    (`etcd-client/src/etcd_client.cpp:393`). La restauración fue bien; el veredicto lee la línea.
  - En los 63 logs del EMECAS guardados, 3 con `RESULTADO FALLA (reinicio`: este (R2, ordenada) y los del 15-nov y del
    5-dic (R3, reinicio antes): primera vez de R2. Predije R1 o R3: fallé.
- **Provocado** (fuera del repo, en el entorno de Claude: dos hilos sobre el `stdout` real, 200 000 líneas): con varios
  `<<`, el R2 no reconocería 24 559 (12,3 %); con `escribir_linea`, las 200 000. etcd-client sigue escribiendo su línea
  en dos trozos (texto y `std::endl`): la del sniffer puede salir detrás de su texto, entera (23 642 de 200 000 en el
  experimento); el veredicto la reconoce (no ancla al principio).
- `test_ddos_victim_board` contra el código anterior: fallan exactamente los 5 casos nuevos (10, 4, 4, 7 y 3 escrituras
  por línea); con el cambio, OK, 98 comprobaciones, sin avisos con `-Wall -Wextra`.
- `test_audit_limites.sh` contra el código de main: 16 fallos; pasan solo los rechazos de ficheros rotos y «el vagrant
  que contesta pasa» (cierto también con el código viejo); el vagrant colgado, sin límite, tardó 90 s (3 llamadas de
  30 s).
- **2.º EMECAS+++ (`e715b6f83`, límite 3600): VERDE en 5h06m.** `audit-semgrep` 1m08s, `audit-clang-tidy-instalar`
  19s, `audit` 25m52s (clang-tidy 1437 s: 2,51 veces de margen con 3600; con 1800 habría sido 1,25; 70 diagnósticos, 0
  del analyzer; cppcheck sin `[error]`, 11 avisos; semgrep limpio), `test-audit-limites` 14s: la auditoría, 27m33s.
  Los tres reinicios, `RESULTADO PASA`; R2 en el ordenado, `restauradas=1 (1_bajo_presion=1)`, y la línea 614 de
  `sniffer.log`, entera. Otros pasos: `vagrant-up` 26m55s, `vagrant-provision` 40m09s, `bootstrap` 30m10s,
  `test-all` 16m07s, `lab-e2e` 1h53m, `mitre-check` 11m56s.
- 5h06m frente a los 4h26m de DAY351: 40 min; 27m33s son la auditoría; el resto, repartido en pasos que el PR no toca
  (sin comparar paso a paso).
- Sin explicar, apuntado: clang-tidy contó 23 unidades en `common` fuera del EMECAS (sobre los builds de
  `c29c4d9dd`) y 21 en el 1.er EMECAS (builds desde cero); 70 diagnósticos en las tres corridas.
- Mac: `test-audit-limites` en verde también con el make 3.81 y el sed y grep BSD (el entorno de Claude tiene GNU make
  4.3).

### Deudas
- **DEBT-AUDIT-EN-EMECAS-001 — CERRADA DAY352 (#233)**: `make audit` en el EMECAS, con sus instalaciones y con límite
  en cada llamada al defender.
- **DEBT-SNIFFER-LOG-LINEA-PARTIDA-001 — abierta y CERRADA DAY352 (#232)**: las cinco líneas `[DDOS-ESTADO]` del
  sniffer, en una sola escritura. Fuera de esta deuda, sin medir: otras líneas del pipeline que se escriben con varios
  `<<` desde hilos distintos (la de etcd-client, por ejemplo); solo importan si algo las lee.

### Lecciones DAY352
- **Una duración medida fuera del EMECAS no vale para dentro**: clang-tidy, 679 s con el pipeline parado y 1320-1437 s
  dentro del EMECAS, con el pipeline arrancado. Un límite se fija con la medida del sitio donde va a correr.
- **Una línea de log escrita con varios `<<` la parte otro hilo**: se compone entera y se escribe de una vez; para
  verlo, se provoca con dos hilos y se cuenta.
- **Un test que busca un texto en la salida de `make` lo encuentra también en la orden que make imprime** (receta sin
  `@`): anclar al principio de la línea.
- **Comprobar un paso por su nombre no ve la orden que lanza** (un `audit` que lanzara `audit-static` pasaba): comparar
  la línea entera.
- **Una pila de dos PR sin reescribir nada** (DAY352, bien): la rama B incorpora A con `git merge`; EMECAS sobre la
  punta; A contra main y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.
"""

CONT = [
    ("# aRGus NDR — prompt de continuidad DAY352 (sigue de DAY351)\n",
     "# aRGus NDR — prompt de continuidad DAY353 (sigue de DAY352)\n"),
    ("## Dónde estamos\n- **DAY351** (detalle en `docs/BACKLOG.md`, sección DAY351): main en el merge del PR de docs de DAY351; antes,\n",
     "## Dónde estamos\n"
     "- **DAY352** (detalle en `docs/BACKLOG.md`, sección DAY352): main en el merge del PR de docs de DAY352; antes,\n"
     "  `e13b2dfc9` (merge del #233). Entraron dos PR apilados con un solo EMECAS+++ verde (5h06m, sobre `e715b6f83`;\n"
     "  `git diff --stat e715b6f83 main`, vacío):\n"
     "  - **#233**: DEBT-AUDIT-EN-EMECAS-001 **CERRADA**. Tras `test-all`, `audit-semgrep`, `audit-clang-tidy-instalar` y\n"
     "    `audit` (y `test-audit-limites`, 26 casos). En `audit.mk`, toda llamada al defender con su nombre y\n"
     "    `con_limite.pl` (`EN_DEFENDER`, `EN_DEFENDER_CORTA`); límite largo `argus_audit_llamada_limite_s: 3600` en\n"
     "    `all.yml` (`lab_comun.rb audit-limite`). La auditoría añade 27m33s al EMECAS (clang-tidy 1437 s dentro, con el\n"
     "    pipeline arrancado; 679 s fuera).\n"
     "  - **#232**: DEBT-SNIFFER-LOG-LINEA-PARTIDA-001, abierta y **CERRADA**. El 1.er EMECAS cayó en el R2 del reinicio\n"
     "    ordenado: la línea `[DDOS-ESTADO] restauradas` salió partida por la de etcd-client. Ahora las cinco líneas\n"
     "    `[DDOS-ESTADO]` salen con `escribir_linea` (un `sputn`); provocado con dos hilos: 12,3 % partidas antes, 0 ahora.\n"
     "  - Ramas `fix/d352-audit-emecas` y `fix/d352-sniffer-linea-entera`: mergeadas (borrar en local). Archivo:\n"
     "    `archivo/parcheadores-d352`.\n"
     "  - Lab al cerrar DAY352: el del EMECAS verde de `e715b6f83`, con semgrep y clang-tidy en el defender.\n"
     "- **DAY351** (detalle en `docs/BACKLOG.md`, sección DAY351): main en el merge del PR de docs de DAY351; antes,\n"),
    ("## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY351)\n",
     "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY352)\n"),
    ("   (a) **Auditoría** (el reactor, #223, cppcheck sobre todo el repo, #225, y clang-tidy, #230, hechos): **la siguiente,\n"
     "   DEBT-AUDIT-EN-EMECAS-001** (`make audit` en el EMECAS; `audit-static` exige hoy semgrep vía `audit-tools`, y\n"
     "   `audit-clang-tidy` pide antes `make audit-clang-tidy-instalar` y `make pipeline-build`; 686 s medidos DAY351).\n"
     "   flawfinder, descartado.\n"
     "   (b) **Lentes E y F** de",
     "   (a) **Auditoría: HECHA** (el reactor, #223; cppcheck sobre todo el repo, #225; clang-tidy, #230; `make audit` en el\n"
     "   EMECAS, #233, DAY352). flawfinder, descartado.\n"
     "   (b) **La siguiente: lentes E y F** de"),
    ("## Lecciones medidas (DAY334-351)\n",
     "## Lecciones medidas (DAY334-352)\n"
     "- **Una duración medida fuera del EMECAS no vale para dentro** (DAY352: clang-tidy, 679 s con el pipeline parado y\n"
     "  1320-1437 s en el EMECAS): un límite se fija con la medida del sitio donde va a correr.\n"
     "- **Una línea de log escrita con varios `<<` la parte otro hilo** (DAY352, R2 del reinicio): se compone entera y se\n"
     "  escribe de una vez; se provoca con dos hilos y se cuenta.\n"
     "- **Un test que busca un texto en la salida de `make` lo encuentra también en la orden impresa** (receta sin `@`):\n"
     "  anclar al principio de la línea.\n"
     "- **Comprobar un paso por su nombre no ve la orden que lanza**: comparar la línea entera.\n"
     "- **Pila de dos PR sin reescribir** (DAY352, bien): B incorpora A con `git merge`; EMECAS sobre la punta; A contra main\n"
     "  y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.\n"),
    ("- clang-tidy (DAY350-351): opcional, `make audit-clang-tidy-instalar` y después `make audit-clang-tidy` (en `make audit`\n"
     "  desde #230; necesita `make pipeline-build` antes; 70 diagnósticos, 0 del analyzer, 686 s, DAY351); versiones en\n",
     "- clang-tidy (DAY350-352): `make audit-clang-tidy-instalar` y después `make audit-clang-tidy` (en `make audit` desde\n"
     "  #230; necesita `make pipeline-build` antes; 70 diagnósticos, 0 del analyzer; 679-686 s con el pipeline parado,\n"
     "  1320-1437 s dentro del EMECAS; los dos instaladores, pasos del EMECAS desde #233); versiones en\n"),
    ("- Duraciones EMECAS+++ (verdes): DAY351 #230 4h26m;",
     "- Duraciones EMECAS+++ (verdes): DAY352 #232+#233 5h06m (con la auditoría: 27m33s); DAY351 #230 4h26m;"),
]

CAMBIOS = [
    ("docs/BACKLOG.md", [(BACKLOG_FIN, BACKLOG_FIN + BACKLOG_D352)]),
    ("docs/continuity/PROMPT_CONTINUE_CLAUDE.md", CONT),
]

SHA = {
    "docs/BACKLOG.md": ("071e9023355c62a91bec4839ff173ec38e6cece0c00bc22dd61d4a261b373cbe", "685c49b9b08fc573e431402650048846e1a8f9c3cc98097e83fb6ea8409dc5da"),
    "docs/continuity/PROMPT_CONTINUE_CLAUDE.md": ("236fbf57ba9874e45e8fd69f602a368e8d8aac5855eefe365a3dcf86e58fcc04", "d13ed1fdcfed1a05afabc6c4b9bad3ea0062bf3a597a7afdeb78db941c3d77ad"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    calcular = os.environ.get("D352_CALCULAR") == "1"  # solo para calcular la tabla SHA; nunca al aplicar
    escribir, fallos = {}, []
    for ruta, anclas in CAMBIOS:
        with open(ruta, "rb") as f:
            antes = f.read()
        if not calcular and sha(antes) != SHA[ruta][0]:
            fallos.append(f"{ruta}: sha256 de partida {sha(antes)}, se esperaba {SHA[ruta][0]}")
            continue
        texto = antes.decode("utf-8")
        for i, (viejo, nuevo) in enumerate(anclas):
            n = texto.count(viejo)
            if n != 1:
                fallos.append(f"{ruta}: ancla {i} aparece {n} veces (se esperaba 1)")
                continue
            texto = texto.replace(viejo, nuevo, 1)
        despues = texto.encode("utf-8")
        if not calcular and sha(despues) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 de llegada {sha(despues)}, se esperaba {SHA[ruta][1]}")
        escribir[ruta] = (antes, despues)
    if calcular:
        for ruta, (antes, despues) in escribir.items():
            print(f'    "{ruta}": ("{sha(antes)}", "{sha(despues)}"),')
        print("fallos:", fallos)
        return 0 if not fallos else 1
    if fallos:
        for x in fallos:
            print("❌", x)
        print("❌ nada escrito")
        return 1
    for ruta, (_, despues) in escribir.items():
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
        tmp = ruta + ".d352.tmp"
        with open(tmp, "wb") as f:
            f.write(despues)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
        print(f"✅ {ruta} (modo {oct(modo)})")
    print("✅ d352_docs: hecho")
    return 0


if __name__ == "__main__":
    sys.exit(main())
