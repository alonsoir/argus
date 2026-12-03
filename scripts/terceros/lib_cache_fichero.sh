#!/usr/bin/env bash
# scripts/terceros/lib_cache_fichero.sh — [CACHE-DESCARGAS-D345] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001: el equivalente de
# ao_deb_obtener (scripts/vigilancia/lib_apt_oficial.sh) para los ficheros de terceros que no son .deb ni llegan por apt
# (hoy: el tarball de etcd). Una descarga por corrida: el defender lo baja de su mantenedor a la caché dist/vendor/ (el
# EMECAS la vacía al empezar) y las demás VMs lo toman de ahí. Venga de donde venga, cada VM comprueba el sha256 que
# trae el repo (provisioning/<producto>/SHA256) antes de usarlo. Se carga con «.»; no toca nada al cargarse.
# Medido DAY345 en el EMECAS verde de DAY344 (emecas_20261202_080620.log): el tarball de etcd se bajaba 3 veces, una
# por nodo de control.
# Las funciones cf_* las prueba scripts/terceros/test_lib_cache_fichero.sh (Mac, sin VMs ni red: wget de juguete).

# cf_sha256 FICHERO -> SHA256 en hex (portátil: openssl de Debian y LibreSSL del Mac)
cf_sha256() { openssl dgst -sha256 "$1" 2>/dev/null | sed 's/.* //'; }

# cf_comprobado FICHERO ESPERADO -> rc 0 si FICHERO es un fichero normal (no un enlace) con ese sha256
cf_comprobado() {
  local f=$1 quiero=$2 tengo
  { [ -f "$f" ] && [ ! -L "$f" ]; } || { echo "[CACHE-FICHERO] FALLA: no existe $f o no es un fichero normal"; return 1; }
  tengo=$(cf_sha256 "$f")
  if [ "$tengo" = "$quiero" ]; then
    echo "[CACHE-FICHERO] $(basename "$f"): sha256 $tengo, el del repo"; return 0
  fi
  echo "[CACHE-FICHERO] FALLA: $(basename "$f"): sha256 ${tengo:-?}; el repo exige $quiero"; return 1
}

# cf_bajar URL DESTINO -> wget del mantenedor, solo https, 60 s por intento y 3 intentos
cf_bajar() { wget -q --https-only -T 60 -t 3 -O "$2" "$1"; }

