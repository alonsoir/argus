#!/usr/bin/env bash
# scripts/despliegue/argus_etcd_nodo_instalar.sh — [ARGUS-DEPLOY-LIMITADO-D366] pone la orden argus-etcd-nodo en un nodo del
# plano de control. Root; aprovisionador "etcd-nodo" del Vagrantfile (run: always).
#   scripts/despliegue/argus_etcd_nodo.py -> /usr/local/sbin/argus-etcd-nodo   0755 root
#   /etc/sudoers.d/argus-etcd-nodo: argus-deploy puede llamarla con cada uno de sus verbos, sin más argumentos
set -euo pipefail
LC_ALL=C; export LC_ALL
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
ORDEN=/usr/local/sbin/argus-etcd-nodo
fallo() { echo "❌ etcd-nodo: $*"; exit 1; }
[ "$(id -u)" = 0 ] || fallo "hace falta root"
PY=$RAIZ/scripts/despliegue/argus_etcd_nodo.py
[ -s "$PY" ] || fallo "falta $PY"
VERBOS="estado aplicar arrancar reiniciar miembros salud rbac comprobar"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
{
  echo "# [ARGUS-DEPLOY-LIMITADO-D366] generado por scripts/despliegue/argus_etcd_nodo_instalar.sh; no editar a mano"
  for v in $VERBOS; do echo "argus-deploy ALL=(root) NOPASSWD: $ORDEN $v"; done
} > "$T/sudoers"
visudo -cqf "$T/sudoers" || fallo "visudo rechaza la regla generada"
install -m 0755 -o root -g root "$PY" "$ORDEN"
install -m 0440 -o root -g root "$T/sudoers" /etc/sudoers.d/argus-etcd-nodo
echo "✅ etcd-nodo: $ORDEN (sha256 $(sha256sum "$ORDEN" | cut -c1-16)) con los verbos: $VERBOS"
