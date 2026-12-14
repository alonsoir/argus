#!/usr/bin/env bash
# scripts/testing/test_argus_isolate_perfil.sh — [RUNTIME-STANDARD-D356] test de la receta de
# make argus-network-isolate-build (DEBT-LAB-RUNTIME-STANDARD-001): el binario del IRP, el que el firewall ejecuta como
# root, se compila con los flags del perfil, como el resto del pipeline. Mac, sin VMs ni red: lee la receta con
# make -n (no ejecuta nada). Comprueba:
#  (1) sin PROFILE: production (Release, -O3 -march=native -DNDEBUG -flto, -Werror) y sin -O0 ni -g;
#  (2) PROFILE=debug: Debug, -g -O0; PROFILE=tsan: RelWithDebInfo, -fsanitize=thread;
#  (3) los flags son los de CMAKE_FLAGS_<PERFIL> del Makefile, letra por letra (un único sitio);
#  (4) la receta deja en el log el tipo y los flags que cmake guardó (CMakeCache.txt).
# Cada comprobación se prueba también contra un Makefile roto a propósito (entre ellos, la receta anterior a DAY356).
set -u
LC_ALL=C; export LC_ALL
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
total=0
# make interior sin nada del make que nos lanza: en el EMECAS llegamos desde «make … PROFILE=production», que va en
# MAKEFLAGS y taparía el perfil por defecto (DAY356: el EMECAS cayó así en defecto_debug; a mano pasaba)
mk_limpio() { env -u MAKEFLAGS -u MFLAGS -u MAKELEVEL -u MAKEOVERRIDES -u PROFILE make "$@"; }
acepta() { local n=$1; shift; if "$@"; then echo "✅ $n"; else echo "❌ $n"; total=$((total + 1)); fi; }
rechaza() { local n=$1; shift; if "$@"; then echo "❌ $n (lo dio por bueno)"; total=$((total + 1)); else echo "✅ $n"; fi; }

# receta <makefile> [PROFILE=x] -> líneas de make -n del target, en $T/r (salida de make en $T/r.rc)
receta() {
  local mk=$1; shift
  (cd "$raiz" && mk_limpio -s -n -f "$mk" "$@" argus-network-isolate-build) > "$T/r" 2>&1
  echo $? > "$T/r.rc"
}
# la línea del cmake de la receta (la de «cmake -D… /vagrant/tools/argus-network-isolate»)
linea_cmake() { grep -E '^[[:space:]]*cmake .*/vagrant/tools/argus-network-isolate( |$)' "$T/r"; }
tiene() { linea_cmake | grep -q -F -e "$1"; }
no_tiene() { ! linea_cmake | grep -q -E -e "$1"; }
rc_cero() { [ "$(cat "$T/r.rc")" = 0 ]; }
una_linea_cmake() { [ "$(linea_cmake | wc -l | tr -d ' ')" = 1 ]; }
# flags de un perfil, tal como los expande make: un Makefile de juguete que incluye el de verdad y añade un target que
# los imprime (sin --eval, que el make 3.81 del Mac no tiene); con -n, make imprime la orden tras «echo »
flags_de() {
  printf 'include %s\nmostrar_flags_isolate: ; @echo $(CMAKE_FLAGS)\n' "$1" > "$T/mostrar.mk"
  (cd "$raiz" && mk_limpio -s -n -f "$T/mostrar.mk" PROFILE="$2" mostrar_flags_isolate 2>/dev/null) | sed -n 's/^echo //p'
}
flags_iguales() { local f; f=$(flags_de "$2" "$3"); [ -n "$f" ] && linea_cmake | grep -q -F -e "cmake $f /vagrant/tools/argus-network-isolate"; }
deja_cache() { grep -q -F 'grep -E "^CMAKE_(BUILD_TYPE|CXX_FLAGS):" CMakeCache.txt' "$T/r"; }

bueno() {  # $1 = Makefile; comprobaciones (1)-(4)
  local mk=$1 p
  receta "$mk"
  rc_cero && una_linea_cmake && tiene "-DCMAKE_BUILD_TYPE=Release" && tiene "-O3 -march=native -DNDEBUG -flto" \
    && tiene "-Werror" && no_tiene '(^| |")-O0( |"|$)' && no_tiene '(^| |")-g( |"|$)' && deja_cache || return 1
  receta "$mk" PROFILE=debug
  rc_cero && tiene "-DCMAKE_BUILD_TYPE=Debug" && tiene "-g -O0" || return 1
  receta "$mk" PROFILE=tsan
  rc_cero && tiene "-DCMAKE_BUILD_TYPE=RelWithDebInfo" && tiene "-fsanitize=thread" || return 1
  for p in production debug tsan asan; do
    receta "$mk" PROFILE=$p
    flags_iguales "$p" "$mk" "$p" || return 1
  done
  return 0
}

mk="$raiz/Makefile"
acepta "el Makefile del repo: perfil por defecto production, debug y tsan, flags de CMAKE_FLAGS_<PERFIL>, CMakeCache en el log" bueno "$mk"

# --- Makefiles rotos a propósito (copias en la raíz del repo no: en $T, leídos desde la raíz con -f) ----------------------
roto() {  # $1 = nombre, $2 = expresión de sed sobre el Makefile
  sed "$2" "$mk" > "$T/$1.mk"
  if cmp -s "$mk" "$T/$1.mk"; then echo "❌ variante $1: el sed no cambió nada"; total=$((total + 1)); return; fi
  rechaza "variante rota: $1" bueno "$T/$1.mk"
}
# la receta anterior a DAY356: Debug -O0 fijo, con cualquier PROFILE
roto receta_d355 's#cmake $(CMAKE_FLAGS) /vagrant/tools/argus-network-isolate#cmake -DCMAKE_BUILD_TYPE=Debug -DCMAKE_CXX_FLAGS="-std=c++20 -Wall -Wextra -Wpedantic -Werror -g -O0" /vagrant/tools/argus-network-isolate#'
# flags escritos a mano (los de production hoy, pero ya no salen de CMAKE_FLAGS: con debug, mal)
roto flags_a_mano 's#cmake $(CMAKE_FLAGS) /vagrant/tools/argus-network-isolate#cmake $(CMAKE_FLAGS_PRODUCTION) /vagrant/tools/argus-network-isolate#'
# sin -Werror en las advertencias comunes
roto sin_werror 's#^CXX_WARNINGS := -Wall -Wextra -Wpedantic -Werror$#CXX_WARNINGS := -Wall -Wextra -Wpedantic#'
# perfil por defecto debug
roto defecto_debug 's#^PROFILE ?= production$#PROFILE ?= debug#'
# sin dejar el CMakeCache en el log
roto sin_cache '/grep -E "^CMAKE_(BUILD_TYPE|CXX_FLAGS):" CMakeCache.txt/d; s#\(/vagrant/tools/argus-network-isolate && make -j4\) && \\$#\1'"'"'#'

echo
if [ "$total" -eq 0 ]; then echo "[ISOLATE-PERFIL] PASA"; else echo "[ISOLATE-PERFIL] FALLA: $total"; fi
[ "$total" -eq 0 ]
