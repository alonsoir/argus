#!/usr/bin/env python3
# d352_audit_en_emecas.py — [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisiones de Alonso DAY352): make audit en el
# EMECAS justo tras test-all, con sus instalaciones antes (audit-semgrep, audit-clang-tidy-instalar); en
# contrib/audit/audit.mk toda llamada al defender con su nombre y con con_limite.pl (las largas, con el campo nuevo
# argus_audit_llamada_limite_s de all.yml; las cortas, con argus_lab_llamada_vm_limite_s); lab_comun.rb valida el campo
# nuevo; test nuevo contrib/audit/test_audit_limites.sh (make test-audit-limites, en el EMECAS).
#
# Uso, desde la raíz del repo: python3 scripts/etcd_ha/d352_audit_en_emecas.py
# Comprueba el sha256 de partida de cada fichero, que cada ancla aparece las veces exactas y el sha256 de llegada; si
# algo falla no escribe nada. Conserva el modo de los ficheros que cambia. Los ficheros nuevos no deben existir.
import hashlib
import os
import stat
import sys

TAB = "\t"


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------------------------------------------------------------
# ansible/inventory/group_vars/all.yml
ALL_YML = [(
    "argus_lab_llamada_vm_limite_s: 60\n",
    "argus_lab_llamada_vm_limite_s: 60\n"
    "\n"
    "# [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001: tiempo límite, en segundos, de cada llamada LARGA del anfitrión al\n"
    "# defender en make audit y en sus instalaciones (contrib/audit/audit.mk: copias del repo, cppcheck, semgrep,\n"
    "# clang-tidy, make audit-semgrep y make audit-clang-tidy-instalar). Las cortas (ver si una herramienta está, borrar una\n"
    "# copia) usan argus_lab_llamada_vm_limite_s. Medido DAY352 (lab del EMECAS de c29c4d9dd, desde el Mac): audit-semgrep\n"
    "# desde cero 42,7 s, audit-clang-tidy-instalar 11,8 s, audit-static 48,0 s, audit-taint 43,8 s; la más larga,\n"
    "# audit-clang-tidy, 686 s (DAY351). Valor elegido: 1800 (2,62 veces 686). Entero [60, 7200]. Ausente o mal: 1800,\n"
    "# avisando. Lo valida scripts/emecas/lab_comun.rb.\n"
    "argus_audit_llamada_limite_s: 1800\n",
)]

