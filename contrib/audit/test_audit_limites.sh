#!/usr/bin/env bash
# contrib/audit/test_audit_limites.sh — [AUDIT-EMECAS-D352] tests de DEBT-AUDIT-EN-EMECAS-001 (Mac, sin VMs ni red):
#  (1) en contrib/audit/audit.mk toda llamada al defender pasa por $(EN_DEFENDER) o $(EN_DEFENDER_CORTA), que son
#      con_limite.pl + vagrant ssh defender, con los límites de all.yml leídos por lab_comun.rb;
#  (2) con un vagrant falso: si no contesta, make audit-tools falla al vencer el límite corto (10 s, de un all.yml de
#      juguete) sin esperar a que acabe; si contesta, pasa; y el vagrant falso recibe «ssh defender -c»;
#  (3) el EMECAS pasa audit-semgrep, audit-clang-tidy-instalar y audit, en ese orden, justo tras test-all, y este test.
# Cada comprobación se prueba también contra un fichero roto a propósito: una que lo aceptara todo falla aquí.
set -u
aqui=$(cd "$(dirname "$0")" && pwd)
raiz=$(cd "$aqui/../.." && pwd)
amk=$raiz/contrib/audit/audit.mk
mk=$raiz/Makefile
TAB=$(printf '\t')
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
total=0
acepta() { local n=$1; shift; if "$@"; then echo "✅ $n"; else echo "❌ $n"; total=$((total + 1)); fi; }
rechaza() { local n=$1; shift; if "$@"; then echo "❌ $n (lo dio por bueno)"; total=$((total + 1)); else echo "✅ $n"; fi; }

