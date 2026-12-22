#!/usr/bin/env bash
# scripts/jenkins/jenkins_instalar.sh — [JENKINS-CLAVE-D323] Jenkins en el defender desde el repositorio apt de su
# mantenedor (pkg.jenkins.io), con la clave comprobada por huella (provisioning/jenkins/CLAVE, repo_oficial de
# scripts/vigilancia/lib_apt_oficial.sh), como Wazuh y Falco. Lo llama el aprovisionador all-dependencies del defender.
# Medido DAY323: la clave se pedía a un keyserver de terceros con los errores a /dev/null; no respondió, el anillo quedó
# vacío, apt rechazó el repositorio (NO_PUBKEY 7198F4B714ABFC68), el bloque dijo «✅ Jenkins instalado» sin Jenkins y el
# repositorio roto tumbó el apt-get update de vault-install (EMECAS parado en vagrant-up).
# Decisión de Alonso DAY323: si Jenkins no se puede instalar, se avisa en alto y el lab sigue sin él (EMECAS no usa
# Jenkins), pero SIN dejar configurado un repositorio que rompa los apt-get update siguientes.
# Uso (defender, root): bash /vagrant/scripts/jenkins/jenkins_instalar.sh   (JENKINS_CLAVE=fichero: otras huellas)
# rc: 0 Jenkins instalado (o ya estaba); 3 NO instalado, avisado y con el repositorio retirado; 1 instalado pero sin
#     poder configurarlo o arrancarlo.
set -u
RAIZ=$(cd "$(dirname "$0")/../.." && pwd)
CLAVE=${JENKINS_CLAVE:-$RAIZ/provisioning/jenkins/CLAVE}
URL_CLAVE=https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key
URL_REPO=https://pkg.jenkins.io/debian-stable
# [TERCEROS-TEMURIN-D335] Jenkins 2.555+ requiere Java 21 (Fix DAY 160): el de scripts/terceros/temurin_instalar.sh,
# en el directorio del paquete temurin-<mayor>-jdk (la mayor, de provisioning/temurin/VERSION)
TEMURIN_VERSION=$(tr -d '[:space:]' < "$RAIZ/provisioning/temurin/VERSION" 2>/dev/null)
JAVA_DIR=/usr/lib/jvm/temurin-${TEMURIN_VERSION%%.*}-jdk-amd64
TAG="[JENKINS-INSTALAR]"
instalado() { dpkg-query -W -f='${Status}' jenkins 2>/dev/null | grep -q 'install ok installed'; }
retirar() {
  rm -f /etc/apt/sources.list.d/jenkins.list /usr/share/keyrings/jenkins.gpg /usr/share/keyrings/jenkins-keyring.gpg
  instalado || rm -f "$DROPIN"
  echo "❌ $TAG Jenkins NO instalado: $1. El lab sigue sin Jenkins (EMECAS no lo usa); repositorio retirado para no romper los apt-get update siguientes."
  exit 3
}

# [JENKINS-SIN-ROOT-D364] Jenkins corre con el usuario jenkins de su paquete, nunca como root (decisión de Alonso DAY363).
# El drop-in solo pone el Java, y se escribe ANTES de instalar: el paquete arranca Jenkins en su postinst y así ya lo lee.
# Medido DAY364: escrito después, con User=root y un start que no hacía nada (ya estaba en marcha), Jenkins corría como
# jenkins hasta el siguiente arranque de la VM, y desde ahí como root (DAY363: root, pid 615).
DROPIN=/etc/systemd/system/jenkins.service.d/java21.conf
escribir_dropin() {
  mkdir -p "$(dirname "$DROPIN")" &&
  printf '[Service]\nEnvironment="JAVA_HOME=%s"\nEnvironment="PATH=%s/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"\n' \
    "$JAVA_DIR" "$JAVA_DIR" > "$DROPIN" && systemctl daemon-reload
}

if instalado; then
  escribir_dropin || { echo "❌ $TAG $DROPIN"; exit 1; }
  echo "✅ $TAG Jenkins ya instalado ($(dpkg-query -W -f='${Version}' jenkins)) — asegurando arranque..."
  systemctl start jenkins 2>/dev/null || true
  exit 0
fi
echo "📦 $TAG instalando Jenkins 2.555+ desde $URL_REPO (clave por huella: $CLAVE)"
rm -f /usr/share/keyrings/jenkins-keyring.gpg   # anillo del keyserver de antes de DAY323
# Sin el paquete instalado, un /etc/default/jenkins solo puede ser resto de un intento anterior. Medido DAY323: el
# bloque viejo del Vagrantfile lo escribía aunque Jenkins no se instalara, y al instalar después dpkg se quedó
# preguntando qué hacer con él (pregunta interactiva en un aprovisionamiento: colgado). Fuera.
rm -f /etc/default/jenkins
# [TERCEROS-TEMURIN-D335] sin Java no hay Jenkins: se avisa en alto y el lab sigue sin él (decisión de Alonso DAY323)
bash "$RAIZ/scripts/terceros/temurin_instalar.sh" || retirar "Temurin (Java en $JAVA_DIR) no se pudo instalar"
# shellcheck source=../vigilancia/lib_apt_oficial.sh
. "$RAIZ/scripts/vigilancia/lib_apt_oficial.sh"
repo_oficial jenkins "$URL_CLAVE" "$CLAVE" "$URL_REPO" "binary/" || retirar "la clave de $URL_CLAVE no se pudo comprobar con $CLAVE"
actualizar_indices || retirar "apt-get update falló con el repositorio de Jenkins"
escribir_dropin || retirar "no se pudo escribir $DROPIN"
# Nunca una pregunta de dpkg (DEBIAN_FRONTEND solo cubre debconf): confdef/confold y sin terminal
DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confdef -o Dpkg::Options::=--force-confold \
  jenkins < /dev/null || retirar "apt-get install jenkins falló"
instalado || retirar "dpkg no lo da por instalado"

# el Java 21 de Temurin ($JAVA_DIR), también para quien lea /etc/default/jenkins
{ echo "JAVA_HOME=$JAVA_DIR"; echo "JAVA=$JAVA_DIR/bin/java"; } >> /etc/default/jenkins || { echo "❌ $TAG /etc/default/jenkins"; exit 1; }
systemctl enable jenkins || { echo "❌ $TAG systemctl enable jenkins"; exit 1; }
systemctl start jenkins || { echo "❌ $TAG systemctl start jenkins"; exit 1; }
echo "✅ $TAG Jenkins $(dpkg-query -W -f='${Version}' jenkins) instalado (puerto 8080)"
echo "⚠️  Password inicial: sudo cat /var/lib/jenkins/secrets/initialAdminPassword"
