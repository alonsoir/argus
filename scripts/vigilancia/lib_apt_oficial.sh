# scripts/vigilancia/lib_apt_oficial.sh — [VIGILANCIA-D321] repositorio apt firmado del mantenedor oficial, con su clave
# comprobada por huella. Se carga con `source` (wazuh_agente_instalar.sh, falco_instalar.sh, aprovisionador
# install-wazuh del Vagrantfile). Todo el software de terceros sale de su mantenedor: apt comprueba la firma de cada
# paquete con esta clave, y la clave solo se instala si TODAS sus claves principales están en el fichero de huellas
# del repo (provisioning/<producto>/CLAVE). Una clave que no está, o una descarga que no es una clave, para la
# instalación: nunca se instala "lo que venga".
#
# repo_oficial NOMBRE URL_CLAVE FICHERO_HUELLAS URL_REPO "SUITE COMPONENTES"
#   deja /usr/share/keyrings/NOMBRE.gpg y /etc/apt/sources.list.d/NOMBRE.list (deb [signed-by=...] URL_REPO SUITE ...)
#   y devuelve 0; con cualquier fallo, devuelve 1 sin tocar lo que hubiera. Otra entrada de sources.list.d que apunte
#   al mismo URL_REPO (otro signed-by daría "Conflicting values set for option Signed-By" a apt) también es fallo:
#   se avisa con su nombre, no se borra.
repo_oficial() {
  local nombre=$1 url_clave=$2 huellas=$3 url_repo=$4 suite=$5
  local anillo=/usr/share/keyrings/$nombre.gpg lista=/etc/apt/sources.list.d/$nombre.list
  local tmp f tengo quiero otros
  [[ "$nombre" =~ ^[a-z0-9-]{1,64}$ ]] || { echo "[APT-OFICIAL] FALLA: nombre '$nombre' mal formado"; return 1; }
  [ -r "$huellas" ] || { echo "[APT-OFICIAL] FALLA: no leo $huellas"; return 1; }
  quiero=$(grep -v '^#' "$huellas" | tr -d ' \t' | grep -E '^[0-9A-F]{40}$' | sort -u)
  [ -n "$quiero" ] || { echo "[APT-OFICIAL] FALLA: $huellas sin huellas (40 hexadecimales en mayúscula, una por línea)"; return 1; }
  for c in curl gpg; do
    command -v "$c" >/dev/null || { apt-get update -qq && apt-get install -y curl gnupg >/dev/null; break; }
  done
  otros=$(grep -lsF "$url_repo" /etc/apt/sources.list /etc/apt/sources.list.d/*.list /etc/apt/sources.list.d/*.sources 2>/dev/null | grep -vxF "$lista")
  [ -z "$otros" ] || { echo "[APT-OFICIAL] FALLA: $url_repo ya está en $otros (revisarlo a mano; no se borra)"; return 1; }
  tmp=$(mktemp -d)
  if ! curl -fsSL --proto '=https' --tlsv1.2 -m 60 "$url_clave" -o "$tmp/clave"; then
    rm -rf "$tmp"; echo "[APT-OFICIAL] FALLA: no se pudo descargar $url_clave"; return 1
  fi
  tengo=$(gpg --show-keys --with-colons "$tmp/clave" 2>/dev/null \
            | awk -F: '$1 == "pub" {p = 1; next} p && $1 == "fpr" {print $10; p = 0}' | sort -u)
  if [ -z "$tengo" ]; then rm -rf "$tmp"; echo "[APT-OFICIAL] FALLA: $url_clave no contiene ninguna clave"; return 1; fi
  for f in $tengo; do
    if ! grep -qxF "$f" <<< "$quiero"; then
      rm -rf "$tmp"; echo "[APT-OFICIAL] FALLA: $url_clave trae la clave $f, que no está en $huellas"; return 1
    fi
  done
  gpg --dearmor < "$tmp/clave" > "$tmp/anillo" || { rm -rf "$tmp"; echo "[APT-OFICIAL] FALLA: gpg --dearmor"; return 1; }
  echo "deb [signed-by=$anillo] $url_repo $suite" > "$tmp/lista"
  cmp -s "$tmp/anillo" "$anillo" || install -m 0644 -o root -g root "$tmp/anillo" "$anillo"
  cmp -s "$tmp/lista" "$lista" || install -m 0644 -o root -g root "$tmp/lista" "$lista"
  rm -rf "$tmp"
  echo "[APT-OFICIAL] $nombre: clave $(echo $tengo) (en $huellas) -> $anillo; $(cat "$lista")"
}

# instalar_fijado PAQUETE VERSION — instala exactamente esa versión desde los repos configurados y la deja en hold.
# Devuelve 0 si al final está esa versión; 1 si no. Las variables de entorno del paquete (WAZUH_MANAGER, FALCO_*) las
# pone quien llama.
instalar_fijado() {
  local paquete=$1 version=$2 got
  ao_version_visible "$paquete" "$version" \
    || { echo "[APT-OFICIAL] FALLA: $paquete $version no está en los índices de apt (¿repositorio no disponible o versión retirada?)"; return 1; }
  apt-mark unhold "$paquete" >/dev/null 2>&1 || true
  DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades "$paquete=$version" \
    || { echo "[APT-OFICIAL] FALLA: apt-get install $paquete=$version"; return 1; }
  apt-mark hold "$paquete" >/dev/null
  got=$(dpkg-query -W -f='${Version}' "$paquete" 2>/dev/null)
  [ "$got" = "$version" ] || { echo "[APT-OFICIAL] FALLA: instalado $paquete '$got', se exige '$version'"; return 1; }
  echo "[APT-OFICIAL] $paquete $got instalado y fijado (apt-mark hold)"
}

# [APT-REINTENTO-D336] DEBT-APT-OFICIAL-UPDATE-SIN-REINTENTO-001. Medido DAY336 (apt 2.6.2): con un repositorio caído,
# `apt-get update` escribe «W: Failed to fetch» y sale con 0, y el fallo aparecía después como «Unable to locate
# package»; con --error-on=any sale con 100. Los repositorios oficiales se actualizan con actualizar_indices, que
# reintenta con las esperas de provisioning/apt-oficial/ESPERAS_S.
AO_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
AO_ESPERAS_DEFECTO="30 60"

# ao_esperas FICHERO — escribe en la salida las esperas validadas; en la de errores, de dónde salen. Ausente o mal
# formado: AO_ESPERAS_DEFECTO, con aviso.
ao_esperas() {
  local f=$1 v n=0 e malo=""
  if [ ! -r "$f" ]; then
    echo "[APT-OFICIAL] AVISO: no leo $f; esperas por defecto: $AO_ESPERAS_DEFECTO s" >&2
    echo "$AO_ESPERAS_DEFECTO"; return 0
  fi
  v=$(grep -v '^[[:space:]]*#' "$f" | tr '\n\t' '  ')
  for e in $v; do
    n=$((n + 1))
    case "$e" in ''|*[!0-9]*) malo="'$e' no es un entero"; break ;; esac
    [ "${#e}" -le 3 ] && [ "$e" -le 600 ] || { malo="'$e' fuera de 0..600"; break; }
  done
  if [ -z "$malo" ] && { [ "$n" -lt 1 ] || [ "$n" -gt 5 ]; }; then malo="$n esperas (de 1 a 5)"; fi
  if [ -n "$malo" ]; then
    echo "[APT-OFICIAL] AVISO: $f mal formado ($malo; enteros de 0 a 600, de 1 a 5); esperas por defecto: $AO_ESPERAS_DEFECTO s" >&2
    echo "$AO_ESPERAS_DEFECTO"; return 0
  fi
  echo "[APT-OFICIAL] esperas entre intentos de apt-get update: $(echo $v) s (de $f)" >&2
  echo $v
}

# actualizar_indices — apt-get update -qq --error-on=any, con reintentos. Devuelve 0 si algún intento sale bien; 1 si
# fallan todos, con las líneas de error de apt en el log.
actualizar_indices() {
  local esperas e i=0 n salida
  esperas=$(ao_esperas "${APT_OFICIAL_ESPERAS:-$AO_DIR/../../provisioning/apt-oficial/ESPERAS_S}")
  n=0; for e in $esperas -; do n=$((n + 1)); done
  for e in $esperas -; do
    i=$((i + 1))
    if salida=$(apt-get update -qq --error-on=any 2>&1); then
      [ "$i" = 1 ] || echo "[APT-OFICIAL] apt-get update bien al intento $i de $n"
      return 0
    fi
    echo "[APT-OFICIAL] apt-get update, intento $i de $n, falla: $(printf '%s\n' "$salida" | grep -E '^(E|W): ' | grep -v 'Some index files' | head -3 | tr '\n' ' ')"
    [ "$e" = - ] || sleep "$e"
  done
  echo "[APT-OFICIAL] FALLA: apt-get update sin éxito en $n intentos (repositorio no disponible)"
  return 1
}

# ao_version_visible PAQUETE VERSION — 0 si esa versión exacta está en los índices de apt (apt-cache madison).
ao_version_visible() {
  apt-cache madison "$1" 2>/dev/null | awk -F'|' -v v="$2" '{gsub(/[ \t]/, "", $2)} $2 == v {f = 1} END {exit !f}'
}

# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY341): el .deb de un tercero se baja
# UNA vez por corrida, en el defender, a la caché (dist/vendor/, por /vagrant), se comprueba con el sha256 del repo
# (provisioning/<producto>/SHA256) y se instala desde el fichero. Con argus_lab_cache_descargas encendido (all.yml) las
# demás VMs lo toman de la caché; apagado, cada una lo baja de su mantenedor. La caché solo transporta: la autoridad es
# el hash del repo, comprobado en CADA VM antes de instalar. Versiones sin época y paquetes amd64 (el laboratorio).

# ao_sha256_esperado FICHERO NOMBRE — escribe el sha256 de NOMBRE según FICHERO (líneas "<64 hex>  <nombre>"; # es
# comentario). Devuelve 1 si no hay exactamente una línea para NOMBRE o si su hash no son 64 hexadecimales en minúscula.
ao_sha256_esperado() {
  local f=$1 nombre=$2 h n
  [ -r "$f" ] || { echo "[APT-OFICIAL] FALLA: no leo $f" >&2; return 1; }
  h=$(grep -v '^[[:space:]]*#' "$f" | awk -v n="$nombre" 'NF == 2 && $2 == n {print $1}')
  n=$(printf '%s' "$h" | grep -c .)
  [ "$n" = 1 ] || { echo "[APT-OFICIAL] FALLA: $f tiene $n líneas para $nombre (se exige 1: \"<sha256>  $nombre\")" >&2; return 1; }
  [[ "$h" =~ ^[0-9a-f]{64}$ ]] || { echo "[APT-OFICIAL] FALLA: $f: sha256 de $nombre mal formado ('$h'; 64 hexadecimales en minúscula)" >&2; return 1; }
  echo "$h"
}

# ao_deb_comprobado DEB ESPERADO — 0 si el sha256 de DEB es ESPERADO; 1 si no existe o es otro.
ao_deb_comprobado() {
  local deb=$1 quiero=$2 tengo
  [ -f "$deb" ] || { echo "[APT-OFICIAL] FALLA: no existe $deb"; return 1; }
  tengo=$(sha256sum "$deb" | awk '{print $1}')
  if [ "$tengo" = "$quiero" ]; then
    echo "[APT-OFICIAL] $(basename "$deb"): sha256 $tengo, el del repo"; return 0
  fi
  echo "[APT-OFICIAL] FALLA: $(basename "$deb"): sha256 ${tengo:-?}; el repo exige $quiero"; return 1
}

# ao_descargar_fijado PAQUETE VERSION DIR — apt-get download de esa versión exacta a DIR (índices ya al día).
ao_descargar_fijado() {
  local paquete=$1 version=$2 dir=$3
  ao_version_visible "$paquete" "$version" \
    || { echo "[APT-OFICIAL] FALLA: $paquete $version no está en los índices de apt (¿repositorio no disponible o versión retirada?)"; return 1; }
  (cd "$dir" && apt-get download "$paquete=$version") \
    || { echo "[APT-OFICIAL] FALLA: apt-get download $paquete=$version en $dir"; return 1; }
}

# ao_deb_obtener ORIGEN PAQUETE VERSION FICHERO_SHA256 CACHE PREPARAR — deja en AO_DEB la ruta absoluta de
# <PAQUETE>_<VERSION>_amd64.deb ya comprobado con FICHERO_SHA256, o devuelve 1 con AO_DEB vacío. PREPARAR es una función
# de quien llama que pone el repositorio oficial y actualiza los índices; solo se llama si hay que bajar el fichero.
#   descarga  (el defender) CACHE es la caché: si ya tiene el .deb y su hash es el del repo, se usa sin bajar nada; si
#             no, se baja ahí del mantenedor (el EMECAS vacía dist/vendor/ al empezar: una descarga por corrida). Un .deb
#             con otro hash se borra; los del paquete de otra versión, también.
#   cache     solo de CACHE, sin tocarla. Sin el .deb, o con otro hash, FALLA: no se baja (una sola VM descarga).
#   directo   se baja a un directorio temporal, AO_DEB_TMP, que borra quien llama.
ao_deb_obtener() {
  local origen=$1 paquete=$2 version=$3 fsha=$4 cache=$5 preparar=$6 nombre quiero
  AO_DEB=""; AO_DEB_TMP=""
  nombre="${paquete}_${version}_amd64.deb"
  quiero=$(ao_sha256_esperado "$fsha" "$nombre") || return 1
  case "$origen" in
    descarga)
      mkdir -p "$cache" || { echo "[APT-OFICIAL] FALLA: no puedo crear la caché $cache"; return 1; }
      find "$cache" -maxdepth 1 -name "${paquete}_*.deb" ! -name "$nombre" -print -delete
      if [ -f "$cache/$nombre" ]; then
        if ao_deb_comprobado "$cache/$nombre" "$quiero"; then
          AO_DEB=$cache/$nombre; echo "[APT-OFICIAL] $nombre: de la caché $cache (no se baja)"; return 0
        fi
        rm -f "$cache/$nombre"; echo "[APT-OFICIAL] $nombre de la caché con otro sha256: borrado; se baja del mantenedor"
      fi
      "$preparar" || return 1
      ao_descargar_fijado "$paquete" "$version" "$cache" || return 1
      ao_deb_comprobado "$cache/$nombre" "$quiero" || { rm -f "$cache/$nombre"; return 1; }
      AO_DEB=$cache/$nombre; echo "[APT-OFICIAL] $nombre: bajado del mantenedor a la caché $cache"
      ;;
    cache)
      [ -f "$cache/$nombre" ] || {
        echo "[APT-OFICIAL] FALLA: caché de descargas encendida (argus_lab_cache_descargas) y sin $nombre en $cache: lo baja el defender (vagrant provision defender) o se apaga la caché en ansible/inventory/group_vars/all.yml"
        return 1; }
      ao_deb_comprobado "$cache/$nombre" "$quiero" || return 1
      AO_DEB=$cache/$nombre; echo "[APT-OFICIAL] $nombre: de la caché $cache (no se baja)"
      ;;
    directo)
      AO_DEB_TMP=$(mktemp -d) || { echo "[APT-OFICIAL] FALLA: mktemp"; return 1; }
      "$preparar" || return 1
      ao_descargar_fijado "$paquete" "$version" "$AO_DEB_TMP" || return 1
      ao_deb_comprobado "$AO_DEB_TMP/$nombre" "$quiero" || return 1
      AO_DEB=$AO_DEB_TMP/$nombre; echo "[APT-OFICIAL] $nombre: bajado del mantenedor (sin caché)"
      ;;
    *) echo "[APT-OFICIAL] FALLA: origen del .deb '$origen' (descarga, cache o directo)"; return 1 ;;
  esac
}

# ao_instalar_deb_fijado PAQUETE VERSION DEB — instala DEB (ruta absoluta, ya comprobado) y deja PAQUETE en hold.
# Antes comprueba que DEB es PAQUETE VERSION (dpkg-deb -f); después, que está instalada esa versión. Las variables de
# entorno del paquete las pone quien llama.
# [CACHE-DESCARGAS-D342] Antes del apt-get install, una copia de DEB en la caché de apt (AO_APT_ARCHIVOS, por defecto
# /var/cache/apt/archives) con el nombre que apt espera (PAQUETE_VERSION_ARQUITECTURA.deb, el epoch como %3a), comprobada
# con cmp; se borra al acabar, salga bien o mal. Medido DAY342: con el repositorio del mantenedor en las fuentes (el
# defender, que es quien descarga), apt-get install DEB volvía a bajar el paquete del repositorio en vez de usar DEB
# (Falco, 52,2 MB, desde DAY341; el agente de Wazuh, 13,6 MB); con la copia, «0 B/13,6 MB». Sin ese repositorio (las
# demás VMs) apt ya usaba DEB.
ao_instalar_deb_fijado() {
  local paquete=$1 version=$2 deb=$3 p v a got dir copia rc
  case "$deb" in /*) ;; *) echo "[APT-OFICIAL] FALLA: '$deb' no es una ruta absoluta"; return 1 ;; esac
  p=$(dpkg-deb -f "$deb" Package 2>/dev/null); v=$(dpkg-deb -f "$deb" Version 2>/dev/null)
  a=$(dpkg-deb -f "$deb" Architecture 2>/dev/null)
  if [ "$p" != "$paquete" ] || [ "$v" != "$version" ]; then
    echo "[APT-OFICIAL] FALLA: $deb es '$p' '$v'; se exige $paquete $version"; return 1
  fi
  [[ "$a" =~ ^[a-z0-9-]+$ ]] || { echo "[APT-OFICIAL] FALLA: $deb con arquitectura '$a' mal formada"; return 1; }
  dir=${AO_APT_ARCHIVOS:-/var/cache/apt/archives}
  copia="$dir/${paquete}_${version//:/%3a}_${a}.deb"
  if [ "$copia" != "$deb" ]; then
    cp "$deb" "$copia" 2>/dev/null && cmp -s "$deb" "$copia" \
      || { rm -f "$copia"; echo "[APT-OFICIAL] FALLA: no se pudo dejar la copia de $deb en $copia"; return 1; }
  fi
  apt-mark unhold "$paquete" >/dev/null 2>&1 || true
  DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades "$deb"; rc=$?
  [ "$copia" = "$deb" ] || rm -f "$copia"
  [ "$rc" = 0 ] || { echo "[APT-OFICIAL] FALLA: apt-get install $deb"; return 1; }
  apt-mark hold "$paquete" >/dev/null
  got=$(dpkg-query -W -f='${Version}' "$paquete" 2>/dev/null)
  [ "$got" = "$version" ] || { echo "[APT-OFICIAL] FALLA: instalado $paquete '$got', se exige '$version'"; return 1; }
  echo "[APT-OFICIAL] $paquete $got instalado desde $deb (copia en $dir: apt no lo vuelve a bajar) y fijado (apt-mark hold)"
}