# --- (1) cableado de audit.mk -----------------------------------------------------------------------------------------
recetas() { grep "^$TAB" "$1" | grep -v "^$TAB[[:space:]]*#"; }  # líneas de receta, sin comentarios
sin_vagrant_suelto() { ! recetas "$1" | grep -q 'vagrant ssh'; }
def_larga() { grep -q -x -F 'EN_DEFENDER = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_LARGA_S) vagrant ssh defender -c' "$1"; }
def_corta() { grep -q -x -F 'EN_DEFENDER_CORTA = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_CORTA_S) vagrant ssh defender -c' "$1"; }
lee_larga() { grep -q -x -F 'AUDIT_LIMITE_LARGA_S = $(shell ruby scripts/emecas/lab_comun.rb audit-limite $(AUDIT_ALL_YML))' "$1"; }
lee_corta() { grep -q -x -F 'AUDIT_LIMITE_CORTA_S = $(shell ruby scripts/emecas/lab_comun.rb limite $(AUDIT_ALL_YML))' "$1"; }
llamadas() { [ "$(recetas "$1" | grep -c -E '\$\(EN_DEFENDER(_CORTA)?\) "')" = "$2" ]; }
# las cortas, solo donde no se espera nada largo: ver si una herramienta está y borrar la copia de semgrep
cortas_las_debidas() { [ "$(recetas "$1" | grep -F '$(EN_DEFENDER_CORTA) "' | grep -c -E '"(command -v cppcheck|test -x |test -d |rm -rf \$\(AUDIT_COPIA\)")')" = 4 ] &&
  [ "$(recetas "$1" | grep -c -F '$(EN_DEFENDER_CORTA) "')" = 4 ]; }

sed 's|@$(EN_DEFENDER) "sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh"|@vagrant ssh -c "sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh"|' "$amk" > "$T/suelto.mk"
sed 's|^EN_DEFENDER = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_LARGA_S) vagrant|EN_DEFENDER = vagrant|' "$amk" > "$T/sin_limite.mk"
sed 's|^EN_DEFENDER_CORTA = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_CORTA_S) vagrant ssh defender -c|EN_DEFENDER_CORTA = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_CORTA_S) vagrant ssh -c|' "$amk" > "$T/sin_nombre.mk"
sed 's|lab_comun.rb audit-limite|lab_comun.rb limite|' "$amk" > "$T/limite_corto.mk"
sed 's|@$(EN_DEFENDER) "bash /vagrant/contrib/audit/clang_tidy_auditar.sh"|@$(EN_DEFENDER_CORTA) "bash /vagrant/contrib/audit/clang_tidy_auditar.sh"|' "$amk" > "$T/clang_corto.mk"

acepta "audit.mk: ninguna receta llama a vagrant ssh sin límite" sin_vagrant_suelto "$amk"
rechaza "audit.mk roto (un vagrant ssh -c suelto): se ve" sin_vagrant_suelto "$T/suelto.mk"
acepta "audit.mk: EN_DEFENDER = con_limite.pl + vagrant ssh defender, con el límite largo" def_larga "$amk"
rechaza "audit.mk roto (EN_DEFENDER sin con_limite.pl): se ve" def_larga "$T/sin_limite.mk"
acepta "audit.mk: EN_DEFENDER_CORTA = con_limite.pl + vagrant ssh defender, con el límite corto" def_corta "$amk"
rechaza "audit.mk roto (EN_DEFENDER_CORTA sin el nombre de la VM): se ve" def_corta "$T/sin_nombre.mk"
acepta "audit.mk: el límite largo es argus_audit_llamada_limite_s (lab_comun.rb audit-limite)" lee_larga "$amk"
rechaza "audit.mk roto (el límite largo leído como el corto): se ve" lee_larga "$T/limite_corto.mk"
acepta "audit.mk: el límite corto es argus_lab_llamada_vm_limite_s (lab_comun.rb limite)" lee_corta "$amk"
acepta "audit.mk: 13 llamadas al defender, todas con límite" llamadas "$amk" 13
rechaza "audit.mk roto (una llamada suelta): ya no son 13 con límite" llamadas "$T/suelto.mk" 13
acepta "audit.mk: el límite corto, solo en las 4 llamadas cortas" cortas_las_debidas "$amk"
rechaza "audit.mk roto (clang-tidy con el límite corto): se ve" cortas_las_debidas "$T/clang_corto.mk"

# --- (2) el límite, de verdad, con un vagrant falso ---------------------------------------------------------------------
mkdir -p "$T/bin"
cat > "$T/bin/vagrant" <<'FALSO'
#!/bin/sh
printf '%s\n' "$*" >> "$VAGRANT_FALSO_LOG"
[ "$VAGRANT_FALSO_MODO" = colgado ] && sleep 30
exit 0
FALSO
chmod +x "$T/bin/vagrant"
printf '%s\n' 'argus_debian_snapshot: "20261115T000000Z"' 'argus_lab_llamada_vm_limite_s: 10' \
  'argus_lab_cache_descargas: true' 'argus_lab_cache_descargas_descripcion: "una línea"' \
  'argus_audit_llamada_limite_s: 60' > "$T/all.yml"
herramientas() {  # $1: modo del vagrant falso -> rc de make audit-tools; duración en $T/dur, llamadas en $T/llamadas_$1
  local ini fin rc
  : > "$T/llamadas_$1"
  ini=$(date +%s)
  (cd "$raiz" && PATH="$T/bin:$PATH" VAGRANT_FALSO_LOG="$T/llamadas_$1" VAGRANT_FALSO_MODO="$1" \
    make --no-print-directory -f contrib/audit/audit.mk audit-tools AUDIT_ALL_YML="$T/all.yml") > "$T/salida_$1" 2>&1
  rc=$?
  fin=$(date +%s)
  echo $((fin - ini)) > "$T/dur_$1"
  return $rc
}
herramientas colgado; rc_colgado=$?
herramientas contesta; rc_contesta=$?
dur_colgado=$(cat "$T/dur_colgado")
echo "   (vagrant colgado: rc $rc_colgado en $dur_colgado s; vagrant que contesta: rc $rc_contesta)"
acepta "vagrant colgado: make audit-tools falla" test "$rc_colgado" -ne 0
acepta "vagrant colgado: el límite de 10 s lo corta antes de los 30 s del vagrant (menos de 25 s)" test "$dur_colgado" -lt 25
acepta "vagrant colgado: una sola llamada, a «ssh defender -c»" \
  test "$(cat "$T/llamadas_colgado")" = "ssh defender -c command -v cppcheck >/dev/null 2>&1"
# al principio de la línea: make también imprime la orden (sin @), y la orden lleva el texto del mensaje
acepta "vagrant colgado: el ❌ de cppcheck en la salida" grep -q '^❌ cppcheck ausente' "$T/salida_colgado"
acepta "vagrant que contesta: make audit-tools pasa" test "$rc_contesta" -eq 0
acepta "vagrant que contesta: las 3 llamadas, todas a «ssh defender -c»" \
  test "$(grep -c '^ssh defender -c ' "$T/llamadas_contesta")" = 3
acepta "el límite aplicado sale en la salida, con su origen" grep -q -F "argus_lab_llamada_vm_limite_s=10 (de $T/all.yml)" "$T/salida_contesta"

# --- (3) el EMECAS ------------------------------------------------------------------------------------------------------
# las líneas de paso del EMECAS base (nombre y orden), sin el prefijo; se compara la línea entera, no solo el nombre
pasos() { sed -n '/^emecas:$/,/^[^[:space:]#]/p' "$1" | sed -n "s/^$TAB@\$(EMECAS_PASO) //p"; }
tras_test_all() { [ "$(pasos "$1" | grep -A3 -x -F 'test-all -- $(MAKE) test-all' | tr '\n' '|')" = \
  'test-all -- $(MAKE) test-all|audit-semgrep -- $(MAKE) audit-semgrep|audit-clang-tidy-instalar -- $(MAKE) audit-clang-tidy-instalar|audit -- $(MAKE) audit|' ]; }
pasa_este_test() { grep -q -x -F "$TAB"'@$(EMECAS_PASO) test-audit-limites -- $(MAKE) test-audit-limites' "$1"; }
grep -v -F '@$(EMECAS_PASO) audit-clang-tidy-instalar --' "$mk" > "$T/sin_instalar.mk"
sed 's|@$(EMECAS_PASO) audit -- $(MAKE) audit$|@$(EMECAS_PASO) audit -- $(MAKE) audit-static|' "$mk" > "$T/audit_static.mk"
grep -v -F '@$(EMECAS_PASO) test-audit-limites --' "$mk" > "$T/sin_test.mk"

acepta "EMECAS: tras test-all, audit-semgrep, audit-clang-tidy-instalar y audit" tras_test_all "$mk"
rechaza "Makefile roto (sin audit-clang-tidy-instalar): se ve" tras_test_all "$T/sin_instalar.mk"
rechaza "Makefile roto (audit-static en vez de audit): se ve" tras_test_all "$T/audit_static.mk"
acepta "EMECAS: pasa test-audit-limites" pasa_este_test "$mk"
rechaza "Makefile roto (sin test-audit-limites): se ve" pasa_este_test "$T/sin_test.mk"

[ "$total" = 0 ] && echo "✅ test-audit-limites" || { echo "❌ test-audit-limites: $total fallos"; exit 1; }
