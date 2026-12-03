#!/usr/bin/env bash
# scripts/terceros/etcd_instalar.sh — [TERCEROS-ETCD-D334] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001, lente etcd: el
# binario oficial de etcd (etcd-io, releases de GitHub) para Linux amd64, comprobado con el SHA256 que publica el
# proyecto en el SHA256SUMS de la release. Se ejecuta EN cada nodo del plano de control (control-1/2/3), como root:
# aprovisionador etcd-install del Vagrantfile ([ETCD-CLUSTER-D324]). Lee de provisioning/etcd/:
#   VERSION  versión exacta, X.Y.Z, sin v (p. ej. 3.6.16)
#   SHA256   SHA256 del tarball (64 hex en minúscula), una línea sin comentar
# Sin defecto: mal o ausente, para (error de fabricante: el lab lo ve antes que nadie).
# Antes (hasta DAY333): versión y sha256 escritos en el heredoc ETCD_INSTALL del Vagrantfile y la descarga con curl.
# Ahora todo en provisioning/etcd/ y la descarga con wget, como los demás de scripts/terceros/ (ONNX Runtime,
# libsodium). etcd no publica firma de sus binarios (medido DAY333): manda el SHA256.
# Del tarball solo se sacan etcd, etcdctl y etcdutl (por nombre exacto: nada fuera del directorio temporal), a
# /usr/local/bin. La configuración, la unidad, el arranque del clúster y el RBAC no son de aquí: make etcd-cluster-deploy.
# Idempotente: si la marca /usr/local/lib/argus-etcd.sha256 dice este SHA256 y los tres binarios dicen esta versión, no
# baja nada. Las funciones etcd_* no tocan el sistema (las prueba scripts/terceros/test_etcd_instalar.sh en el Mac).
# Uso: etcd_instalar.sh ORIGEN [NOTA]
#   ORIGEN  de dónde sale el tarball ([CACHE-DESCARGAS-D345] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, cf_fichero_obtener de
#           scripts/terceros/lib_cache_fichero.sh; decisión de Alonso DAY345: lo baja el defender, como Vault):
#           descarga  en el defender, que no usa etcd: solo lo deja comprobado en la caché dist/vendor/ (el EMECAS la
#                     vacía al empezar) y no instala nada. Solo con argus_lab_cache_descargas encendido.
#           cache     en los nodos de control con la caché encendida (all.yml): de dist/vendor/; sin él, FALLA.
#           directo   en los nodos con la caché apagada: cada nodo lo baja de las releases de etcd-io.
#           Medido DAY345 en el EMECAS verde de DAY344: 3 descargas por corrida, una por nodo.
#   NOTA    línea para el log: el valor aplicado de argus_lab_cache_descargas y de dónde sale (la pone el Vagrantfile).
set -u
LC_ALL=C; export LC_ALL
log() { echo "[TERCEROS-ETCD] $*"; }
fallo() { echo "[TERCEROS-ETCD] FALLA: $*"; exit 1; }

# etcd_version_valida VERSION -> rc 0 si es X.Y.Z (la cadena entera: un salto de línea dentro también es error)
etcd_version_valida() {
  [[ "$1" =~ ^[0-9]{1,3}[.][0-9]{1,3}[.][0-9]{1,3}$ ]]
}

# etcd_sha256_de_fichero FICHERO -> la única línea sin comentar, si son 64 hex en minúscula; rc 1 si no
etcd_sha256_de_fichero() {
  local s
  s=$(grep -v '^#' "$1" 2>/dev/null | tr -d ' \t\r' | grep -v '^$')
  [ "$(printf '%s\n' "$s" | grep -c .)" = 1 ] || return 1
  printf '%s\n' "$s" | grep -Eqx '[0-9a-f]{64}' || return 1
  printf '%s\n' "$s"
}

# etcd_origen_valido ORIGEN -> rc 0 si es descarga, cache o directo
etcd_origen_valido() {
  case "$1" in
    descarga|cache|directo) return 0 ;;
  esac
  return 1
}

# etcd_nombre VERSION -> nombre del tarball y del directorio de dentro, sin .tar.gz
etcd_nombre() { printf 'etcd-v%s-linux-amd64\n' "$1"; }

# etcd_url VERSION -> URL del tarball en las releases oficiales
etcd_url() { printf 'https://github.com/etcd-io/etcd/releases/download/v%s/%s.tar.gz\n' "$1" "$(etcd_nombre "$1")"; }

# etcd_binario_cuadra VERSION LINEA -> rc 0 si LINEA (la primera de `etcd --version`, `etcdctl version` o
# `etcdutl version`) es exactamente "<etcd|etcdctl|etcdutl> version: VERSION" (mayúsculas o minúsculas en Version)
etcd_binario_cuadra() {
  case "$2" in
    "etcd Version: $1"|"etcdctl version: $1"|"etcdutl version: $1") return 0 ;;
  esac
  return 1
}