# ---------------------------------------------------------------------------------------------------------------------
# scripts/emecas/lab_comun.rb
LAB_COMUN = [
    ("#   argus_lab_llamada_vm_limite_s  entero [10, 600]. Falta o mal -> 60, con aviso.\n",
     "#   argus_lab_llamada_vm_limite_s  entero [10, 600]. Falta o mal -> 60, con aviso.\n"
     "#   argus_audit_llamada_limite_s   [AUDIT-EMECAS-D352] entero [60, 7200]: límite de las llamadas largas de make audit\n"
     "#                                  (contrib/audit/audit.mk). Falta o mal -> 1800, con aviso.\n"),
    ("#                  ruby lab_comun.rb cache <all.yml>   -> imprime true o false; a stderr, el valor aplicado, de dónde\n"
     "#                                                         sale y la descripción\n",
     "#                  ruby lab_comun.rb cache <all.yml>   -> imprime true o false; a stderr, el valor aplicado, de dónde\n"
     "#                                                         sale y la descripción\n"
     "#                  ruby lab_comun.rb audit-limite <all.yml> -> imprime el límite de las llamadas largas de make audit;\n"
     "#                                                         la línea de origen a stderr\n"),
    ("  DESCRIPCION_MAX = 500\n",
     "  DESCRIPCION_MAX = 500\n"
     "  AUDIT_LIMITE_DEFECTO = 1800  # [AUDIT-EMECAS-D352] el mismo valor que trae all.yml (DAY308)\n"
     "  AUDIT_LIMITE_MIN = 60\n"
     "  AUDIT_LIMITE_MAX = 7200\n"),
    ("  # -> [fecha_o_nil, limite, errores, avisos, aplicados, cache, descripcion]\n",
     "  # -> [fecha_o_nil, limite, errores, avisos, aplicados, cache, descripcion, audit_limite]\n"),
    ("              CACHE_DEFECTO, DESCRIPCION_DEFECTO]\n",
     "              CACHE_DEFECTO, DESCRIPCION_DEFECTO, AUDIT_LIMITE_DEFECTO]\n"),
    ("    [fecha, limite, errores, avisos, aplicados, cache, descripcion]\n",
     "    audit_limite = AUDIT_LIMITE_DEFECTO\n"
     "    al = datos[\"argus_audit_llamada_limite_s\"]\n"
     "    arango = \"entero [#{AUDIT_LIMITE_MIN}, #{AUDIT_LIMITE_MAX}]\"\n"
     "    if al.nil?\n"
     "      avisos << \"argus_audit_llamada_limite_s: falta en #{ruta} (#{arango}); se aplica #{AUDIT_LIMITE_DEFECTO}\"\n"
     "      aplicados << \"argus_audit_llamada_limite_s=#{AUDIT_LIMITE_DEFECTO} (defecto del código: falta en #{ruta})\"\n"
     "    elsif !al.is_a?(Integer) || al < AUDIT_LIMITE_MIN || al > AUDIT_LIMITE_MAX\n"
     "      avisos << \"argus_audit_llamada_limite_s: #{al.inspect} mal en #{ruta} (#{arango}); se aplica #{AUDIT_LIMITE_DEFECTO}\"\n"
     "      aplicados << \"argus_audit_llamada_limite_s=#{AUDIT_LIMITE_DEFECTO} (defecto del código: #{al.inspect} mal formado)\"\n"
     "    else\n"
     "      audit_limite = al\n"
     "      aplicados << \"argus_audit_llamada_limite_s=#{al} (de #{ruta})\"\n"
     "    end\n"
     "\n"
     "    [fecha, limite, errores, avisos, aplicados, cache, descripcion, audit_limite]\n"),
    ("  unless %w[fecha limite cache].include?(campo) && ruta\n"
     "    warn \"uso: ruby #{File.basename(__FILE__)} fecha|limite|cache <all.yml>\"\n",
     "  unless %w[fecha limite cache audit-limite].include?(campo) && ruta\n"
     "    warn \"uso: ruby #{File.basename(__FILE__)} fecha|limite|cache|audit-limite <all.yml>\"\n"),
    ("  fecha, limite, errores, avisos, aplicados, cache, descripcion = ArgusLabComun.cargar(ruta)\n",
     "  fecha, limite, errores, avisos, aplicados, cache, descripcion, audit_limite = ArgusLabComun.cargar(ruta)\n"),
    ("    puts limite\n"
     "  else\n",
     "    puts limite\n"
     "  elsif campo == \"audit-limite\"\n"
     "    aplicados.grep(/\\Aargus_audit_llamada_limite_s=/).each { |a| warn \"[AUDIT-EMECAS-D352] aplicado #{a}\" }\n"
     "    puts audit_limite\n"
     "  else\n"),
]

