#!/usr/bin/env bash
# scripts/terceros/test_lib_cache_fichero.sh — [CACHE-DESCARGAS-D345] tests de cf_sha256, cf_comprobado y
# cf_fichero_obtener (descarga, cache y directo) de scripts/terceros/lib_cache_fichero.sh (Mac, sin VMs ni red: un wget
# de juguete que sirve ficheros de aquí y cuenta las descargas). Cada caso de rechazo se vuelve a correr contra
# funciones que lo aceptan todo, y tiene que fallar ahí: así se ve que el test distingue.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0")
. "$aqui/lib_cache_fichero.sh"

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

# el "mantenedor": https://mantenedor.test/<f> sirve $T/srv/<f>; cada llamada suma una línea a $T/bajadas
mkdir -p "$T/srv"
printf 'tarball bueno\n' > "$T/srv/bueno.tar.gz"
printf 'tarball manipulado\n' > "$T/srv/malo.tar.gz"
BUENO=$(openssl dgst -sha256 "$T/srv/bueno.tar.gz" | sed 's/.* //')
OTRO=$(openssl dgst -sha256 "$T/srv/malo.tar.gz" | sed 's/.* //')
wget() {
  local dest="" url="" a
  while [ $# -gt 0 ]; do
    a=$1; shift
    case "$a" in -O) dest=$1; shift ;; -T|-t) shift ;; -*) ;; *) url=$a ;; esac
  done
  echo "$url" >> "$T/bajadas"
  case "$url" in https://mantenedor.test/*) ;; *) return 4 ;; esac
  [ -f "$T/srv/${url#https://mantenedor.test/}" ] || return 8
  cp "$T/srv/${url#https://mantenedor.test/}" "$dest"
}
U_BUENO=https://mantenedor.test/bueno.tar.gz
U_MALO=https://mantenedor.test/malo.tar.gz
U_NO=https://mantenedor.test/no_existe.tar.gz
N=prod-v1.2.3-linux-amd64.tar.gz
P='prod-v*-linux-amd64.tar.gz'

limpiar() { rm -rf "$T/cache" "$T/bajadas"; cf_borrar_tmp; : > "$T/bajadas"; }
bajadas() { grep -c . "$T/bajadas"; }
obtener() { cf_fichero_obtener "$1" "$N" "$P" "${3:-$BUENO}" "$T/cache" "$2" > "$T/salida" 2>&1; }

sha_igual() { [ "$(cf_sha256 "$1")" = "$2" ]; }
# descarga
d_vacia() { limpiar; obtener descarga "$U_BUENO" && [ "$(bajadas)" = 1 ] && [ "$CF_BAJADO" = 1 ] \
  && [ "$CF_FICHERO" = "$T/cache/$N" ] && cmp -s "$CF_FICHERO" "$T/srv/bueno.tar.gz" && [ -z "$CF_TMP" ] \
  && [ "$(ls -A "$T/cache")" = "$N" ]; }
d_ya_esta() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/bueno.tar.gz" "$T/cache/$N"
  obtener descarga "$U_BUENO" && [ "$(bajadas)" = 0 ] && [ "$CF_BAJADO" = 0 ] && [ "$CF_FICHERO" = "$T/cache/$N" ]; }
d_otro_hash() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/malo.tar.gz" "$T/cache/$N"
  obtener descarga "$U_BUENO" && [ "$(bajadas)" = 1 ] && cmp -s "$T/cache/$N" "$T/srv/bueno.tar.gz"; }
d_otra_version() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/bueno.tar.gz" "$T/cache/prod-v1.2.2-linux-amd64.tar.gz"
  echo deb > "$T/cache/falco_0.43.1_amd64.deb"
  obtener descarga "$U_BUENO" && [ "$(ls -A "$T/cache" | sort | tr '\n' ' ')" = "falco_0.43.1_amd64.deb $N " ]; }
d_enlace() { limpiar; mkdir -p "$T/cache"; ln -s "$T/srv/bueno.tar.gz" "$T/cache/$N"
  obtener descarga "$U_BUENO" && [ "$(bajadas)" = 1 ] && [ ! -L "$T/cache/$N" ] && [ -f "$T/srv/bueno.tar.gz" ]; }
d_malo() { limpiar; obtener descarga "$U_MALO"; }
d_malo_limpio() { limpiar; ! obtener descarga "$U_MALO" && [ -z "$(ls -A "$T/cache")" ] && [ -z "$CF_FICHERO" ]; }
d_no_baja() { limpiar; obtener descarga "$U_NO"; }
d_no_baja_limpio() { limpiar; ! obtener descarga "$U_NO" && [ -z "$(ls -A "$T/cache")" ]; }
# cache
c_bien() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/bueno.tar.gz" "$T/cache/$N"
  obtener cache "$U_BUENO" && [ "$(bajadas)" = 0 ] && [ "$CF_BAJADO" = 0 ] && [ -n "$CF_TMP" ] \
  && [ "$CF_FICHERO" = "$CF_TMP/$N" ] && cmp -s "$CF_FICHERO" "$T/srv/bueno.tar.gz" && [ "$(ls -A "$T/cache")" = "$N" ]; }
