#!/usr/bin/env python3
# fix_d340_semgrep_venv.py — DAY340, lente pip D (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001), rama fix/d340-semgrep-venv.
# Crea provisioning/semgrep/requirements.txt (67 wheels con sha256), scripts/terceros/semgrep_instalar.sh y
# scripts/terceros/test_semgrep_instalar.sh; en contrib/audit/audit.mk, el venv SEMGREP_VENV, el target audit-semgrep y
# el semgrep del venv en audit-tools y audit-taint; en el Makefile, test-semgrep-instalar y su paso del EMECAS; en el
# Vagrantfile, quita el pip3 install semgrep de la provisión base. Comprueba el sha256 de partida de los tres ficheros que
# cambia, que los nuevos no existen y cada ancla las veces exactas; si algo falla, no escribe nada. Conserva el modo.
# Uso, desde la raíz del repo: python3 scripts/etcd_ha/fix_d340_semgrep_venv.py
import hashlib, os, sys, tempfile

PARTIDA = {
    "Makefile": "40f73bd020f9da8b3b15b22cd9996f74c54dcc14e47eb70323c33d2335ec6a78",
    "Vagrantfile": "1e3eaff76453c0fc29171d37046ed78ec3c2155d816dc08859a8850190761c00",
    "contrib/audit/audit.mk": "8d292c6d014e9d02b793ab76c925e4bfbcc27d6d4458fef4e8d07bc33bb4628a",
}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def cambia(texto, viejo, nuevo, veces, donde):
    n = texto.count(viejo)
    if n != veces:
        sys.exit(f"❌ {donde}: el ancla aparece {n} veces y se esperaban {veces}:\n{viejo}")
    return texto.replace(viejo, nuevo)

EDICIONES = {
"Vagrantfile": [
("""      # ── Auditoría de seguridad: cppcheck + semgrep (make audit, DAY 181) ──
      # Dev-only (ADR-039): análisis estático/taint, no van a prod. cppcheck por
      # apt; semgrep por pip con --break-system-packages (convención del guest
      # desechable, igual que pandas/jinja2). Provisión, NO runtime:
      # contrib/audit/audit.mk solo VERIFICA presencia (separación build/runtime).
""",
"""      # ── Auditoría de seguridad: cppcheck (make audit, DAY 181) ──
      # Dev-only (ADR-039): análisis estático, no va a prod. cppcheck por apt.
      # [SEMGREP-D340] semgrep ya no se instala aquí (antes, pip3 install semgrep
      # sin versión ni hashes: 57 paquetes en /usr/local, medido DAY340): va en
      # su venv /opt/argus/semgrep, desde provisioning/semgrep/requirements.txt
      # con sus hashes (make audit-semgrep, opcional; solo lo usa make audit).
      # contrib/audit/audit.mk solo VERIFICA presencia (separación build/runtime).
""", 1),
("""
      if ! command -v semgrep &>/dev/null; then
        echo "🛡️  Instalando semgrep (taint H-1/H-2)..."
        pip3 install semgrep --break-system-packages --quiet
        echo "✅ semgrep $(semgrep --version 2>/dev/null | head -1)"
      else
        echo "✅ semgrep ya instalado: $(semgrep --version 2>/dev/null | head -1)"
      fi
""", "", 1),
],
"contrib/audit/audit.mk": [
(".PHONY: audit audit-static audit-taint audit-tools\n",
 ".PHONY: audit audit-static audit-taint audit-tools audit-semgrep\n", 1),
("""              plugin-loader libs
""",
"""              plugin-loader libs

# [SEMGREP-D340] semgrep va en su venv del defender, desde provisioning/semgrep/requirements.txt (el cierre entero, con
# --require-hashes --no-deps); si ya está, no baja nada. Opcional, fuera del EMECAS. Lo prueba make test-semgrep-instalar.
SEMGREP_VENV := /opt/argus/semgrep

audit-semgrep:
	@vagrant ssh defender -c "sudo SG_VENV=$(SEMGREP_VENV) bash /vagrant/scripts/terceros/semgrep_instalar.sh"
""", 1),
("""	vagrant ssh -c "command -v semgrep >/dev/null 2>&1" || { echo "❌ semgrep ausente. Re-provisiona: vagrant provision defender"; exit 1; }
""",
"""	vagrant ssh -c "test -x $(SEMGREP_VENV)/bin/semgrep" || { echo "❌ semgrep ausente en $(SEMGREP_VENV). Instálalo: make audit-semgrep"; exit 1; }
""", 1),
("cd /vagrant && semgrep scan ", "cd /vagrant && $(SEMGREP_VENV)/bin/semgrep scan ", 2),
],
"Makefile": [
("""	@$(EMECAS_PASO) test-pyarrow-instalar -- $(MAKE) test-pyarrow-instalar
""",
"""	@$(EMECAS_PASO) test-pyarrow-instalar -- $(MAKE) test-pyarrow-instalar
	@$(EMECAS_PASO) test-semgrep-instalar -- $(MAKE) test-semgrep-instalar
""", 1),
(""".PHONY: test-pyarrow-instalar
test-pyarrow-instalar:
	@bash scripts/terceros/test_pyarrow_instalar.sh
""",
""".PHONY: test-pyarrow-instalar
test-pyarrow-instalar:
	@bash scripts/terceros/test_pyarrow_instalar.sh

# [SEMGREP-D340] test-semgrep-instalar (Mac, sin VMs ni red): el lock provisioning/semgrep/requirements.txt, las
# funciones de semgrep_instalar.sh, que el Vagrantfile ya no instala con pip ni semgrep ni nada de su cierre, y que
# contrib/audit/audit.mk instala (make audit-semgrep) y usa el semgrep del venv; también contra funciones que lo
# aceptan todo.
.PHONY: test-semgrep-instalar
test-semgrep-instalar:
	@bash scripts/terceros/test_semgrep_instalar.sh
""", 1),
],
}

