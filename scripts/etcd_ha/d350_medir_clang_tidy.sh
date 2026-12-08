#!/usr/bin/env bash
# scripts/etcd_ha/d350_medir_clang_tidy.sh — [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: medir qué da clang-tidy y cuánto
# cuesta sobre UN componente, con los checks por defecto de clang-tidy (clang-diagnostic-*, clang-analyzer-*). Se ejecuta
# EN el defender. Copia los ficheros trackeados del repo y los generados del build (cabeceras, fuentes y
# compile_commands.json) al disco de la VM (sobre /vagrant, vboxsf), reescribe las rutas de compile_commands.json hacia
# la copia y pasa clang-tidy por cada unidad de compilación, J a la vez. Solo mide: no cambia el repo ni el build.
# --extra-arg=-Wno-error: los flags de production llevan -Werror (Makefile); sin esto, un aviso de clang en el
# compilado cortaría la unidad y contaría como error.
# Uso: bash d350_medir_clang_tidy.sh COMPONENTE   (p. ej. ml-detector)
# Variables: RAIZ (/vagrant), BUILD (build-production), COPIA (/tmp/argus-ctidy-copia), SALIDA (/tmp/d350_ctidy_COMPONENTE),
#            J (nproc), CT (clang-tidy), CHECKS (vacío: los de por defecto; p. ej. -*,bugprone-*), GENERADOS (0: fuera
#            los ficheros dentro del build, como proto/network_security.pb.cc, más de 612 s sin terminar, medido
#            DAY350; 1: dentro).
set -u
LC_ALL=C; export LC_ALL
C=${1:?uso: $0 COMPONENTE}
RAIZ=${RAIZ:-/vagrant}; BUILD=${BUILD:-build-production}; COPIA=${COPIA:-/tmp/argus-ctidy-copia}
SALIDA=${SALIDA:-/tmp/d350_ctidy_$C}; J=${J:-$(nproc)}; CT=${CT:-clang-tidy}; CHECKS=${CHECKS:-}; GENERADOS=${GENERADOS:-0}
fallo() { echo "[MEDIR-CT] FALLA: $*"; exit 1; }
[ -f "$RAIZ/$C/$BUILD/compile_commands.json" ] || fallo "no existe $RAIZ/$C/$BUILD/compile_commands.json"
command -v "$CT" >/dev/null || fallo "$CT no está (make audit-clang-tidy-instalar)"
rm -rf "$COPIA" "$SALIDA"; mkdir -p "$COPIA" "$SALIDA/tu" || fallo "mkdir"
t0=$(date +%s)
(cd "$RAIZ" && git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C "$COPIA") || fallo "copia del repo"
(cd "$RAIZ" && find "$C/$BUILD" -type f \( -name '*.h' -o -name '*.hpp' -o -name '*.hh' -o -name '*.inc' -o -name '*.c' \
   -o -name '*.cc' -o -name '*.cpp' -o -name compile_commands.json \) -print0 | tar --null -T - -cf - | tar -xf - -C "$COPIA") \
   || fallo "copia del build"
BD=$COPIA/$C/$BUILD
sed -i "s#$RAIZ/#$COPIA/#g" "$BD/compile_commands.json" || fallo "sed"
python3 -c 'import json,sys; [print(e["file"]) for e in json.load(open(sys.argv[1]))]' "$BD/compile_commands.json" \
  | sort -u > "$SALIDA/tus_todas.txt" || fallo "leer compile_commands.json"
if [ "$GENERADOS" = 1 ]; then cp "$SALIDA/tus_todas.txt" "$SALIDA/tus.txt"; else grep -v "^$BD/" "$SALIDA/tus_todas.txt" > "$SALIDA/tus.txt"; fi
# cada entrada lleva su "directory" (los tests, en subdirectorios del build); clang-tidy hace chdir a él y aborta si no
# existe (medido DAY350: «Cannot chdir into .../build-production/tests»). La copia solo trae ficheros: se crean todos.
python3 -c 'import json,sys; [print(e["directory"]) for e in json.load(open(sys.argv[1]))]' "$BD/compile_commands.json" \
  | sort -u > "$SALIDA/dirs.txt" || fallo "leer los directory"
