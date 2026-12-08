#!/usr/bin/env bash
# scripts/etcd_ha/d350_medir_todos.sh — [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: pasa d350_medir_clang_tidy.sh, de uno
# en uno (comparten la copia en /tmp), por cada COMPONENTE:BUILD de la lista, con los checks por defecto (def) y con
# -*,bugprone-* (bug). Después junta los diag.txt de cada tanda sin repetir (una cabecera de common/ vista desde
# varios componentes cuenta una vez) y quita los que caen en un directorio de build (generados: .pb.h). Se ejecuta EN
# el defender. Uso: bash d350_medir_todos.sh [COMPONENTE:BUILD ...]   (sin argumentos, la lista de abajo)
set -u
LC_ALL=C; export LC_ALL
AQUI=$(dirname "$0"); MEDIR=$AQUI/d350_medir_clang_tidy.sh; BASE=${BASE:-/tmp/d350_ct}
LISTA=${*:-crypto-transport:build libs/seed-client:build etcd-client:build plugin-loader:build plugins/test-message:build common:build etcd-server:build-production ml-detector:build-production sniffer:build-production firewall-acl-agent:build-production tools/build-argus-network-isolate:. tools:build-production}
[ -r "$MEDIR" ] || { echo "[MEDIR-TODOS] FALLA: no leo $MEDIR"; exit 1; }
t0=$(date +%s)
for p in $LISTA; do
  c=${p%%:*}; b=${p#*:}; n=$(printf '%s' "$c" | tr '/' '_')
  for t in def bug; do
    if [ "$t" = bug ]; then ch='-*,bugprone-*'; else ch=''; fi
    echo "[MEDIR-TODOS] $c ($b) checks=$t"
    BUILD=$b CHECKS=$ch SALIDA=$BASE/$t/$n bash "$MEDIR" "$c" > "$BASE.$t.$n.log" 2>&1
    echo "[MEDIR-TODOS] $c $t: salida $?; $(grep -m1 '^== .*reloj' "$BASE.$t.$n.log")"
  done
done
for t in def bug; do
  cat "$BASE/$t"/*/diag.txt 2>/dev/null | sort -u > "$BASE.$t.diag_todo.txt"
  grep -v -E '^[^:]*/build[^/:]*/' "$BASE.$t.diag_todo.txt" > "$BASE.$t.diag_nuestros.txt"
  echo "== $t: $(wc -l < "$BASE.$t.diag_todo.txt") distintos; fuera de los build: $(wc -l < "$BASE.$t.diag_nuestros.txt")"
  echo "== $t por check (fuera de los build)"; sed 's/.*\[\([^]]*\)\]$/\1/' "$BASE.$t.diag_nuestros.txt" | sort | uniq -c | sort -rn
  echo "== $t por componente (fuera de los build)"; cut -d/ -f1 "$BASE.$t.diag_nuestros.txt" | sort | uniq -c | sort -rn
  echo "== $t rc distinto de 0"; cat "$BASE/$t"/*/rc.txt | awk '$1 != 0' | sed 's#/tmp/argus-ctidy-copia/##'
done
echo "[MEDIR-TODOS] fin en $(( $(date +%s) - t0 )) s"