NUEVOS = {}
NUEVOS['provisioning/semgrep/requirements.txt'] = r'''# provisioning/semgrep/requirements.txt — [SEMGREP-D340] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001, lente pip D:
# semgrep (solo lo usa make audit, contrib/audit/audit.mk) en un venv aparte del defender (make audit-semgrep, opcional,
# fuera del EMECAS). El cierre entero, extras incluidos (mcp pide pyjwt[crypto], que trae cryptography): cada paquete con
# su versión y el sha256 de su wheel para CPython 3.11 manylinux x86_64 (el del defender, Debian bookworm), comprobados
# DAY340 por tres caminos: pip download en el defender, pip download fuera del lab y la API JSON de PyPI (67 de 67
# iguales; para cryptography vale el fichero manylinux_2_34, el que elige el pip del defender). Se instala con
# --require-hashes --no-deps --only-binary=:all:, así que no entra nada que no esté aquí. Formato: una línea por paquete,
# <nombre>==<versión> --hash=sha256:<64 hex>; lo valida scripts/terceros/semgrep_instalar.sh.
# Versión: semgrep 1.187.0, la que tenía el lab el 28-nov-2026 (la provisión de antes instalaba la última de PyPI).
# No tocar una versión sin volver a medir su hash por los tres caminos.
annotated-types==0.8.0 --hash=sha256:f072f4d804ea359e4eaf198b1af7a8b0943881a87f31bb764f8bf219bb9419e0
anyio==4.16.0 --hash=sha256:c66ae634e0b8228396b801741beb3294326d4b6102f7bba4041c0dfb58c29026
attrs==26.1.0 --hash=sha256:c647aa4a12dfbad9333ca4e71fe62ddc36f4e63b2d260a37a8b83d2f043ac309
boltons==21.0.0 --hash=sha256:b9bb7b58b2b420bbe11a6025fdef6d3e5edc9f76a42fb467afe7ca212ef9948b
bracex==3.2.4 --hash=sha256:82e9e738b63fca213c33211d30b0b1ca330896a1091736e78da2c1bcda93ab30
certifi==2026.11.20 --hash=sha256:7422df25243767b9877031a2248cb14d09ddac9beee846f4cef3d5c9191d488f
cffi==2.1.1 --hash=sha256:34e261f78cb6ceaaa36f42f2613f4380d94d9c759a9c73c769ee6e0247364632
charset-normalizer==3.5.3 --hash=sha256:2a6f937e0b70133d1f826d0a253331b6fe1a4c874808cc12e16f2fb8177042f4
click-option-group==0.5.10 --hash=sha256:667f9dafdbe15f69c7e877e14c94175ab2e16b6a1ab4b7ffac51513ed624a8dc
click==8.4.2 --hash=sha256:e6f9f66136c816745b9d65817da91d61d957fb16e02e4dcd0552553c5a197b76
colorama==0.4.6 --hash=sha256:4f1d9991f5acc0ca119f9d443620b77f9d6b33703e51011c16baf57afb285fc6
cryptography==50.0.2 --hash=sha256:9dab55f57c74c3cad24c323bacbbd04be4705ba6eb0d92e920b1fc4837ed5079
exceptiongroup==1.2.2 --hash=sha256:3111b9d131c238bec2f8f516e123e14ba243563fb135d3fe885990585aa7795b
face==26.0.1 --hash=sha256:ab0a83c37c9789dce658a67a9a80eafaa113c9ec37c5a9d950ff5480542a062d
glom==25.12.0 --hash=sha256:b9f21e77f71a6576a43864e85066b8cc3f0f778d0d50961563f8981377a6dcb1
googleapis-common-protos==1.76.0 --hash=sha256:59e13344a9f3651aa201a03e2bee815a3bf43a4baf1f9ff8a9b62a840ce25fac
h11==0.16.0 --hash=sha256:63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
httpcore==1.0.9 --hash=sha256:2d400746a40668fc9dec9810239072b40b4484b640a8c38fd654a024c7a1bf55
httpx-sse==0.4.3 --hash=sha256:0ac1c9fe3c0afad2e0ebb25a934a59f4c7823b60792691f779fad2c5568830fc
httpx==0.29.0 --hash=sha256:6734dcf742ced6e8018e45d3f9f7728975b6b3e1085a24f3e2c056069d858bd1
idna==3.20 --hash=sha256:ab7ae7122974553370f0bdb919e1a960b2cd1bc1ef0276416d896db81c14582c
importlib-metadata==8.7.1 --hash=sha256:5a1f80bf1daa489495071efbb095d75a634cf28a8bc299581244063b53176151
jsonschema-specifications==2025.9.1 --hash=sha256:98802fee3a11ee76ecaca44429fda8a41bff98b00a0f2838151b113f210cc6fe
jsonschema==4.25.1 --hash=sha256:3fba0169e345c7175110351d456342c364814cfcf3b964ba4587f22915230a63
markdown-it-py==4.3.0 --hash=sha256:7aa1511a46c39138de78d9eba92ce47e63124d8003fc98b3a351909e04239efa
mcp==1.29.0 --hash=sha256:f5a075bb611f23d6f4d080c6a1699fa62772eebc562ba9e66b306ddde1c755f7
mdurl==0.1.2 --hash=sha256:84008a41e51615a49fc9966191ff91509e3c40b939176e643fd50a5c2196b8f8
opentelemetry-api==1.37.0 --hash=sha256:accf2024d3e89faec14302213bc39550ec0f4095d1cf5ca688e1bfb1c8612f47
opentelemetry-exporter-otlp-proto-common==1.37.0 --hash=sha256:53038428449c559b0c564b8d718df3314da387109c4d36bd1b94c9a641b0292e
opentelemetry-exporter-otlp-proto-http==1.37.0 --hash=sha256:54c42b39945a6cc9d9a2a33decb876eabb9547e0dcb49df090122773447f1aef
opentelemetry-instrumentation-requests==0.58b0 --hash=sha256:672a0be0bb5b52bea0c11820b35e27edcf4cd22d34abe4afc59a92a80519f8a8
opentelemetry-instrumentation-threading==0.58b0 --hash=sha256:eacc072881006aceb5b9b6831bcdce718c67ef6f31ac0b32bd6a23a94d979b4a
opentelemetry-instrumentation==0.58b0 --hash=sha256:50f97ac03100676c9f7fc28197f8240c7290ca1baa12da8bfbb9a1de4f34cc45
opentelemetry-proto==1.37.0 --hash=sha256:8ed8c066ae8828bbf0c39229979bdf583a126981142378a9cbe9d6fd5701c6e2
opentelemetry-sdk==1.37.0 --hash=sha256:8f3c3c22063e52475c5dbced7209495c2c16723d016d39287dfc215d1771257c
opentelemetry-semantic-conventions==0.58b0 --hash=sha256:5564905ab1458b96684db1340232729fce3b5375a06e140e8904c78e4f815b28
opentelemetry-util-http==0.58b0 --hash=sha256:6c6b86762ed43025fbd593dc5f700ba0aa3e09711aedc36fd48a13b23d8cb1e7
packaging==26.4 --hash=sha256:81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2
peewee==3.19.0 --hash=sha256:de220b94766e6008c466e00ce4ba5299b9a832117d9eb36d45d0062f3cfd7417
protobuf==6.33.6 --hash=sha256:e9db7e292e0ab79dd108d7f1a94fe31601ce1ee3f7b79e0692043423020b0593
pycparser==3.12 --hash=sha256:a076f3f489b39b43ed13563a1dafe42447445bec2e294154ec5c57fcdda4c85e
pydantic-core==2.50.5 --hash=sha256:488319076ec92908b91fc6265ce761f1d78748f69f85518564fd16bf333e1b70
pydantic-settings==2.16.3 --hash=sha256:d1db16a2d34006323a1b42c0640898da58adfbad7ec30baaa9e2b18aafc08999
pydantic==2.14.4 --hash=sha256:653a2ad9f6d8858529c77c72717d0ea991d6c6837fe683246b2f4b2bbfc3fadc
pygments==2.21.0 --hash=sha256:2363c69b61c4a97c838da3b130dcd6468f4848992b21a82f2a63ec34377137d9
pyjwt==2.15.1 --hash=sha256:42d59d631f7768a1028a64c7ff581a9bf7519804daf91fc5b6c56e30eec5e193
python-dotenv==1.2.4 --hash=sha256:42269a8a5b3fd54ffa6f3d84b18abed50064717576b4ecf03dc4a55d8aa04fdc
python-multipart==0.0.34 --hash=sha256:ebacd224bd686eee2f9aa1066a657affe07435a185834e05e5235e2e59173e91
referencing==0.37.0 --hash=sha256:381329a9f99628c9069361716891d34ad94af76e461dcb0335825aecc7692231
requests==2.34.2 --hash=sha256:2a0d60c172f83ac6ab31e4554906c0f3b3588d37b5cb939b1c061f4907e278e0
rich==15.0.0 --hash=sha256:33bd4ef74232fb73fe9279a257718407f169c09b78a87ad3d296f548e27de0bb
rpds-py==2026.9.1 --hash=sha256:136a1c3fe4402b7008bc81cb62ee538481795b61a7e83df88dff3b3f02b726ff
ruamel-yaml-clib==0.2.15 --hash=sha256:617d35dc765715fa86f8c3ccdae1e4229055832c452d4ec20856136acc75053f
ruamel-yaml==0.19.1 --hash=sha256:27592957fedf6e0b62f281e96effd28043345e0e66001f97683aa9a40c667c93
semantic-version==2.10.0 --hash=sha256:de78a3b8e0feda74cabc54aab2da702113e33ac9d9eb9d2389bcf1f58b7d9177
semgrep==1.187.0 --hash=sha256:ad160ed527bd153b96616814366a6d17f451d37babf75df6705327aede0cc8bd
sse-starlette==3.7.1 --hash=sha256:c1bb3af0508c6c24cd4ab6257047654bbec01456a424bed36b36e8020cd7a37f
starlette==1.10.0 --hash=sha256:478c0ab3b4ced6e82719849c118fa406f0278a3499c1a898cd15cd31bdc38ce4
structlog==26.1.0 --hash=sha256:e081a26d6c373e6d201eca24eede26d8ffab07f88f477822e679183428d3d91e
tomli==2.4.1 --hash=sha256:5a881ab208c0baf688221f8cecc5401bd291d67e38a1ac884d6736cbcd8247e9
typing-extensions==4.16.0 --hash=sha256:481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8
typing-inspection==0.4.5 --hash=sha256:bc210535442b39e1bf2805e0c7a17dfd6a4ace760c84c7f7d16245d23a6b1c39
urllib3==2.8.0 --hash=sha256:0cf3cae568d36aa9576b28dfb35f11328f1cb974ca7647d9475ebb86c75ac6e3
uvicorn==0.54.0 --hash=sha256:505bdb0f318731d45f1f712071fc781a8981f6847a31c902c9f5e652d4f67faf
wcmatch==8.5.2 --hash=sha256:17d3ad3758f9d0b5b4dedc770b65420d4dac62e680229c287bf24c9db856a478
wrapt==1.17.3 --hash=sha256:b32888aad8b6e68f83a8fdccbf3165f5469702a7544472bdf41f582970ed3311
zipp==4.1.2 --hash=sha256:b30cb6cd253122169c47de245ca24a86bac2a5d3802ba15bf7ba6414eb9e144d
'''
NUEVOS['scripts/terceros/semgrep_instalar.sh'] = r'''#!/usr/bin/env bash
# scripts/terceros/semgrep_instalar.sh — [SEMGREP-D340] DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001, lente pip D:
# instala, como root en el defender, semgrep en un venv propio (SG_VENV), desde provisioning/semgrep/requirements.txt, con
# --require-hashes --no-deps --only-binary=:all:, y comprueba después pip check, que pip freeze es exactamente el lock y
# que semgrep --version es la del lock. Si ya lo es, no baja nada. Sale con 1 si algo no cuadra.
# Antes (hasta DAY339): la provisión base del Vagrantfile hacía `pip3 install semgrep --break-system-packages` en el
# Python del sistema, sin versión ni hashes, en cada VM nueva: 57 paquetes de pip en /usr/local (medido DAY340), entre
# ellos urllib3 2.8.0, que tapaba al python3-urllib3 de apt que usa python3-requests, y protobuf 6.33.6, que no está en
# apt. Solo lo usa make audit (contrib/audit/audit.mk). Lo llama make audit-semgrep (opcional).
# Las funciones sg_* no tocan el sistema (las prueba scripts/terceros/test_semgrep_instalar.sh en el Mac).
set -u
LC_ALL=C; export LC_ALL
SG_LOCK=${SG_LOCK:-$(dirname "$0")/../../provisioning/semgrep/requirements.txt}
SG_VENV=${SG_VENV:-/opt/argus/semgrep}

# 0 si el lock tiene al menos una línea y todas (salvo comentarios y vacías) son <nombre>==<versión>
# --hash=sha256:<64 hex>, sin nombres repetidos (comparados como los compara pip: minúsculas, _ y . como -)
sg_lock_valido() {
  local f=$1
  [ -f "$f" ] || { echo "[SEMGREP] falta el lock: $f" >&2; return 1; }
  awk '
    /^[[:space:]]*(#|$)/ { next }
    {
      n++
      if (NF != 2 || $1 !~ /^[A-Za-z0-9][A-Za-z0-9._-]*==[A-Za-z0-9][A-Za-z0-9.+!_-]*$/ ||
          $2 !~ /^--hash=sha256:[0-9a-f]+$/ || length($2) != 78) {
        print "[SEMGREP] línea " NR " mal formada: " $0 > "/dev/stderr"; mal = 1; next
      }
      split($1, p, "=="); k = tolower(p[1]); gsub(/[_.]/, "-", k)
      if (k in visto) { print "[SEMGREP] paquete repetido: " k > "/dev/stderr"; mal = 1 }
      visto[k] = 1
    }
    END { if (n == 0) { print "[SEMGREP] lock sin paquetes" > "/dev/stderr"; mal = 1 }; exit mal }' "$f"
}

# <nombre>==<versión> de cada línea (lock o salida de pip freeze), normalizado como pip y ordenado
sg_normaliza() {
  awk '
    /^[[:space:]]*(#|$)/ { next }
    { split($1, p, "=="); k = tolower(p[1]); gsub(/[_.]/, "-", k); print k "==" p[2] }' "$1" | sort
}

# la versión de semgrep del lock (vacía si no está)
sg_version_lock() {
  sg_normaliza "$1" | awk -F'==' '$1 == "semgrep" { print $2 }'
}

# 0 si el fichero de pip freeze tiene exactamente los paquetes y versiones del lock; si no, dice la diferencia
sg_freeze_igual() {
  local lock=$1 freeze=$2
  [ -f "$freeze" ] || return 1
  diff <(sg_normaliza "$lock") <(sg_normaliza "$freeze") >&2
}

# 0 si el fichero (un Vagrantfile) no tiene, fuera de comentarios, ninguna línea que instale con pip un paquete del lock:
# semgrep no vuelve a la provisión base
sg_sin_pip() {
  local f=$1 lock=$2 k sin_comentarios
  [ -f "$f" ] && [ -f "$lock" ] || return 1
  sin_comentarios=$(grep -v '^[[:space:]]*#' "$f")
  for k in $(sg_normaliza "$lock" | sed 's/==.*//'); do
    if printf '%s\n' "$sin_comentarios" | grep -E "pip3?[[:space:]]+install" |
        grep -q -i -E "(^|[[:space:]])${k}([[:space:]=<>]|$)"; then
      return 1
    fi
  done
  return 0
}

# 0 si la primera línea de la salida de semgrep --version (fichero) es exactamente la versión dada
sg_version_igual() {
  local salida=$1 v=$2
  [ -f "$salida" ] && [ -n "$v" ] || return 1
  [ "$(sed -n '1p' "$salida")" = "$v" ]
}

SG_TMP=
main() {
  local v
  [ "$(id -u)" = 0 ] || { echo "[SEMGREP] ❌ hay que correrlo como root"; return 1; }
  sg_lock_valido "$SG_LOCK" || { echo "[SEMGREP] ❌ lock mal formado: $SG_LOCK"; return 1; }
  v=$(sg_version_lock "$SG_LOCK")
  [ -n "$v" ] || { echo "[SEMGREP] ❌ el lock no tiene semgrep: $SG_LOCK"; return 1; }
  SG_TMP=$(mktemp) || return 1
  trap 'rm -f "$SG_TMP"' EXIT
  if [ ! -x "$SG_VENV/bin/python3" ]; then
    python3 -m venv "$SG_VENV" || { echo "[SEMGREP] ❌ python3 -m venv $SG_VENV (¿python3-venv?)"; return 1; }
  fi
  "$SG_VENV/bin/pip" freeze > "$SG_TMP" 2>/dev/null
  if sg_freeze_igual "$SG_LOCK" "$SG_TMP" 2>/dev/null; then
    echo "[SEMGREP] ✅ $SG_VENV ya tiene exactamente el lock; no se baja nada"
  else
    "$SG_VENV/bin/pip" install --require-hashes --no-deps --only-binary=:all: --timeout=300 -r "$SG_LOCK" ||
      { echo "[SEMGREP] ❌ pip install con --require-hashes"; return 1; }
    "$SG_VENV/bin/pip" check || { echo "[SEMGREP] ❌ pip check"; return 1; }
    "$SG_VENV/bin/pip" freeze > "$SG_TMP"
    sg_freeze_igual "$SG_LOCK" "$SG_TMP" ||
      { echo "[SEMGREP] ❌ $SG_VENV no es exactamente el lock (si sobra algo: rm -rf $SG_VENV y repetir)"; return 1; }
  fi
  SEMGREP_ENABLE_VERSION_CHECK=0 "$SG_VENV/bin/semgrep" --version > "$SG_TMP" 2>/dev/null
  sg_version_igual "$SG_TMP" "$v" ||
    { echo "[SEMGREP] ❌ $SG_VENV/bin/semgrep --version no es $v: $(sed -n '1p' "$SG_TMP")"; return 1; }
  echo "[SEMGREP] ✅ $SG_VENV: semgrep $v y su cierre ($(sg_normaliza "$SG_LOCK" | wc -l | tr -d ' ') paquetes del lock)"
  echo "[SEMGREP]    uso: $SG_VENV/bin/semgrep (make audit)"
}

if [ "${BASH_SOURCE[0]}" = "$0" ]; then main "$@"; exit $?; fi
'''
NUEVOS['scripts/terceros/test_semgrep_instalar.sh'] = r'''#!/usr/bin/env bash
# scripts/terceros/test_semgrep_instalar.sh — [SEMGREP-D340] tests de las funciones sg_* de semgrep_instalar.sh, del lock
# provisioning/semgrep/requirements.txt, del Vagrantfile, del Makefile y de contrib/audit/audit.mk (Mac, sin VMs ni red).
# Cada caso de rechazo se vuelve a correr contra funciones que lo aceptan todo, y tiene que fallar ahí: así se ve que el
# test distingue.
set -u
LC_ALL=C; export LC_ALL
aqui=$(dirname "$0")
raiz=$aqui/../..
vf=${SEMGREP_VAGRANTFILE:-$raiz/Vagrantfile}
lock=$raiz/provisioning/semgrep/requirements.txt
amk=$raiz/contrib/audit/audit.mk
. "$aqui/semgrep_instalar.sh"

casos=0; fallos=0; rechazos=0; rechazos_vistos=0
acepta() { local n=$1; shift; casos=$((casos + 1)); if "$@" >/dev/null 2>&1; then echo "✅ $n"; else echo "❌ $n"; fallos=$((fallos + 1)); fi; }
rechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if "$@" >/dev/null 2>&1; then echo "❌ $n"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo "✅ $n"; fi; }

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
h=ad160ed527bd153b96616814366a6d17f451d37babf75df6705327aede0cc8bd
g=0cf3cae568d36aa9576b28dfb35f11328f1cb974ca7647d9475ebb86c75ac6e3
# Locks de juguete
printf '# comentario\n\nsemgrep==1.187.0 --hash=sha256:%s\nurllib3==2.8.0 --hash=sha256:%s\n' "$h" "$g" > "$tmp/l_bien"
printf 'semgrep==1.187.0\n' > "$tmp/l_sin_hash"
printf 'semgrep>=1.187 --hash=sha256:%s\n' "$h" > "$tmp/l_sin_igual"
printf 'semgrep --hash=sha256:%s\n' "$h" > "$tmp/l_sin_version"
printf 'semgrep==1.187.0 --hash=sha256:%s\n' "${h%?}" > "$tmp/l_hash_corto"
printf 'semgrep==1.187.0 --hash=sha256:%s0\n' "$h" > "$tmp/l_hash_largo"
printf 'semgrep==1.187.0 --hash=sha256:%s\n' "$(printf '%s' "$h" | tr a-f A-F)" > "$tmp/l_hash_mayus"
printf 'semgrep==1.187.0 --hash=md5:%s\n' "$h" > "$tmp/l_md5"
printf 'semgrep==1.187.0 --hash=sha256:%s --hash=sha256:%s\n' "$h" "$g" > "$tmp/l_dos_hashes"
printf -- '--index-url https://otro.example/simple\nsemgrep==1.187.0 --hash=sha256:%s\n' "$h" > "$tmp/l_index"
printf 'semgrep==1.187.0 --hash=sha256:%s\nSemgrep==1.187.0 --hash=sha256:%s\n' "$h" "$h" > "$tmp/l_repetido"
printf 'ruamel.yaml==0.19.1 --hash=sha256:%s\nruamel_yaml==0.19.1 --hash=sha256:%s\n' "$h" "$h" > "$tmp/l_repetido_punto"
printf '# solo comentarios\n\n' > "$tmp/l_vacio"
printf 'urllib3==2.8.0 --hash=sha256:%s\n' "$g" > "$tmp/l_sin_semgrep"
# Salidas de pip freeze de juguete, contra l_bien
printf 'semgrep==1.187.0\nurllib3==2.8.0\n' > "$tmp/f_igual"
printf 'Semgrep==1.187.0\nURLLIB3==2.8.0\n' > "$tmp/f_mayus"
printf 'semgrep==1.187.0\nurllib3==2.8.0\nsix==1.17.0\n' > "$tmp/f_sobra"
printf 'semgrep==1.187.0\n' > "$tmp/f_falta"
printf 'semgrep==1.186.0\nurllib3==2.8.0\n' > "$tmp/f_version"
printf 'semgrep @ file:///tmp/semgrep-1.187.0.whl\nurllib3==2.8.0\n' > "$tmp/f_file"
: > "$tmp/f_vacio"
# Salidas de semgrep --version de juguete
printf '1.187.0\n' > "$tmp/v_bien"
printf '1.187.0\nA new version of Semgrep is available\n' > "$tmp/v_aviso"
printf '1.186.0\n' > "$tmp/v_otra"
printf '1.187.01\n' > "$tmp/v_prefijo"
: > "$tmp/v_vacia"
# Vagrantfiles de juguete (el bloque de antes de DAY340 y variantes)
printf '      if ! command -v semgrep &>/dev/null; then\n        pip3 install semgrep --break-system-packages --quiet\n      fi\n' > "$tmp/vf_antes"
printf '      pip install semgrep==1.187.0\n' > "$tmp/vf_fijado"
printf '      pip3 install urllib3\n' > "$tmp/vf_urllib3"
printf '      # antes: pip3 install semgrep --break-system-packages --quiet\n      apt-get install -y cppcheck\n' > "$tmp/vf_limpio"
printf '      pip3 install semgrep-rules-manager\n' > "$tmp/vf_otro"

lock_tiene() { sg_normaliza "$lock" | grep -q -x -E "$1"; }
lock_paquetes() { [ "$(sg_normaliza "$lock" | wc -l | tr -d ' ')" = "$1" ]; }
audit_semgrep_llama() { grep -q -E '^[[:space:]]+@vagrant ssh defender -c "sudo SG_VENV=\$\(SEMGREP_VENV\) bash /vagrant/scripts/terceros/semgrep_instalar\.sh"$' "$amk"; }
venv_un_sitio() {  # el venv de audit.mk es el defecto del instalador, y audit.mk ya no llama a un semgrep del PATH
  local m; m=$(sed -n 's/^SEMGREP_VENV[[:space:]]*:=[[:space:]]*//p' "$amk")
  [ -n "$m" ] && [ "$m" = "$(SG_VENV= ; unset SG_VENV; . "$aqui/semgrep_instalar.sh"; printf '%s' "$SG_VENV")" ] &&
    ! grep -v '^[[:space:]]*#' "$amk" | grep -q -E '(command -v semgrep|&& semgrep )'
}
audit_usa_venv() { grep -q -F '$(SEMGREP_VENV)/bin/semgrep scan' "$amk"; }

los_casos() {
  acepta "lock bueno (con comentarios y líneas vacías)" sg_lock_valido "$tmp/l_bien"
  acepta "el lock del repo" sg_lock_valido "$lock"
  rechaza "sin hash" sg_lock_valido "$tmp/l_sin_hash"
  rechaza "versión con >= en vez de ==" sg_lock_valido "$tmp/l_sin_igual"
  rechaza "sin versión" sg_lock_valido "$tmp/l_sin_version"
  rechaza "hash de 63 hex" sg_lock_valido "$tmp/l_hash_corto"
  rechaza "hash de 65 hex" sg_lock_valido "$tmp/l_hash_largo"
  rechaza "hash en mayúsculas" sg_lock_valido "$tmp/l_hash_mayus"
  rechaza "hash md5" sg_lock_valido "$tmp/l_md5"
  rechaza "dos hashes en una línea" sg_lock_valido "$tmp/l_dos_hashes"
  rechaza "una opción de pip (--index-url)" sg_lock_valido "$tmp/l_index"
  rechaza "paquete repetido (mayúsculas)" sg_lock_valido "$tmp/l_repetido"
  rechaza "paquete repetido (. y _)" sg_lock_valido "$tmp/l_repetido_punto"
  rechaza "lock sin paquetes" sg_lock_valido "$tmp/l_vacio"
  rechaza "lock que no existe" sg_lock_valido "$tmp/no_existe"
  acepta "la versión de semgrep del lock de juguete" test "$(sg_version_lock "$tmp/l_bien")" = 1.187.0
  acepta "la versión de semgrep del lock del repo es 1.187.0 (medida DAY340)" test "$(sg_version_lock "$lock")" = 1.187.0
  acepta "lock sin semgrep: versión vacía" test -z "$(sg_version_lock "$tmp/l_sin_semgrep")"
  acepta "freeze igual al lock" sg_freeze_igual "$tmp/l_bien" "$tmp/f_igual"
  acepta "freeze igual salvo mayúsculas" sg_freeze_igual "$tmp/l_bien" "$tmp/f_mayus"
  rechaza "freeze con un paquete de más" sg_freeze_igual "$tmp/l_bien" "$tmp/f_sobra"
  rechaza "freeze con un paquete de menos" sg_freeze_igual "$tmp/l_bien" "$tmp/f_falta"
  rechaza "freeze con otra versión" sg_freeze_igual "$tmp/l_bien" "$tmp/f_version"
  rechaza "freeze con un paquete instalado desde fichero" sg_freeze_igual "$tmp/l_bien" "$tmp/f_file"
  rechaza "freeze vacío (venv nuevo)" sg_freeze_igual "$tmp/l_bien" "$tmp/f_vacio"
  rechaza "freeze que no existe" sg_freeze_igual "$tmp/l_bien" "$tmp/no_existe"
  acepta "semgrep --version igual" sg_version_igual "$tmp/v_bien" 1.187.0
  acepta "semgrep --version igual, con un aviso detrás" sg_version_igual "$tmp/v_aviso" 1.187.0
  rechaza "semgrep --version de otra versión" sg_version_igual "$tmp/v_otra" 1.187.0
  rechaza "semgrep --version 1.187.01 no es 1.187.0" sg_version_igual "$tmp/v_prefijo" 1.187.0
  rechaza "semgrep --version vacía" sg_version_igual "$tmp/v_vacia" 1.187.0
  rechaza "versión esperada vacía" sg_version_igual "$tmp/v_bien" ""
  rechaza "pip3 install semgrep (Vagrantfile DAY339)" sg_sin_pip "$tmp/vf_antes" "$lock"
  rechaza "pip install semgrep==1.187.0" sg_sin_pip "$tmp/vf_fijado" "$lock"
  rechaza "pip3 install urllib3 (del cierre)" sg_sin_pip "$tmp/vf_urllib3" "$lock"
  rechaza "Vagrantfile que no existe" sg_sin_pip "$tmp/no_existe" "$lock"
  acepta "comentarios y apt-get no cuentan" sg_sin_pip "$tmp/vf_limpio" "$lock"
  acepta "semgrep-rules-manager no es semgrep" sg_sin_pip "$tmp/vf_otro" "$lock"
  acepta "el Vagrantfile no instala semgrep ni nada de su cierre con pip" sg_sin_pip "$vf" "$lock"
  acepta "el lock tiene 67 paquetes (medido DAY340)" lock_paquetes 67
  acepta "el lock tiene cryptography (mcp pide pyjwt[crypto])" lock_tiene 'cryptography==.+'
  acepta "el lock tiene requests (en el venv no llega de apt)" lock_tiene 'requests==.+'
  acepta "make audit-semgrep llama a semgrep_instalar.sh como root en el defender" audit_semgrep_llama
  acepta "test-semgrep-instalar está en el EMECAS" grep -q -E '^[[:space:]]+@\$\(EMECAS_PASO\) test-semgrep-instalar -- \$\(MAKE\) test-semgrep-instalar$' "$raiz/Makefile"
  acepta "audit.mk y el instalador dicen el mismo venv; audit.mk no busca semgrep en el PATH" venv_un_sitio
  acepta "audit-taint corre el semgrep del venv" audit_usa_venv
}

los_casos
echo "$((casos - fallos))/$casos casos"
total=$fallos

# Contra funciones que lo aceptan todo, cada rechazo tiene que dar ❌.
sg_lock_valido() { return 0; }
sg_freeze_igual() { return 0; }
sg_sin_pip() { return 0; }
sg_version_igual() { return 0; }
esperados=$rechazos; casos=0; fallos=0; rechazos=0; rechazos_vistos=0
los_casos > /dev/null
if [ "$rechazos_vistos" = "$esperados" ]; then
  echo "✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo"
else
  echo "❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo"; total=$((total + 1))
fi
[ "$total" = 0 ] && echo "✅ test-semgrep-instalar" || { echo "❌ test-semgrep-instalar: $total fallos"; exit 1; }
'''

