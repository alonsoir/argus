.PHONY: help status
.PHONY: up halt destroy ssh
.PHONY: proto proto-unified proto-verify sniffer detector firewall all rebuild
.PHONY: sniffer-build sniffer-clean sniffer-package sniffer-install
.PHONY: detector-build detector-clean
.PHONY: firewall-build firewall-clean
.PHONY: run-sniffer run-detector run-firewall
.PHONY: logs-sniffer logs-detector logs-firewall logs-lab
.PHONY: run-lab-dev kill-lab status-lab
.PHONY: run-lab-dev-day23 kill-lab-day23 status-lab-day23
.PHONY: kill-all check-ports restart
.PHONY: clean clean-libs clean-components clean-all distclean test test-libs test-components test-all dev-setup schema-update parquet-convert test-parquet deploy-configs deploy-configs-prod test-alert-client
.PHONY: build-unified rebuild-unified quick-fix dev-setup-unified
.PHONY: check-libbpf verify-bpf-maps diagnose-bpf
.PHONY: test-replay-small test-replay-neris test-replay-big test-replay-neris-x86-ebpf test-replay-neris-x86-libpcap experiment-suricata-up experiment-suricata-down experiment-suricata-run experiment-suricata-results experiment-suricata-status
.PHONY: monitor-day13-tmux logs-dual-score logs-dual-score-live extract-dual-scores
.PHONY: test-integration-day13 test-integration-day13-tmux test-dual-score-quick
.PHONY: clean-day13-logs stats-dual-score
.PHONY: analyze-dual-scores test-analyze-workflow test-day13-full quick-analyze
.PHONY: quick-lab-test detector-debug
.PHONY: etcd-client-build etcd-client-clean etcd-client-test
.PHONY: verify-etcd-linkage verify-encryption verify-pipeline-config verify-all
.PHONY: monitor-day23-tmux
.PHONY: test-day23-full test-day23-stress
.PHONY: day23
.PHONY: tools-build tools-clean
.PHONY: crypto-transport-build crypto-transport-clean crypto-transport-test
.PHONY: plugin-loader-build plugin-loader-clean plugin-loader-test
.PHONY: plugin-hello-build plugin-hello-clean validate-prod-configs
.PHONY: correlation-engine-smoke correlation-engine-smoke-matrix
# DEBT-HELLO-001 (PHASE 3, DAY 115)
# Falla si algún JSON de producción referencia libplugin_hello.
# Ejecutar antes de pipeline-start en CI/CD (TEST-PROVISION-1).
validate-prod-configs:
	@echo "🔍 Validando que libplugin_hello NO está en configs de producción..."
	@if vagrant ssh -c "grep -rl --include='*.json' 'libplugin_hello' \
	    /vagrant/sniffer/config/ \
	    /vagrant/firewall-acl-agent/config/ \
	    /vagrant/ml-detector/config/ \
	    /vagrant/etcd-server/config/ 2>/dev/null" 2>/dev/null | grep -v '.backup'; then \
		echo ""; \
		echo "❌ DEBT-HELLO-001: libplugin_hello encontrado en configs de producción"; \
		echo "   Ejecuta: python3 tools/debt_hello_001.py para limpiar"; \
		exit 1; \
	fi
	@echo "✅ validate-prod-configs: libplugin_hello ausente en todos los configs"


.PHONY: etcd-server etcd-server-build etcd-server-clean etcd-server-start etcd-server-stop
.PHONY: etcd-server-status pipeline-start pipeline-stop pipeline-status
.PHONY: test-hardening test-hardening-build test-hardening-run
.PHONY: tsan-all tsan-quick tsan-clean tsan-summary tsan-status
.PHONY: etcd-server-status pipeline-start pipeline-stop pipeline-status
.PHONY: ml-detector-start firewall-start sniffer-start sniffer-libpcap-start
.PHONY: etcd-server-start dev-setup-tools pipeline-health
.PHONY: provision provision-status provision-check provision-reprovision test-provision-1 test-invariant-seed
.PHONY: seed-client-build seed-client-test seed-client-clean seed-client-rebuild

# ============================================================================
# ML Defender Pipeline - Master Makefile
# Single Source of Truth for Build Configurations
# ============================================================================
# Run from macOS - Commands execute in VM via vagrant ssh -c
# Day 57+ - Refactored for coherent clean/test/verify workflow
# ============================================================================

# ============================================================================
# BUILD PROFILES - SINGLE SOURCE OF TRUTH
# ============================================================================
# All compiler flags are defined HERE and ONLY here.
# CMakeLists.txt files MUST NOT hardcode any -O, -g, or -fsanitize flags.
# ============================================================================

# Base flags (always applied)
CXX_STD := -std=c++20
CXX_WARNINGS := -Wall -Wextra -Wpedantic -Werror
C_STD := -std=c11

# Profile-specific flags
PROFILE_PRODUCTION_CXX := -O3 -march=native -DNDEBUG -flto -fno-omit-frame-pointer
PROFILE_PRODUCTION_C   := -O3 -march=native -DNDEBUG -flto -fno-omit-frame-pointer

PROFILE_DEBUG_CXX := -g -O0 -fno-omit-frame-pointer -DDEBUG
PROFILE_DEBUG_C   := -g -O0 -fno-omit-frame-pointer -DDEBUG

PROFILE_TSAN_CXX := -fsanitize=thread -g -O1 -fno-omit-frame-pointer -DTSAN_ENABLED
PROFILE_TSAN_C   := -fsanitize=thread -g -O1 -fno-omit-frame-pointer -DTSAN_ENABLED
PROFILE_TSAN_LD  := -fsanitize=thread

PROFILE_ASAN_CXX := -fsanitize=address -fsanitize=undefined -g -O1 -fno-omit-frame-pointer -DASAN_ENABLED
PROFILE_ASAN_C   := -fsanitize=address -fsanitize=undefined -g -O1 -fno-omit-frame-pointer -DASAN_ENABLED
PROFILE_ASAN_LD  := -fsanitize=address -fsanitize=undefined

# Combined flags per profile
CMAKE_FLAGS_PRODUCTION := -DCMAKE_BUILD_TYPE=Release \
                          -DCMAKE_CXX_FLAGS="$(CXX_STD) $(CXX_WARNINGS) $(PROFILE_PRODUCTION_CXX)" \
                          -DCMAKE_C_FLAGS="$(C_STD) $(PROFILE_PRODUCTION_C)"

CMAKE_FLAGS_DEBUG := -DCMAKE_BUILD_TYPE=Debug \
                     -DCMAKE_CXX_FLAGS="$(CXX_STD) $(CXX_WARNINGS) $(PROFILE_DEBUG_CXX)" \
                     -DCMAKE_C_FLAGS="$(C_STD) $(PROFILE_DEBUG_C)"

CMAKE_FLAGS_TSAN := -DCMAKE_BUILD_TYPE=RelWithDebInfo \
                    -DCMAKE_CXX_FLAGS="$(CXX_STD) $(CXX_WARNINGS) $(PROFILE_TSAN_CXX)" \
                    -DCMAKE_C_FLAGS="$(C_STD) $(PROFILE_TSAN_C)" \
                    -DCMAKE_EXE_LINKER_FLAGS="$(PROFILE_TSAN_LD)" \
                    -DCMAKE_SHARED_LINKER_FLAGS="$(PROFILE_TSAN_LD)"

CMAKE_FLAGS_ASAN := -DCMAKE_BUILD_TYPE=RelWithDebInfo \
                    -DCMAKE_CXX_FLAGS="$(CXX_STD) $(CXX_WARNINGS) $(PROFILE_ASAN_CXX)" \
                    -DCMAKE_C_FLAGS="$(C_STD) $(PROFILE_ASAN_C)" \
                    -DCMAKE_EXE_LINKER_FLAGS="$(PROFILE_ASAN_LD)" \
                    -DCMAKE_SHARED_LINKER_FLAGS="$(PROFILE_ASAN_LD)"

# Default profile (can be overridden: make PROFILE=tsan all)
# [ARGUS-PROFILE-D303] defecto production (decision de Alonso DAY303: compilar y probar siempre en
# produccion). Debug, tsan y asan siguen disponibles con PROFILE=... explicito.
PROFILE ?= production
CMAKE_FLAGS := $(CMAKE_FLAGS_$(shell echo $(PROFILE) | tr a-z A-Z))
VERBOSE ?=
FORCE_ALL_HEADS ?=
# ============================================================================
# COMPONENT BUILD DIRECTORIES (Profile-specific)
# ============================================================================
SNIFFER_BUILD_DIR       := /vagrant/sniffer/build-$(PROFILE)
ML_DETECTOR_BUILD_DIR   := /vagrant/ml-detector/build-$(PROFILE)
FIREWALL_BUILD_DIR      := /vagrant/firewall-acl-agent/build-$(PROFILE)
ETCD_SERVER_BUILD_DIR   := /vagrant/etcd-server/build-$(PROFILE)
TOOLS_BUILD_DIR         := /vagrant/tools/build-$(PROFILE)

# Libraries (always release, no sanitizers)
CRYPTO_TRANSPORT_BUILD_DIR := /vagrant/crypto-transport/build
ETCD_CLIENT_BUILD_DIR      := /vagrant/etcd-client/build
PLUGIN_LOADER_BUILD_DIR    := /vagrant/plugin-loader/build

# Legacy compatibility (for existing scripts that reference /vagrant/component/build)
SNIFFER_LEGACY_LINK       := /vagrant/sniffer/build
ML_DETECTOR_LEGACY_LINK   := /vagrant/ml-detector/build
FIREWALL_LEGACY_LINK      := /vagrant/firewall-acl-agent/build
ETCD_SERVER_LEGACY_LINK   := /vagrant/etcd-server/build
TOOLS_LEGACY_LINK         := /vagrant/tools/build

# ============================================================================
# HELP
# ============================================================================

help:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ML Defender Pipeline - Master Makefile (Day 57+)         ║"
	@echo "║  Single Source of Truth - Build Profile System            ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "📋 Build Profiles (PROFILE=name):"
	@echo "  debug       - Debug symbols (-g -O0) — depuracion a mano (PROFILE=debug)"
	@echo "  production  - Optimized (-O3, LTO, march=native) [DEFAULT] — ODR check + benchmarks FEDER"
	@echo "  tsan        - ThreadSanitizer (-fsanitize=thread) — race conditions"
	@echo "  asan        - AddressSanitizer (-fsanitize=address,undefined) — memory errors + UB"
	@echo "  NOTE: PROFILE=production activa -flto → ODR verification cross-module (P0 bloqueante)"
	@echo ""
	@echo "Usage: make [PROFILE=<profile>] <target>"
	@echo "  Example: make PROFILE=tsan all"
	@echo "  Example: make PROFILE=production sniffer"
	@echo ""
	@echo "🏗️  Build Commands (Dependencies handled automatically):"
	@echo "  make all             - Build EVERYTHING (proto → libs → components)"
	@echo "  make proto           - Regenerate protobuf"
	@echo "  make crypto-transport-build - Build crypto-transport library"
	@echo "  make etcd-client-build     - Build etcd-client library"
	@echo "  make plugin-loader-build   - Build plugin-loader library (ADR-012)"
	@echo "  make sniffer         - Build sniffer (Variant A, eBPF/XDP)"
	@echo "  make sniffer-libpcap - Build sniffer (Variant B, libpcap)"
	@echo "  make ml-detector     - Build ML detector"
	@echo "  make firewall        - Build firewall agent"
	@echo "  make etcd-server     - Build etcd server"
	@echo "  make tools           - Build tools"
	@echo ""
	@echo "🧹 Clean Commands (NEW - Day 57):"
	@echo "  make clean           - Clean components (current profile)"
	@echo "  make clean-libs      - Clean libraries (crypto-transport, etcd-client)"
	@echo "  make clean-components - Same as 'clean'"
	@echo "  make clean-all       - Clean EVERYTHING (legacy + profiles + libs)"
	@echo "  make distclean       - Nuclear clean (clean-all + protobuf)"
	@echo ""
	@echo "  Note: clean-all removes BOTH legacy build/ and build-PROFILE/"
	@echo ""
	@echo "🧪 Test Commands (NEW - Day 57):"
	@echo "  make test            - Run ALL tests (libs + components)"
	@echo "  make test-libs       - Run library tests only"
	@echo "  make test-components - Run component tests only"
	@echo ""
	@echo "✅ Verification Commands (NEW - Day 57):"
	@echo "  make verify-all      - Run ALL verifications post-build"
	@echo "  make verify-etcd-linkage  - Check etcd-client linkage"
	@echo "  make verify-encryption    - Check encryption configs"
	@echo ""
	@echo "🔧 TSAN Validation (Day 48 Phase 0):"
	@echo "  make tsan-all        - Full TSAN validation"
	@echo "  make tsan-quick      - Quick TSAN check"
	@echo "  make tsan-summary    - View TSAN report"
	@echo ""
	@echo "🚀 Run & Test:"
	@echo "  make run-lab-dev     - Start full lab"
	@echo "  make status-lab      - Check lab status"
	@echo "  make test-replay-small - Replay test dataset"
	@echo ""
	@echo "📊 Current Profile: $(PROFILE)"
	@echo "   Component builds: build-$(PROFILE)/"
	@echo "   Libraries: build/ (always release)"
	@echo ""
	@echo "VM Management:"
	@echo "  make up              - Start VM"
	@echo "  make halt            - Stop VM"
	@echo "  make ssh             - SSH into VM"
	@echo "  make status          - VM + libbpf status"
	@echo ""
	@echo "🏛️  Via Appia Quality: Piano piano - stone by stone"

# ============================================================================
# VM Management
# ============================================================================
.PHONY: bootstrap bootstrap-x86-ebpf bootstrap-x86-libpcap pipeline-start-x86-libpcap
# ============================================================================
# DEBT-BOOTSTRAP-001 + DEBT-INFRA-VERIFY-001/002 — DAY 120
# ============================================================================

.PHONY: check-system-deps check-build-artifacts post-up-verify

bootstrap: bootstrap-x86-ebpf

bootstrap-x86-ebpf:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🚀 aRGus NDR — Bootstrap x86 Variant A (eBPF/XDP)        ║"
	@echo "║  Ejecutar tras: git clone && make up                      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo "[1/8] Verificando entorno post-up..."
	@$(MAKE) post-up-verify
	@echo "[2/8] Verificando dependencias del sistema..."
	@$(MAKE) check-system-deps
	@echo "[3/8] Activando perfil de build..."
	@$(MAKE) set-build-profile
	@echo "[4/8] Instalando systemd units..."
	@$(MAKE) install-systemd-units
	@echo "[4b/8] Clave pública del manifiesto de protegidos (Vault transit de la VM etcd) al defender..."
	@$(MAKE) protegidos-pubkey  # [PROTEGIDOS-PUBKEY-D318] antes de compilar: sin ella el firewall no compila (8e.1)
	@echo "[5/8] Compilando pipeline (incluye pubkey runtime + plugin-test-message)..."
	@$(MAKE) pipeline-build
	@$(MAKE) check-build-artifacts
	@echo "[6b/8] Firmando plugins..."
	@$(MAKE) sign-plugins
	@echo "[6c/8] Desplegando el etcd-server en la VM etcd (binario, configuración, servicio)..."
	@$(MAKE) etcd-vm-deploy  # [ETCD-VM-D317] antes de pipeline-start: los componentes encuentran el etcd-server sano
	@echo "[6d/8] Manifiesto de protegidos: versión 1 desde la plantilla del lab, si no hay ninguno publicado..."
	@$(MAKE) protegidos-bootstrap  # [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5: antes de pipeline-start (el candado lo pide)
	@echo "[7/8] Verificando provisioning..."
	@$(MAKE) test-provision-1
	@echo "[8/8] Arrancando pipeline (Variant A — eBPF/XDP)..."
	@$(MAKE) pipeline-start
	@$(MAKE) pipeline-status
	@$(MAKE) plugin-integ-test
	@vagrant ssh defender -c "tmux has-session -t sniffer 2>/dev/null" || (echo "\n❌ Bootstrap FAILED — sniffer STOPPED (DEBT-BOOTSTRAP-SNIFFER-VERIFY-001)" && exit 1)
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Bootstrap x86 eBPF completado — 4/4 RUNNING           ║"
	@echo "║  Sniffer activo: Variant A (eBPF/XDP)                     ║"
	@echo "║  Siguiente: make test-all                                  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

bootstrap-x86-libpcap:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🚀 aRGus NDR — Bootstrap x86 Variant B (libpcap)         ║"
	@echo "║  Ejecutar tras: git clone && make up                      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo "[1/8] Verificando entorno post-up..."
	@$(MAKE) post-up-verify
	@echo "[2/8] Verificando dependencias del sistema..."
	@$(MAKE) check-system-deps
	@echo "[3/8] Activando perfil de build..."
	@$(MAKE) set-build-profile
	@echo "[4/8] Instalando systemd units..."
	@$(MAKE) install-systemd-units
	@echo "[4b/8] Clave pública del manifiesto de protegidos (Vault transit de la VM etcd) al defender..."
	@$(MAKE) protegidos-pubkey  # [PROTEGIDOS-PUBKEY-D318] antes de compilar: sin ella el firewall no compila (8e.1)
	@echo "[5/8] Compilando pipeline (incluye Variant B sniffer-libpcap)..."
	@$(MAKE) pipeline-build
	@$(MAKE) sniffer-libpcap
	@$(MAKE) check-build-artifacts
	@echo "[6b/8] Firmando plugins..."
	@$(MAKE) sign-plugins
	@echo "[6c/8] Desplegando el etcd-server en la VM etcd (binario, configuración, servicio)..."
	@$(MAKE) etcd-vm-deploy  # [ETCD-VM-D317] antes de pipeline-start: los componentes encuentran el etcd-server sano
	@echo "[6d/8] Manifiesto de protegidos: versión 1 desde la plantilla del lab, si no hay ninguno publicado..."
	@$(MAKE) protegidos-bootstrap  # [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5: antes de pipeline-start (el candado lo pide)
	@echo "[7/8] Verificando provisioning..."
	@$(MAKE) test-provision-1
	@echo "[8/8] Arrancando pipeline (Variant B — libpcap)..."
	@$(MAKE) pipeline-start-x86-libpcap
	@$(MAKE) pipeline-status
	@$(MAKE) plugin-integ-test
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Bootstrap x86 libpcap completado — 4/4 RUNNING        ║"
	@echo "║  Sniffer activo: Variant B (libpcap)                      ║"
	@echo "║  Siguiente: make test-all                                  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# [TERCEROS-SODIUM-D331] versión de libsodium: la de provisioning/libsodium/VERSION (un único lugar)
SODIUM_VERSION := $(shell tr -d '[:space:]' < provisioning/libsodium/VERSION)

check-system-deps:
	@echo "🔍 Verificando dependencias del sistema..."
	@vagrant ssh -c "command -v xxd >/dev/null || { echo '❌ xxd missing'; exit 1; }"
	@vagrant ssh -c "command -v tmux >/dev/null || { echo '❌ tmux missing'; exit 1; }"
	@vagrant ssh -c "pkg-config --modversion libsodium 2>/dev/null | grep -qxF '$(SODIUM_VERSION)' || { echo '❌ libsodium $(SODIUM_VERSION) missing (provisioning/libsodium/VERSION)'; exit 1; }"
	@vagrant ssh -c "test -f /usr/local/lib/libcrypto_transport.so || { echo '❌ libcrypto_transport.so missing'; exit 1; }"
	@vagrant ssh -c "test -f /usr/sbin/nft || { echo '❌ nftables missing'; exit 1; }"
	@echo "✅ Todas las dependencias del sistema presentes"

check-build-artifacts:
	@echo "🔍 Verificando artefactos de build..."
	@vagrant ssh -c "test -f /usr/local/bin/argus-network-isolate || { echo '❌ argus-network-isolate missing'; exit 1; }"
	@echo "✅ Artefactos de build presentes"

post-up-verify:
	@echo "🔍 Verificando entorno post-up..."
	@$(MAKE) check-system-deps
	@vagrant ssh -c "test -d /usr/lib/ml-defender/plugins || { echo '❌ plugins dir missing'; exit 1; }"
	@vagrant ssh -c "test -f /etc/ml-defender/plugins/plugin_signing.pk || { echo '❌ plugin_signing.pk missing'; exit 1; }"
	@vagrant ssh -c "sudo find /etc/ml-defender -name 'seed.bin' | wc -l | tr -d ' ' | grep -q '^4$$' || { echo '❌ seeds missing (esperados 4)'; exit 1; }"
	@echo "✅ Entorno post-up verificado"

# [LAB-CLOCK-STEP-D296] Alinea los relojes del lab tras suspender el Mac: makestep en defender y DESPUES en client
# (el client toma la hora del defender). Verifica DENTRO de cada VM con chronyc waitsync: desfase menor que
# LAB_CLOCK_MAX_OFFSET_S en LAB_CLOCK_WAIT_TRIES intentos de 1 s, o falla con el nombre de la VM.
# Un solo vagrant ssh por VM (~14 s cada uno); comparar relojes con date por vagrant ssh no sirve.
LAB_CLOCK_MAX_OFFSET_S ?= 0.001
LAB_CLOCK_WAIT_TRIES ?= 30
# [LAB-NTP-SENSORES-D323] VMs que se alinean con el defender, después de él. Por defecto solo el client (el uso de
# siempre, con 3 VMs arriba); mitre-check pasa las de su corrida (client suricata zeek): un solo reloj para el grafo.
LAB_CLOCK_VMS ?= client
.PHONY: lab-clock-step
lab-clock-step:
	@echo "[LAB-CLOCK-STEP] defender: makestep + waitsync"
	@vagrant ssh defender -c 'sudo chronyc makestep >/dev/null; chronyc waitsync $(LAB_CLOCK_WAIT_TRIES) $(LAB_CLOCK_MAX_OFFSET_S) 0 1 >/dev/null; rc=$$?; chronyc -n tracking | grep -E "Reference ID|System time"; if [ $$rc -ne 0 ]; then echo "[LAB-CLOCK-STEP] FALLO defender: desfase >= $(LAB_CLOCK_MAX_OFFSET_S) s tras $(LAB_CLOCK_WAIT_TRIES) s"; exit 1; fi; echo "[LAB-CLOCK-STEP] defender OK (< $(LAB_CLOCK_MAX_OFFSET_S) s)"'
	@for vm in $(LAB_CLOCK_VMS); do \
	  echo "[LAB-CLOCK-STEP] $$vm: makestep + waitsync (fuente 192.168.100.1)"; \
	  vagrant ssh $$vm -c 'sudo chronyc makestep >/dev/null; chronyc waitsync $(LAB_CLOCK_WAIT_TRIES) $(LAB_CLOCK_MAX_OFFSET_S) 0 1 >/dev/null; rc=$$?; chronyc -n tracking | grep -E "Reference ID|System time"; if ! chronyc -n tracking | grep -qF "(192.168.100.1)"; then echo "[LAB-CLOCK-STEP] FALLO $$(hostname): su fuente no es el defender 192.168.100.1"; exit 1; fi; if [ $$rc -ne 0 ]; then echo "[LAB-CLOCK-STEP] FALLO $$(hostname): desfase >= $(LAB_CLOCK_MAX_OFFSET_S) s tras $(LAB_CLOCK_WAIT_TRIES) s"; exit 1; fi; echo "[LAB-CLOCK-STEP] $$(hostname) OK (< $(LAB_CLOCK_MAX_OFFSET_S) s)"' || exit 1; \
	done
	@echo "[LAB-CLOCK-STEP] OK: defender y $(LAB_CLOCK_VMS) alineados"

up-argus:
	@vagrant up defender client $(CONTROL_NODOS)

up-suricata:
	@cd experiments/suricata-comparative && vagrant up suricata client

up:
	@vagrant up defender client suricata zeek wazuh $(CONTROL_NODOS)

halt-argus:
	@bash scripts/emecas/lab_parar.sh client defender $(CONTROL_NODOS_INVERSO)

halt-suricata:
	@cd experiments/suricata-comparative && bash $(CURDIR)/scripts/emecas/lab_parar.sh client suricata

# [LAB-PARAR-D331] parada ordenada para cerrar el día (decisión de Alonso DAY331): scripts/emecas/lab_parar.sh para
# el pipeline si el defender está en marcha y apaga de una en una client, sensores, defender y, al final, el plano de
# control (al revés de CONTROL_NODOS: etcd y Vault, los últimos); cada VM, desde dentro: `vagrant halt` tumba VBoxSVC
# [LAB-APAGAR-D374]; cada llamada con el límite argus_lab_llamada_vm_limite_s de all.yml y --force de reserva; falla
# diciendo qué VM no quedó parada.
CONTROL_NODOS_INVERSO = $(shell echo '$(CONTROL_NODOS)' | awk '{ for (i = NF; i > 0; i--) printf "%s%s", $$i, (i > 1 ? " " : "") }')

halt:
	@bash scripts/emecas/lab_parar.sh client suricata zeek wazuh defender $(CONTROL_NODOS_INVERSO)

.PHONY: halt test-lab-parar
test-lab-parar:  # [LAB-PARAR-D331] (anfitrión, sin tocar el lab) tests de scripts/emecas/lab_parar.sh
	@bash scripts/emecas/test_lab_parar.sh

destroy:
	@vagrant destroy -f

ssh:
	@vagrant ssh

status:
	@echo "════════════════════════════════════════════════════════════"
	@echo "VM Status:"
	@vagrant status
	@echo ""
	@echo "════════════════════════════════════════════════════════════"
	@echo "libbpf Status (Day 8 Fix):"
	@vagrant ssh -c "pkg-config --modversion libbpf 2>/dev/null || echo '❌ libbpf not found'" | \
		awk '{if ($$1 >= "1.2.0") print "✅ libbpf " $$1 " (BPF map bug FIXED)"; else print "⚠️  libbpf " $$1 " (needs upgrade to 1.2.0+)"}'
	@echo "════════════════════════════════════════════════════════════"
	@echo "Current Profile: $(PROFILE)"
	@echo "════════════════════════════════════════════════════════════"

# ============================================================================
# Protobuf (Foundation Layer)
# ============================================================================

PROTOBUF_VERIFY_SCRIPT := /vagrant/scripts/verify_protobuf.sh

proto-unified:
	@echo "🔨 Protobuf Unified System..."
	@vagrant ssh -c "cd /vagrant/protobuf && chmod +x generate.sh && ./generate.sh"

proto-verify:
	@echo "🔍 Verificando consistencia protobuf..."
	@vagrant ssh -c "cd /vagrant && bash scripts/verify_protobuf.sh"

proto: proto-unified
	@echo "✅ Protobuf unificado generado y distribuido"

# ============================================================================
# Libraries Layer (No Sanitizers - Always Release)
# ============================================================================
# Dependencies: crypto-transport has no deps
#              etcd-client depends on: proto, crypto-transport
# ============================================================================

crypto-transport-build: seed-client-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building crypto-transport Library                     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@vagrant ssh -c 'cd /vagrant/crypto-transport && \
		rm -rf build && \
		mkdir -p build && \
		cd build && \
		cmake -DCMAKE_BUILD_TYPE=Release .. && \
		make -j4'
	@echo "Installing system-wide..."
	@vagrant ssh -c "cd /vagrant/crypto-transport/build && sudo make install && sudo ldconfig"
	@echo ""
	@echo "✅ crypto-transport installed to /usr/local/lib"
	@vagrant ssh -c "ls -lh /usr/local/lib/libcrypto_transport.so* 2>/dev/null || echo '⚠️  Library not found in /usr/local/lib'"

crypto-transport-clean:
	@echo "🧹 Cleaning crypto-transport..."
	@vagrant ssh -c "rm -rf /vagrant/crypto-transport/build"
	@vagrant ssh -c "sudo rm -f /usr/local/lib/libcrypto_transport.so*"
	@vagrant ssh -c "sudo rm -rf /usr/local/include/crypto_transport"
	@vagrant ssh -c "sudo ldconfig"
	@echo "✅ crypto-transport cleaned"

crypto-transport-test:
	@echo "🧪 Testing crypto-transport..."
	@vagrant ssh -c "cd /vagrant/crypto-transport/build && ctest --no-tests=error --output-on-failure"

# ADR-025: sincroniza MLD_PLUGIN_PUBKEY_HEX en CMakeLists.txt con el keypair activo en VM
# Ejecutar SIEMPRE tras vagrant destroy+up o provision.sh --reset
# Sin esto: TEST-INTEG-SIGN falla porque la pubkey compilada != keypair activo
sync-pubkey:
	@echo "⚠️  DEPRECATED: sync-pubkey ya no es necesario (DEBT-PUBKEY-RUNTIME-001 CERRADO)"
	@echo "    plugin-loader lee la pubkey desde /etc/ml-defender/plugins/plugin_signing.pk en cmake-time"
	@echo "    Ejecuta directamente: make plugin-loader-build"
	@$(MAKE) plugin-loader-build

plugin-loader-build:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔌 Building plugin-loader Library (PHASE 1)              ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "  Phase: 1 — no crypto, no seed-client (ADR-012)"
	@echo "  Auth:  PHASE 2 (ADR-013, seed-client DAY 95-96)"
	@echo ""
	@vagrant ssh -c 'cd /vagrant/plugin-loader && \
		rm -rf build && \
		mkdir -p build && \
		cd build && \
		cmake -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=ON .. && \
		make -j4'
	@echo "Installing system-wide..."
	@vagrant ssh -c "cd /vagrant/plugin-loader/build && sudo make install && sudo ldconfig"
	@echo ""
	@echo "✅ plugin-loader installed to /usr/local/lib"
	@vagrant ssh -c "ls -lh /usr/local/lib/libplugin_loader.so* 2>/dev/null || echo '⚠️  Library not found in /usr/local/lib'"

plugin-loader-clean:
	@echo "🧹 Cleaning plugin-loader..."
	@vagrant ssh -c "rm -rf /vagrant/plugin-loader/build"
	@vagrant ssh -c "sudo rm -f /usr/local/lib/libplugin_loader.so*"
	@vagrant ssh -c "sudo rm -rf /usr/local/include/plugin_loader"
	@vagrant ssh -c "sudo ldconfig"
	@echo "✅ plugin-loader cleaned"

plugin-loader-test:
	@echo "Testing safe-path property tests..."
	@vagrant ssh -c "/vagrant/contrib/safe-path/build/test_safe_path_property" || (echo "❌ safe-path property tests FAILED" && exit 1)
	@echo ""
	@echo "🧪 Testing plugin-loader..."
	@vagrant ssh -c "cd /vagrant/plugin-loader/build && ctest --no-tests=error --output-on-failure"


# ADR-025: firma todos los plugins instalados en /usr/lib/ml-defender/plugins/
# Prerequisito: provision.sh full (keypair generado)
# Repetible: re-firmar sobreescribe .sig anterior

# ADR-025: TEST-INTEG-SIGN-1 a 7 — verificacion Ed25519 plugin loader
test-sign:
	@echo "TEST-INTEG-SIGN: Ed25519 plugin verification (ADR-025)..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_sign /vagrant/plugins/test-message/test_integ_sign.cpp -I/usr/local/include -I/vagrant/common/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && sudo ./test_integ_sign && echo TEST-INTEG-SIGN PASSED'

sign-plugins:
	@echo "Firmando plugins (ADR-025 D1)..."
	@vagrant ssh -c 'sudo bash /vagrant/tools/provision.sh sign'

plugin-integ-test:
	@echo "TEST-INTEG-4a-PLUGIN: variantes A/B/C..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_variants /vagrant/plugins/test-message/test_variants.cpp -I/usr/local/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && MLD_ALLOW_DEV_MODE=1 ./test_variants && echo TEST-INTEG-4a PASSED'
	@echo "TEST-INTEG-4b: plugin READ-ONLY contract (PHASE 2b)..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_4b /vagrant/plugins/test-message/test_integ_4b.cpp -I/usr/local/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && MLD_ALLOW_DEV_MODE=1 ./test_integ_4b && echo TEST-INTEG-4b PASSED'
	@echo "TEST-INTEG-4c: plugin NORMAL contract (sniffer PHASE 2c)..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_4c /vagrant/plugins/test-message/test_integ_4c.cpp -I/usr/local/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && MLD_ALLOW_DEV_MODE=1 ./test_integ_4c && echo TEST-INTEG-4c PASSED'
	@echo "TEST-INTEG-4d: plugin NORMAL contract (ml-detector PHASE 2d)..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_4d /vagrant/plugins/test-message/test_integ_4d.cpp -I/usr/local/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && MLD_ALLOW_DEV_MODE=1 ./test_integ_4d && echo TEST-INTEG-4d PASSED'
	@echo "TEST-INTEG-4e: plugin READONLY contract + ADR-029 D1-D5..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_4e /vagrant/plugins/test-message/test_integ_4e.cpp -I/usr/local/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && MLD_ALLOW_DEV_MODE=1 ./test_integ_4e && echo TEST-INTEG-4e PASSED'
	@echo "TEST-INTEG-SIGN: Ed25519 plugin verification (ADR-025)..."
	@vagrant ssh -c 'cd /tmp && g++ -std=c++20 -o test_integ_sign /vagrant/plugins/test-message/test_integ_sign.cpp -I/usr/local/include -I/vagrant/common/include -L/usr/local/lib -lplugin_loader -Wl,-rpath,/usr/local/lib && sudo ./test_integ_sign && echo TEST-INTEG-SIGN PASSED'

