#!/usr/bin/env bash
# scripts/terceros/test_semgrep_reglas_instalar.sh — [SEMGREP-REGLAS-D346] tests de semgrep_reglas_instalar.sh (Mac, sin
# VMs ni red: un repositorio de reglas de juguete hecho aquí, servido por file://), de provisioning/semgrep-reglas/COMMIT
# y de su cableado en contrib/audit/audit.mk y en el Makefile. Las descargas se cuentan con un `git` falso delante en el
# PATH. Cada caso de rechazo se vuelve a correr contra funciones que lo aceptan todo, y tiene que fallar ahí: así se ve
# que el test distingue.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0")
raiz=$aqui/../..
amk=$raiz/contrib/audit/audit.mk
mk=$raiz/Makefile
. "$aqui/semgrep_reglas_instalar.sh"
# shellcheck disable=SC2034  # la usa gf_clonar_commit (lib_git_fijado.sh): reintentos sin dormir
GF_ESPERA_S=0

casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
# repositorio de reglas de juguete: C1 con c/ (2 reglas y un .test.yaml), C2 con otra regla más, C3 sin c/
g() { git -C "$1" -c user.name=t -c user.email=t@t -c commit.gpgsign=false "${@:2}" >/dev/null 2>&1; }
mkdir -p "$T/up/c/lang" && git init -q "$T/up"
echo 'rules: []' > "$T/up/c/lang/a.yaml"; echo 'rules: []' > "$T/up/c/lang/b.yaml"; echo 'x' > "$T/up/c/lang/a.test.yaml"
g "$T/up" add -A && g "$T/up" commit -q -m uno; C1=$(git -C "$T/up" rev-parse HEAD)
echo 'rules: []' > "$T/up/c/lang/d.yaml"; g "$T/up" add -A && g "$T/up" commit -q -m dos; C2=$(git -C "$T/up" rev-parse HEAD)
g "$T/up" rm -r -q c && g "$T/up" commit -q -m tres; C3=$(git -C "$T/up" rev-parse HEAD)
NO_EXISTE=0123456789abcdef0123456789abcdef01234567
# un directorio que no es un clon, dentro de un repositorio (su HEAD no debe valer)
mkdir -p "$T/up/sub"

# git falso: cuenta cada `fetch` en $T/cuenta
GIT_REAL=$(command -v git)
mkdir -p "$T/bin"
cat > "$T/bin/git" <<FALSO
#!/usr/bin/env bash
for a in "\$@"; do
  [ "\$a" = fetch ] && { echo x >> "$T/cuenta"; break; }
done
exec "$GIT_REAL" "\$@"
FALSO
chmod +x "$T/bin/git"

DEST=$T/opt/semgrep-reglas
# instala COMMIT -> main con ese commit en un fichero COMMIT de juguete, contra el repositorio de juguete
instala() {
  printf '# juguete\n%s\n' "$1" > "$T/COMMIT"; rm -f "$T/cuenta"
  PATH="$T/bin:$PATH" SR_URL="file://$T/up" SR_COMMIT_F="$T/COMMIT" SR_DEST="$DEST" main
}
instala_mal() { printf '%s\n' "${C1:0:12}" > "$T/COMMIT"; rm -f "$T/cuenta"; PATH="$T/bin:$PATH" SR_URL="file://$T/up" SR_COMMIT_F="$T/COMMIT" SR_DEST="$DEST" main; }
descargas() { [ "$(wc -l < "$T/cuenta" 2>/dev/null | tr -d ' ')" = "$1" ] || { [ "$1" = 0 ] && [ ! -e "$T/cuenta" ]; }; }
head_es() { [ "$(git -C "$DEST" rev-parse HEAD 2>/dev/null)" = "$1" ]; }
reglas_son() { [ "$(sr_reglas "$DEST")" = "$1" ]; }
sin_descarga_en_c2() { descargas 0 && head_es "$C2"; }
sin_restos() { ! ls -d "$DEST".nuevo.* >/dev/null 2>&1; }

