#!/usr/bin/env bash
# scripts/testing/test_vault_acto1.sh — [VAULT-ACTOS-D358] test de vault_acto1.sh con vault, cmake, make, ldd y etcd-server
# falsos (sin red ni Vault, en un temporal): pasa con Vault de verdad y cae en cada forma de no usarlo.
# Uso: bash test_vault_acto1.sh [SCRIPT]   (por defecto, el vault_acto1.sh de esta carpeta)
set -u
export LC_ALL=C
S=${1:-$(dirname "$0")/vault_acto1.sh}
[ -f "$S" ] || { echo "no existe $S"; exit 2; }
T=$(mktemp -d) || exit 2
trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/raiz/common" "$T/local" "$T/v/common"
echo community > "$T/local/proveedor"; echo '{}' > "$T/s.json"; echo inicial > "$T/semilla"
# vault: guarda la semilla; con MODO=vault_ko no deja escribir
cat > "$T/bin/vault" <<'F'
#!/usr/bin/env bash
[ "${MODO:-}" = vault_ko ] && exit 2
echo "${3#value=}" > "$T/semilla"
F
cat > "$T/bin/ldd" <<'F'
#!/usr/bin/env bash
d=${LD_LIBRARY_PATH%%:*}; [ "${MODO:-}" = carga_local ] && d=$T/local
echo "	libcrypto_provider.so.1 => $d/libcrypto_provider.so.1 (0x00007f0000000000)"
F
cat > "$T/bin/cmake" <<'F'
#!/usr/bin/env bash
echo "$*" > "$T/cmake.args"; [ "${MODO:-}" != cmake_roto ]
F
cat > "$T/bin/make" <<'F'
#!/usr/bin/env bash
[ "${MODO:-}" = make_roto ] && exit 2
[ "${MODO:-}" = sin_biblioteca ] || touch "$2/libcrypto_provider.so.1"
F
# etcd-server: el proveedor lo decide la biblioteca (el primer directorio de LD_LIBRARY_PATH), como el de verdad
cat > "$T/etcd-server" <<'F'
#!/usr/bin/env bash
d=${LD_LIBRARY_PATH%%:*}; local_=$(printf local | cksum | awk '{ printf "%016x", $1 }')
if [ "$d" = "$T/local" ] && [ "${MODO:-}" != vault_instalada ]; then h=$local_
else
  [ "${MODO:-}" = community ] && d=""
  [ -n "$d" ] && echo "[VaultProvider] Arrancando modo enterprise"
  h=$(cksum < "$T/semilla" | awk '{ printf "%016x", $1 }')
  case "${MODO:-}" in community|huella_local) h=$local_ ;; no_lee_vault) h=$(printf fija | cksum | awk '{ printf "%016x", $1 }') ;;
    al_azar) h=$(od -An -N8 -tx1 /dev/urandom | tr -d ' \n') ;; muere) echo "Excepción fatal"; exit 1 ;; esac
fi
[ "${MODO:-}" = sin_huella ] || echo "✅ ICryptoProvider OK — fingerprint: $h..."
exec sleep 30
F
chmod +x "$T"/bin/* "$T/etcd-server"
export T PATH="$T/bin:$PATH" ARGUS_RAIZ=$T/raiz ARGUS_VAULT_DIR=$T/v ARGUS_LIB_LOCAL=$T/local ARGUS_VAULT_CACHE=$T/cache ARGUS_ESPERA_S=2
total=0; bien=0
# caso NOMBRE ORDEN RC TEXTO
caso() {
  local out rc
  total=$((total + 1))
  if [ "$2" = compila ]; then out=$(MODO=$1 bash "$S" compila 2>&1); rc=$?
  else out=$(MODO=$1 bash "$S" mide env "$T/etcd-server" -c "$T/s.json" 2>&1); rc=$?; fi
  if [ "$rc" -eq "$3" ] && printf '%s\n' "$out" | grep -q -F -- "$4"; then bien=$((bien + 1)); echo "PASA  $1 ($2, rc=$rc)"
  else echo "FALLA $1 ($2): rc=$rc (esperado $3), se buscaba: $4"; printf '%s\n' "$out" | sed 's/^/      /'; fi
}
caso bueno compila 0 "sin instalar"
caso cmake_roto compila 1 "FALLA cmake"
caso make_roto compila 1 "FALLA make"
caso sin_biblioteca compila 1 "FALLA no está"
mkdir -p "$T/cache"; touch "$T/cache/etcd-server_A.cache"
caso bueno mide 0 "RESULTADO PASA"
total=$((total + 1)); if [ ! -e "$T/cache" ]; then bien=$((bien + 1)); echo "PASA  cache_borrada"; else echo "FALLA cache_borrada: queda $T/cache"; fi
total=$((total + 1)); if bash "$S" compila > /dev/null && grep -q -- '-DARGUS_VAULT_ENABLED=ON' "$T/cmake.args"; then bien=$((bien + 1)); echo "PASA  opcion_vault"; else echo "FALLA opcion_vault: cmake sin ARGUS_VAULT_ENABLED=ON"; fi
caso carga_local mide 1 "FALLA I1"
caso vault_instalada mide 1 "FALLA I2"
caso community mide 1 "FALLA I3 el etcd-server no ha usado VaultProvider"
caso huella_local mide 1 "FALLA I3 la huella con Vault es la de la semilla local"
caso no_lee_vault mide 1 "FALLA I4"
caso al_azar mide 1 "FALLA I5"
caso vault_ko mide 1 "no se puede escribir la semilla"
caso sin_huella mide 1 "sin «ICryptoProvider OK»"
caso muere mide 1 "FALLA vault_a"
echo "test_vault_acto1: $bien/$total casos"
[ "$bien" -eq "$total" ]
