#!/usr/bin/env bash
# tools/argus-ddos/instalar.sh — [ARGUS-DDOS-D372] pone la orden argus-ddos en la máquina del sniffer. Root; aprovisionador
# "argus-ddos" del Vagrantfile (run: always).
#   tools/argus-ddos/argus_ddos.py       -> /usr/local/sbin/argus-ddos      0755 root
#   provisioning/argus-ddos/config.json  -> /etc/argus-ddos/config.json     0644 root
set -euo pipefail
LC_ALL=C; export LC_ALL
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
fallo() { echo "❌ argus-ddos: $*"; exit 1; }
[ "$(id -u)" = 0 ] || fallo "hace falta root"
PY=$RAIZ/tools/argus-ddos/argus_ddos.py
JSON=$RAIZ/provisioning/argus-ddos/config.json
[ -s "$PY" ] && [ -s "$JSON" ] || fallo "falta $PY o $JSON"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
install -m 0755 "$PY" "$T/orden.py"
install -m 0644 "$JSON" "$T/config.json"
/usr/bin/python3 -I -c 'import ast, json, sys; ast.parse(open(sys.argv[1], encoding="utf-8").read()); json.load(open(sys.argv[2], encoding="utf-8"))' \
  "$T/orden.py" "$T/config.json" || fallo "el programa o su configuración no se pueden leer"
install -m 0755 -o root -g root "$T/orden.py" /usr/local/sbin/argus-ddos
install -d -m 0755 -o root -g root /etc/argus-ddos
install -m 0644 -o root -g root "$T/config.json" /etc/argus-ddos/config.json
echo "✅ argus-ddos: /usr/local/sbin/argus-ddos (sha256 $(sha256sum /usr/local/sbin/argus-ddos | cut -c1-16))"
