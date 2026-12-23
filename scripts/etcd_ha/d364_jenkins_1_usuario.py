#!/usr/bin/env python3
# d364_jenkins_1_usuario.py - Jenkins con el usuario de su paquete, no como root [JENKINS-SIN-ROOT-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "scripts/jenkins/jenkins_instalar.sh",
"partida": "5c09f2f03054bd087f3fa40b447f51e5024330a3ef411802d41fb97d7b9e3ef2",
"llegada": "889feca5f47636de11f966f520db534b050ead782c3cc6287e748a31ddb3a764",
"anclas": [
[
"retirar() {\n  rm -f /etc/apt/sources.list.d/jenkins.list /usr/share/keyrings/jenkins.gpg /usr/share/keyrings/jenkins-keyring.gpg\n  echo \"\u274c $TAG Jenkins NO instalado: $1. El lab sigue sin Jenkins (EMECAS no lo usa); repositorio retirado para no romper los apt-get update siguientes.\"\n  exit 3\n}\n\nif instalado; then\n  echo \"\u2705 $TAG Jenkins ya instalado ($(dpkg-query -W -f='${Version}' jenkins)) \u2014 asegurando arranque...\"\n  systemctl start jenkins 2>/dev/null || true\n",
"retirar() {\n  rm -f /etc/apt/sources.list.d/jenkins.list /usr/share/keyrings/jenkins.gpg /usr/share/keyrings/jenkins-keyring.gpg\n  instalado || rm -f \"$DROPIN\"\n  echo \"\u274c $TAG Jenkins NO instalado: $1. El lab sigue sin Jenkins (EMECAS no lo usa); repositorio retirado para no romper los apt-get update siguientes.\"\n  exit 3\n}\n\n# [JENKINS-SIN-ROOT-D364] Jenkins corre con el usuario jenkins de su paquete, nunca como root (decisi\u00f3n de Alonso DAY363).\n# El drop-in solo pone el Java, y se escribe ANTES de instalar: el paquete arranca Jenkins en su postinst y as\u00ed ya lo lee.\n# Medido DAY364: escrito despu\u00e9s, con User=root y un start que no hac\u00eda nada (ya estaba en marcha), Jenkins corr\u00eda como\n# jenkins hasta el siguiente arranque de la VM, y desde ah\u00ed como root (DAY363: root, pid 615).\nDROPIN=/etc/systemd/system/jenkins.service.d/java21.conf\nescribir_dropin() {\n  mkdir -p \"$(dirname \"$DROPIN\")\" &&\n  printf '[Service]\\nEnvironment=\"JAVA_HOME=%s\"\\nEnvironment=\"PATH=%s/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\"\\n' \\\n    \"$JAVA_DIR\" \"$JAVA_DIR\" > \"$DROPIN\" && systemctl daemon-reload\n}\n\nif instalado; then\n  escribir_dropin || { echo \"\u274c $TAG $DROPIN\"; exit 1; }\n  echo \"\u2705 $TAG Jenkins ya instalado ($(dpkg-query -W -f='${Version}' jenkins)) \u2014 asegurando arranque...\"\n  systemctl start jenkins 2>/dev/null || true\n"
],
[
"repo_oficial jenkins \"$URL_CLAVE\" \"$CLAVE\" \"$URL_REPO\" \"binary/\" || retirar \"la clave de $URL_CLAVE no se pudo comprobar con $CLAVE\"\nactualizar_indices || retirar \"apt-get update fall\u00f3 con el repositorio de Jenkins\"\n# Nunca una pregunta de dpkg (DEBIAN_FRONTEND solo cubre debconf): confdef/confold y sin terminal\nDEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \\\n",
"repo_oficial jenkins \"$URL_CLAVE\" \"$CLAVE\" \"$URL_REPO\" \"binary/\" || retirar \"la clave de $URL_CLAVE no se pudo comprobar con $CLAVE\"\nactualizar_indices || retirar \"apt-get update fall\u00f3 con el repositorio de Jenkins\"\nescribir_dropin || retirar \"no se pudo escribir $DROPIN\"\n# Nunca una pregunta de dpkg (DEBIAN_FRONTEND solo cubre debconf): confdef/confold y sin terminal\nDEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \\\n"
],
[
"instalado || retirar \"dpkg no lo da por instalado\"\n\n# Fix DAY 160: Jenkins como root en dev, con el Java 21 de Temurin ($JAVA_DIR)\n{ echo \"JAVA_HOME=$JAVA_DIR\"; echo \"JAVA=$JAVA_DIR/bin/java\"; } >> /etc/default/jenkins || { echo \"\u274c $TAG /etc/default/jenkins\"; exit 1; }\nsed -i 's/^JENKINS_USER=.*/JENKINS_USER=root/; s/^JENKINS_GROUP=.*/JENKINS_GROUP=root/' /etc/default/jenkins\nmkdir -p /etc/systemd/system/jenkins.service.d\nprintf '[Service]\\nUser=root\\nGroup=root\\nEnvironment=\"JAVA_HOME=%s\"\\nEnvironment=\"PATH=%s/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin\"\\n' \\\n  \"$JAVA_DIR\" \"$JAVA_DIR\" > /etc/systemd/system/jenkins.service.d/java21.conf\nsystemctl daemon-reload\nsystemctl enable jenkins || { echo \"\u274c $TAG systemctl enable jenkins\"; exit 1; }\nsystemctl start jenkins || { echo \"\u274c $TAG systemctl start jenkins\"; exit 1; }\n",
"instalado || retirar \"dpkg no lo da por instalado\"\n\n# el Java 21 de Temurin ($JAVA_DIR), tambi\u00e9n para quien lea /etc/default/jenkins\n{ echo \"JAVA_HOME=$JAVA_DIR\"; echo \"JAVA=$JAVA_DIR/bin/java\"; } >> /etc/default/jenkins || { echo \"\u274c $TAG /etc/default/jenkins\"; exit 1; }\nsystemctl enable jenkins || { echo \"\u274c $TAG systemctl enable jenkins\"; exit 1; }\nsystemctl start jenkins || { echo \"\u274c $TAG systemctl start jenkins\"; exit 1; }\n"
]
]
}
]
""")
REQUIERE = {}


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
