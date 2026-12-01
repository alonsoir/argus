#!/usr/bin/env bash
# scripts/terceros/vault_instalar.sh — [TERCEROS-VAULT-D333] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001, lente Vault:
# HashiCorp Vault desde el repositorio apt oficial de HashiCorp, con su clave comprobada por huella y la versión fijada.
# Se ejecuta EN el defender y en la VM etcd (control-1), como root: aprovisionador vault-install del Vagrantfile
# (VAULT_INSTALL, [VAULT-INSTALL-D312]: un único sitio donde se instala Vault). Lee de provisioning/vault/:
#   VERSION  versión exacta del paquete deb, X.Y.Z-N (p. ej. 2.2.1-1). Sin defecto: mal o ausente, para (error de
#            fabricante: el lab lo ve antes que nadie).
#   CLAVE    huella de la clave de firma del repositorio (lib_apt_oficial.sh)
# Antes (hasta DAY332): la versión en el Vagrantfile (VAULT_PIN) y la clave bajada con wget e instalada sin comprobar,
# fuera la que fuera. HashiCorp la rotó el 10-sep-2026 (medido DAY333; ver provisioning/vault/CLAVE).
# Uso: vault_instalar.sh ORIGEN [NOTA]
#   ORIGEN  de dónde sale el .deb ([CACHE-DESCARGAS-D343] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, ao_deb_obtener y
#           ao_instalar_deb_fijado de lib_apt_oficial.sh, como Falco y el agente de Wazuh): descarga en el defender (lo
#           baja una vez por corrida a la caché dist/vendor/, que el EMECAS vacía al empezar); en control-1, cache con
#           argus_lab_cache_descargas encendido (all.yml; sin el .deb en la caché, FALLA) y directo apagado (lo baja del
#           repositorio de HashiCorp). Medido DAY343: el EMECAS verde de DAY342 lo bajaba 2 veces (defender y
#           control-1, 188 MB cada una).
#   NOTA    línea para el log: el valor aplicado de argus_lab_cache_descargas y de dónde sale (la pone el Vagrantfile).
#   SHA256  (provisioning/vault/) sha256 del .deb de VERSION: no se instala otro, venga de donde venga.
# El repositorio de HashiCorp (con la clave comprobada) se pone solo si hay que bajar el .deb (hasta DAY342, siempre: la
# migración de la clave rotada el 10-sep-2026 ya la hizo cada EMECAS desde cero). El anillo de antes de la rotación
# (hashicorp-archive-keyring.gpg) se sigue borrando si ya nadie lo nombra.
# Las funciones vault_* no tocan el sistema (las prueba scripts/terceros/test_vault_instalar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
log() { echo "[TERCEROS-VAULT] $*"; }
fallo() { echo "[TERCEROS-VAULT] FALLA: $*"; exit 1; }

# vault_version_valida VERSION -> rc 0 si es X.Y.Z-N (la cadena entera: un salto de línea dentro también es error)
vault_version_valida() {
  [[ "$1" =~ ^[0-9]{1,3}[.][0-9]{1,3}[.][0-9]{1,3}-[0-9]{1,3}$ ]]
}

# vault_binario_cuadra VERSION LINEA -> rc 0 si la primera línea de `vault version` es de esa versión
# (medido DAY332: "Vault v2.2.1 (0e7c41b936218bd2401ab0f891c93bec10e2e8e4), built 2026-10-22T16:27:49Z")
vault_binario_cuadra() {
  case "$2" in
    "Vault v${1%-*} ("*) return 0 ;;
  esac
  return 1
}

# vault_origen_valido ORIGEN -> rc 0 si es descarga, cache o directo
vault_origen_valido() {
  case "$1" in
    descarga|cache|directo) return 0 ;;
  esac
  return 1
}

# vault_anillo_huerfano ANILLO FICHERO... -> rc 0 si ninguno de los ficheros (los de apt) nombra el anillo
vault_anillo_huerfano() {
  local anillo=$1; shift
  ! grep -qsF "$anillo" "$@"
}