# ---------------------------------------------------------------------------------------------------------------------
# scripts/emecas/test_lab_comun.rb
TEST_LAB_COMUN = [
    ("CACHE_OK = \"argus_lab_cache_descargas: false\\nargus_lab_cache_descargas_descripcion: \\\"una línea\\\"\\n\"\n",
     "# [AUDIT-EMECAS-D352] y el límite de make audit, válido, por lo mismo.\n"
     "CACHE_OK = \"argus_lab_cache_descargas: false\\nargus_lab_cache_descargas_descripcion: \\\"una línea\\\"\\n\" \\\n"
     "           \"argus_audit_llamada_limite_s: 900\\n\"\n"),
    ("  f == \"20261115T000000Z\" && l == 30 && e.empty? && a.empty? && ap.size == 4\n",
     "  f == \"20261115T000000Z\" && l == 30 && e.empty? && a.empty? && ap.size == 5\n"),
    ("BASE = \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\n\"\n",
     "BASE = \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\nargus_audit_llamada_limite_s: 900\\n\"\n"),
    ("# El all.yml del repo: sin avisos ni errores, y su descripción es la del código.\n",
     "# [AUDIT-EMECAS-D352] argus_audit_llamada_limite_s. El defecto es 1800: los casos mal formados usan otros valores, para\n"
     "# que caer en el defecto se vea.\n"
     "AUD = \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\n\" \\\n"
     "      \"argus_lab_cache_descargas: false\\nargus_lab_cache_descargas_descripcion: \\\"una línea\\\"\\n\"\n"
     "caso(\"límite de audit 900\", AUD + \"argus_audit_llamada_limite_s: 900\\n\") do |_f, _l, e, a, ap, _c, _d, al|\n"
     "  al == 900 && e.empty? && a.empty? && ap.any? { |x| x.start_with?(\"argus_audit_llamada_limite_s=900 (de \") }\n"
     "end\n"
     "caso(\"límite de audit en los bordes: 60\", AUD + \"argus_audit_llamada_limite_s: 60\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 60 && a.empty?\n"
     "end\n"
     "caso(\"límite de audit en los bordes: 7200\", AUD + \"argus_audit_llamada_limite_s: 7200\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 7200 && a.empty?\n"
     "end\n"
     "caso(\"límite de audit ausente -> 1800 con aviso\", AUD) do |_f, _l, e, a, ap, _c, _d, al|\n"
     "  al == 1800 && e.empty? && a.size == 1 && a[0].include?(\"argus_audit_llamada_limite_s: falta\") &&\n"
     "    ap.any? { |x| x.start_with?(\"argus_audit_llamada_limite_s=1800 (defecto del código\") }\n"
     "end\n"
     "caso(\"límite de audit 59 -> 1800 con aviso\", AUD + \"argus_audit_llamada_limite_s: 59\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 1800 && a.size == 1 && a[0].include?(\"mal\")\n"
     "end\n"
     "caso(\"límite de audit 7201 -> 1800 con aviso\", AUD + \"argus_audit_llamada_limite_s: 7201\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 1800 && a.size == 1 && a[0].include?(\"mal\")\n"
     "end\n"
     "caso(\"límite de audit entre comillas -> 1800 con aviso\", AUD + \"argus_audit_llamada_limite_s: \\\"900\\\"\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 1800 && a.size == 1 && a[0].include?(\"mal\")\n"
     "end\n"
     "caso(\"límite de audit decimal -> 1800 con aviso\", AUD + \"argus_audit_llamada_limite_s: 900.5\\n\") do |_f, _l, _e, a, _ap, _c, _d, al|\n"
     "  al == 1800 && a.size == 1 && a[0].include?(\"mal\")\n"
     "end\n"
     "\n"
     "# El all.yml del repo: sin avisos ni errores, y su descripción es la del código.\n"),
    ("ok = r[2].empty? && r[3].empty? && r[6] == ArgusLabComun::DESCRIPCION_DEFECTO && r[5] == ArgusLabComun::CACHE_DEFECTO\n",
     "ok = r[2].empty? && r[3].empty? && r[6] == ArgusLabComun::DESCRIPCION_DEFECTO && r[5] == ArgusLabComun::CACHE_DEFECTO &&\n"
     "     r[7] == ArgusLabComun::AUDIT_LIMITE_DEFECTO\n"),
]

