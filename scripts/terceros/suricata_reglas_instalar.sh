#!/usr/bin/env bash
# scripts/terceros/suricata_reglas_instalar.sh — [SURICATA-REGLAS-D353] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001,
# lente E: las reglas ET Open de Suricata, del fabricante (Proofpoint) y comprobadas antes de aplicarlas. Se ejecuta EN
# la VM suricata, como root: aprovisionador install-suricata del Vagrantfile. Lee provisioning/suricata-reglas/URL.
# Antes (hasta DAY352): `suricata-update` las bajaba y las aplicaba sin comprobar nada. En suricata-update 1.2.7
# (la de bookworm-security) el .md5 solo se consulta si ya hay una copia en su caché, para decidir si se vuelve a bajar;
# una descarga nueva (una VM nueva) no se compara con nada (leído en fetch() de su tag 1.2.7; medido DAY353 en el
# EMECAS verde de DAY352: un `Fetching` y ningún `Checking …md5`).
# Ahora, en un directorio temporal:
#   1. tarball y .md5 del fabricante por HTTPS; el md5 del tarball tiene que ser el publicado (descarga y .md5 juntos,
#      hasta 3 intentos: ET puede publicar entre una descarga y la otra);
#   2. el tarball, en la caché de suricata-update con el nombre que espera (md5 de la URL + nombre del fichero; medido
#      DAY353: f625293e…-emerging.rules.tar.gz para 7.0.10) y `suricata-update --offline`: no va a la red;
#   3. `suricata -T` con esas reglas (medido DAY353: sale con 1 con una regla mal formada y nombra la regla);
#   4. solo entonces se copian a /var/lib/suricata/rules/ y se anota el conjunto en el log forense
#      (/var/log/suricata/argus-reglas.log: fecha, URL, md5, sha256, bytes, reglas, activas).
# ET Open no va firmado (medido DAY353): el md5 detecta una descarga truncada o corrupta, no una manipulación.
# Las funciones sr_* no tocan el sistema (las prueba scripts/terceros/test_suricata_reglas_instalar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
log() { echo "[SURICATA-REGLAS] $*"; }
fallo() { echo "❌ [SURICATA-REGLAS] FALLA: $*"; exit 1; }

SR_INTENTOS=3       # descargas de tarball + .md5 (las de antes de DAY353: 3 intentos de suricata-update)
SR_ESPERA_S=${SR_ESPERA_S:-10}   # entre intentos (el test la pone a 0)

