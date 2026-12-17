#!/usr/bin/env bash
# scripts/testing/vault_acto1.sh — [VAULT-ACTOS-D358] Acto I de emecas++ (make test-e2e-vault), en el defender y con
# sudo: que el etcd-server enterprise saca su identidad de Vault, y no de la semilla local (DEBT-VAULT-SMOKE-SIN-VAULT-001).
# Uso: bash vault_acto1.sh compila            (sin sudo) libcrypto_provider con ARGUS_VAULT_ENABLED=ON
#      sudo bash vault_acto1.sh mide env BINARIO -c JSON   cuatro arranques del etcd-server y sus huellas
# (la orden entera en el Makefile: así test-ruta-config sigue viendo ese arranque y su -c)
# Medido DAY357: el etcd-server de build-vault cargaba la libcrypto_provider community de /usr/local/lib (la que elige
# el proveedor es la biblioteca, no el binario), salía verde y su huella era la de la semilla local. Ahora la biblioteca
# con Vault se compila en un directorio propio, fuera del repo y sin instalarla encima de la normal, y se carga con
# LD_LIBRARY_PATH (antes, además, common/build del pipeline quedaba con ARGUS_VAULT_ENABLED=ON).
# Se exige: I1 la biblioteca que carga es la de Vault; I2 sin ella, SeedFileProvider y huella L; I3 con ella,
# [VaultProvider] y huella A distinta de L; I4 otra semilla en Vault, otra huella B; I5 la primera semilla, otra vez A.
# ARGUS_RAIZ, ARGUS_VAULT_DIR, ARGUS_LIB_LOCAL, ARGUS_VAULT_CACHE y ARGUS_ESPERA_S solo se cambian en su test.
set -uo pipefail
export LC_ALL=C
raiz=${ARGUS_RAIZ:-/vagrant}
dir=${ARGUS_VAULT_DIR:-/tmp/argus-vault-smoke}
lib_local=${ARGUS_LIB_LOCAL:-/usr/local/lib}
cache=${ARGUS_VAULT_CACHE:-/run/argus/crypto-cache}   # cache_dir por defecto de VaultClientConfig
espera=${ARGUS_ESPERA_S:-20}                          # segundos hasta «ICryptoProvider OK» (Vault: jitter <= 1 s)
export VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token
ruta_semilla=argus/dev/families/family_A/seed
falla() { echo "[VAULT-ACTO-I] ❌ FALLA $*"; exit 1; }
ok() { echo "[VAULT-ACTO-I] ✅ $*"; }

compila() {
  rm -rf "$dir/common" && mkdir -p "$dir/common" || falla "no se puede preparar $dir/common"
  cmake -S "$raiz/common" -B "$dir/common" -DCMAKE_BUILD_TYPE=Release -DARGUS_VAULT_ENABLED=ON -DBUILD_TESTS=OFF \
    > "$dir/cmake.log" 2>&1 || { tail -20 "$dir/cmake.log"; falla "cmake de common/ con Vault"; }
  make -C "$dir/common" -j"$(nproc)" crypto_provider > "$dir/make.log" 2>&1 \
    || { tail -20 "$dir/make.log"; falla "make de common/ con Vault"; }
  [ -e "$dir/common/libcrypto_provider.so.1" ] || falla "no está $dir/common/libcrypto_provider.so.1"
  ok "libcrypto_provider con Vault en $dir/common (sin instalar)"
}

pid=""
para() {
  [ -n "$pid" ] || return 0
  kill -TERM "$pid" 2>/dev/null
  for _ in 1 2 3 4 5 6 7 8 9 10; do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
  kill -KILL "$pid" 2>/dev/null
  wait "$pid" 2>/dev/null
  pid=""
}

# arranca NOMBRE LD_LIBRARY_PATH: deja el log en $dir/NOMBRE.log y la huella en HUELLA. Para en cuanto la tiene.
HUELLA=""
arranca() {
  local log=$dir/$1.log i=0
  HUELLA=""
  LD_LIBRARY_PATH=$2 "$binario" -c "$json" > "$log" 2>&1 &
  pid=$!
  while [ "$i" -lt $((espera * 2)) ]; do
    grep -a -q 'ICryptoProvider OK' "$log" && break
    kill -0 "$pid" 2>/dev/null || break
    sleep 0.5; i=$((i + 1))
  done
  para
  HUELLA=$(sed -n 's/.*ICryptoProvider OK.*fingerprint: \([0-9a-f]\{16\}\).*/\1/p' "$log" | head -n 1)
  [ -n "$HUELLA" ] || { tail -15 "$log"; falla "$1: sin «ICryptoProvider OK» y su huella en $espera s"; }
}

semilla() { vault write "$ruta_semilla" value="$1" > /dev/null || falla "no se puede escribir la semilla en Vault"; }
nueva() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }

mide() {
  local con_vault="$dir/common:$lib_local" cargada s1 s2 local_ a b a2
  [ -x "$binario" ] || falla "no está $binario"
  [ -s "$json" ] || falla "no está $json"
  trap 'para; rm -rf "$cache"' EXIT
  rm -rf "$cache"   # que ninguna huella salga de una caché anterior

  cargada=$(LD_LIBRARY_PATH=$con_vault ldd "$binario" | awk '$1 ~ /^libcrypto_provider\.so/ { print $3 }')
  [ "$cargada" = "$dir/common/libcrypto_provider.so.1" ] || falla "I1 el binario cargaría «$cargada», no la de $dir/common"
  ok "I1 biblioteca: $cargada"

  arranca local "$lib_local"; local_=$HUELLA
  grep -a -q '\[VaultProvider\]' "$dir/local.log" && falla "I2 la biblioteca de $lib_local es la de Vault: no debe estar instalada"
  ok "I2 sin Vault, huella de la semilla local: $local_"

  s1=$(nueva); s2=$(nueva)
  [ ${#s1} -eq 64 ] && [ ${#s2} -eq 64 ] && [ "$s1" != "$s2" ] || falla "no se han podido generar dos semillas"
  semilla "$s1"; arranca vault_a "$con_vault"; a=$HUELLA
  grep -a -q '\[VaultProvider\]' "$dir/vault_a.log" || falla "I3 el etcd-server no ha usado VaultProvider"
  [ "$a" != "$local_" ] || falla "I3 la huella con Vault es la de la semilla local ($a)"
  ok "I3 con Vault, [VaultProvider] y huella $a, distinta de la local"

  semilla "$s2"; arranca vault_b "$con_vault"; b=$HUELLA
  [ "$b" != "$a" ] && [ "$b" != "$local_" ] || falla "I4 otra semilla en Vault y la misma huella ($b): no sale de Vault"
  ok "I4 otra semilla en Vault, huella $b"

  semilla "$s1"; arranca vault_a2 "$con_vault"; a2=$HUELLA
  [ "$a2" = "$a" ] || falla "I5 la misma semilla da $a2 y antes $a"
  ok "I5 la primera semilla otra vez, huella $a2"
  echo "[VAULT-ACTO-I] RESULTADO PASA: la identidad del etcd-server enterprise sale de Vault"
}

case "${1:-}" in
  compila) compila ;;
  mide)
    { [ $# -eq 5 ] && [ "$2" = env ] && [ "$4" = -c ]; } || { echo "uso: $0 mide env BINARIO -c JSON"; exit 2; }
    binario=$3; json=$5; mide ;;
  *) echo "uso: $0 compila | mide env BINARIO -c JSON"; exit 2 ;;
esac
