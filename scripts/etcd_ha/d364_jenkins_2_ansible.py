#!/usr/bin/env python3
# d364_jenkins_2_ansible.py - la clave de despliegue y Ansible, del usuario jenkins [JENKINS-SIN-ROOT-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "2a4d0e17a581793e08dbeade3fda1568d71d7155aef6534dad3aae5ae7e92099",
"llegada": "348e7caaaaa45cdfd99c36ee7a58f2a2c7b9f37b7701eabfbe461d6b0e252217",
"anclas": [
[
"\t@echo \"\"\n\ndeploy-configs:\n\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --diff\"\n\n# [INVENTARIO-FUERA-D315] preproducci\u00f3n/producci\u00f3n: el inventario NO est\u00e1 en este repo (es p\u00fablico). Uso:\n",
"\t@echo \"\"\n\n# [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, no como root (tambi\u00e9n etcd-cluster-deploy): la clave de\n# despliegue es suya.\ndeploy-configs:\n\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --diff\"\n\n# [INVENTARIO-FUERA-D315] preproducci\u00f3n/producci\u00f3n: el inventario NO est\u00e1 en este repo (es p\u00fablico). Uso:\n"
],
[
"ETCD_CLUSTER_ARGS ?=\netcd-cluster-deploy:\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/etcd_cluster.yml --diff $(ETCD_CLUSTER_ARGS)\"\n\n# [ETCD-CLUSTER-D324] el cl\u00faster de verdad (VMs arriba): idempotencia, miembros de la lista, replicaci\u00f3n, TLS, hashkv\n",
"ETCD_CLUSTER_ARGS ?=\netcd-cluster-deploy:\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/etcd_cluster.yml --diff $(ETCD_CLUSTER_ARGS)\"\n\n# [ETCD-CLUSTER-D324] el cl\u00faster de verdad (VMs arriba): idempotencia, miembros de la lista, replicaci\u00f3n, TLS, hashkv\n"
]
]
},
{
"ruta": "Vagrantfile",
"partida": "14f65174de67916bb8cdc9ab7a1e990c61532a1acfd3e9f6de3e79610784b39f",
"llegada": "4a0f982c166a644c1515db9be8eced7b1260ad2243719f38ca0f5c377f33825b",
"anclas": [
[
"    VAULT_ENTERPRISE\n\n    # [DEPLOY-SSH-D315] DEBT-ANSIBLE-DEPLOY-CONFIGS-001 paso 2a: clave de despliegue de Ansible/Jenkins (Jenkins corre\n    # como root en dev). Se genera aqu\u00ed y la privada nunca sale del defender; solo la p\u00fablica se deja en\n    # /vagrant/dist/deploy/ (fuera de git) para que la VM etcd la autorice (provisioner deploy-access). run: always: si el\n    # defender se rehace, la clave nueva se publica y basta con: vagrant provision control-1 --provision-with deploy-access\n    defender.vm.provision \"shell\", name: \"deploy-key\", run: \"always\", inline: <<-'DEPLOY_KEY'\n      set -e\n      K=/root/.ssh/argus_deploy_ed25519\n      install -d -m 0700 -o root -g root /root/.ssh\n      if [ ! -f \"$K\" ]; then\n        ssh-keygen -q -t ed25519 -N \"\" -C \"argus-deploy@defender\" -f \"$K\"\n        echo \"\u2705 deploy-key: clave de despliegue nueva\"\n      fi\n      chmod 0600 \"$K\"\n      mkdir -p /vagrant/dist/deploy\n      cp \"$K.pub\" /vagrant/dist/deploy/argus_deploy_ed25519.pub\n      echo \"\u2705 deploy-key: $(ssh-keygen -lf \"$K.pub\" | awk '{print $2}') publicada en /vagrant/dist/deploy/ (solo la p\u00fablica)\"\n    DEPLOY_KEY\n\n    # [PKI-DEFENDER-D316] DEBT-ETCD-HA-TLS-RAFT-001 paso 5, decisi\u00f3n E4 de Alonso (DAY316): certificados de cliente de\n",
"    VAULT_ENTERPRISE\n\n    # [DEPLOY-SSH-D315] DEBT-ANSIBLE-DEPLOY-CONFIGS-001 paso 2a: clave de despliegue de Ansible/Jenkins, del usuario jenkins\n    # [JENKINS-SIN-ROOT-D364]. Se genera aqu\u00ed y la privada nunca sale del defender; solo la p\u00fablica se deja en\n    # /vagrant/dist/deploy/ (fuera de git) para que la VM etcd la autorice (provisioner deploy-access). run: always: si el\n    # defender se rehace, la clave nueva se publica y basta con: vagrant provision control-1 --provision-with deploy-access\n    defender.vm.provision \"shell\", name: \"deploy-key\", run: \"always\",\n      inline: \"bash /vagrant/scripts/jenkins/clave_despliegue.sh /vagrant/dist/deploy\"\n\n    # [PKI-DEFENDER-D316] DEBT-ETCD-HA-TLS-RAFT-001 paso 5, decisi\u00f3n E4 de Alonso (DAY316): certificados de cliente de\n"
]
]
},
{
"ruta": "ansible/inventory/dev.yml",
"partida": "b0f3ed5d863431899921ca12ed074a083c9a255ec3e67d5cef5aebed903072bc",
"llegada": "ba5f67fe2002d61aff7ad3054c5c3f7c09d026326381cdbab4250572bccc5b78",
"anclas": [
[
"# aRGus NDR -- inventario dev (laboratorio Vagrant)\n# [DEPLOY-SSH-D315] Ansible corre en el defender como root (igual que Jenkins): el defender en local y la VM etcd por SSH\n# con la clave de despliegue (provisioner deploy-key del defender) y la huella publicada por la VM (provisioner\n# deploy-access). El grupo etcd_servers es el que usa el play del etcd-server (paso 2b).\nall:\n  children:\n",
"# aRGus NDR -- inventario dev (laboratorio Vagrant)\n# [DEPLOY-SSH-D315] [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, nunca como root: el defender en local\n# y la VM etcd por SSH con la clave de despliegue de jenkins (provisioner deploy-key del defender) y la huella publicada\n# por la VM (provisioner deploy-access). El grupo etcd_servers es el que usa el play del etcd-server (paso 2b).\nall:\n  children:\n"
],
[
"          ansible_host: 192.168.100.20\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /root/.ssh/argus_deploy_ed25519\n          # ansible.cfg lleva host_key_checking = False: sin esta l\u00ednea Ansible antepone StrictHostKeyChecking=no y ssh se\n          # queda con la primera opci\u00f3n (medido DAY315: con una huella falsa conectaba igual)\n",
"          ansible_host: 192.168.100.20\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          # ansible.cfg lleva host_key_checking = False: sin esta l\u00ednea Ansible antepone StrictHostKeyChecking=no y ssh se\n          # queda con la primera opci\u00f3n (medido DAY315: con una huella falsa conectaba igual)\n"
],
[
"          ansible_host: 192.168.100.21\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /root/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-2 -o StrictHostKeyChecking=yes\"\n",
"          ansible_host: 192.168.100.21\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-2 -o StrictHostKeyChecking=yes\"\n"
],
[
"          ansible_host: 192.168.100.22\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /root/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-3 -o StrictHostKeyChecking=yes\"\n",
"          ansible_host: 192.168.100.22\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-3 -o StrictHostKeyChecking=yes\"\n"
]
]
},
{
"ruta": "ansible/inventory/ejemplo-preprod/hosts.yml",
"partida": "85cf222164f57417530e44f2e70c93ef952845772d8656b36fa8873ed6f89fce",
"llegada": "15071eb8d4cd66a8d0e4f1a357686344d00785cece8d29be37006b32a2f9b189",
"anclas": [
[
"      vars:\n        ansible_user: argus-deploy\n        ansible_ssh_private_key_file: /root/.ssh/argus_deploy_ed25519\n        ansible_host_key_checking: true\n        ansible_ssh_common_args: \"-o UserKnownHostsFile=/etc/argus-deploy/known_hosts -o StrictHostKeyChecking=yes\"\n",
"      vars:\n        ansible_user: argus-deploy\n        ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n        ansible_host_key_checking: true\n        ansible_ssh_common_args: \"-o UserKnownHostsFile=/etc/argus-deploy/known_hosts -o StrictHostKeyChecking=yes\"\n"
]
]
},
{
"ruta": "scripts/jenkins/clave_despliegue.sh",
"partida": null,
"llegada": "0e7bbfdfcb879f7a7e9ad31d845e4128f68a76447b30c735b2234560f8dc137e",
"contenido": "#!/usr/bin/env bash\n# scripts/jenkins/clave_despliegue.sh \u2014 [JENKINS-SIN-ROOT-D364] DEBT-DESPLIEGUE-SIN-ROOT-001 (opci\u00f3n A, decisi\u00f3n de Alonso\n# DAY364): la clave SSH con la que Ansible entra en los nodos como argus-deploy es del usuario jenkins, no de root. Lo llama\n# el aprovisionador deploy-key del defender (run: always). Uso (defender, root): bash clave_despliegue.sh <dir de la p\u00fablica>\n#  - El usuario jenkins existe aunque Jenkins no se haya podido instalar (rc 3 de jenkins_instalar.sh): el EMECAS despliega\n#    con \u00e9l y no depende de Jenkins (decisi\u00f3n de Alonso DAY323). Es el mismo que crea el paquete, que lo respeta si ya est\u00e1.\n#  - La clave de antes (/root/.ssh, DAY315) se traslada: es la misma y los nodos la siguen autorizando.\n#  - Root no escribe ni lee dentro del directorio de jenkins: lo hace jenkins (un enlace puesto ah\u00ed no enga\u00f1a a root).\n# La privada nunca sale del defender; la p\u00fablica queda en <dir>/argus_deploy_ed25519.pub.\nset -eu\nDEST=${1:?uso: clave_despliegue.sh <directorio de la p\u00fablica>}\nCASA=/var/lib/jenkins\nK=$CASA/.ssh/argus_deploy_ed25519\nVIEJA=/root/.ssh/argus_deploy_ed25519\n[ \"$(id -u)\" = 0 ] || { echo \"\u274c deploy-key: hace falta root\"; exit 1; }\nif ! id jenkins > /dev/null 2>&1; then\n  adduser --system --quiet --group --home \"$CASA\" --no-create-home --shell /bin/bash --gecos Jenkins jenkins\n  echo \"\u2705 deploy-key: usuario jenkins creado\"\nfi\n[ -d \"$CASA\" ] || install -d -m 0755 -o jenkins -g jenkins \"$CASA\"\njk() { runuser -u jenkins -- \"$@\"; }\njk mkdir -p \"$CASA/.ssh\"\njk chmod 0700 \"$CASA/.ssh\"\nif [ -f \"$VIEJA\" ]; then\n  if ! jk test -s \"$K\"; then\n    # shellcheck disable=SC2016\n    jk sh -c 'umask 077; cat > \"$1\"' sh \"$K\" < \"$VIEJA\"\n    # shellcheck disable=SC2016\n    # la p\u00fablica se rehace desde la privada; -y puede a\u00f1adir el comentario: se quedan los dos primeros campos y el nuestro\n    jk sh -c 'P=$(ssh-keygen -y -P \"\" -f \"$1\" | cut -d\" \" -f1,2) && echo \"$P argus-deploy@defender\" > \"$1.pub\"' sh \"$K\"\n    [ \"$(jk cut -d' ' -f1,2 \"$K.pub\")\" = \"$(ssh-keygen -y -P \"\" -f \"$VIEJA\" | cut -d' ' -f1,2)\" ] \\\n      || { echo \"\u274c deploy-key: la clave trasladada no es la de $VIEJA; no se borra\"; exit 1; }\n    echo \"\u2705 deploy-key: clave de $VIEJA trasladada a $K\"\n  fi\n  rm -f \"$VIEJA\" \"$VIEJA.pub\"\nfi\nif ! jk test -s \"$K\"; then\n  jk rm -f \"$K\" \"$K.pub\"\n  jk ssh-keygen -q -t ed25519 -N \"\" -C \"argus-deploy@defender\" -f \"$K\"\n  echo \"\u2705 deploy-key: clave de despliegue nueva\"\nfi\njk chmod 0600 \"$K\"\nmkdir -p \"$DEST\"\njk cat \"$K.pub\" > \"$DEST/argus_deploy_ed25519.pub\"\necho \"\u2705 deploy-key: $(ssh-keygen -lf \"$DEST/argus_deploy_ed25519.pub\" | awk '{print $2}') publicada en $DEST (solo la p\u00fablica); la privada, de jenkins en $K\"\n"
}
]
""")
REQUIERE = {
    "scripts/jenkins/jenkins_instalar.sh": "889feca5f47636de11f966f520db534b050ead782c3cc6287e748a31ddb3a764"
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
for ruta, esperado in REQUIERE.items():
    if not os.path.isfile(ruta) or sha(open(ruta, "rb").read()) != esperado:
        fuera("antes va el parcheador anterior (" + ruta + " no tiene su sha256 de llegada)")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo = c["contenido"]
        modo = 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + ": sha256 " + sha(datos) + (" (ya aplicado)" if sha(datos) == c["llegada"] else ", esperado " + c["partida"]))
        nuevo = datos.decode("utf-8")
        for viejo, pone in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces: " + ascii(viejo[:60]))
            nuevo = nuevo.replace(viejo, pone)
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + ": el resultado no da el sha256 de llegada")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    tmp = ruta + ".d364.tmp"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print(sha(nuevo) + "  " + ruta)
print("OK: " + str(len(salida)) + " ficheros")
