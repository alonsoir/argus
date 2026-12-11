#!/usr/bin/env bash
# scripts/terceros/test_suricata_reglas_instalar.sh — [SURICATA-REGLAS-D353] tests de las funciones sr_* de
# suricata_reglas_instalar.sh, de provisioning/suricata-reglas/URL y de cómo lo llama el Vagrantfile (Mac, sin VMs ni
# red: un wget de juguete que sirve un "fabricante" de aquí y cuenta las descargas). Valores de referencia medidos
# DAY353 en la VM suricata: Suricata 7.0.10 y el fichero de la caché de suricata-update 1.2.7. Cada caso de rechazo se
# vuelve a correr contra funciones que lo aceptan todo, y tiene que fallar ahí: así se ve que el test distingue.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0")
raiz=$aqui/../..
. "$aqui/suricata_reglas_instalar.sh"
SR_ESPERA_S=0

URL_7010=https://rules.emergingthreats.net/open/suricata-7.0.10/emerging.rules.tar.gz
CACHE_7010=f625293e2432dbf07497d06349de6f0b-emerging.rules.tar.gz   # medido DAY353 en la VM (ls de su caché)
PLANTILLA='https://rules.emergingthreats.net/open/suricata-%VERSION%/emerging.rules.tar.gz'

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

# el "fabricante": https://rules.emergingthreats.net/<ruta> sirve $T/srv/<ruta>; cada llamada suma una línea a
# $T/bajadas. ESCENARIO=cambia: la primera vez que se pide un .md5 se sirve el de otro tarball (ET publicando a la vez).
mkdir -p "$T/srv/open/suricata-9.9.9" "$T/srv/vacio"
printf 'reglas de hoy\n' > "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz"
sr_md5 "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz" > "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"
printf 'reglas de ayer\n' > "$T/otro"
MD5_OTRO=$(sr_md5 "$T/otro")
: > "$T/srv/vacio/emerging.rules.tar.gz"
sr_md5 "$T/srv/vacio/emerging.rules.tar.gz" > "$T/srv/vacio/emerging.rules.tar.gz.md5"
U=https://rules.emergingthreats.net/open/suricata-9.9.9/emerging.rules.tar.gz
U_VACIO=https://rules.emergingthreats.net/vacio/emerging.rules.tar.gz
U_NO=https://rules.emergingthreats.net/no/emerging.rules.tar.gz
ESCENARIO=normal
wget() {
  local dest="" url="" a f
  while [ $# -gt 0 ]; do
    a=$1; shift
    case "$a" in -O) dest=$1; shift ;; -T|-t) shift ;; -*) ;; *) url=$a ;; esac
  done
  echo "$url" >> "$T/bajadas"
  case "$url" in https://rules.emergingthreats.net/*) ;; *) return 4 ;; esac
  f=$T/srv/${url#https://rules.emergingthreats.net/}
  [ -f "$f" ] || return 8
  if [ "$ESCENARIO" = cambia ] && [ "${url%.md5}" != "$url" ] && [ ! -e "$T/ya_cambio" ]; then
    : > "$T/ya_cambio"; echo "$MD5_OTRO" > "$dest"; return 0
  fi
  cp "$f" "$dest"
}
limpiar() { rm -rf "$T/d" "$T/ya_cambio"; mkdir -p "$T/d"; : > "$T/bajadas"; ESCENARIO=normal; }
bajadas() { grep -c . "$T/bajadas"; }
url_fichero() { local o; printf '%s\n' "$1" > "$T/URL"; o=$(sr_url_de_fichero "$T/URL") || return 1; [ "$o" = "$1" ]; }
md5_fichero() { local o; printf '%s' "$1" > "$T/md5"; o=$(sr_md5_publicado "$T/md5") || return 1; [ "$o" = "$(printf '%s' "$1" | tr -d ' \r\n')" ]; }
version_es() { local o; o=$(sr_version_de "$1") || return 1; [ "$o" = "$2" ]; }
nombre_cache_es() { [ "$(sr_nombre_cache "$1")" = "$2" ]; }
cuenta_es() { [ "$(grep -Ec "$2" "$raiz/$1")" = "$3" ]; }
# cuenta_codigo FICHERO PATRON N -> rc 0 si PATRON (ERE) sale en N líneas que no son comentarios de shell
cuenta_codigo() { [ "$(grep -v '^[[:space:]]*#' "$raiz/$1" | grep -Ec "$2")" = "$3" ]; }

