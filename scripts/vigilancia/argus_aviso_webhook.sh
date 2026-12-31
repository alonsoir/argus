#!/usr/bin/env bash
# scripts/vigilancia/argus_aviso_webhook.sh — [AVISO-ADMIN-D367] pone, prueba o quita el webhook de Discord de argus-aviso.
# Instalado como /usr/local/sbin/argus-aviso-webhook. Se ejecuta EN la VM wazuh como root (make aviso-webhook | aviso-prueba | aviso-webhook-quitar desde el Mac):
#   poner    lo pide por teclado sin enseñarlo, comprueba su forma, lo deja en /etc/argus-vigilancia/discord.webhook (0600
#            root) y reinicia el servicio. Nunca pasa por argumentos, entorno, historial, /vagrant ni log.
#   prueba   manda un mensaje de prueba de verdad; rc 0 solo si Discord lo confirma
#   quitar   lo borra y reinicia el servicio (los avisos siguientes: resultado=sin_destino)
# Al cambiarlo o quitarlo sale un último mensaje por el que había [AVISO-DESTINO-D373].
set -u
LC_ALL=C; export LC_ALL
umask 077
F=/etc/argus-vigilancia/discord.webhook
PY=/opt/argus/vigilancia/argus_aviso.py
fallo() { echo "[AVISO-WEBHOOK] FALLA: $*"; exit 1; }
[ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
[ -r "$PY" ] || fallo "falta $PY: vagrant provision wazuh --provision-with argus-aviso"
case "${1:-}" in
poner)
  [ -t 0 ] || fallo "hace falta un terminal (no se lee de una tubería)"
  T=$(mktemp "$F.XXXXXX") || fallo "no se puede escribir en $(dirname "$F")"
  trap 'rm -f "$T"' EXIT
  printf 'Pega la URL del webhook (no se ve) y pulsa Intro: '
  IFS= read -rs URL; echo
  printf '%s\n' "$URL" > "$T"; unset URL
  python3 -I "$PY" --valida "$T" || fallo "no tiene la forma de un webhook de Discord: no se ha tocado nada"
  chown root:root "$T" && chmod 0600 "$T" && mv -f "$T" "$F" || fallo "no se pudo poner $F"
  systemctl restart argus-aviso.service || fallo "argus-aviso no arranca (journalctl -t argus-aviso)"
  echo "[AVISO-WEBHOOK] puesto. Compruébalo con: sudo argus-aviso-webhook prueba   (en el lab, make aviso-prueba)";;
prueba) python3 -I "$PY" --prueba "$F";;
quitar)
  rm -f "$F" && systemctl restart argus-aviso.service || fallo "no se pudo quitar"
  echo "[AVISO-WEBHOOK] quitado";;
*) echo "uso: $0 poner | prueba | quitar"; exit 2;;
esac