plugin-hello-build: plugin-loader-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔌 Building Hello World Plugin (ADR-012 validation)      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@vagrant ssh -c 'cd /vagrant/plugins/hello && \
		rm -rf build && \
		mkdir -p build && \
		cd build && \
		cmake -DCMAKE_BUILD_TYPE=Release .. && \
		make -j4'
	@echo "Deploying to plugin directory..."
	@vagrant ssh -c "sudo mkdir -p /usr/lib/ml-defender/plugins"
	@vagrant ssh -c "sudo cp /vagrant/plugins/hello/build/libplugin_hello.so /usr/lib/ml-defender/plugins/"
	@echo ""
	@echo "✅ libplugin_hello.so deployed to /usr/lib/ml-defender/plugins/"
	@vagrant ssh -c "ls -lh /usr/lib/ml-defender/plugins/"

plugin-test-message-build: plugin-loader-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔌 Building Test Message Plugin (ADR-025 integration)    ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/plugins/test-message && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@vagrant ssh -c "sudo mkdir -p /usr/lib/ml-defender/plugins"
	@vagrant ssh -c "sudo cp /vagrant/plugins/test-message/build/libplugin_test_message.so /usr/lib/ml-defender/plugins/"
	@echo "✅ libplugin_test_message.so deployed to /usr/lib/ml-defender/plugins/"

plugin-hello-clean:
	@echo "🧹 Cleaning hello plugin..."
	@vagrant ssh -c "rm -rf /vagrant/plugins/hello/build"
	@vagrant ssh -c "sudo rm -f /usr/lib/ml-defender/plugins/libplugin_hello.so"
	@echo "✅ hello plugin cleaned"



etcd-client-build: proto-unified crypto-transport-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building etcd-client Library                          ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Dependencies:"
	@echo "  ✅ proto-unified"
	@echo "  ✅ crypto-transport-build"
	@echo ""
	@vagrant ssh -c 'cd /vagrant/etcd-client && \
		rm -rf build && \
		mkdir -p build && \
		cd build && \
		cmake -DCMAKE_BUILD_TYPE=Release .. && \
		make -j4'
	@echo "Installing system-wide..."
	@vagrant ssh -c "cd /vagrant/etcd-client/build && sudo make install && sudo ldconfig"
	@echo ""
	@echo "✅ etcd-client installed to /usr/local/lib"
	@echo ""
	@echo "Verifying library size and methods..."
	@vagrant ssh -c "ls -lh /vagrant/etcd-client/build/libetcd_client.so"
	@vagrant ssh -c "ls -lh /usr/local/lib/libetcd_client.so* 2>/dev/null || echo '⚠️  Library not found in /usr/local/lib'"
	@vagrant ssh -c "nm -D /usr/local/lib/libetcd_client.so.1.0.0 2>/dev/null | grep -c ' T ' | xargs echo 'Public methods:'" || echo "⚠️  Cannot verify methods"

etcd-client-clean:
	@echo "🧹 Cleaning etcd-client..."
	@vagrant ssh -c "rm -rf /vagrant/etcd-client/build"
	@vagrant ssh -c "sudo rm -f /usr/local/lib/libetcd_client.so*"
	@vagrant ssh -c "sudo rm -rf /usr/local/include/etcd_client"
	@vagrant ssh -c "sudo ldconfig"
	@echo "✅ etcd-client cleaned"

etcd-client-test:
	@echo "🧪 Testing etcd-client..."
	@vagrant ssh -c "cd /vagrant/etcd-client/build && ctest --no-tests=error --output-on-failure"

# ============================================================================
# Component Builds (Profile-Aware)
# ============================================================================
# CRITICAL: All components copy protobuf files BEFORE cmake
# Dependencies are explicit and automatic
# ============================================================================
# Ajusta estas rutas a tu estructura real
SNIFFER_DIR := /vagrant/sniffer
SNIFFER_BIN        := ./$(notdir $(SNIFFER_BUILD_DIR))/sniffer
# [RUTA-CONFIG-D357] el JSON de cada componente, siempre con -c; lo comprueba test-ruta-config
SNIFFER_CFG := /etc/ml-defender/sniffer/sniffer.json
SNIFFER_LIBPCAP_CFG := /etc/ml-defender/sniffer/sniffer-libpcap.json
ML_DETECTOR_CFG := /etc/ml-defender/ml-detector/ml_detector_config.json
ETCD_SERVER_CFG := /etc/ml-defender/etcd-server/etcd-server.json
# el del smoke enterprise (http, memoria): copia que solo existe mientras dura la prueba, y fuera de la carpeta de
# etcd-server, que d312_etcd_vm_deploy.sh lleva entera a los nodos de control
ETCD_SERVER_SMOKE_CFG := /etc/ml-defender/smoke-enterprise/etcd-server.json
SNIFFER_LIBPCAP_BIN:= ./$(notdir $(SNIFFER_LIBPCAP_BUILD_DIR))/sniffer-libpcap

# ── Macro de exclusión mutua (inline, sin script externo) ────────────────────
define CHECK_SNIFFER_MUTEX
	@vagrant ssh defender -c " \
	  EBPF=\$$(tmux has-session -t sniffer         2>/dev/null && echo 1 || echo 0); \
	  PCAP=\$$(tmux has-session -t sniffer-libpcap  2>/dev/null && echo 1 || echo 0); \
	  if [ \$$EBPF -eq 1 ] || [ \$$PCAP -eq 1 ]; then \
	    echo '❌ MUTEX VIOLATION: otro sniffer activo — para primero con pipeline-stop'; \
	    exit 1; \
	  fi"
endef

# DAY284 — ruta del log del sniffer; override p.ej. SNIFFER_LOG=/tmp/argus-lab/sniffer.log
SNIFFER_LOG ?= /vagrant/logs/lab/sniffer.log

# ── sniffer-start — Variant A (eBPF) ─────────────────────────────────────────
sniffer-start:
	@echo "🚀 Starting Sniffer Variant A (eBPF/XDP) [$(PROFILE)]..."
	$(CHECK_SNIFFER_MUTEX)
	@vagrant ssh defender -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@vagrant ssh defender -c "tmux new-session -d -s sniffer \
	  'mkdir -p $(dir $(SNIFFER_LOG)) && \
	   cd $(SNIFFER_BUILD_DIR) && \
	   sudo env LD_LIBRARY_PATH=/usr/local/lib ./sniffer -c $(SNIFFER_CFG) \
	   >> $(SNIFFER_LOG) 2>&1'"
	@sleep 4

# ── sniffer-stop — parada ORDENADA [SNIFFER-STOP-D299] ──────────────────────────────────
# SIGTERM y espera; SIGKILL solo como ultimo recurso. tmux kill-session (SIGHUP) mataba el sniffer
# sin limpieza ni volcado del estado por victima (medido DAY299: 0 lineas [Cleanup]).
SNIFFER_STOP_GRACE_S ?= 15
sniffer-stop:
	@vagrant ssh defender -c "if pgrep -x sniffer >/dev/null; then \
	    sudo pkill -TERM -x sniffer; \
	    for i in \$$(seq 1 $(SNIFFER_STOP_GRACE_S)); do pgrep -x sniffer >/dev/null || break; sleep 1; done; \
	    if pgrep -x sniffer >/dev/null; then \
	      echo '⚠️  sniffer no paró en $(SNIFFER_STOP_GRACE_S) s: SIGKILL. Si en sniffer.log no consta el volcado de parada se restaurara el ultimo periodico'; \
	      sudo pkill -KILL -x sniffer; \
	    else echo '✅ sniffer parado de forma ordenada'; fi; \
	  else echo '➖ sniffer no estaba en marcha'; fi; \
	  tmux kill-session -t sniffer 2>/dev/null || true"

# ── sniffer-libpcap-start — Variant B (libpcap) ──────────────────────────────
sniffer-libpcap-start:
	@echo "🚀 Starting Sniffer Variant B (libpcap) [$(PROFILE)]..."
	$(CHECK_SNIFFER_MUTEX)
	@vagrant ssh defender -c "tmux kill-session -t sniffer-libpcap 2>/dev/null || true"
	@vagrant ssh defender -c "tmux new-session -d -s sniffer-libpcap \
	  'mkdir -p /vagrant/logs/lab && \
	   cd $(SNIFFER_LIBPCAP_BUILD_DIR) && \
	   sudo env LD_LIBRARY_PATH=/usr/local/lib ./sniffer-libpcap \
	   -c $(SNIFFER_LIBPCAP_CFG) \
	   >> /vagrant/logs/lab/sniffer-libpcap.log 2>&1'"
	@sleep 4

sniffer: proto etcd-client-build plugin-loader-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building Sniffer [$(PROFILE)]                         ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(SNIFFER_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS)"
	@echo ""
	@echo "Copying protobuf files..."
	@vagrant ssh -c 'mkdir -p $(SNIFFER_BUILD_DIR)/proto && \
		cp /vagrant/protobuf/network_security.pb.* $(SNIFFER_BUILD_DIR)/proto/'
	@echo "Running CMake and build..."
	@vagrant ssh -c 'cd /vagrant/sniffer && \
		mkdir -p $(SNIFFER_BUILD_DIR) && \
		cd $(SNIFFER_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make -j4'
	@vagrant ssh -c "ln -sfn $(SNIFFER_BUILD_DIR) $(SNIFFER_LEGACY_LINK)"
	@echo ""
	@echo "✅ Sniffer built ($(PROFILE))"

# DAY284 — ruta del log del ml-detector; override p.ej. ML_DETECTOR_LOG=/tmp/argus-lab/ml-detector.log
ML_DETECTOR_LOG ?= /vagrant/logs/lab/ml-detector.log

ml-detector-start:
	@vagrant ssh -c "tmux new-session -d -s ml-detector 'mkdir -p $(dir $(ML_DETECTOR_LOG)) && cd $(ML_DETECTOR_BUILD_DIR) && export LD_LIBRARY_PATH=/usr/local/lib:$$LD_LIBRARY_PATH && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c $(ML_DETECTOR_CFG) $(if $(VERBOSE),--verbose,) $(if $(FORCE_ALL_HEADS),--force-all-heads,) >> $(ML_DETECTOR_LOG) 2>&1'"
ml-detector: proto etcd-client-build plugin-loader-build correlation-v1-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building ML Detector [$(PROFILE)]                     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(ML_DETECTOR_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS)"
	@echo ""
	@echo "Copying protobuf files..."
	@vagrant ssh -c 'mkdir -p $(ML_DETECTOR_BUILD_DIR)/proto && \
		cp /vagrant/protobuf/network_security.pb.* $(ML_DETECTOR_BUILD_DIR)/proto/'
	@echo "Running CMake and build..."
	@vagrant ssh -c 'cd /vagrant/ml-detector && \
		mkdir -p $(ML_DETECTOR_BUILD_DIR) && \
		cd $(ML_DETECTOR_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make -j4'
	@vagrant ssh -c "ln -sfn $(ML_DETECTOR_BUILD_DIR) $(ML_DETECTOR_LEGACY_LINK)"
	@echo ""
	@echo "✅ ML Detector built ($(PROFILE))"

FIREWALL_DIR := /vagrant/firewall-acl-agent
FIREWALL_BIN := ./firewall-acl-agent
FIREWALL_CFG := /etc/ml-defender/firewall-acl-agent/firewall.json

firewall-start:
		@vagrant ssh -c "tmux new-session -d -s firewall 'mkdir -p /vagrant/logs/lab && cd $(FIREWALL_BUILD_DIR) && sudo env LD_LIBRARY_PATH=/usr/local/lib $(FIREWALL_BIN) -c $(FIREWALL_CFG) >> /vagrant/logs/lab/firewall-agent.log 2>&1'"

firewall: proto seed-client-build etcd-client-build plugin-loader-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building Firewall ACL Agent [$(PROFILE)]              ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(FIREWALL_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS)"
	@echo ""
	@echo "Copying protobuf files..."
	@vagrant ssh -c 'mkdir -p $(FIREWALL_BUILD_DIR)/proto && \
		cp /vagrant/protobuf/network_security.pb.* $(FIREWALL_BUILD_DIR)/proto/'
	@echo "Running CMake and build..."
	@vagrant ssh -c 'cd /vagrant/firewall-acl-agent && \
		mkdir -p $(FIREWALL_BUILD_DIR) && \
		cd $(FIREWALL_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make -j4'
	@vagrant ssh -c "ln -sfn $(FIREWALL_BUILD_DIR) $(FIREWALL_LEGACY_LINK)"
	@echo ""
	@echo "✅ Firewall built ($(PROFILE))"

etcd-server:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building etcd-server [$(PROFILE)]                     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(ETCD_SERVER_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS)"
	@echo ""
	@vagrant ssh -c 'cd /vagrant/etcd-server && \
		mkdir -p $(ETCD_SERVER_BUILD_DIR) && \
		cd $(ETCD_SERVER_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make -j4'
	@vagrant ssh -c "ln -sfn $(ETCD_SERVER_BUILD_DIR) $(ETCD_SERVER_LEGACY_LINK)"
	@echo ""
	@echo "✅ etcd-server built ($(PROFILE))"

etcd-server-status:  # [ETCD-VM-D317] el etcd-server vive en la VM etcd (servicio systemd)
	@$(MAKE) --no-print-directory etcd-vm-estado


# ============================================================================
# Logging estándar — todos los componentes escriben en /vagrant/logs/lab/
# Standard: un componente, un fichero, nombre predecible.
# ADR pendiente: mover configuración log_file a JSON de cada componente.
# ============================================================================
logs-all:
	@echo '📋 Tailing all 4 pipeline component logs (Ctrl+C to stop)...'
	@vagrant ssh -c "tail -f /vagrant/logs/lab/etcd-server.log /vagrant/logs/lab/ml-detector.log /vagrant/logs/lab/firewall-agent.log /vagrant/logs/lab/sniffer.log 2>/dev/null"

logs-lab-clean:
	@echo '🧹 Rotating pipeline logs...'
	@vagrant ssh -c "mkdir -p /vagrant/logs/lab/archive && mv /vagrant/logs/lab/*.log /vagrant/logs/lab/archive/ 2>/dev/null || true"
	@echo '✅ Logs rotated to /vagrant/logs/lab/archive/'

pipeline-health:
	@bash scripts/pipeline_health.sh


# =============================================================================
# TEST-PROVISION-1 — CI Gate PHASE 3 (DAY 115)
# Verifica que el entorno está listo para arrancar el pipeline de forma segura.
# Encadena todos los checks de PHASE 3 ítems 1-4.
#
# USO:
#   make test-provision-1          # CI gate completo
#   make pipeline-start            # llama a test-provision-1 automáticamente
#
# CHECKS:
#   1. Claves criptográficas (provision.sh verify)
#   2. Plugins firmados (provision.sh check-plugins --production)
#   3. No dev plugins en prod configs (validate-prod-configs)
#   4. build-active symlinks presentes (set-build-profile.sh ejecutado)
#   5. systemd units instalados en /etc/systemd/system/
# =============================================================================

test-provision-1:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔍 TEST-PROVISION-1 — CI Gate PHASE 3                   ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── Check 1/8: Claves criptográficas ──"
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh verify" || \
		(echo "❌ CHECK 1 FAILED: claves ausentes o inválidas" && \
		 echo "   Ejecuta: make provision" && exit 1)
	@echo "✅ Check 1/8 OK"
	@echo ""
	@echo "── Check 2/8: Firmas de plugins (producción) ──"
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh check-plugins --production" || \
		(echo "❌ CHECK 2 FAILED: plugins sin firma válida" && \
		 echo "   Ejecuta: make sign-plugins" && exit 1)
	@echo "✅ Check 2/8 OK"
	@echo ""
	@echo "── Check 3/8: Configs de producción (sin dev plugins) ──"
	@$(MAKE) validate-prod-configs || \
		(echo "❌ CHECK 3 FAILED: dev plugins en configs de producción" && exit 1)
	@echo "✅ Check 3/8 OK"
	@echo ""
	@echo "── Check 4/8: build-active symlinks ──"
	@vagrant ssh -c "test -L /vagrant/sniffer/build-active && \
		test -L /vagrant/ml-detector/build-active && \
		test -L /vagrant/firewall-acl-agent/build-active && \
		test -L /vagrant/etcd-server/build-active" || \
		(echo "❌ CHECK 4 FAILED: build-active symlinks ausentes" && \
		 echo "   Ejecuta: vagrant ssh -c 'sudo bash /vagrant/etcd-server/config/set-build-profile.sh debug'" && \
		 exit 1)
	@echo "✅ Check 4/8 OK"
	@echo ""
	@echo "── Check 5/8: systemd units instalados ──"
	@vagrant ssh -c "systemctl list-unit-files ml-defender-*.service 2>/dev/null | grep -c 'ml-defender'" | \
		tr -d '\r ' | grep -qx "3" || \
		(echo "❌ CHECK 5 FAILED: systemd units no instalados (esperado: 3; el etcd-server vive en la VM etcd)" && \
		 echo "   Ejecuta: vagrant ssh -c 'sudo bash /vagrant/etcd-server/config/install-systemd-units.sh'" && \
		 exit 1)
	@echo "✅ Check 5/8 OK"
	@echo ""
	@echo ""
	@echo "── Check 6/8: Permisos ficheros sensibles ──"
	@vagrant ssh -c "sudo find /etc/ml-defender -type f \( -name '*.sk' \) -perm /022 2>/dev/null | grep -q . && echo FAIL || true" | grep -q FAIL && \
		(echo "❌ CHECK 6 FAILED: .sk con permisos world/group-writable" && exit 1) || true
	@vagrant ssh -c "sudo find /etc/ml-defender -name 'seed.bin' ! -perm 400 ! -perm 440 2>/dev/null | grep -q . && echo FAIL || true" | grep -q FAIL && \
		(echo "❌ CHECK 6 FAILED: seed.bin con permisos incorrectos (esperado: 0400 o 0440)" && exit 1) || true
	@echo "✅ Check 6/8 OK"
	@echo ""
	@echo "── Check 7/8: Consistencia JSONs con plugins reales ──"
	@vagrant ssh -c "python3 /vagrant/tools/check-json-plugins.py" || \
		(echo "❌ CHECK 7 FAILED: plugins referenciados en JSONs sin .so o .sig" && exit 1)
	@echo "✅ Check 7/8 OK"
	@echo ""
	@echo "── Check 8/8: apparmor-utils instalado ──"
	@vagrant ssh -c "/usr/sbin/aa-complain --help > /dev/null 2>&1 && /usr/sbin/aa-enforce --help > /dev/null 2>&1 && echo OK || echo FAIL" | grep -q OK || \
		(echo "❌ CHECK 8 FAILED: apparmor-utils no instalado" && \
		 echo "   Ejecuta: vagrant ssh -c \"sudo apt-get install -y apparmor-utils\"" && exit 1)
	@echo "✅ Check 8/8 OK"
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ TEST-PROVISION-1 PASSED — entorno listo               ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""

test-invariant-seed:
	@echo ""
	@echo "── TEST-INVARIANT-SEED: 4 seeds idénticos post-reset ──"
	@# [FALCO-SILENCIO-D327] sha256sum hijo de sudo (traza Notice de Falco: argus_lab_invariante_semilla), no od desde
	@# sudo bash: od vuelca la semilla por una tubería y daba 4 CRITICAL en cada EMECAS (medido DAY327 en la historia
	@# del 11-nov). Y se exigen las 4 semillas leídas: antes, una semilla ilegible no contaba y podía dar verde.
	@vagrant ssh -c 's=$$(for c in etcd-server ml-detector sniffer firewall-acl-agent; do sudo sha256sum /etc/ml-defender/$$c/seed.bin; done | cut -d" " -f1); \
	  n=$$(echo "$$s" | grep -c .); unique=$$(echo "$$s" | sort -u | grep -c .); \
	  echo "Semillas leídas: $$n de 4; huellas únicas: $$unique"; \
	  [ "$$n" -eq 4 ] && [ "$$unique" -eq 1 ] && echo "✅ TEST-INVARIANT-SEED PASSED" || { echo "❌ TEST-INVARIANT-SEED FAILED"; exit 1; }' \
	  || (echo "❌ INVARIANTE-SEED-001 violado: seeds divergentes o ilegibles" && exit 1)
	@echo ""

pipeline-start: test-provision-1
	@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317] avisa si la VM etcd no está sana; no para el arranque
	@$(MAKE) --no-print-directory deploy-configs-pipeline  # [JSON-DESPLEGADOS-D367] arrancan con el JSON del repo de ahora
	@$(MAKE) ml-detector-start VERBOSE=$(VERBOSE) FORCE_ALL_HEADS=$(FORCE_ALL_HEADS)
	@$(MAKE) firewall-start
	@sleep 2
	@$(MAKE) sniffer-start
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ FULL PIPELINE STARTED (DAY 103 — con provisioning)     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@$(MAKE) pipeline-status

pipeline-start-x86-libpcap: test-provision-1
	@$(MAKE) --no-print-directory etcd-vm-aviso  # [ETCD-VM-D317]
	@$(MAKE) --no-print-directory deploy-configs-pipeline  # [JSON-DESPLEGADOS-D367]
	@$(MAKE) ml-detector-start
	@$(MAKE) firewall-start
	@sleep 2
	@$(MAKE) sniffer-libpcap-start
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ FULL PIPELINE STARTED — Variant B (libpcap)           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@$(MAKE) pipeline-status

PIPELINE_STOP_GRACE_S ?= 15
.PHONY: test-parar-componente
test-parar-componente:
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh defender -c "bash /vagrant/scripts/test_parar_componente.sh" < /dev/null

pipeline-stop:
	@echo "🛑 Stopping all pipeline components..."
	@$(MAKE) --no-print-directory sniffer-stop  # [SNIFFER-STOP-D299] parada ordenada antes del resto
	@# [PARADA-ORDENADA-D364] en el orden del flujo, y el firewall 1 s después: que reciba lo último del ml-detector
	@vagrant ssh defender -c "bash /vagrant/scripts/parar_componente.sh ml-detector $(PIPELINE_STOP_GRACE_S); sleep 1; bash /vagrant/scripts/parar_componente.sh firewall-acl-agent $(PIPELINE_STOP_GRACE_S)"
	@vagrant ssh defender -c "for s in sniffer ml-detector firewall; do tmux kill-session -t \$$s 2>/dev/null || true; done"
	@echo "✅ Pipeline stopped"

# [PROCESO-NOMBRE-D359] ¿Está en marcha <binario>? Por la línea de órdenes completa, con el binario como primera palabra:
#  - pgrep -x compara con el nombre que guarda Linux, cortado a 15 caracteres: «firewall-acl-agent» no salía nunca;
#  - pgrep -f <nombre> a secas encuentra también el bash que lo lanza, que lo lleva en su línea: salía siempre RUNNING.
# Imprime el PID y la línea entera. Para usar dentro de vagrant ssh -c "…". Lo comprueba test-nombre-proceso.
en_marcha = pgrep -a -f '^[^ ]*$(1)( |\$$)'

pipeline-status:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  📊 ML Defender Pipeline Status (via TMUX + pgrep)        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@# [ETCD-VM-D317] VM etcd: etcd-server (systemd + /health), cada miembro etcd (sano, líder, retraso) y Vault de las claves HMAC
	@vagrant ssh control-1 -c "bash /vagrant/scripts/etcd_ha/etcd_vm_estado.sh" 2>/dev/null | grep -E '^  (✅|❌|⚠️)|^       - ' || echo '  ❌ etcd-server:   STOPPED [VM etcd parada o inalcanzable: vagrant up control-1]'
	@vagrant ssh -c "( tmux has-session -t ml-detector 2>/dev/null || $(call en_marcha,ml-detector) >/dev/null 2>&1 ) && echo '  ✅ ml-detector:   RUNNING' || echo '  ❌ ml-detector:   STOPPED'"
	@vagrant ssh -c " \
	  EBPF=0; PCAP=0; \
	  tmux has-session -t sniffer         2>/dev/null && EBPF=1; \
	  tmux has-session -t sniffer-libpcap 2>/dev/null && PCAP=1; \
	  pgrep -x sniffer         >/dev/null 2>&1 && EBPF=1; \
	  pgrep -x sniffer-libpcap >/dev/null 2>&1 && PCAP=1; \
	  if   [ \$$EBPF -eq 1 ] && [ \$$PCAP -eq 0 ]; then \
	    echo '  ✅ sniffer:       RUNNING [Variant A — eBPF]'; \
	  elif [ \$$EBPF -eq 0 ] && [ \$$PCAP -eq 1 ]; then \
	    echo '  ✅ sniffer:       RUNNING [Variant B — libpcap]'; \
	  elif [ \$$EBPF -eq 1 ] && [ \$$PCAP -eq 1 ]; then \
	    echo '  🚨 sniffer:       INVARIANT VIOLATION — eBPF + libpcap SIMULTANEOUS'; \
	  else \
	    echo '  ❌ sniffer:       STOPPED'; \
	  fi"
	@vagrant ssh -c "( tmux has-session -t firewall 2>/dev/null || $(call en_marcha,firewall-acl-agent) >/dev/null 2>&1 ) && echo '  ✅ firewall:      RUNNING' || echo '  ❌ firewall:      STOPPED'"
	@vagrant ssh -c "VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault status >/dev/null 2>&1 && echo '  ✅ vault:         RUNNING [dev]' || echo '  ❌ vault:         STOPPED'"
	@vagrant ssh -c "curl -s http://127.0.0.1:8080/api/json >/dev/null 2>&1 && echo '  ✅ jenkins:       RUNNING' || echo '  ➖ jenkins:       NOT CONFIGURED'"
	@echo "╚════════════════════════════════════════════════════════════╝"

install-systemd-units:
	@echo "═══ Instalando systemd units ML Defender ═══"
	@vagrant ssh -c "sudo bash /vagrant/etcd-server/config/install-systemd-units.sh"

set-build-profile:
	@echo "═══ Activando perfil de build: $(PROFILE) ═══"
	@vagrant ssh -c "sudo bash /vagrant/etcd-server/config/set-build-profile.sh $(PROFILE)"

# Secuencia completa post-build:
# 1. pipeline-build  → compila todos los componentes y libs
# 2. install-systemd-units → instala units en /etc/systemd/system/
# 3. set-build-profile → activa symlinks build-active
# 4. sign-plugins    → firma Ed25519 (ADR-025)
# 5. test-provision-1 → CI gate PHASE 3
# 6. pipeline-start  → arranca los 4 componentes
# [ARGUS-CLEAN-D303] al final, set-build-profile: build-active -> build-$(PROFILE) de lo recien
# compilado (antes solo corria en bootstrap, ANTES de compilar, y se saltaba lo que no existia)
pipeline-build: crypto-transport-build seed-client-build etcd-client-build plugin-loader-build vault-client-build plugin-test-message-build etcd-server ml-detector sniffer firewall-build argus-network-isolate-build argus-network-isolate-install tools
	@$(MAKE) set-build-profile

tools: proto etcd-client-build crypto-transport-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building Tools [$(PROFILE)]                           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(TOOLS_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS)"
	@echo ""
	@echo "Copying protobuf files..."
	@vagrant ssh -c 'mkdir -p $(TOOLS_BUILD_DIR)/proto && \
		cp /vagrant/protobuf/network_security.pb.* $(TOOLS_BUILD_DIR)/proto/'
	@echo "Running CMake and build..."
	@vagrant ssh -c 'cd /vagrant/tools && \
		mkdir -p $(TOOLS_BUILD_DIR) && \
		cd $(TOOLS_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make -j4'
	@vagrant ssh -c "ln -sfn $(TOOLS_BUILD_DIR) $(TOOLS_LEGACY_LINK)"
	@echo ""
	@echo "✅ Tools built ($(PROFILE))"


# ─────────────────────────────────────────────────────────────────────────────
# ADR-029 Variant B — sniffer compilado con libpcap (sin eBPF/XDP)
# DEBT-VARIANT-B-PCAP-IMPL-001: stub compilable, implementación real pendiente
# DAY 137 — 2026-04-30
# ─────────────────────────────────────────────────────────────────────────────
SNIFFER_LIBPCAP_BUILD_DIR := /vagrant/sniffer/build-$(PROFILE)-libpcap

.PHONY: sniffer-libpcap

sniffer-libpcap: proto etcd-client-build plugin-loader-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building Sniffer Variant B [libpcap, $(PROFILE)]      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build dir: $(SNIFFER_LIBPCAP_BUILD_DIR)"
	@echo "Flags: $(CMAKE_FLAGS) -DUSE_LIBPCAP=ON"
	@echo ""
	@echo "Copying protobuf files..."
	@vagrant ssh -c 'mkdir -p $(SNIFFER_LIBPCAP_BUILD_DIR)/proto && \
		cp /vagrant/protobuf/network_security.pb.* $(SNIFFER_LIBPCAP_BUILD_DIR)/proto/'
	@echo "Running CMake and build (Variant B)..."
	@vagrant ssh -c 'cd /vagrant/sniffer && \
		mkdir -p $(SNIFFER_LIBPCAP_BUILD_DIR) && \
		cd $(SNIFFER_LIBPCAP_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) -DUSE_LIBPCAP=ON .. && \
		make sniffer-libpcap -j4'
	@echo ""
	@echo "✅ Sniffer Variant B built ($(PROFILE), libpcap)"

# Aliases for consistency with existing workflows
detector: ml-detector
sniffer-build: sniffer
detector-build: ml-detector
firewall-build: firewall
etcd-server-build: etcd-server
tools-build: tools


# ─────────────────────────────────────────────────────────────────────────────
# argus-network-isolate — ADR-042 Incident Response Protocol
# DAY 142 — nftables transaccional (pasos 1-3 implementados)
# ─────────────────────────────────────────────────────────────────────────────
ARGUS_ISOLATE_BUILD_DIR := /vagrant/tools/build-argus-network-isolate

.PHONY: argus-network-isolate-build argus-network-isolate-clean argus-network-isolate-test

# [RUNTIME-STANDARD-D356] con los flags del perfil, como el resto del pipeline (antes, Debug -O0 fijo desde 6480e234,
# sin motivo escrito; medido DAY355: con los de production compila en el defender). El binario es el que el firewall
# ejecuta como root (argus-network-isolate-install). Su test: make test-argus-network-isolate-perfil (Mac, sin VMs).
argus-network-isolate-build:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building argus-network-isolate [ADR-042 IRP]          ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo "Flags: $(CMAKE_FLAGS)"
	@vagrant ssh -c 'rm -rf $(ARGUS_ISOLATE_BUILD_DIR) && mkdir -p $(ARGUS_ISOLATE_BUILD_DIR) && cd $(ARGUS_ISOLATE_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) /vagrant/tools/argus-network-isolate && make -j4 && \
		grep -E "^CMAKE_(BUILD_TYPE|CXX_FLAGS):" CMakeCache.txt'
	@echo "✅ argus-network-isolate built ($(PROFILE))"

# [RUTA-CONFIG-D356] test-firewall-ruta-config (Mac, sin VMs ni red): el firewall arranca con el JSON de -c y nada lo
# contradice: sus dos rutas por defecto, solo en config_loader.hpp; todos sus arranques (Makefile, Vagrantfile, unidades,
# run_lab_dev.sh) con -c /etc/ml-defender/firewall-acl-agent/firewall.json; irp.isolate_json del JSON = el defecto.
# También contra copias rotas (la ruta a mano en el SeedClient, una unidad con ../config, run-firewall con /vagrant…).
.PHONY: test-firewall-ruta-config
test-firewall-ruta-config:
	@bash scripts/testing/test_firewall_ruta_config.sh

# [RUTA-CONFIG-D357] test-ruta-config (Mac, sin VMs ni red): lo mismo para el sniffer (dos variantes), ml-detector y etcd-server:
# las rutas de sus JSON, solo en common/include/argus/ruta_config.hpp, y todo arranque de un fichero trackeado (Makefile,
# Vagrantfile, *.service, *.sh, también los que no pasan -c) con el -c de su componente. También contra copias rotas.
.PHONY: test-ruta-config
test-ruta-config:
	@python3 scripts/testing/test_ruta_config.py

# [PROCESO-NOMBRE-D359] test-nombre-proceso (Mac, sin VMs): nadie busca un proceso por un nombre de más de 15 caracteres ni con
# un patrón que se encuentra a sí mismo; y el de en_marcha acierta con líneas de órdenes de verdad.
.PHONY: test-nombre-proceso
test-nombre-proceso:
	@python3 -I scripts/testing/test_nombre_proceso.py

# [CONFIG-REGISTRO-D359] test-config-resumen (ml-detector, sniffer, firewall y etcd-server; defender, con el pipeline parado; unos 100 s cada uno): arranca el proceso
# de verdad con su JSON y con uno roto a propósito; con el roto arranca igual, dice cada defecto y repite [CONFIG-RESUMEN].
.PHONY: test-config-resumen
test-config-resumen:
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh ml-detector $(ML_DETECTOR_BUILD_DIR)"
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh sniffer $(SNIFFER_BUILD_DIR)"
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh firewall-acl-agent $(FIREWALL_BUILD_DIR)"
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/config_resumen_vm.sh etcd-server $(ETCD_SERVER_BUILD_DIR)"

# En EMECAS+++ (emecas-config-resumen): el pipeline está en marcha, así que se para antes; lo vuelve a arrancar el paso
# siguiente, mitre-check, que parte siempre de un pipeline limpio.
.PHONY: emecas-config-resumen
emecas-config-resumen:
	@$(MAKE) --no-print-directory pipeline-stop
	@$(MAKE) --no-print-directory test-config-resumen

# [RUNTIME-STANDARD-D356] test-argus-network-isolate-perfil (Mac, sin VMs ni red): con make -n, la receta de
# argus-network-isolate-build lleva los flags de CMAKE_FLAGS_<PERFIL> (production por defecto, debug, tsan, asan) y deja
# el CMakeCache en el log; también contra Makefiles rotos (entre ellos, la receta anterior, Debug -O0 fijo).
.PHONY: test-argus-network-isolate-perfil
test-argus-network-isolate-perfil:
	@bash scripts/testing/test_argus_isolate_perfil.sh