def main():
    if not os.path.isfile("Makefile") or not os.path.isdir(".git"):
        sys.exit("❌ hay que ejecutarlo desde la raíz del repo")
    salida = {}
    for f, esperado in PARTIDA.items():
        b = open(f, "rb").read()
        if sha(b) != esperado:
            sys.exit(f"❌ {f}: sha256 de partida {sha(b)}, se esperaba {esperado}")
        t = b.decode("utf-8")
        for viejo, nuevo, veces in EDICIONES[f]:
            t = cambia(t, viejo, nuevo, veces, f)
        salida[f] = (t, os.stat(f).st_mode & 0o7777)
    for f, t in NUEVOS.items():
        if os.path.exists(f):
            sys.exit(f"❌ {f} ya existe")
        salida[f] = (t, 0o644)
    for f, (t, modo) in salida.items():
        d = os.path.dirname(f) or "."
        os.makedirs(d, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=d)
        with os.fdopen(fd, "wb") as h:
            h.write(t.encode("utf-8"))
        os.chmod(tmp, modo)
        os.replace(tmp, f)
    for f in salida:
        print(f"{sha(open(f, 'rb').read())}  {oct(os.stat(f).st_mode & 0o7777)}  {f}")
    print("✅ aplicado")

if __name__ == "__main__":
    main()
