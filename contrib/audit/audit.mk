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
	echo "✅ cppcheck + semgrep disponibles"

audit-static: audit-tools
	echo ""
	echo "🔬 AUDIT (1/2) — cppcheck (analisis estatico C++)"
	vagrant ssh -c "cd /vagrant && cppcheck --enable=warning,performance,portability --inline-suppr --suppress=missingInclude --suppress=unmatchedSuppression -i sniffer/src/kernel --std=c++20 --quiet --template='{file}:{line}: [{severity}] {message}' $(AUDIT_DIRS) 2>/tmp/argus-cppcheck.txt; cat /tmp/argus-cppcheck.txt; if grep -q '\[error\]' /tmp/argus-cppcheck.txt; then echo ''; echo '❌ AUDIT-STATIC: cppcheck encontro errores [error]'; exit 1; else WARN=\$$(grep -cE '\[(performance|portability|warning)\]' /tmp/argus-cppcheck.txt); echo ''; echo \"✅ cppcheck: sin [error] (\$$WARN aviso(s) no-bloqueante(s))\"; fi"

# ⚠️  DEBT-SEMGREP-CPP-HANG-001: semgrep-core se cuelga sobre el arbol C++ completo
#     (no ficheros sueltos; NO es memoria, 5.6GB libres). Reglas custom validadas
#     OK sobre ficheros individuales. NO usar como gate hasta resolver el debt.
audit-taint: audit-tools
	echo ""
	echo "🛡️  AUDIT (2/2) — semgrep (taint: shell + Cypher)"
	echo "── [a] reglas custom aRGus (H-1 Cypher / H-2 command injection) ──"
	vagrant ssh -c "cd /vagrant && $(SEMGREP_VENV)/bin/semgrep scan --error --quiet --config contrib/audit/argus-taint.yml $(AUDIT_DIRS)" && echo "✅ reglas aRGus: limpio" || (echo ""; echo "❌ AUDIT-TAINT: regla custom disparada (inyeccion potencial)"; exit 1)
	echo "── [b] ruleset estandar C (semgrep p/c) ──"
	vagrant ssh -c "cd /vagrant && $(SEMGREP_VENV)/bin/semgrep scan --error --quiet --config p/c --exclude third_party --exclude dist --exclude experiments $(AUDIT_DIRS)" && echo "✅ semgrep p/c: limpio" || (echo ""; echo "❌ AUDIT-TAINT: hallazgo en ruleset estandar p/c"; exit 1)

audit: audit-static audit-taint
	echo ""
	echo "✅ AUDIT COMPLETO — sin hallazgos de severidad ERROR"
	echo "   medir, no votar: este gate mide; el Consejo decide el diseno."