argus-network-isolate-test:
	@echo "── argus-network-isolate: unit tests ──"
	@vagrant ssh -c "cd $(ARGUS_ISOLATE_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@echo "── argus-network-isolate: status ──"
	@vagrant ssh -c "sudo $(ARGUS_ISOLATE_BUILD_DIR)/argus-network-isolate status --config /vagrant/tools/argus-network-isolate/config/isolate.json"
	@echo "── argus-network-isolate: dry-run eth1 ──"
	@vagrant ssh -c "sudo $(ARGUS_ISOLATE_BUILD_DIR)/argus-network-isolate isolate --interface eth1 --dry-run --config /vagrant/tools/argus-network-isolate/config/isolate.json"
	@echo "✅ argus-network-isolate dry-run PASSED"

argus-network-isolate-install:
	@echo "── Instalando argus-network-isolate en /usr/local/bin/ ──"
	@vagrant ssh -c "sudo cp $(ARGUS_ISOLATE_BUILD_DIR)/argus-network-isolate /usr/local/bin/argus-network-isolate && sudo chmod 755 /usr/local/bin/argus-network-isolate"
	@echo "✅ argus-network-isolate instalado"

argus-network-isolate-clean:
	@vagrant ssh -c "rm -rf $(ARGUS_ISOLATE_BUILD_DIR)"
	@echo "✅ argus-network-isolate cleaned"

# ============================================================================
# Clean Targets (REFACTORED - Day 57)
# ============================================================================
# NEW STRUCTURE:
#   clean-libs       - Clean ONLY libraries (crypto-transport, etcd-client)
#   clean-components - Clean ONLY components (current profile)
#   clean            - Alias for clean-components
#   clean-all        - Clean EVERYTHING (all profiles + libs)
#   distclean        - Nuclear clean (clean-all + protobuf)
# ============================================================================

sniffer-clean:
	@echo "🧹 Cleaning Sniffer [$(PROFILE)]..."
	@vagrant ssh -c "rm -rf $(SNIFFER_BUILD_DIR)"

detector-clean:
	@echo "🧹 Cleaning ML Detector [$(PROFILE)]..."
	@vagrant ssh -c "rm -rf $(ML_DETECTOR_BUILD_DIR)"

firewall-clean:
	@echo "🧹 Cleaning Firewall [$(PROFILE)]..."
	@vagrant ssh -c "rm -rf $(FIREWALL_BUILD_DIR)"

etcd-server-clean:
	@echo "🧹 Cleaning etcd-server [$(PROFILE)]..."
	@vagrant ssh -c "rm -rf $(ETCD_SERVER_BUILD_DIR)"

tools-clean:
	@echo "🧹 Cleaning Tools [$(PROFILE)]..."
	@vagrant ssh -c "rm -rf $(TOOLS_BUILD_DIR)"

clean-libs:
	@echo ""
	@echo "╔═══════════════════════════════════════════════════════════════════════════════════════╗"
	@echo "║  🧹 Cleaning Libraries (seed-client, correlation-v1, host-domain-v1, plugin-loader, crypto-transport, etcd-client)    ║"
	@echo "╚═══════════════════════════════════════════════════════════════════════════════════════╝"
	@echo ""
	@$(MAKE) seed-client-clean
	@$(MAKE) correlation-v1-clean
	@$(MAKE) host-domain-v1-clean
	@$(MAKE) crypto-transport-clean
	@$(MAKE) etcd-client-clean
	@$(MAKE) plugin-loader-clean
	@echo ""
	@echo "✅ Libraries cleaned"

clean-components: sniffer-clean detector-clean firewall-clean etcd-server-clean tools-clean
	@echo "✅ Components cleaned [$(PROFILE)]"

clean: clean-components
	@echo "✅ Clean complete [$(PROFILE)]"
	@echo "💡 Tip: Use 'make clean-libs' to also clean libraries"
	@echo "💡 Tip: Use 'make clean-all' to clean ALL profiles + libs"

# [ARGUS-CLEAN-HOST-D303] limpieza de los build* en el MAC (carpeta del repo, sobrevive a vagrant destroy), con las
# VMs destruidas y ANTES de vagrant up: provision.sh compila seed-client, crypto-transport, plugin-loader y
# etcd-client en sus build/ durante el up (medido DAY303). No toca adapters ni cmake-build-* (CLion).
# [DUAL-COMP-D355] también plugin-loader/build-* (build-enterprise, que test-dual-compilation creaba antes de DAY355).
.PHONY: clean-host-builds
clean-host-builds:
	@test -f Makefile -a -d .git -a -f Vagrantfile || { echo "[CLEAN-HOST] FALLA: no estoy en la raiz del repo"; exit 1; }
	@echo "[CLEAN-HOST] borrando en el Mac: sniffer/build sniffer/build-* ml-detector/build ml-detector/build-* firewall-acl-agent/build firewall-acl-agent/build-* etcd-server/build etcd-server/build-* tools/build tools/build-* common/build host-engine/build correlation-engine/build libs/seed-client/build libs/correlation-v1/build libs/host-domain-v1/build crypto-transport/build etcd-client/build plugin-loader/build plugin-loader/build-*"
	@rm -rf sniffer/build sniffer/build-* ml-detector/build ml-detector/build-* firewall-acl-agent/build firewall-acl-agent/build-* etcd-server/build etcd-server/build-* tools/build tools/build-* common/build host-engine/build correlation-engine/build libs/seed-client/build libs/correlation-v1/build libs/host-domain-v1/build crypto-transport/build etcd-client/build plugin-loader/build plugin-loader/build-*
	@q=$$(ls -d sniffer/build sniffer/build-* ml-detector/build ml-detector/build-* firewall-acl-agent/build firewall-acl-agent/build-* etcd-server/build etcd-server/build-* tools/build tools/build-* common/build host-engine/build correlation-engine/build libs/seed-client/build libs/correlation-v1/build libs/host-domain-v1/build crypto-transport/build etcd-client/build plugin-loader/build plugin-loader/build-* 2>/dev/null | wc -l | tr -d ' '); if [ "$$q" != "0" ]; then echo "[CLEAN-HOST] FALLA: quedan $$q directorios"; exit 1; fi; echo "[CLEAN-HOST] PASA: 0 directorios de build en el Mac"

clean-all:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧹 NUCLEAR CLEAN - ALL Profiles + Libraries             ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Cleaning ALL component builds (legacy + profile-specific)..."
	@echo "  - Removing legacy build/ directories..."
	@vagrant ssh -c "rm -rf /vagrant/sniffer/build"
	@vagrant ssh -c "rm -rf /vagrant/ml-detector/build"
	@vagrant ssh -c "rm -rf /vagrant/firewall-acl-agent/build"
	@vagrant ssh -c "rm -rf /vagrant/etcd-server/build"
	@vagrant ssh -c "rm -rf /vagrant/tools/build"
	@echo "  - Removing profile-specific builds (production/debug/tsan/asan)..."
	@vagrant ssh -c "rm -rf /vagrant/sniffer/build-*"
	@vagrant ssh -c "rm -rf /vagrant/ml-detector/build-*"
	@vagrant ssh -c "rm -rf /vagrant/firewall-acl-agent/build-*"
	@vagrant ssh -c "rm -rf /vagrant/etcd-server/build-*"
	@vagrant ssh -c "rm -rf /vagrant/tools/build-*"
	@echo ""
	@echo "  - [ARGUS-CLEAN-D303] vault-client (common/build), host-engine, correlation-engine..."
	@$(MAKE) vault-client-clean
	@$(MAKE) host-engine-clean
	@$(MAKE) correlation-engine-clean
	@$(MAKE) clean-libs
	@echo ""
	@echo "✅ Nuclear clean complete - ALL builds + libraries removed"

distclean: clean-all
	@echo ""
	@echo "🧹 Cleaning protobuf artifacts..."
	@vagrant ssh -c "rm -f /vagrant/protobuf/network_security.pb.*"
	@vagrant ssh -c "rm -f /vagrant/protobuf/network_security_pb2.py"
	@echo ""
	@echo "✅ Distclean complete - System returned to pristine state"

# ============================================================================
# Test Targets (NEW - Day 57)
# ============================================================================
# UNIFIED TEST FRAMEWORK:
#   test-libs       - Run library tests (crypto-transport, etcd-client)
#   test-components - Run component tests (current profile)
#   test            - Run ALL tests (libs + components)
# ============================================================================

test-alert-client:
	@echo "Testing alert-client..."  # [COMMON-CTEST-D368] va en el etcd-server; antes lanzaba el ctest de common, sin él
	@vagrant ssh -c "cd $(ETCD_SERVER_BUILD_DIR) && ctest --no-tests=error -R '^test_alert_client$$' --output-on-failure"

test-libs:
	@echo "Testing seed-client..."
	@$(MAKE) seed-client-test
	@echo "Testing crypto-transport..."
	@$(MAKE) crypto-transport-test  # [ASSERT-CRYPTO-D350] sin «|| echo»: tapaba cualquier fallo (los 5 pasan, DAY350)
	@echo "Testing etcd-client..."
	@$(MAKE) etcd-client-test  # [ETCD-CLIENTE-GATE-D359] los 5, también el transporte mTLS y el lector del bloque etcd
	@echo "Testing common (vault-client, crypto_provider, autonomía, NTP)..."
	@$(MAKE) vault-client-test  # [COMMON-CTEST-D368] existían y el EMECAS no los lanzaba
	@echo "Testing plugin-loader..."
	@$(MAKE) plugin-loader-test
	@echo "Testing correlation-v1..."
	@$(MAKE) correlation-v1-test
	@echo "Testing host-domain-v1..."
	@$(MAKE) host-domain-v1-test
	@echo "Testing plugin-integ-test..."
	@$(MAKE) plugin-integ-test

# ============================================================================
# DDOS-KAGG-D273:MAKE  Agregador DDoS en-kernel (DAY 273)
#   sniffer-ddos-agg-test      parte pura (ctest, sin root). La corre tambien test-components.
#   sniffer-ddos-agg-bpf-test  BPF_PROG_TEST_RUN contra el sniffer.bpf.o real:
#                              requiere root y kernel con BPF; NO entra en test-all.
# ============================================================================
.PHONY: sniffer-ddos-agg-test sniffer-ddos-agg-bpf-test

sniffer-ddos-agg-test:
	@echo "🧪 test_ddos_kernel_agg (parte pura, sin root)..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target test_ddos_kernel_agg && ctest --no-tests=error -R test_ddos_kernel_agg --output-on-failure"

sniffer-ddos-agg-bpf-test:
	@echo "🧪 test_ddos_kernel_agg --bpf (requiere root y kernel con BPF)..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_ddos_kernel_agg && sudo ./test_ddos_kernel_agg --bpf ./sniffer.bpf.o"

# [SIN-FILTRO-D369] El sniffer mira todos los puertos: el sniffer.bpf.o recién compilado, con BPF_PROG_TEST_RUN (root). No
# toca el sniffer en marcha: carga su propia copia. En el EMECAS, después de test-plano-control.
.PHONY: test-sniffer-puertos
test-sniffer-puertos:
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_puertos_visibles && sudo timeout 300 ./test_puertos_visibles ./sniffer.bpf.o"

# [TRAMAS-D369] El sniffer ve el mismo paquete venga como venga la trama Ethernet. Igual que test-sniffer-puertos. Y
# [PROMISCUO-D370] pone sus interfaces en modo promiscuo.
.PHONY: test-sniffer-tramas
test-sniffer-tramas:
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_tramas_visibles test_promiscuo && sudo timeout 300 ./test_tramas_visibles ./sniffer.bpf.o && sudo timeout 60 ./test_promiscuo"

# ============================================================================
# DDOS-KREAD-D274:MAKE  Test del hilo lector DDoS (DAY 274): sin root, sin kernel.
# Registrado con add_test en sniffer/CMakeLists.txt: entra en cualquier ctest general.
# ============================================================================
.PHONY: sniffer-ddos-reader-test

sniffer-ddos-reader-test:
	@echo "🧪 test_ddos_kernel_reader (hilo + CSV, sin root ni kernel)..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target test_ddos_kernel_reader && ctest --no-tests=error -R test_ddos_kernel_reader --output-on-failure"

.PHONY: sniffer-ddos-board-test
# [DDOS-VWIN-D279:MAKE-TEST] tablero de ventanas por victima (snapshot + lookup, sin root ni kernel)
sniffer-ddos-board-test:
	@echo "🧪 test_ddos_victim_board (snapshot + lookup, sin root ni kernel)..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target test_ddos_victim_board && ctest --no-tests=error -R test_ddos_victim_board --output-on-failure"

test-components: correlation-engine-test
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 Running Component Tests [$(PROFILE)]                  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Testing Sniffer..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@echo ""
	@echo "Testing ML Detector..."
	@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@echo ""
	@echo "Testing etcd-server..."
	@vagrant ssh -c "cd $(ETCD_SERVER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@echo ""
	@echo "Testing Firewall ACL Agent..."
	@vagrant ssh -c "cd $(FIREWALL_BUILD_DIR) && ctest --no-tests=error -LE 'e2e|root|perf' --output-on-failure"
	@echo ""

# [JENKINS-SIN-ROOT-D364] Ansible corre en el defender como jenkins, no como root (también etcd-cluster-deploy): la clave de
# despliegue es suya. Lo comprueba make test-jenkins-sin-root.
deploy-configs:
	@echo "🚀 Desplegando configs por entorno (Ansible) (dev)..."
	@vagrant ssh defender -- -t "cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --diff"

# [JSON-DESPLEGADOS-D367] (Mac): solo los JSON del defender (sniffer, ml-detector, isolate y firewall), con el mismo playbook.
# Los componentes los leen de /etc/ml-defender, no del repo: pipeline-start lo hace siempre antes de arrancar. Si el
# pipeline está en marcha, sigue con el JSON con el que arrancó (reinicio=pendiente).
#   DEPLOY_LIMITE_S: segundos como mucho; entero > 0. Defecto 300: cuatro validaciones de hasta 30 s
#   (espera_validacion_s) más las conexiones.
# test-json-desplegados: lo desplegado es lo del repo, ficheros de root y no enlaces; y desplegar otra vez no cambia nada.
.PHONY: deploy-configs-pipeline test-json-desplegados
DEPLOY_LIMITE_S ?= 300
deploy-configs-pipeline:
	@perl scripts/emecas/con_limite.pl $(DEPLOY_LIMITE_S) vagrant ssh defender -c "cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/deploy_configs.yml --limit localhost,pipeline" < /dev/null

test-json-desplegados:
	@$(MAKE) --no-print-directory deploy-configs-pipeline > /tmp/argus_json_desplegados.txt 2>&1 || { cat /tmp/argus_json_desplegados.txt; exit 1; }
	@n=$$(grep -c 'resultado=sin_cambios' /tmp/argus_json_desplegados.txt); [ "$$n" = 4 ] || { cat /tmp/argus_json_desplegados.txt; echo "❌ desplegar otra vez: $$n de 4 sin_cambios"; exit 1; }; echo "PASA  desplegar otra vez: 4 de 4 sin_cambios"
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh defender -c "cd /tmp && sudo python3 -I /vagrant/scripts/despliegue/test_json_desplegados.py" < /dev/null

# [IPV6-REENVIO-D371] aRGus no activa el reenvío IPv6: ni el código lo pide ni el defender lo tiene con el sniffer en marcha.
# Primero, la comprobación contra un vagrant falso (sin VMs); después, el defender de verdad (necesita el pipeline arriba).
.PHONY: test-ipv6-sin-reenvio
test-ipv6-sin-reenvio:
	@bash scripts/testing/test_ipv6_sin_reenvio.sh
	@bash scripts/testing/ipv6_sin_reenvio.sh ansible/inventory/group_vars/all.yml
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh defender -c "sudo bash /vagrant/scripts/despliegue/test_captura_ipv6_vm.sh" < /dev/null

# [INVENTARIO-FUERA-D315] preproducción/producción: el inventario NO está en este repo (es público). Uso:
#   make deploy-configs-prod INVENTARIO=/ruta/fuera/del/repo/hosts.yml   (forma: ansible/inventory/ejemplo-preprod/)
deploy-configs-prod:
	@test -n "$(INVENTARIO)" || { echo "[ETCD-CONFIG-ENTORNO] falta INVENTARIO=<ruta del inventario de preproducción o producción, fuera de este repo; forma en ansible/inventory/ejemplo-preprod/>"; exit 1; }
	@test -f "$(INVENTARIO)" || { echo "[ETCD-CONFIG-ENTORNO] INVENTARIO=$(INVENTARIO) no existe"; exit 1; }
	@echo "🚀 Desplegando configs por entorno (Ansible) ($(INVENTARIO))..."
	@ansible-playbook -i "$(INVENTARIO)" ansible/playbooks/deploy_configs.yml --diff

# [PYARROW-D338] parquet-convert ya no instala pyarrow: lo instala la provisión del defender (pyarrow_instalar.sh, con
# su hash); aquí solo se comprueba que el import da la versión del lock desde /usr/local (una copia en ~/.local la
# taparía).
parquet-convert:
	@echo "📦 Checking pyarrow (provisioning/pyarrow/requirements.txt)..."
	@vagrant ssh defender -c "bash /vagrant/scripts/terceros/pyarrow_instalar.sh --comprobar"
	@echo "📦 Converting CSVs to Parquet..."
	@vagrant ssh -c "cd /vagrant/scripts/parquet && python3 generate_parquet.py"

# [PARQUET-SIN-NUMPY-D337] test_filas_ts.py (en el defender, con numpy bloqueado): las comprobaciones de
# timestamp_utc_ns de filas_ts.py, que validate_roundtrip.py usa, sin numpy; también contra una función que lo acepta
# todo. Va antes del roundtrip y después de parquet-convert, que comprueba pyarrow.
test-parquet: parquet-convert
	@vagrant ssh -c "cd /vagrant/scripts/parquet && python3 test_filas_ts.py"
	@vagrant ssh -c "cd /vagrant/scripts/parquet && python3 validate_roundtrip.py"

test-all: test-libs test-components test-provision-1 test-invariant-seed plugin-integ-test argus-network-isolate-test test-parquet host-engine-test
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ ALL TESTS COMPLETE                                    ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""

test: test-all
	@echo "💡 Tip: Use 'make test-libs' to test only libraries"
	@echo "💡 Tip: Use 'make test-components' to test only components"


# ============================================================================
# E2E Tests (DAY 159)
# test-e2e-synthetic: para componentes que sustituye, inyecta tráfico sintético
#                     y verifica contadores en logs. Rápido y determinista.
# 
# ============================================================================
# EMECAS / EMECAS++ — Gate de calidad aRGus NDR (Consejo DAY 165)
# Ejecutar SIEMPRE desde macOS host.
# emecas:   ciclo completo OSS — destroy + up + bootstrap + test-all + e2e
# emecas++: emecas + 3 Actos enterprise (Vault, rotación, fault injection)
# Decisión arquitectura: targets anidados (opción C, 8/8 Consejo)
# ============================================================================
# [ARGUS-GATE-EMECAS-D303] tras test-all, la puerta del firewall con root: test-firewall-e2e (falla con
# cualquier test saltado o una ejecucion de gtest de 0 tests) y test-firewall-perf (da numeros del
# entorno; falla solo si la medida es invalida). Heredan el PROFILE de la corrida: make emecas+++ PROFILE=production
emecas:
	@$(EMECAS_PY) inicio $(EMECAS_META_O)  # [EMECAS-PROGRESO-D322] avance: make emecas-progreso
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🏛️  EMECAS — OSS gate (destroy → up → bootstrap → test)  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@$(EMECAS_PASO) vagrant-destroy -- vagrant destroy -f
	@# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY341): con las VMs destruidas,
	@# dist/vendor/ vacío; en esta corrida el defender baja cada .deb de terceros una sola vez, de su mantenedor
	@$(EMECAS_PASO) cache-descargas-vaciar -- $(MAKE) cache-descargas-vaciar
	@$(EMECAS_PASO) clean-host-builds -- $(MAKE) clean-host-builds
	@# [RECURSOS-ANFITRION-D327] con las VMs ya destruidas (el Mac sin el lab): si faltan recursos no se sigue
	@$(EMECAS_PASO) anfitrion-recursos -- $(MAKE) anfitrion-recursos RECURSOS_PERFIL=emecas
	@# [EMECAS-TODO-D317] destroy -f borra todas las VMs: se levantan todas (Zeek y Wazuh incluidas; Acto IV de emecas+++)
	@# [KERNEL-HOMOGENEO-D329] DEBT-LAB-KERNEL-HOMOGENEO-001 (decisión de Alonso DAY329): primero solo apt-espera y
	@# debian-fecha (Debian en la fecha de all.yml), luego un reinicio para arrancar el kernel de esa fecha (reload
	@# vuelve a montar /vagrant) y después el aprovisionamiento entero, ya sobre ese kernel. kernel-homogeneo lo comprueba
	@$(EMECAS_PASO) vagrant-up -- vagrant up --provision-with apt-espera,debian-fecha $(EMECAS_VMS)
	@# [RELOAD-VBOXSVC-D372] no con `vagrant` + `reload`: consultaba a cada VM mientras se apagaba y tumbaba VBoxSVC
	@$(EMECAS_PASO) vagrant-reload -- bash scripts/emecas/lab_reiniciar.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)
	@# [RELOAD-ESTADO-D368] el veredicto, aparte: todas las VMs en running (DAY356 y DAY361)
	@$(EMECAS_PASO) vms-en-marcha -- $(MAKE) vms-en-marcha
	@$(EMECAS_PASO) vagrant-provision -- vagrant provision $(EMECAS_VMS)
	@$(EMECAS_PASO) kernel-homogeneo -- $(MAKE) kernel-homogeneo
	@$(EMECAS_PASO) montaje-vagrant -- $(MAKE) montaje-vagrant
	@$(EMECAS_PASO) sello-inicio -- vagrant ssh defender -c "mkdir -p /vagrant/logs/lab && date -u > /vagrant/logs/lab/emecas_inicio.stamp"
	@$(EMECAS_PASO) bootstrap -- $(MAKE) bootstrap
	@$(EMECAS_PASO) emecas-frescura -- $(MAKE) emecas-frescura
	@$(EMECAS_PASO) test-all -- $(MAKE) test-all
	@# [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisión de Alonso DAY352): la auditoría estática (cppcheck,
	@# semgrep y clang-tidy sobre todo el repo), justo tras test-all: el build de production ya está y un hallazgo se ve
	@# pronto. Antes, sus herramientas en el defender (fuera de la provisión base): semgrep y sus reglas, y clang-tidy
	@$(EMECAS_PASO) audit-semgrep -- $(MAKE) audit-semgrep
	@$(EMECAS_PASO) audit-clang-tidy-instalar -- $(MAKE) audit-clang-tidy-instalar
	@$(EMECAS_PASO) audit -- $(MAKE) audit
	@# [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5: argus-infra (VM etcd) y la vigilancia de 8e.4d (manager y argus-disco)
	@$(EMECAS_PASO) test-argus-infra -- $(MAKE) test-argus-infra
	@# [JENKINS-SIN-ROOT-D364] ni Jenkins ni Ansible, como root; antes de los dos tests que despliegan con esa clave
	@$(EMECAS_PASO) test-jenkins-sin-root -- $(MAKE) test-jenkins-sin-root
	@# [APLICAR-CONFIG-D366] la orden con la que se despliega, con el etcd-server en marcha
	@$(EMECAS_PASO) test-aplicar-config -- $(MAKE) test-aplicar-config
	@$(EMECAS_PASO) test-argus-ddos -- $(MAKE) test-argus-ddos
	@$(EMECAS_PASO) test-argus-deploy -- $(MAKE) test-argus-deploy
	@# [JSON-DESPLEGADOS-D367] el pipeline corre con lo que despliega Ansible, no con enlaces al repo
	@$(EMECAS_PASO) test-json-desplegados -- $(MAKE) test-json-desplegados
	@# [IPV6-REENVIO-D371] con el pipeline en marcha: es el sniffer quien lo activaba
	@$(EMECAS_PASO) test-ipv6-sin-reenvio -- $(MAKE) test-ipv6-sin-reenvio
	@$(EMECAS_PASO) test-pki-nodos -- $(MAKE) test-pki-nodos
	@# [EMECAS-PLANO-CONTROL-D327] DEBT-EMECAS-PLANO-CONTROL-001 (decisión de Alonso DAY326): el clúster etcd de verdad y
	@# su reinicio de uno en uno, en cada EMECAS. Medido DAY327: 55 s y 198 s; 0 CRITICAL de Falco; sus trazas Notice
	@# (495 en control-1) quedan antes de falco-silencio y fuera de la ventana de C8 de lab-e2e-vigilancia
	@$(EMECAS_PASO) test-etcd-cluster -- $(MAKE) test-etcd-cluster
	@$(EMECAS_PASO) test-etcd-reinicio -- $(MAKE) test-etcd-reinicio
	@$(EMECAS_PASO) test-clave-bronce -- $(MAKE) test-clave-bronce
	@$(EMECAS_PASO) test-vault-unseal -- $(MAKE) test-vault-unseal
	@$(EMECAS_PASO) test-falco-silencio -- $(MAKE) test-falco-silencio
	@$(EMECAS_PASO) test-zeek-instalar -- $(MAKE) test-zeek-instalar
	@$(EMECAS_PASO) test-anfitrion-recursos -- $(MAKE) test-anfitrion-recursos
	@$(EMECAS_PASO) test-kernel-homogeneo -- $(MAKE) test-kernel-homogeneo
	@$(EMECAS_PASO) test-montaje-vagrant -- $(MAKE) test-montaje-vagrant
	@$(EMECAS_PASO) test-vms-en-marcha -- $(MAKE) test-vms-en-marcha
	@$(EMECAS_PASO) test-lab-reiniciar -- $(MAKE) test-lab-reiniciar
	@$(EMECAS_PASO) test-lab-parar -- $(MAKE) test-lab-parar
	@$(EMECAS_PASO) test-c7-limite -- $(MAKE) test-c7-limite
	@$(EMECAS_PASO) test-onnxruntime-instalar -- $(MAKE) test-onnxruntime-instalar
	@$(EMECAS_PASO) test-vault-instalar -- $(MAKE) test-vault-instalar
	@$(EMECAS_PASO) test-arrow-instalar -- $(MAKE) test-arrow-instalar
	@$(EMECAS_PASO) test-etcd-instalar -- $(MAKE) test-etcd-instalar
	@$(EMECAS_PASO) test-lib-cache-fichero -- $(MAKE) test-lib-cache-fichero
	@$(EMECAS_PASO) test-lib-git-fijado -- $(MAKE) test-lib-git-fijado
	@$(EMECAS_PASO) test-libbpf-instalar -- $(MAKE) test-libbpf-instalar
	@$(EMECAS_PASO) test-cpphttplib-instalar -- $(MAKE) test-cpphttplib-instalar
	@$(EMECAS_PASO) test-etcdcpp-instalar -- $(MAKE) test-etcdcpp-instalar
	@$(EMECAS_PASO) test-kuzu-instalar -- $(MAKE) test-kuzu-instalar
	@$(EMECAS_PASO) test-temurin-instalar -- $(MAKE) test-temurin-instalar
	@$(EMECAS_PASO) test-python-apt -- $(MAKE) test-python-apt
	@$(EMECAS_PASO) test-apt-oficial-reintento -- $(MAKE) test-apt-oficial-reintento
	@$(EMECAS_PASO) test-apt-deb-fijado -- $(MAKE) test-apt-deb-fijado
	@$(EMECAS_PASO) test-cache-debian -- $(MAKE) test-cache-debian
	@$(EMECAS_PASO) test-ml-entreno -- $(MAKE) test-ml-entreno
	@$(EMECAS_PASO) test-pyarrow-instalar -- $(MAKE) test-pyarrow-instalar
	@$(EMECAS_PASO) test-semgrep-instalar -- $(MAKE) test-semgrep-instalar
	@$(EMECAS_PASO) test-semgrep-reglas-instalar -- $(MAKE) test-semgrep-reglas-instalar
	@$(EMECAS_PASO) test-suricata-reglas-instalar -- $(MAKE) test-suricata-reglas-instalar
	@$(EMECAS_PASO) test-clang-tidy-instalar -- $(MAKE) test-clang-tidy-instalar
	@$(EMECAS_PASO) test-clang-tidy-auditar -- $(MAKE) test-clang-tidy-auditar
	@$(EMECAS_PASO) test-audit-static -- $(MAKE) test-audit-static
	@$(EMECAS_PASO) test-audit-limites -- $(MAKE) test-audit-limites
	@$(EMECAS_PASO) test-vigilancia-reglas -- $(MAKE) test-vigilancia-reglas
	@$(EMECAS_PASO) test-vigilancia-disco -- $(MAKE) test-vigilancia-disco
	@# [AVISO-ADMIN-D367] los avisos urgentes a Discord, con un receptor falso: el EMECAS no manda nada fuera
	@$(EMECAS_PASO) test-vigilancia-aviso -- $(MAKE) test-vigilancia-aviso
	@$(EMECAS_PASO) test-veredicto-reinicio -- $(MAKE) test-veredicto-reinicio
	@$(EMECAS_PASO) test-parar-componente -- $(MAKE) test-parar-componente
	@$(EMECAS_PASO) test-vault-acto1 -- $(MAKE) test-vault-acto1
	@$(EMECAS_PASO) test-vault-acto3 -- $(MAKE) test-vault-acto3
	@$(EMECAS_PASO) test-emecas-run -- $(MAKE) test-emecas-run
	@$(EMECAS_PASO) test-emecas-paso -- $(MAKE) test-emecas-paso
	@$(EMECAS_PASO) test-argus-network-isolate-perfil -- $(MAKE) test-argus-network-isolate-perfil
	@$(EMECAS_PASO) test-firewall-ruta-config -- $(MAKE) test-firewall-ruta-config
	@$(EMECAS_PASO) test-ruta-config -- $(MAKE) test-ruta-config
	@$(EMECAS_PASO) test-nombre-proceso -- $(MAKE) test-nombre-proceso
	@$(EMECAS_PASO) test-plano-control -- $(MAKE) test-plano-control
	@$(EMECAS_PASO) test-sniffer-puertos -- $(MAKE) test-sniffer-puertos
	@$(EMECAS_PASO) test-sniffer-tramas -- $(MAKE) test-sniffer-tramas
	@$(EMECAS_PASO) test-firewall-e2e -- $(MAKE) test-firewall-e2e
	@$(EMECAS_PASO) test-firewall-perf -- $(MAKE) test-firewall-perf
	@$(EMECAS_PASO) test-bronce-sin-sinteticos -- $(MAKE) test-bronce-sin-sinteticos
	@$(EMECAS_PASO) test-e2e-synthetic -- $(MAKE) test-e2e-synthetic
	@# [FALCO-SILENCIO-D327] 0 CRITICAL de reglas argus_* en las VMs con Falco desde que se crearon; justo antes de
	@# lab-e2e, que las provoca a propósito (C5 de lab-e2e-vigilancia)
	@$(EMECAS_PASO) falco-silencio -- $(MAKE) falco-silencio
	@$(EMECAS_PASO) lab-e2e -- $(MAKE) lab-e2e LAB_E2E_EN_EMECAS=1
	@$(EMECAS_PY) fin $(EMECAS_META_O) emecas
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ EMECAS PASSED                                        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# [EMECAS-PROGRESO-D322] avance de EMECAS (petición de Alonso DAY322): cada paso de emecas, emecas++ y emecas+++ va
# envuelto por scripts/emecas/emecas_paso.py, que lo ejecuta igual (misma salida y código de salida) y apunta en
# logs/lab/emecas_progreso.txt cuándo empieza y acaba. Porcentaje y hora de fin, de los tiempos MEDIDOS en la última
# corrida buena de la misma meta (logs/lab/emecas_tiempos_<meta>.tsv). Desde otra terminal: make emecas-progreso.
# [EMECAS-RESUMEN-D322] cada corrida deja en logs/lab/emecas/<fecha>_<meta>/ la salida de cada paso (NN_<paso>.log) y
# resumen.md (al final y también si un paso falla); se guardan todas (decisiones de Alonso DAY322).
EMECAS_META := $(firstword $(filter emecas+++ emecas++ emecas,$(MAKECMDGOALS)))
EMECAS_META_O = $(or $(EMECAS_META),emecas)
EMECAS_PY := python3 scripts/emecas/emecas_paso.py
EMECAS_PASO = $(EMECAS_PY) paso $(EMECAS_META_O)
.PHONY: emecas-progreso test-emecas-paso
emecas-progreso:
	@$(EMECAS_PY) ver

# [RECURSOS-ANFITRION-D327] (Mac o Linux) recursos del anfitrión antes de EMECAS y de lab-e2e: carga a 5 min, swap, presión y
# nivel de memoria de macOS y disco libre contra los umbrales de scripts/emecas/recursos_anfitrion.json. Si falta
# alguno (o no se puede medir) no se arranca. RECURSOS_PERFIL: emecas (el Mac sin el lab; en la receta emecas va tras
# vagrant destroy) o lab_e2e (con el lab arriba; lo lanza lab-e2e cuando no viene de EMECAS).
# test-anfitrion-recursos (Mac o Linux): unittest con las medidas simuladas.
.PHONY: anfitrion-recursos test-anfitrion-recursos
RECURSOS_PERFIL ?= lab_e2e
anfitrion-recursos:
	@python3 -I scripts/emecas/recursos_anfitrion.py $(RECURSOS_PERFIL)