b_bueno() { limpiar; sr_bajar_comprobado "$U" "$T/d" && [ "$(bajadas)" = 2 ] \
  && [ "$SR_MD5" = "$(cat "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5")" ] \
  && cmp -s "$T/d/reglas.tar.gz" "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz"; }
b_cambia() { limpiar; ESCENARIO=cambia; sr_bajar_comprobado "$U" "$T/d" && [ "$(bajadas)" = 4 ]; }
b_md5_malo() { limpiar; cp "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5" "$T/md5bueno"
  echo "$MD5_OTRO" > "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"
  sr_bajar_comprobado "$U" "$T/d"; local rc=$?
  cp "$T/md5bueno" "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"
  [ "$rc" = 0 ] && return 0
  [ "$(bajadas)" = 6 ] && [ ! -e "$T/d/reglas.tar.gz" ] && return 1
  return 0; }
b_md5_mal_formado() { limpiar; cp "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5" "$T/md5bueno"
  echo "$(cat "$T/md5bueno")  emerging.rules.tar.gz" > "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"
  sr_bajar_comprobado "$U" "$T/d"; local rc=$?
  cp "$T/md5bueno" "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"; return $rc; }
b_sin_md5() { limpiar; mv "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5" "$T/md5bueno"
  sr_bajar_comprobado "$U" "$T/d"; local rc=$?
  mv "$T/md5bueno" "$T/srv/open/suricata-9.9.9/emerging.rules.tar.gz.md5"; return $rc; }
b_no_existe() { limpiar; sr_bajar_comprobado "$U_NO" "$T/d"; }
b_vacio() { limpiar; sr_bajar_comprobado "$U_VACIO" "$T/d"; }
b_http() { limpiar; sr_bajar_comprobado "http://rules.emergingthreats.net/open/suricata-9.9.9/emerging.rules.tar.gz" "$T/d"; local rc=$?
  [ "$(bajadas)" = 0 ] || return 0; return $rc; }

