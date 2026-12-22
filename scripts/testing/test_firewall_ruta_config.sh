#!/usr/bin/env bash
# scripts/testing/test_firewall_ruta_config.sh — [RUTA-CONFIG-D356] DEBT-LAB-RUNTIME-STANDARD-001, parte c1: el firewall
# arranca con el JSON de -c y nada lo contradice por detrás. Mac, sin VMs ni red; lee ficheros, no ejecuta nada.
#  (1) en el código del firewall (src/ e include/), las rutas /etc/ml-defender/firewall-acl-agent/{firewall,isolate}.json
#      aparecen una sola vez cada una: en las constantes de include/firewall/config_loader.hpp;
#  (2) todo lo que arranca el binario (Makefile, Vagrantfile, unidades systemd de etcd-server/config/,
#      scripts/run_lab_dev.sh) le pasa -c /etc/ml-defender/firewall-acl-agent/firewall.json (o $(FIREWALL_CFG), que vale
#      eso), y son al menos 6 arranques (si un cambio de formato los esconde, el test lo dice);
#  (3) config/firewall.json trae irp.isolate_json con el mismo valor que kRutaIsolateDefecto (regla DAY308), con su
#      _comment_isolate_json.
# Mira solo los ficheros trackeados (git ls-files), con el contenido que tienen en el disco.
# Cada comprobación se prueba también contra una copia rota a propósito.
set -u
LC_ALL=C; export LC_ALL
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
CFG=/etc/ml-defender/firewall-acl-agent/firewall.json
ISO=/etc/ml-defender/firewall-acl-agent/isolate.json
HPP=firewall-acl-agent/include/firewall/config_loader.hpp
ARRANQUES="Makefile Vagrantfile etcd-server/config/firewall-acl-agent.service etcd-server/config/ml-defender-firewall-acl-agent.service scripts/run_lab_dev.sh"
total=0

# (1) literales: «fichero:n» de cada aparición en src/ e include/ del firewall
literales() {  # $1 = raíz, $2 = ruta
  (cd "$1" && grep -rn -F -e "$2" firewall-acl-agent/src firewall-acl-agent/include 2>/dev/null) | cut -d: -f1
}
uno_en_hpp() { local l; l=$(literales "$1" "$2"); [ "$l" = "$HPP" ]; }

# (2) arranques: cada línea que lanza el binario con -c/--config, y su argumento
arranques() {  # $1 = raíz -> líneas «fichero<TAB>argumento»
  local f
  for f in $ARRANQUES; do
    [ -f "$1/$f" ] || { printf "%s\tFALTA\n" "$f"; continue; }
    grep -E '(firewall-acl-agent|\$\(FIREWALL_BIN\))[[:space:]]+(-c|--config)[[:space:]]+[^[:space:]]+' "$1/$f" \
      | grep -v -E '^[[:space:]]*#' \
      | sed -E 's/.*(firewall-acl-agent|\$\(FIREWALL_BIN\))[[:space:]]+(-c|--config)[[:space:]]+([^[:space:]"'"'"';]+).*/\3/' \
      | sed "s|^|$f	|"
  done
}
fw_cfg_bien() { grep -q -E "^FIREWALL_CFG := ${CFG}\$" "$1/Makefile"; }
arranques_bien() {
  local n malos
  arranques "$1" > "$T/arr"
  n=$(wc -l < "$T/arr" | tr -d ' ')
  malos=$(awk -F'\t' -v c="$CFG" '$2 != c && $2 != "$(FIREWALL_CFG)"' "$T/arr")
  [ -n "$malos" ] && echo "    arranques con otro -c: $(echo "$malos" | tr '\t\n' ': ')"
  [ "$n" -ge 6 ] && [ -z "$malos" ] && fw_cfg_bien "$1"
}