xargs -a "$SALIDA/dirs.txt" -d '\n' mkdir -p || fallo "mkdir de los directory"
ENTRADAS=$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$BD/compile_commands.json")
t1=$(date +%s)
echo "[MEDIR-CT] $C: $(wc -l < "$SALIDA/tus.txt") ficheros distintos ($(grep -c "^$BD/" "$SALIDA/tus_todas.txt") generados en el build; GENERADOS=$GENERADOS) en $ENTRADAS entradas de compile_commands.json, $(wc -l < "$SALIDA/dirs.txt") directory; copia en $((t1 - t0)) s; $("$CT" --version | grep -m1 -i version | sed 's/^ *//'); J=$J; checks: ${CHECKS:-los de por defecto}"
export CT BD SALIDA CHECKS
uno() {
  local f=$1 n a b rc
  n=$(printf '%s' "$f" | tr '/' '_')
  a=$(date +%s%N)
  "$CT" -p "$BD" --quiet --extra-arg=-Wno-error ${CHECKS:+"-checks=$CHECKS"} "-header-filter=^$COPIA/" "$f" > "$SALIDA/tu/$n.txt" 2>&1; rc=$?
  b=$(date +%s%N)
  echo "$rc $(( (b - a) / 1000000 )) $f" >> "$SALIDA/rc.txt"
}
export -f uno; export COPIA
xargs -a "$SALIDA/tus.txt" -P "$J" -I{} bash -c 'uno "$1"' _ {}
t2=$(date +%s)
cat "$SALIDA"/tu/*.txt > "$SALIDA/todo.txt"
# diagnósticos "fichero:línea:col: warning|error: … [check]", sin repetir los de una cabecera vista en varias unidades
grep -E '^/[^ ]+:[0-9]+:[0-9]+: (warning|error): .*\[[A-Za-z0-9.,_-]+\]$' "$SALIDA/todo.txt" \
  | sed "s#^$COPIA/##" | sort -u > "$SALIDA/diag.txt"
{
  echo "== $C: $(wc -l < "$SALIDA/tus.txt") ficheros ($ENTRADAS entradas), clang-tidy en $((t2 - t1)) s de reloj (J=$J); copia $((t1 - t0)) s"
  echo "== salida de clang-tidy por unidad (rc: cuántas)"; awk '{print $1}' "$SALIDA/rc.txt" | sort | uniq -c
  echo "== diagnósticos distintos: $(wc -l < "$SALIDA/diag.txt") (warning: $(grep -c ': warning: ' "$SALIDA/diag.txt"), error: $(grep -c ': error: ' "$SALIDA/diag.txt"))"
  echo "== por check"; sed 's/.*\[\([^]]*\)\]$/\1/' "$SALIDA/diag.txt" | sort | uniq -c | sort -rn
  echo "== por directorio (dos niveles)"; awk -F/ '{print $1 "/" $2}' "$SALIDA/diag.txt" | sort | uniq -c | sort -rn | sed -n '1,15p'
  echo "== sin ubicación (flags del compilador y similares), contadas una vez por texto"; grep -E '^(warning|error): ' "$SALIDA/todo.txt" | sort | uniq -c | sort -rn | sed -n '1,10p'
  echo "== errores (primeros 10)"; grep ': error: ' "$SALIDA/diag.txt" | sed -n '1,10p'
  echo "== unidades más lentas (ms)"; sort -k2,2nr "$SALIDA/rc.txt" | sed -n '1,5p' | sed "s#$COPIA/##"
} > "$SALIDA/resumen.txt"
cat "$SALIDA/resumen.txt"
echo "[MEDIR-CT] fin; detalle en $SALIDA (diag.txt, rc.txt, tu/)"
