#!/usr/bin/env bash
# scripts/testing/vault_acto3.sh — [VAULT-VIGIA-D358] Acto III de emecas++ (make vault-fault-inject), en el defender y con
# sudo: el etcd-server enterprise ve que Vault cae, sigue con la misma identidad y lo ve volver (DEBT-VAULT-SMOKE-SIN-VAULT-001).
# Uso: sudo bash vault_acto3.sh env BINARIO -c JSON     (después de «vault_acto1.sh compila», la biblioteca con Vault)
# Antes, la fase que miraba AUTONOMOUS acababa en «; true»: nunca se llegaba, y salía verde (medido DAY357-358).
# Se exige: F1 arranca con Vault y, tras varias comprobaciones, sigue en NORMAL; F2 Vault colgado (SIGSTOP) -> AUTONOMOUS,
# guardado en disco, vivo, /health 200 y el aviso repetido; F3 Vault vuelve -> NORMAL; F4 token revocado (403) ->
# AUTONOMOUS; F5 reinicio sin acceso y con caché -> misma huella y AUTONOMOUS; F6 sin caché -> no arranca.
# Vault se deja siempre en marcha (SIGCONT en la salida). ARGUS_* solo se cambian en su test.
set -uo pipefail
export LC_ALL=C
dir=${ARGUS_VAULT_DIR:-/tmp/argus-vault-smoke}
lib_local=${ARGUS_LIB_LOCAL:-/usr/local/lib}
cache=${ARGUS_VAULT_CACHE:-/run/argus/crypto-cache}
estado=${ARGUS_VAULT_ESTADO:-/var/lib/argus/crypto-autonomy-state.json}   # DEFAULT_STATE_PATH de autonomy_state_writer.h
puerto=${ARGUS_PUERTO:-2379}        # server.port del JSON del smoke
tranquilo=${ARGUS_TRANQUILO_S:-15}  # segundos en NORMAL de F1 (más de dos comprobaciones de 5 s)
espera=${ARGUS_ESPERA_S:-40}        # límite de cada espera: comprobación 5 s + timeout 5 s + jitter 1 s + aviso 10 s, y margen
export VAULT_ADDR=http://127.0.0.1:8200
raiz_token=argus-dev-token
{ [ $# -eq 4 ] && [ "$1" = env ] && [ "$3" = -c ]; } || { echo "uso: $0 env BINARIO -c JSON"; exit 2; }
binario=$2; json=$4
pid=""; vpid=""; log=""

ok() { echo "[VAULT-ACTO-III] ✅ $*"; }
falla() { echo "[VAULT-ACTO-III] ❌ FALLA $*"; [ -n "$log" ] && tail -20 "$log"; exit 1; }
para() {
  [ -n "$pid" ] || return 0
  kill -TERM "$pid" 2>/dev/null
  for _ in $(seq 1 24); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done
  kill -KILL "$pid" 2>/dev/null
  wait "$pid" 2>/dev/null
  pid=""
}
limpia() { [ -n "$vpid" ] && kill -CONT "$vpid" 2>/dev/null; para; rm -rf "$cache" "$estado"; }
trap limpia EXIT

arranca() {  # NOMBRE TOKEN
  log=$dir/$1.log
  VAULT_TOKEN=$2 LD_LIBRARY_PATH="$dir/common:$lib_local" "$binario" -c "$json" > "$log" 2>&1 &
  pid=$!
}
cuenta() { grep -a -c -F -- "$1" "$log"; }
# espera_mas TEXTO N: hasta que TEXTO salga más de N veces, con el proceso vivo
espera_mas() {
  local i=0
  while [ "$i" -lt $((espera * 2)) ]; do
    [ "$(cuenta "$1")" -gt "$2" ] && return 0
    kill -0 "$pid" 2>/dev/null || return 1
    sleep 0.5; i=$((i + 1))
  done
  return 1
}
huella() { sed -n 's/.*ICryptoProvider OK.*fingerprint: \([0-9a-f]\{16\}\).*/\1/p' "$log" | head -n 1; }
# [SALUD-SIGPIPE-D358] La petición va en una sola escritura y con SIGPIPE ignorada. El printf de bash hace una escritura por
# línea: si el otro lado cierra entre medias, SIGPIPE mataba el script con rc=141 y sin decir FALLA (medido DAY358).
salud() (  # sin herramientas de descarga: el /dev/tcp de bash
  trap '' PIPE
  l=""
  exec 9<>"/dev/tcp/127.0.0.1/$puerto" || exit 1
  cat <<< $'GET /health HTTP/1.0\r\nHost: 127.0.0.1\r\n\r' >&9   # <<< añade el \n final
  IFS= read -r -t 5 l <&9
  [[ "$l" == *" 200 "* ]]
)
CAE='[autonomy] Vault KO → AUTONOMOUS'; VUELVE='[autonomy] Vault OK → RECONCILING'; AVISO='[autonomy] AVISO: sigue en AUTONOMOUS'

[ -x "$binario" ] && [ -s "$json" ] || falla "falta $binario o $json"
[ -e "$dir/common/libcrypto_provider.so.1" ] || falla "falta la biblioteca con Vault en $dir/common (vault_acto1.sh compila)"
vpid=${ARGUS_VAULT_PID:-$(pgrep -x vault | head -n 1)}
[ -n "$vpid" ] || falla "no hay ningún Vault en marcha (make vault-dev-start)"
rm -rf "$cache" "$estado"
VAULT_TOKEN=$raiz_token vault write argus/dev/families/family_A/seed \
  value="$(od -An -N32 -tx1 /dev/urandom | tr -d ' \n')" > /dev/null || falla "no se puede escribir la semilla en Vault"
hijo=$(VAULT_TOKEN=$raiz_token vault token create -ttl=1h -display-name=argus-etcd-server-fault -field=token) \
  && [ -n "$hijo" ] || falla "no se puede crear el token hijo"

arranca fallo_1 "$hijo"
espera_mas 'Escuchando en' 0 || falla "F1 no arranca con el token hijo"
grep -a -q '\[VaultProvider\]' "$log" || falla "F1 no usa VaultProvider"
h1=$(huella); [ -n "$h1" ] || falla "F1 sin huella"
sleep "$tranquilo"
[ "$(cuenta "$CAE")" -eq 0 ] && kill -0 "$pid" 2>/dev/null || falla "F1 con Vault en marcha no se queda en NORMAL"
ok "F1 con Vault, huella $h1, en NORMAL tras $tranquilo s"

kill -STOP "$vpid"
espera_mas "$CAE" 0 || falla "F2 Vault colgado y el etcd-server no pasa a AUTONOMOUS en $espera s"
espera_mas 'Estado AUTONOMOUS persistido' 0 || falla "F2 no guarda el estado AUTONOMOUS"
[ -s "$estado" ] || falla "F2 no está $estado"
espera_mas "$AVISO" 0 || falla "F2 no repite el aviso en $espera s"
salud || falla "F2 /health no responde 200 sin Vault"
ok "F2 Vault colgado: AUTONOMOUS, guardado, aviso repetido y /health 200"

kill -CONT "$vpid"
espera_mas "$VUELVE" 0 || falla "F3 Vault vuelve y el etcd-server no lo ve en $espera s"
espera_mas 'Estado NORMAL persistido' 0 || falla "F3 no guarda el estado NORMAL"
ok "F3 Vault vuelve: NORMAL"

VAULT_TOKEN=$raiz_token vault token revoke "$hijo" > /dev/null || falla "no se puede revocar el token hijo"
espera_mas "$CAE" 1 || falla "F4 token revocado y no pasa a AUTONOMOUS en $espera s"
espera_mas 'Estado AUTONOMOUS persistido' 1 || falla "F4 no guarda el estado AUTONOMOUS"
[ "$(cuenta DEGRADED)" -eq 0 ] || falla "F4 una caída de Vault no es una manipulación: ha salido DEGRADED"
ok "F4 token revocado: AUTONOMOUS"

para; arranca fallo_5 "$hijo"
espera_mas 'Escuchando en' 0 || falla "F5 con caché no arranca sin Vault"
h5=$(huella); [ "$h5" = "$h1" ] || falla "F5 la huella de la caché ($h5) no es la de antes ($h1)"
espera_mas "$AVISO" 0 || falla "F5 arranca de la caché y no avisa de que sigue en AUTONOMOUS"
ok "F5 reinicio sin acceso a Vault, de la caché: misma huella $h5 y AUTONOMOUS"

para; rm -rf "$cache"; arranca fallo_6 "$hijo"
if espera_mas 'Escuchando en' 0; then falla "F6 sin Vault ni caché ha arrancado"; fi
kill -0 "$pid" 2>/dev/null && falla "F6 sin Vault ni caché se queda colgado"
grep -a -q 'Vault KO y sin cache' "$log" || falla "F6 no dice por qué no arranca"
ok "F6 sin Vault ni caché no arranca, y lo dice"
echo "[VAULT-ACTO-III] RESULTADO PASA: el etcd-server enterprise ve caer y volver a Vault sin perder su identidad"
