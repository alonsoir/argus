#!/usr/bin/env bash
# scripts/despliegue/argus_aplicar_config_instalar.sh — [APLICAR-CONFIG-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 2: pone la
# orden argus-aplicar-config en una máquina. Root; aprovisionador "aplicar-config" del Vagrantfile (run: always).
# Uso: argus_aplicar_config_instalar.sh MAQUINA     (provisioning/aplicar-config/MAQUINA.json: qué componentes lleva)
#   scripts/despliegue/argus_aplicar_config.py -> /usr/local/sbin/argus-aplicar-config        0755 root
#   provisioning/aplicar-config/MAQUINA.json   -> /etc/argus-aplicar-config/config.json        0644 root
#   /etc/sudoers.d/argus-aplicar-config: argus-deploy puede ejecutar esa orden con cada componente de la configuración, y
#   con nada más (ni otros argumentos ni otra orden). Hasta el PR 3 convive con el NOPASSWD: ALL de argus-deploy.
# Todo se comprueba antes de poner nada: la configuración, con el lector de la orden; el sudoers, con visudo.
set -euo pipefail
LC_ALL=C; export LC_ALL
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
MAQUINA=${1:-}
ORDEN=/usr/local/sbin/argus-aplicar-config
fallo() { echo "❌ aplicar-config: $*"; exit 1; }
[ "$(id -u)" = 0 ] || fallo "hace falta root"
[[ "$MAQUINA" =~ ^[a-z0-9-]{1,32}$ ]] || fallo "uso: $0 MAQUINA (un fichero de provisioning/aplicar-config/, sin .json)"
PY=$RAIZ/scripts/despliegue/argus_aplicar_config.py
JSON=$RAIZ/provisioning/aplicar-config/$MAQUINA.json
[ -s "$PY" ] && [ -s "$JSON" ] || fallo "falta $PY o $JSON"

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
install -m 0755 -o root -g root "$PY" "$T/orden.py"
install -m 0644 -o root -g root "$JSON" "$T/config.json"
COMPONENTES=$(/usr/bin/python3 -I - "$T" <<'PYTHON'
import importlib.util, sys
s = importlib.util.spec_from_file_location("orden", sys.argv[1] + "/orden.py")
m = importlib.util.module_from_spec(s)
sys.dont_write_bytecode = True
s.loader.exec_module(m)
try:
    print("\n".join(m.leer_config(sys.argv[1] + "/config.json")["componentes"]))
except m.Fallo as e:
    sys.exit(str(e))
PYTHON
) || fallo "$JSON no vale (arriba)"
{
  echo "# [APLICAR-CONFIG-D366] generado por scripts/despliegue/argus_aplicar_config_instalar.sh; no editar a mano"
  while read -r c; do echo "argus-deploy ALL=(root) NOPASSWD: $ORDEN $c"; done <<< "$COMPONENTES"
} > "$T/sudoers"
visudo -cqf "$T/sudoers" || fallo "visudo rechaza la regla generada"

install -m 0755 -o root -g root "$T/orden.py" "$ORDEN"
install -d -m 0755 -o root -g root /etc/argus-aplicar-config
install -m 0644 -o root -g root "$T/config.json" /etc/argus-aplicar-config/config.json
install -m 0440 -o root -g root "$T/sudoers" /etc/sudoers.d/argus-aplicar-config
echo "✅ aplicar-config: $ORDEN (sha256 $(sha256sum "$ORDEN" | cut -c1-16)) con $MAQUINA.json: $(xargs <<< "$COMPONENTES")"
