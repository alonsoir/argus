#!/usr/bin/env bash
# scripts/etcd_ha/d353_medir_reglas_offline.sh — DAY353, lente E (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001).
# Medida, no código del lab. Se ejecuta como root en la VM suricata, en un directorio temporal propio
# (--data-dir), sin tocar /var/lib/suricata ni las reglas en uso ni el Suricata que corre. Mide:
#   1. la URL de ET Open que construimos a partir de `suricata -V` (la misma plantilla que suricata-update 1.2.7:
#      DEFAULT_ETOPEN_URL en sources.py);
#   2. que el md5 que publica Proofpoint casa con el tarball bajado (descarga y .md5 juntos, hasta 3 intentos: ET
#      puede publicar entre una descarga y otra);
#   3. que `suricata-update --offline` toma nuestro fichero de la caché (nombre: md5 de la URL) sin ir a la red;
#   4. que `suricata -T` acepta las reglas resultantes.
set -u
export LC_ALL=C

VER=$(suricata -V | sed -n 's/.*version \([0-9][0-9.]*\).*/\1/p')
[ -n "$VER" ] || { echo "FALLA: no saco la versión de suricata -V"; exit 1; }
URL="https://rules.emergingthreats.net/open/suricata-${VER}/emerging.rules.tar.gz"
D=$(mktemp -d /tmp/d353-reglas.XXXXXX)
echo "[D353] version=$VER"
echo "[D353] url=$URL"
echo "[D353] dir=$D"
mkdir -p "$D/update/cache" "$D/rules"

PUB=""; LOC=""
for intento in 1 2 3; do
  if wget -q --https-only -T 60 -t 1 -O "$D/t.tar.gz" "$URL" && wget -q --https-only -T 60 -t 1 -O "$D/t.md5" "$URL.md5"; then
    PUB=$(tr -d ' \r\n' < "$D/t.md5")
    LOC=$(md5sum "$D/t.tar.gz" | cut -d' ' -f1)
    echo "[D353] intento $intento: md5 publicado=$PUB local=$LOC"
    [ "$PUB" = "$LOC" ] && break
  else
    echo "[D353] intento $intento: descarga fallida"
  fi
  PUB=""; LOC=""
  sleep 10
done
[ -n "$PUB" ] && [ "$PUB" = "$LOC" ] || { echo "FALLA: sin tarball cuyo md5 case con el publicado"; exit 1; }
echo "[D353] sha256=$(sha256sum "$D/t.tar.gz" | cut -d' ' -f1) bytes=$(stat -c %s "$D/t.tar.gz")"

CACHE="$D/update/cache/$(printf '%s' "$URL" | md5sum | cut -d' ' -f1)-emerging.rules.tar.gz"
cp "$D/t.tar.gz" "$CACHE"
echo "[D353] cache=$CACHE"

suricata-update --offline --no-reload --no-test --data-dir "$D" -o "$D/rules" > "$D/su.log" 2>&1
echo "[D353] suricata-update salida $?"
grep -e 'Using latest cached' -e 'Fetching' -e 'Checking' -e "Can't proceed" -e 'Loaded' -e 'Writing' "$D/su.log"

R="$D/rules/suricata.rules"
if [ -s "$R" ]; then echo "[D353] reglas: $(wc -l < "$R") líneas"; else echo "FALLA: sin $R"; exit 1; fi

mkdir -p "$D/log"
suricata -T -c /etc/suricata/suricata.yaml -S "$R" -l "$D/log" > "$D/t.log" 2>&1
echo "[D353] suricata -T salida $?"
grep -e 'signatures processed' -e 'rules successfully loaded' -e 'Configuration provided was successfully loaded' -e 'Error' "$D/t.log" | sed -n '1,8p'
echo "[D353] hecho; borrar a mano: rm -rf $D"
