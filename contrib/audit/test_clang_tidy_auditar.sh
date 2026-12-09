#!/usr/bin/env bash
# contrib/audit/test_clang_tidy_auditar.sh — [CLANG-TIDY-D350] tests de make audit-clang-tidy (Mac, sin VMs ni red): las
# funciones ct_* de clang_tidy_auditar.sh con datos fabricados, la configuración del repo (.clang-tidy único en la raíz,
# la lista de componentes, CMAKE_EXPORT_COMPILE_COMMANDS en cada uno) y el cableado en contrib/audit/audit.mk. Cada caso
# de rechazo se repite contra funciones que lo aceptan todo y tiene que fallar ahí.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0"); raiz=$aqui/../..
. "$aqui/clang_tidy_auditar.sh"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

P=/tmp/copia
D_NUESTRO="$P/sniffer/src/a.cpp:1:2: warning: algo [bugprone-string-constructor]"
D_AN="$P/sniffer/src/a.cpp:3:4: error: Dereference of null pointer [clang-analyzer-core.NullDereference,-warnings-as-errors]"
comps() { printf '%s\n' "$1" > "$tmp/c"; ct_componentes "$tmp/c"; }
comps_es() { [ "$(comps "$1")" = "$2" ]; }
filtra_es() { [ "$(printf '%s\n' "$1" | ct_filtrar "$P")" = "$2" ]; }
veredicto() { printf '%s\n' "$1" | ct_veredicto; }
sin_diag() { printf '/c/a.cpp:1:1: error: x [clang-analyzer-a]\n' > "$tmp/con"; printf 'Stack dump:\n' > "$tmp/sin"; printf '%s\n' "$1" | ct_sin_diagnostico; }
raiz_unica() { [ "$(git -C "$raiz" ls-files '*.clang-tidy' '.clang-tidy' | tr '\n' ' ')" = ".clang-tidy " ]; }
raiz_falla_analyzer() { grep -q "^WarningsAsErrors: 'clang-analyzer-\*'$" "$raiz/.clang-tidy"; }
raiz_sin_ruido() { local c; for c in narrowing-conversions branch-clone reserved-identifier easily-swappable-parameters; do grep -q -- "-bugprone-$c" "$raiz/.clang-tidy" || return 1; done; }
lista_repo() { [ "$(ct_componentes "$raiz/contrib/audit/clang-tidy-componentes" | wc -l | tr -d ' ')" = 12 ]; }
exportan() {
  local p c d
  for p in $(ct_componentes "$raiz/contrib/audit/clang-tidy-componentes"); do
    c=${p%%:*}; d=$c; [ "$c" = tools/build-argus-network-isolate ] && d=tools/argus-network-isolate
    grep -q '^set(CMAKE_EXPORT_COMPILE_COMMANDS ON)$' "$raiz/$d/CMakeLists.txt" || return 1
  done
}
mk_target() { grep -A2 '^audit-clang-tidy:' "$raiz/contrib/audit/audit.mk" | grep -q 'bash /vagrant/contrib/audit/clang_tidy_auditar.sh'; }
mk_phony() { grep '^\.PHONY:' "$raiz/contrib/audit/audit.mk" | grep -q -E '( |^)audit-clang-tidy( |$)'; }
mk_audit() { grep '^audit:' "$raiz/contrib/audit/audit.mk" | grep -q -E '( |^)audit-clang-tidy( |$)'; }
pcap_final() { grep -q '^class PcapBackend final : public CaptureBackend {$' "$raiz/sniffer/include/pcap_backend.hpp"; }

