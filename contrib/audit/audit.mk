# ============================================================================
# SECURITY AUDIT (DAY 180) — analisis estatico + taint especifico de aRGus
# ============================================================================
.PHONY: audit audit-static audit-taint audit-tools audit-semgrep audit-clang-tidy-instalar audit-clang-tidy

# [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisiones de Alonso DAY352): make audit en el EMECAS, justo tras
# test-all (el build de production lo deja bootstrap), con sus instalaciones antes: audit-semgrep y
# audit-clang-tidy-instalar. Toda llamada al defender, con su nombre y con tiempo límite (scripts/emecas/con_limite.pl:
# al vencer mata la llamada entera y sale con 142): las largas, con argus_audit_llamada_limite_s de all.yml; las cortas,
# con argus_lab_llamada_vm_limite_s. Los lee y valida scripts/emecas/lab_comun.rb, que deja en la salida el valor
# aplicado y de dónde sale. Variables recursivas (=): se leen al usarse, no en cada make. Lo prueba make
# test-audit-limites.
AUDIT_ALL_YML ?= ansible/inventory/group_vars/all.yml
AUDIT_LIMITE_CORTA_S = $(shell ruby scripts/emecas/lab_comun.rb limite $(AUDIT_ALL_YML))
AUDIT_LIMITE_LARGA_S = $(shell ruby scripts/emecas/lab_comun.rb audit-limite $(AUDIT_ALL_YML))
EN_DEFENDER_CORTA = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_CORTA_S) vagrant ssh defender -c
EN_DEFENDER = perl scripts/emecas/con_limite.pl $(AUDIT_LIMITE_LARGA_S) vagrant ssh defender -c

# [CPPCHECK-TODO-REPO-D349] cppcheck, como semgrep, sobre TODO el repo (los ficheros trackeados, copiados al disco del
# defender; sobre /vagrant, vboxsf). Antes, solo AUDIT_DIRS (118 de 466 ficheros C/C++, medido DAY346). Medido DAY349
# sobre todo el repo con los flags de siempre: 7 [error] con cppcheck 2.10 (el del defender) y 8 con 2.13, ninguno del
# codigo de produccion: dos ficheros muertos (borrados), tres TEST_F (--library=googletest), un .pb.h generado (fuera:
# protobuf/), una macro de libbpf (contrib/audit/argus.cfg) y un falso positivo (plugin_test_message.cpp, con snprintf).
# El kernel eBPF (sniffer/src/kernel) sigue fuera: C de BPF con sus macros (SEC...), lo cubre el verificador del kernel.
CPPCHECK_COPIA := /tmp/argus-cppcheck-copia
CPPCHECK_FLAGS := --enable=warning,performance,portability --inline-suppr --suppress=missingInclude \
                  --suppress=unmatchedSuppression --library=googletest --library=contrib/audit/argus.cfg \
                  -i sniffer/src/kernel -i protobuf -i third_party -i dist -i experiments --std=c++20 --quiet -j 2

# [SEMGREP-D340] semgrep va en su venv del defender, desde provisioning/semgrep/requirements.txt (el cierre entero, con
# --require-hashes --no-deps); si ya está, no baja nada. Fuera de la provisión base; en el EMECAS desde DAY352 (paso
# audit-semgrep). Lo prueba make test-semgrep-instalar.
SEMGREP_VENV := /opt/argus/semgrep
SEMGREP_REGLAS := /opt/argus/semgrep-reglas

# [SEMGREP-REGLAS-D346] y las reglas de C de los mantenedores (semgrep-rules), en el commit de
# provisioning/semgrep-reglas/COMMIT, en $(SEMGREP_REGLAS); si ya están en ese commit, no baja nada.
audit-semgrep:
	@$(EN_DEFENDER) "sudo SG_VENV=$(SEMGREP_VENV) bash /vagrant/scripts/terceros/semgrep_instalar.sh"
	@$(EN_DEFENDER) "sudo bash /vagrant/scripts/terceros/semgrep_reglas_instalar.sh"

# [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: clang-tidy del repositorio de Debian del lab, en las versiones de
# provisioning/clang-tidy/PAQUETES y en hold; si ya están, no baja nada. Como semgrep, fuera de la provisión base
# (decisión de Alonso DAY350); en el EMECAS desde DAY352 (paso audit-clang-tidy-instalar). Lo prueba make
# test-clang-tidy-instalar.
audit-clang-tidy-instalar:
	@$(EN_DEFENDER) "sudo bash /vagrant/scripts/terceros/clang_tidy_instalar.sh"

# [CLANG-TIDY-D350] DEBT-AUDIT-CLANG-TIDY-001: clang-tidy sobre los componentes de contrib/audit/clang-tidy-componentes
# (sus compile_commands.json, de make pipeline-build), con los checks del .clang-tidy de la raíz, sobre una copia en el
# disco del defender. Falla con un aviso del analyzer o con una unidad fallida sin diagnóstico; el resto, contado y
# listado. Fuera lo generado (unidades dentro de un build y protobuf/). Medido DAY350: ~10 min de reloj con J=6.
# Necesita make audit-clang-tidy-instalar y make pipeline-build. Lo prueba make test-clang-tidy-auditar.
audit-clang-tidy:
	@$(EN_DEFENDER) "bash /vagrant/contrib/audit/clang_tidy_auditar.sh"

