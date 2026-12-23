#!/bin/bash
# scripts/emecas/test_cache_debian.sh — [CACHE-DEBIAN-D364] cache_debian.sh con índices y paquetes de juguete, sin root, sin
# red y sin tocar apt (defender: make test-cache-debian). Lo que tiene que fallar, falla: un paquete con el mismo tamaño y
# un byte cambiado, que apt daría por bueno, se rechaza y sale de la caché.
set -u
LC_ALL=C; export LC_ALL
S=$(cd "$(dirname "$0")" && pwd)/cache_debian.sh
T=$(mktemp -d) || exit 1
trap 'rm -rf "${T:?}"' EXIT
export CD_LISTAS=$T/listas CD_ARCHIVOS=$T/apt CD_INDICE=$T/indice
C=$T/cache; mkdir -p "$CD_LISTAS" "$CD_ARCHIVOS" "$C"
fallos=0; casos=0
ver() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
no() { ! "$@"; }
entrada() { printf 'Package: %s\nVersion: %s\nArchitecture: amd64\nSize: %s\nSHA256: %s\n\n' "$1" "$2" "$(stat -c %s "$3")" "$(sha256sum < "$3" | cut -d' ' -f1)"; }
printf 'paquete uno' > "$T/uno"; printf 'paquete dos' > "$T/dos"; printf 'paquete tres' > "$T/tres"
{ entrada uno 1.0-1 "$T/uno"; entrada dos 1:2.0-1 "$T/dos"; } > "$CD_LISTAS/snapshot.debian.org_archive_main_binary-amd64_Packages"
entrada tres 3 "$T/tres" > "$CD_LISTAS/otro.example.org_main_binary-amd64_Packages"
UNO=uno_1.0-1_amd64.deb; DOS=dos_1%3a2.0-1_amd64.deb; TRES=tres_3_amd64.deb

bash "$S" indice "$C" > /dev/null
[ "$(cut -f1 "$CD_INDICE" | sort | xargs)" = "$DOS $UNO" ]; ver $? "el índice trae los de Debian, con el epoch como %3a, y no los de otro repositorio"
cp "$T/uno" "$CD_ARCHIVOS/$UNO"; cp "$T/dos" "$CD_ARCHIVOS/$DOS"; cp "$T/tres" "$CD_ARCHIVOS/$TRES"
printf '%s\n' "$CD_ARCHIVOS/$UNO" "$CD_ARCHIVOS/$DOS" "$CD_ARCHIVOS/$TRES" | bash "$S" comprobar "$C" > /dev/null; ver $? "recién bajados y buenos: se instala"
cmp -s "$T/uno" "$C/$UNO" && cmp -s "$T/dos" "$C/$DOS"; ver $? "y los de Debian quedan en la caché"
[ ! -e "$C/$TRES" ]; ver $? "el de otro repositorio no"
rm -f "${CD_ARCHIVOS:?}"/*.deb; rmdir "$CD_ARCHIVOS"; bash "$S" indice "$C" > /dev/null
[ -L "$CD_ARCHIVOS/$UNO" ] && [ -L "$CD_ARCHIVOS/$DOS" ]; ver $? "otra VM, recién creada y sin el directorio de apt: enlazados para que no los baje"
printf '%s\n' "$CD_ARCHIVOS/$UNO" | bash "$S" comprobar "$C" > /dev/null; ver $? "y buenos: se instala"
printf 'paquete unO' > "$C/$UNO"
printf '%s\n' "$CD_ARCHIVOS/$UNO" "$CD_ARCHIVOS/$DOS" | no bash "$S" comprobar "$C" > "$T/log"; ver $? "un byte cambiado, mismo tamaño: no se instala"
grep -q "FALLA: $UNO no es el de Debian" "$T/log" && no grep -q "FALLA: $DOS" "$T/log"; ver $? "dice cuál, y solo ese"
[ ! -e "$C/$UNO" ] && [ ! -L "$CD_ARCHIVOS/$UNO" ] && [ -e "$C/$DOS" ]; ver $? "el malo sale de la caché; el bueno se queda"
printf 'corto' > "$C/$UNO"; bash "$S" indice "$C" > /dev/null
[ ! -e "$CD_ARCHIVOS/$UNO" ]; ver $? "uno de otro tamaño no se enlaza"
cp "$T/uno" "$CD_ARCHIVOS/$UNO"; printf '%s\n' "$CD_ARCHIVOS/$UNO" | bash "$S" comprobar "$C" > /dev/null; cmp -s "$T/uno" "$C/$UNO"; ver $? "y al bajar el bueno, lo sustituye"
rm -f "$C/$UNO" "$CD_INDICE"; bash "$S" recoger "$C" > /dev/null && cmp -s "$T/uno" "$C/$UNO"; ver $? "recoger, sin apt-get update previo: lo que la VM ya tenía, a la caché"
mkdir "$T/vacia"; CD_LISTAS=$T/vacia CD_INDICE=$T/indice2 no bash "$S" recoger "$C" > /dev/null; ver $? "recoger sin listas de Debian: falla, no da nada por bueno"
rm -f "$CD_INDICE"; printf '%s\n' "$CD_ARCHIVOS/$UNO" | no bash "$S" comprobar "$C" > /dev/null; ver $? "sin índice no se da nada por bueno"
no bash "$S" instalar relativa > /dev/null; ver $? "instalar rechaza una ruta relativa"
if [ "$fallos" = 0 ]; then echo "[CACHE-DEBIAN] RESULTADO PASA ($casos casos)"; exit 0; fi
echo "[CACHE-DEBIAN] RESULTADO FALLA ($fallos de $casos)"; exit 1