# ---------------------------------------------------------------------------------------------------------------------
# contrib/audit/audit.mk
AMK = [
    (".PHONY: audit audit-static audit-taint audit-tools audit-semgrep audit-clang-tidy-instalar audit-clang-tidy\n",
     ".PHONY: audit audit-static audit-taint audit-tools audit-semgrep audit-clang-tidy-instalar audit-clang-tidy\n"
     "\n"
     "# [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisiones de Alonso DAY352): make audit en el EMECAS, justo tras\n"
     "# test-all (el build de production lo deja bootstrap), con sus instalaciones antes: audit-semgrep y\n"
     "# audit-clang-tidy-instalar. Toda llamada al defender, con su nombre y con tiempo límite (scripts/emecas/con_limite.pl:\n"
     "# al vencer mata la llamada entera y sale con 142): las largas, con argus_audit_llamada_limite_s de all.yml; las cortas,\n"
     "# con argus_lab_llamada_vm_limite_s. Los lee y valida scripts/emecas/lab_comun.rb, que deja en la salida el valor\n"
     "# aplicado y de dónde sale. Variables recursivas (=): se leen al usarse, no en cada make. Lo prueba make\n"
     "# test-audit-limites.\n"
     "AUDIT_ALL_YML ?= ansible/inventory/group_vars/all.yml\n"
     "AUDIT_LIMITE_CORTA_S = $(shell ruby scripts/emecas/lab_comun.rb limite $(AUDIT_ALL_YML))\n"
     "AUDIT_LIMITE_LARGA_S = $(shell ruby scripts/emecas/lab_comun.rb audit-limite $(AUDIT_ALL_YML))\n"
     "EN_DEFENDER_CORTA = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_CORTA_S) vagrant ssh defender -c\n"
     "EN_DEFENDER = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_LARGA_S) vagrant ssh defender -c\n"),
    ("# --require-hashes --no-deps); si ya está, no baja nada. Opcional, fuera del EMECAS. Lo prueba make test-semgrep-instalar.\n",
     "# --require-hashes --no-deps); si ya está, no baja nada. Fuera de la provisión base; en el EMECAS desde DAY352 (paso\n"
     "# audit-semgrep). Lo prueba make test-semgrep-instalar.\n"),
    (TAB + "@vagrant ssh defender -c \"sudo SG_VENV=$(SEMGREP_VENV) bash /vagrant/scripts/terceros/semgrep_instalar.sh\"\n"
     + TAB + "@vagrant ssh defender -c \"sudo bash /vagrant/scripts/terceros/semgrep_reglas_instalar.sh\"\n",
     TAB + "@$(EN_DEFENDER) \"sudo SG_VENV=$(SEMGREP_VENV) bash /vagrant/scripts/terceros/semgrep_instalar.sh\"\n"
     + TAB + "@$(EN_DEFENDER) \"sudo bash /vagrant/scripts/terceros/semgrep_reglas_instalar.sh\"\n"),
    ("# provisioning/clang-tidy/PAQUETES y en hold; si ya están, no baja nada. Opcional, como semgrep (decisión de Alonso\n"
     "# DAY350), fuera de la provisión base y del EMECAS. Lo prueba make test-clang-tidy-instalar.\n",
     "# provisioning/clang-tidy/PAQUETES y en hold; si ya están, no baja nada. Como semgrep, fuera de la provisión base\n"
     "# (decisión de Alonso DAY350); en el EMECAS desde DAY352 (paso audit-clang-tidy-instalar). Lo prueba make\n"
     "# test-clang-tidy-instalar.\n"),
    (TAB + "@vagrant ssh defender -c \"sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh\"\n",
     TAB + "@$(EN_DEFENDER) \"sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh\"\n"),
    (TAB + "@vagrant ssh defender -c \"bash /vagrant/contrib/audit/clang_tidy_auditar.sh\"\n",
     TAB + "@$(EN_DEFENDER) \"bash /vagrant/contrib/audit/clang_tidy_auditar.sh\"\n"),
    (TAB + "vagrant ssh -c \"command -v cppcheck >/dev/null 2>&1\" ||",
     TAB + "$(EN_DEFENDER_CORTA) \"command -v cppcheck >/dev/null 2>&1\" ||"),
    (TAB + "vagrant ssh -c \"test -x $(SEMGREP_VENV)/bin/semgrep\" ||",
     TAB + "$(EN_DEFENDER_CORTA) \"test -x $(SEMGREP_VENV)/bin/semgrep\" ||"),
    (TAB + "vagrant ssh -c \"test -d $(SEMGREP_REGLAS)/c\" ||",
     TAB + "$(EN_DEFENDER_CORTA) \"test -d $(SEMGREP_REGLAS)/c\" ||"),
    (TAB + "vagrant ssh -c \"rm -rf $(CPPCHECK_COPIA) && mkdir -p",
     TAB + "$(EN_DEFENDER) \"rm -rf $(CPPCHECK_COPIA) && mkdir -p"),
    (TAB + "vagrant ssh -c \"cd $(CPPCHECK_COPIA) && cppcheck --version",
     TAB + "$(EN_DEFENDER) \"cd $(CPPCHECK_COPIA) && cppcheck --version"),
    (TAB + "vagrant ssh -c \"rm -rf $(AUDIT_COPIA) && mkdir -p",
     TAB + "$(EN_DEFENDER) \"rm -rf $(AUDIT_COPIA) && mkdir -p"),
    (TAB + "vagrant ssh -c \"cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config contrib/audit/argus-taint.yml .\"",
     TAB + "$(EN_DEFENDER) \"cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config contrib/audit/argus-taint.yml .\""),
    (TAB + "vagrant ssh -c \"cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config $(SEMGREP_REGLAS)/c .\"",
     TAB + "$(EN_DEFENDER) \"cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config $(SEMGREP_REGLAS)/c .\""),
    (TAB + "vagrant ssh -c \"rm -rf $(AUDIT_COPIA)\"\n",
     TAB + "$(EN_DEFENDER_CORTA) \"rm -rf $(AUDIT_COPIA)\"\n"),
]