test-anfitrion-recursos:
	@python3 -I scripts/emecas/test_recursos_anfitrion.py

# [KERNEL-HOMOGENEO-D329] (Mac) DEBT-LAB-KERNEL-HOMOGENEO-001: todas las VMs del lab con sus fuentes de Debian en la
# fecha de ansible/inventory/group_vars/all.yml y EJECUTANDO el kernel de esa fecha (uname -r), el mismo en todas; con
# el tiempo límite de all.yml en cada llamada (scripts/emecas/con_limite.pl mata también los hijos de vagrant). Tras un
# vagrant up a mano las VMs siguen en el kernel de la caja hasta un vagrant reload: esto lo dice. EMECAS_VMS: la lista
# de VMs de EMECAS, una sola vez. test-kernel-homogeneo (Mac): el validador de all.yml y la comprobación con un vagrant
# falso (kernel sin arrancar, otra fecha, otro kernel, VM colgada, sin fecha, VM inexistente).
.PHONY: kernel-homogeneo test-kernel-homogeneo
EMECAS_VMS = defender client suricata zeek wazuh $(CONTROL_NODOS)
kernel-homogeneo:
	@bash scripts/emecas/kernel_homogeneo.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)

test-kernel-homogeneo:
	@ruby scripts/emecas/test_lab_comun.rb
	@python3 -I scripts/emecas/test_con_limite.py
	@bash scripts/emecas/test_provision_with.sh
	@bash scripts/emecas/test_kernel_homogeneo.sh
	@bash scripts/emecas/test_grub_disco.sh

# [MONTAJE-VAGRANT-D359] (Mac) DEBT-LAB-RUNTIME-STANDARD-001, parte e: en todas las VMs, /vagrant con dmode=775,fmode=775,
# exec, y un .sh en 644 del repo se ejecuta por su ruta. test-montaje-vagrant (Mac, sin VMs): el Vagrantfile lo declara
# igual en todas, y la comprobación con un vagrant falso.
.PHONY: montaje-vagrant test-montaje-vagrant
montaje-vagrant:
	@bash scripts/emecas/montaje_vagrant.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)

test-montaje-vagrant:
	@bash scripts/emecas/test_montaje_vagrant.sh

# [RELOAD-ESTADO-D368] (Mac o Linux) DEBT-EMECAS-RELOAD-ESTADO-001: todas las VMs del lab en running; si no, cuáles, desde
# cuándo y cuándo arrancó VBoxSVC. test-vms-en-marcha (Mac o Linux, sin VMs): con un vagrant y un VBoxManage falsos.
.PHONY: vms-en-marcha test-vms-en-marcha
vms-en-marcha:
	@bash scripts/emecas/vms_en_marcha.sh ansible/inventory/group_vars/all.yml $(EMECAS_VMS)

test-vms-en-marcha:
	@bash scripts/emecas/test_vms_en_marcha.sh

# [RELOAD-VBOXSVC-D372] (Mac o Linux, sin VMs) DEBT-EMECAS-RELOAD-VBOXSVC-001: lab_reiniciar.sh, el paso vagrant-reload del
# EMECAS, con un vagrant y un VBoxManage falsos. Alrededor de 1 min (dos casos esperan el límite).
.PHONY: test-lab-reiniciar
test-lab-reiniciar:
	@bash scripts/emecas/test_lab_reiniciar.sh

# [C7-LIMITE-D329] (Mac) DEBT-E2E-VAGRANT-SSH-SIN-LIMITE-001: el examinador de C7 (d322_reinicio_vault.sh) con un
# vagrant falso: con la VM sana PASA; con la previa, systemd, el arranque o la VM entera sin contestar da ❌ con el paso
# y en su límite, y si no contesta la previa no reinicia nada. Unos 4 min (el caso de systemd espera sus 120 s + límite).
.PHONY: test-c7-limite
test-c7-limite:
	@bash scripts/etcd_ha/test_d322_limite.sh

# [TERCEROS-ONNX-D330] test-onnxruntime-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/
# onnxruntime_instalar.sh (VERSION, SHA512, y qué se saca del paquete y qué no), también contra funciones que lo aceptan todo.
.PHONY: test-onnxruntime-instalar
test-onnxruntime-instalar:
	@bash scripts/terceros/test_onnxruntime_instalar.sh

# [TERCEROS-VAULT-D333] test-vault-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/vault_instalar.sh
# (VERSION, versión del binario, anillo de antes de la rotación) y provisioning/vault/{VERSION,CLAVE}, también contra
# funciones que lo aceptan todo.
.PHONY: test-vault-instalar
test-vault-instalar:
	@bash scripts/terceros/test_vault_instalar.sh

# [TERCEROS-ARROW-D333] test-arrow-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/arrow_instalar.sh
# (VERSION, quién firma el InRelease según gpgv, versiones de libarrow-dev y libparquet-dev) y
# provisioning/arrow/{VERSION,CLAVE}, también contra funciones que lo aceptan todo.
.PHONY: test-arrow-instalar
test-arrow-instalar:
	@bash scripts/terceros/test_arrow_instalar.sh

# [TERCEROS-ETCD-D334] test-etcd-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/etcd_instalar.sh
# (VERSION, SHA256, versión de los tres binarios, qué se saca del tarball y qué no) y provisioning/etcd/{VERSION,SHA256},
# también contra funciones que lo aceptan todo.
.PHONY: test-etcd-instalar
test-etcd-instalar:
	@bash scripts/terceros/test_etcd_instalar.sh

# [CACHE-DESCARGAS-D345] test-lib-cache-fichero (Mac, sin VMs ni red): cf_sha256, cf_comprobado y cf_fichero_obtener
# (descarga, cache y directo) de scripts/terceros/lib_cache_fichero.sh, la caché por corrida de los ficheros de terceros
# que no son .deb (hoy, el tarball de etcd), con un wget de juguete que cuenta las descargas; también contra funciones
# que lo aceptan todo.
.PHONY: test-lib-cache-fichero
test-lib-cache-fichero:
	@bash scripts/terceros/test_lib_cache_fichero.sh

# [TERCEROS-GIT-FIJADO-D335] test-lib-git-fijado (Mac, sin VMs ni red): las funciones de scripts/terceros/lib_git_fijado.sh
# (VERSION, COMMIT y el tag contra el commit fijado, con un repositorio git de juguete y un tag movido), las que
# comparten los instaladores que traen código de terceros por git; también contra funciones que lo aceptan todo.
.PHONY: test-lib-git-fijado
test-lib-git-fijado:
	@bash scripts/terceros/test_lib_git_fijado.sh

# [TERCEROS-LIBBPF-D334] test-libbpf-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/libbpf_instalar.sh
# (a qué libbpf.so.1 resuelve ldconfig y qué se exige de la carga) y provisioning/libbpf/{VERSION,COMMIT}, también contra
# funciones que lo aceptan todo. Versión, COMMIT y tag, en test-lib-git-fijado desde DAY335.
.PHONY: test-libbpf-instalar
test-libbpf-instalar:
	@bash scripts/terceros/test_libbpf_instalar.sh

# [TERCEROS-HTTPLIB-D335] test-cpphttplib-instalar (Mac, sin VMs ni red): las funciones de
# scripts/terceros/cpphttplib_instalar.sh (versión de la cabecera, la marca con el commit y el sha256 de la httplib.h
# instalada) y provisioning/cpp-httplib/{VERSION,COMMIT}, también contra funciones que lo aceptan todo. El tag contra el
# commit y los reintentos, en test-lib-git-fijado.
.PHONY: test-cpphttplib-instalar
test-cpphttplib-instalar:
	@bash scripts/terceros/test_cpphttplib_instalar.sh

# [TERCEROS-ETCDCPP-D335] test-etcdcpp-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/etcdcpp_instalar.sh
# (versión del fichero de CMake, la marca con el commit y el sha256 de la libetcd-cpp-api.so instalada) y
# provisioning/etcd-cpp-apiv3/{VERSION,COMMIT}, también contra funciones que lo aceptan todo. El tag contra el commit y
# los reintentos, en test-lib-git-fijado.
.PHONY: test-etcdcpp-instalar
test-etcdcpp-instalar:
	@bash scripts/terceros/test_etcdcpp_instalar.sh

# [TERCEROS-KUZU-D335] test-kuzu-instalar (Mac, sin VMs ni red): las funciones de scripts/terceros/kuzu_instalar.sh
# (VERSION, SHA256, qué se saca del tarball y qué no, la marca con el SHA256 y el de los tres ficheros instalados) y
# provisioning/kuzu/{VERSION,SHA256}, también contra funciones que lo aceptan todo.
.PHONY: test-kuzu-instalar
test-kuzu-instalar:
	@bash scripts/terceros/test_kuzu_instalar.sh

# [TERCEROS-TEMURIN-D335] test-temurin-instalar (Mac, sin VMs ni red): las funciones de
# scripts/terceros/temurin_instalar.sh (VERSION del paquete, qué dice java -version de esa versión) y
# provisioning/temurin/{VERSION,CLAVE}, también contra funciones que lo aceptan todo. La clave contra sus huellas, en
# repo_oficial (lib_apt_oficial.sh).
.PHONY: test-temurin-instalar
test-temurin-instalar:
	@bash scripts/terceros/test_temurin_instalar.sh

# [PYTHON-APT-D336] test-python-apt (Mac, sin VMs ni red): las funciones de scripts/terceros/python_apt.sh (de dónde
# resuelve un import, qué línea instala con pip) y el Vagrantfile (sin pip3 install de jinja2 ni cryptography, con
# python3-jinja2 y python3-cryptography en el apt-get de Python, dos llamadas a python_apt.sh), también contra
# funciones que lo aceptan todo. En el defender lo comprueba la propia provisión.
.PHONY: test-python-apt
test-python-apt:
	@bash scripts/terceros/test_python_apt.sh

# [APT-REINTENTO-D336] test-apt-oficial-reintento (Mac, sin VMs ni red): actualizar_indices, ao_esperas y
# ao_version_visible de scripts/vigilancia/lib_apt_oficial.sh con apt-get y apt-cache de juguete (503 con y sin
# --error-on=any, como se midió en DAY336), provisioning/apt-oficial/ESPERAS_S y quién los llama; también contra las
# funciones de antes y contra funciones que lo aceptan todo.
.PHONY: test-apt-oficial-reintento
test-apt-oficial-reintento:
	@bash scripts/vigilancia/test_apt_oficial_reintento.sh

# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY336 y DAY341).
# cache-descargas-vaciar (Mac, paso del EMECAS tras vagrant-destroy): escribe el valor aplicado de
# argus_lab_cache_descargas (all.yml, validado por scripts/emecas/lab_comun.rb) y su descripción, y vacía dist/vendor/
# (dice cada fichero que borra). Así, en cada corrida el defender baja cada .deb de terceros una sola vez, de su
# mantenedor, y lo comprueba con provisioning/<producto>/SHA256; con la caché encendida, las demás VMs lo toman de ahí.
# test-apt-deb-fijado (Mac, sin VMs ni red): ao_sha256_esperado, ao_deb_comprobado, ao_deb_obtener (descarga, cache y
# directo) y ao_instalar_deb_fijado de scripts/vigilancia/lib_apt_oficial.sh con apt-get, apt-cache, apt-mark,
# dpkg-deb y dpkg-query de juguete; provisioning/falco/SHA256 y quién usa todo esto; también contra funciones que lo
# aceptan todo.
.PHONY: cache-descargas-vaciar test-apt-deb-fijado
cache-descargas-vaciar:
	@ruby scripts/emecas/lab_comun.rb cache ansible/inventory/group_vars/all.yml > /dev/null
	@mkdir -p dist/vendor
	@find dist/vendor -mindepth 1 -maxdepth 1 -print -delete
	@echo "[CACHE-DESCARGAS-D341] dist/vendor/ vacío"

test-apt-deb-fijado:
	@bash scripts/vigilancia/test_apt_deb_fijado.sh

# [CACHE-DEBIAN-D364] DEBT-LAB-CACHE-DEBIAN-001 (decisión de Alonso DAY364): los .deb de Debian se conservan entre corridas en
# dist/cache-debian/ (unos 620 MB) para no bajarlos 8 veces de snapshot.debian.org en cada EMECAS; los comprueba
# scripts/emecas/cache_debian.sh. El EMECAS no la vacía.
#   cache-debian-vaciar   la vacía: al subir argus_debian_snapshot (los de la fecha vieja sobran) o para probar sin caché
#   cache-debian-sembrar  la llena con lo que ya tienen las VMs encendidas, sin usar la red
#   test-cache-debian     (defender) la comprobación, con ficheros de juguete: también que rechaza un paquete manipulado
.PHONY: cache-debian-vaciar cache-debian-sembrar test-cache-debian
CACHE_DEBIAN_VMS := defender client suricata zeek wazuh control-1 control-2 control-3
cache-debian-vaciar:
	@mkdir -p dist/cache-debian
	@find dist/cache-debian -mindepth 1 -maxdepth 1 -name '*.deb' -delete
	@echo "[CACHE-DEBIAN-D364] dist/cache-debian/ vacío"

cache-debian-sembrar:
	@for v in $(CACHE_DEBIAN_VMS); do echo "── $$v"; \
	  vagrant ssh $$v -c "sudo bash /vagrant/scripts/emecas/cache_debian.sh instalar /vagrant/dist/cache-debian && sudo bash /vagrant/scripts/emecas/cache_debian.sh recoger /vagrant/dist/cache-debian" < /dev/null || exit 1; \
	done
	@echo "[CACHE-DEBIAN-D364] $$(find dist/cache-debian -name '*.deb' | wc -l | tr -d ' ') paquetes, $$(du -sh dist/cache-debian | cut -f1)"

test-cache-debian:
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh defender -c "bash /vagrant/scripts/emecas/test_cache_debian.sh" < /dev/null

# [ML-ENTRENO-D337] ml-entreno (opcional, fuera del EMECAS): el entorno de entrenamiento de las cabezas ML en el
# defender, en el venv /opt/argus/ml-entreno, desde provisioning/ml-entreno/requirements.txt (el cierre entero, con
# --require-hashes --no-deps); si ya está, no baja nada. Uso:
#   vagrant ssh defender -c "/opt/argus/ml-entreno/bin/python3 /vagrant/ml-training/scripts/ddos_detection/<script>"
# test-ml-entreno (Mac, sin VMs ni red): el lock, la comparación con pip freeze, que el Vagrantfile ya no instala el
# entorno ML y que el fichero de antes no existe; también contra funciones que lo aceptan todo.
.PHONY: ml-entreno test-ml-entreno
ml-entreno:
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/terceros/ml_entreno_instalar.sh"

test-ml-entreno:
	@bash scripts/terceros/test_ml_entreno.sh

# [PYARROW-D338] test-pyarrow-instalar (Mac, sin VMs ni red): el lock provisioning/pyarrow/requirements.txt, las
# funciones de pyarrow_instalar.sh (con python3, pip3 e id de juguete), que el Vagrantfile lo llama y que ni el
# Makefile ni el Vagrantfile instalan pyarrow con pip; también contra funciones que lo aceptan todo.
.PHONY: test-pyarrow-instalar
test-pyarrow-instalar:
	@bash scripts/terceros/test_pyarrow_instalar.sh

# [SEMGREP-D340] test-semgrep-instalar (Mac, sin VMs ni red): el lock provisioning/semgrep/requirements.txt, las
# funciones de semgrep_instalar.sh, que el Vagrantfile ya no instala con pip ni semgrep ni nada de su cierre, y que
# contrib/audit/audit.mk instala (make audit-semgrep) y usa el semgrep del venv; también contra funciones que lo
# aceptan todo.
.PHONY: test-semgrep-instalar
test-semgrep-instalar:
	@bash scripts/terceros/test_semgrep_instalar.sh

# [SEMGREP-REGLAS-D346] test-semgrep-reglas-instalar (Mac, sin VMs ni red): semgrep_reglas_instalar.sh contra un
# repositorio de reglas de juguete (commit fijado, sin bajar dos veces, sin c/, commit ausente: el destino queda
# como estaba), provisioning/semgrep-reglas/COMMIT y su cableado en audit.mk; también contra funciones que lo
# aceptan todo.
.PHONY: test-semgrep-reglas-instalar
test-semgrep-reglas-instalar:
	@bash scripts/terceros/test_semgrep_reglas_instalar.sh

# [SURICATA-REGLAS-D353] test-suricata-reglas-instalar (Mac, sin VMs ni red): las funciones de
# scripts/terceros/suricata_reglas_instalar.sh (provisioning/suricata-reglas/URL, versión de suricata -V, nombre en la
# caché de suricata-update medido DAY353, md5 publicado, descarga comprobada con un wget de juguete: md5 distinto, ET
# publicando entre tarball y .md5, sin .md5, tarball vacío, http://) y su cableado en el Vagrantfile; también contra
# funciones que lo aceptan todo.
.PHONY: test-suricata-reglas-instalar
test-suricata-reglas-instalar:
	@bash scripts/terceros/test_suricata_reglas_instalar.sh

# [CLANG-TIDY-D350] test-clang-tidy-instalar (Mac, sin VMs ni red): las funciones de clang_tidy_instalar.sh,
# provisioning/clang-tidy/PAQUETES (las versiones medidas DAY350), su cableado en audit.mk (make
# audit-clang-tidy-instalar) y que el Vagrantfile no lo instala; también contra funciones que lo aceptan todo.
# [CLANG-TIDY-D350] test-clang-tidy-auditar (Mac, sin VMs ni red): las funciones de contrib/audit/clang_tidy_auditar.sh
# con datos fabricados, el .clang-tidy único de la raíz, la lista de componentes, CMAKE_EXPORT_COMPILE_COMMANDS en cada
# uno y el cableado de make audit-clang-tidy; también contra funciones que lo aceptan todo.
.PHONY: test-clang-tidy-auditar
test-clang-tidy-auditar:
	@bash contrib/audit/test_clang_tidy_auditar.sh

.PHONY: test-clang-tidy-instalar
test-clang-tidy-instalar:
	@bash scripts/terceros/test_clang_tidy_instalar.sh

# [CPPCHECK-TODO-REPO-D349] make audit-static: el cableado de contrib/audit/audit.mk (todo el repo, sobre una copia) y,
# con ficheros fabricados, que argus.cfg y --library=googletest hacen falta y bastan. En el defender (su cppcheck).
.PHONY: test-audit-static
test-audit-static:
	@vagrant ssh defender -c "bash /vagrant/contrib/audit/test_audit_static.sh"

# [AUDIT-EMECAS-D352] test-audit-limites (Mac, sin VMs ni red): en contrib/audit/audit.mk toda llamada al defender con
# su nombre y con con_limite.pl; con un vagrant falso, que el límite corta una llamada que no contesta y que una que
# contesta pasa; y que el EMECAS pasa audit-semgrep, audit-clang-tidy-instalar y audit justo tras test-all. Cada
# comprobación, también contra un fichero roto a propósito.
.PHONY: test-audit-limites
test-audit-limites:
	@bash contrib/audit/test_audit_limites.sh

# Tests del ayudante del avance (unittest, biblioteca estándar, directorio temporal; Mac)
test-emecas-paso:
	@python3 scripts/emecas/test_emecas_paso.py

# [EMECAS-RUN-DOBLE-D358] emecas_run.sh no lanza con otra corrida viva, aunque su lanzador haya muerto, y emecas_watch.sh lo
# dice. Con ps, make y caffeinate falsos, en un directorio temporal (Mac, sin VMs).
.PHONY: test-emecas-run
test-emecas-run:
	@bash scripts/emecas/test_emecas_run.sh

# [ARGUS-CLEAN-D303] emecas-frescura: cada binario del pipeline existe en build-$(PROFILE), build-active
# apunta ahi y es mas nuevo que el sello escrito tras clean-all. Fuera de EMECAS, sin sello:
#   vagrant ssh defender -c "bash /vagrant/scripts/emecas/emecas_frescura.sh production"
.PHONY: emecas-frescura
emecas-frescura:
	@vagrant ssh defender -c "bash /vagrant/scripts/emecas/emecas_frescura.sh $(PROFILE) /vagrant/logs/lab/emecas_inicio.stamp"

# [ARGUS-LAB-E2E-D303] E2E del lab con PASA/FALLA (decision de Alonso DAY303: EMECAS estricto y determinista).
# Cada objetivo prepara el client, corre el E2E (que para al primer fallo) y aplica su veredicto (rc 0 = PASA).
# Corridas en logs/lab/$(LAB_E2E_DIA)/lab_*/. Duracion total de lab-e2e: ~70 min.
# lab_corrida_defender.sh exige DIA con formato dayNNN (medido DAY303)
LAB_E2E_DIA ?= day303
.PHONY: lab-e2e lab-e2e-prep lab-e2e-reinicio-antes lab-e2e-reinicio-ordenada lab-e2e-reinicio-kill9 test-veredicto-reinicio lab-e2e-protegidos lab-e2e-mitigacion lab-e2e-vigia lab-e2e-antispoof lab-e2e-reinicio-etcd lab-test-limpia-kernel lab-kernel-limpio lab-e2e-latido lab-e2e-vigilancia lab-e2e-aceptado
lab-e2e-prep:
	@echo "[LAB-E2E] client: alias 192.168.100.51 en eth1 y MAC de 192.168.100.1 en la tabla de vecinos"
	@vagrant ssh client -c "ip -4 addr show dev eth1 | grep -q 192.168.100.51 || sudo ip addr add 192.168.100.51/24 dev eth1; ping -c 3 -W 1 -I eth1 192.168.100.1 > /dev/null 2>&1; ip -4 addr show dev eth1 | grep -q 192.168.100.51 && ip neigh show 192.168.100.1 dev eth1 | grep -q lladdr && ip neigh show 192.168.100.1 dev eth1" || { echo "[LAB-E2E] FALLA: client sin alias .51 o sin MAC de .1"; exit 1; }

lab-e2e-reinicio-antes:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d300_reinicio_e2e.sh antes lab_reinicio_antes
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/d303_veredicto_reinicio.sh antes /vagrant/logs/lab/$(LAB_E2E_DIA)/lab_reinicio_antes"

lab-e2e-reinicio-ordenada:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d300_reinicio_e2e.sh ordenada lab_reinicio_ordenada
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/d303_veredicto_reinicio.sh ordenada /vagrant/logs/lab/$(LAB_E2E_DIA)/lab_reinicio_ordenada"

lab-e2e-reinicio-kill9:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d300_reinicio_e2e.sh kill9 lab_reinicio_kill9
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/d303_veredicto_reinicio.sh kill9 /vagrant/logs/lab/$(LAB_E2E_DIA)/lab_reinicio_kill9"

# [REINICIO-R3-CONTADOR-D347] el R3 del veredicto del reinicio contra logs fabricados (9 casos; DAY347: 84 marcas
# tras el reinicio con el detalle topado a 10 por periodo). En el defender: mismo awk (mawk) que el veredicto del lab.
# [REINICIO-R2-VICTIMA-D357] y el R2 de ordenada y kill9 (DAY357: dos victimas bajo presion, estado bien restaurado).
test-veredicto-reinicio:
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/test_d303_veredicto_r3.sh"
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/test_d303_veredicto_r2.sh"
	@vagrant ssh defender -c "cd /tmp && python3 -I /vagrant/scripts/timebase/test_d372_aceptado.py"  # [ACEPTADO-E2E-D372]

# [ACEPTADO-E2E-D372] el administrador acepta un tráfico (argus-ddos) y el firewall deja de actuar; lo retira y vuelve a actuar.
# Teclea la decisión en un terminal de verdad. Guarda y repone lo aceptado en el lab. Necesita client y wazuh. ~10 min.
lab-e2e-aceptado:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d372_aceptado_e2e.sh lab_aceptado

lab-e2e-protegidos:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d300_protegidos_e2e.sh lab_protegidos
	@vagrant ssh defender -c "bash /vagrant/scripts/timebase/d303_veredicto_protegidos.sh /vagrant/logs/lab/$(LAB_E2E_DIA)/lab_protegidos"

lab-e2e-mitigacion:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/timebase/d302_mitigacion_e2e.sh lab_mitigacion

# [PROTEGIDOS-VIGIA-D320] ADR-060 D8, 8e.4a: el vigía kernel <-> manifiesto con el pipeline vivo (dry_run=false SOLO
# durante la prueba; el JSON se restaura con cmp). Estropea el set y la cadena cuatro veces y exige que cada una se
# reconcilie en <= comprobacion_kernel_sec + 5 s. Deja el pipeline parado, como lab-e2e-mitigacion. ~4 min.
lab-e2e-vigia:
	DIA=$(LAB_E2E_DIA) bash scripts/etcd_ha/d320_vigia_e2e.sh lab_vigia_$$(date -u +%Y%m%dT%H%M%SZ)

# [PROTEGIDOS-ANTISPOOF-D320] ADR-060 D8, 8e.4b: antispoofing con la MITIGACION REAL (dry_run=false, habilitada=true
# SOLO durante la prueba). Firma una entrada de prueba (.62 por eth2 con una MAC falsa) y la quita al acabar; el client
# falsifica .62 (SPOOF-MAC) y un netns del defender falsifica .20 (SPOOF-IF); el trafico legitimo de .20 suma 0. Necesita
# las VMs client y etcd. Deja el pipeline parado. ~5 min.
lab-e2e-antispoof:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/etcd_ha/d320_antispoof_e2e.sh lab_antispoof_$$(date -u +%Y%m%dT%H%M%SZ)

# [PROTEGIDOS-LIMPIEZA-D320] los E2E con la mitigación real (mitigacion, vigia, antispoof) dejan el pipeline parado y
# limpian el kernel en su trap con scripts/etcd_ha/d320_limpia_kernel.sh (cadena del filtro, cadena raw del antispoofing
# y sus sets; medido DAY320: sin la raw quedaban sets=1). lab-test-limpia-kernel prueba el ayudante en el defender con
# nombres propios (no toca los del pipeline); lab-kernel-limpio comprueba, sin tocar nada (--contar), que tras cada uno
# no queda nada con los nombres de firewall.json. Pipeline parado: si está vivo, sus cadenas y sets son legítimos.
lab-test-limpia-kernel:
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/etcd_ha/test_d320_limpia_kernel.sh" 2>/dev/null | tr -d '\r' | grep -v '^\[argus\]' > /tmp/argus_test_limpia.txt; cat /tmp/argus_test_limpia.txt; grep -qE '^([0-9]+)/\1 PASA' /tmp/argus_test_limpia.txt || { echo "[LAB-E2E] FALLA: test_d320_limpia_kernel"; exit 1; }

lab-kernel-limpio:
	@n=$$(python3 -c 'import json; d = json.load(open("firewall-acl-agent/config/firewall.json")); p = d.get("protegidos", {}); a = p.get("antispoof", {}); print(d["iptables"]["chain_name"], a.get("cadena", "ARGUS_ANTISPOOF"), a.get("set_redes", "ml_defender_prot_redes"), a.get("set_ips_mac", "ml_defender_prot_ipmac"), a.get("set_mac", "ml_defender_prot_mac"), d["ipsets"]["blacklist"]["set_name"], p.get("set_name", "ml_defender_protegidos"))') || { echo "[LAB-E2E] FALLA: no leo firewall.json"; exit 1; }; \
	vagrant ssh defender -c "sudo bash /vagrant/scripts/etcd_ha/d320_limpia_kernel.sh --contar $$n" 2>/dev/null | tr -d '\r' | grep -v '^\[argus\]' > /tmp/argus_kernel_limpio.txt; cat /tmp/argus_kernel_limpio.txt; \
	grep -qx '    quedan raw=0 filter=0 sets=0' /tmp/argus_kernel_limpio.txt && echo "[LAB-E2E] kernel limpio ($$n)" || { echo "[LAB-E2E] FALLA: restos en el kernel del defender (sudo bash /vagrant/scripts/etcd_ha/d320_limpia_kernel.sh $$n)"; exit 1; }

# [REINICIO-VM-D317] sexto E2E: reinicia el etcd-server de la VM etcd con el pipeline vivo (scripts/etcd_ha/d317_reinicio_vm.sh,
# veredicto PASA/FALLA). Requiere el pipeline arrancado: va al final de lab-e2e, tras la restauración. El nombre de la
# corrida lleva la fecha (el instrumento no reescribe una corrida y EMECAS se repite). ~10 min.
lab-e2e-reinicio-etcd:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/etcd_ha/d317_reinicio_vm.sh lab_reinicio_etcd_$$(date -u +%Y%m%dT%H%M%SZ)

# [LATIDO-DATOS-D321] ADR-060 8e.4c (H-H y H-F): la versión del manifiesto que el firewall manda en su latido frente a la
# publicada, como la enseña pipeline-status (etcd_vm_estado.sh), y la línea [PROTEGIDOS-RP-FILTER] del agente. Desfase
# de verdad con protegidos.consulta_sec=3600 SOLO durante la prueba (el JSON se restaura con cmp); publica y retira una
# entrada de prueba con argus-infra. No toca dry_run ni la mitigación. Necesita la VM etcd. Deja el pipeline parado. ~8 min.
lab-e2e-latido:
	DIA=$(LAB_E2E_DIA) bash scripts/etcd_ha/d321_latido_e2e.sh lab_latido_$$(date -u +%Y%m%dT%H%M%SZ)

# [VIGILANCIA-E2E-D322] ADR-060 8e.4d-3: la vigilancia de aRGus (Wazuh y Falco), comprobada en el alerts.json del
# manager (VM wazuh): FIM en /etc/argus-pki, umbral del disco, audit de Vault inmutable, lectura ajena y intento
# fallido de leer una clave (Falco), trazas de un etcd-vm-check con etcd parado (C8: solo mide), reinicio de Vault sin
# Vagrant (d322_reinicio_vault.sh) y una divergencia del vigía (d320_vigia_e2e.sh con D320_EVENTOS=E1). Necesita las
# VMs defender, client, etcd y wazuh. Deja el pipeline parado. ~10 min.
lab-e2e-vigilancia:
	@$(MAKE) lab-e2e-prep
	DIA=$(LAB_E2E_DIA) bash scripts/vigilancia/lab_e2e_vigilancia.sh lab_vigilancia_$$(date -u +%Y%m%dT%H%M%SZ)

lab-e2e:
	@echo "[LAB-E2E] inicio $$(date '+%F %T'): reinicio antes/ordenada/kill9, aceptado, protegidos, mitigacion, vigia, antispoof, latido, vigilancia, reinicio del etcd-server"
	@$(if $(LAB_E2E_EN_EMECAS),echo "[LAB-E2E] recursos del anfitrion: ya comprobados en EMECAS (paso anfitrion-recursos)",$(MAKE) --no-print-directory anfitrion-recursos RECURSOS_PERFIL=lab_e2e)
	$(MAKE) lab-test-limpia-kernel
	$(MAKE) lab-e2e-reinicio-antes
	$(MAKE) lab-e2e-reinicio-ordenada
	$(MAKE) lab-e2e-reinicio-kill9
	$(MAKE) lab-e2e-aceptado
	$(MAKE) lab-e2e-protegidos
	$(MAKE) lab-e2e-mitigacion
	$(MAKE) lab-kernel-limpio
	$(MAKE) lab-e2e-vigia
	$(MAKE) lab-kernel-limpio
	$(MAKE) lab-e2e-antispoof
	$(MAKE) lab-kernel-limpio
	$(MAKE) lab-e2e-latido
	$(MAKE) lab-e2e-vigilancia
	$(MAKE) lab-kernel-limpio
	@echo "[LAB-E2E] [ARGUS-LAB-RESTORE-D303] los E2E paran el pipeline: se deja arrancado, como se encontro"
	$(MAKE) pipeline-start > /tmp/argus_lab_e2e_restore.txt 2>&1 || { tail -n 20 /tmp/argus_lab_e2e_restore.txt; echo "[LAB-E2E] FALLA: pipeline-start al restaurar"; exit 1; }
	@# [ARGUS-LAB-RESTORE-D303] patron estricto: pgrep -a -f se imprime a si mismo y su linea contiene STOPPED
	@if grep -E '^[[:space:]]*❌.*STOPPED' /tmp/argus_lab_e2e_restore.txt; then echo "[LAB-E2E] FALLA: componente STOPPED al restaurar"; exit 1; fi
	@n=$$(grep -c -E '^[[:space:]]+✅ (etcd-server|ml-detector|sniffer|firewall):' /tmp/argus_lab_e2e_restore.txt); if [ "$$n" -lt 4 ]; then echo "[LAB-E2E] FALLA: solo $$n de 4 componentes RUNNING al restaurar"; exit 1; fi; echo "[LAB-E2E] restaurado: $$n de 4 componentes RUNNING"
	$(MAKE) lab-e2e-reinicio-etcd
	@echo "[LAB-E2E] PASA todos los E2E del lab $$(date '+%F %T')"


emecas++: emecas
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🏛️  EMECAS++ — Enterprise gate (3 Actos)                 ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "══ Acto I — Arranque nominal con Vault ══"
	@$(EMECAS_PASO) test-e2e-vault -- $(MAKE) test-e2e-vault
	@echo ""
	@echo "══ Acto II — Rotación controlada (pipeline sintético) ══"
	@$(EMECAS_PASO) test-e2e-synthetic-full -- $(MAKE) test-e2e-synthetic-full
	@$(EMECAS_PASO) test-e2e-synthetic-firewall -- $(MAKE) test-e2e-synthetic-firewall
	@echo ""
	@echo "══ Acto III — Fallo Vault controlado (token revocation) ══"
	@$(EMECAS_PASO) vault-fault-inject -- $(MAKE) vault-fault-inject
	@$(EMECAS_PY) fin $(EMECAS_META_O) emecas++
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ EMECAS++ PASSED — 3 Actos verdes                     ║"
	@echo "║  Rama lista para merge a main                            ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

