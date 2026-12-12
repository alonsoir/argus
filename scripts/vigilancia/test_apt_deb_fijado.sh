#!/usr/bin/env bash
# scripts/vigilancia/test_apt_deb_fijado.sh — [CACHE-DESCARGAS-D341] tests de ao_sha256_esperado, ao_deb_comprobado,
# ao_deb_obtener (descarga, cache, directo) y ao_instalar_deb_fijado (lib_apt_oficial.sh), y de quién los usa (Mac, sin
# VMs ni red; bash 3.2). apt-get, apt-cache, apt-mark, dpkg-deb y dpkg-query son de juguete, en un PATH propio; el .deb
# de juguete es texto ("Package:", "Version:" y una carga) y su sha256 es real. Cada caso de rechazo se vuelve a correr
# contra funciones que lo aceptan todo, y tiene que fallar ahí.
set -u
LC_ALL=C; export LC_ALL
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$aqui/../..
tmp=$(mktemp -d); trap 'rm -rf "$tmp" "${AO_DEB_TMP:-}"' EXIT  # [D354] y el temporal del modo directo
mkdir -p "$tmp/bin"
export AO_TEST_DIR="$tmp/estado"
export AO_APT_ARCHIVOS="$tmp/archivos"  # [CACHE-DESCARGAS-D342] la caché de apt de juguete

# apt-get download PAQ=VER escribe <PAQ>_<VER>_amd64.deb en el directorio actual con el contenido de AO_TEST_CARGA;
# apt-get install ... RUTA lo "instala": deja en el estado la versión que diga AO_TEST_INSTALA (o la del .deb).
cat > "$tmp/bin/apt-get" <<'APTGET'
#!/usr/bin/env bash
d=$AO_TEST_DIR
echo "$*" >> "$d/args"
case "$1" in
  download)
    p=${2%%=*}; v=${2#*=}
    echo x >> "$d/descargas"
    printf 'Package: %s\nVersion: %s\n%s\n' "$p" "$v" "${AO_TEST_CARGA:-carga-buena}" > "${p}_${v}_amd64.deb"
    exit 0 ;;
  install)
    eval "deb=\${$#}"
    ls "$AO_APT_ARCHIVOS" > "$d/archivos_al_instalar" 2>/dev/null
    [ "${AO_TEST_INSTALL_RC:-0}" = 0 ] || exit 100
    echo "${AO_TEST_INSTALA:-$(sed -n 's/^Version: //p' "$deb")}" > "$d/instalado"
    exit 0 ;;
esac
exit 0
APTGET
cat > "$tmp/bin/apt-cache" <<'APTCACHE'
#!/usr/bin/env bash
[ "$1" = madison ] && [ "$2" = falco ] || exit 0
printf '     falco |     0.45.2 | https://download.falco.org/packages/deb stable/main amd64 Packages\n'
printf '     falco |     0.43.1 | https://download.falco.org/packages/deb stable/main amd64 Packages\n'
APTCACHE
cat > "$tmp/bin/apt-mark" <<'APTMARK'
#!/usr/bin/env bash
echo "$*" >> "$AO_TEST_DIR/marcas"
APTMARK
cat > "$tmp/bin/dpkg-deb" <<'DPKGDEB'
#!/usr/bin/env bash
[ "$1" = -f ] || exit 2
if [ "$3" = Architecture ] && ! grep -q '^Architecture: ' "$2"; then echo amd64; exit 0; fi
sed -n "s/^$3: //p" "$2"
DPKGDEB
cat > "$tmp/bin/dpkg-query" <<'DPKGQUERY'
#!/usr/bin/env bash
cat "$AO_TEST_DIR/instalado" 2>/dev/null
DPKGQUERY
if ! command -v sha256sum > /dev/null; then
  printf '#!/usr/bin/env bash\nexec shasum -a 256 "$@"\n' > "$tmp/bin/sha256sum"
