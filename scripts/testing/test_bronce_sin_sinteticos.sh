#!/bin/bash
# [BRONCE-SINTETICO-D368] (anfitrión, raíz del repo, sin VMs) bronce_sin_sinteticos.sh con un bronce de mentira, y que
# test-e2e-synthetic-full inyecta sin community_id, pone la marca antes de inyectar y comprueba el bronce después.
set -u
[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }
S=$(pwd)/scripts/testing/bronce_sin_sinteticos.sh
R=$(pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
casos=0; fallos=0
dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo "❌ $2"; fallos=$((fallos + 1)); fi; }

receta() {  # 0 si en la receta van, en este orden: marca, inyector con none, comprobación
  awk '/^test-e2e-synthetic-full:/ { d = 1; next } /^[^\t#]/ { d = 0 }
       d && /touch \$\(E2E_BRONCE_MARCA\)$/ { if (p == 0) p = 1 }
       d && /ARGUS_CID_MODE=none .*synthetic_sniffer_injector 100 10 / { if (p == 1) p = 2 }
       d && /bronce_sin_sinteticos\.sh .* \$\(E2E_BRONCE_MARCA\)/ { if (p == 2) p = 3 }
       END { exit p != 3 }' "$1"
}
receta Makefile; dar $? "test-e2e-synthetic-full: marca, inyector con none y comprobación, en ese orden"
sed 's/ARGUS_CID_MODE=none //' Makefile > "$T/mk"; ! receta "$T/mk"; dar $? "sin ARGUS_CID_MODE=none, cae"
grep -v 'bronce_sin_sinteticos\.sh ml-detector' Makefile > "$T/mk"; ! receta "$T/mk"; dar $? "sin la comprobación, cae"

cd "$T" || exit 1
B=logs/correlation; mkdir -p "$B/argus"
printf '{"correlation_writer":{"base_dir":"/vagrant/logs/correlation"}}' > c.json
REAL='1,argus,1766700000-1,nodo,1:abc=,1,2,10.0.0.1,10.0.0.2,1,2,TCP'
SINT='1,argus,synthetic-97,synth-node-00,1:abc=,1,2,10.0.0.1,10.0.0.2,1,2,TCP'
viejo() { printf '%s\n' "$2" > "$1"; touch -t 202601010000 "$1"; }
nuevo() { printf '%s\n' "$REAL" "$2" > "$1"; touch -t 202601030000 "$1"; }
touch -t 202601020000 marca
comprobar() {  # nombre rc_esperado patrón json marca
  local s rc
  s=$(bash "$S" "$4" "$5" 2>&1); rc=$?
  [ "$rc" -eq "$2" ] && printf '%s\n' "$s" | grep -qF -- "$3"; dar $? "$1 (rc=$rc)"
}
comprobar "bronce vacío" 0 "✅ bronce-sin-sinteticos" c.json marca
viejo $B/argus-1.csv "$SINT"; comprobar "sintéticas de antes de la marca" 0 "✅ bronce-sin-sinteticos" c.json marca
nuevo $B/argus-2.csv "$REAL"; comprobar "filas reales nuevas" 0 "✅ bronce-sin-sinteticos" c.json marca
nuevo $B/argus-3.csv "$SINT"; comprobar "una sintética nueva entre reales" 1 "$B/argus-3.csv" c.json marca
rm $B/argus-3.csv; nuevo $B/argus-4.csv.tmp "$SINT"; comprobar "en un segmento abierto (.csv.tmp)" 1 "$B/argus-4.csv.tmp" c.json marca
rm $B/argus-4.csv.tmp; nuevo $B/argus/5.csv "$SINT"; comprobar "en una subcarpeta" 1 "1 ficheros de $B" c.json marca
rm $B/argus/5.csv
comprobar "sin marca" 2 "no está la marca" c.json no_hay
printf '{"correlation_writer":{}}' > sin.json; comprobar "JSON sin base_dir" 2 "no da un correlation_writer.base_dir" sin.json marca
printf '{"correlation_writer":{"base_dir":"/otra/parte"}}' > fuera.json; comprobar "base_dir fuera de /vagrant" 2 "no da un correlation_writer.base_dir" fuera.json marca
printf '{"correlation_writer":{"base_dir":"/vagrant/no_hay"}}' > nohay.json; comprobar "carpeta que no está" 2 "no está la carpeta" nohay.json marca
printf roto > roto.json; comprobar "JSON roto" 2 "no da un correlation_writer.base_dir" roto.json marca
cp "$R/ml-detector/config/ml_detector_config.json" real.json; comprobar "con el JSON del repo" 0 "nada del inyector en $B" real.json marca

echo "$((casos - fallos))/$casos casos"
[ "$fallos" -eq 0 ]