# (3) firewall.json y la constante
iso_json() { python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); i=d.get("irp",{}); print(i.get("isolate_json","")); print("_comment_isolate_json" in i)' "$1/firewall-acl-agent/config/firewall.json" 2>/dev/null; }
iso_hpp() { sed -n -E 's/^inline constexpr const char\* kRutaIsolateDefecto *= *"([^"]*)";.*/\1/p' "$1/$HPP"; }
json_bien() { local j; j=$(iso_json "$1"); [ "$(iso_hpp "$1")" = "$ISO" ] && [ "$j" = "$ISO
True" ]; }

comprobar() {  # $1 = raíz
  local r=0
  uno_en_hpp "$1" "$CFG" || { echo "    (1) $CFG: $(literales "$1" "$CFG" | tr '\n' ' ')"; r=1; }
  uno_en_hpp "$1" "$ISO" || { echo "    (1) $ISO: $(literales "$1" "$ISO" | tr '\n' ' ')"; r=1; }
  arranques_bien "$1" || { echo "    (2) arranques: $(wc -l < "$T/arr" | tr -d ' ') leídos"; r=1; }
  json_bien "$1" || { echo "    (3) firewall.json/kRutaIsolateDefecto"; r=1; }
  return $r
}

# copia de los ficheros que mira el test, solo los trackeados (git ls-files), con su contenido del disco: un .orig o un
# .backup sin trackear del Mac no es código del repo (DAY356: el test leía main.cpp.orig y zmq_subscriber.cpp.backup)
copia() {  # $1 = nombre -> $T/$1
  local d="$T/$1"
  mkdir -p "$d"
  (cd "$raiz" && git ls-files -z -- firewall-acl-agent/src firewall-acl-agent/include firewall-acl-agent/config/firewall.json $ARRANQUES \
     | tar --null -T - -cf -) | tar -xf - -C "$d"
  echo "$d"
}
echo "== el repo (sus ficheros trackeados)"
repo=$(copia repo)
if comprobar "$repo"; then echo "✅ el repo: rutas solo en config_loader.hpp, $(wc -l < "$T/arr" | tr -d ' ') arranques con -c $CFG, irp.isolate_json = defecto"; else echo "❌ el repo"; total=$((total + 1)); fi

# --- copias rotas a propósito -------------------------------------------------------------------------------------------
rota() {  # $1 = nombre, $2 = fichero relativo, $3 = expresión de sed
  local d; d=$(copia "$1")
  sed "$3" "$d/$2" > "$T/sed.nuevo" && mv "$T/sed.nuevo" "$d/$2"
  if cmp -s "$raiz/$2" "$d/$2"; then echo "❌ variante $1: el sed no cambió nada"; total=$((total + 1)); return; fi
  if comprobar "$d" > "$T/$1.txt" 2>&1; then echo "❌ variante $1 (la dio por buena)"; total=$((total + 1)); else echo "✅ variante $1: $(head -1 "$T/$1.txt" | sed 's/^ *//' | cut -c1-110)"; fi
}
# vuelve la ruta escrita a mano en el SeedClient del suscriptor (lo de antes de DAY356)
rota seed_a_mano firewall-acl-agent/src/api/zmq_subscriber.cpp \
  "s|std::make_unique<ml_defender::SeedClient>(config_.ruta_config)|std::make_unique<ml_defender::SeedClient>(\"$CFG\")|"
# isolate.json fija otra vez en el cargador
rota isolate_a_mano firewall-acl-agent/src/core/config_loader.cpp \
  "s|config.irp = parse_irp(leer_ruta_isolate(root, reg, prefijo_isolate), reg);|config.irp = parse_irp(\"$ISO\", reg);|"
# una unidad con el -c relativo de antes
rota unidad_relativa etcd-server/config/ml-defender-firewall-acl-agent.service \
  "s|-c $CFG|-c ../config/firewall.json|"
# run-firewall con la ruta de /vagrant de antes
rota run_firewall_vagrant Makefile \
  's|sudo ./firewall-acl-agent -c $(FIREWALL_CFG)|sudo ./firewall-acl-agent -c /vagrant/firewall-acl-agent/config/firewall.json|'
# FIREWALL_CFG apuntando a otro sitio
rota fw_cfg_otro Makefile "s|^FIREWALL_CFG := $CFG\$|FIREWALL_CFG := /etc/ml-defender/firewall.json|"
# el JSON con otro isolate_json que el defecto
rota json_distinto firewall-acl-agent/config/firewall.json \
  "s|\"isolate_json\": \"$ISO\"|\"isolate_json\": \"/etc/ml-defender/otro/isolate.json\"|"
# el JSON sin su comentario
rota json_sin_comentario firewall-acl-agent/config/firewall.json 's|"_comment_isolate_json"|"_comentario_isolate_json"|'
# un arranque escondido por otro formato (--config=…): el recuento baja de 6
rota arranque_escondido scripts/run_lab_dev.sh "s|firewall-acl-agent -c $CFG|firewall-acl-agent --config=$CFG|"

echo
if [ "$total" -eq 0 ]; then echo "[FW-RUTA-CONFIG] PASA"; else echo "[FW-RUTA-CONFIG] FALLA: $total"; fi
[ "$total" -eq 0 ]