# vault_preparar_repo — el repositorio de HashiCorp con su clave comprobada y los índices al día; solo lo llama
# ao_deb_obtener si hay que bajar el .deb. Lee VAULT_CLAVE (la pone main).
vault_preparar_repo() {
  repo_oficial hashicorp https://apt.releases.hashicorp.com/gpg "$VAULT_CLAVE" \
    https://apt.releases.hashicorp.com "bookworm main" || { log "FALLA: repositorio de HashiCorp"; return 1; }
  actualizar_indices || { log "FALLA: apt-get update"; return 1; }
}
vault_borrar_tmp() { [ -z "${AO_DEB_TMP:-}" ] || rm -rf "$AO_DEB_TMP"; }

main() {
  local origen=${1:-} nota=${2:-} src=${VAULT_SRC:-/vagrant/provisioning/vault} cache=${VAULT_CACHE:-/vagrant/dist/vendor}
  local lib v actual linea hecho=0
  local viejo=/usr/share/keyrings/hashicorp-archive-keyring.gpg
  lib=$(dirname "${BASH_SOURCE[0]}")/../vigilancia/lib_apt_oficial.sh
  [ "$(id -u)" = 0 ] || fallo "hay que ejecutarlo como root"
  vault_origen_valido "$origen" \
    || fallo "origen del .deb '$origen' (descarga en el defender; cache o directo en control-1, según argus_lab_cache_descargas)"
  for f in VERSION CLAVE SHA256; do [ -r "$src/$f" ] || fallo "no leo $src/$f"; done
  VAULT_CLAVE=$src/CLAVE
  v=$(tr -d '[:space:]' < "$src/VERSION")
  vault_version_valida "$v" || fallo "$src/VERSION: '$v' mal formado (X.Y.Z-N: p. ej. 2.2.1-1). ERROR DE FABRICANTE: avisar a aRGus"
  log "versión $v (de $src/VERSION)"
  log "origen del .deb: $origen; caché $cache"
  [ -z "$nota" ] || log "$nota"
  [ -r "$lib" ] || fallo "no leo $lib"
  # shellcheck source=../vigilancia/lib_apt_oficial.sh
  . "$lib"
  actual=$(dpkg-query -W -f='${Version}' vault 2>/dev/null || true)
  [ "$actual" != "$v" ] || hecho=1
  # El defender consigue el .deb siempre (la caché sirve a control-1); control-1, solo si hay que instalar.
  AO_DEB_TMP=""
  if [ "$origen" = descarga ] || [ "$hecho" = 0 ]; then
    ao_deb_obtener "$origen" vault "$v" "$src/SHA256" "$cache" vault_preparar_repo \
      || { vault_borrar_tmp; fallo "sin .deb de vault $v comprobado con $src/SHA256 (origen $origen)"; }
  fi
  if [ -e "$viejo" ]; then
    if vault_anillo_huerfano "$viejo" /etc/apt/sources.list /etc/apt/sources.list.d/*; then
      rm -f "$viejo" && log "borrado $viejo (el anillo de antes de [TERCEROS-VAULT-D333]; ya no lo nombra apt)"
    else
      log "AVISO: $viejo sigue nombrado en la configuración de apt; no se borra"
    fi
  fi
  if [ "$hecho" = 1 ]; then
    vault_borrar_tmp
    apt-mark hold vault >/dev/null || fallo "apt-mark hold vault"
    log "vault $v ya instalado"
  else
    log "instalando vault $v (instalado antes: ${actual:-ninguno})"
    ao_instalar_deb_fijado vault "$v" "$AO_DEB" || { vault_borrar_tmp; fallo "instalación de vault $v desde $AO_DEB"; }
    vault_borrar_tmp
  fi
  linea=$(vault version 2>&1 | head -1)
  vault_binario_cuadra "$v" "$linea" || fallo "el binario dice '$linea', se espera la versión ${v%-*}"
  log "✅ $linea (paquete $v de provisioning/vault/VERSION, sha256 de provisioning/vault/SHA256, fijado con apt-mark hold)"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; fi
