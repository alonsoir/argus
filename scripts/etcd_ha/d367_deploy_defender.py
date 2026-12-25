#!/usr/bin/env python3
# d367_deploy_defender.py - el defender se despliega por SSH con argus-deploy, como los nodos [DEPLOY-DEFENDER-D367]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "b2e8f2d4e46679c3d0c0a3111b6d3f2bc9a24b4111eed5c9256effaadbb5006a",
"llegada": "74fbf7f9505a802fb759c7d2fa56d0cdb22a191f505e62578d4cf56f0c95a90a",
"anclas": [
[
"\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c \"cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_aplicar_config.py\" < /dev/null && \\\n\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c \"sudo bash /vagrant/scripts/despliegue/test_aplicar_config_vm.sh\" < /dev/null\n\n# [ARGUS-DEPLOY-LIMITADO-D366] (Mac): argus-etcd-nodo (unittest, en el primer nodo) y, en cada nodo del plano de control, que\n# argus-deploy no puede ejecutar como root nada m\u00e1s que las \u00f3rdenes del despliegue\n.PHONY: test-argus-deploy\ntest-argus-deploy:\n\t@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \\\n",
"\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c \"cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_aplicar_config.py\" < /dev/null && \\\n\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c \"sudo bash /vagrant/scripts/despliegue/test_aplicar_config_vm.sh\" < /dev/null\n\n# [ARGUS-DEPLOY-LIMITADO-D366] (Mac): argus-etcd-nodo (unittest, en el primer nodo) y, en cada nodo del plano de control y en\n# el defender [DEPLOY-DEFENDER-D367], que argus-deploy no puede ejecutar como root nada m\u00e1s que las \u00f3rdenes del despliegue\n.PHONY: test-argus-deploy\ntest-argus-deploy:\n\t@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \\\n"
],
[
"\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh $$(echo $$N | cut -d' ' -f1) -c \"cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_etcd_nodo.py\" < /dev/null || exit 1; \\\n\t  for n in $$N; do \\\n\t    perl scripts/emecas/con_limite.pl $$L vagrant ssh $$n -c \"sudo bash /vagrant/scripts/despliegue/test_argus_deploy_vm.sh\" < /dev/null || exit 1; \\\n\t  done\n\n# [CLAVE-BRONCE-D326] (Mac): tests de scripts/bronze_key/clave_bronce.py (unittest, biblioteca est\u00e1ndar, sin red) con el\n# Python del defender, donde se ejecuta la orden: el bloque etcd del JSON, la respuesta de /secrets/valid/{c} y la orden.\n",
"\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh $$(echo $$N | cut -d' ' -f1) -c \"cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_etcd_nodo.py\" < /dev/null || exit 1; \\\n\t  for n in $$N; do \\\n\t    perl scripts/emecas/con_limite.pl $$L vagrant ssh $$n -c \"sudo bash /vagrant/scripts/despliegue/test_argus_deploy_vm.sh\" < /dev/null || exit 1; \\\n\t  done; \\\n\t  perl scripts/emecas/con_limite.pl $$L vagrant ssh defender -c \"sudo bash /vagrant/scripts/despliegue/test_argus_deploy_vm.sh defender\" < /dev/null\n\n# [CLAVE-BRONCE-D326] (Mac): tests de scripts/bronze_key/clave_bronce.py (unittest, biblioteca est\u00e1ndar, sin red) con el\n# Python del defender, donde se ejecuta la orden: el bloque etcd del JSON, la respuesta de /secrets/valid/{c} y la orden.\n"
]
]
},
{
"ruta": "Vagrantfile",
"partida": "19772c8f902da742476c63ef96b8c7b5675115b0b9f29a84da775964d2cee7c8",
"llegada": "729a877c03c49de4075bbdb6c25aa3dfe65bdbc4672b27a07b07c651c14b6c45",
"anclas": [
[
"    # defender se rehace, la clave nueva se publica y basta con: vagrant provision control-1 --provision-with deploy-access\n    defender.vm.provision \"shell\", name: \"deploy-key\", run: \"always\",\n      inline: \"bash /vagrant/scripts/jenkins/clave_despliegue.sh /vagrant/dist/deploy\"\n\n    # [PKI-DEFENDER-D316] DEBT-ETCD-HA-TLS-RAFT-001 paso 5, decisi\u00f3n E4 de Alonso (DAY316): certificados de cliente de\n    # los componentes del defender para hablar con el etcd-server por mTLS (CN = OU = nombre del componente). Igual que\n",
"    # defender se rehace, la clave nueva se publica y basta con: vagrant provision control-1 --provision-with deploy-access\n    defender.vm.provision \"shell\", name: \"deploy-key\", run: \"always\",\n      inline: \"bash /vagrant/scripts/jenkins/clave_despliegue.sh /vagrant/dist/deploy\"\n    # [DEPLOY-DEFENDER-D367] el defender se despliega como los nodos de control: Ansible entra por SSH como argus-deploy, que\n    # solo puede ejecutar como root argus-aplicar-config con los componentes de provisioning/aplicar-config/defender.json\n    # (arranque=manual: en el lab los arranca el Makefile, en tmux). make test-argus-deploy\n    defender.vm.provision \"shell\", name: \"deploy-access\", run: \"always\", args: [\"defender\", \"192.168.100.1\"],\n      inline: 'bash /vagrant/scripts/despliegue/argus_deploy_acceso.sh \"$@\"'\n    defender.vm.provision \"shell\", name: \"aplicar-config\", run: \"always\",\n      inline: \"bash /vagrant/scripts/despliegue/argus_aplicar_config_instalar.sh defender\"\n\n    # [PKI-DEFENDER-D316] DEBT-ETCD-HA-TLS-RAFT-001 paso 5, decisi\u00f3n E4 de Alonso (DAY316): certificados de cliente de\n    # los componentes del defender para hablar con el etcd-server por mTLS (CN = OU = nombre del componente). Igual que\n"
]
]
},
{
"ruta": "ansible/inventory/dev.yml",
"partida": "ba5f67fe2002d61aff7ad3054c5c3f7c09d026326381cdbab4250572bccc5b78",
"llegada": "e3c808996ff98834bc271eb5563afdf823614b0b7798e020a030abcf90e28182",
"anclas": [
[
"# aRGus NDR -- inventario dev (laboratorio Vagrant)\n# [DEPLOY-SSH-D315] [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, nunca como root: el defender en local\n# y la VM etcd por SSH con la clave de despliegue de jenkins (provisioner deploy-key del defender) y la huella publicada\n# por la VM (provisioner deploy-access). El grupo etcd_servers es el que usa el play del etcd-server (paso 2b).\nall:\n  children:\n    argus_dev:\n      hosts:\n        defender:\n          ansible_host: 192.168.56.20\n          ansible_user: vagrant\n          ansible_connection: local\n          ansible_ssh_private_key_file: .vagrant/machines/defender/virtualbox/private_key\n          ansible_ssh_common_args: \"-o StrictHostKeyChecking=no\"\n        control-1:\n          ansible_host: 192.168.100.20\n          ansible_user: argus-deploy\n",
"# aRGus NDR -- inventario dev (laboratorio Vagrant)\n# [DEPLOY-SSH-D315] [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, nunca como root, y entra en todas las\n# m\u00e1quinas por SSH con la clave de despliegue de jenkins (provisioner deploy-key del defender) y la huella publicada por\n# cada una (provisioner deploy-access), tambi\u00e9n en el propio defender [DEPLOY-DEFENDER-D367]: jenkins no tiene sudo, y\n# argus-deploy solo el de las \u00f3rdenes del despliegue. El grupo etcd_servers es el del play del etcd-server (paso 2b).\nall:\n  children:\n    argus_dev:\n      hosts:\n        defender:\n          ansible_host: 192.168.100.1\n          ansible_user: argus-deploy\n          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_defender -o StrictHostKeyChecking=yes\"\n        control-1:\n          ansible_host: 192.168.100.20\n          ansible_user: argus-deploy\n"
]
]
},
{
"ruta": "provisioning/wazuh/argus/shared/argus-defender/agent.conf",
"partida": "bddfffd244e1ece09d9cca1d9ea6b81b67ece6d4f3223fde330bf991b0a23115",
"llegada": "128aedcc5299fa4e7e85b195ec779d6b86c98bb94e3f8c40b4ae6e1797c4b845",
"anclas": [
[
"    <filter field=\"MESSAGE\">^ARGUS-SPOOF-(IF|MAC) </filter>\n  </localfile>\n\n  <!-- Eventos de Falco -->\n  <localfile>\n    <log_format>json</log_format>\n",
"    <filter field=\"MESSAGE\">^ARGUS-SPOOF-(IF|MAC) </filter>\n  </localfile>\n\n  <!-- [DEPLOY-DEFENDER-D367] resultado de cada despliegue de configuraci\u00f3n (argus-aplicar-config), como en argus-control -->\n  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-aplicar-config$</filter>\n  </localfile>\n\n  <!-- Eventos de Falco -->\n  <localfile>\n    <log_format>json</log_format>\n"
]
]
},
{
"ruta": "scripts/despliegue/argus_deploy_acceso.sh",
"partida": "a5b483e00649844bc36c072613812cf8ae570b1ab9b35730a9cac41b7cd2d3a4",
"llegada": "32c64425a93d9927c407c6958cbbc768678a6c60a1ce7c59987034b7228ec805",
"anclas": [
[
"#!/usr/bin/env bash\n# scripts/despliegue/argus_deploy_acceso.sh \u2014 [ARGUS-DEPLOY-LIMITADO-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 3: el usuario\n# argus-deploy, con el que Ansible entra desde el defender. Root; aprovisionador \"deploy-access\" del Vagrantfile (run: always:\n# sigue a la clave del defender y a la huella de esta m\u00e1quina si cualquiera de las dos se rehace).\n# Uso: argus_deploy_acceso.sh NOMBRE IP\n#  - authorized_keys = SOLO la p\u00fablica que dej\u00f3 el aprovisionador deploy-key del defender: se reemplaza, no se a\u00f1ade.\n#  - Sin sudo propio: solo el que ponga cada orden limitada (argus-aplicar-config, argus-etcd-nodo). Si queda el\n",
"#!/usr/bin/env bash\n# scripts/despliegue/argus_deploy_acceso.sh \u2014 [ARGUS-DEPLOY-LIMITADO-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 3: el usuario\n# argus-deploy, con el que Ansible entra desde el defender. Root; aprovisionador \"deploy-access\" del Vagrantfile (run: always:\n# sigue a la clave del defender y a la huella de esta m\u00e1quina si cualquiera de las dos se rehace). En los nodos de control y,\n# desde DAY367, tambi\u00e9n en el propio defender.\n# Uso: argus_deploy_acceso.sh NOMBRE IP\n#  - authorized_keys = SOLO la p\u00fablica que dej\u00f3 el aprovisionador deploy-key del defender: se reemplaza, no se a\u00f1ade.\n#  - Sin sudo propio: solo el que ponga cada orden limitada (argus-aplicar-config, argus-etcd-nodo). Si queda el\n"
]
]
},
{
"ruta": "scripts/despliegue/test_argus_deploy_vm.sh",
"partida": "07eb5456d2445d08ecf7fbe65e7956e088051b351ce3e6cdbf19f47d99461461",
"llegada": "b539327d1ca06e74c86fb1f121472fec134e5c8c8adb400482afa09398b6722c",
"anclas": [
[
"#!/usr/bin/env bash\n# scripts/despliegue/test_argus_deploy_vm.sh \u2014 [ARGUS-DEPLOY-LIMITADO-D366] en un nodo del plano de control: argus-deploy solo\n# puede ejecutar como root las \u00f3rdenes del despliegue. Root; make test-argus-deploy lo pasa en cada nodo. Solo lectura.\n#   D1 lo que sudo le deja es exactamente la lista esperada (en el nodo del etcd-server, tambi\u00e9n argus-aplicar-config);\n#   D2 una orden permitida funciona, y ni un argumento de m\u00e1s ni ninguna otra orden pasan;\n#   D3 no est\u00e1 en ning\u00fan grupo aparte del suyo, y las \u00f3rdenes y lo que ejecutan como root solo los puede escribir root.\n# D1 y D3 se prueban tambi\u00e9n contra datos malos: una comprobaci\u00f3n que los diera por buenos es un fallo.\nset -u\nLC_ALL=C; export LC_ALL\n[ \"$(id -u)\" = 0 ] || { echo \"\u274c hace falta root\"; exit 1; }\nRAIZ=$(cd \"$(dirname \"$0\")/../..\" && pwd)\nfallos=0\nver() { if [ \"$1\" = 0 ]; then echo \"PASA  $2\"; else echo \"FALLA $2\"; fallos=$((fallos + 1)); fi; }\nno() { ! \"$@\"; }\nS=/usr/local/sbin\nR='(root) NOPASSWD:'  # aparte: ggshield toma por contrase\u00f1a lo que sigue a \u00abPASSWD:\u00bb\nESPERADO=$(for v in estado aplicar arrancar reiniciar miembros salud rbac comprobar; do echo \"$R $S/argus-etcd-nodo $v\"; done)\nEJECUTA=\"$S/argus-etcd-nodo /usr/local/bin/etcd /usr/local/bin/etcdctl\"\nif [ -e /opt/argus/etcd-server ]; then\n  ESPERADO=\"$ESPERADO\n$R $S/argus-aplicar-config etcd-server\"\n  EJECUTA=\"$EJECUTA $S/argus-aplicar-config $(find /opt/argus/etcd-server | xargs)\"\n",
"#!/usr/bin/env bash\n# scripts/despliegue/test_argus_deploy_vm.sh \u2014 [ARGUS-DEPLOY-LIMITADO-D366] en un nodo del plano de control o, con el\n# argumento \u00abdefender\u00bb, en el defender [DEPLOY-DEFENDER-D367]: argus-deploy solo puede ejecutar como root las \u00f3rdenes del\n# despliegue. Root; make test-argus-deploy lo pasa en cada m\u00e1quina. Solo lectura.\n#   D1 lo que sudo le deja es exactamente la lista esperada (en el nodo del etcd-server, tambi\u00e9n argus-aplicar-config);\n#   D2 una orden permitida funciona, y ni un argumento de m\u00e1s ni ninguna otra orden pasan;\n#   D3 no est\u00e1 en ning\u00fan grupo aparte del suyo, y las \u00f3rdenes y lo que ejecutan como root solo los puede escribir root.\n#   D4 (defender) Ansible, como jenkins, entra con el inventario del lab y es argus-deploy; con otra huella, no entra.\n# En el defender del lab los binarios est\u00e1n en /vagrant (son del usuario vagrant, que ya es administrador): de ellos se exige\n# que argus-deploy no los pueda escribir. D1 y D3 se prueban tambi\u00e9n contra datos malos: una comprobaci\u00f3n que los diera por buenos es un fallo.\nset -u\nLC_ALL=C; export LC_ALL\n[ \"$(id -u)\" = 0 ] || { echo \"\u274c hace falta root\"; exit 1; }\nRAIZ=$(cd \"$(dirname \"$0\")/../..\" && pwd)\ncase \"${1:-nodo}\" in nodo|defender) MAQUINA=${1:-nodo};; *) echo \"uso: $0 [defender]\"; exit 2;; esac\nfallos=0\nver() { if [ \"$1\" = 0 ]; then echo \"PASA  $2\"; else echo \"FALLA $2\"; fallos=$((fallos + 1)); fi; }\nno() { ! \"$@\"; }\nS=/usr/local/sbin\nR='(root) NOPASSWD:'  # aparte: ggshield toma por contrase\u00f1a lo que sigue a \u00abPASSWD:\u00bb\nif [ \"$MAQUINA\" = defender ]; then\n  ESPERADO=$(for c in sniffer ml-detector isolate firewall-acl-agent; do echo \"$R $S/argus-aplicar-config $c\"; done)\n  EJECUTA=\"$S/argus-aplicar-config /etc/argus-aplicar-config /etc/argus-aplicar-config/config.json\"\n  QUITA=' isolate$'\nelse\n  ESPERADO=$(for v in estado aplicar arrancar reiniciar miembros salud rbac comprobar; do echo \"$R $S/argus-etcd-nodo $v\"; done)\n  EJECUTA=\"$S/argus-etcd-nodo /usr/local/bin/etcd /usr/local/bin/etcdctl\"\n  QUITA=' salud$'\nfi\nif [ \"$MAQUINA\" = nodo ] && [ -e /opt/argus/etcd-server ]; then\n  ESPERADO=\"$ESPERADO\n$R $S/argus-aplicar-config etcd-server\"\n  EJECUTA=\"$EJECUTA $S/argus-aplicar-config $(find /opt/argus/etcd-server | xargs)\"\n"
],
[
"permisos_bien \"$L\"; ver $? \"D1 sudo le deja exactamente $(printf '%s\\n' \"$ESPERADO\" | wc -l) \u00f3rdenes\"\nno permisos_bien \"$L\n    (ALL) NOPASSWD: ALL\"; ver $? \"D1 rechaza un sudo para todo\"\nno permisos_bien \"$(printf '%s\\n' \"$L\" | grep -v ' salud$')\"; ver $? \"D1 rechaza que falte una\"\n\nO=$(como \"$S/argus-etcd-nodo\" estado); R=$?\n[ \"$R\" = 0 ] && [ \"$O\" = '{\"faltan\": [], \"datos\": true}' ]; ver $? \"D2 argus-etcd-nodo estado (rc $R): $O\"\nprohibido() { local s r; s=$(como \"$@\"); r=$?; [ \"$r\" = 1 ] && grep -q 'sudo: a password is required' <<< \"$s\"; ver $? \"D2 sudo no le deja: $*\"; }\nprohibido /bin/sh -c id\nprohibido \"$S/argus-etcd-nodo\"\nprohibido \"$S/argus-etcd-nodo\" salud otro\nprohibido /usr/bin/systemctl restart etcd\nprohibido /usr/local/bin/etcdctl version\nprohibido /usr/bin/cat /etc/etcd/tls/etcd.key\n\n[ \"$(id -nG argus-deploy)\" = argus-deploy ]; ver $? \"D3 sin m\u00e1s grupos que el suyo ($(id -nG argus-deploy))\"\n# shellcheck disable=SC2086\nde_root $EJECUTA; ver $? \"D3 lo que se ejecuta como root es de root y nadie m\u00e1s lo escribe ($(wc -w <<< \"$EJECUTA\") rutas)\"\nT=$(mktemp -d); trap 'rm -rf \"$T\"' EXIT\n: > \"$T/x\"; chmod 0775 \"$T/x\"; no de_root \"$T/x\" > /dev/null; ver $? \"D3 rechaza un fichero que escribe el grupo\"\nchmod 0755 \"$T/x\"; chown argus-deploy \"$T/x\"; no de_root \"$T/x\" > /dev/null; ver $? \"D3 rechaza un fichero de otro usuario\"\ncmp -s \"$RAIZ/scripts/despliegue/argus_etcd_nodo.py\" \"$S/argus-etcd-nodo\"; ver $? \"D3 la orden es la del repo\"\n\nif [ \"$fallos\" = 0 ]; then echo \"[ARGUS-DEPLOY] $(hostname) RESULTADO PASA\"; exit 0; fi\necho \"[ARGUS-DEPLOY] $(hostname) RESULTADO FALLA ($fallos)\"\n",
"permisos_bien \"$L\"; ver $? \"D1 sudo le deja exactamente $(printf '%s\\n' \"$ESPERADO\" | wc -l) \u00f3rdenes\"\nno permisos_bien \"$L\n    (ALL) NOPASSWD: ALL\"; ver $? \"D1 rechaza un sudo para todo\"\nno permisos_bien \"$(printf '%s\\n' \"$L\" | grep -v \"$QUITA\")\"; ver $? \"D1 rechaza que falte una\"\n\nprohibido() { local s r; s=$(como \"$@\"); r=$?; [ \"$r\" = 1 ] && grep -q 'sudo: a password is required' <<< \"$s\"; ver $? \"D2 sudo no le deja: $*\"; }\nprohibido /bin/sh -c id\nif [ \"$MAQUINA\" = defender ]; then\n  # sin JSON por la entrada la orden no llega a mirar ning\u00fan fichero: prueba el sudo sin desplegar nada\n  O=$(como \"$S/argus-aplicar-config\" sniffer); R=$?\n  [ \"$R\" = 1 ] && grep -q 'comp=sniffer resultado=rechazado .* usuario=argus-deploy .*no ha llegado ning\u00fan JSON' <<< \"$O\"\n  ver $? \"D2 argus-aplicar-config sniffer se ejecuta y, sin JSON, lo rechaza (rc $R)\"\n  prohibido \"$S/argus-aplicar-config\"\n  prohibido \"$S/argus-aplicar-config\" etcd-server\n  prohibido \"$S/argus-aplicar-config\" sniffer otro\n  prohibido /usr/bin/systemctl stop falco-modern-bpf\n  prohibido /usr/bin/cat /etc/argus-pki/firewall-acl-agent.key\nelse\n  O=$(como \"$S/argus-etcd-nodo\" estado); R=$?\n  [ \"$R\" = 0 ] && [ \"$O\" = '{\"faltan\": [], \"datos\": true}' ]; ver $? \"D2 argus-etcd-nodo estado (rc $R): $O\"\n  prohibido \"$S/argus-etcd-nodo\"\n  prohibido \"$S/argus-etcd-nodo\" salud otro\n  prohibido /usr/bin/systemctl restart etcd\n  prohibido /usr/local/bin/etcdctl version\n  prohibido /usr/bin/cat /etc/etcd/tls/etcd.key\nfi\n\n[ \"$(id -nG argus-deploy)\" = argus-deploy ]; ver $? \"D3 sin m\u00e1s grupos que el suyo ($(id -nG argus-deploy))\"\n# shellcheck disable=SC2086\nde_root $EJECUTA; ver $? \"D3 lo que se ejecuta como root es de root y nadie m\u00e1s lo escribe ($(wc -w <<< \"$EJECUTA\") rutas)\"\nT=$(mktemp -d); trap 'rm -rf \"$T\"' EXIT\nchmod 0755 \"$T\"  # argus-deploy y jenkins tienen que llegar a lo de dentro\n: > \"$T/x\"; chmod 0775 \"$T/x\"; no de_root \"$T/x\" > /dev/null; ver $? \"D3 rechaza un fichero que escribe el grupo\"\nchmod 0755 \"$T/x\"; chown argus-deploy \"$T/x\"; no de_root \"$T/x\" > /dev/null; ver $? \"D3 rechaza un fichero de otro usuario\"\nif [ \"$MAQUINA\" = defender ]; then\n  cmp -s \"$RAIZ/scripts/despliegue/argus_aplicar_config.py\" \"$S/argus-aplicar-config\" \\\n    && cmp -s \"$RAIZ/provisioning/aplicar-config/defender.json\" /etc/argus-aplicar-config/config.json\n  ver $? \"D3 la orden y su configuraci\u00f3n son las del repo\"\n  # se miran tambi\u00e9n los directorios: quien escribe en uno puede cambiar el fichero\n  B=$(python3 -I -c '\nimport json, os, sys\nr = set()\nfor p in json.load(open(sys.argv[1]))[\"componentes\"].values():\n    b = p[\"binario\"]\n    while b != \"/\":\n        r.add(b); b = os.path.dirname(b)\nprint(\"\\n\".join(sorted(r)))' /etc/argus-aplicar-config/config.json)\n  escribibles() { local f; while read -r f; do [ -e \"$f\" ] || echo \"falta $f\"; runuser -u argus-deploy -- test -w \"$f\" && echo \"$f\"; done <<< \"$1\"; return 0; }\n  X=$(escribibles \"$B\"); [ -n \"$B\" ] && [ -z \"$X\" ]; ver $? \"D3 argus-deploy no puede escribir los binarios ni sus directorios ($(wc -l <<< \"$B\") rutas)${X:+: $X}\"\n  [ -n \"$(escribibles \"$T/x\")\" ]; ver $? \"D3 rechaza un binario que argus-deploy puede escribir\"\n\n  # ANSIBLE_SSH_ARGS vac\u00edo: sin conexi\u00f3n compartida, que la segunda llamada reutilizar\u00eda sin mirar la huella\n  ansible_como_jenkins() { (cd \"$RAIZ\" && runuser -u jenkins -- env HOME=/var/lib/jenkins LC_ALL=C.UTF-8 ANSIBLE_SSH_ARGS= ansible defender -i ansible/inventory/dev.yml -m command -a whoami \"$@\" < /dev/null 2>&1); }\n  O=$(ansible_como_jenkins); R=$?\n  [ \"$R\" = 0 ] && grep -qx argus-deploy <<< \"$O\"; ver $? \"D4 Ansible, como jenkins, entra en el defender como argus-deploy (rc $R)\"\n  [ \"$R\" = 0 ] || printf '%s\\n' \"$O\" | sed 's/^/      | /'\n  ssh-keygen -q -t ed25519 -N \"\" -f \"$T/otra\"\n  echo \"192.168.100.1 $(cut -d' ' -f1,2 \"$T/otra.pub\")\" > \"$T/known_hosts\"; chmod 0644 \"$T/known_hosts\"\n  O=$(ansible_como_jenkins -e \"{\\\"ansible_ssh_common_args\\\": \\\"-o UserKnownHostsFile=$T/known_hosts -o StrictHostKeyChecking=yes\\\"}\"); R=$?\n  [ \"$R\" != 0 ] && grep -qi 'host key verification failed' <<< \"$O\"; ver $? \"D4 con otra huella no entra (rc $R)\"\nelse\n  cmp -s \"$RAIZ/scripts/despliegue/argus_etcd_nodo.py\" \"$S/argus-etcd-nodo\"; ver $? \"D3 la orden es la del repo\"\nfi\n\nif [ \"$fallos\" = 0 ]; then echo \"[ARGUS-DEPLOY] $(hostname) RESULTADO PASA\"; exit 0; fi\necho \"[ARGUS-DEPLOY] $(hostname) RESULTADO FALLA ($fallos)\"\n"
]
]
},
{
"ruta": "provisioning/aplicar-config/defender.json",
"partida": null,
"llegada": "47276b9845ef9a9535cf5907d897f574e51da311538ecae5c3e21db3db4669fa",
"contenido": "{\n  \"max_bytes\": 1048576,\n  \"espera_validacion_s\": 30,\n  \"espera_arranque_s\": 60,\n  \"estable_s\": 10,\n  \"espera_turno_s\": 120,\n  \"componentes\": {\n    \"sniffer\": {\n      \"binario\": \"/vagrant/sniffer/build-production/sniffer\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/sniffer/sniffer.json\",\n      \"modo\": \"0440\",\n      \"arranque\": \"manual\",\n      \"unidad\": \"ml-defender-sniffer.service\"\n    },\n    \"ml-detector\": {\n      \"binario\": \"/vagrant/ml-detector/build-production/ml-detector\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/ml-detector/ml_detector_config.json\",\n      \"modo\": \"0440\",\n      \"arranque\": \"manual\",\n      \"unidad\": \"ml-defender-ml-detector.service\"\n    },\n    \"isolate\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-production/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/isolate.json\",\n      \"modo\": \"0440\",\n      \"arranque\": \"manual\",\n      \"unidad\": \"ml-defender-firewall-acl-agent.service\"\n    },\n    \"firewall-acl-agent\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-production/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/firewall.json\",\n      \"modo\": \"0440\",\n      \"arranque\": \"manual\",\n      \"unidad\": \"ml-defender-firewall-acl-agent.service\"\n    }\n  }\n}\n"
}
]
""")

def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo, modo = c["contenido"], 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + " no tiene el sha256 de partida (" + sha(datos) + ")")
        nuevo, modo = datos.decode("utf-8"), stat.S_IMODE(os.stat(ruta).st_mode)
        for viejo, puesto in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces")
            nuevo = nuevo.replace(viejo, puesto)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + " no llega a su sha256")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    tmp = ruta + ".d367"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print("escrito " + ruta + "  " + sha(nuevo))
print("HECHO: " + str(len(salida)) + " ficheros")
