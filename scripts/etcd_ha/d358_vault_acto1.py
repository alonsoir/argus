#!/usr/bin/env python3
"""d358_vault_acto1.py - [VAULT-ACTOS-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001, Acto I (test-e2e-vault).

El etcd-server enterprise carga la libcrypto_provider con Vault (en su propio directorio, sin instalarla) y el paso falla
si no usa VaultProvider o si su huella no cambia con la semilla de Vault. Con su test, en el EMECAS.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_vault_acto1.py
Comprueba el sha256 de partida de cada fichero de la parte, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'Makefile', "antes": '852f642a64ec1c43bed303c0fe08b7f314226bee6f8f93c7d4f6682e156944ea', "despues": '97660f9a6ecb9d96afa7b3f2e55fc9cb6778224527728fb4567098da42601c8c',
         "trozos": [
             (1390, [
             ], [
                 '\t@$(EMECAS_PASO) test-vault-acto1 -- $(MAKE) test-vault-acto1',
             ]),
             (1969, [
             ], [
                 '# [VAULT-ACTOS-D358] scripts/testing/vault_acto1.sh con vault, cmake, make, ldd y etcd-server falsos (sin Vault ni red), en',
                 '# el defender: cae si se carga la biblioteca normal, si no hay VaultProvider o si la huella no cambia con la semilla de Vault.',
                 '.PHONY: test-vault-acto1',
                 'test-vault-acto1:',
                 '\t@vagrant ssh defender -c "bash /vagrant/scripts/testing/test_vault_acto1.sh"',
                 '',
             ]),
             (1983, [
                 '\t@echo "\u2500\u2500 Step 2: Compilando common/ con ARGUS_VAULT_ENABLED=ON \u2500\u2500"',
                 '\t@vagrant ssh -c "cd /vagrant/common/build && cmake .. -DARGUS_VAULT_ENABLED=ON > /dev/null 2>&1 && make -j$$(nproc) > /dev/null 2>&1 && echo \'\u2705 common/ enterprise build OK\'"',
             ], [
                 '\t@echo "\u2500\u2500 Step 2: libcrypto_provider con ARGUS_VAULT_ENABLED=ON, en su propio directorio \u2500\u2500"',
                 '\t@# [VAULT-ACTOS-D358] fuera del repo y sin instalar: antes reconfiguraba common/build y el binario cargaba la de /usr/local/lib',
                 '\t@vagrant ssh defender -c "bash /vagrant/scripts/testing/vault_acto1.sh compila"',
             ]),
             (1989, [
                 "\t@vagrant ssh -c 'mkdir -p /vagrant/etcd-server/build-vault-$(PROFILE) && cd /vagrant/etcd-server/build-vault-$(PROFILE) && cmake $(CMAKE_FLAGS) .. -DARGUS_VAULT_ENABLED=ON > /dev/null 2>&1 && make etcd-server -j$$(nproc) 2>&1 | tail -3'",
             ], [
                 "\t@vagrant ssh -c 'set -o pipefail; mkdir -p /vagrant/etcd-server/build-vault-$(PROFILE) && cd /vagrant/etcd-server/build-vault-$(PROFILE) && cmake $(CMAKE_FLAGS) .. -DARGUS_VAULT_ENABLED=ON > /dev/null 2>&1 && make etcd-server -j$$(nproc) 2>&1 | tail -3'",
             ]),
             (1992, [
                 '\t@vagrant ssh -c "sudo timeout -k 2 8 env LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG) 2>&1 | tee /tmp/etcd_vault_smoke.log | grep -E \'VaultProvider|ICryptoProvider|epoch|fatal\' ; grep -q \'ICryptoProvider OK\' /tmp/etcd_vault_smoke.log && echo \'\u2705 Acto I: VaultProvider OK\' || (echo \'\u274c Acto I FAILED\' && exit 1)"',
                 '\t@vagrant ssh -c "sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG))"',
             ], [
                 '\t@# [VAULT-ACTOS-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001: cuatro arranques y sus huellas (local, Vault, otra semilla, la primera)',
                 '\t@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/vault_acto1.sh mide env /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG); rc=\\$$?; sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG)); exit \\$$rc"',
             ]),
         ]},
        {"f": 'scripts/testing/test_vault_acto1.sh', "antes": None, "despues": 'bb9a427639d83a1dba98ad1a28a94caf88b6c277ebea6505d340f6a61f108c04',
         "texto": [
             '#!/usr/bin/env bash',
             '# scripts/testing/test_vault_acto1.sh \u2014 [VAULT-ACTOS-D358] test de vault_acto1.sh con vault, cmake, make, ldd y etcd-server',
             '# falsos (sin red ni Vault, en un temporal): pasa con Vault de verdad y cae en cada forma de no usarlo.',
             '# Uso: bash test_vault_acto1.sh [SCRIPT]   (por defecto, el vault_acto1.sh de esta carpeta)',
             'set -u',
             'export LC_ALL=C',
             'S=${1:-$(dirname "$0")/vault_acto1.sh}',
             '[ -f "$S" ] || { echo "no existe $S"; exit 2; }',
             'T=$(mktemp -d) || exit 2',
             'trap \'rm -rf "$T"\' EXIT',
             'mkdir -p "$T/bin" "$T/raiz/common" "$T/local" "$T/v/common"',
             'echo community > "$T/local/proveedor"; echo \'{}\' > "$T/s.json"; echo inicial > "$T/semilla"',
             '# vault: guarda la semilla; con MODO=vault_ko no deja escribir',
             'cat > "$T/bin/vault" <<\'F\'',
             '#!/usr/bin/env bash',
             '[ "${MODO:-}" = vault_ko ] && exit 2',
             'echo "${3#value=}" > "$T/semilla"',
             'F',
             'cat > "$T/bin/ldd" <<\'F\'',
             '#!/usr/bin/env bash',
             'd=${LD_LIBRARY_PATH%%:*}; [ "${MODO:-}" = carga_local ] && d=$T/local',
             'echo "\tlibcrypto_provider.so.1 => $d/libcrypto_provider.so.1 (0x00007f0000000000)"',
             'F',
             'cat > "$T/bin/cmake" <<\'F\'',
             '#!/usr/bin/env bash',
             'echo "$*" > "$T/cmake.args"; [ "${MODO:-}" != cmake_roto ]',
             'F',
             'cat > "$T/bin/make" <<\'F\'',
             '#!/usr/bin/env bash',
             '[ "${MODO:-}" = make_roto ] && exit 2',
             '[ "${MODO:-}" = sin_biblioteca ] || touch "$2/libcrypto_provider.so.1"',
             'F',
             '# etcd-server: el proveedor lo decide la biblioteca (el primer directorio de LD_LIBRARY_PATH), como el de verdad',
             'cat > "$T/etcd-server" <<\'F\'',
             '#!/usr/bin/env bash',
             'd=${LD_LIBRARY_PATH%%:*}; local_=$(printf local | cksum | awk \'{ printf "%016x", $1 }\')',
             'if [ "$d" = "$T/local" ] && [ "${MODO:-}" != vault_instalada ]; then h=$local_',
             'else',
             '  [ "${MODO:-}" = community ] && d=""',
             '  [ -n "$d" ] && echo "[VaultProvider] Arrancando modo enterprise"',
             '  h=$(cksum < "$T/semilla" | awk \'{ printf "%016x", $1 }\')',
             '  case "${MODO:-}" in community|huella_local) h=$local_ ;; no_lee_vault) h=$(printf fija | cksum | awk \'{ printf "%016x", $1 }\') ;;',
             '    al_azar) h=$(od -An -N8 -tx1 /dev/urandom | tr -d \' \\n\') ;; muere) echo "Excepci\xf3n fatal"; exit 1 ;; esac',
             'fi',
             '[ "${MODO:-}" = sin_huella ] || echo "\u2705 ICryptoProvider OK \u2014 fingerprint: $h..."',
             'exec sleep 30',
             'F',
             'chmod +x "$T"/bin/* "$T/etcd-server"',
             'export T PATH="$T/bin:$PATH" ARGUS_RAIZ=$T/raiz ARGUS_VAULT_DIR=$T/v ARGUS_LIB_LOCAL=$T/local ARGUS_VAULT_CACHE=$T/cache ARGUS_ESPERA_S=2',
             'total=0; bien=0',
             '# caso NOMBRE ORDEN RC TEXTO',
             'caso() {',
             '  local out rc',
             '  total=$((total + 1))',
             '  if [ "$2" = compila ]; then out=$(MODO=$1 bash "$S" compila 2>&1); rc=$?',
             '  else out=$(MODO=$1 bash "$S" mide env "$T/etcd-server" -c "$T/s.json" 2>&1); rc=$?; fi',
             '  if [ "$rc" -eq "$3" ] && printf \'%s\\n\' "$out" | grep -q -F -- "$4"; then bien=$((bien + 1)); echo "PASA  $1 ($2, rc=$rc)"',
             '  else echo "FALLA $1 ($2): rc=$rc (esperado $3), se buscaba: $4"; printf \'%s\\n\' "$out" | sed \'s/^/      /\'; fi',
             '}',
             'caso bueno compila 0 "sin instalar"',
             'caso cmake_roto compila 1 "FALLA cmake"',
             'caso make_roto compila 1 "FALLA make"',
             'caso sin_biblioteca compila 1 "FALLA no est\xe1"',
             'mkdir -p "$T/cache"; touch "$T/cache/etcd-server_A.cache"',
             'caso bueno mide 0 "RESULTADO PASA"',
             'total=$((total + 1)); if [ ! -e "$T/cache" ]; then bien=$((bien + 1)); echo "PASA  cache_borrada"; else echo "FALLA cache_borrada: queda $T/cache"; fi',
             'total=$((total + 1)); if bash "$S" compila > /dev/null && grep -q -- \'-DARGUS_VAULT_ENABLED=ON\' "$T/cmake.args"; then bien=$((bien + 1)); echo "PASA  opcion_vault"; else echo "FALLA opcion_vault: cmake sin ARGUS_VAULT_ENABLED=ON"; fi',
             'caso carga_local mide 1 "FALLA I1"',
             'caso vault_instalada mide 1 "FALLA I2"',
             'caso community mide 1 "FALLA I3 el etcd-server no ha usado VaultProvider"',
             'caso huella_local mide 1 "FALLA I3 la huella con Vault es la de la semilla local"',
             'caso no_lee_vault mide 1 "FALLA I4"',
             'caso al_azar mide 1 "FALLA I5"',
             'caso vault_ko mide 1 "no se puede escribir la semilla"',
             'caso sin_huella mide 1 "sin \xabICryptoProvider OK\xbb"',
             'caso muere mide 1 "FALLA vault_a"',
             'echo "test_vault_acto1: $bien/$total casos"',
             '[ "$bien" -eq "$total" ]',
             '',
         ]},
        {"f": 'scripts/testing/vault_acto1.sh', "antes": None, "despues": 'f4b9f88cdfb9db0139053eb5e01f3ff15aa29e1ab9455fa54c61ce7ec910fbca',
         "texto": [
             '#!/usr/bin/env bash',
             '# scripts/testing/vault_acto1.sh \u2014 [VAULT-ACTOS-D358] Acto I de emecas++ (make test-e2e-vault), en el defender y con',
             '# sudo: que el etcd-server enterprise saca su identidad de Vault, y no de la semilla local (DEBT-VAULT-SMOKE-SIN-VAULT-001).',
             '# Uso: bash vault_acto1.sh compila            (sin sudo) libcrypto_provider con ARGUS_VAULT_ENABLED=ON',
             '#      sudo bash vault_acto1.sh mide env BINARIO -c JSON   cuatro arranques del etcd-server y sus huellas',
             '# (la orden entera en el Makefile: as\xed test-ruta-config sigue viendo ese arranque y su -c)',
             '# Medido DAY357: el etcd-server de build-vault cargaba la libcrypto_provider community de /usr/local/lib (la que elige',
             '# el proveedor es la biblioteca, no el binario), sal\xeda verde y su huella era la de la semilla local. Ahora la biblioteca',
             '# con Vault se compila en un directorio propio, fuera del repo y sin instalarla encima de la normal, y se carga con',
             '# LD_LIBRARY_PATH (antes, adem\xe1s, common/build del pipeline quedaba con ARGUS_VAULT_ENABLED=ON).',
             '# Se exige: I1 la biblioteca que carga es la de Vault; I2 sin ella, SeedFileProvider y huella L; I3 con ella,',
             '# [VaultProvider] y huella A distinta de L; I4 otra semilla en Vault, otra huella B; I5 la primera semilla, otra vez A.',
             '# ARGUS_RAIZ, ARGUS_VAULT_DIR, ARGUS_LIB_LOCAL, ARGUS_VAULT_CACHE y ARGUS_ESPERA_S solo se cambian en su test.',
             'set -uo pipefail',
             'export LC_ALL=C',
             'raiz=${ARGUS_RAIZ:-/vagrant}',
             'dir=${ARGUS_VAULT_DIR:-/tmp/argus-vault-smoke}',
             'lib_local=${ARGUS_LIB_LOCAL:-/usr/local/lib}',
             'cache=${ARGUS_VAULT_CACHE:-/run/argus/crypto-cache}   # cache_dir por defecto de VaultClientConfig',
             'espera=${ARGUS_ESPERA_S:-20}                          # segundos hasta \xabICryptoProvider OK\xbb (Vault: jitter <= 1 s)',
             'export VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token',
             'ruta_semilla=argus/dev/families/family_A/seed',
             'falla() { echo "[VAULT-ACTO-I] \u274c FALLA $*"; exit 1; }',
             'ok() { echo "[VAULT-ACTO-I] \u2705 $*"; }',
             '',
             'compila() {',
             '  rm -rf "$dir/common" && mkdir -p "$dir/common" || falla "no se puede preparar $dir/common"',
             '  cmake -S "$raiz/common" -B "$dir/common" -DCMAKE_BUILD_TYPE=Release -DARGUS_VAULT_ENABLED=ON -DBUILD_TESTS=OFF \\',
             '    > "$dir/cmake.log" 2>&1 || { tail -20 "$dir/cmake.log"; falla "cmake de common/ con Vault"; }',
             '  make -C "$dir/common" -j"$(nproc)" crypto_provider > "$dir/make.log" 2>&1 \\',
             '    || { tail -20 "$dir/make.log"; falla "make de common/ con Vault"; }',
             '  [ -e "$dir/common/libcrypto_provider.so.1" ] || falla "no est\xe1 $dir/common/libcrypto_provider.so.1"',
             '  ok "libcrypto_provider con Vault en $dir/common (sin instalar)"',
             '}',
             '',
             'pid=""',
             'para() {',
             '  [ -n "$pid" ] || return 0',
             '  kill -TERM "$pid" 2>/dev/null',
             '  for _ in 1 2 3 4 5 6 7 8 9 10; do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done',
             '  kill -KILL "$pid" 2>/dev/null',
             '  wait "$pid" 2>/dev/null',
             '  pid=""',
             '}',
             '',
             '# arranca NOMBRE LD_LIBRARY_PATH: deja el log en $dir/NOMBRE.log y la huella en HUELLA. Para en cuanto la tiene.',
             'HUELLA=""',
             'arranca() {',
             '  local log=$dir/$1.log i=0',
             '  HUELLA=""',
             '  LD_LIBRARY_PATH=$2 "$binario" -c "$json" > "$log" 2>&1 &',
             '  pid=$!',
             '  while [ "$i" -lt $((espera * 2)) ]; do',
             '    grep -a -q \'ICryptoProvider OK\' "$log" && break',
             '    kill -0 "$pid" 2>/dev/null || break',
             '    sleep 0.5; i=$((i + 1))',
             '  done',
             '  para',
             '  HUELLA=$(sed -n \'s/.*ICryptoProvider OK.*fingerprint: \\([0-9a-f]\\{16\\}\\).*/\\1/p\' "$log" | head -n 1)',
             '  [ -n "$HUELLA" ] || { tail -15 "$log"; falla "$1: sin \xabICryptoProvider OK\xbb y su huella en $espera s"; }',
             '}',
             '',
             'semilla() { vault write "$ruta_semilla" value="$1" > /dev/null || falla "no se puede escribir la semilla en Vault"; }',
             "nueva() { od -An -N32 -tx1 /dev/urandom | tr -d ' \\n'; }",
             '',
             'mide() {',
             '  local con_vault="$dir/common:$lib_local" cargada s1 s2 local_ a b a2',
             '  [ -x "$binario" ] || falla "no est\xe1 $binario"',
             '  [ -s "$json" ] || falla "no est\xe1 $json"',
             '  trap \'para; rm -rf "$cache"\' EXIT',
             '  rm -rf "$cache"   # que ninguna huella salga de una cach\xe9 anterior',
             '',
             '  cargada=$(LD_LIBRARY_PATH=$con_vault ldd "$binario" | awk \'$1 ~ /^libcrypto_provider\\.so/ { print $3 }\')',
             '  [ "$cargada" = "$dir/common/libcrypto_provider.so.1" ] || falla "I1 el binario cargar\xeda \xab$cargada\xbb, no la de $dir/common"',
             '  ok "I1 biblioteca: $cargada"',
             '',
             '  arranca local "$lib_local"; local_=$HUELLA',
             '  grep -a -q \'\\[VaultProvider\\]\' "$dir/local.log" && falla "I2 la biblioteca de $lib_local es la de Vault: no debe estar instalada"',
             '  ok "I2 sin Vault, huella de la semilla local: $local_"',
             '',
             '  s1=$(nueva); s2=$(nueva)',
             '  [ ${#s1} -eq 64 ] && [ ${#s2} -eq 64 ] && [ "$s1" != "$s2" ] || falla "no se han podido generar dos semillas"',
             '  semilla "$s1"; arranca vault_a "$con_vault"; a=$HUELLA',
             '  grep -a -q \'\\[VaultProvider\\]\' "$dir/vault_a.log" || falla "I3 el etcd-server no ha usado VaultProvider"',
             '  [ "$a" != "$local_" ] || falla "I3 la huella con Vault es la de la semilla local ($a)"',
             '  ok "I3 con Vault, [VaultProvider] y huella $a, distinta de la local"',
             '',
             '  semilla "$s2"; arranca vault_b "$con_vault"; b=$HUELLA',
             '  [ "$b" != "$a" ] && [ "$b" != "$local_" ] || falla "I4 otra semilla en Vault y la misma huella ($b): no sale de Vault"',
             '  ok "I4 otra semilla en Vault, huella $b"',
             '',
             '  semilla "$s1"; arranca vault_a2 "$con_vault"; a2=$HUELLA',
             '  [ "$a2" = "$a" ] || falla "I5 la misma semilla da $a2 y antes $a"',
             '  ok "I5 la primera semilla otra vez, huella $a2"',
             '  echo "[VAULT-ACTO-I] RESULTADO PASA: la identidad del etcd-server enterprise sale de Vault"',
             '}',
             '',
             'case "${1:-}" in',
             '  compila) compila ;;',
             '  mide)',
             '    { [ $# -eq 5 ] && [ "$2" = env ] && [ "$4" = -c ]; } || { echo "uso: $0 mide env BINARIO -c JSON"; exit 2; }',
             '    binario=$3; json=$5; mide ;;',
             '  *) echo "uso: $0 compila | mide env BINARIO -c JSON"; exit 2 ;;',
             'esac',
             '',
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[1]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: %d ficheros" % len(escribir))


if __name__ == "__main__":
    main()