audit-tools:
	echo "🔧 Verificando herramientas de auditoria en el guest..."
	$(EN_DEFENDER_CORTA) "command -v cppcheck >/dev/null 2>&1" || { echo "❌ cppcheck ausente. Re-provisiona: vagrant provision defender"; exit 1; }
	$(EN_DEFENDER_CORTA) "test -x $(SEMGREP_VENV)/bin/semgrep" || { echo "❌ semgrep ausente en $(SEMGREP_VENV). Instálalo: make audit-semgrep"; exit 1; }
	$(EN_DEFENDER_CORTA) "test -d $(SEMGREP_REGLAS)/c" || { echo "❌ reglas de C ausentes en $(SEMGREP_REGLAS). Instálalas: make audit-semgrep"; exit 1; }
	echo "✅ cppcheck + semgrep disponibles"

audit-static: audit-tools
	echo ""
	echo "🔬 AUDIT (1/2) — cppcheck (analisis estatico C++)"
	$(EN_DEFENDER) "rm -rf $(CPPCHECK_COPIA) && mkdir -p $(CPPCHECK_COPIA) && cd /vagrant && git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C $(CPPCHECK_COPIA)" || (echo "❌ AUDIT-STATIC: no se pudo copiar el repo a $(CPPCHECK_COPIA)"; exit 1)
	$(EN_DEFENDER) "cd $(CPPCHECK_COPIA) && cppcheck --version && cppcheck $(CPPCHECK_FLAGS) --template='{file}:{line}: [{severity}] {id}: {message}' . 2>/tmp/argus-cppcheck.txt; rm -rf $(CPPCHECK_COPIA); cat /tmp/argus-cppcheck.txt; if grep -q '\[error\]' /tmp/argus-cppcheck.txt; then echo ''; echo '❌ AUDIT-STATIC: cppcheck encontro errores [error]'; exit 1; else WARN=\$$(grep -cE '\[(performance|portability|warning)\]' /tmp/argus-cppcheck.txt); echo ''; echo \"✅ cppcheck (todo el repo): sin [error] (\$$WARN aviso(s) no-bloqueante(s))\"; fi"

# [AUDIT-TAINT-D346] semgrep sobre TODO el repo: los ficheros trackeados (con los cambios aún sin commitear; uno nuevo
# sin git add no entra), copiados al disco del defender. Medido DAY346: sobre /vagrant (vboxsf) no terminaba en 900 s;
# sobre la copia, 10,5 s y los mismos 318 ficheros que fuera del lab. Esa era la causa de DEBT-SEMGREP-CPP-HANG-001
# (DAY181, medido también sobre /vagrant). Reglas: las nuestras (argus-taint.yml) y las de C de los mantenedores en el
# commit fijado (make audit-semgrep); antes, p/c del registro, sin fijar, y solo sobre AUDIT_DIRS. --metrics off: nada
# sale hacia semgrep.dev.
AUDIT_COPIA := /tmp/argus-audit-copia
SEMGREP_SCAN := $(SEMGREP_VENV)/bin/semgrep scan --metrics off --error --quiet --exclude third_party --exclude dist --exclude experiments
audit-taint: audit-tools
	echo ""
	echo "🛡️  AUDIT (2/2) — semgrep sobre todo el repo (copia en el disco del defender)"
	$(EN_DEFENDER) "rm -rf $(AUDIT_COPIA) && mkdir -p $(AUDIT_COPIA) && cd /vagrant && git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C $(AUDIT_COPIA)" || (echo "❌ AUDIT-TAINT: no se pudo copiar el repo a $(AUDIT_COPIA)"; exit 1)
	echo "── [a] reglas aRGus (H-1 Cypher / H-2 command injection) ──"
	$(EN_DEFENDER) "cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config contrib/audit/argus-taint.yml ." && echo "✅ reglas aRGus: limpio" || (echo ""; echo "❌ AUDIT-TAINT: regla custom disparada (inyeccion potencial)"; exit 1)
	echo "── [b] reglas de C de semgrep-rules (commit de provisioning/semgrep-reglas/COMMIT) ──"
	$(EN_DEFENDER) "cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config $(SEMGREP_REGLAS)/c ." && echo "✅ reglas de C: limpio" || (echo ""; echo "❌ AUDIT-TAINT: hallazgo en las reglas de C"; exit 1)
	$(EN_DEFENDER_CORTA) "rm -rf $(AUDIT_COPIA)"

audit: audit-static audit-taint audit-clang-tidy
	echo ""
	echo "✅ AUDIT COMPLETO — sin hallazgos de severidad ERROR"
	echo "   medir, no votar: este gate mide; el Consejo decide el diseno."