c_sin() { limpiar; mkdir -p "$T/cache"; obtener cache "$U_BUENO"; }
c_sin_no_baja() { limpiar; mkdir -p "$T/cache"; ! obtener cache "$U_BUENO" && [ "$(bajadas)" = 0 ] && grep -q 'lo baja el defender' "$T/salida"; }
c_otro_hash() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/malo.tar.gz" "$T/cache/$N"; obtener cache "$U_BUENO"; }
c_otro_hash_intacta() { limpiar; mkdir -p "$T/cache"; cp "$T/srv/malo.tar.gz" "$T/cache/$N"
  ! obtener cache "$U_BUENO" && [ "$(bajadas)" = 0 ] && cmp -s "$T/cache/$N" "$T/srv/malo.tar.gz"; }
c_enlace() { limpiar; mkdir -p "$T/cache"; ln -s "$T/srv/bueno.tar.gz" "$T/cache/$N"; obtener cache "$U_BUENO"; }
# directo
r_bien() { limpiar; obtener directo "$U_BUENO" && [ "$(bajadas)" = 1 ] && [ "$CF_BAJADO" = 1 ] \
  && [ "$CF_FICHERO" = "$CF_TMP/$N" ] && cmp -s "$CF_FICHERO" "$T/srv/bueno.tar.gz" && [ ! -e "$T/cache" ]; }
r_malo() { limpiar; obtener directo "$U_MALO"; }
r_no_baja() { limpiar; obtener directo "$U_NO"; }
# argumentos
a_origen() { limpiar; obtener bajar "$U_BUENO"; }
a_sha_corto() { limpiar; obtener descarga "$U_BUENO" "${BUENO%?}"; }
a_sha_mayus() { limpiar; obtener descarga "$U_BUENO" "$(printf '%s' "$BUENO" | tr 'a-f' 'A-F')"; }
a_http() { limpiar; obtener directo http://mantenedor.test/bueno.tar.gz; }
a_nombre_barra() { limpiar; cf_fichero_obtener descarga ../x.tar.gz "$P" "$BUENO" "$T/cache" "$U_BUENO" > /dev/null 2>&1; }
a_nombre_punto() { limpiar; cf_fichero_obtener descarga .x.tar.gz "$P" "$BUENO" "$T/cache" "$U_BUENO" > /dev/null 2>&1; }
borra_tmp() { limpiar; obtener directo "$U_BUENO" && t=$CF_TMP && cf_borrar_tmp && [ ! -e "$t" ] && [ -z "$CF_TMP" ]; }

los_casos() {
  acepta "cf_sha256 de un fichero" sha_igual "$T/srv/bueno.tar.gz" "$BUENO"
  rechaza "cf_sha256 de otro contenido" sha_igual "$T/srv/malo.tar.gz" "$BUENO"
  acepta "cf_comprobado con el sha256 del repo" cf_comprobado "$T/srv/bueno.tar.gz" "$BUENO"
  rechaza "cf_comprobado con otro sha256" cf_comprobado "$T/srv/malo.tar.gz" "$BUENO"
  rechaza "cf_comprobado de un fichero que no existe" cf_comprobado "$T/no_existe" "$BUENO"
  acepta "descarga, caché vacía: lo baja una vez, comprobado, a la caché" d_vacia
  acepta "descarga, ya en la caché con su sha256: no baja nada" d_ya_esta
  acepta "descarga, en la caché con otro sha256: lo borra y lo baja" d_otro_hash
  acepta "descarga: borra las otras versiones del producto y deja lo demás" d_otra_version
  acepta "descarga: un enlace en la caché no vale, lo cambia por el fichero bajado" d_enlace
  rechaza "descarga: el mantenedor sirve otro contenido" d_malo
  acepta "descarga: con otro contenido no deja nada en la caché (ni .parcial)" d_malo_limpio
  rechaza "descarga: no se puede bajar" d_no_baja
  acepta "descarga: sin bajar no deja nada en la caché" d_no_baja_limpio
  acepta "cache: de la caché, sin bajar, copia comprobada en CF_TMP, caché intacta" c_bien
  rechaza "cache: sin el fichero en la caché" c_sin
  acepta "cache: sin el fichero, no baja nada y dice quién lo baja" c_sin_no_baja
  rechaza "cache: en la caché con otro sha256" c_otro_hash
  acepta "cache: con otro sha256 no baja nada ni toca la caché" c_otro_hash_intacta
  rechaza "cache: un enlace en la caché" c_enlace
  acepta "directo: lo baja una vez a CF_TMP, sin caché" r_bien
  rechaza "directo: el mantenedor sirve otro contenido" r_malo
  rechaza "directo: no se puede bajar" r_no_baja
  rechaza "origen desconocido" a_origen
  rechaza "sha256 esperado corto" a_sha_corto
  rechaza "sha256 esperado en mayúscula" a_sha_mayus
  rechaza "URL http://" a_http
  rechaza "nombre con ../" a_nombre_barra
  rechaza "nombre que empieza por punto" a_nombre_punto
  acepta "cf_borrar_tmp borra CF_TMP" borra_tmp
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos

# Contra funciones que lo aceptan todo, cada rechazo tiene que dar ❌.
cf_sha256() { echo "$BUENO"; }
cf_comprobado() { return 0; }
cf_fichero_obtener() { CF_FICHERO=$5/$2; CF_TMP=""; CF_BAJADO=0; return 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-lib-cache-fichero" || { echo "❌ test-lib-cache-fichero: $total fallos"; exit 1; }
