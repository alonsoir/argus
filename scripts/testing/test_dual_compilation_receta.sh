#!/usr/bin/env bash
# scripts/testing/test_dual_compilation_receta.sh — [DUAL-COMP-D355] tests de make test-dual-compilation, de
# scripts/testing/dual_compilation.sh y de clean-host-builds (DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001). Mac, sin VMs
# ni red; bash 3.2. La receta se saca del Makefile tal cual, con las definiciones de $(EN_DEFENDER) de
# contrib/audit/audit.mk, y se corre desde la raíz con vagrant, cmake, make y vault de juguete en un PATH propio:
# con_limite.pl (el de verdad) lanza el vagrant falso, que cambia /vagrant por una raíz de juguete y corre la orden con
# bash -c. Comprueba:
#  (1) con todo bien: salida 0, 4 llamadas a «ssh defender -c», cada paso con su fuente, sus opciones y su directorio
#      fuera del repo (y que ese directorio se vacía al empezar);
#  (2) un make roto en cualquier paso: el target falla y para ahí;
#  (3) un cmake roto: falla, para y enseña la salida de cmake;
#  (4) sin la clave del vendedor en el Vault de desarrollo, el paso 2 falla con su mensaje;
#  (5) la receta: 4 llamadas con $(EN_DEFENDER) (con_limite.pl + defender), sin vagrant suelto ni $(nproc);
#  (6) clean-host-builds borra plugin-loader/build-* (build-enterprise);
#  (7) build-enterprise fuera del índice e ignorado por .gitignore (también su compile_commands.json).
# Cada comprobación se prueba también contra una receta, un script, un Makefile o un .gitignore rotos a propósito.
set -u
LC_ALL=C; export LC_ALL
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
script=$raiz/scripts/testing/dual_compilation.sh
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
total=0
acepta() { local n=$1; shift; if "$@"; then echo "✅ $n"; else echo "❌ $n"; total=$((total + 1)); fi; }
rechaza() { local n=$1; shift; if "$@"; then echo "❌ $n (lo dio por bueno)"; total=$((total + 1)); else echo "✅ $n"; fi; }
distinto() { ! cmp -s "$1" "$2"; }

# --- la receta, del Makefile (de «test-dual-compilation:» a la primera línea vacía), con EN_DEFENDER de audit.mk ------
awk '/^test-dual-compilation:/{d=1} d&&/^$/{exit} d' "$raiz/Makefile" > "$T/receta"
grep -E '^(AUDIT_ALL_YML|AUDIT_LIMITE_LARGA_S|EN_DEFENDER) ' "$raiz/contrib/audit/audit.mk" > "$T/defs"
cat "$T/defs" "$T/receta" > "$T/receta.mk"
sed 's|@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh common-on"|@vagrant ssh -c "bash /vagrant/scripts/testing/dual_compilation.sh common-on"|' \
  "$T/receta.mk" > "$T/suelta.mk"
printf '\t@vagrant ssh defender -c "make -j$$(nproc)"\n' >> "$T/suelta.mk"
# scripts rotos a propósito
sed 's/^set -uo pipefail$/set -u/' "$script" > "$T/sin_pipefail.sh"
sed 's|^base=${ARGUS_DUAL_DIR:-/tmp/argus-dual-compilation}$|base=$raiz/build-dual|' "$script" > "$T/en_el_repo.sh"
sed 's|^rm -rf "$dir" \&\& mkdir -p "$dir"|mkdir -p "$dir"|' "$script" > "$T/sin_vaciar.sh"
sed -e '/no se pudo leer la clave del vendedor/{n;s/exit 1/true/;}' -e '/^    \[ -n "$hex" \]/d' "$script" > "$T/sin_clave.sh"
sed 's|  tail -20 "$dir/cmake.log"|  :|' "$script" > "$T/cmake_mudo.sh"
sed 's/opciones=(-DARGUS_VAULT_ENABLED=ON) ;;/opciones=(-DARGUS_VAULT_ENABLED=OFF) ;;/' "$script" > "$T/common_on_off.sh"
for f in suelta.mk; do acepta "receta rota a propósito ($f): distinta de la buena" distinto "$T/receta.mk" "$T/$f"; done
for f in sin_pipefail en_el_repo sin_vaciar sin_clave cmake_mudo common_on_off; do
  acepta "script roto a propósito ($f): distinto del bueno" distinto "$script" "$T/$f.sh"