test-e2e-live:      pipeline completo con componentes reales, parsea logs
#                     y verifica integridad de la cadena completa.
# Ambos son gates duros: exit 1 si cualquier criterio falla.
# ============================================================================
.PHONY: test-e2e-synthetic test-e2e-synthetic-full test-e2e-synthetic-firewall test-e2e-live test-e2e test-enterprise-plugin test-e2e-vault test-dual-compilation vault-dev-start vault-dev-stop
.PHONY: emecas emecas++ emecas+++ vault-fault-inject vault-dev-seed

test-e2e-live:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 TEST-E2E-LIVE — Pipeline real, sin injectors          ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── Verificando 4/4 RUNNING ──"
	@$(MAKE) pipeline-status
	@echo "── Snapshot de contadores (DEBT-E2E-LIVE-DELTA-001) ──"
	@echo "── Verificando precondiciones del pipeline ──"
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py precondition" || \
	  (echo "❌ TEST-E2E-LIVE ABORTED: precondición no cumplida (exit 2)" && exit 2)
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py snapshot"
	@echo "── Observando pipeline real durante 60s ──"
	@sleep 60
	@echo "── Verificando delta E2E (≥1 evento nuevo) ──"
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py check" || \
	  (echo "❌ TEST-E2E-LIVE FAILED" && exit 1)
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ TEST-E2E-LIVE PASSED                                  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# [BRONCE-SINTETICO-D368] (Mac o Linux) DEBT-BRONCE-SINTETICO-EN-LAB-001: el inyector no deja filas en el bronce real del lab.
# test-bronce-sin-sinteticos (Mac o Linux, sin VMs): la comprobación, con un bronce de mentira.
.PHONY: test-bronce-sin-sinteticos
E2E_BRONCE_MARCA = logs/lab/e2e_bronce.marca
test-bronce-sin-sinteticos:
	@bash scripts/testing/test_bronce_sin_sinteticos.sh

test-e2e-synthetic-full:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 TEST-E2E-SYNTHETIC-FULL                               ║"
	@echo "║  sniffer_injector → ml-detector → firewall               ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── Parando sniffer real ──"
	@vagrant ssh -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@sleep 2
	@echo "── Esperando stat fresco de ml-detector (60s cycle) ──"
	@sleep 65
	@echo "── Snapshot de contadores ──"
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py snapshot"
	@echo "── Inyectando 100 eventos vía synthetic_sniffer_injector ──"
	@mkdir -p $(dir $(E2E_BRONCE_MARCA)) && touch $(E2E_BRONCE_MARCA)
	@vagrant ssh -c "tmux kill-session -t e2e-sniffer-injector 2>/dev/null || true"
	@vagrant ssh -c "tmux new-session -d -s e2e-sniffer-injector 'sudo env LD_LIBRARY_PATH=/usr/local/lib ARGUS_CID_MODE=none $(TOOLS_BUILD_DIR)/synthetic_sniffer_injector 100 10 > /vagrant/logs/lab/e2e-sniffer-injector.log 2>&1; tmux kill-session -t e2e-sniffer-injector 2>/dev/null || true'"
	@echo "   Esperando fin de inyeccion (~20s)..."
	@vagrant ssh -c "timeout 60 bash -c 'until grep -q \"Injection complete\" /vagrant/logs/lab/e2e-sniffer-injector.log 2>/dev/null; do sleep 1; done'"
	@vagrant ssh -c "tail -3 /vagrant/logs/lab/e2e-sniffer-injector.log"
	@echo "   Esperando stats de ml-detector (60s cycle)..."
	@sleep 65
	@echo "── Verificando delta E2E ──"
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py check" || \
	  (echo "❌ TEST-E2E-SYNTHETIC-FULL FAILED" && exit 1)
	@echo "── El bronce, sin filas del inyector ──"
	@bash scripts/testing/bronce_sin_sinteticos.sh ml-detector/config/ml_detector_config.json $(E2E_BRONCE_MARCA) || \
	  (echo "❌ TEST-E2E-SYNTHETIC-FULL FAILED" && exit 1)
	@echo "── Restaurando sniffer ──"
	@$(MAKE) sniffer-start
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ TEST-E2E-SYNTHETIC-FULL PASSED                        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

test-e2e-synthetic-firewall:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 TEST-E2E-SYNTHETIC-FIREWALL                           ║"
	@echo "║  ml_output_injector → firewall (aislado)                 ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── Parando sniffer + ml-detector + firewall + injector ──"
	@vagrant ssh -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@vagrant ssh -c "tmux kill-session -t ml-detector 2>/dev/null || true"
	@vagrant ssh -c "tmux kill-session -t firewall 2>/dev/null || true"
	@vagrant ssh -c "tmux kill-session -t e2e-ml-injector 2>/dev/null || true"
	@sleep 2
	@vagrant ssh -c "truncate -s 0 /vagrant/logs/lab/firewall-agent.log"
	@echo "── Arrancando injector primero (PUB bind a :5572) ──"
	@vagrant ssh -c "tmux new-session -d -s e2e-ml-injector 'sudo env LD_LIBRARY_PATH=/usr/local/lib $(TOOLS_BUILD_DIR)/synthetic_ml_output_injector 300 5 > /vagrant/logs/lab/e2e-ml-injector.log 2>&1'"
	@sleep 3
	@echo "── Arrancando firewall (SUB connect → primer intento exitoso) ──"
	@$(MAKE) firewall-start
	@echo "── Esperando primer System State Dump del firewall (35s) ──"
	@sleep 36
	@echo "── Snapshot omitido: log truncado, contadores desde 0 ──"
	# snapshot omitido — log truncado, contadores desde 0
	@echo "── Esperando fin de inyeccion (300@5 = 60s total) ──"
	@vagrant ssh -c "timeout 90 bash -c 'until grep -q \"Injection complete\" /vagrant/logs/lab/e2e-ml-injector.log 2>/dev/null; do sleep 1; done'"
	@vagrant ssh -c "tail -3 /vagrant/logs/lab/e2e-ml-injector.log"
	@echo "   Esperando stats de firewall (30s cycle)..."
	@sleep 35
	@echo "── Verificando delta E2E firewall ──"
	@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py check-firewall-abs" || \
	  (echo "❌ TEST-E2E-SYNTHETIC-FIREWALL FAILED" && exit 1)
	@echo "── Restaurando pipeline ──"
	@$(MAKE) ml-detector-start sniffer-start
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ TEST-E2E-SYNTHETIC-FIREWALL PASSED                    ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

test-e2e-synthetic: test-e2e-synthetic-full test-e2e-synthetic-firewall
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ ALL SYNTHETIC E2E TESTS PASSED (DAY 159)              ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

test-e2e: test-e2e-synthetic

test-e2e-live-gate: test-e2e-live


# ── Enterprise plugin tests ───────────────────────────────────────────────────
# Requiere: Vault dev mode corriendo (make vault-dev-start)

test-wire-protocol:
	@echo "=== test-wire-protocol ==="
	@vagrant ssh defender -c " \
	  cd /vagrant/common/build && \
	  cmake .. -DBUILD_TESTS=ON > /dev/null 2>&1 && \
	  make test_wire_protocol -j\$$(nproc) > /dev/null 2>&1 && \
	  ./test_wire_protocol" || \
	  (echo "FAILED: test-wire-protocol" && exit 1)
	@echo "=== test-wire-protocol PASSED ==="

test-enterprise-plugin:
	@echo "=== test-enterprise-plugin ==="
	@vagrant ssh defender -c " \
	  cd /vagrant/enterprise/plugins/vault_crypto/build && \
	  cmake .. -DBUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug > /dev/null 2>&1 && \
	  make -j$$(nproc) > /dev/null 2>&1 && \
	  ./tests/test_vault_provider" || \
	  (echo "FAILED: test-enterprise-plugin -- Vault dev mode corriendo?" && exit 1)
	@echo "=== test-enterprise-plugin PASSED ==="

# [DUAL-COMP-D355] DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001: cada paso falla si falla cmake o make (antes, el código
# de salida era el de tail). Cada paso, en scripts/testing/dual_compilation.sh, en el defender y con el límite largo de
# all.yml ($(EN_DEFENDER) de contrib/audit/audit.mk): compila en /tmp/argus-dual-compilation/<paso> del defender, fuera
# del repo y de los build del pipeline (antes, common/build quedaba con ARGUS_VAULT_ENABLED=ON y plugin-loader/build en
# Debug; el paso 2 escribía en plugin-loader/build-enterprise), con el nproc del defender (antes, el del Mac en 1, 3 y 4).
# Fuera del EMECAS; necesita el Vault de desarrollo del defender. Su test: make test-dual-compilation-receta.
test-dual-compilation:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 DEBT-EMECAS-DUAL-COMPILATION-001                     ║"
	@echo "║  Community (OFF) + Enterprise (ON) ambos verdes           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── [1/4] plugin-loader community (ARGUS_VAULT_ENABLED=OFF) ──"
	@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh plugin-loader-off"
	@echo "✅ plugin-loader community OK"
	@echo "── [2/4] plugin-loader enterprise (ARGUS_VAULT_ENABLED=ON) ──"
	@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh plugin-loader-on"
	@echo "✅ plugin-loader enterprise OK"
	@echo "── [3/4] common/ community (ARGUS_VAULT_ENABLED=OFF) ──"
	@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh common-off"
	@echo "✅ common/ community OK"
	@echo "── [4/4] common/ enterprise (ARGUS_VAULT_ENABLED=ON) ──"
	@$(EN_DEFENDER) "bash /vagrant/scripts/testing/dual_compilation.sh common-on"
	@echo "✅ common/ enterprise OK"
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ DUAL-COMPILATION PASSED — community + enterprise OK   ║"
	@echo "║  DEBT-EMECAS-DUAL-COMPILATION-001: CERRADA               ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# [DUAL-COMP-D355] test-dual-compilation-receta (Mac, sin VMs ni red): con vagrant, cmake, make, vault y nproc falsos,
# un cmake o un make roto en cualquiera de los 4 pasos hace fallar test-dual-compilation y para ahí; las 4 llamadas, a
# «defender» con con_limite.pl; cada paso compila en su directorio fuera del repo; clean-host-builds borra
# plugin-loader/build-*. Cada comprobación, también contra la receta o el script rotos a propósito.
.PHONY: test-dual-compilation-receta
test-dual-compilation-receta:
	@bash scripts/testing/test_dual_compilation_receta.sh

# [VAULT-ACTOS-D358] scripts/testing/vault_acto1.sh con vault, cmake, make, ldd y etcd-server falsos (sin Vault ni red), en
# el defender: cae si se carga la biblioteca normal, si no hay VaultProvider o si la huella no cambia con la semilla de Vault.
.PHONY: test-vault-acto1
test-vault-acto1:
	@vagrant ssh defender -c "bash /vagrant/scripts/testing/test_vault_acto1.sh"

# [VAULT-VIGIA-D358] scripts/testing/vault_acto3.sh con un Vault y un etcd-server falsos, en el defender, sin tocar el Vault
# de desarrollo: cae si no se ve la caída, si no se guarda, si no se avisa, si no se vuelve o si cambia la identidad.
.PHONY: test-vault-acto3
test-vault-acto3:
	@vagrant ssh defender -c "bash /vagrant/scripts/testing/test_vault_acto3.sh"

vault-dev-seed:
	@echo "── Preparando seed enterprise en Vault dev ──"
	@vagrant ssh -c "VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault secrets enable -path=argus -version=1 kv 2>&1 | grep -v 'already enabled' || true"
	@vagrant ssh -c "VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault write argus/dev/families/family_A/seed value=\$$(python3 -c 'import secrets; print(secrets.token_hex(32))') > /dev/null && echo '✅ Vault seed enterprise OK'"

test-e2e-vault: vault-dev-seed
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🧪 TEST-E2E-VAULT — Enterprise crypto integration        ║"
	@echo "║  Requiere: Vault dev corriendo (make vault-dev-start)     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "── Step 1: Verificando Vault dev activo ──"
	@vagrant ssh -c "VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault read argus/dev/families/family_A/seed > /dev/null 2>&1 && echo '✅ Vault OK' || (echo '❌ Vault no responde — ejecuta: make vault-dev-start' && exit 1)"
	@echo "── Step 2: libcrypto_provider con ARGUS_VAULT_ENABLED=ON, en su propio directorio ──"
	@# [VAULT-ACTOS-D358] fuera del repo y sin instalar: antes reconfiguraba common/build y el binario cargaba la de /usr/local/lib
	@vagrant ssh defender -c "bash /vagrant/scripts/testing/vault_acto1.sh compila"
	@echo "── Step 3: Tests vault_provider (6/6) ──"
	@$(MAKE) test-enterprise-plugin
	@echo "── Step 4: Compilando etcd-server con ARGUS_VAULT_ENABLED=ON ──"
	@# [ARGUS-VAULT-QUOTE-D303] comillas simples: CMAKE_FLAGS lleva comillas dobles (medido DAY303)
	@vagrant ssh -c 'set -o pipefail; mkdir -p /vagrant/etcd-server/build-vault-$(PROFILE) && cd /vagrant/etcd-server/build-vault-$(PROFILE) && cmake $(CMAKE_FLAGS) .. -DARGUS_VAULT_ENABLED=ON > /dev/null 2>&1 && make etcd-server -j$$(nproc) 2>&1 | tail -3'
	@echo "── Step 5: Smoke test etcd-server enterprise (Acto I — VaultProvider) ──"
	@vagrant ssh -c "sudo install -D -m 0640 /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json $(ETCD_SERVER_SMOKE_CFG)"
	@# [VAULT-ACTOS-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001: cuatro arranques y sus huellas (local, Vault, otra semilla, la primera)
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/vault_acto1.sh mide env /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG); rc=\$$?; sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG)); exit \$$rc"
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ TEST-E2E-VAULT PASSED                                 ║"
	@echo "╚════════════════════════════════════════════════════════════╝"


# ── B4: Inyección de fallo Vault controlado (Acto III EMECAS++) ──────────────
# [VAULT-VIGIA-D358] Con la biblioteca y el binario que dejó el Acto I: Vault colgado y de vuelta, token revocado, reinicio
# de la caché y sin ella; cada paso falla si no se ve en el log del etcd-server (scripts/testing/vault_acto3.sh). ~1 min.
vault-fault-inject:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  💉 VAULT-FAULT-INJECT — Acto III EMECAS++               ║"
	@echo "║  Simula fallo Vault en componente activo                  ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@vagrant ssh -c "sudo install -D -m 0640 /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json $(ETCD_SERVER_SMOKE_CFG)"
	@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/vault_acto3.sh env /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG); rc=\$$?; sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG)); exit \$$rc"
	@echo ""
	@echo '{"event":"vault_fault_inject","status":"passed","acto":"III","component":"etcd-server","vault_fault":"hung,token_revoked","result":"autonomous_and_recovered"}'
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ VAULT-FAULT-INJECT PASSED                            ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# [VAULT-DEV-LOOPBACK-D312] Vault dev solo en 127.0.0.1, igual que el bootstrap del Vagrantfile y provision_crypto.sh
vault-dev-start:
	@echo "=== Arrancando Vault dev mode ==="
	@vagrant ssh defender -c " \
	  pgrep -x vault > /dev/null && echo 'Vault ya corriendo' || \
	  (nohup vault server -dev \
	    -dev-root-token-id=argus-dev-token \
	    -dev-listen-address=127.0.0.1:8200 \
	    > /tmp/vault-dev.log 2>&1 &) ; \
	  sleep 3 && \
	  VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token \
	  vault kv put secret/argus/crypto \
	    seed=argus-dev-seed-32bytes-placeholder provider=vault_crypto > /dev/null && \
	  echo 'Vault dev OK'"

vault-dev-stop:
	@vagrant ssh defender -c "pkill vault && echo 'Vault detenido' || echo 'Vault no estaba corriendo'"

	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ ALL E2E TESTS PASSED (DAY 159)                       ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# ============================================================================
# Fuzzing Targets (DEBT-FUZZING-LIBFUZZER-001 — DAY 130)
# ============================================================================
fuzz-safe-exec:
	@echo "🔍 Building and running libFuzzer on validate_chain_name + is_safe_for_exec..."
	@vagrant ssh -c " \
		cd /vagrant/firewall-acl-agent/fuzz && \
		clang++ -std=c++20 -fsanitize=fuzzer,address \
			-I/vagrant/common/include \
			-I/vagrant/firewall-acl-agent/include \
			fuzz_validate_chain.cpp -o fuzz_validate_chain && \
		./fuzz_validate_chain -max_total_time=60 -jobs=2 corpus/ 2>&1 | tail -5"
	@echo "✅ fuzz-safe-exec completado"
# ════════════════════════════════════════════════════════════════════════════
# DEBT-FUZZING-CORRELATION-EQUIV-001 — DAY 187
# Fuzz diferencial: serialize(to_row) vs write_record/build_row (ÁRBITRO VIVO).
# Dominio SIN \n/\r (esa frontera la cubre el test P2). Prueba byte-identidad del
# refactor sobre dominio ALEATORIO antes de matar el oráculo build_row.
#
# Prereq ml-detector: el proto se compila y COPIA al build dir por el camino
# canónico (fuente de la verdad). El fuzz REUTILIZA ese .pb.cc — cero divergencia
# con el build real. Deps vía pkg-config (protobuf + spdlog tienen .pc en la VM).
# spdlog: --cflags incluye -DSPDLOG_COMPILED_LIB (modo compilado en Debian);
# omitirlo rompería el link por mismatch header-only vs compiled.
# ════════════════════════════════════════════════════════════════════════════
.PHONY: fuzz-correlation-equiv

fuzz-correlation-equiv: ml-detector
	@echo "🔍 Fuzz diferencial correlation_v1: serialize(to_row) vs build_row (árbitro vivo)..."
	@vagrant ssh -c ' \
	  cd /vagrant/ml-detector && \
	  clang++ -std=c++20 -g -O1 -fsanitize=fuzzer,address \
	    -I include \
	    -I $(ML_DETECTOR_BUILD_DIR)/proto \
	    -I /usr/local/include \
	    $$(pkg-config --cflags protobuf spdlog) \
	    tests/integration/fuzz_correlation_v1_equiv.cpp \
	    src/correlation_writer.cpp \
	    $(ML_DETECTOR_BUILD_DIR)/proto/network_security.pb.cc \
	    -L /usr/local/lib -lcorrelation_v1 \
	    $$(pkg-config --libs protobuf spdlog) \
	    -lssl -lcrypto \
	    -Wl,-rpath,/usr/local/lib \
	    -o /tmp/fuzz_correlation_equiv && \
	  mkdir -p /tmp/fuzz_corr_corpus && \
	  /tmp/fuzz_correlation_equiv -max_total_time=60 -jobs=2 /tmp/fuzz_corr_corpus 2>&1 | tail -20'
	@echo "✅ fuzz-correlation-equiv completado (sin divergencias si no hubo crash/trap)"

fuzz-validate-filepath:
	@echo "🔍 Building and running libFuzzer on validate_filepath..."
	@vagrant ssh -c " \
		cd /vagrant/firewall-acl-agent/fuzz && \
		clang++ -std=c++20 -fsanitize=fuzzer,address \
			-I/vagrant/common/include \
			-I/vagrant/firewall-acl-agent/include \
			fuzz_validate_filepath.cpp -o fuzz_validate_filepath && \
		./fuzz_validate_filepath -max_total_time=60 -jobs=2 corpus/ 2>&1 | tail -5"
	@echo "✅ fuzz-validate-filepath completado"

fuzz-all: fuzz-safe-exec fuzz-validate-filepath fuzz-correlation-equiv
	@echo "✅ All fuzz targets completed — corpus en firewall-acl-agent/fuzz/corpus/"

# ============================================================================
# Verification Targets (ENHANCED - Day 57)
# ============================================================================

verify-etcd-linkage:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔍 Verifying etcd-client Linkage                         ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "0️⃣  etcd-client library:"
	@vagrant ssh -c 'if [ -f /usr/local/lib/libetcd_client.so.1.0.0 ]; then \
		echo "   ✅ Library installed"; \
		ls -lh /usr/local/lib/libetcd_client.so*; \
		nm -D /usr/local/lib/libetcd_client.so.1.0.0 | grep -c " T " | xargs echo "   Public methods:"; \
	else \
		echo "   ❌ Library NOT FOUND - run: make etcd-client-build"; \
	fi'
	@echo ""
	@echo "Components (current profile: $(PROFILE)):"
	@vagrant ssh -c 'if [ -f $(SNIFFER_BUILD_DIR)/sniffer ]; then \
		ldd $(SNIFFER_BUILD_DIR)/sniffer 2>/dev/null | grep etcd_client && echo "   ✅ Sniffer linked" || echo "   ❌ Sniffer NOT linked"; \
	else \
		echo "   ⚠️  Sniffer not built"; \
	fi'
	@vagrant ssh -c 'if [ -f $(ML_DETECTOR_BUILD_DIR)/ml-detector ]; then \
		ldd $(ML_DETECTOR_BUILD_DIR)/ml-detector 2>/dev/null | grep etcd_client && echo "   ✅ ML Detector linked" || echo "   ❌ ML Detector NOT linked"; \
	else \
		echo "   ⚠️  ML Detector not built"; \
	fi'
	@vagrant ssh -c 'if [ -f $(FIREWALL_BUILD_DIR)/firewall-acl-agent ]; then \
		ldd $(FIREWALL_BUILD_DIR)/firewall-acl-agent 2>/dev/null | grep etcd_client && echo "   ✅ Firewall linked" || echo "   ❌ Firewall NOT linked"; \
	else \
		echo "   ⚠️  Firewall not built"; \
	fi'
	@echo ""

verify-encryption:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔐 Verifying Encryption/Compression Configuration        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "1️⃣  Sniffer config:"
	@echo "   ChaCha20-Poly1305 + LZ4 siempre (CryptoTransport, ADR-013): no es configurable [CONFIG-RETIRADOS-D362]"
	@echo ""
	@echo "2️⃣  ML Detector config:"
	@echo "   ChaCha20-Poly1305 + LZ4 siempre (CryptoTransport, ADR-013): no es configurable [CONFIG-RETIRADOS-D360]"
	@echo ""
	@echo "3️⃣  Firewall config:"
	@vagrant ssh -c "jq '.transport.encryption.enabled, .transport.compression.enabled' /vagrant/firewall-acl-agent/config/firewall.json 2>/dev/null || echo '   ⚠️  Config not found'"
	@echo ""

verify-pipeline-config: verify-etcd-linkage verify-encryption

verify-all:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Running ALL Verifications                             ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@$(MAKE) verify-etcd-linkage
	@$(MAKE) verify-encryption
	@echo ""
	@echo "✅ All verifications complete"

# ============================================================================
# Unified Build Targets
# ============================================================================

build-unified: proto-unified seed-client-build crypto-transport-build etcd-client-build plugin-loader-build sniffer ml-detector firewall tools
	@echo ""
	@echo "✅ Unified build complete [$(PROFILE)]"
	@$(MAKE) proto-verify

all: build-unified etcd-server
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ ALL COMPONENTS BUILT [$(PROFILE)]                     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Build Summary:"
	@echo "  ✅ Protobuf unified"
	@echo "  ✅ crypto-transport library"
	@echo "  ✅ etcd-client library"
	@echo "  ✅ plugin-loader library (PHASE 1)"
	@echo "  ✅ Sniffer"
	@echo "  ✅ ML Detector"
	@echo "  ✅ Firewall ACL Agent"
	@echo "  ✅ etcd-server"
	@echo "  ✅ Tools"
	@echo "  ✅ seed-client library (ADR-013 PHASE 1)"
	@echo ""
	@echo "Profile: $(PROFILE)"
	@echo "Component builds: build-$(PROFILE)/"
	@echo "Library builds: build/ (release)"
	@echo ""
	@echo "🏛️  Via Appia Quality: Built to last"
	@echo ""
	@echo "Next steps:"
	@echo "  make verify-all  - Verify linkage and configs"
	@echo "  make test        - Run all tests"

rebuild-unified: clean build-unified
	@echo "✅ Rebuild complete [$(PROFILE)]"

rebuild: clean all
	@echo "✅ Full rebuild complete [$(PROFILE)]"

# ============================================================================
# BPF Diagnostics (Day 8)
# ============================================================================

check-libbpf:
	@echo "════════════════════════════════════════════════════════════"
	@echo "🔍 Checking libbpf installation (Day 8 Fix)"
	@echo "════════════════════════════════════════════════════════════"
	@echo ""
	@echo "1️⃣  libbpf version:"
	@vagrant ssh -c "pkg-config --modversion libbpf 2>/dev/null || echo '❌ libbpf not found'"
	@echo ""
	@echo "2️⃣  libbpf CFLAGS:"
	@vagrant ssh -c "pkg-config --cflags libbpf 2>/dev/null || echo '❌ pkg-config failed'"
	@echo ""
	@echo "3️⃣  libbpf LDFLAGS:"
	@vagrant ssh -c "pkg-config --libs libbpf 2>/dev/null || echo '❌ pkg-config failed'"
	@echo ""
	@echo "4️⃣  Verification:"
	@vagrant ssh -c 'LIBBPF_VER=$$(pkg-config --modversion libbpf 2>/dev/null); \
		if [ -z "$$LIBBPF_VER" ]; then \
			echo "❌ libbpf NOT installed - run: vagrant provision"; \
		elif [ "$$(printf "%s\n" "1.2.0" "$$LIBBPF_VER" | sort -V | head -n1)" = "1.2.0" ]; then \
			echo "✅ libbpf $$LIBBPF_VER >= 1.2.0 (BPF map bug FIXED)"; \
		else \
			echo "⚠️  libbpf $$LIBBPF_VER < 1.2.0 (BUG PRESENT)"; \
		fi'
	@echo "════════════════════════════════════════════════════════════"

verify-bpf-maps:
	@echo "════════════════════════════════════════════════════════════"
	@echo "🔍 Verifying BPF Maps Loading"
	@echo "════════════════════════════════════════════════════════════"
	@echo ""
	@echo "Checking BPF object file:"
	@vagrant ssh -c "ls -lh $(SNIFFER_BUILD_DIR)/sniffer.bpf.o 2>/dev/null || echo '   ❌ BPF object not found - run: make sniffer'"
	@echo ""
	@echo "Searching for interface_configs in object:"
	@vagrant ssh -c "llvm-objdump -h $(SNIFFER_BUILD_DIR)/sniffer.bpf.o 2>/dev/null | grep -i maps && echo '   ✅ .maps section found' || echo '   ❌ .maps section not found'"
	@echo "════════════════════════════════════════════════════════════"

diagnose-bpf: check-libbpf verify-bpf-maps
	@echo ""
	@echo "🔧 BPF Diagnostics Complete"

# ============================================================================
# Run Components
# ============================================================================

run-sniffer:
	@echo "📡 Running Sniffer [$(PROFILE)]..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && sudo ./sniffer -c $(SNIFFER_CFG)"

run-detector:
	@echo "🤖 Running ML Detector [$(PROFILE)]..."
	@# [RUTA-CONFIG-D357] con sudo, como ml-detector-start: seed.bin es 0400 de root
	@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c $(ML_DETECTOR_CFG)"

run-firewall:
	@echo "🔥 Running Firewall [$(PROFILE)]..."
	@# [RUTA-CONFIG-D356] el mismo -c que firewall-start: el firewall rechaza un JSON fuera de /etc/ml-defender/
	@vagrant ssh -c "cd $(FIREWALL_BUILD_DIR) && sudo ./firewall-acl-agent -c $(FIREWALL_CFG)"

# ============================================================================
# Lab Control
# ============================================================================

run-lab-dev:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🚀 Starting ML Defender Lab [$(PROFILE)]                 ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@vagrant ssh -c "cd /vagrant && bash scripts/run_lab_dev.sh"

run-lab-dev-day23: etcd-server-start
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🚀 Starting ML Defender Lab - Day 23 (with etcd)         ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@sleep 3
	@vagrant ssh -c "cd /vagrant && bash scripts/run_lab_dev.sh"

kill-lab:
	@echo "💀 Stopping ML Defender Lab..."
	-@vagrant ssh -c "sudo pkill -9 -f firewall-acl-agent" 2>/dev/null || true
	-@vagrant ssh -c "sudo pkill -9 -f ml-detector" 2>/dev/null || true
	-@vagrant ssh -c "sudo pkill -9 -f sniffer" 2>/dev/null || true
	@echo "✅ Lab stopped"

kill-lab-day23: kill-lab
	-@vagrant ssh -c "pkill -9 -f etcd-server" 2>/dev/null || true
	@echo "✅ Lab + etcd-server stopped"

status-lab:
	@echo "════════════════════════════════════════════════════════════"
	@echo "ML Defender Lab Status [$(PROFILE)]:"
	@echo "════════════════════════════════════════════════════════════"
	@vagrant ssh -c "$(call en_marcha,firewall-acl-agent) && echo '✅ Firewall: RUNNING' || echo '❌ Firewall: STOPPED'"
	@vagrant ssh -c "$(call en_marcha,ml-detector) && echo '✅ Detector: RUNNING' || echo '❌ Detector: STOPPED'"
	@vagrant ssh -c "$(call en_marcha,sniffer(-libpcap)?) && echo '✅ Sniffer:  RUNNING' || echo '❌ Sniffer:  STOPPED'"
	@echo "════════════════════════════════════════════════════════════"

status-lab-day23: status-lab
	@vagrant ssh -c "$(call en_marcha,etcd-server) && echo '✅ etcd-server: RUNNING' || echo '❌ etcd-server: STOPPED'"

kill-all: kill-lab-day23

check-ports:
	@vagrant ssh -c "sudo ss -tlnp | grep -E '5571|5572' && echo '⚠️  Ports in use' || echo '✅ Ports free'"

# ============================================================================
# Logs
# ============================================================================

logs-sniffer:
	@vagrant ssh -c "tail -f /vagrant/logs/lab/sniffer.log 2>/dev/null || echo 'No sniffer logs yet'"

logs-detector:
	@vagrant ssh -c "tail -f /vagrant/ml-detector/build/logs/*.log 2>/dev/null || echo 'No detector logs yet'"

logs-firewall:
	@vagrant ssh -c "tail -f /vagrant/firewall-acl-agent/build/logs/*.log 2>/dev/null || echo 'No firewall logs yet'"

logs-lab:
	@echo "📋 Combined Lab Logs (CTRL+C to exit)..."
	@vagrant ssh -c "cd /vagrant && bash scripts/monitor_lab.sh"

# ============================================================================
# Development Workflows
# ============================================================================

dev-setup: up all
	@echo "✅ Development environment ready [$(PROFILE)]"

dev-setup-unified: up build-unified
	@echo "✅ Development environment ready (unified protobuf) [$(PROFILE)]"

schema-update: proto rebuild
	@echo "✅ Schema updated and components rebuilt [$(PROFILE)]"

quick-fix:
	@echo "🔧 Quick bug fix procedure..."
	@$(MAKE) kill-lab
	@$(MAKE) rebuild
	@echo "✅ Ready to test fix [$(PROFILE)]"

# ============================================================================
# Dataset Replays
# ============================================================================

CTU13_SMALL := /vagrant/datasets/ctu13/smallFlows.pcap
CTU13_NERIS := /vagrant/datasets/ctu13/botnet-capture-20110810-neris.pcap
CTU13_BIG := /vagrant/datasets/ctu13/bigFlows.pcap

test-replay-small:
	@echo "🧪 Replaying CTU-13 smallFlows.pcap..."
	@vagrant ssh client -c "mkdir -p /vagrant/logs/lab && \
		sudo tcpreplay -i eth1 --mbps=10 --stats=2 $(CTU13_SMALL) 2>&1 | tee /vagrant/logs/lab/tcpreplay.log"

test-replay-neris:
	@echo "🧪 Replaying CTU-13 Neris botnet (492K events)..."
	@vagrant ssh client -c "mkdir -p /vagrant/logs/lab && \
		sudo tcpreplay -i eth1 --mbps=10 --stats=5 $(CTU13_NERIS) 2>&1 | tee /vagrant/logs/lab/tcpreplay.log"

test-replay-big:
	@echo "🧪 Replaying CTU-13 bigFlows.pcap..."
	@vagrant ssh client -c "mkdir -p /vagrant/logs/lab && \
		sudo tcpreplay -i eth1 --mbps=10 --stats=10 $(CTU13_BIG) 2>&1 | tee /vagrant/logs/lab/tcpreplay.log"

