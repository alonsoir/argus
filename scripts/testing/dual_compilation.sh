#!/usr/bin/env bash
# scripts/testing/dual_compilation.sh — [DUAL-COMP-D355] un paso de make test-dual-compilation, en el defender.
# Uso: bash dual_compilation.sh plugin-loader-off|plugin-loader-on|common-off|common-on
# Compila en un directorio propio, fuera del árbol del repo y de los build del pipeline ($ARGUS_DUAL_DIR/<paso>, que se
# borra al empezar): antes los pasos 1, 3 y 4 reconfiguraban plugin-loader/build y common/build del pipeline (common
# quedaba con ARGUS_VAULT_ENABLED=ON, medido DAY354) y el 2 escribía en plugin-loader/build-enterprise del repo.
# Sale con el código de cmake o de make (antes, el de tail); si cmake falla, enseña su salida. nproc, el del defender.
# ARGUS_RAIZ y ARGUS_DUAL_DIR solo se cambian en el test (scripts/testing/test_dual_compilation_receta.sh).
set -uo pipefail
raiz=${ARGUS_RAIZ:-/vagrant}
base=${ARGUS_DUAL_DIR:-/tmp/argus-dual-compilation}
paso=${1:-}
case "$paso" in
  plugin-loader-off) fuente=$raiz/plugin-loader; opciones=(-DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=OFF) ;;
  plugin-loader-on)
    fuente=$raiz/plugin-loader
    # la clave pública del vendedor, del Vault de desarrollo del defender (modelo B, DAY164)
    hex=$(VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token \
          vault kv get -field=hex secret/argus/enterprise/vendor-pubkey) || {
      echo "[DUAL-COMP] FALLA: no se pudo leer la clave del vendedor del Vault de desarrollo (make vault-dev-start)"
      exit 1
    }
    [ -n "$hex" ] || { echo "[DUAL-COMP] FALLA: la clave del vendedor del Vault de desarrollo esta vacia"; exit 1; }
    opciones=(-DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=ON "-DARGUS_ENTERPRISE_PUBKEY_HEX=$hex") ;;
  common-off) fuente=$raiz/common; opciones=(-DARGUS_VAULT_ENABLED=OFF) ;;
  common-on)  fuente=$raiz/common; opciones=(-DARGUS_VAULT_ENABLED=ON) ;;
  *) echo "uso: $0 plugin-loader-off|plugin-loader-on|common-off|common-on"; exit 2 ;;
esac
dir=$base/$paso
rm -rf "$dir" && mkdir -p "$dir" || { echo "[DUAL-COMP] FALLA: no se pudo preparar $dir"; exit 1; }
if ! cmake -S "$fuente" -B "$dir" "${opciones[@]}" > "$dir/cmake.log" 2>&1; then
  echo "[DUAL-COMP] FALLA: cmake de $paso (ultimas lineas de $dir/cmake.log):"
  tail -20 "$dir/cmake.log"
  exit 1
fi
make -C "$dir" -j"$(nproc)" 2>&1 | tail -2
