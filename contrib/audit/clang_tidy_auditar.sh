#!/usr/bin/env bash
# contrib/audit/clang_tidy_auditar.sh — [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: clang-tidy sobre los componentes de
# contrib/audit/clang-tidy-componentes, con los checks del .clang-tidy de la raíz (el analyzer hace fallar; el resto se
# cuenta y se lista). Se ejecuta EN el defender (make audit-clang-tidy), después de make pipeline-build. Como cppcheck y
# semgrep, sobre una copia en el disco de la VM (sobre /vagrant, vboxsf): los ficheros trackeados (un fichero nuevo sin
# git add no entra) y, de cada build, sus cabeceras, fuentes generadas y compile_commands.json, con las rutas
# reescritas hacia la copia y sus "directory" creados (clang-tidy hace chdir a cada uno; medido DAY350). Fuera: lo
# generado (las unidades dentro de un build y protobuf/: network_security.pb.cc, más de 300 s, medido DAY350) y sus
# avisos. --extra-arg=-Wno-error: los flags de production llevan -Werror. Sale con 1 si el analyzer avisa, si una unidad
# falla sin diagnóstico (un cuelgue o un error de compilación) o si falta algo. Las funciones ct_* no tocan el sistema
# (las prueba contrib/audit/test_clang_tidy_auditar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
log() { echo "[CLANG-TIDY-AUDIT] $*"; }
fallo() { echo "[CLANG-TIDY-AUDIT] ❌ $*"; exit 1; }