# sr_url_de_fichero FICHERO -> la única línea sin comentar, si es https://rules.emergingthreats.net/…, con un único
# %VERSION% y acabada en .tar.gz, sin espacios; rc 1 si no
sr_url_de_fichero() {
  local s
  s=$(grep -v '^#' "$1" 2>/dev/null | tr -d '\r' | grep -v '^[[:space:]]*$')
  [ "$(printf '%s\n' "$s" | grep -c .)" = 1 ] || return 1
  [[ "$s" =~ ^https://rules\.emergingthreats\.net/[^[:space:]]*%VERSION%[^[:space:]]*\.tar\.gz$ ]] || return 1
  [ "$(printf '%s\n' "$s" | grep -o '%VERSION%' | grep -c .)" = 1 ] || return 1
  printf '%s\n' "$s"
}

# sr_version_de TEXTO -> X.Y.Z de la salida de `suricata -V` ("This is Suricata version 7.0.10 RELEASE"); rc 1 si no
sr_version_de() {
  local v
  v=$(printf '%s\n' "$1" | sed -n 's/^This is Suricata version \([0-9]\{1,3\}\.[0-9]\{1,3\}\.[0-9]\{1,3\}\) .*/\1/p')
  [ "$(printf '%s\n' "$v" | grep -c .)" = 1 ] || return 1
  printf '%s\n' "$v"
}

# sr_url PLANTILLA VERSION -> la URL con la versión
# (con sed: el reemplazo ${1/…} con un % escapado no lo he probado en el bash 3.2 del Mac)
sr_url() { printf '%s\n' "$1" | sed "s/%VERSION%/$2/"; }

# sr_md5 FICHERO -> md5 en hex (portátil: openssl de Debian y LibreSSL del Mac)
sr_md5() { openssl dgst -md5 "$1" 2>/dev/null | sed 's/.* //'; }
# sr_sha256 FICHERO -> sha256 en hex
sr_sha256() { openssl dgst -sha256 "$1" 2>/dev/null | sed 's/.* //'; }

# sr_md5_publicado FICHERO -> el md5 del fichero .md5 de ET (una línea: 32 hex en minúscula, nada más); rc 1 si no
sr_md5_publicado() {
  local s
  s=$(tr -d ' \t\r' < "$1" 2>/dev/null | grep -v '^$')
  [ "$(printf '%s\n' "$s" | grep -c .)" = 1 ] || return 1
  printf '%s\n' "$s" | grep -Eqx '[0-9a-f]{32}' || return 1
  printf '%s\n' "$s"
}

# sr_nombre_cache URL -> nombre del fichero en la caché de suricata-update 1.2.7 (get_tmp_filename: md5 de la URL, "-",
# nombre del fichero de la URL)
sr_nombre_cache() {
  local h
  h=$(printf '%s' "$1" | openssl dgst -md5 | sed 's/.* //')
  printf '%s-%s\n' "$h" "${1##*/}"
}

# sr_bajar URL DESTINO -> wget del fabricante, solo https, 60 s
sr_bajar() { wget -q --https-only -T 60 -t 1 -O "$2" "$1"; }

# sr_bajar_comprobado URL DIR -> deja DIR/reglas.tar.gz cuyo md5 es el publicado en URL.md5 y SR_MD5 con ese md5; hasta
# SR_INTENTOS intentos de tarball + .md5. rc 1 si ninguno casa.
sr_bajar_comprobado() {
  local url=$1 dir=$2 i pub loc
  SR_MD5=""
  case "$url" in https://*) ;; *) echo "[SURICATA-REGLAS] '$url' no es https://"; return 1 ;; esac
  for i in $(seq 1 "$SR_INTENTOS"); do
    rm -f "$dir/reglas.tar.gz" "$dir/reglas.md5"
    if sr_bajar "$url" "$dir/reglas.tar.gz" && sr_bajar "$url.md5" "$dir/reglas.md5"; then
      if pub=$(sr_md5_publicado "$dir/reglas.md5"); then
        loc=$(sr_md5 "$dir/reglas.tar.gz")
        if [ -s "$dir/reglas.tar.gz" ] && [ "$loc" = "$pub" ]; then
          SR_MD5=$pub; echo "[SURICATA-REGLAS] intento $i: md5 $loc, el publicado"; return 0
        fi
        echo "[SURICATA-REGLAS] intento $i: md5 del tarball ${loc:-?}; el publicado es $pub"
      else
        echo "[SURICATA-REGLAS] intento $i: $url.md5 mal formado (32 hexadecimales en minúscula)"
      fi
    else
      echo "[SURICATA-REGLAS] intento $i: descarga fallida"
    fi
    [ "$i" = "$SR_INTENTOS" ] || sleep "$SR_ESPERA_S"
  done
  rm -f "$dir/reglas.tar.gz" "$dir/reglas.md5"
  return 1
}

main() {
  local src=${SURICATA_REGLAS_SRC:-/vagrant/provisioning/suricata-reglas} destino=/var/lib/suricata/rules
  local forense=/var/log/suricata/argus-reglas.log plantilla v url tmp sha bytes lineas activas
  [ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
  plantilla=$(sr_url_de_fichero "$src/URL") \
    || fallo "$src/URL: hace falta una línea sin comentar https://rules.emergingthreats.net/…%VERSION%….tar.gz. ERROR DE FABRICANTE: avisar a aRGus"
  v=$(sr_version_de "$(suricata -V 2>&1)") || fallo "no saco la versión de 'suricata -V': $(suricata -V 2>&1 | head -1)"
  url=$(sr_url "$plantilla" "$v")
  log "Suricata $v; reglas de $url (plantilla de $src/URL)"
  command -v wget >/dev/null || fallo "no hay wget"
  command -v openssl >/dev/null || fallo "no hay openssl"
  tmp=$(mktemp -d) || fallo "mktemp"
  mkdir -p "$tmp/update/cache" "$tmp/rules" "$tmp/log"
  sr_bajar_comprobado "$url" "$tmp" \
    || { rm -rf "$tmp"; fallo "sin reglas cuyo md5 case con el publicado tras $SR_INTENTOS intentos: no se aplica nada"; }
  sha=$(sr_sha256 "$tmp/reglas.tar.gz"); bytes=$(wc -c < "$tmp/reglas.tar.gz" | tr -d ' ')
  log "tarball: $bytes bytes, md5 $SR_MD5 (el publicado), sha256 $sha"
  cp "$tmp/reglas.tar.gz" "$tmp/update/cache/$(sr_nombre_cache "$url")" || { rm -rf "$tmp"; fallo "cp a la caché"; }
  # --offline: suricata-update toma el tarball de su caché (la de --data-dir) y no va a la red; aplica
  # /etc/suricata/{enable,disable,modify}.conf del admin. --no-test: la prueba la hace este script, con su salida.
  suricata-update --offline --no-reload --no-test --data-dir "$tmp" -o "$tmp/rules" > "$tmp/suricata-update.log" 2>&1 \
    || { sed -n '1,20p' "$tmp/suricata-update.log"; rm -rf "$tmp"; fallo "suricata-update --offline"; }
  grep -q 'Using latest cached version of rule file' "$tmp/suricata-update.log" \
    || { sed -n '1,20p' "$tmp/suricata-update.log"; rm -rf "$tmp"; fallo "suricata-update no tomó el tarball comprobado de su caché"; }
  [ -s "$tmp/rules/suricata.rules" ] || { rm -rf "$tmp"; fallo "suricata-update no escribió suricata.rules"; }
  if ! suricata -T -c /etc/suricata/suricata.yaml -S "$tmp/rules/suricata.rules" -l "$tmp/log" > "$tmp/suricata-T.log" 2>&1; then
    grep -e '^Error' -e 'rules failed' "$tmp/suricata-T.log" | sed -n '1,10p'
    rm -rf "$tmp"; fallo "suricata -T rechaza las reglas: no se aplican"
  fi
  lineas=$(wc -l < "$tmp/rules/suricata.rules" | tr -d ' ')
  activas=$(grep -Ec '^(alert|drop|pass|reject) ' "$tmp/rules/suricata.rules")
  mkdir -p "$destino" /var/log/suricata
  install -m 0644 -o root -g root "$tmp/rules/suricata.rules" "$destino/suricata.rules" || { rm -rf "$tmp"; fallo "install de suricata.rules"; }
  if [ -s "$tmp/rules/classification.config" ]; then
    install -m 0644 -o root -g root "$tmp/rules/classification.config" "$destino/classification.config" \
      || { rm -rf "$tmp"; fallo "install de classification.config"; }
  fi
  rm -rf "$tmp"
  printf '%s url=%s md5=%s sha256=%s bytes=%s lineas=%s activas=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$url" "$SR_MD5" \
    "$sha" "$bytes" "$lineas" "$activas" >> "$forense"
  log "✅ reglas aplicadas en $destino/suricata.rules: $lineas líneas, $activas activas; suricata -T sin fallos; anotado en $forense"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; fi
