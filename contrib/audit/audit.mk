# ============================================================================
# SECURITY AUDIT (DAY 180) — analisis estatico + taint especifico de aRGus
# ============================================================================
.PHONY: audit audit-static audit-taint audit-tools audit-semgrep

AUDIT_DIRS := sniffer/src ml-detector/src firewall-acl-agent/src \
              etcd-server/src correlation-engine/src crypto-transport \
              plugin-loader libs

# [SEMGREP-D340] semgrep va en su venv del defender, desde provisioning/semgrep/requirements.txt (el cierre entero, con
# --require-hashes --no-deps); si ya está, no baja nada. Opcional, fuera del EMECAS. Lo prueba make test-semgrep-instalar.
SEMGREP_VENV := /opt/argus/semgrep
SEMGREP_REGLAS := /opt/argus/semgrep-reglas

# [SEMGREP-REGLAS-D346] y las reglas de C de los mantenedores (semgrep-rules), en el commit de
# provisioning/semgrep-reglas/COMMIT, en $(SEMGREP_REGLAS); si ya están en ese commit, no baja nada.
audit-semgrep:
	@vagrant ssh defender -c "sudo SG_VENV=$(SEMGREP_VENV) bash /vagrant/scripts/terceros/semgrep_instalar.sh"
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/terceros/semgrep_reglas_instalar.sh"

audit-tools:
	echo "🔧 Verificando herramientas de auditoria en el guest..."
	vagrant ssh -c "command -v cppcheck >/dev/null 2>&1" || { echo "❌ cppcheck ausente. Re-provisiona: vagrant provision defender"; exit 1; }
	vagrant ssh -c "test -x $(SEMGREP_VENV)/bin/semgrep" || { echo "❌ semgrep ausente en $(SEMGREP_VENV). Instálalo: make audit-semgrep"; exit 1; }
	vagrant ssh -c "test -d $(SEMGREP_REGLAS)/c" || { echo "❌ reglas de C ausentes en $(SEMGREP_REGLAS). Instálalas: make audit-semgrep"; exit 1; }
	echo "✅ cppcheck + semgrep disponibles"

audit-static: audit-tools
	echo ""
	echo "🔬 AUDIT (1/2) — cppcheck (analisis estatico C++)"
	vagrant ssh -c "cd /vagrant && cppcheck --enable=warning,performance,portability --inline-suppr --suppress=missingInclude --suppress=unmatchedSuppression -i sniffer/src/kernel --std=c++20 --quiet --template='{file}:{line}: [{severity}] {message}' $(AUDIT_DIRS) 2>/tmp/argus-cppcheck.txt; cat /tmp/argus-cppcheck.txt; if grep -q '\[error\]' /tmp/argus-cppcheck.txt; then echo ''; echo '❌ AUDIT-STATIC: cppcheck encontro errores [error]'; exit 1; else WARN=\$$(grep -cE '\[(performance|portability|warning)\]' /tmp/argus-cppcheck.txt); echo ''; echo \"✅ cppcheck: sin [error] (\$$WARN aviso(s) no-bloqueante(s))\"; fi"

# [AUDIT-TAINT-D346] semgrep sobre TODO el repo: los ficheros trackeados (con los cambios aún sin commitear; uno nuevo
# sin git add no entra), copiados al disco del defender. Medido DAY346: sobre /vagrant (vboxsf) no terminaba en 900 s;
# sobre la copia, 10,5 s y los mismos 318 ficheros que fuera del lab. Esa era la causa de DEBT-SEMGREP-CPP-HANG-001
# (DAY181, medido también sobre /vagrant). Reglas: las nuestras (argus-taint.yml) y las de C de los mantenedores en el
# commit fijado (make audit-semgrep); antes, p/c del registro, sin fijar, y solo sobre AUDIT_DIRS. --metrics off: nada
# sale hacia semgrep.dev. AUDIT_DIRS queda para cppcheck.
AUDIT_COPIA := /tmp/argus-audit-copia
SEMGREP_SCAN := $(SEMGREP_VENV)/bin/semgrep scan --metrics off --error --quiet --exclude third_party --exclude dist --exclude experiments
audit-taint: audit-tools
	echo ""
	echo "🛡️  AUDIT (2/2) — semgrep sobre todo el repo (copia en el disco del defender)"
	vagrant ssh -c "rm -rf $(AUDIT_COPIA) && mkdir -p $(AUDIT_COPIA) && cd /vagrant && git ls-files -z | tar --null --ignore-failed-read -T - -cf - | tar -xf - -C $(AUDIT_COPIA)" || (echo "❌ AUDIT-TAINT: no se pudo copiar el repo a $(AUDIT_COPIA)"; exit 1)
	echo "── [a] reglas aRGus (H-1 Cypher / H-2 command injection) ──"
	vagrant ssh -c "cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config contrib/audit/argus-taint.yml ." && echo "✅ reglas aRGus: limpio" || (echo ""; echo "❌ AUDIT-TAINT: regla custom disparada (inyeccion potencial)"; exit 1)
	echo "── [b] reglas de C de semgrep-rules (commit de provisioning/semgrep-reglas/COMMIT) ──"
	vagrant ssh -c "cd $(AUDIT_COPIA) && $(SEMGREP_SCAN) --config $(SEMGREP_REGLAS)/c ." && echo "✅ reglas de C: limpio" || (echo ""; echo "❌ AUDIT-TAINT: hallazgo en las reglas de C"; exit 1)
	vagrant ssh -c "rm -rf $(AUDIT_COPIA)"

audit: audit-static audit-taint
	echo ""
	echo "✅ AUDIT COMPLETO — sin hallazgos de severidad ERROR"
	echo "   medir, no votar: este gate mide; el Consejo decide el diseno."