# ---------------------------------------------------------------------------------------------------------------------
# Makefile
MAKEFILE = [
    (TAB + "@$(EMECAS_PASO) test-all -- $(MAKE) test-all\n",
     TAB + "@$(EMECAS_PASO) test-all -- $(MAKE) test-all\n"
     + TAB + "@# [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisión de Alonso DAY352): la auditoría estática (cppcheck,\n"
     + TAB + "@# semgrep y clang-tidy sobre todo el repo), justo tras test-all: el build de production ya está y un hallazgo se ve\n"
     + TAB + "@# pronto. Antes, sus herramientas en el defender (fuera de la provisión base): semgrep y sus reglas, y clang-tidy\n"
     + TAB + "@$(EMECAS_PASO) audit-semgrep -- $(MAKE) audit-semgrep\n"
     + TAB + "@$(EMECAS_PASO) audit-clang-tidy-instalar -- $(MAKE) audit-clang-tidy-instalar\n"
     + TAB + "@$(EMECAS_PASO) audit -- $(MAKE) audit\n"),
    (TAB + "@$(EMECAS_PASO) test-audit-static -- $(MAKE) test-audit-static\n",
     TAB + "@$(EMECAS_PASO) test-audit-static -- $(MAKE) test-audit-static\n"
     + TAB + "@$(EMECAS_PASO) test-audit-limites -- $(MAKE) test-audit-limites\n"),
    ("test-audit-static:\n"
     + TAB + "@vagrant ssh defender -c \"bash /vagrant/contrib/audit/test_audit_static.sh\"\n",
     "test-audit-static:\n"
     + TAB + "@vagrant ssh defender -c \"bash /vagrant/contrib/audit/test_audit_static.sh\"\n"
     "\n"
     "# [AUDIT-EMECAS-D352] test-audit-limites (Mac, sin VMs ni red): en contrib/audit/audit.mk toda llamada al defender con\n"
     "# su nombre y con con_limite.pl; con un vagrant falso, que el límite corta una llamada que no contesta y que una que\n"
     "# contesta pasa; y que el EMECAS pasa audit-semgrep, audit-clang-tidy-instalar y audit justo tras test-all. Cada\n"
     "# comprobación, también contra un fichero roto a propósito.\n"
     ".PHONY: test-audit-limites\n"
     "test-audit-limites:\n"
     + TAB + "@bash contrib/audit/test_audit_limites.sh\n"),
]

# ---------------------------------------------------------------------------------------------------------------------
# scripts/terceros/test_semgrep_instalar.sh y test_semgrep_reglas_instalar.sh: la llamada de audit-semgrep, ahora con
# $(EN_DEFENDER) (la definición la prueba test_audit_limites.sh)
TEST_SG = [(
    "audit_semgrep_llama() { grep -q -E '^[[:space:]]+@vagrant ssh defender -c \"sudo SG_VENV=",
    "audit_semgrep_llama() { grep -q -E '^[[:space:]]+@\\$\\(EN_DEFENDER\\) \"sudo SG_VENV=",
)]
TEST_SGR = [(
    "audit_semgrep_trae_reglas() { grep -q -E '^[[:space:]]+@vagrant ssh defender -c \"sudo bash",
    "audit_semgrep_trae_reglas() { grep -q -E '^[[:space:]]+@\\$\\(EN_DEFENDER\\) \"sudo bash",
)]

# ---------------------------------------------------------------------------------------------------------------------
# contrib/audit/test_audit_limites.sh (nuevo)
TEST_LIMITES = r'''#!/usr/bin/env bash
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
'''

CAMBIOS = [
    ("ansible/inventory/group_vars/all.yml", ALL_YML),
    ("scripts/emecas/lab_comun.rb", LAB_COMUN),
    ("scripts/emecas/test_lab_comun.rb", TEST_LAB_COMUN),
    ("contrib/audit/audit.mk", AMK),
    ("Makefile", MAKEFILE),
    ("scripts/terceros/test_semgrep_instalar.sh", TEST_SG),
    ("scripts/terceros/test_semgrep_reglas_instalar.sh", TEST_SGR),
]
NUEVOS = [("contrib/audit/test_audit_limites.sh", TEST_LIMITES, 0o755)]