# el COMMIT del repositorio y su cableado
commit_real_valido() { [ "$(gf_commit_de_fichero "$raiz/provisioning/semgrep-reglas/COMMIT")" = a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2 ]; }
audit_semgrep_trae_reglas() { grep -q -E '^[[:space:]]+@vagrant ssh defender -c "sudo bash /vagrant/scripts/terceros/semgrep_reglas_instalar\.sh"$' "$amk"; }
# [AUDIT-TAINT-D346] audit-taint: las reglas fijadas, sin métricas, sobre una copia de todo el repo; ni p/c ni AUDIT_DIRS
taint_usa_reglas() { grep -q -F -- '--config $(SEMGREP_REGLAS)/c .' "$amk"; }
taint_sin_metricas() { grep -q -E '^SEMGREP_SCAN := .*--metrics off' "$amk"; }
taint_sobre_copia() { grep -q -F 'git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C $(AUDIT_COPIA)' "$amk"; }
taint_sin_registro() { ! grep -v '^[[:space:]]*#' "$amk" | grep -q -E -- '--config[[:space:]]+(p|r)/'; }
taint_sin_audit_dirs() { ! grep -v '^[[:space:]]*#' "$amk" | grep -E 'semgrep' | grep -q -F '$(AUDIT_DIRS)'; }
emecas_lo_pasa() { grep -q -F '@$(EMECAS_PASO) test-semgrep-reglas-instalar -- $(MAKE) test-semgrep-reglas-instalar' "$mk"; }

los_casos() {
  acepta "provisioning/semgrep-reglas/COMMIT: a5ad1714, bien formado" commit_real_valido
  acepta "make audit-semgrep llama a semgrep_reglas_instalar.sh" audit_semgrep_trae_reglas
  acepta "el EMECAS pasa test-semgrep-reglas-instalar" emecas_lo_pasa
  acepta "audit-taint usa las reglas de C fijadas" taint_usa_reglas
  acepta "audit-taint con --metrics off" taint_sin_metricas
  acepta "audit-taint sobre una copia local de los ficheros trackeados" taint_sobre_copia
  acepta "audit-taint ya no pide reglas al registro (p/c)" taint_sin_registro
  acepta "semgrep ya no se limita a AUDIT_DIRS" taint_sin_audit_dirs
  acepta "sr_reglas: 2 reglas en C1 (sin contar el .test.yaml)" test "$(cd "$T" && rm -rf r1 && gf_clonar_commit "file://$T/up" r1 "$C1" >/dev/null && sr_reglas r1)" = 2
  rechaza "sr_reglas: un directorio sin c/" sr_reglas "$T/bin"
  rechaza "sr_ya_esta: un directorio que no es un clon, dentro de un repositorio" sr_ya_esta "$T/up/sub" "$C3"
  rechaza "sr_ya_esta: un directorio que no existe" sr_ya_esta "$T/no_existe" "$C1"
  acepta "instala C1 en un destino vacío" instala "$C1"
  acepta "C1: una descarga" descargas 1
  acepta "C1: HEAD es C1" head_es "$C1"
  acepta "C1: 2 reglas en c/" reglas_son 2
  acepta "C1 otra vez" instala "$C1"
  acepta "C1 otra vez: ninguna descarga" descargas 0
  acepta "sube a C2" instala "$C2"
  acepta "C2: HEAD es C2 y 3 reglas" head_es "$C2"
  acepta "C2: 3 reglas en c/" reglas_son 3
  rechaza "COMMIT mal formado" instala_mal
  acepta "COMMIT mal formado: ninguna descarga y el destino sigue en C2" sin_descarga_en_c2
  rechaza "un commit sin c/ (C3)" instala "$C3"
  acepta "C3: el destino sigue en C2" head_es "$C2"
  rechaza "un commit que el repositorio no tiene" instala "$NO_EXISTE"
  acepta "commit ausente: el destino sigue en C2, con sus 3 reglas" reglas_son 3
  acepta "ningún directorio .nuevo.* a medias" sin_restos
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos

# Contra funciones que lo aceptan todo, cada rechazo tiene que dar ❌.
sr_reglas() { echo 1; return 0; }
sr_ya_esta() { return 0; }
main() { return 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-semgrep-reglas-instalar" || { echo "❌ test-semgrep-reglas-instalar: $total fallos"; exit 1; }