los_casos() {
  acepta "componentes: lista válida, en orden" comps_es $'a:build\nlibs/b:build-production\nt/x:.' $'a:build\nlibs/b:build-production\nt/x:.'
  acepta "componentes: comentarios y vacías no cuentan" comps_es $'# c\n\na:build' 'a:build'
  rechaza "componentes: vacío" comps ""
  rechaza "componentes: sin build" comps "a"
  rechaza "componentes: ruta absoluta" comps "/vagrant/a:build"
  rechaza "componentes: .. en la ruta" comps "a/../b:build"
  rechaza "componentes: .. como build" comps "a:.."
  rechaza "componentes: repetido" comps $'a:build\na:build'
  rechaza "componentes: dos en una línea" comps "a:build b:build"
  acepta "filtrar: el nuestro, relativo a la copia" filtra_es "$D_NUESTRO" "sniffer/src/a.cpp:1:2: warning: algo [bugprone-string-constructor]"
  acepta "filtrar: fuera lo de un build" filtra_es "$P/ml-detector/build-production/proto/network_security.pb.h:1:1: warning: x [bugprone-a]" ""
  acepta "filtrar: fuera lo de common/build" filtra_es "$P/common/build/x.h:1:1: warning: x [bugprone-a]" ""
  acepta "filtrar: fuera protobuf/" filtra_es "$P/protobuf/network_security.pb.h:1:1: warning: x [bugprone-a]" ""
  acepta "filtrar: build_flows.cpp no es un build" filtra_es "$P/sniffer/src/build_flows.cpp:1:1: warning: x [bugprone-a]" "sniffer/src/build_flows.cpp:1:1: warning: x [bugprone-a]"
  acepta "filtrar: x/../ fuera y sin repetir" filtra_es "$P/firewall-acl-agent/../libs/p/m.hpp:2:3: warning: x [bugprone-a]"$'\n'"$P/libs/p/m.hpp:2:3: warning: x [bugprone-a]" "libs/p/m.hpp:2:3: warning: x [bugprone-a]"
  acepta "filtrar: fuera lo que no es de la copia" filtra_es "/usr/include/x.h:1:1: warning: x [bugprone-a]" ""
  acepta "filtrar: fuera lo que no es un diagnóstico" filtra_es $'Stack dump:\n12 warnings generated.' ""
  acepta "veredicto: sin diagnósticos" veredicto ""
  acepta "veredicto: bugprone no hace fallar" veredicto "sniffer/src/a.cpp:1:2: warning: algo [bugprone-string-constructor]"
  rechaza "veredicto: el analyzer, como error" veredicto "sniffer/src/a.cpp:3:4: error: x [clang-analyzer-core.NullDereference,-warnings-as-errors]"
  rechaza "veredicto: el analyzer, como aviso" veredicto "sniffer/src/a.cpp:3:4: warning: x [clang-analyzer-deadcode.DeadStores]"
  acepta "sin diagnóstico: todas con rc 0" sin_diag $'0 /no\n0 /no2'
  acepta "sin diagnóstico: rc 1 con su error" sin_diag "1 $tmp/con"
  rechaza "sin diagnóstico: rc 134 sin error (cuelgue)" sin_diag "134 $tmp/sin"
  rechaza "sin diagnóstico: rc 1 sin salida" sin_diag "1 $tmp/no-existe"
  acepta "repo: un único .clang-tidy, el de la raíz" raiz_unica
  acepta "repo: el analyzer hace fallar (WarningsAsErrors)" raiz_falla_analyzer
  acepta "repo: fuera los cuatro bugprone ruidosos medidos DAY350" raiz_sin_ruido
  acepta "repo: 12 componentes en clang-tidy-componentes" lista_repo
  acepta "repo: CMAKE_EXPORT_COMPILE_COMMANDS en el CMakeLists.txt de cada componente" exportan
  acepta "repo: PcapBackend final (VirtualCall en el destructor)" pcap_final
  acepta "audit.mk: audit-clang-tidy llama a clang_tidy_auditar.sh" mk_target
  acepta "audit.mk: audit-clang-tidy en .PHONY" mk_phony
  acepta "audit.mk: make audit incluye audit-clang-tidy" mk_audit
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos
ct_componentes() { return 0; }; ct_veredicto() { cat >/dev/null; return 0; }; ct_sin_diagnostico() { cat >/dev/null; return 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-clang-tidy-auditar" || { echo "❌ test-clang-tidy-auditar: $total fallos"; exit 1; }
