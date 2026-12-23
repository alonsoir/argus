#!/usr/bin/env bash
# d364_medir_jenkins.sh — DAY364, DEBT-DESPLIEGUE-SIN-ROOT-001 (opción A): qué falla si Jenkins y Ansible corren como
# `jenkins` y no como root. Defender, root. No cambia nada de Jenkins, de Ansible ni de los nodos. Lo único que escribe es
# una copia temporal de la clave de despliegue en /dev/shm (0600, de jenkins), que se borra al salir: sin ella no se puede
# probar Ansible como jenkins. Uso (Mac):
#   vagrant ssh defender -c "sudo bash /vagrant/scripts/etcd_ha/d364_medir_jenkins.sh"
set -u
export LC_ALL=C
[ "$(id -u)" = 0 ] || { echo "hace falta root"; exit 1; }
id jenkins > /dev/null 2>&1 || { echo "no hay usuario jenkins en esta VM"; exit 1; }
K=/root/.ssh/argus_deploy_ed25519
T=$(mktemp -d /dev/shm/argus-d364.XXXXXX) || exit 1
trap 'rm -rf "$T"' EXIT
cd /vagrant || exit 1
como() { timeout 60 setpriv --reuid=jenkins --regid=jenkins --init-groups env -i HOME="$T/casa" PATH="$PATH" LC_ALL=C.UTF-8 "$@" < /dev/null; }
di() { printf '%-4s %s\n' "$1" "$2"; }

echo "== M1 Jenkins hoy"
di M1a "proceso: $(ps -o user=,pid= -p "$(systemctl show -p MainPID --value jenkins)" 2> /dev/null | xargs)"
di M1b "unidad del paquete: $(grep -hE '^(User|Group)=' /lib/systemd/system/jenkins.service /usr/lib/systemd/system/jenkins.service 2> /dev/null | sort -u | xargs)"
di M1c "drop-in: $(grep -hE '^(User|Group)=' /etc/systemd/system/jenkins.service.d/*.conf 2> /dev/null | xargs)"
di M1d "usuario: $(id jenkins)"
di M1e "/var/lib/jenkins por dueño: $(find /var/lib/jenkins -xdev -printf '%u\n' 2> /dev/null | sort | uniq -c | xargs)"
di M1f "trabajos configurados: $(find /var/lib/jenkins/jobs -mindepth 1 -maxdepth 1 -type d 2> /dev/null | wc -l)"
di M1g "¿tiene sudo?: $(sudo -l -U jenkins 2>&1 | tail -1 | xargs)"

echo "== M2 lo que jenkins puede leer (rc 0 = sí)"
install -d -m 0700 -o jenkins -g jenkins "$T/casa"
chmod 0711 "$T"
for f in "$K" /vagrant/ansible/playbooks/deploy_configs.yml /vagrant/dist/deploy/known_hosts_control-1 \
         /etc/ml-defender/firewall-acl-agent/firewall.json /etc/ml-defender/firewall-acl-agent/isolate.json \
         /etc/argus-pki/ca.crt; do
  como test -r "$f"; di M2 "rc=$? $f ($(stat -L -c '%U:%G %a' "$f" 2> /dev/null))"
done

echo "== M3 Ansible como jenkins, con una copia de la clave"
install -m 0600 -o jenkins -g jenkins "$K" "$T/casa/clave" || { echo "no se pudo copiar $K"; exit 1; }
como ansible etcd_members -i ansible/inventory/dev.yml -m ping -e "ansible_ssh_private_key_file=$T/casa/clave" > "$T/ping" 2>&1
di M3a "ping sin become: rc=$? pong=$(grep -c '"pong"' "$T/ping")"
como ansible etcd_members -i ansible/inventory/dev.yml -b -m command -a 'id -un' -e "ansible_ssh_private_key_file=$T/casa/clave" > "$T/become" 2>&1
di M3b "con become (el NOPASSWD: ALL de hoy): rc=$? root=$(grep -c '^root' "$T/become")"
como ansible etcd_members -i ansible/inventory/dev.yml -m ping > "$T/sin" 2>&1
di M3c "ping con la clave del inventario (/root/.ssh): rc=$? pong=$(grep -c '"pong"' "$T/sin")"
grep -hiE 'warn|denied|error' "$T/ping" "$T/become" "$T/sin" | sort | uniq -c | cut -c1-200 | sed -n '1,10p'

echo "== M4 --check-config como jenkins, con el JSON instalado"
for c in "ml-detector ml_detector_config.json" "sniffer sniffer.json" "firewall-acl-agent firewall.json"; do
  set -- $c
  como env LD_LIBRARY_PATH=/usr/local/lib "/vagrant/$1/build-production/$1" --check-config -c "/etc/ml-defender/$1/$2" > "$T/chk" 2>&1
  di M4 "$1 rc=$? $(grep -oE 'resultado=.*etcd_fatales=[0-9]+' "$T/chk" | tail -1)"
  grep -aE '^\[CONFIG-(AVISO|DEFAULT|ERROR)\]' "$T/chk" | grep -oE 'campo=[^ ]+|motivo=[^ ]+' | xargs -n2 | sed 's/^/       /'
done
echo "== fin"
