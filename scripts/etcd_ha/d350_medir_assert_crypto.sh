#!/usr/bin/env bash
# scripts/etcd_ha/d350_medir_assert_crypto.sh — [ASSERT-CRYPTO-D350] medir, sin tocar el repo ni el build, si los assert()
# de los tests de crypto-transport están vivos (regla DAY144: -UNDEBUG en todo test) y qué pasa si se reactivan.
# Se ejecuta EN el defender. Por cada test: (1) CXX_DEFINES/CXX_FLAGS de su flags.make (¿-DNDEBUG? ¿-UNDEBUG?);
# (2) cuántos textos de sus assert() hay en el binario actual (un assert vivo guarda su expresión como cadena);
# (3) lo recompila en $OUT con los mismos flags más -UNDEBUG y el mismo enlace (link.txt), cuenta otra vez y lo
# ejecuta. Uso: bash d350_medir_assert_crypto.sh   Variables: BUILD (/vagrant/crypto-transport/build),
# SRC (/vagrant/crypto-transport/tests), OUT (/tmp/d350_undebug), TESTS (test_crypto test_compression test_integration).
set -u
LC_ALL=C; export LC_ALL
BUILD=${BUILD:-/vagrant/crypto-transport/build}; SRC=${SRC:-/vagrant/crypto-transport/tests}; OUT=${OUT:-/tmp/d350_undebug}
TESTS=${TESTS:-test_crypto test_compression test_integration}
rm -rf "$OUT"; mkdir -p "$OUT" || exit 1
campo() { sed -n "s/^$1 = //p" "$2"; }
# textos de los assert del fuente, tal cual los guarda el preprocesador (sin espacios repetidos): se buscan los 5 primeros
textos() { perl -ne 'while (/(?<![\w])assert\((.*?)\);/g) { print "$1\n" }' "$1" | sed -n '1,5p'; }
nasserts() { perl -ne '$n++ while /(?<![\w])assert\(/g; END { print $n+0, "\n" }' "$1"; }
cuenta() { local bin=$1 src=$2 n=0 t; while IFS= read -r t; do strings -a "$bin" | grep -q -F -- "$t" && n=$((n + 1)); done < <(textos "$src"); echo "$n"; }
for t in $TESTS; do
  fm=$BUILD/tests/CMakeFiles/$t.dir/flags.make; lk=$BUILD/tests/CMakeFiles/$t.dir/link.txt; src=$SRC/$t.cpp
  echo "=== $t"
  [ -f "$fm" ] && [ -f "$lk" ] && [ -f "$src" ] && [ -x "$BUILD/tests/$t" ] || { echo "  FALTA: $fm, $lk, $src o $BUILD/tests/$t"; continue; }
  def=$(campo CXX_DEFINES "$fm"); fl=$(campo CXX_FLAGS "$fm"); inc=$(campo CXX_INCLUDES "$fm")
  echo "  flags: NDEBUG=$(printf '%s %s' "$def" "$fl" | grep -o -E -- '-[DU]NDEBUG' | tr '\n' ' ')(vacío: ninguno)"
  echo "  assert del fuente: $(nasserts "$src"); textos buscados (los 5 primeros): $(textos "$src" | wc -l)"
  echo "  binario actual: textos de assert encontrados $(cuenta "$BUILD/tests/$t" "$src")"
  cxx=$(awk '{print $1; exit}' "$lk")
  # shellcheck disable=SC2086
  if ! (cd "$BUILD/tests" && $cxx $def $inc $fl -UNDEBUG -c "$src" -o "$OUT/$t.o") > "$OUT/$t.compila.txt" 2>&1; then
    echo "  recompilar con -UNDEBUG: FALLA (ver $OUT/$t.compila.txt)"; continue
  fi
  enlace=$(sed -e "s#CMakeFiles/$t.dir/$t.cpp.o#$OUT/$t.o#" -e "s# -o $t # -o $OUT/$t #" "$lk")
  if ! (cd "$BUILD/tests" && bash -c "$enlace") > "$OUT/$t.enlaza.txt" 2>&1 || [ ! -x "$OUT/$t" ]; then
    echo "  enlazar: FALLA (ver $OUT/$t.enlaza.txt)"; continue
  fi
  echo "  binario con -UNDEBUG: textos de assert encontrados $(cuenta "$OUT/$t" "$src")"
  (cd "$BUILD/tests" && timeout 120 "$OUT/$t") > "$OUT/$t.salida.txt" 2>&1; rc=$?
  echo "  ejecución con -UNDEBUG: rc $rc; últimas líneas:"; tail -n 3 "$OUT/$t.salida.txt" | sed 's/^/    /'
done
echo "=== ctest actual de $BUILD"
(cd "$BUILD" && timeout 300 ctest 2>&1 | tail -n 12)
echo "[ASSERT-CRYPTO] fin"
