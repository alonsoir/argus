#!/usr/bin/env bash
# scripts/terceros/test_clang_tidy_instalar.sh — [CLANG-TIDY-D350] tests de las funciones ct_* de clang_tidy_instalar.sh,
# de provisioning/clang-tidy/PAQUETES y de su cableado en contrib/audit/audit.mk (Mac, sin VMs ni red: no tocan el
# sistema). Cada caso de rechazo se vuelve a correr contra funciones que lo aceptan todo, y tiene que fallar ahí: así
# se ve que el test distingue.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0")
raiz=$aqui/../..
fich=${CT_PAQUETES:-$raiz/provisioning/clang-tidy/PAQUETES}
. "$aqui/clang_tidy_instalar.sh"

BIEN=$'clang-tools-14=1:14.0.6-12\nclang-tidy-14=1:14.0.6-12\nclang-tidy=1:14.0-55.7~deb12u1'
QUIERO="clang-tools-14=1:14.0.6-12 clang-tidy-14=1:14.0.6-12 clang-tidy=1:14.0-55.7~deb12u1"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
casos=0; fallos=0; rechazos=0; rechazos_vistos=0

acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }
lista() { printf '%s\n' "$1" > "$tmp/p"; ct_paquetes "$tmp/p"; }
lista_es() { [ "$(lista "$1")" = "$2" ]; }
comprueba() { printf '%s\n' "$1" | ct_comprobar "$QUIERO"; }
repo_lista() { [ "$(ct_paquetes "$fich" | tr '\n' ' ')" = "$QUIERO " ]; }
mk_instala() { grep -A3 '^audit-clang-tidy-instalar:' "$raiz/contrib/audit/audit.mk" | grep -q 'sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh'; }
mk_phony() { grep '^\.PHONY:' "$raiz/contrib/audit/audit.mk" | grep -qw 'audit-clang-tidy-instalar'; }
sin_base() { ! grep -v '^[[:space:]]*#' "$raiz/Vagrantfile" | grep -q 'clang-tidy'; }

los_casos() {
  acepta "los tres paquetes medidos DAY350, en orden" lista_es "$BIEN" "$BIEN"
  acepta "comentarios y líneas vacías no cuentan" lista_es $'# comentario\n\n'"$BIEN" "$BIEN"
  rechaza "fichero vacío" lista ""
  rechaza "solo comentarios" lista "# nada"
  rechaza "paquete sin versión" lista "clang-tidy"
  rechaza "paquete con = y sin versión" lista "clang-tidy="
  rechaza "versión latest" lista "clang-tidy=latest"
  rechaza "dos campos en una línea" lista "clang-tidy=1:14.0-55.7~deb12u1 clang-tidy-14=1:14.0.6-12"
  rechaza "paquete repetido" lista $'clang-tidy=1:14.0-55.7~deb12u1\nclang-tidy=1:14.0-55.7~deb12u1'
  rechaza "nombre con mayúsculas" lista "Clang-Tidy=1:14.0-55.7~deb12u1"
  rechaza "fichero que no existe" ct_paquetes "$tmp/no-existe"
  acepta "lo instalado cuadra" comprueba "$BIEN"
  acepta "otros paquetes instalados no cuentan" comprueba "$BIEN"$'\nlibllvm14=1:14.0.6-12'
  rechaza "clang-tidy en otra versión" comprueba "${BIEN/clang-tidy=1:14.0-55.7~deb12u1/clang-tidy=1:14.0-55.6}"
  rechaza "falta clang-tools-14" comprueba $'clang-tidy-14=1:14.0.6-12\nclang-tidy=1:14.0-55.7~deb12u1'
  rechaza "nada instalado" comprueba ""
  acepta "provisioning/clang-tidy/PAQUETES: los tres medidos DAY350, en orden" repo_lista
  acepta "audit.mk: audit-clang-tidy-instalar llama a clang_tidy_instalar.sh como root" mk_instala
  acepta "audit.mk: audit-clang-tidy-instalar en .PHONY" mk_phony
  acepta "el Vagrantfile no instala clang-tidy (opcional, fuera de la provisión base)" sin_base
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos

# Contra funciones que lo aceptan todo, cada rechazo tiene que dar ❌.
ct_paquetes() { return 0; }
ct_comprobar() { cat >/dev/null; return 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-clang-tidy-instalar" || { echo "❌ test-clang-tidy-instalar: $total fallos"; exit 1; }
