#!/usr/bin/env bash
# [CPPCHECK-TODO-REPO-D349] test de make audit-static: el cableado de contrib/audit/audit.mk y, con ficheros
# fabricados, que cada configuracion de cppcheck hace falta (sin ella sale el error) y basta (con ella no sale).
# Necesita cppcheck (en el defender: make test-audit-static). Uso: bash contrib/audit/test_audit_static.sh
set -u
raiz=$(cd "$(dirname "$0")/../.." && pwd)
amk=$raiz/contrib/audit/audit.mk
cfg=$raiz/contrib/audit/argus.cfg
command -v cppcheck >/dev/null 2>&1 || { echo "FALLA: no hay cppcheck"; exit 1; }
T=$(mktemp -d) || exit 2
trap 'rm -rf "$T"' EXIT
total=0; bien=0
acepta() { local d=$1; shift; total=$((total + 1)); if "$@"; then bien=$((bien + 1)); echo "PASA  $d"; else echo "FALLA $d"; fi; }
B=(--enable=warning,performance,portability --inline-suppr --suppress=missingInclude --suppress=unmatchedSuppression
   --std=c++20 --quiet --template='{id}')
ids() { cppcheck "${B[@]}" "$@" 2>&1; }

# con la forma de los ficheros reales (medido DAY349): la macro con una llamada detras en la misma sentencia
# (test_ddos_kernel_agg.cpp) y TEST_F dentro de un namespace (los tres tests de ipset del firewall)
cat > "$T/bpf.cpp" <<'X'
struct bpf_object; struct bpf_program;
void bpf_program__set_type(bpf_program*, int);
bpf_program* bpf_object__next_program(const bpf_object*, bpf_program*);
static void f(bpf_object* o) {
    bpf_program* p;
    bpf_object__for_each_program(p, o) bpf_program__set_type(p, 6);
}
X
cat > "$T/gtest.cpp" <<'X'
namespace {
struct W { bool f(const char*); };
class Fixture : public ::testing::Test {
protected:
    W w_;
};
TEST_F(Fixture, Acepta) {
    EXPECT_TRUE(w_.f("1.2.3.4"));
}
}  // namespace
X

# el cableado de audit.mk (fuera de comentarios)
sin_com() { grep -v '^[[:space:]]*#' "$amk"; }
sobre_copia() { sin_com | grep -q -F 'tar -xf - -C $(CPPCHECK_COPIA)'; }
sin_audit_dirs() { ! sin_com | grep -q 'AUDIT_DIRS'; }
usa_flags() { sin_com | grep -q -F 'cppcheck $(CPPCHECK_FLAGS)'; }
flag() { sin_com | sed -n '/^CPPCHECK_FLAGS/,/-j 2$/p' | grep -q -F -- "$1"; }
# la configuracion, que hace falta y que basta
cfg_carga() { cppcheck --library="$cfg" --quiet "$T/bpf.cpp" >/dev/null 2>&1; }
bpf_sin_cfg_falla() { ids "$T/bpf.cpp" | grep -q -x unknownMacro; }
bpf_con_cfg_limpio() { cfg_carga && ! ids --library="$cfg" "$T/bpf.cpp" | grep -q -x unknownMacro; }
gtest_sin_lib_falla() { ids "$T/gtest.cpp" | grep -q -x syntaxError; }
gtest_con_lib_limpio() { ! ids --library=googletest "$T/gtest.cpp" | grep -q -x syntaxError; }
plugin_limpio() { ! ids "$raiz/plugins/test-message/plugin_test_message.cpp" | grep -q '^arrayIndexOutOfBounds'; }
fuera_muertos() { [ ! -e "$raiz/etcd-client/src/etcd_client_simple.cpp" ] &&
                  [ ! -e "$raiz/ml-detector/tests/integration/test_ransomware_detector_integration.cpp" ]; }

acepta "audit-static analiza una copia de los ficheros trackeados" sobre_copia
acepta "audit.mk ya no tiene AUDIT_DIRS" sin_audit_dirs
acepta "audit-static usa CPPCHECK_FLAGS" usa_flags
acepta "CPPCHECK_FLAGS: --library=googletest" flag --library=googletest
acepta "CPPCHECK_FLAGS: --library=contrib/audit/argus.cfg" flag --library=contrib/audit/argus.cfg
acepta "CPPCHECK_FLAGS: fuera protobuf/ (generado)" flag '-i protobuf '
acepta "CPPCHECK_FLAGS: fuera sniffer/src/kernel (eBPF)" flag '-i sniffer/src/kernel'
acepta "argus.cfg carga en cppcheck $(cppcheck --version | awk '{print $2}')" cfg_carga
acepta "sin argus.cfg, la macro de libbpf da unknownMacro" bpf_sin_cfg_falla
acepta "con argus.cfg, no" bpf_con_cfg_limpio
acepta "sin googletest, TEST_F da syntaxError" gtest_sin_lib_falla
acepta "con googletest, no" gtest_con_lib_limpio
acepta "plugin_test_message.cpp sin arrayIndexOutOfBounds" plugin_limpio
acepta "fuera los dos ficheros muertos" fuera_muertos

echo "test_audit_static: $bien/$total casos"
[ "$bien" -eq "$total" ]