fi
chmod +x "$tmp/bin/"*
PATH="$tmp/bin:$PATH"; export PATH
. "$aqui/lib_apt_oficial.sh"

# El sha256 del .deb de juguete "bueno", calculado aquí; y un SHA256 de prueba con él.
mkdir -p "$tmp/x"; (cd "$tmp/x" && apt-get download falco=0.43.1 > /dev/null 2>&1)
BUENO=$(sha256sum "$tmp/x/falco_0.43.1_amd64.deb" | awk '{print $1}')
rm -rf "$tmp/x"
FSHA="$tmp/SHA256"
printf '# comentario\n%s  falco_0.43.1_amd64.deb\n%s  zeek_9.0.1-0_amd64.deb\n' "$BUENO" "$BUENO" > "$FSHA"

casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

limpio() { rm -rf "$AO_TEST_DIR" "$tmp/cache" "$AO_APT_ARCHIVOS"; mkdir -p "$AO_TEST_DIR" "$tmp/cache" "$AO_APT_ARCHIVOS"
  [ -z "${AO_DEB_TMP:-}" ] || rm -rf "$AO_DEB_TMP"; AO_DEB=""; AO_DEB_TMP=""; }
cuenta() { if [ -f "$AO_TEST_DIR/$1" ]; then grep -c . "$AO_TEST_DIR/$1"; else echo 0; fi; }
preparar_ok() { echo x >> "$AO_TEST_DIR/preparar"; }
preparar_falla() { echo x >> "$AO_TEST_DIR/preparar"; return 1; }
en_cache() { printf 'Package: falco\nVersion: 0.43.1\n%s\n' "$1" > "$tmp/cache/falco_0.43.1_amd64.deb"; }
obtener() { ao_deb_obtener "$1" falco "${2:-0.43.1}" "$FSHA" "$tmp/cache" "${3:-preparar_ok}" > "$tmp/salida" 2>&1; }
sha_de() { printf '%b' "$1" > "$tmp/sha_caso"; ao_sha256_esperado "$tmp/sha_caso" falco_0.43.1_amd64.deb; }

# Los casos que acaban bien comprueban también lo que pasó (descargas, repositorio, dónde queda el .deb).
sha_del_repo() {
  local v; v=$(tr -d '[:space:]' < "$raiz/provisioning/falco/VERSION")
  [ "$(ao_sha256_esperado "$raiz/provisioning/falco/SHA256" "falco_${v}_amd64.deb")" = \
    7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb ]
}
descarga_vacia() { limpio; obtener descarga && [ "$(cuenta descargas)" = 1 ] && [ "$(cuenta preparar)" = 1 ] \
  && [ "$AO_DEB" = "$tmp/cache/falco_0.43.1_amd64.deb" ] && [ "$(sha256sum "$AO_DEB" | awk '{print $1}')" = "$BUENO" ]; }
descarga_ya_esta() { limpio; en_cache carga-buena; obtener descarga && [ "$(cuenta descargas)" = 0 ] \
  && [ "$(cuenta preparar)" = 0 ] && [ "$AO_DEB" = "$tmp/cache/falco_0.43.1_amd64.deb" ]; }
descarga_mala_en_cache() { limpio; en_cache carga-mala; obtener descarga && [ "$(cuenta descargas)" = 1 ] \
  && [ "$(sha256sum "$AO_DEB" | awk '{print $1}')" = "$BUENO" ]; }
descarga_otra_version() { limpio; echo v > "$tmp/cache/falco_0.42.0_amd64.deb"; echo z > "$tmp/cache/zeek_9.0.1-0_amd64.deb"
  obtener descarga && [ ! -e "$tmp/cache/falco_0.42.0_amd64.deb" ] && [ -e "$tmp/cache/zeek_9.0.1-0_amd64.deb" ]; }
cache_buena() { limpio; en_cache carga-buena; obtener cache && [ "$(cuenta descargas)" = 0 ] && [ "$(cuenta preparar)" = 0 ] \
  && [ "$AO_DEB" = "$tmp/cache/falco_0.43.1_amd64.deb" ]; }
