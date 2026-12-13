#!/usr/bin/env bash
# scripts/testing/test_dual_compilation_receta.sh — [DUAL-COMP-D355] tests de la receta de make test-dual-compilation
# (DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001). Mac, sin VMs ni red; bash 3.2. La receta se saca del Makefile tal cual y
# se corre con vagrant, cmake, make, vault y nproc de juguete en un PATH propio: el vagrant falso cambia /vagrant por un
# directorio temporal y lanza la orden con bash -c (Vagrant la lanza con bash -l). Comprueba:
#  (1) con todo bien, el target sale con 0 y hace 4 llamadas, las 4 a «ssh defender -c»;
#  (2) un make roto en cualquiera de los 4 pasos hace fallar el target, que para en ese paso;
#  (3) si build-enterprise no existe, el paso 2 lo crea y el target sale con 0;
#  (4) build-enterprise fuera del índice e ignorado por .gitignore (también su compile_commands.json).
# Cada comprobación se prueba también contra una receta (o un .gitignore) rota a propósito: tiene que fallar ahí.
set -u
LC_ALL=C; export LC_ALL
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
total=0
acepta() { local n=$1; shift; if "$@"; then echo "✅ $n"; else echo "❌ $n"; total=$((total + 1)); fi; }
rechaza() { local n=$1; shift; if "$@"; then echo "❌ $n (lo dio por bueno)"; total=$((total + 1)); else echo "✅ $n"; fi; }

# --- la receta, del Makefile: de «test-dual-compilation:» a la primera línea vacía ---------------------------------------
awk '/^test-dual-compilation:/{d=1} d&&/^$/{exit} d' "$raiz/Makefile" > "$T/receta.mk"
sed 's/set -o pipefail && //' "$T/receta.mk" > "$T/sin_pipefail.mk"
sed 's|mkdir -p /vagrant/plugin-loader/build-enterprise && ||' "$T/receta.mk" > "$T/sin_mkdir.mk"
sed 's/vagrant ssh defender -c/vagrant ssh -c/' "$T/receta.mk" > "$T/sin_nombre.mk"
acepta "la receta sale del Makefile con sus 4 llamadas a vagrant" test "$(grep -c 'vagrant ssh' "$T/receta.mk")" = 4
acepta "receta rota a propósito (sin pipefail): distinta de la buena" test -n "$(cmp -s "$T/receta.mk" "$T/sin_pipefail.mk" || echo distinta)"
acepta "receta rota a propósito (sin mkdir -p): distinta de la buena" test -n "$(cmp -s "$T/receta.mk" "$T/sin_mkdir.mk" || echo distinta)"
acepta "receta rota a propósito (sin nombre de VM): distinta de la buena" test -n "$(cmp -s "$T/receta.mk" "$T/sin_nombre.mk" || echo distinta)"

