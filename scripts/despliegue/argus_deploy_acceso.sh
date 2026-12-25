#!/usr/bin/env bash
# scripts/despliegue/argus_deploy_acceso.sh — [ARGUS-DEPLOY-LIMITADO-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 3: el usuario
# argus-deploy, con el que Ansible entra desde el defender. Root; aprovisionador "deploy-access" del Vagrantfile (run: always:
# sigue a la clave del defender y a la huella de esta máquina si cualquiera de las dos se rehace). En los nodos de control y,
# desde DAY367, también en el propio defender.
# Uso: argus_deploy_acceso.sh NOMBRE IP
#  - authorized_keys = SOLO la pública que dejó el aprovisionador deploy-key del defender: se reemplaza, no se añade.
#  - Sin sudo propio: solo el que ponga cada orden limitada (argus-aplicar-config, argus-etcd-nodo). Si queda el
#    NOPASSWD: ALL de DAY315, se quita.
#  - La huella de esta máquina se publica para que el defender la verifique (StrictHostKeyChecking=yes).
set -euo pipefail
LC_ALL=C; export LC_ALL
fallo() { echo "❌ deploy-access: $*"; exit 1; }
[ "$(id -u)" = 0 ] || fallo "hace falta root"
[[ "${1:-}" =~ ^[a-z0-9-]{1,32}$ ]] && [[ "${2:-}" =~ ^192\.168\.100\.[0-9]{1,3}$ ]] || fallo "NOMBRE='${1:-}' / IP='${2:-}' ausentes o mal formados"
DIR=/vagrant/dist/deploy
PUB=$DIR/argus_deploy_ed25519.pub
[ -s "$PUB" ] || fallo "falta $PUB (antes, desde el Mac: vagrant provision defender --provision-with deploy-key)"
grep -qE '^ssh-ed25519 [A-Za-z0-9+/=]+ argus-deploy@defender$' "$PUB" || fallo "$PUB no es una clave ed25519 de argus-deploy@defender"
id argus-deploy > /dev/null 2>&1 || useradd -m -s /bin/bash argus-deploy
install -d -m 0700 -o argus-deploy -g argus-deploy /home/argus-deploy/.ssh
install -m 0600 -o argus-deploy -g argus-deploy "$PUB" /home/argus-deploy/.ssh/authorized_keys
if [ -e /etc/sudoers.d/argus-deploy ]; then rm -f /etc/sudoers.d/argus-deploy; echo "deploy-access: quitado el NOPASSWD: ALL de argus-deploy"; fi
echo "$2 $(cut -d' ' -f1,2 /etc/ssh/ssh_host_ed25519_key.pub)" > "$DIR/known_hosts_$1"
echo "✅ deploy-access: argus-deploy autoriza $(ssh-keygen -lf "$PUB" | awk '{print $2}'); huella de la VM $(ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub | awk '{print $2}') en $DIR/known_hosts_$1"