directo_bien() { limpio; obtener directo && [ "$(cuenta descargas)" = 1 ] && [ -n "$AO_DEB_TMP" ] \
  && [ "$AO_DEB" = "$AO_DEB_TMP/falco_0.43.1_amd64.deb" ] && [ -z "$(ls -A "$tmp/cache")" ]; }
cache_vacia_ni_baja() { limpio; obtener cache; [ "$(cuenta descargas)" = 0 ] && [ "$(cuenta preparar)" = 0 ] \
  && grep -q 'lo baja el defender' "$tmp/salida"; }
descarga_mala_la_borra() { limpio; AO_TEST_CARGA=carga-mala obtener descarga; [ ! -e "$tmp/cache/falco_0.43.1_amd64.deb" ] \
  && grep -q 'el repo exige' "$tmp/salida"; }
instalar_bien() { limpio; en_cache carga-buena
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb" > "$tmp/salida" 2>&1 \
    && grep -q -- "install -y --allow-downgrades $tmp/cache/falco_0.43.1_amd64.deb" "$AO_TEST_DIR/args" \
    && ! grep -q 'falco=' "$AO_TEST_DIR/args" && grep -qx 'hold falco' "$AO_TEST_DIR/marcas"; }
# [CACHE-DESCARGAS-D342] la copia en la caché de apt: está al instalar, con los mismos bytes, y no queda después.
instalar_deja_copia() { limpio; en_cache carga-buena
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb" > "$tmp/salida" 2>&1 \
    && grep -qx 'falco_0.43.1_amd64.deb' "$AO_TEST_DIR/archivos_al_instalar" && [ -z "$(ls -A "$AO_APT_ARCHIVOS")" ] \
    && grep -q "copia en $AO_APT_ARCHIVOS" "$tmp/salida"; }
instalar_epoch() { limpio; printf 'Package: falco\nVersion: 1:0.43.1\ncarga-buena\n' > "$tmp/cache/f.deb"
  AO_TEST_INSTALA=1:0.43.1 ao_instalar_deb_fijado falco 1:0.43.1 "$tmp/cache/f.deb" > "$tmp/salida" 2>&1 \
    && grep -qx 'falco_1%3a0.43.1_amd64.deb' "$AO_TEST_DIR/archivos_al_instalar"; }
instalar_falla_borra_copia() { limpio; en_cache carga-buena
  AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb" > /dev/null 2>&1
  [ -z "$(ls -A "$AO_APT_ARCHIVOS")" ]; }

# Rechazos: solo el código de salida (lo que pasó se comprueba arriba).
r_cache_vacia() { limpio; obtener cache; }
r_cache_mala() { limpio; en_cache carga-mala; obtener cache; }
r_descarga_mala() { limpio; AO_TEST_CARGA=carga-mala obtener descarga; }
r_directo_malo() { limpio; AO_TEST_CARGA=carga-mala obtener directo; }
# [D354] DEBT-TEST-APT-DEB-FIJADO-TMP-001: el temporal del modo directo existe tras obtener y limpio() lo borra,
# esté donde esté (el mktemp -d de macOS no respeta TMPDIR).
directo_sin_restos() { local t; limpio; obtener directo || return 1; t=$AO_DEB_TMP
  [ -n "$t" ] && [ -d "$t" ] || return 1; limpio; [ ! -e "$t" ]; }
r_preparar_falla() { limpio; obtener descarga 0.43.1 preparar_falla; }
r_no_visible() { limpio; printf '%s  falco_0.44.0_amd64.deb\n' "$BUENO" >> "$FSHA"; obtener descarga 0.44.0; }
r_origen() { limpio; obtener bajar; }
r_instalar_otra_version() { limpio; printf 'Package: falco\nVersion: 0.42.0\ncarga-buena\n' > "$tmp/cache/f.deb"
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/f.deb"; }
r_instalar_relativa() { limpio; en_cache carga-buena; (cd "$tmp" && ao_instalar_deb_fijado falco 0.43.1 cache/falco_0.43.1_amd64.deb); }
r_instalar_queda_otra() { limpio; en_cache carga-buena; AO_TEST_INSTALA=0.45.2 ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb"; }
r_instalar_apt_falla() { limpio; en_cache carga-buena; AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb"; }
r_instalar_sin_archivos() { limpio; en_cache carga-buena; rm -rf "$AO_APT_ARCHIVOS"
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb"; }
instalar_sin_archivos_no_llama() { limpio; en_cache carga-buena; rm -rf "$AO_APT_ARCHIVOS"
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/falco_0.43.1_amd64.deb" > /dev/null 2>&1; ! grep -q '^install' "$AO_TEST_DIR/args" 2>/dev/null; }
r_instalar_arquitectura() { limpio; printf 'Package: falco\nVersion: 0.43.1\nArchitecture: x86 64\ncarga-buena\n' > "$tmp/cache/f.deb"
  ao_instalar_deb_fijado falco 0.43.1 "$tmp/cache/f.deb"; }

# [CACHE-DESCARGAS-D342] el del agente de Wazuh.
sha_del_repo_wazuh() {
  local v; v=$(tr -d '[:space:]' < "$raiz/provisioning/wazuh/VERSION")
  [ "$(ao_sha256_esperado "$raiz/provisioning/wazuh/SHA256" "wazuh-agent_${v}_amd64.deb")" = \
    873cfec3720a7d7a344afc2c646cf5895a04caa3e4dd7b5124987264f711db94 ]
}

H=7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb
los_casos() {
  acepta "provisioning/falco/SHA256: falco de VERSION, 7b89e294…" sha_del_repo
  acepta "provisioning/wazuh/SHA256: wazuh-agent de VERSION, 873cfec3…" sha_del_repo_wazuh
  acepta "SHA256 con comentarios y otros ficheros" sha_de "# x\n$H  falco_0.43.1_amd64.deb\n$H  otro.deb\n"
  rechaza "SHA256 sin línea para el .deb" sha_de "$H  falco_0.43.0_amd64.deb\n"
  rechaza "SHA256 con dos líneas para el .deb" sha_de "$H  falco_0.43.1_amd64.deb\n$H  falco_0.43.1_amd64.deb\n"
  rechaza "SHA256 en mayúsculas" sha_de "$(echo "$H" | tr a-f A-F)  falco_0.43.1_amd64.deb\n"
  rechaza "SHA256 de 63 hexadecimales" sha_de "${H%?}  falco_0.43.1_amd64.deb\n"
  rechaza "SHA256 ausente" ao_sha256_esperado "$tmp/no-existe" falco_0.43.1_amd64.deb
  acepta "descarga, caché vacía: baja una vez, a la caché, con el hash del repo" descarga_vacia
  acepta "descarga, ya en la caché con su hash: no baja ni pone el repositorio" descarga_ya_esta
  acepta "descarga, en la caché con otro hash: lo borra y lo baja" descarga_mala_en_cache
  acepta "descarga borra el .deb de otra versión y deja los de otros paquetes" descarga_otra_version
  acepta "cache con el .deb bueno: no baja ni pone el repositorio" cache_buena
  acepta "directo: baja a un temporal y no toca la caché" directo_bien
  rechaza "cache, caché vacía: falla" r_cache_vacia
  acepta "cache, caché vacía: ni baja ni pone el repositorio, y dice quién lo baja" cache_vacia_ni_baja
  rechaza "cache con otro hash: falla" r_cache_mala
  rechaza "descarga, el mantenedor da otros bytes: falla" r_descarga_mala
  acepta "descarga con otros bytes: los borra de la caché y lo dice" descarga_mala_la_borra
  rechaza "directo, otros bytes: falla" r_directo_malo
  acepta "directo: limpio() borra su temporal (no queda nada fuera del test)" directo_sin_restos
  rechaza "descarga sin repositorio (PREPARAR falla): falla" r_preparar_falla
  rechaza "versión que no está en los índices: falla" r_no_visible
  rechaza "origen desconocido: falla" r_origen
  acepta "instalar: desde la ruta del .deb (no paquete=versión) y con hold" instalar_bien
  rechaza "instalar un .deb de otra versión: falla" r_instalar_otra_version
  rechaza "instalar con ruta relativa: falla" r_instalar_relativa
  rechaza "instalar y queda otra versión: falla" r_instalar_queda_otra
  rechaza "instalar con apt-get install fallando: falla" r_instalar_apt_falla
  acepta "instalar: copia del .deb en la caché de apt durante el install, borrada después" instalar_deja_copia
  acepta "instalar: el nombre de la copia lleva el epoch como %3a" instalar_epoch
  acepta "instalar con apt-get install fallando: no deja la copia" instalar_falla_borra_copia
  rechaza "instalar sin poder dejar la copia en la caché de apt: falla" r_instalar_sin_archivos
  acepta "instalar sin poder dejar la copia: ni llama a apt-get install" instalar_sin_archivos_no_llama
  rechaza "instalar un .deb con la arquitectura mal formada: falla" r_instalar_arquitectura
}

# Quién lo usa: falco_instalar.sh, wazuh_agente_instalar.sh ([CACHE-DESCARGAS-D342]) y vault_instalar.sh ([CACHE-DESCARGAS-D343]) instalan desde el .deb comprobado, el
# Vagrantfile les da su origen y nadie usa ya dist/vendor/CHECKSUMS.
estaticos() {
  local c v
  c=$(grep -c '^[[:space:]]*ao_deb_obtener "\$ORIGEN" falco "\$V" "\$SRC/SHA256"' "$raiz/scripts/vigilancia/falco_instalar.sh")
  acepta "falco_instalar.sh consigue el .deb con ao_deb_obtener y provisioning/falco/SHA256" test "$c" = 1
  c=$(grep -c 'ao_instalar_deb_fijado falco' "$raiz/scripts/vigilancia/falco_instalar.sh")
  acepta "falco_instalar.sh instala con ao_instalar_deb_fijado" test "$c" = 1
  c=$(grep -c 'instalar_fijado falco' "$raiz/scripts/vigilancia/falco_instalar.sh")
  acepta "falco_instalar.sh ya no instala con instalar_fijado (del repositorio)" test "$c" = 0
  c=$(grep -c 'name: "falco", run: "always", args: \["descarga", ARGUS_LAB_CACHE_NOTA\]' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: el defender descarga" test "$c" = 1
  # [CACHE-DESCARGAS-D342] el origen de las VMs que no descargan, en un único lugar (ARGUS_LAB_CACHE_ORIGEN)
  c=$(grep -c '^ARGUS_LAB_CACHE_ORIGEN = ARGUS_LAB_CACHE_DESCARGAS ? "cache" : "directo"$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: ARGUS_LAB_CACHE_ORIGEN, cache o directo según argus_lab_cache_descargas" test "$c" = 1
  c=$(grep -c 'ARGUS_LAB_CACHE_DESCARGAS ?' "$raiz/Vagrantfile")
  acepta "el Vagrantfile elige cache o directo en un solo sitio" test "$c" = 1
  c=$(grep -c '^      args: \[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA\],$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: falco en los nodos, con ARGUS_LAB_CACHE_ORIGEN" test "$c" = 1
  c=$(grep -c "falco_instalar.sh \"\\\$@\"'" "$raiz/Vagrantfile")
  acepta "el Vagrantfile pasa los argumentos a falco_instalar.sh en los dos aprovisionadores" test "$c" = 2
  for f in Vagrantfile Makefile .gitignore; do
    c=$(grep -c 'CHECKSUMS' "$raiz/$f")
    acepta "$f sin dist/vendor/CHECKSUMS" test "$c" = 0
  done
  # [CACHE-DESCARGAS-D342] el agente de Wazuh: del .deb comprobado con provisioning/wazuh/SHA256; el defender descarga, las demás VMs
  # (client, suricata, zeek y los nodos de control), ARGUS_LAB_CACHE_ORIGEN.
  w=$raiz/scripts/vigilancia/wazuh_agente_instalar.sh
  c=$(grep -c '^  ao_deb_obtener "\$ORIGEN" wazuh-agent "\$V" "\$SRC/SHA256" "\$CACHE" preparar_repo' "$w")
  acepta "wazuh_agente_instalar.sh consigue el .deb con ao_deb_obtener y provisioning/wazuh/SHA256" test "$c" = 1
  c=$(grep -c '^  ao_instalar_deb_fijado wazuh-agent "\$V" "\$AO_DEB"' "$w")
  acepta "wazuh_agente_instalar.sh instala con ao_instalar_deb_fijado" test "$c" = 1
  c=$(grep -c '[^_]instalar_fijado wazuh-agent' "$w")
  acepta "wazuh_agente_instalar.sh ya no instala con instalar_fijado (del repositorio)" test "$c" = 0
  c=$(grep -c '^[[:space:]]*repo_oficial ' "$w"); d=$(grep -c '^  repo_oficial wazuh ' "$w")
  acepta "wazuh_agente_instalar.sh pone el repositorio solo dentro de preparar_repo" test "$c" = 1 -a "$d" = 1
  c=$(awk '/ao_deb_obtener "\$ORIGEN" wazuh-agent/ {print NR; exit}' "$w"); d=$(awk '/^  exit 0$/ {print NR; exit}' "$w")
  acepta "wazuh_agente_instalar.sh: el defender consigue el .deb antes del «nada que hacer»" test "${c:-0}" -gt 0 -a "${d:-0}" -gt "${c:-0}"
  c=$(grep -c '^      args: \["descarga", ARGUS_LAB_CACHE_NOTA\], inline: WAZUH_AGENT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: el defender descarga el agente de Wazuh" test "$c" = 1
  c=$(grep -c '^      args: \[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA\], inline: WAZUH_AGENT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: client, suricata, zeek y los nodos, con ARGUS_LAB_CACHE_ORIGEN" test "$c" = 4
  c=$(grep -c 'inline: WAZUH_AGENT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: los 5 aprovisionadores wazuh-agent, todos con su origen" test "$c" = 5
  c=$(grep -c "^WAZUH_AGENT_INSTALL = 'bash /vagrant/scripts/vigilancia/wazuh_agente_instalar.sh \"\$@\"'$" "$raiz/Vagrantfile")
  acepta "el Vagrantfile pasa los argumentos a wazuh_agente_instalar.sh" test "$c" = 1
  v=$(tr -d '[:space:]' < "$raiz/provisioning/wazuh/VERSION")
  c=$(grep -c "  wazuh-agent_${v}_amd64.deb\$" "$raiz/provisioning/wazuh/SHA256")
  acepta "provisioning/wazuh/SHA256 tiene la línea de la versión de VERSION" test "$c" = 1
  c=$(grep -c "provisioning/falco/SHA256 | awk" "$raiz/Makefile")
  acepta "vendor-download compara con provisioning/falco/SHA256" test "$c" = 1
  c=$(grep -A3 'EMECAS_PASO) vagrant-destroy --' "$raiz/Makefile" | grep -c 'EMECAS_PASO) cache-descargas-vaciar --')
  acepta "el EMECAS vacía la caché justo tras vagrant-destroy" test "$c" = 1
  v=$(tr -d '[:space:]' < "$raiz/provisioning/falco/VERSION")
  c=$(grep -c "  falco_${v}_amd64.deb\$" "$raiz/provisioning/falco/SHA256")
  acepta "provisioning/falco/SHA256 tiene la línea de la versión de VERSION" test "$c" = 1
  # [CACHE-DESCARGAS-D343] Vault: del .deb comprobado con provisioning/vault/SHA256; el defender descarga, control-1,
  # ARGUS_LAB_CACHE_ORIGEN.
  w=$raiz/scripts/terceros/vault_instalar.sh
  c=$(grep -c '^    ao_deb_obtener "\$origen" vault "\$v" "\$src/SHA256" "\$cache" vault_preparar_repo' "$w")
  acepta "vault_instalar.sh consigue el .deb con ao_deb_obtener y provisioning/vault/SHA256" test "$c" = 1
  c=$(grep -c '^    ao_instalar_deb_fijado vault "\$v" "\$AO_DEB"' "$w")
  acepta "vault_instalar.sh instala con ao_instalar_deb_fijado" test "$c" = 1
  c=$(grep -c '[^_]instalar_fijado vault' "$w")
  acepta "vault_instalar.sh ya no instala con instalar_fijado (del repositorio)" test "$c" = 0
  c=$(grep -c '^[[:space:]]*repo_oficial ' "$w")
  d=$(awk '/^vault_preparar_repo\(\) \{$/ {f = NR} /^  repo_oficial hashicorp / {r = NR} END {print (f && r == f + 1) ? 1 : 0}' "$w")
  acepta "vault_instalar.sh pone el repositorio solo dentro de vault_preparar_repo" test "$c" = 1 -a "$d" = 1
  c=$(grep -c '^[[:space:]]*actualizar_indices ' "$w"); d=$(grep -c '^  actualizar_indices || ' "$w")
  acepta "vault_instalar.sh actualiza los índices solo dentro de vault_preparar_repo" test "$c" = 1 -a "$d" = 1
  c=$(awk '/ao_deb_obtener "\$origen" vault/ {print NR; exit}' "$w"); d=$(awk '/log "vault \$v ya instalado"/ {print NR; exit}' "$w")
  acepta "vault_instalar.sh: el defender consigue el .deb antes del «ya instalado»" test "${c:-0}" -gt 0 -a "${d:-0}" -gt "${c:-0}"
  c=$(grep -c '^    defender.vm.provision "shell", name: "vault-install", args: \["descarga", ARGUS_LAB_CACHE_NOTA\], inline: VAULT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: el defender descarga Vault" test "$c" = 1
  c=$(grep -c '^    etcd.vm.provision "shell", name: "vault-install", args: \[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA\], inline: VAULT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: control-1, Vault con ARGUS_LAB_CACHE_ORIGEN" test "$c" = 1
  c=$(grep -c 'inline: VAULT_INSTALL$' "$raiz/Vagrantfile"); d=$(grep -c 'args: \[.*\], inline: VAULT_INSTALL$' "$raiz/Vagrantfile")
  acepta "el Vagrantfile: los 2 aprovisionadores vault-install, los dos con su origen" test "$c" = 2 -a "$d" = 2
  c=$(grep -c '^  bash /vagrant/scripts/terceros/vault_instalar.sh "\$@" || ' "$raiz/Vagrantfile")
  acepta "el Vagrantfile pasa los argumentos a vault_instalar.sh" test "$c" = 1
  v=$(tr -d '[:space:]' < "$raiz/provisioning/vault/VERSION")
  c=$(grep -c "  vault_${v}_amd64.deb\$" "$raiz/provisioning/vault/SHA256")
  acepta "provisioning/vault/SHA256 tiene la línea de la versión de VERSION" test "$c" = 1
}

los_casos
estaticos
echo "$((casos - fallos))/$casos casos"
total=$fallos
esperados=$rechazos

# Contra funciones que lo aceptan todo: los rechazos tienen que dejar de serlo.
ao_sha256_esperado() { echo "$H"; }
ao_deb_comprobado() { return 0; }
ao_deb_obtener() { AO_DEB=$5/x.deb; return 0; }
ao_instalar_deb_fijado() { return 0; }
casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-apt-deb-fijado" || { echo "❌ test-apt-deb-fijado: $total fallos"; exit 1; }
