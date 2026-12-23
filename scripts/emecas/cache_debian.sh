#!/bin/bash
# scripts/emecas/cache_debian.sh — [CACHE-DEBIAN-D364] DEBT-LAB-CACHE-DEBIAN-001 (decisión de Alonso DAY364): los .deb de
# Debian se bajan una vez de snapshot.debian.org y se conservan ENTRE corridas en dist/cache-debian/ (Mac), para todas las
# VMs. Medido DAY364: cada EMECAS bajaba 1952 paquetes (2013 MB) y solo 744 eran distintos (621 MB); entre dos corridas con
# la misma argus_debian_snapshot, ninguno nuevo. Al subir la fecha, apt baja solo los que cambian.
#
# La autoridad es el SHA256 de los índices firmados de Debian, que apt ha comprobado en cada VM; la caché solo transporta.
# apt NO vuelve a comprobar un .deb que ya está en /var/cache/apt/archives, solo su tamaño (medido DAY364 con un byte
# cambiado): lo hace 'comprobar', en el gancho DPkg::Pre-Install-Pkgs, justo antes de que dpkg abra nada. Si un paquete no
# es el del índice, la instalación se para, y el malo se borra de la caché: al repetir, se baja otra vez.
#
#   instalar DIR   escribe los ganchos de apt en /etc/apt/apt.conf.d/81argus-cache-debian (DIR, la caché; ruta absoluta)
#   indice         tras cada apt-get update (gancho): nombre, tamaño y SHA256 de lo que hay en los índices de Debian, y un
#                  enlace en la caché de apt por cada .deb de DIR que esté en ellos con su tamaño: apt ya no lo baja
#   comprobar      antes de instalar (gancho): rutas de los .deb por la entrada estándar. Cada uno de Debian, contra su
#                  SHA256; los que se acaban de bajar se copian a DIR. Los de otros repositorios no se tocan
#   recoger DIR    comprueba y copia a DIR los .deb que ya tiene la caché de apt de esta VM (make cache-debian-sembrar)
# Solo awk, sha256sum y coreutils: la caja no trae python3. Coste lineal en paquetes del índice y en ficheros. CD_* : tests.
set -u
LC_ALL=C; export LC_ALL
TAG="[CACHE-DEBIAN-D364]"
CONF=${CD_CONF:-/etc/apt/apt.conf.d/81argus-cache-debian}
LISTAS=${CD_LISTAS:-/var/lib/apt/lists}
ARCHIVOS=${CD_ARCHIVOS:-/var/cache/apt/archives}
INDICE=${CD_INDICE:-/var/lib/argus/cache-debian/indice}
ORIGEN=${CD_ORIGEN:-snapshot.debian.org_}

leer() { if [ -x /usr/lib/apt/apt-helper ]; then /usr/lib/apt/apt-helper cat-file "$1"; else cat "$1"; fi; }

