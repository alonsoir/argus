#!/usr/bin/env bash
# scripts/testing/test_vault_acto3.sh — [VAULT-VIGIA-D358] test de vault_acto3.sh con un Vault y un etcd-server falsos (en un
# temporal, sin tocar el Vault de desarrollo): pasa si el etcd-server ve caer y volver a Vault, y cae en cada forma de no hacerlo.
# Uso: bash test_vault_acto3.sh [SCRIPT]   (por defecto, el vault_acto3.sh de esta carpeta)
set -u
export LC_ALL=C
S=${1:-$(dirname "$0")/vault_acto3.sh}
[ -f "$S" ] || { echo "no existe $S"; exit 2; }
T=$(mktemp -d) || exit 2
sleep 600 & VP=$!   # hace de Vault: parado con SIGSTOP = colgado
trap 'kill -CONT "$VP" 2>/dev/null; kill "$VP" 2>/dev/null; rm -rf "$T"' EXIT
mkdir -p "$T/bin" "$T/v/common" "$T/local"; touch "$T/v/common/libcrypto_provider.so.1"; echo '{}' > "$T/s.json"
cat > "$T/bin/vault" <<'F'
#!/usr/bin/env bash
case "$1 $2" in
  "write "*) echo "${3#value=}" > "$T/semilla" ;;
  "token create") echo hijo > "$T/tokens"; echo hijo ;;
  "token revoke") : > "$T/tokens" ;;
esac
F
cat > "$T/etcd-server" <<'F'
#!/usr/bin/env python3
import hashlib, os, signal, socket, struct, sys, threading, time
T, VP, MODO = os.environ["T"], os.environ["ARGUS_VAULT_PID"], os.environ.get("MODO", "")
CACHE, ESTADO = os.environ["ARGUS_VAULT_CACHE"], os.environ["ARGUS_VAULT_ESTADO"]
signal.signal(signal.SIGTERM, lambda *a: os._exit(0))
def di(s): print(s, flush=True)
def lee(p):
    try:
        with open(p) as f: return f.read().strip()
    except OSError: return ""
def colgado():
    with open("/proc/%s/stat" % VP) as f: return f.read().rsplit(")", 1)[1].split()[0] == "T"
def revocado(): return os.environ["VAULT_TOKEN"] not in lee(T + "/tokens").split()
def cae():
    if MODO == "cae_siempre": return True
    if MODO == "no_detecta": return False
    return colgado() or (revocado() and MODO != "no_ve_revocado")
def guarda(m):
    if MODO == "no_persiste": return
    with open(ESTADO, "w") as f: f.write(m)
    di("[autonomy] Estado %s persistido (seq=1)" % m)
if MODO != "community": di("[VaultProvider] Arrancando modo enterprise")
reinicio = revocado()
semilla = lee(CACHE + "/k") if reinicio else lee(T + "/semilla")
if reinicio and not semilla:
    if MODO != "arranca_sin_nada": di("Excepción fatal: VaultProvider: Vault KO y sin cache"); sys.exit(1)
os.makedirs(CACHE, exist_ok=True)
with open(CACHE + "/k", "w") as f: f.write(semilla)
h = hashlib.sha256((semilla + ("x" if MODO == "otra_huella" and reinicio else "")).encode()).hexdigest()[:16]
di("✅ ICryptoProvider OK — fingerprint: %s..." % h)
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", int(os.environ["ARGUS_PUERTO"]))); s.listen(5)
def web():
    while True:
        c, _ = s.accept()
        if MODO == "salud_corta":  # corta sin leer ni contestar (RST): el script debe decir FALLA, no morir de SIGPIPE
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)); c.close(); continue
        p = b""
        while b"\r\n\r\n" not in p:  # la petición entera, como el etcd-server de verdad, antes de contestar y cerrar
            q = c.recv(1000)
            if not q: break
            p += q
        c.sendall(b"HTTP/1.1 %s X\r\n\r\n" % (b"503" if MODO == "sin_salud" else b"200")); c.close()
threading.Thread(target=web, daemon=True).start()
di("Escuchando en http://127.0.0.1")
auto, aviso = reinicio, 0
while True:
    time.sleep(0.2)
    if cae() and not auto:
        if MODO == "muere": sys.exit(1)
        auto, aviso = True, 0
        di("[autonomy] Vault KO → AUTONOMOUS: se sigue"); guarda("AUTONOMOUS")
        if MODO == "degrada" and revocado(): di("[autonomy] → DEGRADED")
    elif auto and not cae() and MODO != "no_vuelve":
        auto = False; di("[autonomy] Vault OK → RECONCILING"); guarda("NORMAL")
    elif auto:
        aviso += 1
        if aviso % 3 == 0 and MODO != "no_avisa": di("[autonomy] AVISO: sigue en AUTONOMOUS")
F
# para salud_corta: la petición sale 0,3 s después de conectar, con el corte ya recibido. Sin esto, la muerte por SIGPIPE
# solo se ve unas pocas veces de cada mil (medido DAY358).
echo "set -T; trap '[[ \$BASH_COMMAND == *\"GET /health\"* ]] && sleep 0.3' DEBUG" > "$T/tarde.sh"
chmod +x "$T/bin/vault" "$T/etcd-server"
export T PATH="$T/bin:$PATH" ARGUS_VAULT_PID=$VP ARGUS_VAULT_DIR=$T/v ARGUS_LIB_LOCAL=$T/local ARGUS_VAULT_CACHE=$T/cache
export ARGUS_VAULT_ESTADO=$T/estado.json ARGUS_PUERTO=${ARGUS_PUERTO:-23791} ARGUS_TRANQUILO_S=1 ARGUS_ESPERA_S=3
total=0; bien=0
caso() {  # MODO RC TEXTO
  local out rc
  total=$((total + 1))
  out=$(MODO=$1 bash "$S" env "$T/etcd-server" -c "$T/s.json" 2>&1); rc=$?
  if [ "$rc" -eq "$2" ] && printf '%s\n' "$out" | grep -q -F -- "$3" && ! grep -q '^State:.*T' "/proc/$VP/status" \
     && [ ! -e "$T/cache" ] && [ ! -e "$T/estado.json" ]; then bien=$((bien + 1)); echo "PASA  $1 (rc=$rc)"
  else echo "FALLA $1: rc=$rc (esperado $2), se buscaba: $3 (y Vault en marcha, sin caché ni estado)"; printf '%s\n' "$out" | sed 's/^/      /'; fi
}
caso bueno 0 "RESULTADO PASA"
caso community 1 "FALLA F1 no usa VaultProvider"
caso cae_siempre 1 "FALLA F1 con Vault en marcha"
caso no_detecta 1 "FALLA F2 Vault colgado"
caso muere 1 "FALLA F2 Vault colgado"
caso no_persiste 1 "FALLA F2 no guarda"
caso no_avisa 1 "FALLA F2 no repite el aviso"
caso sin_salud 1 "FALLA F2 /health"
BASH_ENV=$T/tarde.sh caso salud_corta 1 "FALLA F2 /health"
caso no_vuelve 1 "FALLA F3"
caso no_ve_revocado 1 "FALLA F4 token revocado"
caso degrada 1 "FALLA F4 una caída"
caso otra_huella 1 "FALLA F5 la huella"
caso arranca_sin_nada 1 "FALLA F6 sin Vault ni caché ha arrancado"
echo "test_vault_acto3: $bien/$total casos"
[ "$bien" -eq "$total" ]