# etcd_extraer TGZ VERSION DESTINO -> deja DESTINO/etcd, DESTINO/etcdctl y DESTINO/etcdutl; nada más del tarball y
# nunca fuera de DESTINO (se piden los tres miembros por nombre exacto). rc 1 si falta alguno o no es un tar.gz.
etcd_extraer() {
  local n b
  n=$(etcd_nombre "$2")
  mkdir -p "$3/x" || return 1
  tar -xzf "$1" -C "$3/x" "$n/etcd" "$n/etcdctl" "$n/etcdutl" 2>/dev/null || return 1
  for b in etcd etcdctl etcdutl; do
    [ -f "$3/x/$n/$b" ] && [ ! -L "$3/x/$n/$b" ] || return 1
    mv "$3/x/$n/$b" "$3/$b" || return 1
  done
  rm -rf "$3/x"
}

# etcd_instalado_cuadra VERSION DIR -> rc 0 si DIR/etcd, DIR/etcdctl y DIR/etcdutl dicen esa versión
etcd_instalado_cuadra() {
  [ -x "$2/etcd" ] && [ -x "$2/etcdctl" ] && [ -x "$2/etcdutl" ] || return 1
  etcd_binario_cuadra "$1" "$("$2/etcd" --version 2>&1 | head -1)" \
    && etcd_binario_cuadra "$1" "$("$2/etcdctl" version 2>&1 | head -1)" \
    && etcd_binario_cuadra "$1" "$("$2/etcdutl" version 2>&1 | head -1)"
}

main() {
  local origen=${1:-} nota=${2:-} src=${ETCD_SRC:-/vagrant/provisioning/etcd} cache=${ETCD_CACHE:-/vagrant/dist/vendor}
  local lib v sha url tmp b marca=/usr/local/lib/argus-etcd.sha256
  lib=$(dirname "${BASH_SOURCE[0]}")/lib_cache_fichero.sh
  [ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
  etcd_origen_valido "$origen" \
    || fallo "origen del tarball '$origen' (descarga en el defender; cache o directo en los nodos de control, según argus_lab_cache_descargas)"
  v=$(tr -d '[:space:]' < "$src/VERSION" 2>/dev/null)
  etcd_version_valida "$v" || fallo "$src/VERSION: '$v' mal formado (X.Y.Z, sin v: p. ej. 3.6.16). ERROR DE FABRICANTE: avisar a aRGus"
  sha=$(etcd_sha256_de_fichero "$src/SHA256") || fallo "$src/SHA256: hace falta una línea sin comentar de 64 hexadecimales en minúscula. ERROR DE FABRICANTE: avisar a aRGus"
  log "versión $v y SHA256 ${sha:0:16}... (de $src)"
  log "origen del tarball: $origen; caché $cache"
  [ -z "$nota" ] || log "$nota"
  [ -r "$lib" ] || fallo "no leo $lib"
  # shellcheck source=lib_cache_fichero.sh
  . "$lib"
  # El defender consigue el tarball siempre (la caché sirve a los nodos); un nodo, solo si hay que instalar.
  if [ "$origen" != descarga ] && [ "$(cat "$marca" 2>/dev/null)" = "$sha" ] && etcd_instalado_cuadra "$v" /usr/local/bin; then
    log "✅ etcd $v ya instalado (marca $marca)"; return 0
  fi
  if [ "$origen" != cache ]; then
    command -v wget >/dev/null || { apt-get update -qq && apt-get install -y wget >/dev/null; } || fallo "no hay wget ni se pudo instalar"
  fi
  url=$(etcd_url "$v")
  cf_fichero_obtener "$origen" "$(etcd_nombre "$v").tar.gz" 'etcd-v*-linux-amd64.tar.gz' "$sha" "$cache" "$url" \
    || { cf_borrar_tmp; fallo "sin tarball de etcd $v comprobado con $src/SHA256 (origen $origen): no se instala"; }
  if [ "$CF_BAJADO" = 1 ]; then
    log "tarball bajado y comprobado: $(stat -c %s "$CF_FICHERO") bytes, SHA256 igual al de $src/SHA256"
  else
    log "tarball de la caché $cache, comprobado: $(stat -c %s "$CF_FICHERO") bytes, SHA256 igual al de $src/SHA256"
  fi
  if [ "$origen" = descarga ]; then
    cf_borrar_tmp
    log "✅ etcd $v en la caché $cache para los nodos de control (aquí no se instala: el defender no usa etcd)"; return 0
  fi
  tmp=$(mktemp -d)
  etcd_extraer "$CF_FICHERO" "$v" "$tmp/b" || { rm -rf "$tmp"; cf_borrar_tmp; fallo "no se pudieron sacar etcd, etcdctl y etcdutl del tarball"; }
  cf_borrar_tmp
  chmod 0755 "$tmp/b/etcd" "$tmp/b/etcdctl" "$tmp/b/etcdutl"
  etcd_instalado_cuadra "$v" "$tmp/b" || { rm -rf "$tmp"; fallo "los binarios del tarball no dicen la versión $v"; }
  for b in etcd etcdctl etcdutl; do install -m 0755 -o root -g root "$tmp/b/$b" "/usr/local/bin/$b"; done
  rm -rf "$tmp"
  printf '%s\n' "$sha" > "$marca"
  etcd_instalado_cuadra "$v" /usr/local/bin || fallo "tras instalar, /usr/local/bin no dice la versión $v"
  log "✅ $(/usr/local/bin/etcd --version | head -1) (etcd-io, SHA256 de $src/SHA256 comprobado) en /usr/local/bin"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; fi