# ── relay targets — usan tmux, no systemctl ───────────────────────────────────
test-replay-neris-x86-ebpf:
	@echo "🧪 [Variant A / eBPF] Parando libpcap si activo..."
	@vagrant ssh defender -c "tmux kill-session -t sniffer-libpcap 2>/dev/null || true"
	@echo "🔄 Reiniciando sniffer eBPF limpio para el experimento..."
	@vagrant ssh defender -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@sleep 1
	@$(MAKE) sniffer-start
	@echo "📊 Iniciando captura de métricas en defender..."
	@vagrant ssh defender -c \
	  "mkdir -p /vagrant/logs/lab && \
	   cat /proc/net/dev > /vagrant/logs/lab/netdev-pre-ebpf.txt && \
	   nohup bash -c 'while true; do cat /proc/net/dev; sleep 1; done' \
	     > /vagrant/logs/lab/netdev-ebpf.log 2>&1 &"
	@echo "🔁 Replaying CTU-13 Neris (Variant A) — 10 Mbps..."
	@vagrant ssh client -c "mkdir -p /vagrant/logs/lab && \
	   sudo tcpreplay -i eth1 --mbps=10 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-ebpf-10mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-ebpf-10mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-ebpf-10mbps.log 2>/dev/null | tail -6" || true
	@echo "🔁 Replaying CTU-13 Neris (Variant A) — 50 Mbps..."
	@vagrant ssh client -c \
	  "sudo tcpreplay -i eth1 --mbps=50 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-ebpf-50mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-ebpf-50mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-ebpf-50mbps.log 2>/dev/null | tail -6" || true
	@echo "🔁 Replaying CTU-13 Neris (Variant A) — 100 Mbps..."
	@vagrant ssh client -c \
	  "sudo tcpreplay -i eth1 --mbps=100 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-ebpf-100mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-ebpf-100mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-ebpf-100mbps.log 2>/dev/null | tail -6" || true
	@vagrant ssh defender -c "pkill -f 'while true; do cat /proc/net' 2>/dev/null || true" || true
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Variant A (eBPF) DONE — ADR-029 DAY 145              ║"
	@echo "╠════════════════════════════════════════════════════════════╣"
	@echo "║  Logs en VM:                                              ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-ebpf-10mbps.log             ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-ebpf-50mbps.log             ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-ebpf-100mbps.log            ║"
	@echo "║  /vagrant/logs/lab/netdev-ebpf.log                       ║"
	@echo "║  Nota: warnings 'Message too long' son artefacto MTU     ║"
	@echo "║  de VirtualBox — no son errores del pipeline.            ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

test-replay-neris-x86-libpcap:
	@echo "🧪 [Variant B / libpcap] Parando eBPF sniffer si activo..."
	@vagrant ssh defender -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@echo "🔄 Reiniciando sniffer libpcap limpio para el experimento..."
	@vagrant ssh defender -c "tmux kill-session -t sniffer-libpcap 2>/dev/null || true"
	@sleep 1
	@$(MAKE) sniffer-libpcap-start
	@echo "📊 Iniciando captura de métricas en defender..."
	@vagrant ssh defender -c \
	  "mkdir -p /vagrant/logs/lab && \
	   cat /proc/net/dev > /vagrant/logs/lab/netdev-pre-libpcap.txt && \
	   nohup bash -c 'while true; do cat /proc/net/dev; sleep 1; done' \
	     > /vagrant/logs/lab/netdev-libpcap.log 2>&1 &"
	@echo "🔁 Replaying CTU-13 Neris (Variant B) — 10 Mbps..."
	@vagrant ssh client -c "mkdir -p /vagrant/logs/lab && \
	   sudo tcpreplay -i eth1 --mbps=10 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-libpcap-10mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-libpcap-10mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-libpcap-10mbps.log 2>/dev/null | tail -6" || true
	@echo "🔁 Replaying CTU-13 Neris (Variant B) — 50 Mbps..."
	@vagrant ssh client -c \
	  "sudo tcpreplay -i eth1 --mbps=50 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-libpcap-50mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-libpcap-50mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-libpcap-50mbps.log 2>/dev/null | tail -6" || true
	@echo "🔁 Replaying CTU-13 Neris (Variant B) — 100 Mbps..."
	@vagrant ssh client -c \
	  "sudo tcpreplay -i eth1 --mbps=100 --stats=1 $(CTU13_NERIS) \
	     > /vagrant/logs/lab/tcpreplay-libpcap-100mbps.log 2>&1; \
	   echo \"exit=\$$?\" >> /vagrant/logs/lab/tcpreplay-libpcap-100mbps.log" || true
	@vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/lab/tcpreplay-libpcap-100mbps.log 2>/dev/null | tail -6" || true
	@vagrant ssh defender -c "pkill -f 'while true; do cat /proc/net' 2>/dev/null || true" || true
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Variant B (libpcap) DONE — ADR-029 DAY 145           ║"
	@echo "╠════════════════════════════════════════════════════════════╣"
	@echo "║  Logs en VM:                                              ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-libpcap-10mbps.log          ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-libpcap-50mbps.log          ║"
	@echo "║  /vagrant/logs/lab/tcpreplay-libpcap-100mbps.log         ║"
	@echo "║  /vagrant/logs/lab/netdev-libpcap.log                    ║"
	@echo "║  Nota: warnings 'Message too long' son artefacto MTU     ║"
	@echo "║  de VirtualBox — no son errores del pipeline.            ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

# ============================================================================
# etcd-server Control

# ============================================================================
# Experiment Comparative: Suricata vs aRGus NDR (DAY 146)
# Replicates Tables 3, 7, 8, 11 from paper v19
# Dataset: CTU-13 Neris — ground truth: 147.32.84.165 (646 flows)
# Topology: suricata VM (IDS) + client VM (tcpreplay) — identical to aRGus
# Usage:
#   make experiment-suricata-up       # arrancar VMs del experimento
#   make experiment-suricata-run      # ejecutar los 3 runs (10/50/100 Mbps)
#   make experiment-suricata-results  # parsear eve.json y mostrar métricas
#   make experiment-suricata-down     # parar VMs
# ============================================================================

SURICATA_DIR := experiments/suricata-comparative
SURICATA_EVE := /var/log/suricata/eve.json
SURICATA_LOGS := /vagrant/logs/experiment
MALICIOUS_IP := 147.32.84.165

.PHONY: experiment-suricata-up experiment-suricata-down experiment-suricata-run
.PHONY: experiment-suricata-replay-10 experiment-suricata-replay-50 experiment-suricata-replay-100
.PHONY: experiment-suricata-results experiment-suricata-status

experiment-suricata-up:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🚀 Experiment Suricata — Arrancar VMs                    ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@cd $(SURICATA_DIR) && vagrant up suricata
	@cd $(SURICATA_DIR) && vagrant up client
	@echo "✅ VMs del experimento arrancadas"
	@cd $(SURICATA_DIR) && vagrant status

experiment-suricata-down:
	@echo "🛑 Parando VMs del experimento Suricata..."
	@cd $(SURICATA_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client suricata
	@echo "✅ VMs paradas"

experiment-suricata-status:
	@cd $(SURICATA_DIR) && vagrant status
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c "sudo systemctl status suricata --no-pager | head -5" 2>/dev/null || true

experiment-suricata-replay-10:
	@echo "🔁 [Suricata] Replay CTU-13 Neris — 10 Mbps..."
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c 	  "sudo systemctl stop suricata 2>/dev/null; 	   sudo rm -f $(SURICATA_EVE); 	   sudo systemctl start suricata; 	   sleep 60; 	   mkdir -p $(SURICATA_LOGS)"
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "mkdir -p /vagrant/logs/experiment && 	   sudo tcpreplay -i eth1 --mbps=10 --stats=1 $(CTU13_NERIS) 	     > /vagrant/logs/experiment/tcpreplay-suricata-10mbps.log 2>&1; 	   echo "exit=$$?" >> /vagrant/logs/experiment/tcpreplay-suricata-10mbps.log" || true
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' 	   /vagrant/logs/experiment/tcpreplay-suricata-10mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Suricata (10s)..."
	@sleep 10
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c "sudo cp $(SURICATA_EVE) $(SURICATA_LOGS)/eve-$(notdir $@).json 2>/dev/null || true; sudo systemctl stop suricata"

experiment-suricata-replay-50:
	@echo "🔁 [Suricata] Replay CTU-13 Neris — 50 Mbps..."
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c 	  "sudo systemctl stop suricata 2>/dev/null; 	   sudo rm -f $(SURICATA_EVE); 	   sudo systemctl start suricata; 	   sleep 60; 	   mkdir -p $(SURICATA_LOGS)"
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "sudo tcpreplay -i eth1 --mbps=50 --stats=1 $(CTU13_NERIS) 	     > /vagrant/logs/experiment/tcpreplay-suricata-50mbps.log 2>&1; 	   echo "exit=$$?" >> /vagrant/logs/experiment/tcpreplay-suricata-50mbps.log" || true
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' 	   /vagrant/logs/experiment/tcpreplay-suricata-50mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Suricata (10s)..."
	@sleep 10
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c "sudo cp $(SURICATA_EVE) $(SURICATA_LOGS)/eve-$(notdir $@).json 2>/dev/null || true; sudo systemctl stop suricata"

experiment-suricata-replay-100:
	@echo "🔁 [Suricata] Replay CTU-13 Neris — 100 Mbps..."
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c 	  "sudo systemctl stop suricata 2>/dev/null; 	   sudo rm -f $(SURICATA_EVE); 	   sudo systemctl start suricata; 	   sleep 60; 	   mkdir -p $(SURICATA_LOGS)"
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "sudo tcpreplay -i eth1 --mbps=100 --stats=1 $(CTU13_NERIS) 	     > /vagrant/logs/experiment/tcpreplay-suricata-100mbps.log 2>&1; 	   echo "exit=$$?" >> /vagrant/logs/experiment/tcpreplay-suricata-100mbps.log" || true
	@cd $(SURICATA_DIR) && vagrant ssh client -c 	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' 	   /vagrant/logs/experiment/tcpreplay-suricata-100mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Suricata (10s)..."
	@sleep 10
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c "sudo cp $(SURICATA_EVE) $(SURICATA_LOGS)/eve-$(notdir $@).json 2>/dev/null || true; sudo systemctl stop suricata"

experiment-suricata-results:
	@echo "📊 Parseando resultados Suricata (eve.json)..."
	@cd $(SURICATA_DIR) && vagrant ssh suricata -c 	  "python3 /vagrant/experiments/suricata-comparative/parse_results.py 	   $(SURICATA_EVE) $(MALICIOUS_IP)" 2>/dev/null || 	  echo "⚠️  parse_results.py no disponible — revisar eve.json manualmente"

experiment-suricata-run: experiment-suricata-replay-10 experiment-suricata-replay-50 experiment-suricata-replay-100
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Experiment Suricata COMPLETADO — 3 runs (10/50/100)   ║"
	@echo "╠════════════════════════════════════════════════════════════╣"
	@echo "║  Logs:                                                    ║"
	@echo "║  logs/experiment/tcpreplay-suricata-{10,50,100}mbps.log  ║"
	@echo "║  Ground truth: 147.32.84.165 (646 flows maliciosos)      ║"
	@echo "║  Comparar con: Table 11 paper v19 (aRGus DAY 145)        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@$(MAKE) experiment-suricata-results

# ============================================================================
dev-setup-tools:
	@echo "🔧 Instalando herramientas de gestión en la VM..."
	@vagrant ssh -c "sudo apt-get update && sudo apt-get install -y tmux net-tools"

# ════════════════════════════════════════════════════════════════════════════
# [ETCD-VM-D317] DEBT-ETCD-HA-TLS-RAFT-001 paso 6b: el etcd-server corre en la VM etcd como ml-defender-etcd-server.service
# (Vagrantfile, [ETCD-SERVER-UNIT-D317]), junto a etcd y Vault. El binario se compila en el defender (única máquina que
# compila) y etcd-vm-deploy lo lleva a la VM. Estado real (no procesos): scripts/etcd_ha/etcd_vm_estado.sh.
#   ETCD_VM_ESPERA_S: segundos que etcd-vm-check y etcd-vm-aviso esperan a que todo esté sano (entero [0, 300], defecto 30)
# ════════════════════════════════════════════════════════════════════════════
ETCD_VM_ESPERA_S ?= 30
# [PLANO-CONTROL-D324] nodos del plano de control: argus_control_nodos del group_vars, validados por nodos_control.rb
# (la misma validación que el Vagrantfile). Sin lista válida, el target que los use para aquí diciéndolo.
CONTROL_NODOS = $(or $(shell ruby scripts/etcd_ha/nodos_control.rb nombres ansible/inventory/group_vars/argus_dev.yml Vagrantfile),$(error [PLANO-CONTROL-D324] sin nodos de control: ruby scripts/etcd_ha/nodos_control.rb nodos ansible/inventory/group_vars/argus_dev.yml Vagrantfile))
ETCD_VM_UNIDAD := ml-defender-etcd-server.service
ETCD_VM_ESTADO := /vagrant/scripts/etcd_ha/etcd_vm_estado.sh
.PHONY: etcd-vm-deploy etcd-vm-estado etcd-vm-check etcd-vm-aviso protegidos-pubkey protegidos-bootstrap test-argus-infra
.PHONY: vigilancia-manager-deploy test-vigilancia-reglas test-vigilancia-disco

# [PROTEGIDOS-PUBKEY-D318] ADR-060 8e.2 (Mac): clave PÚBLICA del manifiesto de protegidos (Vault transit de la VM etcd)
# al defender, donde CMake la compila en el firewall-acl-agent (patrón ADR-025). Lee con el certificado de argus-infra.
protegidos-pubkey:
	@bash scripts/etcd_ha/protegidos_pubkey.sh

# [PROTEGIDOS-BOOTSTRAP-D322] ADR-060 8e.5 (Mac): el bootstrap firma la versión 1 del manifiesto de protegidos con la
# propia herramienta del admin (argus-infra init, VM etcd) desde la plantilla del lab (tools/argus-infra/plantillas/
# hospital-lab.json: los nodos del plano de control .20-.22 en infraestructura con su MAC, .61 en intranet). Idempotente (decisión de Alonso DAY322): rc 0
# firmada; rc 4 ya había un manifiesto publicado y no se toca; cualquier otro código para el bootstrap.
protegidos-bootstrap:
	@vagrant ssh control-1 -c "sudo /usr/local/sbin/argus-infra init --desde /vagrant/tools/argus-infra/plantillas/hospital-lab.json --si; echo ARGUS_INFRA_RC=\$$?" > /tmp/argus_protegidos_bootstrap.txt 2>&1; \
	grep -v -e '^\[argus\]' -e '^ARGUS_INFRA_RC=' /tmp/argus_protegidos_bootstrap.txt; \
	rc=$$(tr -d '\r' < /tmp/argus_protegidos_bootstrap.txt | sed -n 's/^ARGUS_INFRA_RC=\([0-9]*\)$$/\1/p' | tail -n 1); \
	case "$$rc" in \
	  0) echo "[PROTEGIDOS-BOOTSTRAP] versión 1 firmada desde la plantilla del lab";; \
	  4) echo "[PROTEGIDOS-BOOTSTRAP] ya había un manifiesto publicado: no se toca";; \
	  *) echo "[PROTEGIDOS-BOOTSTRAP] FALLA: argus-infra init rc=$${rc:-sin respuesta de la VM etcd} (/tmp/argus_protegidos_bootstrap.txt)"; exit 1;; \
	esac

# [PROTEGIDOS-MANIFIESTO-D319] ADR-060 8e.3d (Mac): tests de argus-infra (unittest, biblioteca estándar, sin red ni
# Vault) con el Python de la VM etcd, donde vive la herramienta: el validador portado de libs/protegidos, la
# configuración, la plantilla del laboratorio, el diff y la política.
test-argus-infra:
	@vagrant ssh control-1 -c "cd /tmp && python3 -I /vagrant/tools/argus-infra/test_argus_infra.py"

# [JENKINS-SIN-ROOT-D364] (Mac): en el defender, de solo lectura: ni Jenkins ni Ansible son root (el proceso y la unidad de
# Jenkins, su sudo, la clave de despliegue, los inventarios y el Makefile). Sin Jenkins instalado, el resto se comprueba igual.
.PHONY: test-jenkins-sin-root
test-jenkins-sin-root:
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh defender -c "sudo bash /vagrant/scripts/jenkins/test_jenkins_sin_root.sh" < /dev/null

# [APLICAR-CONFIG-D366] (Mac): argus-aplicar-config, la única orden con sudo del despliegue. Primero sus unittest, con
# componentes de mentira; después, en control-1, con el sudo, el etcd-server y el systemd de verdad
.PHONY: test-aplicar-config
test-aplicar-config:
	@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c "cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_aplicar_config.py" < /dev/null && \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh control-1 -c "sudo bash /vagrant/scripts/despliegue/test_aplicar_config_vm.sh" < /dev/null

# [ARGUS-DDOS-D372] (Mac): argus-ddos en el defender: sus unittest y, después, que la orden instalada es la del repo, lee la
# configuración desplegada sin avisos y no decide nada sin un terminal. No cambia nada de lo aceptado. Unos 10 s.
.PHONY: test-argus-ddos
test-argus-ddos:
	@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh defender -c "cd /tmp && python3 -I /vagrant/tools/argus-ddos/test_argus_ddos.py && sudo bash /vagrant/tools/argus-ddos/test_argus_ddos_vm.sh" < /dev/null

# [ARGUS-DEPLOY-LIMITADO-D366] (Mac): argus-etcd-nodo (unittest, en el primer nodo) y, en cada nodo del plano de control y en
# el defender [DEPLOY-DEFENDER-D367], que argus-deploy no puede ejecutar como root nada más que las órdenes del despliegue
.PHONY: test-argus-deploy
test-argus-deploy:
	@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \
	  N=$$(ruby scripts/etcd_ha/nodos_control.rb nodos ansible/inventory/group_vars/argus_dev.yml Vagrantfile | awk -F'\t' '$$1 == "nodo" {print $$2}'); \
	  [ -n "$$N" ] || { echo "❌ test-argus-deploy: sin nodos"; exit 1; }; \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh $$(echo $$N | cut -d' ' -f1) -c "cd /tmp && python3 -I /vagrant/scripts/despliegue/test_argus_etcd_nodo.py" < /dev/null || exit 1; \
	  for n in $$N; do \
	    perl scripts/emecas/con_limite.pl $$L vagrant ssh $$n -c "sudo bash /vagrant/scripts/despliegue/test_argus_deploy_vm.sh" < /dev/null || exit 1; \
	  done; \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh defender -c "sudo bash /vagrant/scripts/despliegue/test_argus_deploy_vm.sh defender" < /dev/null

# [CLAVE-BRONCE-D326] (Mac): tests de scripts/bronze_key/clave_bronce.py (unittest, biblioteca estándar, sin red) con el
# Python del defender, donde se ejecuta la orden: el bloque etcd del JSON, la respuesta de /secrets/valid/{c} y la orden.
.PHONY: test-clave-bronce
test-clave-bronce:
	@vagrant ssh defender -c "cd /tmp && python3 -I /vagrant/scripts/bronze_key/test_clave_bronce.py"

# [DESELLADO-PY-D326] (Mac): tests del desellado del Vault del lab (provisioning/vault/argus-vault-unseal; unittest, sin
# red ni Vault) con el Python de control-1, donde corre: espera a Vault, sin inicializar, desellado y clave sin salir.
.PHONY: test-vault-unseal
test-vault-unseal:
	@vagrant ssh control-1 -c "cd /tmp && python3 -I /vagrant/provisioning/vault/test_argus_vault_unseal.py"

# [FALCO-SILENCIO-D327] (Mac, VMs arriba) el test de silencio de Falco, último trozo de DEBT-FALCO-RUIDO-ADMIN-001:
# 0 eventos CRITICAL de reglas argus_* en el defender y en cada nodo del plano de control desde que se creó la VM
# (eventos.json y sus rotados). Antes de contar, en cada VM: Falco en marcha y una sonda (nobody intenta leer una clave
# vigilada: WARNING de argus_lab_clave_intento_fallido) que Falco tiene que escribir; sin eso es NO MEDIDO y FALLA.
#   FALCO_SILENCIO_DESDE: solo eventos desde esa hora UTC (AAAA-MM-DDTHH:MM:SSZ). Vacío por defecto (y en EMECAS):
#   desde la creación. Para medir a mano en VMs con historia: make falco-silencio FALCO_SILENCIO_DESDE=2026-11-15T05:00:00Z
# test-falco-silencio (Mac, sin VMs): unittest de scripts/vigilancia/falco_silencio.py.
.PHONY: falco-silencio test-falco-silencio
FALCO_SILENCIO_DESDE ?=
falco-silencio:
	@python3 -I scripts/vigilancia/falco_silencio.py lab $(if $(FALCO_SILENCIO_DESDE),--desde $(FALCO_SILENCIO_DESDE)) defender $(CONTROL_NODOS)

test-falco-silencio:
	@python3 -I scripts/vigilancia/test_falco_silencio.py

# [TERCEROS-ZEEK-D330] test-zeek-instalar (Mac, sin VMs): las funciones de scripts/vigilancia/zeek_instalar.sh (serie
# de provisioning/zeek/VERSION y la comprobación de lo instalado), también contra un comprobador que lo acepta todo.
.PHONY: test-zeek-instalar
test-zeek-instalar:
	@bash scripts/vigilancia/test_zeek_instalar.sh

# [VIGILANCIA-D321] ADR-060 8e.4d (Mac): la vigilancia de aRGus en el wazuh-manager (VM wazuh). Decoders, reglas y
# agent.conf por grupo (provisioning/wazuh/argus), agentes a su grupo y test de las reglas; todo o nada. Lo mismo que el
# aprovisionador argus-vigilancia del Vagrantfile. La versión del manager sale de provisioning/wazuh/VERSION.
vigilancia-manager-deploy:
	@vagrant ssh wazuh -c "sudo bash /vagrant/scripts/vigilancia/wazuh_manager_desplegar.sh"

# [PLANO-CONTROL-D324] comprobaciones estáticas del plano de control (Mac, sin VMs): scripts/etcd_ha/test_plano_control.py
# En el EMECAS desde DAY369: estuvo en rojo desde DAY334 sin que nadie lo viera (DEBT-TEST-PLANO-CONTROL-ROJO-001).
test-plano-control:
	@python3 -I scripts/etcd_ha/test_plano_control.py

# [PKI-NODOS-D324] d312_pki.sh nodos sobre una PKI de usar y tirar en /tmp (Mac, sin VMs): SAN con la IP de cada
# nodo, idempotente, y falla si un certificado no lleva la IP de su nodo o no lo firmó la CA
test-pki-nodos:
	@bash scripts/etcd_ha/test_pki_nodos.sh

# Cada regla de aRGus contra su línea de provisioning/wazuh/argus/tests/casos_reglas.tsv, con wazuh-logtest en el manager
test-vigilancia-reglas:
	@vagrant ssh wazuh -c "sudo bash /vagrant/scripts/vigilancia/test_reglas_wazuh.sh"

# [VIGILANCIA-D321] tests de argus-disco (unittest, biblioteca estándar) con el Python de la VM etcd, donde corre:
# configuración (rangos, tipos, defectos), medida como df y las líneas que leen el decoder y las reglas de Wazuh
test-vigilancia-disco:
	@vagrant ssh control-1 -c "cd /tmp && python3 -I /vagrant/scripts/vigilancia/test_argus_disco.py"

# [AVISO-ADMIN-D367] (Mac): argus-aviso, las alertas urgentes de Wazuh a Discord (VM wazuh). Primero sus unittest, con un
# receptor falso en 127.0.0.1; después, el servicio de verdad: usuario, credencial, lectura de alerts.json y reinicio.
#   aviso-webhook         pide el webhook por teclado, sin enseñarlo, y lo deja en la VM (0600 root). Se pierde al destruirla
#   aviso-prueba          manda a Discord un mensaje de prueba DE VERDAD
#   aviso-webhook-quitar  lo borra: los avisos siguientes solo se registran
.PHONY: test-vigilancia-aviso aviso-webhook aviso-prueba aviso-webhook-quitar
test-vigilancia-aviso:
	@L=$$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null); \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh wazuh -c "cd /tmp && python3 -I /vagrant/scripts/vigilancia/test_argus_aviso.py" < /dev/null && \
	  perl scripts/emecas/con_limite.pl $$L vagrant ssh wazuh -c "sudo bash /vagrant/scripts/vigilancia/test_aviso_vm.sh" < /dev/null

aviso-webhook:
	@vagrant ssh wazuh -c "sudo bash /vagrant/scripts/vigilancia/argus_aviso_webhook.sh poner" -- -t

aviso-prueba aviso-webhook-quitar:
	@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \
	  vagrant ssh wazuh -c "sudo bash /vagrant/scripts/vigilancia/argus_aviso_webhook.sh $(if $(filter aviso-prueba,$@),prueba,quitar)" < /dev/null

# Mac: binario + librerías + material (d312_etcd_vm_deploy.sh), JSON por Ansible (deploy-configs), reinicio y control estricto
etcd-vm-deploy:
	@$(MAKE) --no-print-directory etcd-cluster-deploy  # [ETCD-CLUSTER-D324] el etcd-server necesita el clúster antes
	@bash scripts/etcd_ha/d312_etcd_vm_deploy.sh $(PROFILE)
	@$(MAKE) --no-print-directory deploy-configs
	@vagrant ssh control-1 -c "sudo systemctl restart $(ETCD_VM_UNIDAD)"
	@$(MAKE) --no-print-directory etcd-vm-check

# [ETCD-CLUSTER-D324] etcd en clúster en los nodos del plano de control (Ansible desde el defender, como deploy-configs):
# ansible/playbooks/etcd_cluster.yml. Arranque estático; con datos solo reinicia (de uno en uno) si cambió la configuración.
#   ETCD_CLUSTER_ARGS: argumentos de más para ansible-playbook (vacío por defecto). Lo usa make test-etcd-reinicio para
#   desplegar con otros tiempos de Raft sin tocar el group_vars (-e etcd_heartbeat_interval_ms=... -e etcd_election_timeout_ms=...;
#   el playbook los valida igual). El despliegue normal no lo lleva: el group_vars es la ley.
ETCD_CLUSTER_ARGS ?=
etcd-cluster-deploy:
	@vagrant ssh defender -- -t "cd /vagrant && sudo -H -u jenkins ansible-playbook -i ansible/inventory/dev.yml ansible/playbooks/etcd_cluster.yml --diff $(ETCD_CLUSTER_ARGS)"

# [ETCD-CLUSTER-D324] el clúster de verdad (VMs arriba): idempotencia, miembros de la lista, replicación, TLS, hashkv
test-etcd-cluster:
	@bash scripts/etcd_ha/test_etcd_cluster.sh

# [ETCD-REINICIO-D325] el reinicio de uno en uno de verdad (VMs arriba): despliega con otros tiempos de Raft y vuelve a los
# del group_vars; exige orden (reinicio, salud de todos, siguiente), PID nuevo en cada nodo, ninguna escritura fallida
# durante los reinicios (quórum) y 0 CRITICAL de Falco de reglas argus_* en todos los nodos [FALCO-SILENCIO-D325].
# Entorno: ETCD_REINICIO_HB_MS, ETCD_REINICIO_EL_MS y ETCD_REINICIO_ESCRITOR_S (pausa del escritor, [1, 10], defecto 2)
test-etcd-reinicio:
	@bash scripts/etcd_ha/test_etcd_reinicio.sh

# [ALMACEN-ESCRIBE-D324] etcd-vm-check da NO SANO si el etcd-server no escribe en etcd (sin VMs: el script de verdad
# con sudo/systemctl/curl/etcdctl de mentira; 6 casos de latido fresco, viejo, ausente, sin respuesta y del JSON)
test-vm-estado-almacen:
	@bash scripts/etcd_ha/test_vm_estado_almacen.sh

# Informe (rc 0 siempre)
etcd-vm-estado:
	@vagrant ssh control-1 -c "bash $(ETCD_VM_ESTADO)"

# Estricto (EMECAS): rc 1 si etcd-server, algún miembro etcd o Vault no están sanos tras ETCD_VM_ESPERA_S
etcd-vm-check:
	@vagrant ssh control-1 -c "bash $(ETCD_VM_ESTADO) --estricto --esperar $(ETCD_VM_ESPERA_S)"

# pipeline-start: informa y, si no está sano (o la VM está parada), avisa claro y sigue (decisión 4 de Alonso, DAY317)
etcd-vm-aviso:
	@vagrant ssh control-1 -c "bash $(ETCD_VM_ESTADO) --estricto --esperar $(ETCD_VM_ESPERA_S)" > /tmp/argus_etcd_vm_aviso.txt 2>&1; rc=$$?; \
	  cat /tmp/argus_etcd_vm_aviso.txt; \
	  if [ $$rc -ne 0 ]; then \
	    echo "[ETCD-VM-AVISO] la VM etcd NO está sana (o está parada): los componentes arrancan y protegen, pero sin clave HMAC no"; \
	    echo "[ETCD-VM-AVISO] firman bronce ni CSV hasta que vuelvan etcd-server, etcd y Vault. Ver: make etcd-vm-estado; VM parada: vagrant up control-1"; \
	  fi

etcd-server-start:  # [ETCD-VM-D317] arranca el servicio de la VM etcd y exige que quede sano
	@vagrant ssh control-1 -c "sudo systemctl start $(ETCD_VM_UNIDAD)"
	@$(MAKE) --no-print-directory etcd-vm-check

etcd-server-stop:  # [ETCD-VM-D317] para el servicio de la VM etcd (Restart=always no lo relanza tras un stop explícito)
	@vagrant ssh control-1 -c "sudo systemctl stop $(ETCD_VM_UNIDAD); echo \"etcd-server de la VM etcd: \$$(systemctl is-active $(ETCD_VM_UNIDAD))\""

# ============================================================================
# TSAN Validation Suite (Day 48 Phase 0)
# ============================================================================

tsan-all:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔬 TSAN Full Validation Suite - Day 48 Phase 0           ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Step 1: Clean previous TSAN builds..."
	@$(MAKE) PROFILE=tsan clean
	@vagrant ssh -c "mkdir -p /vagrant/tsan-reports/day48"
	@echo ""
	@echo "Step 2: Build all components with TSAN..."
	@$(MAKE) PROFILE=tsan all
	@echo ""
	@echo "Step 3: Run unit tests with TSAN..."
	@echo ""
	@echo "  Testing Sniffer..."
	@vagrant ssh -c 'cd $(SNIFFER_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/sniffer-tsan history_size=7 second_deadlock_stack=1" \
		ctest --output-on-failure 2>&1 | tee /vagrant/tsan-reports/day48/sniffer-tsan-tests.log' || true
	@echo ""
	@echo "  Testing ML Detector..."
	@vagrant ssh -c 'cd $(ML_DETECTOR_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/ml-detector-tsan history_size=7" \
		ctest --output-on-failure 2>&1 | tee /vagrant/tsan-reports/day48/ml-detector-tsan-tests.log' || true
	@echo ""
	@echo "  Testing etcd-server..."
	@vagrant ssh -c 'cd $(ETCD_SERVER_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/etcd-server-tsan history_size=7" \
		ctest --output-on-failure 2>&1 | tee /vagrant/tsan-reports/day48/etcd-server-tsan-tests.log' || true
	@echo ""
	@echo "Step 4: Run integration test (5 min)..."
	@vagrant ssh -c 'cd /vagrant/sniffer && \
		mkdir -p $(SNIFFER_BUILD_DIR) && cd $(SNIFFER_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/sniffer-integration history_size=7" \
		timeout 300 ./sniffer -c $(SNIFFER_CFG) > /vagrant/tsan-reports/day48/sniffer-integration.log 2>&1 &' || true
	@vagrant ssh -c 'cd /vagrant/ml-detector && \
		mkdir -p $(ML_DETECTOR_BUILD_DIR) && cd $(ML_DETECTOR_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/ml-detector-integration history_size=7" \
		timeout 300 ./ml-detector -c $(ML_DETECTOR_CFG) > /vagrant/tsan-reports/day48/ml-detector-integration.log 2>&1 &' || true
	@vagrant ssh -c 'cd /vagrant/etcd-server && \
		mkdir -p $(ETCD_SERVER_BUILD_DIR) && cd $(ETCD_SERVER_BUILD_DIR) && \
		TSAN_OPTIONS="log_path=/vagrant/tsan-reports/day48/etcd-server-integration history_size=7" \
		timeout 300 ./etcd-server -c $(ETCD_SERVER_CFG) > /vagrant/tsan-reports/day48/etcd-server-integration.log 2>&1 &' || true
	@sleep 310
	@vagrant ssh -c "pkill -f 'sniffer|ml-detector|etcd-server' || true"
	@echo ""
	@echo "Step 5: Create baseline symlink..."
	@vagrant ssh -c "ln -sfn /vagrant/tsan-reports/day48 /vagrant/tsan-reports/baseline"
	@echo ""
	@echo "✅ TSAN Full Validation Complete"
	@echo ""
	@echo "📊 Reports generated:"
	@echo "   /vagrant/tsan-reports/day48/"
	@echo "   /vagrant/tsan-reports/baseline/ → day48/"
	@echo ""
	@$(MAKE) tsan-summary

tsan-quick:
	@echo "⚡ TSAN Quick Check..."
	@$(MAKE) PROFILE=tsan sniffer ml-detector
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
	@echo "✅ Quick TSAN check complete"

tsan-clean:
	@echo "🧹 Cleaning TSAN builds..."
	@$(MAKE) PROFILE=tsan clean
	@vagrant ssh -c "rm -rf /vagrant/tsan-reports/day48"
	@echo "✅ TSAN artifacts cleaned"

tsan-summary:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  📊 TSAN Validation Summary                                ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "Unit Tests Results:"
	@echo "-------------------"
	@vagrant ssh -c "grep -E 'tests passed|test.*PASSED|PASS' /vagrant/tsan-reports/day48/sniffer-tsan-tests.log 2>/dev/null | tail -5 || echo 'No sniffer results'"
	@vagrant ssh -c "grep -E 'tests passed|test.*PASSED|PASS' /vagrant/tsan-reports/day48/ml-detector-tsan-tests.log 2>/dev/null | tail -5 || echo 'No ml-detector results'"
	@echo ""
	@echo "Race Conditions Detected:"
	@echo "-------------------------"
	@vagrant ssh -c "find /vagrant/tsan-reports/day48 -name '*-tsan.*' -exec grep -l 'WARNING: ThreadSanitizer' {} \; | wc -l | xargs echo 'Files with warnings:'" || echo "0"
	@echo ""
	@echo "Integration Test Status:"
	@echo "------------------------"
	@vagrant ssh -c "ls -lh /vagrant/tsan-reports/day48/*-integration.log 2>/dev/null | wc -l | xargs echo 'Components tested:'" || echo "0"
	@echo ""
	@echo "📁 Full reports: /vagrant/tsan-reports/day48/"
	@echo "════════════════════════════════════════════════════════════"

