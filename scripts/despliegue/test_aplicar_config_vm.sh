#!/usr/bin/env bash
# scripts/despliegue/test_aplicar_config_vm.sh — [APLICAR-CONFIG-D366] argus-aplicar-config en control-1, con el sudo, el
# etcd-server y el systemd de verdad. Root (make test-aplicar-config). Deja la máquina como estaba.
#   V1 lo instalado es lo del repo, y la regla de sudo es solo la orden exacta con cada componente;
#   V2 un usuario que solo tiene esa regla (el NOPASSWD: ALL de argus-deploy sigue hasta el PR 3) aplica el JSON
#      desplegado: sin_cambios y el etcd-server sin reiniciar; y no puede ejecutar nada más;
#   V3 un JSON al que le falta un campo lo rechaza el etcd-server: ni el fichero ni el proceso cambian;
#   V4 con una unidad de prueba: aplica y reinicia; si no arranca, o si se cae al poco, vuelve el JSON anterior y queda en
#      marcha con él. Sus líneas no van a syslog: en Wazuh serían alertas urgentes de una avería que no existe.
set -u
LC_ALL=C; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
ORDEN=/usr/local/sbin/argus-aplicar-config
REGLA=/etc/sudoers.d/argus-aplicar-config
DEST=/etc/ml-defender/etcd-server/etcd-server.json
U=ml-defender-etcd-server.service
QUIEN=argus-prueba-d366
UP=argus-prueba-d366.service
P=/etc/argus-prueba-d366
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
limpiar() {
  systemctl disable --now "$UP" > /dev/null 2>&1
  rm -rf "/etc/systemd/system/$UP" "$P" "/etc/sudoers.d/$QUIEN"
  systemctl daemon-reload; systemctl reset-failed "$UP" > /dev/null 2>&1
  if id "$QUIEN" > /dev/null 2>&1; then userdel "$QUIEN"; fi
}
trap limpiar EXIT
limpiar

# V1
cmp -s "$RAIZ/scripts/despliegue/argus_aplicar_config.py" "$ORDEN" \
  && cmp -s "$RAIZ/provisioning/aplicar-config/control.json" /etc/argus-aplicar-config/config.json
ver $? "V1 la orden y su configuración son las del repo"
[ "$(grep -v '^#' "$REGLA")" = "argus-deploy ALL=(root) NOPASSWD: $ORDEN etcd-server" ]; ver $? "V1 la regla de sudo es solo la orden exacta"

# V2
useradd --system --no-create-home --shell /bin/sh "$QUIEN"
sed "s/^argus-deploy /$QUIEN /" "$REGLA" > "/etc/sudoers.d/$QUIEN"; chmod 0440 "/etc/sudoers.d/$QUIEN"
como() { runuser -u "$QUIEN" -- sudo -n "$@"; }
estado() { sha256sum < "$DEST"; stat -c '%i %a %U' "$DEST"; systemctl show -p MainPID --value "$U"; }
E0=$(estado)
S=$(como "$ORDEN" etcd-server < "$DEST" 2>&1); R=$?
[ "$R" = 0 ] && grep -q "resultado=sin_cambios .* usuario=$QUIEN " <<< "$S"; ver $? "V2 con solo esa regla, aplica el JSON desplegado (rc $R)"
[ "$(estado)" = "$E0" ]; ver $? "V2 y ni el fichero ni el proceso cambian"
prohibido() { local s; s=$(como "$@" < /dev/null 2>&1); local r=$?; [ "$r" = 1 ] && grep -q 'sudo: a password is required' <<< "$s"; ver $? "V2 sudo no le deja: $*"; }
prohibido /bin/sh -c id
prohibido "$ORDEN"
prohibido "$ORDEN" firewall-acl-agent
prohibido "$ORDEN" etcd-server otro
prohibido /usr/bin/cat /etc/argus-pki/etcd-server.key
prohibido /usr/bin/systemctl restart "$U"

# V3
S=$(python3 -I -c 'import json,sys; d=json.load(sys.stdin); del d["almacen"]["prefijo"]; print(json.dumps(d))' < "$DEST" \
    | como "$ORDEN" etcd-server 2>&1); R=$?
[ "$R" = 1 ] && grep -q 'resultado=rechazado' <<< "$S"; ver $? "V3 sin almacen.prefijo, rechazado (rc $R)"
[ "$(estado)" = "$E0" ]; ver $? "V3 y ni el fichero ni el proceso cambian"

# V4
install -d -m 0755 "$P" "$P/etc" "$P/estado"; chmod 0700 "$P/estado"
cat > "$P/componente" <<COMPONENTE
#!/bin/sh
[ "\$1" = --check-config ] && exit 0
grep -q no_arranca $P/etc/x.json && exit 1
grep -q se_cae $P/etc/x.json && { sleep 2; exit 1; }
exec sleep 600
COMPONENTE
chmod 0755 "$P/componente"
cat > "/etc/systemd/system/$UP" <<UNIDAD
[Unit]
StartLimitIntervalSec=0
[Service]
ExecStart=$P/componente
Restart=always
RestartSec=1
[Install]
WantedBy=multi-user.target
UNIDAD
systemctl daemon-reload; systemctl enable "$UP" > /dev/null 2>&1
cat > "$P/config.json" <<CONFIG
{"max_bytes": 4096, "espera_validacion_s": 5, "espera_arranque_s": 8, "estable_s": 3, "espera_turno_s": 5, "componentes":
 {"sniffer": {"binario": "$P/componente", "bibliotecas": "$P", "destino": "$P/etc/x.json", "modo": "0440",
  "arranque": "systemd", "unidad": "$UP"}}}
CONFIG
prueba() {
  printf '%s' "$1" | python3 -I -c '
import importlib.machinery, importlib.util, sys
sys.dont_write_bytecode = True
c = importlib.machinery.SourceFileLoader("orden", sys.argv[1])
m = importlib.util.module_from_spec(importlib.util.spec_from_loader("orden", c))
c.exec_module(m)
p = sys.argv[2]
sys.exit(m.main(["sniffer"], config=p + "/config.json", estado=p + "/estado", candado=p + "/candado", prefijo=p + "/etc/",
                registro=lambda r, t: None))' "$ORDEN" "$P"
}
caso() {  # nombre, JSON que se manda, rc esperado, resultado esperado, JSON que tiene que quedar
  local s r
  s=$(prueba "$2" 2>&1); r=$?
  if [ "$r" = "$3" ] && grep -q " resultado=$4 " <<< "$s" && [ "$(cat "$P/etc/x.json")" = "$5" ] \
     && [ "$(systemctl is-active "$UP")" = active ]; then ver 0 "V4 $1"
  else ver 1 "V4 $1 (rc $r, $(systemctl is-active "$UP"))"; printf '%s\n' "$s" | sed 's/^/      | /'; fi
}
caso "primer despliegue: aplicado y en marcha" '{"a": 1}' 0 aplicado '{"a": 1}'
caso "uno nuevo: aplicado y en marcha" '{"a": 2}' 0 aplicado '{"a": 2}'
caso "no arranca: vuelve el anterior y queda en marcha" '{"no_arranca": 1}' 4 vuelta_atras '{"a": 2}'
caso "se cae a los 2 s: vuelve el anterior y queda en marcha" '{"se_cae": 1}' 4 vuelta_atras '{"a": 2}'

if [ "$fallos" = 0 ]; then echo "[APLICAR-CONFIG] RESULTADO PASA"; exit 0; fi
echo "[APLICAR-CONFIG] RESULTADO FALLA ($fallos)"
exit 1
