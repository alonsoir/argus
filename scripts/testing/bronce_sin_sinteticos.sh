#!/bin/bash
# [BRONCE-SINTETICO-D368] (anfitrión, raíz del repo) DEBT-BRONCE-SINTETICO-EN-LAB-001: ningún fichero del bronce escrito
# después de la marca tiene filas del inyector (event_id synthetic-N). El bronce del lab entrena las cabezas: hasta DAY368 cada
# EMECAS dejaba dos ficheros con filas inventadas. La carpeta, de correlation_writer.base_dir (el JSON del ml-detector).
# Uso: bronce_sin_sinteticos.sh <ml_detector_config.json> <marca>
#   rc 0 = limpio; 1 = hay filas sintéticas, y dice en qué ficheros; 2 = no se puede comprobar
# Coste lineal en el número de ficheros (un find) y en los bytes de los posteriores a la marca.
set -u
[ "$#" = 2 ] || { echo "uso: $0 <ml_detector_config.json> <marca>"; exit 2; }
nada() { echo "❌ bronce-sin-sinteticos: $1"; exit 2; }
[ -f "$2" ] || nada "no está la marca $2"
base=$(python3 -I -c '
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))["correlation_writer"]["base_dir"]
if not (isinstance(d, str) and d.startswith("/vagrant/") and len(d) > 9): sys.exit(1)
print(d[9:])' "$1" 2>/dev/null) || nada "$1 no da un correlation_writer.base_dir bajo /vagrant/"
[ -d "$base" ] || nada "no está la carpeta $base"
E=$(mktemp) || nada "mktemp"
trap 'rm -f "$E"' EXIT
# un segmento puede pasar de .csv.tmp a .csv entre el find y el grep: si algo no se pudo leer, se repite entero
for intento in 1 2 3; do
  malos=$(find "$base" -type f -name '*.csv*' -newer "$2" -exec grep -lF -e 'synthetic-' {} + 2> "$E")
  [ -s "$E" ] || break
  [ "$intento" = 3 ] && { cat "$E"; nada "no se pudo leer todo en 3 intentos"; }
  sleep 1
done
if [ -n "$malos" ]; then
  printf '%s\n' "$malos" | sed 's/^/  /'
  echo "❌ bronce-sin-sinteticos: $(printf '%s\n' "$malos" | grep -c .) ficheros de $base con filas sintéticas"
  exit 1
fi
echo "✅ bronce-sin-sinteticos: nada del inyector en $base desde la marca"