tsan-status:
	@echo "🔍 TSAN Build Status:"
	@echo ""
	@vagrant ssh -c "ls -lh $(SNIFFER_BUILD_DIR)/sniffer 2>/dev/null && echo '  ✅ Sniffer (TSAN)' || echo '  ❌ Sniffer not built'"
	@vagrant ssh -c "ls -lh $(ML_DETECTOR_BUILD_DIR)/ml-detector 2>/dev/null && echo '  ✅ ML Detector (TSAN)' || echo '  ❌ ML Detector not built'"
	@vagrant ssh -c "ls -lh $(ETCD_SERVER_BUILD_DIR)/etcd-server 2>/dev/null && echo '  ✅ etcd-server (TSAN)' || echo '  ❌ etcd-server not built'"
	@echo ""
	@echo "Reports:"
	@vagrant ssh -c "ls -lh /vagrant/tsan-reports/day48/*.log 2>/dev/null | wc -l | xargs echo '  Log files:'" || echo "  ❌ No reports"

# ============================================================================
# Test Hardening Suite (Day 46/47)
# ============================================================================

test-hardening-build: proto etcd-client-build
	@echo "🔨 Building Test-Driven Hardening Suite..."
	@vagrant ssh -c 'cd $(SNIFFER_BUILD_DIR) && \
		cmake $(CMAKE_FLAGS) .. && \
		make test_sharded_flow_full_contract \
		     test_ring_consumer_protobuf \
		     test_sharded_flow_multithread -j4'

test-hardening-run:
	@echo "🧪 Running Test-Driven Hardening Suite..."
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ./test_sharded_flow_full_contract"
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ./test_ring_consumer_protobuf"
	@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ./test_sharded_flow_multithread"

test-hardening: test-hardening-build test-hardening-run

# =============================================================================
# CRYPTOGRAPHIC PROVISIONING (ADR-013, ADR-019)
# tools/provision.sh — single source of truth para keypairs + seeds
# Compatible AppArmor desde el primer día (paths fijos /etc/ml-defender/)
# =============================================================================

provision:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔐 ML Defender — Cryptographic Provisioning (PHASE 1)    ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@echo ""
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh full"
	@echo ""
	@echo "✅ Provisioning completo"

provision-crypto:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔐 aRGus NDR — Provision Crypto (ADR-044)                ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh -c "bash /vagrant/scripts/jenkins/provision_crypto.sh $(if $(FORCE),--force,) $(if $(AUDIT_OUT),--audit-out $(AUDIT_OUT),)"

provision-crypto-force:
	@$(MAKE) provision-crypto FORCE=1

provision-status:
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh status"

provision-check:
	@echo "🔍 Verificando claves criptográficas..."
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh verify" || \
		(echo "" && \
		 echo "❌ Claves ausentes o inválidas." && \
		 echo "   Ejecuta: make provision" && \
		 exit 1)
	@echo "✅ Claves verificadas"

provision-reprovision:
	@test -n "$(COMPONENT)" || \
		(echo "❌ Uso: make provision-reprovision COMPONENT=sniffer" && \
		 echo "   Componentes: etcd-server sniffer ml-detector firewall-acl-agent" && \
		 exit 1)
	@echo "⚠️  Re-provisionando $(COMPONENT)..."
	@vagrant ssh -c "sudo bash /vagrant/tools/provision.sh reprovision $(COMPONENT)"
	@echo "✅ Re-provisioning de $(COMPONENT) completo"

# ─── seed-client ─────────────────────────────────────────────────────────────
# Biblioteca de lectura de material criptográfico base (PHASE 1, ADR-013)
# Dependencia: nlohmann_json
# Ejecutar ANTES de crypto-transport si se recompila desde cero.

vault-client-build: seed-client-build crypto-transport-build
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building vault-client Library (ADR-044)               ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/common && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@vagrant ssh -c 'cd /vagrant/common/build && sudo make install && sudo ldconfig'
	@echo "✅ vault-client instalado en /usr/local/lib"

vault-client-clean:
	@vagrant ssh -c 'rm -rf /vagrant/common/build'
	@vagrant ssh -c 'sudo rm -f /usr/local/lib/libvault_client.so*'
	@vagrant ssh -c 'sudo ldconfig'
	@echo "✅ vault-client limpiado"

vault-client-test:
	@vagrant ssh -c 'cd /vagrant/common/build && ctest --no-tests=error --output-on-failure'

seed-client-build:
	@echo "╔══════════════════════════════════════════════╗"
	@echo "║  Building seed-client...                     ║"
	@echo "╚══════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/libs/seed-client && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@vagrant ssh -c 'cd /vagrant/libs/seed-client/build && sudo make install && sudo ldconfig'
	@echo "✅ seed-client instalado"

seed-client-test:
	@echo "─── seed-client tests ───────────────────────"
	@vagrant ssh -c 'cd /vagrant/libs/seed-client/build && ctest --no-tests=error --output-on-failure'

seed-client-clean:
	@vagrant ssh -c 'rm -rf /vagrant/libs/seed-client/build'
	@vagrant ssh -c 'sudo rm -f /usr/local/lib/libseed_client.so*'
	@echo "✅ seed-client limpiado"

seed-client-rebuild: seed-client-clean seed-client-build seed-client-test

# ============================================================================
# PRODUCCIÓN — ADR-030 Variant A — DAY 133
# Build/Runtime Separation (BSR) axiom — ADR-039
# Todos los targets prod-* corren en dev VM.
# Todos los check-prod-* corren en hardened VM.
# Lógica compleja → tools/prod/ (nunca inline).
# ============================================================================

.PHONY: prod-init-dist prod-build-x86 prod-collect-libs prod-sign prod-checksums prod-deploy-seeds
.PHONY: prod-verify prod-deploy-x86 prod-full-x86
.PHONY: check-prod-no-compiler check-prod-apparmor check-prod-capabilities
.PHONY: check-prod-permissions check-prod-falco check-prod-all
.PHONY: hardened-up hardened-halt hardened-destroy hardened-ssh
.PHONY: hardened-full hardened-redeploy vendor-download
.PHONY: hardened-setup-user hardened-setup-apparmor hardened-setup-falco hardened-setup-apt-integrity
.PHONY: hardened-setup-filesystem hardened-provision-all hardened-verify

HARDENED_X86_DIR   := vagrant/hardened-x86
DIST_X86           := dist/x86
ARGUS_BIN_DIST     := $(DIST_X86)/bin
ARGUS_LIB_DIST     := $(DIST_X86)/lib
ARGUS_PLUGIN_DIST  := $(DIST_X86)/plugins

# ── Guard: solo ejecutable desde dev VM (tiene compilador) ───────────────────
_check-dev-env:
	@vagrant ssh -c 'which clang++ > /dev/null 2>&1' || \
	  (echo "FAIL: prod targets requieren dev VM (clang++ no encontrado)"; exit 1)
	@echo "OK: dev VM detectada"

# ── Guard: hardened VM levantada ─────────────────────────────────────────────
_check-hardened-up:
	@cd $(HARDENED_X86_DIR) && vagrant status 2>/dev/null | grep -q running || \
	  (echo "FAIL: hardened-x86 VM no está corriendo. Ejecuta: make hardened-up"; exit 1)

# ─────────────────────────────────────────────────────────────────────────────
# Gestión de la hardened VM
# ─────────────────────────────────────────────────────────────────────────────

hardened-up:
	@echo "=== Levantando hardened-x86 VM ==="
	@cd $(HARDENED_X86_DIR) && vagrant up