los_casos() {
  acepta "URL: la del repo es la plantilla de suricata-update 1.2.7" \
    eval '[ "$(sr_url_de_fichero "$raiz/provisioning/suricata-reglas/URL")" = "$PLANTILLA" ]'
  acepta "URL: plantilla válida" url_fichero "$PLANTILLA"
  rechaza "URL: http://" url_fichero 'http://rules.emergingthreats.net/open/suricata-%VERSION%/emerging.rules.tar.gz'
  rechaza "URL: otro dominio" url_fichero 'https://rules.emergingthreats.net.otro.test/open/suricata-%VERSION%/emerging.rules.tar.gz'
  rechaza "URL: otro sitio" url_fichero 'https://espejo.test/open/suricata-%VERSION%/emerging.rules.tar.gz'
  rechaza "URL: sin %VERSION%" url_fichero 'https://rules.emergingthreats.net/open/suricata-7.0.10/emerging.rules.tar.gz'
  rechaza "URL: dos %VERSION%" url_fichero 'https://rules.emergingthreats.net/open/suricata-%VERSION%/%VERSION%.rules.tar.gz'
  rechaza "URL: no acaba en .tar.gz" url_fichero 'https://rules.emergingthreats.net/open/suricata-%VERSION%/emerging.rules.zip'
  rechaza "URL: con un espacio" url_fichero 'https://rules.emergingthreats.net/open/suricata-%VERSION%/emerging rules.tar.gz'
  rechaza "URL: dos líneas" url_fichero "$PLANTILLA
$PLANTILLA"
  acepta "versión: la de suricata -V medida DAY353" version_es 'This is Suricata version 7.0.10 RELEASE' 7.0.10
  rechaza "versión: X.Y" version_es 'This is Suricata version 7.0 RELEASE' 7.0
  rechaza "versión: otra salida" version_es 'Suricata 7.0.10' 7.0.10
  rechaza "versión: vacía" version_es '' ''
  acepta "url: plantilla + 7.0.10" eval '[ "$(sr_url "$PLANTILLA" 7.0.10)" = "$URL_7010" ]'
  acepta "caché: el nombre medido DAY353 para 7.0.10" nombre_cache_es "$URL_7010" "$CACHE_7010"
  rechaza "caché: otra versión no da ese nombre" nombre_cache_es "$(sr_url "$PLANTILLA" 7.0.9)" "$CACHE_7010"
  acepta "md5 publicado: 32 hex con salto de línea" md5_fichero 'a68294f7b74a3af9a40a190ce25f7be3
'
  rechaza "md5 publicado: mayúsculas" md5_fichero 'A68294F7B74A3AF9A40A190CE25F7BE3'
  rechaza "md5 publicado: 31 hex" md5_fichero 'a68294f7b74a3af9a40a190ce25f7be'
  rechaza "md5 publicado: dos líneas" md5_fichero 'a68294f7b74a3af9a40a190ce25f7be3
a68294f7b74a3af9a40a190ce25f7be3'
  rechaza "md5 publicado: vacío" md5_fichero ''
  acepta "descarga: md5 igual al publicado, 2 descargas" b_bueno
  acepta "descarga: ET publica entre tarball y .md5; el 2.º intento casa (4 descargas)" b_cambia
  rechaza "descarga: md5 distinto en los 3 intentos (6 descargas, nada se queda)" b_md5_malo
  rechaza "descarga: .md5 con nombre de fichero detrás" b_md5_mal_formado
  rechaza "descarga: sin .md5" b_sin_md5
  rechaza "descarga: no existe" b_no_existe
  rechaza "descarga: tarball vacío con su md5" b_vacio
  rechaza "descarga: http:// (sin bajar nada)" b_http
  acepta "Vagrantfile: install-suricata llama a suricata_reglas_instalar.sh una vez" \
    cuenta_es Vagrantfile '^      bash /vagrant/scripts/terceros/suricata_reglas_instalar\.sh \|\| \{ echo "❌ reglas de Suricata"; exit 1; \}$' 1
  acepta "Vagrantfile: ningún suricata-update suelto (solo su paquete de apt)" cuenta_codigo Vagrantfile '^[[:space:]]*suricata-update' 0
  acepta "Vagrantfile: suricata-update, solo en el apt-get install (fuera de comentarios)" cuenta_codigo Vagrantfile 'suricata-update' 1
  acepta "Vagrantfile: ese apt-get install es el de Suricata" cuenta_codigo Vagrantfile '^      apt-get install -y suricata suricata-update ' 1
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos

# Contra funciones que lo aceptan todo, cada rechazo tiene que dar ❌.
sr_url_de_fichero() { grep -v "^#" "$1"; }
sr_version_de() { printf '%s\n' "$1" | grep -o '[0-9][0-9.]*' | sed -n '1p'; [ -n "$1" ] || echo ''; }
sr_md5_publicado() { tr -d ' \r\n' < "$1"; echo; }
sr_nombre_cache() { printf '%s\n' "$CACHE_7010"; }
sr_bajar_comprobado() { mkdir -p "$2"; : > "$2/reglas.tar.gz"; SR_MD5=x; return 0; }
bajadas() { echo 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-suricata-reglas-instalar" || { echo "❌ test-suricata-reglas-instalar: $total fallos"; exit 1; }