done

# --- herramientas de juguete -----------------------------------------------------------------------------------------
MAKE_REAL=$(command -v make)  # antes de poner el make de juguete en el PATH
mkdir -p "$T/bin"
cat > "$T/bin/vagrant" <<'FALSO'
#!/usr/bin/env bash
# vagrant ssh [<vm>] -c <orden>: apunta lo de antes de -c y corre la orden con /vagrant cambiado por la raíz de juguete
args=""; while [ $# -gt 0 ] && [ "$1" != "-c" ]; do args="$args $1"; shift; done
echo "${args# }" >> "$FALSO_LOG"
orden=$2
export ARGUS_RAIZ="$FALSO_RAIZ" ARGUS_DUAL_DIR="$FALSO_DUAL"
exec bash -c "${orden//\/vagrant/$FALSO_RAIZ}"
FALSO
cat > "$T/bin/cmake" <<'FALSO'
#!/usr/bin/env bash
# cmake -S <fuente> -B <dir> <opciones...>: apunta la línea en <dir>/.cmake_args; falla si <dir> es FALSO_CMAKE_FALLA
s=""; b=""; args=("$@")
while [ $# -gt 0 ]; do case "$1" in -S) s=$2; shift;; -B) b=$2; shift;; esac; shift; done
echo "${args[*]}" > "$b/.cmake_args"
echo "-- Configuring $(basename "$b") (juguete)"
if [ "$(basename "$b")" = "${FALSO_CMAKE_FALLA:-}" ]; then echo "CMake Error: de juguete en $(basename "$b")"; exit 1; fi
FALSO
cat > "$T/bin/make" <<'FALSO'
#!/usr/bin/env bash
# make -C <dir> -jN: apunta «<paso> -jN»; falla si <paso> es FALSO_FALLA_EN
d=""; j=""
while [ $# -gt 0 ]; do case "$1" in -C) d=$2; shift;; -j*) j=$1;; esac; shift; done
paso=$(basename "$d")
echo "$paso $j" >> "$FALSO_MAKES"
if [ "$paso" = "${FALSO_FALLA_EN:-}" ]; then echo "make: *** [all] Error 2 ($paso)"; echo "fallo de juguete"; exit 2; fi
echo "[100%] Built target de juguete ($paso)"; echo "fin"
FALSO
cat > "$T/bin/vault" <<'FALSO'
#!/bin/sh
[ -n "${FALSO_VAULT_CAIDO:-}" ] && { echo "Error: connection refused" >&2; exit 2; }
echo 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
FALSO
printf '#!/bin/sh\necho 6\n' > "$T/bin/nproc"
chmod +x "$T/bin/"*

# corre <receta.mk> <script> [VAR=valor...] -> rc; llamadas en $T/log, makes en $T/makes, salida en $T/salida
corre() {
  local mk=$1 sc=$2; shift 2
  rm -rf "$T/raiz" "$T/dual"
  mkdir -p "$T/raiz/scripts/testing" "$T/raiz/plugin-loader" "$T/raiz/common" "$T/dual/common-on"
  echo viejo > "$T/dual/common-on/resto_de_otra_corrida"
  cp "$sc" "$T/raiz/scripts/testing/dual_compilation.sh"
  : > "$T/log"; : > "$T/makes"
  (cd "$raiz" && env PATH="$T/bin:$PATH" FALSO_RAIZ="$T/raiz" FALSO_DUAL="$T/dual" FALSO_LOG="$T/log" \
    FALSO_MAKES="$T/makes" "$@" "$MAKE_REAL" --no-print-directory -f "$mk" test-dual-compilation) > "$T/salida" 2>&1
}
llamadas() { [ "$(wc -l < "$T/log" | tr -d ' ')" = "$1" ]; }
cmake_de() { cat "$T/dual/$1/.cmake_args" 2>/dev/null; }

# --- (1) todo bien ---------------------------------------------------------------------------------------------------
bien() { corre "$1" "$2" && llamadas 4; }
acepta "(1) todo bien: salida 0 y 4 llamadas" bien "$T/receta.mk" "$script"
corre "$T/receta.mk" "$script"
acepta "(1) las 4 llamadas, a «ssh defender -c»" test "$(grep -c -x 'ssh defender' "$T/log")" = 4
acepta "(1) los 4 makes, en orden, con el nproc de la VM" test "$(tr '\n' ' ' < "$T/makes")" = \
  "plugin-loader-off -j6 plugin-loader-on -j6 common-off -j6 common-on -j6 "
opciones_bien() {
  [ "$(cmake_de plugin-loader-off)" = "-S $T/raiz/plugin-loader -B $T/dual/plugin-loader-off -DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=OFF" ] &&
  [ "$(cmake_de plugin-loader-on)" = "-S $T/raiz/plugin-loader -B $T/dual/plugin-loader-on -DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=ON -DARGUS_ENTERPRISE_PUBKEY_HEX=0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef" ] &&
  [ "$(cmake_de common-off)" = "-S $T/raiz/common -B $T/dual/common-off -DARGUS_VAULT_ENABLED=OFF" ] &&
  [ "$(cmake_de common-on)" = "-S $T/raiz/common -B $T/dual/common-on -DARGUS_VAULT_ENABLED=ON" ]
}
acepta "(1) cada cmake con su fuente, su directorio y sus opciones (la clave, del Vault)" opciones_bien
corre "$T/receta.mk" "$T/common_on_off.sh"; rechaza "(1) script roto (common-on con OFF): se ve" opciones_bien
arbol_limpio() {  # en la raíz de juguete, solo lo que puso corre(): el script y las dos fuentes vacías
  corre "$T/receta.mk" "$1" && [ -z "$(find "$T/raiz" -mindepth 1 ! -path "$T/raiz/scripts" ! -path "$T/raiz/scripts/testing" \
    ! -path "$T/raiz/scripts/testing/dual_compilation.sh" ! -path "$T/raiz/plugin-loader" ! -path "$T/raiz/common")" ]
}
acepta "(1) nada nuevo en el árbol del repo: todo en el directorio de la VM" arbol_limpio "$script"
rechaza "(1) script roto (compila dentro del repo): se ve" arbol_limpio "$T/en_el_repo.sh"
vaciado() { corre "$T/receta.mk" "$1" && [ ! -e "$T/dual/common-on/resto_de_otra_corrida" ]; }
acepta "(1) cada paso vacía su directorio al empezar" vaciado "$script"
rechaza "(1) script roto (sin vaciar): se ve" vaciado "$T/sin_vaciar.sh"

# --- (2) un make roto en el paso k: el target falla y hace k llamadas --------------------------------------------------
para_en() { corre "$1" "$2" "$3=$4" && return 1; llamadas "$5"; }
k=0
for paso in plugin-loader-off plugin-loader-on common-off common-on; do
  k=$((k + 1))
  acepta "(2) make roto en el paso $k ($paso): el target falla y para ahí" para_en "$T/receta.mk" "$script" FALSO_FALLA_EN "$paso" "$k"
  rechaza "(2) script roto (sin pipefail), make roto en el paso $k: se ve" para_en "$T/receta.mk" "$T/sin_pipefail.sh" FALSO_FALLA_EN "$paso" "$k"
done

# --- (3) un cmake roto: falla, para y enseña su salida ---------------------------------------------------------------
cmake_roto() { para_en "$1" "$2" FALSO_CMAKE_FALLA common-off 3 && grep -q 'FALLA: cmake de common-off' "$T/salida" &&
  grep -q 'CMake Error: de juguete en common-off' "$T/salida"; }
acepta "(3) cmake roto en el paso 3: falla, para y enseña la salida de cmake" cmake_roto "$T/receta.mk" "$script"
rechaza "(3) script roto (sin enseñar cmake.log): se ve" cmake_roto "$T/receta.mk" "$T/cmake_mudo.sh"

# --- (4) sin la clave del vendedor ------------------------------------------------------------------------------------
sin_clave() { para_en "$1" "$2" FALSO_VAULT_CAIDO 1 2 && grep -q 'FALLA: no se pudo leer la clave del vendedor' "$T/salida"; }
acepta "(4) Vault de desarrollo caído: el paso 2 falla con su mensaje" sin_clave "$T/receta.mk" "$script"
rechaza "(4) script roto (sin comprobar la clave): se ve" sin_clave "$T/receta.mk" "$T/sin_clave.sh"

# --- (5) la receta ---------------------------------------------------------------------------------------------------
receta_bien() {
  local r; r=$(grep "^$(printf '\t')" "$1")
  [ "$(printf '%s\n' "$r" | grep -c -F '@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh ')" = 4 ] &&
  ! printf '%s\n' "$r" | grep -q 'vagrant ssh' && ! printf '%s\n' "$r" | grep -q 'nproc' &&
  grep -q -x -F 'EN_DEFENDER = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_LARGA_S) vagrant ssh defender -c' "$1"
}
acepta "(5) receta: 4 pasos con \$(EN_DEFENDER) (con_limite.pl + defender), sin vagrant suelto ni nproc" receta_bien "$T/receta.mk"
rechaza "(5) receta rota (un vagrant ssh -c suelto y un \$\$(nproc)): se ve" receta_bien "$T/suelta.mk"

# --- (6) clean-host-builds -------------------------------------------------------------------------------------------
awk '/^clean-host-builds:/{d=1} d&&/^$/{exit} d' "$raiz/Makefile" > "$T/limpia.mk"
sed 's| plugin-loader/build-\*||g' "$T/limpia.mk" > "$T/limpia_rota.mk"
acepta "Makefile roto a propósito (clean-host-builds sin build-*): distinto del bueno" distinto "$T/limpia.mk" "$T/limpia_rota.mk"
limpia() {
  rm -rf "$T/repo"; mkdir -p "$T/repo/.git" "$T/repo/plugin-loader/build-enterprise" "$T/repo/plugin-loader/src"
  touch "$T/repo/Vagrantfile" "$T/repo/plugin-loader/build-enterprise/compile_commands.json" "$T/repo/plugin-loader/src/x.cpp"
  cp "$1" "$T/repo/Makefile"
  (cd "$T/repo" && "$MAKE_REAL" --no-print-directory clean-host-builds) > "$T/salida_limpia" 2>&1 &&
    [ ! -e "$T/repo/plugin-loader/build-enterprise" ] && [ -e "$T/repo/plugin-loader/src/x.cpp" ] &&
    grep -q '^\[CLEAN-HOST\] PASA' "$T/salida_limpia"
}
acepta "(6) clean-host-builds borra plugin-loader/build-enterprise y deja el código" limpia "$T/limpia.mk"
rechaza "(6) Makefile roto (clean-host-builds sin build-*): se ve" limpia "$T/limpia_rota.mk"

# --- (7) índice y .gitignore -----------------------------------------------------------------------------------------
fuera_del_indice() { [ -z "$(git -C "$raiz" ls-files plugin-loader/build-enterprise)" ]; }
ignorado() {  # <.gitignore>: en un repo de juguete, el directorio y su compile_commands.json, ignorados
  rm -rf "$T/gi"; mkdir -p "$T/gi"; git -C "$T/gi" init -q; cp "$1" "$T/gi/.gitignore"
  git -C "$T/gi" check-ignore -q plugin-loader/build-enterprise/compile_commands.json &&
    git -C "$T/gi" check-ignore -q plugin-loader/build-enterprise/libplugin_loader.so.1.0.0
}
grep -v -x -F 'plugin-loader/build-enterprise/' "$raiz/.gitignore" > "$T/gitignore_roto"
acepta "(7) build-enterprise, fuera del índice" fuera_del_indice
acepta "(7) build-enterprise y su compile_commands.json, ignorados" ignorado "$raiz/.gitignore"
rechaza "(7) .gitignore roto (sin la línea): se ve" ignorado "$T/gitignore_roto"

echo ""
if [ "$total" -eq 0 ]; then echo "test-dual-compilation-receta: PASA"; else echo "test-dual-compilation-receta: FALLA ($total)"; exit 1; fi
