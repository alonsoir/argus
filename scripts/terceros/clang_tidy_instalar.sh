#!/usr/bin/env bash
# scripts/terceros/clang_tidy_instalar.sh — [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: instala, como root en el
# defender, los paquetes de provisioning/clang-tidy/PAQUETES (PAQUETE=VERSION, en ese orden) desde el repositorio de
# Debian del lab, cada uno en su versión exacta y en hold (instalar_fijado de lib_apt_oficial.sh). Si ya están en esa
# versión, no baja nada. Solo actualiza los índices de apt si alguna versión no se ve en ellos. Sale con 1 si algo no
# cuadra. Opcional, fuera de la provisión base: lo llama make audit-clang-tidy-instalar (contrib/audit/audit.mk).
# Las funciones ct_* no tocan el sistema (las prueba scripts/terceros/test_clang_tidy_instalar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
log() { echo "[CLANG-TIDY] $*"; }
fallo() { echo "[CLANG-TIDY] FALLA: $*"; exit 1; }

# ct_paquetes FICHERO -> "paquete=versión" por línea (sin comentarios ni vacías) y rc 0 si hay al menos una y todas
# están bien formadas, sin paquetes repetidos; si no, rc 1 y el motivo en stderr
ct_paquetes() {
  [ -r "$1" ] || { echo "[CLANG-TIDY] no leo $1" >&2; return 1; }
  awk '
    /^[[:space:]]*(#|$)/ { next }
    {
      n++
      if (NF != 1 || $1 !~ /^[a-z0-9][a-z0-9.+-]*=([0-9]+:)?[0-9][A-Za-z0-9.+~-]*$/) {
        print "[CLANG-TIDY] línea " NR " mal formada: " $0 > "/dev/stderr"; mal = 1; next
      }
      split($1, p, "="); if (p[1] in visto) { print "[CLANG-TIDY] paquete repetido: " p[1] > "/dev/stderr"; mal = 1 }
      visto[p[1]] = 1; l[n] = $1
    }
    END {
      if (n == 0) { print "[CLANG-TIDY] sin paquetes" > "/dev/stderr"; mal = 1 }
      if (mal) exit 1
      for (i = 1; i <= n; i++) print l[i]
    }' "$1"
}

# ct_comprobar ESPERADOS < "paquete=versión" instalados por línea -> rc 0 si cada esperado está en su versión; en
# stdout, lo que no cuadra
ct_comprobar() {
  awk -F= -v quiero="$1" '
    BEGIN { n = split(quiero, q, " "); for (i = 1; i <= n; i++) { split(q[i], pv, "="); falta[pv[1]] = pv[2] } }
    ($1 in falta) { if ($2 == falta[$1]) delete falta[$1]; else { print $1 " está en " $2 ", se exige " falta[$1]; mal = 1; delete falta[$1] } }
    END { for (p in falta) { print "falta " p; mal = 1 } exit mal }
  '
}

ct_instalados() {
  dpkg-query -W -f='${Package}=${Version}=${Status}\n' "$@" 2>/dev/null | awk -F= '$3 ~ / installed$/ {print $1 "=" $2}'
}

main() {
  local fich=${CT_PAQUETES:-$(dirname "$0")/../../provisioning/clang-tidy/PAQUETES} lib lista pv p v nombres="" informe
  lib=$(dirname "${BASH_SOURCE[0]}")/../vigilancia/lib_apt_oficial.sh
  [ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
  lista=$(ct_paquetes "$fich") || fallo "$fich mal formado"
  [ -r "$lib" ] || fallo "no leo $lib"
  # shellcheck source=../vigilancia/lib_apt_oficial.sh
  . "$lib"
  for pv in $lista; do nombres="$nombres ${pv%%=*}"; done
  for pv in $lista; do
    p=${pv%%=*}; v=${pv#*=}
    if [ "$(ct_instalados "$p")" = "$p=$v" ]; then
      apt-mark hold "$p" >/dev/null || fallo "apt-mark hold $p"
      log "$p $v ya instalado"; continue
    fi
    if ! ao_version_visible "$p" "$v"; then
      log "$p $v no está en los índices de apt: apt-get update"
      actualizar_indices || fallo "apt-get update"
    fi
    log "instalando $p $v"
    instalar_fijado "$p" "$v" || fallo "$p $v"
  done
  # shellcheck disable=SC2086
  informe=$(ct_instalados $nombres | ct_comprobar "$(echo $lista)") || fallo "lo instalado no cuadra: $(echo $informe)"
  log "✅ $(clang-tidy --version 2>&1 | grep -m1 -i 'version' | sed 's/^[[:space:]]*//') ($(echo $lista); de $fich, en hold)"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; exit $?; fi