MAKE_REAL=$(command -v make)  # antes de poner el make de juguete en el PATH
# --- herramientas de juguete -----------------------------------------------------------------------------------------
mkdir -p "$T/bin"
cat > "$T/bin/vagrant" <<'FALSO'
#!/usr/bin/env bash
# vagrant ssh <vm> -c <orden> | vagrant ssh -c <orden>: apunta los argumentos previos a la orden y la corre aquí
args=""; while [ $# -gt 0 ] && [ "$1" != "-c" ]; do args="$args $1"; shift; done
echo "${args# }" >> "$FALSO_LOG"
orden=$2
exec bash -c "${orden//\/vagrant/$FALSO_RAIZ}"
FALSO
cat > "$T/bin/cmake" <<'FALSO'
#!/usr/bin/env bash
echo "$*" > .cmake_args
FALSO
cat > "$T/bin/make" <<'FALSO'
#!/usr/bin/env bash
# clave: el directorio relativo a la raíz falsa y la opción de Vault que dejó cmake
v=OFF; grep -q 'ARGUS_VAULT_ENABLED=ON' .cmake_args 2>/dev/null && v=ON
clave="${PWD#$FALSO_RAIZ/}:$v"
echo "$clave" >> "$FALSO_MAKES"
if [ "$clave" = "${FALSO_FALLA_EN:-}" ]; then echo "make: *** [all] Error 2 ($clave)"; echo "fallo de juguete"; exit 2; fi
echo "[100%] Built target de juguete ($clave)"; echo "fin"
FALSO
printf '#!/bin/sh\necho 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef\n' > "$T/bin/vault"
printf '#!/bin/sh\necho 2\n' > "$T/bin/nproc"
chmod +x "$T/bin/"*

# corre <receta> <make que falla o vacío> <crear build-enterprise: si|no> -> rc; llamadas en $T/log, makes en $T/makes
corre() {
  rm -rf "$T/raiz"; mkdir -p "$T/raiz/plugin-loader/build" "$T/raiz/common/build"
  [ "$3" = si ] && mkdir -p "$T/raiz/plugin-loader/build-enterprise"
  : > "$T/log"; : > "$T/makes"
  (cd "$T" && PATH="$T/bin:$PATH" FALSO_RAIZ="$T/raiz" FALSO_LOG="$T/log" FALSO_MAKES="$T/makes" FALSO_FALLA_EN="$2" \
    "$MAKE_REAL" --no-print-directory -f "$1" test-dual-compilation) > "$T/salida" 2>&1
}
llamadas() { [ "$(wc -l < "$T/log" | tr -d ' ')" = "$1" ]; }
a_defender() { [ "$(grep -c -x 'ssh defender' "$T/log")" = 4 ] && llamadas 4; }

# --- (1) todo bien ---------------------------------------------------------------------------------------------------
bien() { corre "$1" "" si && llamadas 4; }
acepta "(1) todo bien: rc 0 y 4 llamadas" bien "$T/receta.mk"
corre "$T/receta.mk" "" si; acepta "(1) las 4 llamadas, a «ssh defender -c»" a_defender
corre "$T/sin_nombre.mk" "" si; rechaza "(1) receta rota (sin nombre de VM): se ve" a_defender
acepta "(1) los 4 makes, en su sitio y con su Vault" test "$(tr '\n' ' ' < "$T/makes")" = \
  "plugin-loader/build:OFF plugin-loader/build-enterprise:ON common/build:OFF common/build:ON "

# --- (2) un make roto en el paso k: rc distinto de 0 y k llamadas ------------------------------------------------------
para_en() {  # <receta> <clave> <k>
  corre "$1" "$2" si; local rc=$?
  [ "$rc" -ne 0 ] && llamadas "$3"
}
k=0
for clave in plugin-loader/build:OFF plugin-loader/build-enterprise:ON common/build:OFF common/build:ON; do
  k=$((k + 1))
  acepta "(2) make roto en el paso $k ($clave): el target falla y para ahí" para_en "$T/receta.mk" "$clave" "$k"
  rechaza "(2) receta rota (sin pipefail), make roto en el paso $k: se ve" para_en "$T/sin_pipefail.mk" "$clave" "$k"
done

# --- (3) sin build-enterprise ----------------------------------------------------------------------------------------
lo_crea() { corre "$1" "" no && [ -d "$T/raiz/plugin-loader/build-enterprise" ] && llamadas 4; }
acepta "(3) sin build-enterprise: el paso 2 lo crea y el target sale con 0" lo_crea "$T/receta.mk"
rechaza "(3) receta rota (sin mkdir -p): se ve" lo_crea "$T/sin_mkdir.mk"

# --- (4) índice y .gitignore -----------------------------------------------------------------------------------------
fuera_del_indice() { [ -z "$(git -C "$raiz" ls-files plugin-loader/build-enterprise)" ]; }
ignorado() {  # <.gitignore>: en un repo de juguete, el directorio y su compile_commands.json, ignorados
  rm -rf "$T/gi"; mkdir -p "$T/gi"; git -C "$T/gi" init -q; cp "$1" "$T/gi/.gitignore"
  git -C "$T/gi" check-ignore -q plugin-loader/build-enterprise/compile_commands.json &&
    git -C "$T/gi" check-ignore -q plugin-loader/build-enterprise/libplugin_loader.so.1.0.0
}
grep -v -x -F 'plugin-loader/build-enterprise/' "$raiz/.gitignore" > "$T/gitignore_roto"
acepta "(4) build-enterprise, fuera del índice" fuera_del_indice
acepta "(4) build-enterprise y su compile_commands.json, ignorados" ignorado "$raiz/.gitignore"
rechaza "(4) .gitignore roto (sin la línea): se ve" ignorado "$T/gitignore_roto"

echo ""
if [ "$total" -eq 0 ]; then echo "test-dual-compilation-receta: PASA"; else echo "test-dual-compilation-receta: FALLA ($total)"; exit 1; fi