# ct_componentes FICHERO -> "componente:build" por línea; rc 1 (motivo en stderr) si no hay ninguno, si uno está mal
# formado (rutas relativas, sin ".." ni "/" inicial) o repetido
ct_componentes() {
  [ -r "$1" ] || { echo "[CLANG-TIDY-AUDIT] no leo $1" >&2; return 1; }
  awk '
    /^[[:space:]]*(#|$)/ { next }
    {
      n++
      if (NF != 1 || $1 !~ /^[a-z0-9][a-z0-9._-]*(\/[a-z0-9._-]+)*:[a-z0-9._-]+$/ || $1 ~ /(^|\/|:)\.\.(\/|:|$)/) {
        print "[CLANG-TIDY-AUDIT] línea " NR " mal formada: " $0 > "/dev/stderr"; mal = 1; next
      }
      if ($1 in visto) { print "[CLANG-TIDY-AUDIT] repetido: " $1 > "/dev/stderr"; mal = 1 }
      visto[$1] = 1; l[n] = $1
    }
    END {
      if (n == 0) { print "[CLANG-TIDY-AUDIT] sin componentes" > "/dev/stderr"; mal = 1 }
      if (mal) exit 1
      for (i = 1; i <= n; i++) print l[i]
    }' "$1"
}

# ct_filtrar PREFIJO < salida de clang-tidy -> los diagnósticos "fichero:línea:col: warning|error: … [checks]", con la
# ruta relativa a la copia y sin "x/../", sin los de un directorio de build ni protobuf/ (generados), sin repetir
ct_filtrar() {
  local p=$1
  grep -E '^/[^ ]+:[0-9]+:[0-9]+: (warning|error): .*\[[A-Za-z0-9.,_-]+\]$' \
    | awk -v p="$p/" 'index($0, p) == 1 { print substr($0, length(p) + 1) }' \
    | awk '{ while (sub(/[^\/:]+\/\.\.\//, "")) {} print }' \
    | grep -v -E '^([^:]*/)?build[^/:]*/|^protobuf/' \
    | sort -u
}

# ct_veredicto < diagnósticos filtrados -> resumen por check; rc 1 si alguno es del analyzer
ct_veredicto() {
  local todo n_an
  todo=$(cat)
  n_an=$(printf '%s\n' "$todo" | grep -c -E '\[([^]]*,)?clang-analyzer-' || true)
  echo "== diagnósticos: $(printf '%s\n' "$todo" | grep -c . || true); del analyzer: $n_an"
  printf '%s\n' "$todo" | grep . | sed 's/.*\[\([^],]*\)[^]]*\]$/\1/' | sort | uniq -c | sort -rn
  if [ "$n_an" -gt 0 ]; then
    echo "== del analyzer (hacen fallar)"; printf '%s\n' "$todo" | grep -E '\[([^]]*,)?clang-analyzer-'
    return 1
  fi
  return 0
}

# ct_sin_diagnostico < "rc fichero_de_salida" por línea -> los que acabaron con rc != 0 sin ningún ": error: " en su
# salida (un cuelgue o un error de compilación, no un aviso convertido en error); rc 1 si hay alguno
ct_sin_diagnostico() {
  local rc f mal=0
  while read -r rc f; do
    [ "$rc" = 0 ] && continue
    grep -q ': error: ' "$f" 2>/dev/null && continue
    echo "rc $rc sin diagnóstico: $f"; mal=1
  done
  return "$mal"
}

main() {
  local raiz=${RAIZ:-/vagrant} copia=${COPIA:-/tmp/argus-clang-tidy-copia} sal=${SALIDA:-/tmp/argus-clang-tidy}
  local j=${J:-$(nproc)} ct=${CT:-clang-tidy} lista p c b bd n t0 t1
  command -v "$ct" >/dev/null || fallo "$ct no está: make audit-clang-tidy-instalar"
  lista=$(ct_componentes "$raiz/contrib/audit/clang-tidy-componentes") || fallo "contrib/audit/clang-tidy-componentes mal formado"
  for p in $lista; do
    c=${p%%:*}; b=${p#*:}
    [ -f "$raiz/$c/$b/compile_commands.json" ] || fallo "falta $c/$b/compile_commands.json: make pipeline-build antes"
  done
  t0=$(date +%s)
  rm -rf "$copia" "$sal"; mkdir -p "$copia" "$sal" || fallo "mkdir $copia $sal"
  (cd "$raiz" && git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C "$copia") || fallo "copia del repo"
  [ -f "$copia/.clang-tidy" ] || fallo "no hay .clang-tidy en la raíz de la copia (¿sin git add?)"
  log "$("$ct" --version | grep -m1 -i version | sed 's/^ *//'); J=$j; copia en $(( $(date +%s) - t0 )) s"
  export ct copia sal
  for p in $lista; do
    c=${p%%:*}; b=${p#*:}; n=$(printf '%s' "$c" | tr '/' '_'); bd=$copia/$c/$b
    (cd "$raiz" && find "$c/$b" -type f \( -name '*.h' -o -name '*.hpp' -o -name '*.hh' -o -name '*.inc' -o -name '*.c' \
       -o -name '*.cc' -o -name '*.cpp' -o -name compile_commands.json \) -print0 | tar --null -T - -cf - | tar -xf - -C "$copia") \
       || fallo "copia del build de $c"
    sed -i "s#$raiz/#$copia/#g" "$bd/compile_commands.json" || fallo "sed $c"
    python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); [print(e["directory"]) for e in d]' "$bd/compile_commands.json" \
      | sort -u | xargs -r -d '\n' mkdir -p || fallo "directory de $c"
    python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); [print(e["file"]) for e in d]' "$bd/compile_commands.json" \
      | sort -u | grep -v -e "^$bd/" -e "^$copia/protobuf/" > "$sal/$n.unidades" || true
    mkdir -p "$sal/$n"
    t1=$(date +%s)
    BD=$bd N=$n xargs -a "$sal/$n.unidades" -P "$j" -I{} bash -c '
      o="$sal/$N/$(printf "%s" "$1" | tr "/" "_").txt"
      "$ct" -p "$BD" --quiet --extra-arg=-Wno-error "-header-filter=^$copia/" "$1" > "$o" 2>&1
      echo "$? $o" >> "$sal/$N.rc"' _ {}
    log "$c: $(wc -l < "$sal/$n.unidades") unidades en $(( $(date +%s) - t1 )) s"
  done
  cat "$sal"/*/*.txt 2>/dev/null | ct_filtrar "$copia" > "$sal/diagnosticos.txt"
  local mal=0
  cat "$sal"/*.rc 2>/dev/null | ct_sin_diagnostico > "$sal/sin_diagnostico.txt" || { mal=1; echo "== unidades fallidas sin diagnóstico"; cat "$sal/sin_diagnostico.txt"; }
  ct_veredicto < "$sal/diagnosticos.txt" || mal=1
  log "detalle en $sal (diagnosticos.txt; por componente, una salida por unidad); total $(( $(date +%s) - t0 )) s"
  rm -rf "$copia"
  [ "$mal" = 0 ] || fallo "clang-tidy: hallazgos del analyzer o unidades fallidas"
  log "✅ sin avisos del analyzer"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; exit $?; fi