instalar() {
  case "$1" in /*) ;; *) echo "$TAG FALLA: '$1' no es una ruta absoluta"; return 1 ;; esac
  local yo=/usr/local/lib/argus-cache-debian.sh
  install -d -m 0755 "$1" "$(dirname "$INDICE")" 2> /dev/null || mkdir -p "$1" "$(dirname "$INDICE")" || return 1
  # una copia de root: el gancho lo ejecuta root y /vagrant lo puede escribir cualquiera del lab
  install -m 0755 -o root -g root "$0" "$yo" || return 1
  printf '%s\n' "// $TAG generado por el Vagrantfile; no editar a mano" \
    "APT::Update::Post-Invoke-Success { \"$yo indice '$1'\"; };" \
    "DPkg::Pre-Install-Pkgs { \"$yo comprobar '$1'\"; };" > "$CONF" || return 1
  echo "$TAG caché de Debian en $1 ($(find "$1" -maxdepth 1 -name '*.deb' | wc -l) paquetes)"
}

indice() {
  local f nuevo n
  nuevo="$INDICE.$$"
  mkdir -p "$(dirname "$INDICE")" || return 0
  for f in "$LISTAS/$ORIGEN"*_Packages*; do [ -f "$f" ] && leer "$f"; echo; done | awk '
    function fin() { if (p != "" && s != "" && z != "") { gsub(/%/, "%25", v); gsub(/_/, "%5f", v); gsub(/:/, "%3a", v); print p "_" v "_" a ".deb\t" z "\t" s }; p = v = a = s = z = "" }
    /^$/ { fin(); next }
    /^Package: / { p = $2 } /^Version: / { v = $2 } /^Architecture: / { a = $2 } /^Size: / { z = $2 } /^SHA256: / { s = $2 }
    END { fin() }' > "$nuevo" && mv "$nuevo" "$INDICE" || { rm -f "$nuevo"; return 0; }
  # la caja recién creada no trae /var/cache/apt/archives: lo crea apt en la primera instalación, tarde para los enlaces
  mkdir -p "$ARCHIVOS" || { echo "$TAG ⚠️  no se puede crear $ARCHIVOS: apt lo bajará todo"; return 0; }
  # nombre y tamaño de lo que hay en la caché, contra el índice
  n=0
  while IFS= read -r f; do
    if [ ! -e "$ARCHIVOS/$f" ]; then rm -f "$ARCHIVOS/$f"; ln -s "$1/$f" "$ARCHIVOS/$f" && n=$((n + 1)); fi
  done < <(find "$1" -maxdepth 1 -type f -name '*.deb' -printf '%f\t%s\n' 2> /dev/null | awk -F'\t' '
    NR == FNR { hay[$1 FS $2] = 1; next } ($1 FS $2) in hay { print $1; delete hay[$1 FS $2] }' - "$INDICE")
  echo "$TAG $n paquetes de la caché listos para apt"
}

comprobar() {
  local ruta base sha real malos=0 bien=0 nuevos=0 tmp
  [ -s "$INDICE" ] || { cat > /dev/null; echo "$TAG FALLA: no hay índice ($INDICE): apt-get update antes de instalar"; return 1; }
  while IFS=$'\t' read -r sha ruta; do
    base=${ruta##*/}
    real=$(sha256sum < "$ruta" | cut -d' ' -f1)
    if [ "$real" != "$sha" ]; then
      echo "$TAG FALLA: $base no es el de Debian (sha256 $real, el índice firmado dice $sha); borrado de la caché, repetir la baja otra vez"
      rm -f "$ruta" "$1/$base"; malos=$((malos + 1)); continue
    fi
    bien=$((bien + 1))
    if [ ! -L "$ruta" ] && ! cmp -s "$ruta" "$1/$base"; then
      tmp="$1/.$base.$(uname -n).$$"
      if cp "$ruta" "$tmp" 2> /dev/null && mv "$tmp" "$1/$base" 2> /dev/null; then nuevos=$((nuevos + 1)); else rm -f "$tmp"; fi
    fi
  done < <(awk -F'\t' -v dir="$ARCHIVOS/" '
    NR == FNR { sha[$1] = $3; next }
    index($0, dir) == 1 { b = substr($0, length(dir) + 1); if (b in sha) print sha[b] FS $0 }' "$INDICE" -)
  echo "$TAG $bien paquetes de Debian comprobados con su SHA256, $nuevos nuevos en la caché, $malos rechazados"
  [ "$malos" = 0 ]
}

# el índice, de las listas que la VM ya tiene: sembrar no usa la red (client sale por el defender y puede no tenerla)
recoger() { indice "$1"; find "$ARCHIVOS" -maxdepth 1 -type f -name '*.deb' | comprobar "$1"; }

case "${1:-}" in
  instalar|indice|comprobar|recoger) [ $# = 2 ] || { echo "uso: $0 $1 DIR"; exit 2; }; "$1" "$2" ;;
  *) echo "uso: $0 instalar|indice|comprobar|recoger DIR"; exit 2 ;;
esac
