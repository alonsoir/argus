#!/usr/bin/env python3
# d367_json_desplegados.py - los JSON del defender los despliega Ansible; fuera los enlaces al repo [JSON-DESPLEGADOS-D367]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "74fbf7f9505a802fb759c7d2fa56d0cdb22a191f505e62578d4cf56f0c95a90a",
"llegada": "1cb4deed52a23f007c9c3c16db88a0d9526722a226d96f1bd377224ed0487db7",
"anclas": [
[
"\npipeline-start: test-provision-1\n\t@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317] avisa si la VM etcd no est\u00e1 sana; no para el arranque\n\t@$(MAKE) ml-detector-start VERBOSE=$(VERBOSE) FORCE_ALL_HEADS=$(FORCE_ALL_HEADS)\n\t@$(MAKE) firewall-start\n\t@sleep 2\n",
"\npipeline-start: test-provision-1\n\t@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317] avisa si la VM etcd no est\u00e1 sana; no para el arranque\n\t@$(MAKE) --no-print-directory deploy-configs-pipeline  # [JSON-DESPLEGADOS-D367] arrancan con el JSON del repo de ahora\n\t@$(MAKE) ml-detector-start VERBOSE=$(VERBOSE) FORCE_ALL_HEADS=$(FORCE_ALL_HEADS)\n\t@$(MAKE) firewall-start\n\t@sleep 2\n"
],
[
"\npipeline-start-x86-libpcap: test-provision-1\n\t@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317]\n\t@$(MAKE) ml-detector-start\n\t@$(MAKE) firewall-start\n\t@sleep 2\n",
"\npipeline-start-x86-libpcap: test-provision-1\n\t@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317]\n\t@$(MAKE) --no-print-directory deploy-configs-pipeline  # [JSON-DESPLEGADOS-D367]\n\t@$(MAKE) ml-detector-start\n\t@$(MAKE) firewall-start\n\t@sleep 2\n"
],
[
"\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --diff\"\n\n# [INVENTARIO-FUERA-D315] preproducci\u00f3n/producci\u00f3n: el inventario NO est\u00e1 en este repo (es p\u00fablico). Uso:\n#   make deploy-configs-prod INVENTARIO=/ruta/fuera/del/repo/hosts.yml   (forma: ansible/inventory/ejemplo-preprod/)\ndeploy-configs-prod:\n",
"\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n\t@vagrant ssh defender -- -t \"cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --diff\"\n\n# [JSON-DESPLEGADOS-D367] (Mac): solo los JSON del defender (sniffer, ml-detector, isolate y firewall), con el mismo playbook.\n# Los componentes los leen de /etc/ml-defender, no del repo: pipeline-start lo hace siempre antes de arrancar. Si el\n# pipeline est\u00e1 en marcha, sigue con el JSON con el que arranc\u00f3 (reinicio=pendiente).\n#   DEPLOY_LIMITE_S: segundos como mucho; entero > 0. Defecto 300: cuatro validaciones de hasta 30 s\n#   (espera_validacion_s) m\u00e1s las conexiones.\n# test-json-desplegados: lo desplegado es lo del repo, ficheros de root y no enlaces; y desplegar otra vez no cambia nada.\n.PHONY: deploy-configs-pipeline test-json-desplegados\nDEPLOY_LIMITE_S ?= 300\ndeploy-configs-pipeline:\n\t@perl scripts/emecas/con_limite.pl $(DEPLOY_LIMITE_S) vagrant ssh defender -c \"cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --limit localhost,pipeline\" < /dev/null\n\ntest-json-desplegados:\n\t@$(MAKE) --no-print-directory deploy-configs-pipeline > /tmp/argus_json_desplegados.txt 2>&1 || { cat /tmp/argus_json_desplegados.txt; exit 1; }\n\t@n=$$(grep -c 'resultado=sin_cambios' /tmp/argus_json_desplegados.txt); [ \"$$n\" = 4 ] || { cat /tmp/argus_json_desplegados.txt; echo \"\u274c desplegar otra vez: $$n de 4 sin_cambios\"; exit 1; }; echo \"PASA  desplegar otra vez: 4 de 4 sin_cambios\"\n\t@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \\\n\t  vagrant ssh defender -c \"cd /tmp && sudo python3 -I /vagrant/scripts/despliegue/test_json_desplegados.py\" < /dev/null\n\n# [INVENTARIO-FUERA-D315] preproducci\u00f3n/producci\u00f3n: el inventario NO est\u00e1 en este repo (es p\u00fablico). Uso:\n#   make deploy-configs-prod INVENTARIO=/ruta/fuera/del/repo/hosts.yml   (forma: ansible/inventory/ejemplo-preprod/)\ndeploy-configs-prod:\n"
],
[
"\t@# [APLICAR-CONFIG-D366] la orden con la que se despliega, con el etcd-server en marcha\n\t@$(EMECAS_PASO) test-aplicar-config -- $(MAKE) test-aplicar-config\n\t@$(EMECAS_PASO) test-argus-deploy -- $(MAKE) test-argus-deploy\n\t@$(EMECAS_PASO) test-pki-nodos -- $(MAKE) test-pki-nodos\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n\t@# su reinicio de uno en uno, en cada EMECAS. Medido DAY327: 55 s y 198 s; 0 CRITICAL de Falco; sus trazas Notice\n",
"\t@# [APLICAR-CONFIG-D366] la orden con la que se despliega, con el etcd-server en marcha\n\t@$(EMECAS_PASO) test-aplicar-config -- $(MAKE) test-aplicar-config\n\t@$(EMECAS_PASO) test-argus-deploy -- $(MAKE) test-argus-deploy\n\t@# [JSON-DESPLEGADOS-D367] el pipeline corre con lo que despliega Ansible, no con enlaces al repo\n\t@$(EMECAS_PASO) test-json-desplegados -- $(MAKE) test-json-desplegados\n\t@$(EMECAS_PASO) test-pki-nodos -- $(MAKE) test-pki-nodos\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n\t@# su reinicio de uno en uno, en cada EMECAS. Medido DAY327: 55 s y 198 s; 0 CRITICAL de Falco; sus trazas Notice\n"
]
]
},
{
"ruta": "ansible/inventory/dev.yml",
"partida": "e3c808996ff98834bc271eb5563afdf823614b0b7798e020a030abcf90e28182",
"llegada": "473c9abf9dfebcfdc286a41b97af36a440454c1aaebaf13450f3b62a3dfc396a",
"anclas": [
[
"          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-3 -o StrictHostKeyChecking=yes\"\n    etcd_servers:\n      hosts:\n        control-1:\n",
"          ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n          ansible_host_key_checking: true\n          ansible_ssh_common_args: \"-o UserKnownHostsFile=/vagrant/dist/deploy/known_hosts_control-3 -o StrictHostKeyChecking=yes\"\n    # [JSON-DESPLEGADOS-D367] las m\u00e1quinas donde corren sniffer, ml-detector y firewall-acl-agent\n    pipeline:\n      hosts:\n        defender:\n    etcd_servers:\n      hosts:\n        control-1:\n"
]
]
},
{
"ruta": "ansible/inventory/ejemplo-preprod/hosts.yml",
"partida": "15071eb8d4cd66a8d0e4f1a357686344d00785cece8d29be37006b32a2f9b189",
"llegada": "ce4838ddda17215dad5ffb3f24be0ca5c9b732647cb1aed074f61c85abe57105",
"anclas": [
[
"              ansible_host: 192.0.2.12\n            etcd-3:\n              ansible_host: 192.0.2.13\n      vars:\n        ansible_user: argus-deploy\n        ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n",
"              ansible_host: 192.0.2.12\n            etcd-3:\n              ansible_host: 192.0.2.13\n        # donde corren sniffer, ml-detector y firewall-acl-agent [JSON-DESPLEGADOS-D367]\n        pipeline:\n          hosts:\n            defensor-1:\n              ansible_host: 192.0.2.21\n      vars:\n        ansible_user: argus-deploy\n        ansible_ssh_private_key_file: /var/lib/jenkins/.ssh/argus_deploy_ed25519\n"
]
]
},
{
"ruta": "ansible/playbooks/deploy_configs.yml",
"partida": "39c139491aef0896c01a690efa5fe50ed047184967017d6d04b2e8578e23cea9",
"llegada": "076c777d4db310b73340b2e50a12801a10c2fbb95258a925aa005fe0eec075c6",
"anclas": [
[
"# aRGus NDR -- Playbook: configuraciones por entorno\n# [ANSIBLE-D315] DEBT-ANSIBLE-DEPLOY-CONFIGS-001: nada de plantillas completas (las de sniffer y ml-detector, DAY161,\n# sobrescrib\u00edan los JSON y se borraron). Patr\u00f3n: el JSON del repo es la ley y Ansible sustituye solo los campos que\n# dependen del despliegue. DEBT-CONFIG-JINJA2-PIPELINE-001: el mismo patr\u00f3n para sniffer y ml-detector.\n# Variables: ansible/inventory/group_vars/<grupo>.yml (Ansible las carga junto al inventario).\n# Uso dev:  make deploy-configs        (ansible/inventory/dev.yml)\n# Uso prod: make deploy-configs-prod INVENTARIO=<ruta fuera del repo>   (forma: ansible/inventory/ejemplo-preprod/)\n\n# [INVENTARIO-FUERA-D315] nunca un \u00e9xito vac\u00edo: si el inventario no trae m\u00e1quinas del etcd-server, se falla aqu\u00ed.\n- name: aRGus NDR -- el inventario trae las m\u00e1quinas del etcd-server\n  hosts: localhost\n  gather_facts: false\n  tasks:\n",
"# aRGus NDR -- Playbook: configuraciones por entorno\n# [ANSIBLE-D315] DEBT-ANSIBLE-DEPLOY-CONFIGS-001: nada de plantillas completas (las de sniffer y ml-detector, DAY161,\n# sobrescrib\u00edan los JSON y se borraron). Patr\u00f3n: el JSON del repo es la ley y Ansible sustituye solo los campos que\n# dependen del despliegue. [JSON-DESPLEGADOS-D367] el mismo patr\u00f3n para sniffer, ml-detector, isolate y firewall.\n# Variables: ansible/inventory/group_vars/<grupo>.yml (Ansible las carga junto al inventario).\n# Uso dev:  make deploy-configs            (ansible/inventory/dev.yml, todo)\n#           make deploy-configs-pipeline   (solo el defender; lo hace make pipeline-start antes de arrancar)\n# Uso prod: make deploy-configs-prod INVENTARIO=<ruta fuera del repo>   (forma: ansible/inventory/ejemplo-preprod/)\n\n# [INVENTARIO-FUERA-D315] nunca un \u00e9xito vac\u00edo: si el inventario no trae m\u00e1quinas del etcd-server o del pipeline, se falla\n# aqu\u00ed.\n- name: aRGus NDR -- el inventario trae las m\u00e1quinas del etcd-server y del pipeline\n  hosts: localhost\n  gather_facts: false\n  tasks:\n"
],
[
"          [ETCD-CONFIG-ENTORNO] el inventario {{ ansible_inventory_sources | join(', ') }} no tiene el grupo\n          etcd_servers o est\u00e1 vac\u00edo: no se despliega nada. Forma: ansible/inventory/ejemplo-preprod/\n        quiet: true\n\n# [ETCD-CONFIG-ENTORNO-D315] etcd-server: etcd-server.json del repo con almacen.endpoints y almacen.prefijo del\n# inventario (etcd_almacen_endpoints, argus_prefijo; sin defecto). Se escribe en la m\u00e1quina del etcd-server, nunca en\n",
"          [ETCD-CONFIG-ENTORNO] el inventario {{ ansible_inventory_sources | join(', ') }} no tiene el grupo\n          etcd_servers o est\u00e1 vac\u00edo: no se despliega nada. Forma: ansible/inventory/ejemplo-preprod/\n        quiet: true\n    - name: \"El grupo pipeline existe y tiene al menos una m\u00e1quina\"\n      assert:\n        that:\n          - groups['pipeline'] is defined\n          - groups['pipeline'] | length > 0\n        fail_msg: >-\n          [JSON-DESPLEGADOS] el inventario {{ ansible_inventory_sources | join(', ') }} no tiene el grupo pipeline (las\n          m\u00e1quinas de sniffer, ml-detector y firewall-acl-agent) o est\u00e1 vac\u00edo: no se despliega nada. Forma:\n          ansible/inventory/ejemplo-preprod/\n        quiet: true\n\n# [ETCD-CONFIG-ENTORNO-D315] etcd-server: etcd-server.json del repo con almacen.endpoints y almacen.prefijo del\n# inventario (etcd_almacen_endpoints, argus_prefijo; sin defecto). Se escribe en la m\u00e1quina del etcd-server, nunca en\n"
],
[
"    - name: \"Resultado y configuraci\u00f3n efectiva del almac\u00e9n\"\n      debug:\n        msg: \"{{ es_aplicar.stdout_lines | select('search', 'APLICAR-CONFIG|ETCD-CONFIG-CHECK|\\\\[ETCD-ALMACEN\\\\]|\\\\[ETCD-PROTEGIDOS\\\\]') | list }}\"\n",
"    - name: \"Resultado y configuraci\u00f3n efectiva del almac\u00e9n\"\n      debug:\n        msg: \"{{ es_aplicar.stdout_lines | select('search', 'APLICAR-CONFIG|ETCD-CONFIG-CHECK|\\\\[ETCD-ALMACEN\\\\]|\\\\[ETCD-PROTEGIDOS\\\\]') | list }}\"\n\n# [JSON-DESPLEGADOS-D367] mantenimiento de deploy-configs, puntos c y d: los JSON de sniffer, ml-detector y\n# firewall-acl-agent, y el isolate.json del IRP. Cada uno es el del repo, con protegidos.hospital_id del inventario (solo\n# el del firewall) y, delante, la cabecera _despliegue: de qu\u00e9 fichero sale y con qu\u00e9 sha256 (decisi\u00f3n de Alonso DAY363).\n# Sin fecha ni usuario: el mismo repo da siempre los mismos bytes, y desplegar dos veces es sin_cambios. Los valida cada\n# componente con --check-config (argus-aplicar-config, como arriba). isolate.json, antes que firewall.json, que se valida\n# con el isolate.json que est\u00e9 puesto (decisi\u00f3n de Alonso DAY364).\n- name: aRGus NDR -- sniffer, ml-detector y firewall (JSON del repo + inventario)\n  hosts: pipeline\n  gather_facts: false\n  become: false\n\n  vars:\n    raiz: \"{{ playbook_dir }}/../..\"\n    pl_json:\n      - { comp: sniffer, origen: sniffer/config/sniffer.json, ajustes: {} }\n      - { comp: ml-detector, origen: ml-detector/config/ml_detector_config.json, ajustes: {} }\n      - { comp: isolate, origen: tools/argus-network-isolate/config/isolate.json, ajustes: {} }\n      - comp: firewall-acl-agent\n        origen: firewall-acl-agent/config/firewall.json\n        ajustes: { protegidos: { hospital_id: \"{{ argus_hospital_id }}\" } }\n\n  tasks:\n    - name: \"argus_env y argus_hospital_id vienen del inventario (sin defecto)\"\n      assert:\n        that:\n          - argus_env is defined\n          - argus_env is string\n          - argus_env is match('^[a-z0-9-]{1,32}$')\n          - argus_hospital_id is defined\n          - argus_hospital_id is string\n          - argus_hospital_id is match('^[a-z0-9-]{1,64}$')\n        fail_msg: >-\n          [JSON-DESPLEGADOS] {{ inventory_hostname }}: faltan o est\u00e1n mal argus_env ([a-z0-9-], de 1 a 32: el nombre del\n          entorno) o argus_hospital_id ([a-z0-9-], de 1 a 64) en el group_vars del inventario. No hay defecto: sin ellos no\n          se despliega.\n        quiet: true\n\n    - name: \"argus-aplicar-config: validar y aplicar\"\n      vars:\n        # el fichero se lee dentro de cada expresi\u00f3n: Ansible 2.14 convierte en objeto una variable con texto JSON\n        fichero: \"{{ raiz }}/{{ item.origen }}\"\n        cabecera:\n          _despliegue:\n            _doc: >-\n              Generado por ansible/playbooks/deploy_configs.yml. No editar aqu\u00ed: se cambia origen y se despliega otra vez.\n            entorno: \"{{ argus_env }}\"\n            hospital: \"{{ argus_hospital_id }}\"\n            maquina: \"{{ inventory_hostname }}\"\n            origen: \"{{ item.origen }}\"\n            origen_sha256: \"{{ lookup('file', fichero, rstrip=False) | hash('sha256') }}\"\n      command:\n        argv: [sudo, -n, /usr/local/sbin/argus-aplicar-config, \"{{ item.comp }}\"]\n        stdin: \"{{ cabecera | combine(lookup('file', fichero) | from_json, item.ajustes, recursive=True) | to_nice_json(indent=2, sort_keys=False) }}\"\n      loop: \"{{ pl_json }}\"\n      loop_control:\n        label: \"{{ item.comp }}\"\n      register: pl_aplicar\n      changed_when: \"'resultado=aplicado' in pl_aplicar.stdout\"\n\n    - name: \"Resultado\"\n      debug:\n        msg: \"{{ pl_aplicar.results | map(attribute='stdout_lines') | flatten | select('search', 'APLICAR-CONFIG') | list }}\"\n"
]
]
},
{
"ruta": "provisioning/aplicar-config/defender.json",
"partida": "47276b9845ef9a9535cf5907d897f574e51da311538ecae5c3e21db3db4669fa",
"llegada": "54858374122817b2dafc456cf5ae23d0c40a4d9b860ac0a18b3da521243c363f",
"anclas": [
[
"  \"espera_turno_s\": 120,\n  \"componentes\": {\n    \"sniffer\": {\n      \"binario\": \"/vagrant/sniffer/build-production/sniffer\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/sniffer/sniffer.json\",\n      \"modo\": \"0440\",\n",
"  \"espera_turno_s\": 120,\n  \"componentes\": {\n    \"sniffer\": {\n      \"binario\": \"/vagrant/sniffer/build-active/sniffer\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/sniffer/sniffer.json\",\n      \"modo\": \"0440\",\n"
],
[
"      \"unidad\": \"ml-defender-sniffer.service\"\n    },\n    \"ml-detector\": {\n      \"binario\": \"/vagrant/ml-detector/build-production/ml-detector\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/ml-detector/ml_detector_config.json\",\n      \"modo\": \"0440\",\n",
"      \"unidad\": \"ml-defender-sniffer.service\"\n    },\n    \"ml-detector\": {\n      \"binario\": \"/vagrant/ml-detector/build-active/ml-detector\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/ml-detector/ml_detector_config.json\",\n      \"modo\": \"0440\",\n"
],
[
"      \"unidad\": \"ml-defender-ml-detector.service\"\n    },\n    \"isolate\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-production/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/isolate.json\",\n      \"modo\": \"0440\",\n",
"      \"unidad\": \"ml-defender-ml-detector.service\"\n    },\n    \"isolate\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-active/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/isolate.json\",\n      \"modo\": \"0440\",\n"
],
[
"      \"unidad\": \"ml-defender-firewall-acl-agent.service\"\n    },\n    \"firewall-acl-agent\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-production/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/firewall.json\",\n      \"modo\": \"0440\",\n",
"      \"unidad\": \"ml-defender-firewall-acl-agent.service\"\n    },\n    \"firewall-acl-agent\": {\n      \"binario\": \"/vagrant/firewall-acl-agent/build-active/firewall-acl-agent\",\n      \"bibliotecas\": \"/usr/local/lib\",\n      \"destino\": \"/etc/ml-defender/firewall-acl-agent/firewall.json\",\n      \"modo\": \"0440\",\n"
]
]
},
{
"ruta": "scripts/etcd_ha/d320_antispoof_e2e.sh",
"partida": "b6ac71f4e5630b516fc05d762b2fee064ca46f265eb31a7dea464f26d8d9ee7e",
"llegada": "f135a0c760f3ffc19b15565cbd8e4b49d9fad5e313a1acc42708920f732ed74a",
"anclas": [
[
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n  fi\n  echo \"    el pipeline queda PARADO (como d302); make pipeline-start PROFILE=production para levantarlo\"\n}\n",
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n    # [JSON-DESPLEGADOS-D367] el firewall lee el desplegado: que no quede en /etc el de la prueba\n    make deploy-configs-pipeline > \"/tmp/${N}_deploy_trap.txt\" 2>&1; echo \"    JSON desplegado de nuevo rc=$?\"\n  fi\n  echo \"    el pipeline queda PARADO (como d302); make pipeline-start PROFILE=production para levantarlo\"\n}\n"
]
]
},
{
"ruta": "scripts/etcd_ha/d320_vigia_e2e.sh",
"partida": "ee28862f56d2001cc070f02f0781699753aaabfddd203dde3fb2c0ee07c8db14",
"llegada": "5844ae92ed3e6ba14f947505d39c4b8cb8612c08b0706d547f410b14b41a4bcb",
"anclas": [
[
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n  fi\n  echo \"    el pipeline queda PARADO (como d302); make pipeline-start PROFILE=production para levantarlo\"\n}\n",
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n    # [JSON-DESPLEGADOS-D367] el firewall lee el desplegado: que no quede en /etc el de la prueba\n    make deploy-configs-pipeline > \"/tmp/${N}_deploy_trap.txt\" 2>&1; echo \"    JSON desplegado de nuevo rc=$?\"\n  fi\n  echo \"    el pipeline queda PARADO (como d302); make pipeline-start PROFILE=production para levantarlo\"\n}\n"
]
]
},
{
"ruta": "scripts/etcd_ha/d321_latido_e2e.sh",
"partida": "f26803771d3adab9502aa86df18b51da7634cfe526601b822f0ce6ee986b6240",
"llegada": "b363f3e41287a4b54fa9365f38bb41de63e9e87f8b85bb5a0ef3e08c42f601a6",
"anclas": [
[
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n  fi\n  echo \"    el pipeline queda PARADO (como d302/d320); make pipeline-start PROFILE=production para levantarlo\"\n}\n",
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n    # [JSON-DESPLEGADOS-D367] el firewall lee el desplegado: que no quede en /etc el de la prueba\n    make deploy-configs-pipeline > \"/tmp/${N}_deploy_trap.txt\" 2>&1; echo \"    JSON desplegado de nuevo rc=$?\"\n  fi\n  echo \"    el pipeline queda PARADO (como d302/d320); make pipeline-start PROFILE=production para levantarlo\"\n}\n"
]
]
},
{
"ruta": "scripts/jenkins/test_jenkins_sin_root.sh",
"partida": "8e725097ad846b9e77712d4ebb3dc5d6e9c3ec74a3f00f8c767a3f076e5744eb",
"llegada": "a64afd5ea2a9059d217369ecea66b5e3b1b7b98cc83b58da90932c10f54a1a82",
"anclas": [
[
"#   J3 nada de /var/lib/jenkins es de otro usuario (si ha corrido como root, queda rastro y como jenkins no arrancar\u00eda);\n#   J4 jenkins no puede usar sudo;\n#   J5 la clave de despliegue es de jenkins (0600, en un directorio 0700) y no queda ninguna en /root/.ssh;\n#   J6 el Makefile lanza sus dos ansible-playbook del lab como jenkins, y ning\u00fan inventario apunta a /root.\n# J1-J3, solo con Jenkins instalado (EMECAS no depende de \u00e9l, decisi\u00f3n de Alonso DAY323); el resto, siempre. J1, J2, J4 y J6\n# se prueban tambi\u00e9n contra datos malos: una comprobaci\u00f3n que los diera por buenos es un fallo.\nset -u\n",
"#   J3 nada de /var/lib/jenkins es de otro usuario (si ha corrido como root, queda rastro y como jenkins no arrancar\u00eda);\n#   J4 jenkins no puede usar sudo;\n#   J5 la clave de despliegue es de jenkins (0600, en un directorio 0700) y no queda ninguna en /root/.ssh;\n#   J6 el Makefile lanza sus tres ansible-playbook del lab como jenkins, y ning\u00fan inventario apunta a /root.\n# J1-J3, solo con Jenkins instalado (EMECAS no depende de \u00e9l, decisi\u00f3n de Alonso DAY323); el resto, siempre. J1, J2, J4 y J6\n# se prueban tambi\u00e9n contra datos malos: una comprobaci\u00f3n que los diera por buenos es un fallo.\nset -u\n"
],
[
"  local n m\n  n=$(grep -c 'sudo -H -u jenkins ansible-playbook ' \"$1/Makefile\")\n  m=$(grep -cE 'sudo (-H )?ansible-playbook' \"$1/Makefile\")\n  [ \"$n\" = 2 ] && [ \"$m\" = 0 ] && ! grep -qF /root/ \"$1/ansible/inventory/dev.yml\" \"$1/ansible/inventory/ejemplo-preprod/hosts.yml\"\n}\n\nif dpkg-query -W -f='${Status}' jenkins 2> /dev/null | grep -q 'install ok installed'; then\n",
"  local n m\n  n=$(grep -c 'sudo -H -u jenkins ansible-playbook ' \"$1/Makefile\")\n  m=$(grep -cE 'sudo (-H )?ansible-playbook' \"$1/Makefile\")\n  [ \"$n\" = 3 ] && [ \"$m\" = 0 ] && ! grep -qF /root/ \"$1/ansible/inventory/dev.yml\" \"$1/ansible/inventory/ejemplo-preprod/hosts.yml\"\n}\n\nif dpkg-query -W -f='${Status}' jenkins 2> /dev/null | grep -q 'install ok installed'; then\n"
]
]
},
{
"ruta": "scripts/timebase/d302_mitigacion_e2e.sh",
"partida": "af143ba8899f2bfc37a55c1e5a2549dfe8a40a5accc2a87d4dd5c21001d06f17",
"llegada": "79063f376f5c40a521ac907215b61c94c52e41d30715454368df9aff00b381b4",
"anclas": [
[
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n  fi\n  make lab-clock-step > \"/tmp/${N}_clock_trap.txt\" 2>&1\n  echo \"    lab-clock-step rc=$?\"\n",
"  if [ \"$JSON_TOCADO\" = 1 ] && [ -f \"$BAK\" ]; then\n    cp \"$BAK\" \"$JSON\"\n    if cmp -s \"$BAK\" \"$JSON\"; then echo \"    JSON restaurado (cmp 0)\"; else echo \"    ERROR: el JSON NO coincide con $BAK\"; fi\n    # [JSON-DESPLEGADOS-D367] el firewall lee el desplegado: que no quede en /etc el de la prueba\n    make deploy-configs-pipeline > \"/tmp/${N}_deploy_trap.txt\" 2>&1; echo \"    JSON desplegado de nuevo rc=$?\"\n  fi\n  make lab-clock-step > \"/tmp/${N}_clock_trap.txt\" 2>&1\n  echo \"    lab-clock-step rc=$?\"\n"
]
]
},
{
"ruta": "tools/provision.sh",
"partida": "5ffe0609317864f728c25568e698283f6b553f34cfdf98e6b9aaca3879985825",
"llegada": "b339f418925f4c44e2c0a5e5c13168ae6b5d191db19c938148f5a2b9bf7a1afa",
"anclas": [
[
"    done\n    log_info \"Seeds sincronizados (todos los componentes usan el seed de etcd-server)\"\n\n    # \u2500\u2500 FIX DAY 107: symlinks JSON /etc/ml-defender/* \u2192 /vagrant/*/config/ \u2500\u2500\n    log_section \"Symlinks JSON config (4 componentes)\"\n    declare -A CONFIG_MAP=(\n        [\"etcd-server\"]=\"/vagrant/etcd-server/config\"\n        [\"sniffer\"]=\"/vagrant/sniffer/config\"\n        [\"ml-detector\"]=\"/vagrant/ml-detector/config\"\n        [\"firewall-acl-agent\"]=\"/vagrant/firewall-acl-agent/config\"\n    )\n    for component in \"${COMPONENTS[@]}\"; do\n        local link_dir=\"${KEYS_ROOT}/${component}\"\n        local target=\"${CONFIG_MAP[$component]}\"\n        if [[ -d \"$target\" ]]; then\n            # Crear symlinks para cada JSON en el directorio config\n            for json_file in \"${target}\"/*.json; do\n                [[ -f \"$json_file\" ]] || continue\n                local fname\n                fname=$(basename \"$json_file\")\n                local link_path=\"${link_dir}/${fname}\"\n                if [[ ! -L \"$link_path\" ]]; then\n                    ln -sf \"$json_file\" \"$link_path\"\n                    log_item \"Symlink: ${link_path} \u2192 ${json_file}\"\n                fi\n            done\n        else\n            mkdir -p \"$target\"\n            log_item \"Config dir creado: ${target}\"\n            for json_file in \"${target}\"/*.json; do\n                [[ -f \"$json_file\" ]] || continue\n                local fname\n                fname=$(basename \"$json_file\")\n                local link_path=\"${link_dir}/${fname}\"\n                if [[ ! -L \"$link_path\" ]]; then\n                    ln -sf \"$json_file\" \"$link_path\"\n                    log_item \"Symlink: ${link_path} \u2192 ${json_file}\"\n                fi\n            done\n        fi\n    done\n\n    # FIX DAY 107 (libsodium.so.23 -> la 1.0.19): lo hace scripts/terceros/libsodium_instalar.sh [TERCEROS-SODIUM-D331]\n",
"    done\n    log_info \"Seeds sincronizados (todos los componentes usan el seed de etcd-server)\"\n\n    # \u2500\u2500 Enlaces a los JSON que no despliega Ansible \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n    # [JSON-DESPLEGADOS-D367] sniffer.json, ml_detector_config.json, firewall.json e isolate.json los escribe Ansible\n    # (make deploy-configs-pipeline, que hace make pipeline-start): si queda un enlace de antes (FIX DAY 107), se quita,\n    # porque argus-aplicar-config no escribe a trav\u00e9s de un enlace. Los dem\u00e1s JSON (libpcap, feature_mapping, el\n    # etcd-server de las pruebas) siguen enlazados al repo.\n    log_section \"Enlaces a los JSON que no despliega Ansible\"\n    local desplegados=\" sniffer/sniffer.json ml-detector/ml_detector_config.json firewall-acl-agent/firewall.json \"\n    for component in \"${COMPONENTS[@]}\"; do\n        local target=\"/vagrant/${component}/config\"\n        [[ -d \"$target\" ]] || { mkdir -p \"$target\"; log_item \"Config dir creado: ${target}\"; }\n        for json_file in \"${target}\"/*.json; do\n            [[ -f \"$json_file\" ]] || continue\n            local relativo=\"${component}/${json_file##*/}\"\n            local link_path=\"${KEYS_ROOT}/${relativo}\"\n            if [[ \"$desplegados\" == *\" ${relativo} \"* ]]; then\n                if [[ -L \"$link_path\" ]]; then\n                    rm -f \"$link_path\"\n                    log_item \"Quitado el enlace ${link_path}: lo despliega Ansible\"\n                fi\n            elif [[ ! -L \"$link_path\" ]]; then\n                ln -sf \"$json_file\" \"$link_path\"\n                log_item \"Symlink: ${link_path} \u2192 ${json_file}\"\n            fi\n        done\n    done\n\n    # FIX DAY 107 (libsodium.so.23 -> la 1.0.19): lo hace scripts/terceros/libsodium_instalar.sh [TERCEROS-SODIUM-D331]\n"
],
[
"        log_warn \"libcrypto_transport.so no encontrada en ${lib_path}\"\n    fi\n\n    # \u2500\u2500 ADR-042 IRP: instalar isolate.json + directorio forense \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n    log_section \"argus-network-isolate \u2014 ADR-042 IRP config\"\n    local irp_dir=\"/etc/ml-defender/firewall-acl-agent\"\n    local irp_config=\"${irp_dir}/isolate.json\"\n    local src_config=\"/vagrant/tools/argus-network-isolate/config/isolate.json\"\n    mkdir -p \"${irp_dir}\"\n    if [[ ! -f \"${irp_config}\" ]]; then\n        if [[ -f \"${src_config}\" ]]; then\n            cp \"${src_config}\" \"${irp_config}\"\n            chmod 640 \"${irp_config}\"\n            chown root:vagrant \"${irp_config}\" 2>/dev/null || true\n            log_item \"isolate.json instalado en ${irp_config}\"\n        # DEBT-IRP-BACKUP-DIR-001: directorios IRP seguros\n        mkdir -p /run/argus/irp\n        chmod 0700 /run/argus/irp\n        chown argus:argus /run/argus/irp 2>/dev/null || chown root:root /run/argus/irp\n        mkdir -p /var/lib/argus/irp\n        chmod 0700 /var/lib/argus/irp\n        chown argus:argus /var/lib/argus/irp 2>/dev/null || chown root:root /var/lib/argus/irp\n        log_item \"IRP dirs: /run/argus/irp (tmpfs) + /var/lib/argus/irp (persistente)\"\n        # DEBT-IRP-TMPFILES-001: tmpfiles.d para recrear /run/argus/irp en reboot\n        cat > /etc/tmpfiles.d/argus.conf << 'TMPEOF'\n# aRGus NDR \u2014 ADR-042 IRP runtime directories (DEBT-IRP-TMPFILES-001)\nd /run/argus     0755 root root -\nd /run/argus/irp 0700 root root -\nTMPEOF\n        systemd-tmpfiles --create /etc/tmpfiles.d/argus.conf\n        log_item \"tmpfiles.d instalado: /run/argus/irp se recrear\u00e1 en reboot\"\n        else\n            log_error \"isolate.json no encontrado en ${src_config} \u2014 despliegue abortado (ADR-042)\"\n            exit 1\n        fi\n    else\n        log_item \"isolate.json ya presente en ${irp_config}\"\n    fi\n    mkdir -p /var/log/argus\n    chmod 750 /var/log/argus\n    chown root:vagrant /var/log/argus 2>/dev/null || true\n",
"        log_warn \"libcrypto_transport.so no encontrada en ${lib_path}\"\n    fi\n\n    # \u2500\u2500 ADR-042 IRP: directorios del aislamiento \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n    # [JSON-DESPLEGADOS-D367] el isolate.json lo despliega Ansible, como los dem\u00e1s JSON del defender\n    log_section \"argus-network-isolate \u2014 ADR-042 IRP\"\n    # DEBT-IRP-BACKUP-DIR-001: directorios IRP seguros\n    mkdir -p /run/argus/irp\n    chmod 0700 /run/argus/irp\n    chown argus:argus /run/argus/irp 2>/dev/null || chown root:root /run/argus/irp\n    mkdir -p /var/lib/argus/irp\n    chmod 0700 /var/lib/argus/irp\n    chown argus:argus /var/lib/argus/irp 2>/dev/null || chown root:root /var/lib/argus/irp\n    log_item \"IRP dirs: /run/argus/irp (tmpfs) + /var/lib/argus/irp (persistente)\"\n    # DEBT-IRP-TMPFILES-001: tmpfiles.d para recrear /run/argus/irp en reboot\n    cat > /etc/tmpfiles.d/argus.conf << 'TMPEOF'\n# aRGus NDR \u2014 ADR-042 IRP runtime directories (DEBT-IRP-TMPFILES-001)\nd /run/argus     0755 root root -\nd /run/argus/irp 0700 root root -\nTMPEOF\n    systemd-tmpfiles --create /etc/tmpfiles.d/argus.conf\n    log_item \"tmpfiles.d instalado: /run/argus/irp se recrear\u00e1 en reboot\"\n    mkdir -p /var/log/argus\n    chmod 750 /var/log/argus\n    chown root:vagrant /var/log/argus 2>/dev/null || true\n"
]
]
},
{
"ruta": "scripts/despliegue/test_json_desplegados.py",
"partida": null,
"llegada": "649b9c723dc81dc736c6898ee2dec2cf91a2748d964c52348b0ed12eac36822d",
"contenido": "#!/usr/bin/env python3\n\"\"\"scripts/despliegue/test_json_desplegados.py \u2014 [JSON-DESPLEGADOS-D367] los JSON del defender son los que despliega Ansible.\n\nEN el defender, como root (make test-json-desplegados). Solo lectura. De cada fichero de provisioning/aplicar-config/\ndefender.json:\n  - es un fichero normal (no un enlace al repo), de root, con el modo de la configuraci\u00f3n y en un directorio que solo\n    escribe root;\n  - su contenido es el del repo, campo a campo; en el firewall, con protegidos.hospital_id del despliegue. Nada m\u00e1s;\n  - la cabecera _despliegue dice de qu\u00e9 fichero sale, y su sha256 es el del repo de ahora.\nLas mismas comprobaciones se pasan contra ficheros estropeados a prop\u00f3sito: si alguna los diera por buenos, FALLA.\n\"\"\"\nimport hashlib\nimport json\nimport os\nimport re\nimport shutil\nimport stat\nimport sys\nimport tempfile\n\nRAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), \"..\", \"..\")\nORIGEN = {\"sniffer\": \"sniffer/config/sniffer.json\", \"ml-detector\": \"ml-detector/config/ml_detector_config.json\",\n          \"isolate\": \"tools/argus-network-isolate/config/isolate.json\",\n          \"firewall-acl-agent\": \"firewall-acl-agent/config/firewall.json\"}\nCABECERA = {\"_doc\", \"entorno\", \"hospital\", \"maquina\", \"origen\", \"origen_sha256\"}\n\n\ndef leer(ruta):\n    def sin_repetidas(pares):\n        d = dict(pares)\n        if len(d) != len(pares):\n            raise ValueError(\"clave repetida\")\n        return d\n    with open(ruta, \"rb\") as f:\n        datos = f.read()\n    return datos, json.loads(datos.decode(\"utf-8\"), object_pairs_hook=sin_repetidas)\n\n\ndef defectos(comp, destino, modo, raiz=RAIZ, dueno=0):\n    \"\"\"Lista de lo que no cuadra; vac\u00eda si el fichero desplegado es el que tiene que ser.\"\"\"\n    try:\n        s = os.lstat(destino)\n    except OSError as e:\n        return [f\"no est\u00e1 ({e.strerror})\"]\n    if stat.S_ISLNK(s.st_mode):\n        return [f\"es un enlace a {os.readlink(destino)}\"]\n    mal = []\n    if not stat.S_ISREG(s.st_mode) or s.st_uid != dueno or stat.S_IMODE(s.st_mode) != modo:\n        mal.append(f\"due\u00f1o {s.st_uid} y modo {stat.S_IMODE(s.st_mode):04o}; se espera {dueno} y {modo:04o}\")\n    d = os.lstat(os.path.dirname(destino))\n    if d.st_uid != dueno or d.st_mode & 0o022:\n        mal.append(\"otro que no es root puede escribir en su directorio\")\n    try:\n        _, puesto = leer(destino)\n        datos, repo = leer(os.path.join(raiz, ORIGEN[comp]))\n    except (OSError, ValueError) as e:\n        return mal + [f\"ilegible: {e}\"]\n    cab = puesto.pop(\"_despliegue\", None) if isinstance(puesto, dict) else None\n    if not isinstance(cab, dict) or set(cab) != CABECERA:\n        return mal + [\"sin su cabecera _despliegue\"]\n    if cab[\"origen\"] != ORIGEN[comp]:\n        mal.append(f\"_despliegue.origen={cab['origen']}\")\n    if cab[\"origen_sha256\"] != hashlib.sha256(datos).hexdigest():\n        mal.append(\"_despliegue.origen_sha256 no es el del repo de ahora: falta desplegar\")\n    if not re.fullmatch(r\"[a-z0-9-]{1,64}\", str(cab[\"hospital\"])):\n        mal.append(f\"_despliegue.hospital={cab['hospital']}\")\n    if comp == \"firewall-acl-agent\":\n        repo[\"protegidos\"][\"hospital_id\"] = cab[\"hospital\"]\n    if json.dumps(puesto, sort_keys=True) != json.dumps(repo, sort_keys=True):  # texto: distingue 1, 1.0 y true\n        dif = sorted(k for k in set(puesto) | set(repo) if json.dumps(puesto.get(k), sort_keys=True) != json.dumps(repo.get(k), sort_keys=True))\n        mal.append(\"no es el del repo en: \" + \", \".join(dif))\n    return mal\n\n\ndef main():\n    if os.geteuid() != 0:\n        print(\"\u274c hace falta root\")\n        return 1\n    fallos = 0\n\n    def ver(ok, texto):\n        nonlocal fallos\n        print((\"PASA  \" if ok else \"FALLA \") + texto)\n        fallos += not ok\n\n    _, conf = leer(os.path.join(RAIZ, \"provisioning/aplicar-config/defender.json\"))\n    comps = conf[\"componentes\"]\n    ver(set(comps) == set(ORIGEN), \"defender.json lleva los cuatro componentes\")\n    for comp, p in comps.items():\n        mal = defectos(comp, p[\"destino\"], int(p[\"modo\"], 8))\n        ver(not mal, f\"{p['destino']}\" + (\": \" + \"; \".join(mal) if mal else \" es lo del repo, de root y con su cabecera\"))\n\n    # contra ficheros malos\n    p = comps[\"firewall-acl-agent\"]\n    if not defectos(\"firewall-acl-agent\", p[\"destino\"], int(p[\"modo\"], 8)):\n        with tempfile.TemporaryDirectory() as t:\n            f, modo = os.path.join(t, \"firewall.json\"), int(p[\"modo\"], 8)\n\n            def caso(nombre, romper):\n                if os.path.lexists(f):\n                    os.unlink(f)\n                shutil.copy(p[\"destino\"], f)\n                os.chmod(f, modo)\n                romper()\n                ver(bool(defectos(\"firewall-acl-agent\", f, modo)), \"rechaza \" + nombre)\n\n            def cambiar(cambio):\n                _, d = leer(f)\n                cambio(d)\n                with open(f, \"w\", encoding=\"utf-8\") as fh:\n                    json.dump(d, fh)\n\n            def enlazar():\n                os.unlink(f)\n                os.symlink(os.path.join(RAIZ, ORIGEN[\"firewall-acl-agent\"]), f)\n            shutil.copy(p[\"destino\"], f)\n            os.chmod(f, modo)\n            ver(not defectos(\"firewall-acl-agent\", f, modo), \"acepta una copia igual (los rechazos de abajo no son por la copia)\")\n            caso(\"un enlace al repo\", enlazar)\n            caso(\"un fichero que escribe el grupo\", lambda: os.chmod(f, 0o460))\n            caso(\"un campo cambiado\", lambda: cambiar(lambda d: d[\"operation\"].update(dry_run=not d[\"operation\"][\"dry_run\"])))\n            caso(\"un campo de m\u00e1s\", lambda: cambiar(lambda d: d.update(otro=1)))\n            caso(\"un JSON sin cabecera\", lambda: cambiar(lambda d: d.pop(\"_despliegue\")))\n            caso(\"uno desplegado con otro fichero del repo\", lambda: cambiar(lambda d: d[\"_despliegue\"].update(origen_sha256=\"0\" * 64)))\n    print(\"[JSON-DESPLEGADOS] RESULTADO \" + (\"PASA\" if not fallos else f\"FALLA ({fallos})\"))\n    return 1 if fallos else 0\n\n\nif __name__ == \"__main__\":\n    sys.exit(main())\n"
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