# sha256 de partida y de llegada (main bc8816edb)
SHA = {
    "ansible/inventory/group_vars/all.yml": ("28ab5892955a39f2a6f269a91f6484ff56c8a3e215d034612a46bf1bf43a3a56", "074aa6c84051657534c721ea9dbe4be9d89ae5cb05cf65caa7259d5196243728"),
    "scripts/emecas/lab_comun.rb": ("d5eeedb77fb41c8367da4f12517eeeb8a2959a557763d601e847b792f78e8bb2", "bcb0396b09ec1888185b794e539a01ea0d91e2b43252ba0e7b28b73a7f244610"),
    "scripts/emecas/test_lab_comun.rb": ("4d3ff7d1f9b78b4077175f5eef821682488382e41b8394aca7463005b4586b61", "b420888f92cca64b3103853cbd19aa6885941880ae7de2a52f783e86184612ad"),
    "contrib/audit/audit.mk": ("2dacea676d0b33bd14a16c88074cb3076b804bd2ba18450d7b5ccb3a059ff652", "15b2f2e5c82902a5c40b4fca8f8a4fc832405fd34eee000b7042b19db8b1b264"),
    "Makefile": ("006b2c865925ecd9e9e47de509d3bcd7711e098c95a462d14951dcbaf5a0d7d5", "4ffa55c9177172feb80a23f575fde57b1f1dcebc3dd31328915f8e00034237da"),
    "scripts/terceros/test_semgrep_instalar.sh": ("f6c4fc23ed94cdb53d5db4606d89ca0d225d2c20395ead4e9b661a448b5df852", "cd5f74a41110f51de5d975e9a701cfe3d05bd16b6ee319c15778ac0099bd94b2"),
    "scripts/terceros/test_semgrep_reglas_instalar.sh": ("da3b6c916a0f16ef5fe6e07d8f69ef6a8a9ff72664591a94c635833819cb2c3f", "6aa5a7de6df20f9daab80307a27583328d67111c61656d859dad482f9eb0fbbe"),
    "contrib/audit/test_audit_limites.sh": (None, "ad2a06401a18ef184324fee53e8c5803d007236ba6ed690c60a276590db791a6"),
}


def main():
    calcular = os.environ.get("D352_CALCULAR") == "1"  # solo para calcular la tabla SHA; nunca al aplicar
    escribir = {}
    fallos = []
    for ruta, anclas in CAMBIOS:
        with open(ruta, "rb") as f:
            antes = f.read()
        if not calcular and sha(antes) != SHA[ruta][0]:
            fallos.append(f"{ruta}: sha256 de partida {sha(antes)}, se esperaba {SHA[ruta][0]}")
            continue
        texto = antes.decode("utf-8")
        for i, (viejo, nuevo) in enumerate(anclas):
            n = texto.count(viejo)
            if n != 1:
                fallos.append(f"{ruta}: ancla {i} aparece {n} veces (se esperaba 1)")
                continue
            texto = texto.replace(viejo, nuevo, 1)
        despues = texto.encode("utf-8")
        if not calcular and sha(despues) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 de llegada {sha(despues)}, se esperaba {SHA[ruta][1]}")
        escribir[ruta] = despues
    for ruta, contenido, modo in NUEVOS:
        if os.path.exists(ruta):
            fallos.append(f"{ruta}: ya existe")
        b = contenido.encode("utf-8")
        if not calcular and sha(b) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 {sha(b)}, se esperaba {SHA[ruta][1]}")
    if calcular:
        for ruta, _ in CAMBIOS:
            with open(ruta, "rb") as f:
                print(f'    "{ruta}": ("{sha(f.read())}", "{sha(escribir.get(ruta, b""))}"),')
        for ruta, contenido, _ in NUEVOS:
            print(f'    "{ruta}": (None, "{sha(contenido.encode("utf-8"))}"),')
        print("fallos:", fallos)
        return 0 if not fallos else 1
    if fallos:
        for x in fallos:
            print("❌", x)
        print("❌ nada escrito")
        return 1
    for ruta, despues in escribir.items():
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
        tmp = ruta + ".d352.tmp"
        with open(tmp, "wb") as f:
            f.write(despues)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
        print(f"✅ {ruta} (modo {oct(modo)})")
    for ruta, contenido, modo in NUEVOS:
        with open(ruta, "wb") as f:
            f.write(contenido.encode("utf-8"))
        os.chmod(ruta, modo)
        print(f"✅ {ruta} nuevo (modo {oct(modo)})")
    print("✅ d352_audit_en_emecas: hecho")
    return 0


if __name__ == "__main__":
    sys.exit(main())