# cf_fichero_obtener ORIGEN NOMBRE PATRON ESPERADO CACHE URL — deja en CF_FICHERO la ruta absoluta de NOMBRE ya
# comprobado con ESPERADO (64 hex en minúscula), o devuelve 1 con CF_FICHERO vacío. CF_BAJADO=1 si se bajó del
# mantenedor en esta llamada. CF_TMP: directorio temporal que borra quien llama (cf_borrar_tmp), si no está vacío.
# PATRON (glob de find) nombra las demás versiones del mismo producto en la caché.
#   descarga  (el defender) CACHE es la caché: si ya tiene NOMBRE con ESPERADO, se usa sin bajar nada; si no, se baja
#             de URL a CACHE (a un .parcial que solo se renombra comprobado). Uno con otro hash se borra; los que casan
#             con PATRON y no son NOMBRE, también.
#   cache     solo de CACHE, sin tocarla: se copia a CF_TMP y se comprueba la copia (lo que se usa es lo comprobado).
#             Sin NOMBRE, o con otro hash, FALLA: no se baja (una sola VM descarga).
#   directo   se baja de URL a CF_TMP.
cf_fichero_obtener() {
  local origen=$1 nombre=$2 patron=$3 quiero=$4 cache=$5 url=$6 parcial
  CF_FICHERO=""; CF_TMP=""; CF_BAJADO=0
  [[ "$quiero" =~ ^[0-9a-f]{64}$ ]] || { echo "[CACHE-FICHERO] FALLA: sha256 esperado de $nombre mal formado ('$quiero'; 64 hexadecimales en minúscula)"; return 1; }
  [[ "$nombre" =~ ^[A-Za-z0-9][A-Za-z0-9._+-]*$ ]] || { echo "[CACHE-FICHERO] FALLA: nombre '$nombre' mal formado (sin / ni . al principio)"; return 1; }
  case "$url" in https://*) ;; *) echo "[CACHE-FICHERO] FALLA: '$url' no es https://"; return 1 ;; esac
  case "$origen" in
    descarga)
      mkdir -p "$cache" || { echo "[CACHE-FICHERO] FALLA: no puedo crear la caché $cache"; return 1; }
      find "$cache" -maxdepth 1 -name "$patron" ! -name "$nombre" -print -delete
      if [ -e "$cache/$nombre" ] || [ -L "$cache/$nombre" ]; then
        if cf_comprobado "$cache/$nombre" "$quiero"; then
          CF_FICHERO=$cache/$nombre; echo "[CACHE-FICHERO] $nombre: de la caché $cache (no se baja)"; return 0
        fi
        rm -f "$cache/$nombre"; echo "[CACHE-FICHERO] $nombre de la caché con otro sha256: borrado; se baja del mantenedor"
      fi
      parcial="$cache/.$nombre.parcial"
      rm -f "$parcial"
      cf_bajar "$url" "$parcial" || { rm -f "$parcial"; echo "[CACHE-FICHERO] FALLA: no se pudo bajar $url"; return 1; }
      cf_comprobado "$parcial" "$quiero" || { rm -f "$parcial"; return 1; }
      mv -f "$parcial" "$cache/$nombre" || { rm -f "$parcial"; echo "[CACHE-FICHERO] FALLA: mv a $cache/$nombre"; return 1; }
      CF_FICHERO=$cache/$nombre; CF_BAJADO=1; echo "[CACHE-FICHERO] $nombre: bajado del mantenedor a la caché $cache"
      ;;
    cache)
      { [ -f "$cache/$nombre" ] && [ ! -L "$cache/$nombre" ]; } || {
        echo "[CACHE-FICHERO] FALLA: caché de descargas encendida (argus_lab_cache_descargas) y sin $nombre en $cache: lo baja el defender (vagrant provision defender) o se apaga la caché en ansible/inventory/group_vars/all.yml"
        return 1; }
      CF_TMP=$(mktemp -d) || { CF_TMP=""; echo "[CACHE-FICHERO] FALLA: mktemp"; return 1; }
      cp "$cache/$nombre" "$CF_TMP/$nombre" || { echo "[CACHE-FICHERO] FALLA: no se pudo copiar $cache/$nombre"; return 1; }
      cf_comprobado "$CF_TMP/$nombre" "$quiero" || return 1
      CF_FICHERO=$CF_TMP/$nombre; echo "[CACHE-FICHERO] $nombre: de la caché $cache (no se baja)"
      ;;
    directo)
      CF_TMP=$(mktemp -d) || { CF_TMP=""; echo "[CACHE-FICHERO] FALLA: mktemp"; return 1; }
      cf_bajar "$url" "$CF_TMP/$nombre" || { echo "[CACHE-FICHERO] FALLA: no se pudo bajar $url"; return 1; }
      cf_comprobado "$CF_TMP/$nombre" "$quiero" || return 1
      CF_FICHERO=$CF_TMP/$nombre; CF_BAJADO=1; echo "[CACHE-FICHERO] $nombre: bajado del mantenedor (sin caché)"
      ;;
    *) echo "[CACHE-FICHERO] FALLA: origen '$origen' (descarga, cache o directo)"; return 1 ;;
  esac
}

# cf_borrar_tmp — borra CF_TMP si lo hay
cf_borrar_tmp() { [ -z "${CF_TMP:-}" ] || rm -rf "$CF_TMP"; CF_TMP=""; }
