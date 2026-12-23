#!/usr/bin/env bash
# scripts/jenkins/clave_despliegue.sh — [JENKINS-SIN-ROOT-D364] DEBT-DESPLIEGUE-SIN-ROOT-001 (opción A, decisión de Alonso
# DAY364): la clave SSH con la que Ansible entra en los nodos como argus-deploy es del usuario jenkins, no de root. Lo llama
# el aprovisionador deploy-key del defender (run: always). Uso (defender, root): bash clave_despliegue.sh <dir de la pública>
#  - El usuario jenkins existe aunque Jenkins no se haya podido instalar (rc 3 de jenkins_instalar.sh): el EMECAS despliega
#    con él y no depende de Jenkins (decisión de Alonso DAY323). Es el mismo que crea el paquete, que lo respeta si ya está.
#  - La clave de antes (/root/.ssh, DAY315) se traslada: es la misma y los nodos la siguen autorizando.
#  - Root no escribe ni lee dentro del directorio de jenkins: lo hace jenkins (un enlace puesto ahí no engaña a root).
# La privada nunca sale del defender; la pública queda en <dir>/argus_deploy_ed25519.pub.
set -eu
DEST=${1:?uso: clave_despliegue.sh <directorio de la pública>}
CASA=/var/lib/jenkins
K=$CASA/.ssh/argus_deploy_ed25519
VIEJA=/root/.ssh/argus_deploy_ed25519
[ "$(id -u)" = 0 ] || { echo "❌ deploy-key: hace falta root"; exit 1; }
if ! id jenkins > /dev/null 2>&1; then
  adduser --system --quiet --group --home "$CASA" --no-create-home --shell /bin/bash --gecos Jenkins jenkins
  echo "✅ deploy-key: usuario jenkins creado"
fi
[ -d "$CASA" ] || install -d -m 0755 -o jenkins -g jenkins "$CASA"
jk() { runuser -u jenkins -- "$@"; }
jk mkdir -p "$CASA/.ssh"
jk chmod 0700 "$CASA/.ssh"
if [ -f "$VIEJA" ]; then
  if ! jk test -s "$K"; then
    # shellcheck disable=SC2016
    jk sh -c 'umask 077; cat > "$1"' sh "$K" < "$VIEJA"
    # shellcheck disable=SC2016
    # la pública se rehace desde la privada; -y puede añadir el comentario: se quedan los dos primeros campos y el nuestro
    jk sh -c 'P=$(ssh-keygen -y -P "" -f "$1" | cut -d" " -f1,2) && echo "$P argus-deploy@defender" > "$1.pub"' sh "$K"
    [ "$(jk cut -d' ' -f1,2 "$K.pub")" = "$(ssh-keygen -y -P "" -f "$VIEJA" | cut -d' ' -f1,2)" ] \
      || { echo "❌ deploy-key: la clave trasladada no es la de $VIEJA; no se borra"; exit 1; }
    echo "✅ deploy-key: clave de $VIEJA trasladada a $K"
  fi
  rm -f "$VIEJA" "$VIEJA.pub"
fi
if ! jk test -s "$K"; then
  jk rm -f "$K" "$K.pub"
  jk ssh-keygen -q -t ed25519 -N "" -C "argus-deploy@defender" -f "$K"
  echo "✅ deploy-key: clave de despliegue nueva"
fi
jk chmod 0600 "$K"
mkdir -p "$DEST"
jk cat "$K.pub" > "$DEST/argus_deploy_ed25519.pub"
echo "✅ deploy-key: $(ssh-keygen -lf "$DEST/argus_deploy_ed25519.pub" | awk '{print $2}') publicada en $DEST (solo la pública); la privada, de jenkins en $K"
