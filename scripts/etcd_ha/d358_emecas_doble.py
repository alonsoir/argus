#!/usr/bin/env python3
"""d358_emecas_doble.py - [EMECAS-RUN-DOBLE-D358] DEBT-EMECAS-RUN-DOBLE-001.

emecas_run.sh no lanza si hay un make emecas vivo, aunque su lanzador haya muerto; emecas_watch.sh lo dice. Con su test.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_emecas_doble.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import os
import hashlib
import sys

FICHEROS = [{'antes': '4b52a0ea47ab224754c43461bfc52ea74003d7c0990632fcc871378a12a81712',
  'despues': 'bdf866841342be10848137a4616627b500d4569f9ee9e36e713e472aa6299825',
  'f': 'Makefile',
  'trozos': [(1392, [], ['\t@$(EMECAS_PASO) test-emecas-run -- $(MAKE) test-emecas-run']),
             (1651,
              [],
              ['',
               '# [EMECAS-RUN-DOBLE-D358] emecas_run.sh no lanza con otra corrida viva, aunque su lanzador haya muerto, y emecas_watch.sh lo',
               '# dice. Con ps, make y caffeinate falsos, en un directorio temporal (Mac, sin VMs).',
               '.PHONY: test-emecas-run',
               'test-emecas-run:',
               '\t@bash scripts/emecas/test_emecas_run.sh'])]},
 {'antes': 'ac8fb41b74403858c62562bfe874515394219dbe5ad86d83137674378367a9b4',
  'despues': '07e3f615d4176fd0086c97356d274d34d316bf6a2f128920cd135f9a57564df5',
  'f': 'scripts/emecas/emecas_run.sh',
  'trozos': [(14,
              ['if [[ -f "$DIR/emecas_actual.pid" ]] && kill -0 "$(cat "$DIR/emecas_actual.pid")" 2>/dev/null && [[ ! -f "$DIR/emecas_actual.rc" ]]; '
               'then'],
              ['# [EMECAS-RUN-DOBLE-D358] ni con el lanzador vivo ni con su make vivo. Lanzado con la salida a /dev/null este aviso no se',
               '# ve: emecas_watch.sh muestra entonces la corrida que ya había.',
               '. "$(dirname "$0")/emecas_vivo.sh"',
               'if [[ ! -f "$DIR/emecas_actual.rc" ]] && lanzador_vivo "$(cat "$DIR/emecas_actual.pid" 2>/dev/null)"; then']),
             (16,
              [],
              ['  exit 1',
               'fi',
               'mk=$(make_emecas_vivo)',
               'if [[ -n "$mk" ]]; then',
               '  echo "[EMECAS-RUN] hay un make emecas vivo (pid ${mk}) sin su lanzador; no lanzo otra. Para pararlo: kill -TERM -${mk}"'])]},
 {'antes': None,
  'despues': 'b0733f1dee083d53347af4ff661802ee418a46114e2d2b3e06fa202de9919166',
  'f': 'scripts/emecas/emecas_vivo.sh',
  'nuevo': ['#!/usr/bin/env bash',
            '# scripts/emecas/emecas_vivo.sh — [EMECAS-RUN-DOBLE-D358] lo usan emecas_run.sh y emecas_watch.sh (source), Mac.',
            '# El 16-dic el lanzador de una corrida murió con su make vivo; emecas_run.sh solo miraba el lanzador y dejó lanzar otra',
            '# encima, que cayó en vagrant-destroy y se quedó con el registro de la primera (DEBT-EMECAS-RUN-DOBLE-001).',
            '',
            '# make_emecas_vivo: pid del primer «make emecas», «emecas++» o «emecas+++» en marcha; nada si no hay. No cuentan los demás',
            '# objetivos (emecas-progreso, emecas-frescura...).',
            'make_emecas_vivo() {',
            "  ps -A -o pid=,command= | LC_ALL=C awk '$2 ~ /(^|\\/)g?make$/ && $3 ~ /^emecas\\+*$/ { print $1; exit }'",
            '}',
            '',
            '# lanzador_vivo PID: el pid sigue siendo un emecas_run.sh (tras reiniciar el Mac puede ser otro proceso)',
            'lanzador_vivo() {',
            '  [ -n "${1:-}" ] || return 1',
            '  ps -A -o pid=,command= | LC_ALL=C awk -v p="$1" \'$1 == p && /emecas_run\\.sh/ { e = 1 } END { exit !e }\'',
            '}',
            '']},
 {'antes': 'eabc66e1ed1c9e6393f5a27c65d8450c9ba2cd0cfec41c258262714b53467840',
  'despues': 'fe208cfa583b42d9f0d17c2325ac115c8804b698878bbd66c5d8e65b76daef8e',
  'f': 'scripts/emecas/emecas_watch.sh',
  'trozos': [(13, [], ['. "$(dirname "$0")/emecas_vivo.sh"  # [EMECAS-RUN-DOBLE-D358]']),
             (83, [], ['  mk=$(make_emecas_vivo)']),
             (86,
              ['  elif kill -0 "$(cat "$DIR/emecas_actual.pid" 2>/dev/null || echo 0)" 2>/dev/null; then'],
              ['    if [[ -n "$mk" ]]; then estado="${estado}"$\'\\n\'"OJO     hay otro make emecas vivo (pid ${mk}), de otra corrida: no lances '
               'otra"; fi',
               '  elif lanzador_vivo "$(cat "$DIR/emecas_actual.pid" 2>/dev/null)"; then']),
             (98,
              [],
              ['  elif [[ -n "$mk" ]]; then',
               '    estado="VIVA SIN LANZADOR (make pid ${mk}): sigue, pero no dejara rc al acabar; mira entonces el final del log. No lances '
               'otra"'])]},
 {'antes': None,
  'despues': '4e4d9f118dd852c67c5b954a63e4282f4f8c844a5d4887bf772172edf8dc2a26',
  'f': 'scripts/emecas/test_emecas_run.sh',
  'nuevo': ['#!/usr/bin/env bash',
            '# scripts/emecas/test_emecas_run.sh — [EMECAS-RUN-DOBLE-D358] test de emecas_run.sh y emecas_watch.sh con ps, make,',
            '# caffeinate y sleep falsos, en un temporal. Las líneas de ps son las del Mac del 16-dic. No lanza nada ni toca logs/.',
            '# Uso (Mac o Linux): bash scripts/emecas/test_emecas_run.sh [CARPETA]   (por defecto, la de este test)',
            'set -u',
            'A=$(cd "${1:-$(dirname "$0")}" && pwd) || exit 2',
            'T=$(mktemp -d) || exit 2',
            'trap \'rm -rf "$T"\' EXIT',
            'mkdir -p "$T/bin" "$T/repo/logs/lab/emecas"; D=$T/repo/logs/lab/emecas; export T',
            'printf \'#!/bin/bash\\ncat "$T/ps.txt"\\n\' > "$T/bin/ps"',
            'printf \'#!/bin/bash\\nshift\\nexec "$@"\\n\' > "$T/bin/caffeinate"',
            'printf \'#!/bin/bash\\necho "$*" >> "$T/make.txt"\\necho corrida falsa\\nexit 3\\n\' > "$T/bin/make"',
            'printf \'#!/bin/bash\\nkill -TERM "$PPID"\\n\' > "$T/bin/sleep"   # el watch no acaba solo con una corrida viva',
            'chmod +x "$T"/bin/*; PATH=$T/bin:$PATH',
            "MAKE_VIVO='  900 /Library/Developer/CommandLineTools/usr/bin/make emecas+++ PROFILE=production'",
            "LANZADOR='  777 bash scripts/emecas/emecas_run.sh emecas+++ production'",
            'total=0; bien=0',
            'caso() { total=$((total + 1)); if [ "$2" = 0 ]; then bien=$((bien + 1)); echo "PASA  $1"; else echo "FALLA $1"; printf \'%s\\n\' "$out" '
            "| sed 's/^/      /'; fi; }",
            'prepara() {  # LINEAS_PS [RC]: una corrida anterior con el lanzador 777',
            '  rm -rf "$D" "$T/make.txt"; mkdir -p "$D"; printf \'%s\\n\' "$1" > "$T/ps.txt"',
            '  echo 777 > "$D/emecas_actual.pid"; echo 1 > "$D/emecas_actual.start"; echo "la de antes" > "$D/emecas_vieja.log"',
            '  ln -sfn emecas_vieja.log "$D/emecas_actual.log"; [ -z "${2:-}" ] || echo "$2" > "$D/emecas_actual.rc"',
            '}',
            'corre() { out=$(cd "$T/repo" && bash "$A/emecas_run.sh" emecas+++ production 2>&1); rc=$?; }',
            'mira() { out=$(cd "$T/repo" && bash "$A/emecas_watch.sh" 1 2>&1); }',
            'rechaza() { [ "$rc" = 1 ] && [ ! -e "$T/make.txt" ] && [ "$(cat "$D/emecas_actual.pid")" = 777 ] \\',
            '  && [ "$(readlink "$D/emecas_actual.log")" = emecas_vieja.log ] && [[ "$out" == *"$1"* ]]; }',
            'lanza() { [ "$rc" = 3 ] && grep -q \'^emecas+++ PROFILE=production$\' "$T/make.txt" && [ "$(cat "$D/emecas_actual.rc")" = 3 ]; }',
            '',
            'prepara "$LANZADOR"$\'\\n\'"$MAKE_VIVO"; corre; rechaza "ya hay una corrida viva (pid 777)"; caso "lanzador y make vivos: no lanza" $?',
            'prepara "$MAKE_VIVO"; corre; rechaza "make emecas vivo (pid 900) sin su lanzador"; caso "lanzador muerto y make vivo (16-dic): no '
            'lanza" $?',
            'prepara "$MAKE_VIVO" 2; corre; rechaza "make emecas vivo (pid 900)"; caso "make vivo aunque haya rc de otra: no lanza" $?',
            'prepara "  901 make emecas"; corre; rechaza "(pid 901)"; caso "make emecas a secas: no lanza" $?',
            'prepara "  777 /usr/sbin/otra_cosa"; corre; lanza; caso "pid reutilizado por otro proceso: lanza" $?',
            'prepara "  902 make emecas-progreso"$\'\\n\'"  903 vim notas make emecas+++"$\'\\n\'"  904 make lab-e2e"; corre; lanza; caso "otros '
            'objetivos y otros procesos: lanza" $?',
            'prepara "    1 /sbin/launchd" 0; corre; lanza; caso "nada vivo: lanza" $?',
            '',
            'prepara "$MAKE_VIVO"; mira; [[ "$out" == *"VIVA SIN LANZADOR (make pid 900)"* ]]; caso "watch: make vivo sin lanzador" $?',
            'prepara "$MAKE_VIVO" 2; mira; [[ "$out" == *"rc=2"* && "$out" == *"hay otro make emecas vivo (pid 900)"* ]]; caso "watch: terminada, '
            'con otra viva" $?',
            'prepara "    1 /sbin/launchd" 0; mira; [[ "$out" == *"VERDE"* && "$out" != *OJO* ]]; caso "watch: verde" $?',
            'prepara "    1 /sbin/launchd"; mira; [[ "$out" == *"MUERTA sin rc"* ]]; caso "watch: muerta" $?',
            'prepara "$LANZADOR"$\'\\n\'"$MAKE_VIVO"; mira; [[ "$out" == *"VIVA (pid 777)"* ]]; caso "watch: viva" $?',
            'echo "test_emecas_run: $bien/$total casos"',
            '[ "$bien" -eq "$total" ]',
            '']}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d358_emecas_doble.py")
    escribir = []
    for x in FICHEROS:
        if x["antes"] is None:
            if os.path.exists(x["f"]):
                sys.exit("PARADA: %s ya existe (nada escrito)" % x["f"])
            n = "\n".join(x["nuevo"]).encode("utf-8")
            if hashlib.sha256(n).hexdigest() != x["despues"]:
                sys.exit("PARADA: %s no llega al sha256 esperado (nada escrito)" % x["f"])
            escribir.append((x["f"], n, x["despues"]))
            continue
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
        with open(f, "r+b" if os.path.exists(f) else "xb") as g:
            g.write(n)
            g.truncate()
        print(d, "", f)
    print("OK: %d ficheros" % len(escribir))


main()