hardened-halt:
	@echo "=== Parando hardened-x86 VM ==="
	@cd $(HARDENED_X86_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh default

hardened-destroy:
	@echo "=== Destruyendo hardened-x86 VM ==="
	@cd $(HARDENED_X86_DIR) && vagrant destroy -f

hardened-ssh:
	@cd $(HARDENED_X86_DIR) && vagrant ssh

# ─────────────────────────────────────────────────────────────────────────────
# dist/ — estructura de artefactos de producción
# ─────────────────────────────────────────────────────────────────────────────

prod-init-dist:
	@echo "=== Inicializando dist/x86/ ==="
	@mkdir -p $(ARGUS_BIN_DIST) $(ARGUS_LIB_DIST) $(ARGUS_PLUGIN_DIST)
	@echo "OK: dist/x86/{bin,lib,plugins} listos"

# ─────────────────────────────────────────────────────────────────────────────
# Compilación de binarios de producción
# Flags: PROFILE_PRODUCTION (-O3 -march=native -DNDEBUG -flto)
# Salida: dist/x86/bin/
# ─────────────────────────────────────────────────────────────────────────────

prod-build-x86: _check-dev-env prod-init-dist
	@echo "=== Building production binaries (x86-64) ==="
	@echo "── Step 1: pipeline-build PROFILE=production ──"
	$(MAKE) PROFILE=production pipeline-build
	@echo "── Step 2: recolectando binarios → dist/x86/ ──"
	@vagrant ssh -c 'bash /vagrant/tools/prod/build-x86.sh'
	@echo "OK: binarios en $(ARGUS_BIN_DIST)/"

# ─────────────────────────────────────────────────────────────────────────────
# Recolección de librerías runtime mínimas
# Solo lo que el pipeline necesita para ejecutar — sin dev deps
# Salida: dist/x86/lib/
# ─────────────────────────────────────────────────────────────────────────────

prod-collect-libs: _check-dev-env prod-init-dist
	@echo "=== Collecting runtime libraries ==="
	@vagrant ssh -c 'bash /vagrant/tools/prod/collect-libs.sh'
	@echo "OK: libs en $(ARGUS_LIB_DIST)/"

# ─────────────────────────────────────────────────────────────────────────────
# Firma Ed25519 de binarios + plugins
# Usa la misma clave que ADR-025 (plugin_signing.sk en la dev VM)
# ─────────────────────────────────────────────────────────────────────────────

prod-sign: _check-dev-env
	@echo "=== Signing production binaries (Ed25519) ==="
	@vagrant ssh -c 'sudo bash /vagrant/tools/prod/sign-binaries.sh'
	@echo "OK: .sig generados en $(DIST_X86)/"

# ─────────────────────────────────────────────────────────────────────────────
# SHA256SUMS — checksum de todos los artefactos en dist/x86/
# ─────────────────────────────────────────────────────────────────────────────

prod-checksums: _check-dev-env
	@echo "=== Generating SHA256SUMS ==="
	@vagrant ssh -c '\
	  cd /vagrant/$(DIST_X86) && \
	  find bin/ lib/ plugins/ -type f ! -name "*.sig" ! -name "SHA256SUMS*" \
	    -exec sha256sum {} \; | sort > SHA256SUMS && \
	  echo "OK: SHA256SUMS generado (lines=$$(wc -l < SHA256SUMS))"'

# ─────────────────────────────────────────────────────────────────────────────
# Verificación de SHA256SUMS + firmas Ed25519
# Se puede ejecutar en cualquier entorno (dev o hardened)
# ─────────────────────────────────────────────────────────────────────────────

prod-verify:
	@echo "=== Verifying production artifacts ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'bash /vagrant/tools/prod/verify-artifacts.sh'

# ─────────────────────────────────────────────────────────────────────────────
# Deploy a hardened VM
# Instala binarios, libs y plugins en /opt/argus/
# ─────────────────────────────────────────────────────────────────────────────

prod-deploy-x86: _check-hardened-up
	@echo "=== Deploying to hardened-x86 VM ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/tools/prod/deploy-hardened.sh'
	@echo "OK: pipeline desplegado en /opt/argus/"

# ─────────────────────────────────────────────────────────────────────────────
# prod-deploy-seeds — Copia seeds desde dev VM a hardened VM
# Decisión Consejo D2 (DAY 134): seeds NO en EMECAS — deploy explícito.
#
# ⚠️  SEGURIDAD: seeds pasan brevemente por Mac host via /vagrant (shared folder).
#     Aceptable en Vagrant dev/test. En producción real: transferencia directa cifrada.
#     DEBT-SEEDS-SECURE-TRANSFER-001 (post-FEDER, Jenkins + hardware físico).
# ─────────────────────────────────────────────────────────────────────────────
prod-deploy-seeds: _check-hardened-up
	@echo "=== Deploying seeds to hardened-x86 VM ==="
	@echo "⚠️  Seeds pasan por Mac host via /vagrant — solo para Vagrant dev/test"
	@mkdir -p dist/seeds
	@chmod 700 dist/seeds
	@echo "── Step 1: extrayendo seeds de dev VM ──"
	@vagrant ssh -c 'sudo cp -r /etc/ml-defender/*/seed.bin /etc/ml-defender/*/seed.hex /tmp/seeds-export/ 2>/dev/null || true; 		sudo mkdir -p /tmp/seeds-export; 		for comp in etcd-server sniffer ml-detector firewall-acl-agent; do 			sudo mkdir -p /tmp/seeds-export/$$comp; 			sudo cp /etc/ml-defender/$$comp/seed.bin /tmp/seeds-export/$$comp/; 			sudo cp /etc/ml-defender/$$comp/seed.hex /tmp/seeds-export/$$comp/; 		done; 		sudo cp -r /tmp/seeds-export/* /vagrant/dist/seeds/; 		sudo chmod -R 700 /vagrant/dist/seeds/; 		sudo rm -rf /tmp/seeds-export'
	@echo "── Step 2: instalando seeds en hardened VM ──"
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c '		for comp in etcd-server sniffer ml-detector firewall-acl-agent; do 			sudo cp /vagrant/dist/seeds/$$comp/seed.bin /etc/ml-defender/$$comp/seed.bin; 			sudo cp /vagrant/dist/seeds/$$comp/seed.hex /etc/ml-defender/$$comp/seed.hex; 			sudo chmod 0400 /etc/ml-defender/$$comp/seed.bin; 			sudo chmod 0400 /etc/ml-defender/$$comp/seed.hex; 			sudo chown argus:argus /etc/ml-defender/$$comp/seed.bin; 			sudo chown argus:argus /etc/ml-defender/$$comp/seed.hex; 			echo "  ✅ $$comp/seed.bin desplegado"; 		done'
	@echo "── Step 2b: desplegando plugin_signing.pk (clave pública) ──"
	@vagrant ssh -c 'sudo cp /etc/ml-defender/plugins/plugin_signing.pk /vagrant/dist/seeds/plugin_signing.pk; sudo chmod 644 /vagrant/dist/seeds/plugin_signing.pk'
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo cp /vagrant/dist/seeds/plugin_signing.pk /etc/ml-defender/plugins/plugin_signing.pk; sudo chmod 0444 /etc/ml-defender/plugins/plugin_signing.pk; sudo chown root:argus /etc/ml-defender/plugins/plugin_signing.pk; echo "  ✅ plugin_signing.pk desplegado"'
	@rm -f dist/seeds/plugin_signing.pk
	@echo "── Step 3: limpieza inmediata de dist/seeds/ ──"
	@rm -rf dist/seeds/
	@echo "  ✅ dist/seeds/ eliminado del Mac host"
	@echo "✅ prod-deploy-seeds completado (4 componentes)"

# ─────────────────────────────────────────────────────────────────────────────
# Pipeline completo: build → libs → sign → checksums → deploy
# ─────────────────────────────────────────────────────────────────────────────

prod-full-x86: prod-build-x86 prod-collect-libs prod-sign prod-checksums prod-deploy-x86
	@echo ""
	@echo "╔══════════════════════════════════════════════════════╗"
	@echo "║  ✅ prod-full-x86 COMPLETADO                        ║"
	@echo "║  Ejecuta: make check-prod-all                       ║"
	@echo "╚══════════════════════════════════════════════════════╝"

# ─────────────────────────────────────────────────────────────────────────────
# Provisioning de la hardened VM
# Estos targets configuran el sistema en la hardened VM.
# Se ejecutan UNA VEZ tras el primer vagrant up, o tras un destroy+up.
# ─────────────────────────────────────────────────────────────────────────────

hardened-setup-filesystem: _check-hardened-up
	@echo "=== Setting up filesystem (user, dirs, permissions) ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/vagrant/hardened-x86/scripts/setup-filesystem.sh'

hardened-setup-apparmor: _check-hardened-up
	@echo "=== Installing AppArmor profiles (4 components) ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/vagrant/hardened-x86/scripts/setup-apparmor.sh'

hardened-setup-falco: _check-hardened-up
	@echo "=== Installing and configuring Falco ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/vagrant/hardened-x86/scripts/setup-falco.sh'

hardened-setup-apt-integrity: _check-hardened-up
	@echo "=== APT Sources Integrity (DEBT-PROD-APT-SOURCES-INTEGRITY-001) ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/vagrant/hardened-x86/scripts/setup-apt-integrity.sh'

hardened-provision-all: hardened-setup-filesystem hardened-setup-apparmor hardened-setup-falco hardened-setup-apt-integrity
	@echo "✅ Provisioning completo — ejecuta make check-prod-all"

# ─────────────────────────────────────────────────────────────────────────────
# CHECK-PROD — Gates de seguridad en hardened VM
# Cada check es independiente y falla con exit 1 si no se cumple.
# ─────────────────────────────────────────────────────────────────────────────

# BSR gate: cero compiladores (dpkg + PATH, dos capas)
check-prod-no-compiler: _check-hardened-up
	@echo "=== BSR: verifying no compiler in production ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c '\
	  FAIL=0; \
	  if dpkg -l 2>/dev/null | grep -qE "^ii\s+(gcc|g\+\+|clang|clang-[0-9]+|cmake|build-essential)[[:space:]]"; then \
	    echo "FAIL (dpkg): compiler package found"; FAIL=1; \
	  fi; \
	  for cmd in gcc g++ clang clang++ cc c++ cmake; do \
	    if command -v $$cmd > /dev/null 2>&1; then \
	      echo "FAIL (PATH): $$cmd found at $$(which $$cmd)"; FAIL=1; \
	    fi; \
	  done; \
	  [ $$FAIL -eq 0 ] && echo "OK: no compiler present (dpkg + PATH verified)" || exit 1'

# AppArmor: 4 perfiles en modo enforce
check-prod-apparmor: _check-hardened-up
	@echo "=== AppArmor: verifying 4 profiles in enforce mode ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c '\
	  FAIL=0; \
	  for comp in etcd-server sniffer ml-detector firewall-acl-agent; do \
	    STATUS=$$(sudo aa-status 2>/dev/null | grep -c "argus-$$comp"); \
	    if [ "$$STATUS" -eq 0 ]; then \
	      echo "FAIL: argus-$$comp not in enforce mode"; FAIL=1; \
	    else \
	      echo "OK: argus-$$comp enforce"; \
	    fi; \
	  done; \
	  [ $$FAIL -eq 0 ] || exit 1'

# Capabilities: sniffer y firewall-acl-agent tienen los caps mínimos
check-prod-capabilities: _check-hardened-up
	@echo "=== Linux Capabilities: verifying setcap on sniffer and firewall ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c '\
	  FAIL=0; \
	  SNIFFER_CAPS=$$(/usr/sbin/getcap /opt/argus/bin/sniffer 2>/dev/null); \
	  if echo "$$SNIFFER_CAPS" | grep -q "cap_net_admin,cap_net_raw,cap_ipc_lock,cap_bpf=eip"; then \
	    echo "OK: sniffer caps: $$SNIFFER_CAPS"; \
	  else \
	    echo "FAIL: sniffer missing required caps (got: $$SNIFFER_CAPS)"; FAIL=1; \
	  fi; \
	  FW_CAPS=$$(/usr/sbin/getcap /opt/argus/bin/firewall-acl-agent 2>/dev/null); \
	  if echo "$$FW_CAPS" | grep -q "cap_net_admin"; then \
	    echo "OK: firewall caps: $$FW_CAPS"; \
	  else \
	    echo "FAIL: firewall-acl-agent missing required caps (got: $$FW_CAPS)"; FAIL=1; \
	  fi; \
	  [ $$FAIL -eq 0 ] || exit 1'

# Permisos: ownership argus:argus, modos correctos
check-prod-permissions: _check-hardened-up
	@echo "=== Filesystem permissions: /opt/argus/, /etc/ml-defender/, /var/log/argus/ ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c 'sudo bash /vagrant/tools/prod/check-permissions.sh'

# Falco: servicio activo y reglas cargadas
check-prod-falco: _check-hardened-up
	@echo "=== Falco: verifying service and rules ==="
	@cd $(HARDENED_X86_DIR) && vagrant ssh -c '\
	  sudo systemctl is-active falco > /dev/null 2>&1 || \
	    (echo "FAIL: falco service not running"; exit 1); \
	  echo "OK: falco active"; \
	  RULES=$$(grep -c "^- rule: argus_" /etc/falco/rules.d/argus.yaml 2>/dev/null || echo 0); \
	  [ "$$RULES" -gt 0 ] && echo "OK: $$RULES argus rules loaded" || \
	    echo "WARN: no argus-specific rules found"'

# Gate completo: todos los checks
check-prod-all: check-prod-no-compiler check-prod-apparmor check-prod-capabilities check-prod-permissions check-prod-falco
	@echo ""
	@echo "╔══════════════════════════════════════════════════════╗"
	@echo "║  ✅ check-prod-all PASSED                           ║"
	@echo "║  hardened-x86 VM cumple todos los gates de          ║"
	@echo "║  seguridad ADR-030 Variant A (DAY 133)              ║"
	@echo "╚══════════════════════════════════════════════════════╝"

# Verificación rápida del estado de la hardened VM
hardened-verify: check-prod-all
# ─────────────────────────────────────────────────────────────────────────────
# vendor-download — verifica Falco .deb en dist/vendor/ (producido por EMECAS dev)
# [CACHE-DESCARGAS-D341] el .deb lo baja el aprovisionador falco del defender (falco_instalar.sh descarga); este target
# solo verifica, contra provisioning/falco/SHA256 (la autoridad; ya no hay un fichero de hashes en dist/vendor/).
# ─────────────────────────────────────────────────────────────────────────────
vendor-download:
	@V=$$(tr -d '[:space:]' < provisioning/falco/VERSION); N=falco_$${V}_amd64.deb; D=dist/vendor/$$N; \
	if [ ! -f "$$D" ]; then \
		echo "FAIL: $$D no encontrado."; \
		echo "      Lo baja el defender al aprovisionarse (aprovisionador falco): vagrant provision defender"; \
		exit 1; \
	fi; \
	EXPECTED=$$(grep -v '^[[:space:]]*#' provisioning/falco/SHA256 | awk -v n="$$N" 'NF == 2 && $$2 == n {print $$1}'); \
	ACTUAL=$$(shasum -a 256 "$$D" | cut -d' ' -f1); \
	if [ -z "$$EXPECTED" ] || [ "$$ACTUAL" != "$$EXPECTED" ]; then \
		echo "FAIL: sha256 de $$D ($$ACTUAL) no es el de provisioning/falco/SHA256 ($${EXPECTED:-sin línea para $$N})"; \
		exit 1; \
	fi; \
	echo "✅ $$D verificado contra provisioning/falco/SHA256"


# ─────────────────────────────────────────────────────────────────────────────
# hardened-full — EMECAS hardened: destroy → provision → build → deploy → check
# Decisión Consejo D6 (DAY 134). Gate pre-merge feature/adr030-variant-a.
# ─────────────────────────────────────────────────────────────────────────────
hardened-full:
	@echo ""
	@echo "╔══════════════════════════════════════════════════════╗"
	@echo "║  EMECAS HARDENED — destroy → build → check          ║"
	@echo "║  Gate pre-merge: feature/adr030-variant-a           ║"
	@echo "╚══════════════════════════════════════════════════════╝"
	@echo ""
	$(MAKE) hardened-destroy
	$(MAKE) hardened-up
	$(MAKE) vendor-download
	$(MAKE) hardened-provision-all
	$(MAKE) prod-full-x86
	$(MAKE) check-prod-all
	@echo ""
	@echo "╔══════════════════════════════════════════════════════╗"
	@echo "║  ✅ EMECAS HARDENED PASSED                          ║"
	@echo "║  feature/adr030-variant-a autorizado para merge     ║"
	@echo "╚══════════════════════════════════════════════════════╝"

hardened-full-with-seeds:
	@echo "⚠️  TESTING/FEDER ONLY — NO usar en producción"
	$(MAKE) hardened-full
	$(MAKE) prod-deploy-seeds
	$(MAKE) check-prod-all

# ─────────────────────────────────────────────────────────────────────────────
# hardened-redeploy — iteración rápida sin destroy (Consejo D1 DAY 134)
# Asume VM ya levantada y provisionada. Solo build → deploy → check.
# ─────────────────────────────────────────────────────────────────────────────
hardened-redeploy:
	@echo "=== HARDENED REDEPLOY (sin destroy) ==="
	$(MAKE) prod-full-x86
	$(MAKE) check-prod-all
	@echo "✅ hardened-redeploy PASSED"


# ============================================================================
# Experiment Comparative: Zeek vs aRGus NDR (DAY 147)
# Phase 1: default policy scripts (out-of-the-box)
# Symmetric to Suricata experiment (DAY 146)
# Dataset: CTU-13 Neris — ground truth: 147.32.84.165 (646 flows)
# Detection: notice.log (primary) + conn.log (behavioral complement)
# Usage:
#   make experiment-zeek-up       # arrancar VMs
#   make experiment-zeek-run      # ejecutar 3 runs (10/50/100 Mbps)
#   make experiment-zeek-results  # parsear logs -> métricas
#   make experiment-zeek-down     # parar VMs
# ============================================================================

ZEEK_DIR     := experiments/zeek-comparative
ZEEK_LOGS    := /vagrant/logs/experiment/zeek
CTU13_NERIS  := /vagrant/datasets/ctu13/botnet-capture-20110810-neris.pcap

.PHONY: experiment-zeek-up experiment-zeek-down experiment-zeek-run
.PHONY: experiment-zeek-replay-10 experiment-zeek-replay-50 experiment-zeek-replay-100
.PHONY: experiment-zeek-results experiment-zeek-status
.PHONY: up-zeek halt-zeek

up-zeek:
	@cd $(ZEEK_DIR) && vagrant up zeek

halt-zeek:
	@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek

experiment-zeek-up:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🦓 Experiment Zeek — Arrancar VMs                        ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@cd $(ZEEK_DIR) && vagrant up zeek
	@cd $(ZEEK_DIR) && vagrant up client
	@echo "✅ VMs del experimento Zeek arrancadas"
	@cd $(ZEEK_DIR) && vagrant status

experiment-zeek-down:
	@echo "🛑 Parando VMs del experimento Zeek..."
	@cd $(ZEEK_DIR) && bash $(CURDIR)/scripts/emecas/lab_parar.sh client zeek
	@echo "✅ VMs paradas"

experiment-zeek-status:
	@cd $(ZEEK_DIR) && vagrant status
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c \
	  "export PATH=/opt/zeek/bin:\$$PATH && zeek --version" 2>/dev/null || true

experiment-zeek-replay-10:
	@echo "🦓 [Zeek Phase 1] Replay CTU-13 Neris — 10 Mbps..."
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c " \
	  export PATH=/opt/zeek/bin:\$$PATH && \
	  pkill zeek 2>/dev/null || true && \
	  sleep 2 && \
	  rm -rf $(ZEEK_LOGS)/10mbps && \
	  mkdir -p $(ZEEK_LOGS)/10mbps && \
	  cd $(ZEEK_LOGS)/10mbps && \
	  sudo /opt/zeek/bin/zeek -r /vagrant/datasets/ctu13/botnet-capture-20110810-neris.pcap local > zeek-stdout.log 2>&1 && \
	  sleep 5 && \
	  echo 'Zeek started, PID:' \$$(pgrep zeek)"
	@cd $(ZEEK_DIR) && vagrant ssh client -c " \
	  sudo tcpreplay -i eth1 --mbps=10 --stats=1 $(CTU13_NERIS) \
	    > /vagrant/logs/experiment/zeek/tcpreplay-zeek-10mbps.log 2>&1; \
	  echo \"exit=\$$?\" >> /vagrant/logs/experiment/zeek/tcpreplay-zeek-10mbps.log" || true
	@cd $(ZEEK_DIR) && vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/experiment/zeek/tcpreplay-zeek-10mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Zeek (15s)..."
	@sleep 15
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c \
	  "pkill zeek 2>/dev/null || true; sleep 2; \
	   echo 'Logs en $(ZEEK_LOGS)/10mbps:'; ls -lh $(ZEEK_LOGS)/10mbps/"

experiment-zeek-replay-50:
	@echo "🦓 [Zeek Phase 1] Replay CTU-13 Neris — 50 Mbps..."
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c " \
	  export PATH=/opt/zeek/bin:\$$PATH && \
	  pkill zeek 2>/dev/null || true && \
	  sleep 2 && \
	  rm -rf $(ZEEK_LOGS)/50mbps && \
	  mkdir -p $(ZEEK_LOGS)/50mbps && \
	  cd $(ZEEK_LOGS)/50mbps && \
	  sudo /opt/zeek/bin/zeek -r /vagrant/datasets/ctu13/botnet-capture-20110810-neris.pcap local > zeek-stdout.log 2>&1 && \
	  sleep 5 && \
	  echo 'Zeek started, PID:' \$$(pgrep zeek)"
	@cd $(ZEEK_DIR) && vagrant ssh client -c " \
	  sudo tcpreplay -i eth1 --mbps=50 --stats=1 $(CTU13_NERIS) \
	    > /vagrant/logs/experiment/zeek/tcpreplay-zeek-50mbps.log 2>&1; \
	  echo \"exit=\$$?\" >> /vagrant/logs/experiment/zeek/tcpreplay-zeek-50mbps.log" || true
	@cd $(ZEEK_DIR) && vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/experiment/zeek/tcpreplay-zeek-50mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Zeek (15s)..."
	@sleep 15
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c \
	  "pkill zeek 2>/dev/null || true; sleep 2; \
	   echo 'Logs en $(ZEEK_LOGS)/50mbps:'; ls -lh $(ZEEK_LOGS)/50mbps/"

experiment-zeek-replay-100:
	@echo "🦓 [Zeek Phase 1] Replay CTU-13 Neris — 100 Mbps..."
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c " \
	  export PATH=/opt/zeek/bin:\$$PATH && \
	  pkill zeek 2>/dev/null || true && \
	  sleep 2 && \
	  rm -rf $(ZEEK_LOGS)/100mbps && \
	  mkdir -p $(ZEEK_LOGS)/100mbps && \
	  cd $(ZEEK_LOGS)/100mbps && \
	  sudo /opt/zeek/bin/zeek -r /vagrant/datasets/ctu13/botnet-capture-20110810-neris.pcap local > zeek-stdout.log 2>&1 && \
	  sleep 5 && \
	  echo 'Zeek started, PID:' \$$(pgrep zeek)"
	@cd $(ZEEK_DIR) && vagrant ssh client -c " \
	  sudo tcpreplay -i eth1 --mbps=100 --stats=1 $(CTU13_NERIS) \
	    > /vagrant/logs/experiment/zeek/tcpreplay-zeek-100mbps.log 2>&1; \
	  echo \"exit=\$$?\" >> /vagrant/logs/experiment/zeek/tcpreplay-zeek-100mbps.log" || true
	@cd $(ZEEK_DIR) && vagrant ssh client -c \
	  "grep -E 'Test complete|Actual:|Successful packets|Failed packets|exit=' \
	   /vagrant/logs/experiment/zeek/tcpreplay-zeek-100mbps.log 2>/dev/null | tail -6" || true
	@echo "⏳ Esperando drain Zeek (15s)..."
	@sleep 15
	@cd $(ZEEK_DIR) && vagrant ssh zeek -c \
	  "pkill zeek 2>/dev/null || true; sleep 2; \
	   echo 'Logs en $(ZEEK_LOGS)/100mbps:'; ls -lh $(ZEEK_LOGS)/100mbps/"

experiment-zeek-results:
	@echo "📊 Parseando resultados Zeek (notice.log + conn.log)..."
	@for SPEED in 10mbps 50mbps 100mbps; do \
	  echo ""; \
	  echo "── $$SPEED ────────────────────────────────────────────"; \
	  (cd $(ZEEK_DIR) && vagrant ssh zeek -c " \
	    python3 /vagrant/experiments/zeek-comparative/parse_results_zeek.py \
	      --notice $(ZEEK_LOGS)/$$SPEED/notice.log \
	      --conn   $(ZEEK_LOGS)/$$SPEED/conn.log \
	      --speed  $$SPEED \
	      --output $(ZEEK_LOGS)/zeek_metrics_$$SPEED.json") 2>/dev/null || \
	  echo "  ⚠️  Logs no disponibles para $$SPEED"; \
	done
	@echo ""
	@echo "✅ Métricas en /vagrant/logs/experiment/zeek/zeek_metrics_*.json"

experiment-zeek-run: experiment-zeek-replay-10 experiment-zeek-replay-50 experiment-zeek-replay-100
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ Experiment Zeek COMPLETADO — 3 runs (10/50/100)       ║"
	@echo "╠════════════════════════════════════════════════════════════╣"
	@echo "║  Phase 1: default policy scripts (out-of-the-box)        ║"
	@echo "║  Logs: logs/experiment/zeek/{10,50,100}mbps/             ║"
	@echo "║  notice.log → detección primaria (equivalente eve.json)  ║"
	@echo "║  conn.log   → análisis behavioral del ground truth IP    ║"
	@echo "║  Ground truth: 147.32.84.165 (646 flows maliciosos)      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@$(MAKE) experiment-zeek-results
# ── correlation-engine (DAY 167 — ADR-048 F2 scaffold) ───────────────────────
.PHONY: correlation-engine-build correlation-engine-clean correlation-engine-test

correlation-engine-build: vault-client-build
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building correlation-engine [ADR-048 F2 scaffold]     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/correlation-engine && \
		rm -rf build && mkdir -p build && cd build && \
		cmake -DCMAKE_BUILD_TYPE=Debug .. && \
		make -j4'
	@echo "✅ correlation-engine built"

correlation-engine-test: correlation-engine-build
	@echo "── correlation-engine: ctest (el de NTP, en vault-client-test) ──"
	@vagrant ssh -c "cd /vagrant/correlation-engine/build && \
		ctest --no-tests=error --output-on-failure"

correlation-engine-clean:
	@vagrant ssh -c "rm -rf /vagrant/correlation-engine/build"
	@echo "✅ correlation-engine cleaned"

# ════════════════════════════════════════════════════════════════════════════
# SMOKE Kuzu — ADR-057 Fase 0 · DEBT-KUZU-CONCURRENCY-SMOKE-001
# Escenario NDR real: grafo inicial + RIADA DE UPSERTS write-heavy, lecturas esporadicas.
# Mide UPSERTS/s y aisla dos palancas (fsync via batch; single-writer via writers) para
# decidir Kuzu-stock vs fork Vela. Ajusta numeros por variable; defaults razonables:
#   make correlation-engine-smoke
#   make correlation-engine-smoke SMOKE_RATIO=1000 SMOKE_INIT=500000 SMOKE_DUR=10
#   make correlation-engine-smoke-matrix     # run1/run2/run3 = baseline/batched/multi-writer
# Args binario: <dur_s> <writers> <batch> <writes_per_read> <init_nodes> <db_path>
# DB en /tmp (fs NATIVO del guest). NUNCA /vagrant (vboxsf rompe el mmap de Kuzu).
# ════════════════════════════════════════════════════════════════════════════
SMOKE_DUR     ?= 5
SMOKE_WRITERS ?= 1
SMOKE_BATCH   ?= 1000
SMOKE_RATIO   ?= 100
SMOKE_INIT    ?= 100000
SMOKE_DB      ?= /tmp/argus_kuzu_smoke.kuzu

correlation-engine-smoke: correlation-engine-build
	@echo "── SMOKE upsert Kuzu: dur=$(SMOKE_DUR)s writers=$(SMOKE_WRITERS) batch=$(SMOKE_BATCH) ratio=$(SMOKE_RATIO):1 init=$(SMOKE_INIT) ──"
	@vagrant ssh -c "cd /vagrant/correlation-engine/build && \
	   time ./kuzu_concurrency_smoke $(SMOKE_DUR) $(SMOKE_WRITERS) $(SMOKE_BATCH) $(SMOKE_RATIO) $(SMOKE_INIT) $(SMOKE_DB)"

correlation-engine-smoke-matrix: correlation-engine-build
	@echo "── MATRIZ smoke Kuzu (decision fsync / multi-writer) ──"
	@vagrant ssh -c "cd /vagrant/correlation-engine/build && \
	   echo '### run1: 1 writer, auto-commit (baseline fsync-por-upsert)' && \
	   time ./kuzu_concurrency_smoke $(SMOKE_DUR) 1 1              $(SMOKE_RATIO) $(SMOKE_INIT) $(SMOKE_DB) ; \
	   echo '### run2: 1 writer, batched (¿muere el fsync?)' && \
	   time ./kuzu_concurrency_smoke $(SMOKE_DUR) 1 $(SMOKE_BATCH) $(SMOKE_RATIO) $(SMOKE_INIT) $(SMOKE_DB) ; \
	   echo '### run3: 4 writers, batched (¿ayuda multi-writer? Kuzu=1 write-tx)' && \
	   time ./kuzu_concurrency_smoke $(SMOKE_DUR) 4 $(SMOKE_BATCH) $(SMOKE_RATIO) $(SMOKE_INIT) $(SMOKE_DB)"


# ── crosscheck-up — Reproduce el setup E2E community_id de DAY 171/172 ────────
# Levanta el entorno minimo para el cross-check de paridad: etcd -> provision ->
# sniffer(ARGUS_CID_CROSSCHECK=1) -> Zeek -> confirma Suricata. NO dispara replay
# (eso es `make crosscheck-run`). Resuelve DEBT-MAKEFILE-CID-CROSSCHECK-001.
# Ruta Zeek = spool (zeekctl deploy). Cambiar cuando DEBT-ZEEK-LOGPATH-001 cierre.
crosscheck-up: etcd-server-start test-provision-1
	@echo "── [1/4] Limpiando logs de los tres sensores ──"
	@vagrant ssh suricata -c "sudo truncate -s 0 /var/log/suricata/eve.json" || true
	@vagrant ssh zeek     -c "sudo truncate -s 0 /opt/zeek/spool/zeek/conn.log 2>/dev/null" || true
	@vagrant ssh defender -c "sudo truncate -s 0 /vagrant/logs/lab/cid-xcheck-argus.tsv" || true
	@echo "── [2/4] Arrancando sniffer aRGus con ARGUS_CID_CROSSCHECK=1 ──"
	@vagrant ssh defender -c "tmux kill-session -t sniffer 2>/dev/null || true"
	@vagrant ssh defender -c "tmux new-session -d -s sniffer \
	  'cd $(SNIFFER_BUILD_DIR) && \
	   sudo env LD_LIBRARY_PATH=/usr/local/lib ARGUS_CID_CROSSCHECK=1 \
	   ./sniffer -c $(SNIFFER_CFG) \
	   >> /vagrant/logs/lab/sniffer.log 2>&1'"
	@sleep 4
	@vagrant ssh defender -c "tmux has-session -t sniffer 2>/dev/null && echo '   OK sniffer VIVO' || (echo '   XX sniffer MUERTO — revisar /vagrant/logs/lab/sniffer.log' && exit 1)"
	@echo "── [3/4] Arrancando Zeek (eth1) ──"
	@vagrant ssh zeek -c "sudo /opt/zeek/bin/zeekctl deploy 2>&1 | tail -5"
	@vagrant ssh zeek -c "sudo /opt/zeek/bin/zeekctl status | grep -q running && echo '   OK zeek running' || (echo '   XX zeek no arranco' && exit 1)"
	@echo "── [4/4] Confirmando Suricata ──"
	@vagrant ssh suricata -c "sudo systemctl is-active suricata | grep -q active && echo '   OK suricata active' || (echo '   XX suricata parada' && exit 1)"
	@echo "OK Entorno cross-check LISTO. Ahora: make crosscheck-run"

# ── crosscheck-run — Dispara el replay y corre el verificador ─────────────────
crosscheck-run: test-replay-neris
	@echo "── Drenaje (cierre TCP Zeek + flow.timeout Suricata) ──"
	@sleep 45
	@echo "── Verificador de paridad ──"
	@python3 tools/community_id_crosscheck.py --zeek-conn /opt/zeek/spool/zeek/conn.log; \
	 rc=$$?; \
	 if [ $$rc -eq 2 ]; then echo "   [i] exit 2 = hay anomalias (esperado por cobertura asimetrica aRGus). Revisa anomalies.tsv si crece inesperadamente."; \
	 elif [ $$rc -ne 0 ]; then echo "   XX verificador fallo (rc=$$rc)"; exit $$rc; fi
# ── Security audit (DAY 180): cppcheck + semgrep taint. Ver contrib/audit/ ──
-include contrib/audit/audit.mk

# ─── correlation-v1 ──────────────────────────────────────────────────────────
# libcorrelation_v1 — capa de serialización bronce (contrato correlation_v1).
# Compartida por ml-detector + (futuro) adapters Suricata/Zeek/Wazuh/Andrés.
# Patrón IDÉNTICO a seed-client: build standalone (Release) → install /usr/local.
# Sin -Werror (las libs no reciben $(CMAKE_FLAGS); solo Release).
# OJO: el Makefile usa TABS, no espacios — al pegar, reconvierte la indentación.
.PHONY: correlation-v1-build correlation-v1-test correlation-v1-clean correlation-v1-rebuild

correlation-v1-build:
	@echo "╔══════════════════════════════════════════════╗"
	@echo "║  Building correlation-v1...                  ║"
	@echo "╚══════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/libs/correlation-v1 && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@vagrant ssh -c 'cd /vagrant/libs/correlation-v1/build && sudo make install && sudo ldconfig'
	@echo "✅ correlation-v1 instalado"

correlation-v1-test:
	@echo "─── correlation-v1 tests ────────────────────"
	@vagrant ssh -c 'cd /vagrant/libs/correlation-v1/build && ctest --no-tests=error --output-on-failure'

correlation-v1-clean:
	@vagrant ssh -c 'rm -rf /vagrant/libs/correlation-v1/build'
	@vagrant ssh -c 'sudo rm -f /usr/local/lib/libcorrelation_v1.so*'
	@vagrant ssh -c 'sudo rm -rf /usr/local/include/correlation_v1'
	@echo "✅ correlation-v1 limpiado"

correlation-v1-rebuild: correlation-v1-clean correlation-v1-build correlation-v1-test


# ════════════════════════════════════════════════════════════════════════════
# TRES INSERCIONES en targets existentes (editar in situ, NO duplicar):
# ════════════════════════════════════════════════════════════════════════════
#
# (1) Prereq de ml-detector — garantiza lib instalada ANTES de compilar ml-detector
#     (find_library da FATAL_ERROR si no está). Punto de inserción declarativo,
#     mejor que tocar pipeline-build: vale para all/pipeline-build/detector/etc.
#
#   ANTES:
#     ml-detector: proto etcd-client-build plugin-loader-build
#   DESPUÉS:
#     ml-detector: proto etcd-client-build plugin-loader-build correlation-v1-build
#
# (2) test-libs — colgar el test de la lib (mirror de seed-client-test).
#     Añadir tras la línea "@$(MAKE) seed-client-test":
#
#     @echo "Testing correlation-v1..."
#     @$(MAKE) correlation-v1-test
#
# (3) clean-libs — añadir tras "@$(MAKE) seed-client-clean":
#
#     @$(MAKE) correlation-v1-clean
#
# Con (1)+(2): EMECAS completo (destroy→up→bootstrap→test-all) cubre build Y test
# de la lib sin tocar nada más. bootstrap→pipeline-build→ml-detector arrastra (1);
# test-all→test-libs arrastra (2).

# [H-2 DAY188 test-firewall targets]
.PHONY: test-firewall test-firewall-e2e
# No-root: tests puros del firewall (validacion/parsing). Entra en make test-all.
# Los tests que tocan ipset real hacen GTEST_SKIP sin root -> 'Skipped', no 'Failed'.
# [ARGUS-GATE-PERF-D321] sin root: fuera e2e, root y perf, como test-components (medido DAY321: con -LE "e2e" los dos
# IPSetWrapperPerfTest salían Skipped por falta de root). Los perf corren en test-firewall-perf, con root y su puerta.
test-firewall:
	@echo "🧪 firewall tests (perfil=$(PROFILE), sin root; e2e/root en test-firewall-e2e, perf en test-firewall-perf)"
	@vagrant ssh -c 'cd $(FIREWALL_BUILD_DIR) && \
		LD_LIBRARY_PATH=/usr/local/lib \
		ctest --no-tests=error -LE "e2e|root|perf" --output-on-failure'

# e2e/root: integracion contra ipset real (canario de inyeccion H-2). Solo VM, con sudo.
test-firewall-e2e:
	@echo "🧪 firewall e2e (perfil=$(PROFILE), CON root): falla si algun test se salta  [ARGUS-GATE-PERF-D303]"
	@vagrant ssh -c 'bash /vagrant/firewall-acl-agent/tests/ctest_label_gate.sh $(FIREWALL_BUILD_DIR) e2e'

.PHONY: test-firewall-perf
test-firewall-perf:
	@echo "📏 firewall perf (perfil=$(PROFILE), CON root): mide y valida la medida; no falla por tiempo  [ARGUS-GATE-PERF-D303]"
	@vagrant ssh -c 'bash /vagrant/firewall-acl-agent/tests/ctest_label_gate.sh $(FIREWALL_BUILD_DIR) perf'
# ══════════════════════════════════════════════════════════════════════════
# EMECAS+++ — Gate E2E rio-abajo (DAY 204, ADR-058 §1)
# Hoy: alias de emecas++. El test de circuito completo bronce->Kuzu
# (test_bronze_to_kuzu_circuit, correlation-engine) ya vive en
# correlation-engine-test -> test-components -> test-all, heredado por
# emecas/emecas++ sin cambios. Cuando exista Eslabon 1 (Flujo A/B, Landing
# Zone), este target gana sus propios Actos rio-abajo sin tocar emecas/emecas++.
# ══════════════════════════════════════════════════════════════════════════
# [MITRE-VENTANA-D323] tests de scripts/mitre_ventana.py y scripts/mitre_zeek_cosecha.sh con datos fabricados a partir
# de lo medido DAY323 (rotación de Zeek de las 10:00, eve.json de dos corridas, archivado de zeekctl en segundo plano,
# .gz cortado). Se lanza en la VM zeek (GNU date); no toca Zeek. mitre-check lo pasa antes de la corrida.
.PHONY: test-mitre-ventana
test-mitre-ventana:
	@vagrant ssh zeek -c "bash /vagrant/scripts/test_mitre_ventana.sh"

# [EMECAS-TODO-D317] Acto IV (río abajo, ADR-058): los tres adapters recompilados desde cero y probados (no se usan
# binarios de VMs que ya no existen), pipeline arrancado y MITRE -> grafo con veredicto (scripts/mitre_veredicto.sh).
.PHONY: mitre-check
mitre-check:
	@echo "[MITRE-CHECK] $$(date '+%T') tests de la ventana y de la cosecha de Zeek (log: /tmp/argus_mitre_check_tests.txt)"
	@$(MAKE) --no-print-directory test-mitre-ventana > /tmp/argus_mitre_check_tests.txt 2>&1 || { tail -n 20 /tmp/argus_mitre_check_tests.txt; echo "[MITRE-VEREDICTO] FALLA: test-mitre-ventana"; exit 1; }
	@# [LAB-NTP-SENSORES-D323] un solo reloj: el grafo del día junta los tres sensores por ventana de tiempo; si una VM
	@# de la corrida no va con el defender (< LAB_CLOCK_MAX_OFFSET_S), es un fallo operacional y mitre-check FALLA
	@echo "[MITRE-CHECK] $$(date '+%T') 0/3 relojes del lab: defender y client suricata zeek (log: /tmp/argus_mitre_check_reloj.txt)"
	@$(MAKE) --no-print-directory lab-clock-step LAB_CLOCK_VMS="client suricata zeek" > /tmp/argus_mitre_check_reloj.txt 2>&1 || { tail -n 20 /tmp/argus_mitre_check_reloj.txt; echo "[MITRE-VEREDICTO] FALLA: relojes del lab"; exit 1; }
	@echo "[MITRE-CHECK] $$(date '+%T') 1/3 parando el pipeline (log: /tmp/argus_mitre_check_stop.txt)"
	@# [EMECAS-TODO-D317] pipeline-start no admite un pipeline ya arrancado (duplicate session, medido DAY317): se para
	@# antes, como en los E2E del lab, y el Acto IV parte siempre de un pipeline limpio
	@$(MAKE) --no-print-directory pipeline-stop > /tmp/argus_mitre_check_stop.txt 2>&1 || { tail -n 20 /tmp/argus_mitre_check_stop.txt; echo "[MITRE-VEREDICTO] FALLA: pipeline-stop"; exit 1; }
	@echo "[MITRE-CHECK] $$(date '+%T') 2/3 arrancando el pipeline (log: /tmp/argus_mitre_check_start.txt)"
	@$(MAKE) --no-print-directory pipeline-start > /tmp/argus_mitre_check_start.txt 2>&1 || { tail -n 20 /tmp/argus_mitre_check_start.txt; echo "[MITRE-VEREDICTO] FALLA: pipeline-start"; exit 1; }
	@if grep -E '^[[:space:]]*❌.*STOPPED' /tmp/argus_mitre_check_start.txt; then echo "[MITRE-VEREDICTO] FALLA: componente STOPPED"; exit 1; fi
	@echo "[MITRE-CHECK] $$(date '+%T') 3/3 mitre_start.sh y veredicto (la salida sale aquí y en logs/lab/mitre-veredicto-*.txt)"
	@bash scripts/mitre_veredicto.sh

emecas+++: emecas++
	@echo ""
	@echo "══ Acto IV — río abajo: adapters desde cero y MITRE -> grafo con veredicto ══"
	@$(EMECAS_PASO) suricata-adapter-test -- $(MAKE) suricata-adapter-test
	@$(EMECAS_PASO) zeek-adapter-test -- $(MAKE) zeek-adapter-test
	@$(EMECAS_PASO) wazuh-adapter-test -- $(MAKE) wazuh-adapter-test
	@$(EMECAS_PASO) emecas-config-resumen -- $(MAKE) emecas-config-resumen
	@$(EMECAS_PASO) mitre-check -- $(MAKE) mitre-check
	@$(EMECAS_PY) fin $(EMECAS_META_O) emecas+++
	@echo ""
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  ✅ EMECAS+++ PASSED — Acto IV: aRGus, Suricata y Zeek     ║"
	@echo "║  hasta el grafo, invariante 0, flujos corroborados > 0     ║"
	@echo "╚════════════════════════════════════════════════════════════╝"

.PHONY:eslabon1-smoke-build eslabon1-smoke-test

eslabon1-smoke-build:
	@vagrant ssh defender -c "cd /vagrant && export PKG_CONFIG_PATH=/usr/lib/x86_64-linux-gnu/pkgconfig:\$$PKG_CONFIG_PATH && g++ -std=c++20 -O2 -Werror -Wall -Wextra \
	  -o docs/design/eslabon-1-flujo-a-avro-parquet/smoke/eslabon1_smoke \
	  docs/design/eslabon-1-flujo-a-avro-parquet/smoke/eslabon1_smoke.cpp \
	  \$$(pkg-config --cflags --libs avro-c arrow parquet)"

eslabon1-smoke-test: eslabon1-smoke-build
	@vagrant ssh defender -c "cd /vagrant && docs/design/eslabon-1-flujo-a-avro-parquet/smoke/eslabon1_smoke"

# ════════════════════════════════════════════════════════════════════════════
# suricata-adapter — eve.json -> bronce correlation_v1 (DAY 226)
# Vive en la VM `suricata`, junto a su fuente de datos. OJO: el resto de targets
# usan `vagrant ssh -c` a secas, que va a la VM primaria (defender). Este NO.
# El build dir lleva sufijo porque /vagrant es carpeta COMPARTIDA entre VMs:
# un `build/` pelado lo pisarían defender y suricata entre sí.
# ════════════════════════════════════════════════════════════════════════════
.PHONY: suricata-adapter-build suricata-adapter-test suricata-adapter-clean

SURICATA_ADAPTER_BUILD_DIR := /vagrant/suricata-adapter/build-suricata

suricata-adapter-build:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building suricata-adapter [VM: suricata]              ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh suricata -c 'cd /vagrant/suricata-adapter && \
		export PKG_CONFIG_PATH=/usr/lib/x86_64-linux-gnu/pkgconfig:$$PKG_CONFIG_PATH && \
		rm -rf build-suricata && mkdir -p build-suricata && cd build-suricata && \
		cmake -DCMAKE_BUILD_TYPE=Debug .. && \
		make -j4'
	@echo "✅ suricata-adapter built"

suricata-adapter-test: suricata-adapter-build
	@echo "── suricata-adapter: test_to_row ──"
	@vagrant ssh suricata -c "cd $(SURICATA_ADAPTER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"

suricata-adapter-clean:
	@vagrant ssh suricata -c "rm -rf $(SURICATA_ADAPTER_BUILD_DIR)"
	@echo "✅ suricata-adapter cleaned"

.PHONY: mitre-start
mitre-start: ## MITRE -> grafo (requiere pipeline-start arriba y el etcd-server de la VM etcd). Clave por mTLS: DEBT-BRONZE-KEY-PROVISIONING-001.
	@bash scripts/mitre_start.sh

# zeek-adapter — conn.log -> bronce correlation_v1 (DAY 235)
# Vive en la VM `zeek`, junto a su fuente de datos. OJO: el resto de targets
# usan `vagrant ssh -c` a secas, que va a la VM primaria (defender). Este NO.
# El build dir lleva sufijo porque /vagrant es carpeta COMPARTIDA entre VMs:
# un `build/` pelado lo pisarían defender y zeek entre sí.
# ════════════════════════════════════════════════════════════════════════════
.PHONY: zeek-adapter-build zeek-adapter-test zeek-adapter-clean
ZEEK_ADAPTER_BUILD_DIR := /vagrant/zeek-adapter/build-zeek
zeek-adapter-build:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building zeek-adapter [VM: zeek]                      ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh zeek -c 'cd /vagrant/zeek-adapter && \
		export PKG_CONFIG_PATH=/usr/lib/x86_64-linux-gnu/pkgconfig:$$PKG_CONFIG_PATH && \
		rm -rf build-zeek && mkdir -p build-zeek && cd build-zeek && \
		cmake -DCMAKE_BUILD_TYPE=Debug .. && \
		make -j4'
	@echo "✅ zeek-adapter built"
zeek-adapter-test: zeek-adapter-build
	@echo "── zeek-adapter: test_to_row ──"
	@vagrant ssh zeek -c "cd $(ZEEK_ADAPTER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"
zeek-adapter-clean:
	@vagrant ssh zeek -c "rm -rf $(ZEEK_ADAPTER_BUILD_DIR)"
	@echo "✅ zeek-adapter cleaned"

# ─── host-domain-v1 ───────────────────────────────────────────────────────────
# libhost_domain_v1 — capa de serialización bronce del dominio HOST (contrato
# host_domain_v1, Wazuh). Definición PRIMARIA (sin oráculo): golden contra referencia
# Python. Patrón IDÉNTICO a correlation-v1: build standalone (Release) → install
# /usr/local. Se compila en la VM `defender` (todo el toolchain), como correlation-v1.
# Deps (crypto/sodium/nlohmann) ya en el Vagrantfile de defender — cero provisioning nuevo.
# OJO: el Makefile usa TABS, no espacios — al pegar, reconvierte la indentación.
.PHONY: host-domain-v1-build host-domain-v1-test host-domain-v1-clean host-domain-v1-rebuild

host-domain-v1-build:
	@echo "╔══════════════════════════════════════════════╗"
	@echo "║  Building host-domain-v1...                  ║"
	@echo "╚══════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/libs/host-domain-v1 && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@vagrant ssh -c 'cd /vagrant/libs/host-domain-v1/build && sudo make install && sudo ldconfig'
	@echo "✅ host-domain-v1 instalado"

# SELF-BUILDING (`: host-domain-v1-build`): difiere de correlation-v1-test porque host
# aún NO tiene consumidor que lo arrastre en pipeline-build. El wazuh-adapter (Pieza 1)
# será ese consumidor (análogo ml-detector↔correlation-v1); entonces esta línea puede
# volver al patrón sin prereq. Mientras, así EMECAS (test-all→test-libs) lo cubre solo.
host-domain-v1-test: host-domain-v1-build
	@echo "─── host-domain-v1 tests ────────────────────"
	@vagrant ssh -c 'cd /vagrant/libs/host-domain-v1/build && ctest --no-tests=error --output-on-failure'

host-domain-v1-clean:
	@vagrant ssh -c 'rm -rf /vagrant/libs/host-domain-v1/build'
	@vagrant ssh -c 'sudo rm -f /usr/local/lib/libhost_domain_v1.so*'
	@vagrant ssh -c 'sudo rm -rf /usr/local/include/host_domain_v1'
	@echo "✅ host-domain-v1 limpiado"

host-domain-v1-rebuild: host-domain-v1-clean host-domain-v1-build host-domain-v1-test

.PHONY: wazuh-adapter-build wazuh-adapter-test wazuh-adapter-clean wazuh-adapter-rebuild
# =========================== wazuh-adapter (Pieza 1) ===========================
# Adapter host_domain_v1 para Wazuh. Build SUELTO en la VM `wazuh` (build dir con
# sufijo; /vagrant es compartida). Prereq host-domain-v1-build = el consumidor real.
wazuh-adapter-build: host-domain-v1-build
	vagrant ssh wazuh -c 'cd /vagrant/wazuh-adapter && rm -rf build-wazuh && mkdir -p build-wazuh && cd build-wazuh && cmake -DCMAKE_BUILD_TYPE=Debug .. && make -j4'

wazuh-adapter-test: wazuh-adapter-build
	vagrant ssh wazuh -c 'cd /vagrant/wazuh-adapter/build-wazuh && ctest --no-tests=error --output-on-failure'

wazuh-adapter-clean:
	vagrant ssh wazuh -c 'rm -rf /vagrant/wazuh-adapter/build-wazuh'

wazuh-adapter-rebuild: wazuh-adapter-clean wazuh-adapter-build

# ─── host-engine (isla: converter + loader + test_host_row) ────────────────────
# Self-building (`: host-engine-build`) como host-domain-v1-test (3127): nada en
# pipeline-build arrastra host-engine (project CMake propio). Corre en defender
# (VM primaria) -> vagrant ssh -c SIN sufijo de VM; build/ plano vale porque solo
# defender compila aqui (a diferencia de zeek-adapter, que comparte /vagrant).
# DEBT-HOST-DOMAIN-EMECAS-INTEGRATION-001 (mitad build+unit).
.PHONY: host-engine-build host-engine-test host-engine-clean host-engine-rebuild dataset-export dataset-export-b
.PHONY: dataset-export-c dataset-export-all ctu-start fetch-neris bias-report fetch-neris-labels neris-pcap-5tuples
.PHONY: bias-denominator-true autopsy-67 ddos-gate-start

host-engine-build:
	@echo "╔════════════════════════════════════════════════════════════╗"
	@echo "║  🔨 Building host-engine [VM: defender]                   ║"
	@echo "╚════════════════════════════════════════════════════════════╝"
	@vagrant ssh -c 'cd /vagrant/host-engine && rm -rf build && mkdir -p build && cd build && cmake -DCMAKE_BUILD_TYPE=Release .. && make -j4'
	@echo "✅ host-engine built"
host-engine-test: host-engine-build
	@echo "── host-engine: ctest (test_host_row, test_kuzu_host_writer) ──"
	@vagrant ssh -c "cd /vagrant/host-engine/build && ctest --no-tests=error --output-on-failure"
host-engine-clean:
	@vagrant ssh -c "rm -rf /vagrant/host-engine/build"
	@echo "✅ host-engine cleaned"
host-engine-rebuild: host-engine-clean host-engine-build host-engine-test

STAMP ?= $(shell ls -t logs/lab/argus-*.parquet 2>/dev/null | head -1 | sed -E 's|.*argus-(.*)\.parquet|\1|')

dataset-export:
	python3 scripts/dataset_export.py $(STAMP)

dataset-export-b:
	python3 scripts/dataset_export.py --mode B $(STAMP)

dataset-export-c:
	python3 scripts/dataset_export.py --mode C $(STAMP)

dataset-export-all: dataset-export-c dataset-export dataset-export-b

ctu-start:  ## 2o traffic driver: replay Neris (CTU-13 sc.1) -> grafo cross-sensor (requiere pipeline-start + pcap)
	@bash scripts/ctu_start.sh

ddos-gate-start:  ## Mide la compuerta level1->level2 con un flood DDoS real (requiere pipeline-start VERBOSE=1)
	@bash scripts/ddos_gate_start.sh

fetch-neris:  ## descarga+verifica el pcap Neris (~56MB) a datasets/ctu13/ si falta
	@vagrant ssh client -c "bash /vagrant/scripts/fetch_neris.sh"

bias-report:  ## sesgo por-lente vs ground-truth CTU (join 5-tupla) -> logs/datasets/bias-report-$(STAMP).txt
	python3 scripts/join_bias_labels.py $(STAMP)

# ── DAY 252: reproducibilidad del denominador/autopsia para revisores ────────
NERIS_PCAP_HOST := datasets/ctu13/botnet-capture-20110810-neris.pcap
NERIS_RAW       := logs/datasets/neris-pcap-5tuples-raw.csv

$(NERIS_RAW):  ## raw tshark (proto/ips/puertos + frame.len) del pcap Neris; lo consumen denominador-true y autopsy
	@command -v tshark >/dev/null 2>&1 || { echo "[ERROR] tshark no esta en el PATH del host; instala wireshark/tshark"; exit 1; }
	@test -f $(NERIS_PCAP_HOST) || { echo "[ERROR] falta $(NERIS_PCAP_HOST); corre make fetch-neris"; exit 1; }
	@mkdir -p logs/datasets
	tshark -r $(NERIS_PCAP_HOST) \
	  -T fields -e ip.proto -e ip.src -e ip.dst \
	  -e tcp.srcport -e tcp.dstport -e udp.srcport -e udp.dstport -e frame.len \
	  -E separator=, -E occurrence=f \
	  > $(NERIS_RAW)
	@echo "[OK] $(NERIS_RAW) generado ($$(wc -l < $(NERIS_RAW)) lineas)"

neris-pcap-5tuples: $(NERIS_RAW)  ## genera el raw tshark del pcap Neris (idempotente: solo si falta el fichero)

bias-denominator-true: $(NERIS_RAW)  ## denominador VERDADERO pcap vs lens-observable -> logs/datasets/bias-denominator-true-$(STAMP).txt
	python3 scripts/bias_denominator_true.py $(STAMP)

autopsy-67: $(NERIS_RAW)  ## autopsia del hueco de 67 flujos: donde mueren en el pipeline (host puro sobre logs/lab/)
	python3 scripts/autopsy_67.py $(STAMP)

fetch-neris-labels:  ## descarga+verifica el binetflow del Neris (~386MB) a datasets/ctu13/ si falta
	@vagrant ssh client -c "bash /vagrant/scripts/fetch_neris_labels.sh"
# ============================================================================
# DAY 254 — Cara pública: reproducibilidad del paper + driver de ataque custom
# reproduce-paper COMPONE 7 targets ya existentes (cero reimplementación).
#   Asume el entorno ARRIBA (make up && make bootstrap). Secuencia estricta
#   via $(MAKE): el orden importa (ctu-start genera el oro cuyo STAMP
#   autodetectan los targets posteriores); robusta ante make -j.
# ============================================================================
.PHONY: reproduce-paper mitre-dataset custom-start reproduce-paper-deps

reproduce-paper: reproduce-paper-deps ## regenera los numeros del paper (dentro de varianza de replay); asume pipeline arriba
	@echo "reproduce-paper — regenera los numeros del paper v25 (dentro de la varianza de replay)"
	@$(MAKE) fetch-neris
	@$(MAKE) fetch-neris-labels
	@$(MAKE) ctu-start
	@$(MAKE) dataset-export
	@$(MAKE) bias-report
	@$(MAKE) bias-denominator-true
	@$(MAKE) autopsy-67
	@echo "reproduce-paper OK (STAMP=$(STAMP)). Cifras exactas ancladas en paper-artifacts/."

mitre-dataset:  ## mitre-start (nmap) + export modo A + ruta del CSV generado
	@$(MAKE) mitre-start
	@$(MAKE) dataset-export
	@echo "dataset MITRE: logs/datasets/dataset-modeA-$(STAMP).csv"

custom-start:  ## corre un driver custom: make custom-start DRIVER=scripts/tu_driver.sh
	@test -n "$(DRIVER)" || { echo "uso: make custom-start DRIVER=scripts/tu_driver.sh"; exit 1; }
	@test -f "$(DRIVER)" || { echo "no existe el driver: $(DRIVER)"; exit 1; }
	@echo "custom-start DRIVER=$(DRIVER)"
	@bash $(DRIVER)

reproduce-paper-deps:
	@$(MAKE) correlation-engine-build
	@$(MAKE) suricata-adapter-build
	@$(MAKE) zeek-adapter-build

.PHONY: validate-driver

validate-driver:  ## verifica que la ultima corrida de un driver produjo artefactos validos (oros $STAMP + Kuzu)
	@echo "validate-driver — STAMP=$(STAMP)"
	@test -n "$(STAMP)" || { echo "X sin STAMP (falta logs/lab/argus-*.parquet). ¿corriste un driver?"; exit 1; }
	@vagrant ssh defender -c "test -f /vagrant/logs/lab/argus-$(STAMP).parquet"    || { echo "X falta oro argus-$(STAMP).parquet"; exit 1; }
	@vagrant ssh defender -c "test -f /vagrant/logs/lab/suricata-$(STAMP).parquet" || { echo "X falta oro suricata-$(STAMP).parquet"; exit 1; }
	@vagrant ssh defender -c "test -f /vagrant/logs/lab/zeek-$(STAMP).parquet"     || { echo "X falta oro zeek-$(STAMP).parquet"; exit 1; }
	@vagrant ssh defender -c "test -e /vagrant/logs/day234-kuzu/mitre-$(STAMP).kuzu" || { echo "X falta la BD Kuzu mitre-$(STAMP).kuzu"; exit 1; }
	@echo "-- censo de sensores (deben aparecer >=2) --"
	@vagrant ssh defender -c "cd /vagrant/correlation-engine/build && ./kuzu_query /vagrant/logs/day234-kuzu/mitre-$(STAMP).kuzu \"MATCH (e:TelemetryEvent) RETURN e.source_sensor, count(*)\""
	@echo "OK validate-driver: artefactos del contrato presentes (STAMP=$(STAMP))"


