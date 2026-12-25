#!/usr/bin/env bash
# scripts/jenkins/test_jenkins_sin_root.sh — [JENKINS-SIN-ROOT-D364] DEBT-DESPLIEGUE-SIN-ROOT-001: ni Jenkins ni Ansible
# corren como root en el defender. Solo lectura. Defender, root (make test-jenkins-sin-root):
#   J1 la unidad de Jenkins, con sus drop-in, dice User=jenkins y Group=jenkins (lo que hará en el próximo arranque);
#   J2 el proceso es de jenkins, y su JAVA_HOME es el del drop-in: lo leyó al arrancar;
#   J3 nada de /var/lib/jenkins es de otro usuario (si ha corrido como root, queda rastro y como jenkins no arrancaría);
#   J4 jenkins no puede usar sudo;
#   J5 la clave de despliegue es de jenkins (0600, en un directorio 0700) y no queda ninguna en /root/.ssh;
#   J6 el Makefile lanza sus tres ansible-playbook del lab como jenkins, y ningún inventario apunta a /root.
# J1-J3, solo con Jenkins instalado (EMECAS no depende de él, decisión de Alonso DAY323); el resto, siempre. J1, J2, J4 y J6
# se prueban también contra datos malos: una comprobación que los diera por buenos es un fallo.
set -u
LC_ALL=C; export LC_ALL
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
CASA=/var/lib/jenkins
K=$CASA/.ssh/argus_deploy_ed25519
T=$(mktemp -d) || exit 1
trap 'rm -rf "$T"' EXIT
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }
no() { ! "$@"; }

unidad_bien() { [ "$(printf '%s\n' "$1" | sort | xargs)" = "Group=jenkins User=jenkins" ]; }       # salida de systemctl show
proceso_bien() { [ "$1" = jenkins ] && printf '%s\n' "$2" | grep -qxE 'JAVA_HOME=/usr/lib/jvm/temurin-[0-9]+-jdk-amd64'; }  # dueño, entorno
sudo_bien() { printf '%s\n' "$1" | grep -q '^User jenkins is not allowed to run sudo on '; }          # salida de sudo -l -U
repo_bien() {  # $1 = raíz: Makefile e inventarios
  local n m
  n=$(grep -c 'sudo -H -u jenkins ansible-playbook ' "$1/Makefile")
  m=$(grep -cE 'sudo (-H )?ansible-playbook' "$1/Makefile")
  [ "$n" = 3 ] && [ "$m" = 0 ] && ! grep -qF /root/ "$1/ansible/inventory/dev.yml" "$1/ansible/inventory/ejemplo-preprod/hosts.yml"
}

if dpkg-query -W -f='${Status}' jenkins 2> /dev/null | grep -q 'install ok installed'; then
  U=$(systemctl show -p User -p Group jenkins)
  unidad_bien "$U"; ver $? "J1 la unidad de Jenkins, como jenkins ($(printf '%s' "$U" | xargs))"
  P=$(systemctl show -p MainPID --value jenkins)
  if [ "${P:-0}" != 0 ]; then
    D=$(ps -o user= -p "$P" | xargs); E=$(tr '\0' '\n' < "/proc/$P/environ")
    proceso_bien "$D" "$E"; ver $? "J2 el proceso, de jenkins y con el Java del drop-in (dueño $D, $(printf '%s\n' "$E" | grep '^JAVA_HOME=' || echo 'sin JAVA_HOME'))"
  else
    ver 1 "J2 Jenkins está instalado pero no está en marcha"
  fi
  N=$(find "$CASA" -xdev ! -user jenkins 2> /dev/null | wc -l)
  [ "$N" = 0 ]; ver $? "J3 nada de $CASA es de otro usuario ($N)"
else
  echo "      J1-J3 no se comprueban: Jenkins no está instalado"
fi
S=$(sudo -l -U jenkins 2>&1)
sudo_bien "$S"; ver $? "J4 jenkins no puede usar sudo"
M=$(stat -c '%U %a' "$K" "$CASA/.ssh" 2> /dev/null | xargs)
[ "$M" = "jenkins 600 jenkins 700" ]; ver $? "J5 la clave de despliegue, de jenkins (${M:-no está en $K})"
[ ! -e /root/.ssh/argus_deploy_ed25519 ]; ver $? "J5 y ninguna en /root/.ssh"
repo_bien "$RAIZ"; ver $? "J6 el Makefile lanza Ansible como jenkins y los inventarios no usan /root"

# contra datos malos
no unidad_bien $'User=root\nGroup=root'; ver $? "J1 rechaza una unidad con User=root"
no unidad_bien 'User=jenkins'; ver $? "J1 rechaza una unidad sin Group=jenkins"
no proceso_bien root 'JAVA_HOME=/usr/lib/jvm/temurin-21-jdk-amd64'; ver $? "J2 rechaza un proceso de root"
no proceso_bien jenkins 'PATH=/usr/bin'; ver $? "J2 rechaza un proceso que no leyó el drop-in"
no sudo_bien $'User jenkins may run the following commands on defender:\n    (ALL) NOPASSWD: ALL'; ver $? "J4 rechaza un sudo para todo"
for v in Makefile ansible/inventory/dev.yml; do
  rm -rf "$T/r"; mkdir -p "$T/r/ansible/inventory/ejemplo-preprod"
  cp "$RAIZ/Makefile" "$T/r/"
  cp "$RAIZ/ansible/inventory/dev.yml" "$T/r/ansible/inventory/"
  cp "$RAIZ/ansible/inventory/ejemplo-preprod/hosts.yml" "$T/r/ansible/inventory/ejemplo-preprod/"
  sed -i 's/sudo -H -u jenkins ansible-playbook/sudo ansible-playbook/; s#/var/lib/jenkins/.ssh#/root/.ssh#' "$T/r/$v"
  no cmp -s "$RAIZ/$v" "$T/r/$v" && no repo_bien "$T/r"; ver $? "J6 rechaza $v como antes de DAY364"
done
if [ "$fallos" = 0 ]; then echo "[JENKINS-SIN-ROOT] RESULTADO PASA"; exit 0; fi
echo "[JENKINS-SIN-ROOT] RESULTADO FALLA ($fallos)"
exit 1
