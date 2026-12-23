#!/usr/bin/env python3
# d364_jenkins_3_test.py - make test-jenkins-sin-root, en el EMECAS [JENKINS-SIN-ROOT-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "348e7caaaaa45cdfd99c36ee7a58f2a2c7b9f37b7701eabfbe461d6b0e252217",
"llegada": "a8c9641b57456973456b6bc989d94114de5e4717ef985cf3b0dc3940fe0baf2b",
"anclas": [
[
"\n# [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, no como root (tambi\u00e9n etcd-cluster-deploy): la clave de\n# despliegue es suya.\ndeploy-configs:\n\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n",
"\n# [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, no como root (tambi\u00e9n etcd-cluster-deploy): la clave de\n# despliegue es suya. Lo comprueba make test-jenkins-sin-root.\ndeploy-configs:\n\t@echo \"\ud83d\ude80 Desplegando configs por entorno (Ansible) (dev)...\"\n"
],
[
"\t@# [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5: argus-infra (VM etcd) y la vigilancia de 8e.4d (manager y argus-disco)\n\t@$(EMECAS_PASO) test-argus-infra -- $(MAKE) test-argus-infra\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n\t@# su reinicio de uno en uno, en cada EMECAS. Medido DAY327: 55 s y 198 s; 0 CRITICAL de Falco; sus trazas Notice\n",
"\t@# [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5: argus-infra (VM etcd) y la vigilancia de 8e.4d (manager y argus-disco)\n\t@$(EMECAS_PASO) test-argus-infra -- $(MAKE) test-argus-infra\n\t@# [JENKINS-SIN-ROOT-D364] ni Jenkins ni Ansible, como root; antes de los dos tests que despliegan con esa clave\n\t@$(EMECAS_PASO) test-jenkins-sin-root -- $(MAKE) test-jenkins-sin-root\n\t@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisi\u00f3n de Alonso DAY326): el cl\u00faster etcd de verdad y\n\t@# su reinicio de uno en uno, en cada EMECAS. Medido DAY327: 55 s y 198 s; 0 CRITICAL de Falco; sus trazas Notice\n"
],
[
"\t@vagrant ssh control-1 -c \"cd /tmp && python3 -I /vagrant/tools/argus-infra/test_argus_infra.py\"\n\n# [CLAVE-BRONCE-D326] (Mac): tests de scripts/bronze_key/clave_bronce.py (unittest, biblioteca est\u00e1ndar, sin red) con el\n# Python del defender, donde se ejecuta la orden: el bloque etcd del JSON, la respuesta de /secrets/valid/{c} y la orden.\n",
"\t@vagrant ssh control-1 -c \"cd /tmp && python3 -I /vagrant/tools/argus-infra/test_argus_infra.py\"\n\n# [JENKINS-SIN-ROOT-D364] (Mac): en el defender, de solo lectura: ni Jenkins ni Ansible son root (el proceso y la unidad de\n# Jenkins, su sudo, la clave de despliegue, los inventarios y el Makefile). Sin Jenkins instalado, el resto se comprueba igual.\n.PHONY: test-jenkins-sin-root\ntest-jenkins-sin-root:\n\t@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \\\n\t  vagrant ssh defender -c \"sudo bash /vagrant/scripts/jenkins/test_jenkins_sin_root.sh\" < /dev/null\n\n# [CLAVE-BRONCE-D326] (Mac): tests de scripts/bronze_key/clave_bronce.py (unittest, biblioteca est\u00e1ndar, sin red) con el\n# Python del defender, donde se ejecuta la orden: el bloque etcd del JSON, la respuesta de /secrets/valid/{c} y la orden.\n"
]
]
},
{
"ruta": "scripts/jenkins/test_jenkins_sin_root.sh",
"partida": null,
"llegada": "8e725097ad846b9e77712d4ebb3dc5d6e9c3ec74a3f00f8c767a3f076e5744eb",
"contenido": "#!/usr/bin/env bash\n# scripts/jenkins/test_jenkins_sin_root.sh \u2014 [JENKINS-SIN-ROOT-D364] DEBT-DESPLIEGUE-SIN-ROOT-001: ni Jenkins ni Ansible\n# corren como root en el defender. Solo lectura. Defender, root (make test-jenkins-sin-root):\n#   J1 la unidad de Jenkins, con sus drop-in, dice User=jenkins y Group=jenkins (lo que har\u00e1 en el pr\u00f3ximo arranque);\n#   J2 el proceso es de jenkins, y su JAVA_HOME es el del drop-in: lo ley\u00f3 al arrancar;\n#   J3 nada de /var/lib/jenkins es de otro usuario (si ha corrido como root, queda rastro y como jenkins no arrancar\u00eda);\n#   J4 jenkins no puede usar sudo;\n#   J5 la clave de despliegue es de jenkins (0600, en un directorio 0700) y no queda ninguna en /root/.ssh;\n#   J6 el Makefile lanza sus dos ansible-playbook del lab como jenkins, y ning\u00fan inventario apunta a /root.\n# J1-J3, solo con Jenkins instalado (EMECAS no depende de \u00e9l, decisi\u00f3n de Alonso DAY323); el resto, siempre. J1, J2, J4 y J6\n# se prueban tambi\u00e9n contra datos malos: una comprobaci\u00f3n que los diera por buenos es un fallo.\nset -u\nLC_ALL=C; export LC_ALL\n[ \"$(id -u)\" = 0 ] || { echo \"\u274c hace falta root\"; exit 1; }\nRAIZ=$(cd \"$(dirname \"$0\")/../..\" && pwd)\nCASA=/var/lib/jenkins\nK=$CASA/.ssh/argus_deploy_ed25519\nT=$(mktemp -d) || exit 1\ntrap 'rm -rf \"$T\"' EXIT\nfallos=0\nver() { if [ \"$1\" = 0 ]; then echo \"PASA  $2\"; else echo \"FALLA $2\"; fallos=$((fallos + 1)); fi; }\nno() { ! \"$@\"; }\n\nunidad_bien() { [ \"$(printf '%s\\n' \"$1\" | sort | xargs)\" = \"Group=jenkins User=jenkins\" ]; }       # salida de systemctl show\nproceso_bien() { [ \"$1\" = jenkins ] && printf '%s\\n' \"$2\" | grep -qxE 'JAVA_HOME=/usr/lib/jvm/temurin-[0-9]+-jdk-amd64'; }  # due\u00f1o, entorno\nsudo_bien() { printf '%s\\n' \"$1\" | grep -q '^User jenkins is not allowed to run sudo on '; }          # salida de sudo -l -U\nrepo_bien() {  # $1 = ra\u00edz: Makefile e inventarios\n  local n m\n  n=$(grep -c 'sudo -H -u jenkins ansible-playbook ' \"$1/Makefile\")\n  m=$(grep -cE 'sudo (-H )?ansible-playbook' \"$1/Makefile\")\n  [ \"$n\" = 2 ] && [ \"$m\" = 0 ] && ! grep -qF /root/ \"$1/ansible/inventory/dev.yml\" \"$1/ansible/inventory/ejemplo-preprod/hosts.yml\"\n}\n\nif dpkg-query -W -f='${Status}' jenkins 2> /dev/null | grep -q 'install ok installed'; then\n  U=$(systemctl show -p User -p Group jenkins)\n  unidad_bien \"$U\"; ver $? \"J1 la unidad de Jenkins, como jenkins ($(printf '%s' \"$U\" | xargs))\"\n  P=$(systemctl show -p MainPID --value jenkins)\n  if [ \"${P:-0}\" != 0 ]; then\n    D=$(ps -o user= -p \"$P\" | xargs); E=$(tr '\\0' '\\n' < \"/proc/$P/environ\")\n    proceso_bien \"$D\" \"$E\"; ver $? \"J2 el proceso, de jenkins y con el Java del drop-in (due\u00f1o $D, $(printf '%s\\n' \"$E\" | grep '^JAVA_HOME=' || echo 'sin JAVA_HOME'))\"\n  else\n    ver 1 \"J2 Jenkins est\u00e1 instalado pero no est\u00e1 en marcha\"\n  fi\n  N=$(find \"$CASA\" -xdev ! -user jenkins 2> /dev/null | wc -l)\n  [ \"$N\" = 0 ]; ver $? \"J3 nada de $CASA es de otro usuario ($N)\"\nelse\n  echo \"      J1-J3 no se comprueban: Jenkins no est\u00e1 instalado\"\nfi\nS=$(sudo -l -U jenkins 2>&1)\nsudo_bien \"$S\"; ver $? \"J4 jenkins no puede usar sudo\"\nM=$(stat -c '%U %a' \"$K\" \"$CASA/.ssh\" 2> /dev/null | xargs)\n[ \"$M\" = \"jenkins 600 jenkins 700\" ]; ver $? \"J5 la clave de despliegue, de jenkins (${M:-no est\u00e1 en $K})\"\n[ ! -e /root/.ssh/argus_deploy_ed25519 ]; ver $? \"J5 y ninguna en /root/.ssh\"\nrepo_bien \"$RAIZ\"; ver $? \"J6 el Makefile lanza Ansible como jenkins y los inventarios no usan /root\"\n\n# contra datos malos\nno unidad_bien $'User=root\\nGroup=root'; ver $? \"J1 rechaza una unidad con User=root\"\nno unidad_bien 'User=jenkins'; ver $? \"J1 rechaza una unidad sin Group=jenkins\"\nno proceso_bien root 'JAVA_HOME=/usr/lib/jvm/temurin-21-jdk-amd64'; ver $? \"J2 rechaza un proceso de root\"\nno proceso_bien jenkins 'PATH=/usr/bin'; ver $? \"J2 rechaza un proceso que no ley\u00f3 el drop-in\"\nno sudo_bien $'User jenkins may run the following commands on defender:\\n    (ALL) NOPASSWD: ALL'; ver $? \"J4 rechaza un sudo para todo\"\nfor v in Makefile ansible/inventory/dev.yml; do\n  rm -rf \"$T/r\"; mkdir -p \"$T/r/ansible/inventory/ejemplo-preprod\"\n  cp \"$RAIZ/Makefile\" \"$T/r/\"\n  cp \"$RAIZ/ansible/inventory/dev.yml\" \"$T/r/ansible/inventory/\"\n  cp \"$RAIZ/ansible/inventory/ejemplo-preprod/hosts.yml\" \"$T/r/ansible/inventory/ejemplo-preprod/\"\n  sed -i 's/sudo -H -u jenkins ansible-playbook/sudo ansible-playbook/; s#/var/lib/jenkins/.ssh#/root/.ssh#' \"$T/r/$v\"\n  no cmp -s \"$RAIZ/$v\" \"$T/r/$v\" && no repo_bien \"$T/r\"; ver $? \"J6 rechaza $v como antes de DAY364\"\ndone\nif [ \"$fallos\" = 0 ]; then echo \"[JENKINS-SIN-ROOT] RESULTADO PASA\"; exit 0; fi\necho \"[JENKINS-SIN-ROOT] RESULTADO FALLA ($fallos)\"\nexit 1\n"
}
]
""")
REQUIERE = {
    "Makefile": "348e7caaaaa45cdfd99c36ee7a58f2a2c7b9f37b7701eabfbe461d6b0e252217",
    "Vagrantfile": "4a0f982c166a644c1515db9be8eced7b1260ad2243719f38ca0f5c377f33825b",
    "ansible/inventory/dev.yml": "ba5f67fe2002d61aff7ad3054c5c3f7c09d026326381cdbab4250572bccc5b78",
    "ansible/inventory/ejemplo-preprod/hosts.yml": "15071eb8d4cd66a8d0e4f1a357686344d00785cece8d29be37006b32a2f9b189",
    "scripts/jenkins/clave_despliegue.sh": "0e7bbfdfcb879f7a7e9ad31d845e4128f68a76447b30c735b2234560f8dc137e"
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
