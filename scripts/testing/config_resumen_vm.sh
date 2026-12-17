#!/bin/bash
# [CONFIG-REGISTRO-D359] (defender, root; lo lanza make test-config-resumen con el pipeline parado) el proceso de verdad:
#   C1 con su JSON, ningún [CONFIG-DEFAULT] ni [CONFIG-RESUMEN] suyos, y los valores dichos con [CONFIG];
#   C2 con un JSON con tres defectos puestos a propósito arranca igual, los dice y escribe un [CONFIG-RESUMEN] que los nombra;
#   C3 lo repite a los config_avisos.repetir_segundos (aquí 60), igual.
# El JSON de prueba va en un directorio propio bajo /etc/ml-defender/ y sin etcd.endpoints: así el proceso no se registra en
# el etcd-server ni le sube esa configuración. Se borra al salir. Tarda unos 100 s.
# Uso: config_resumen_vm.sh ml-detector <directorio del binario>   (el de make ml-detector-start, según PROFILE)
set -u
COMP=${1:?uso: config_resumen_vm.sh <componente> <directorio del binario>}
DIR=${2:?uso: config_resumen_vm.sh <componente> <directorio del binario>}
case "$COMP" in
  ml-detector)
    ORIGEN=/etc/ml-defender/ml-detector/ml_detector_config.json
    ROMPER='d["ml"]["ddos_v2"].pop("k_ratio"); d["bronze_key"]["check_interval_seconds"] = 5; d["monitoring"]["heads_log_interval_seconds"] = "60"'
    CAMPOS=ml.ddos_v2.k_ratio,monitoring.heads_log_interval_seconds,bronze_key.check_interval_seconds
    ;;
  *) echo "❌ componente desconocido: $COMP"; exit 1 ;;
esac
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
[ -x "$DIR/$COMP" ] || { echo "❌ falta $DIR/$COMP: compílalo antes"; exit 1; }
if pgrep -x "$COMP" > /dev/null; then echo "❌ $COMP ya está en marcha: make pipeline-stop"; exit 1; fi
T=$(mktemp -d)
P=/etc/ml-defender/config-resumen-prueba
PID=""
limpiar() { [ -n "$PID" ] && kill -KILL "$PID" 2>/dev/null; rm -rf "$T" "$P"; }
trap limpiar EXIT
mkdir -p "$P"
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }

preparar() {  # destino código_python
  python3 -I - "$ORIGEN" "$1" "$2" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    d = json.load(f)
d["etcd"].pop("endpoints")
exec(sys.argv[3])
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False)
PY
}
arrancar() {  # json log
  (cd "$DIR" && exec env LD_LIBRARY_PATH=/usr/local/lib "./$COMP" -c "$1") > "$2" 2>&1 < /dev/null &
  PID=$!
}
parar() {
  kill -TERM "$PID" 2>/dev/null
  for _ in $(seq 20); do kill -0 "$PID" 2>/dev/null || break; sleep 0.5; done
  kill -KILL "$PID" 2>/dev/null
  wait "$PID" 2>/dev/null
  PID=""
}
resumenes() { grep -c "^\[CONFIG-RESUMEN\] comp=$COMP " "$1"; }

preparar "$P/bien.json" 'd["config_avisos"]["repetir_segundos"] = 60' || { echo "❌ no se pudo preparar el JSON"; exit 1; }
arrancar "$P/bien.json" "$T/bien.log"; sleep 10
kill -0 "$PID" 2>/dev/null; ver $? "C1 $COMP sigue en marcha a los 10 s con su JSON"
parar
n=$(grep -c "^\[CONFIG\] comp=$COMP .* origen=json " "$T/bien.log"); [ "$n" -gt 0 ]; ver $? "C1 dice de dónde salen sus valores ($n líneas [CONFIG] origen=json)"
n=$(grep -c "^\[CONFIG-DEFAULT\] comp=$COMP " "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún valor por defecto ($n)"
n=$(resumenes "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún resumen ($n)"

preparar "$P/mal.json" "d[\"config_avisos\"][\"repetir_segundos\"] = 60; $ROMPER" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
arrancar "$P/mal.json" "$T/mal.log"; sleep 10
kill -0 "$PID" 2>/dev/null; ver $? "C2 $COMP arranca y sigue con tres campos mal"
n=$(grep -c "^\[CONFIG-DEFAULT\] comp=$COMP " "$T/mal.log"); [ "$n" = 3 ]; ver $? "C2 los tres, dichos con [CONFIG-DEFAULT] ($n)"
n=$(resumenes "$T/mal.log"); [ "$n" = 1 ]; ver $? "C2 un resumen al arrancar ($n)"
grep -q "^\[CONFIG-RESUMEN\] comp=$COMP defectos=3 avisos=0 campos=$CAMPOS id=CFG_RESUMEN " "$T/mal.log"; ver $? "C2 el resumen nombra los tres"
sleep 70
kill -0 "$PID" 2>/dev/null; ver $? "C3 sigue en marcha a los 80 s"
n=$(resumenes "$T/mal.log"); [ "$n" = 2 ]; ver $? "C3 el resumen se repite a los 60 s ($n)"
n=$(grep "^\[CONFIG-RESUMEN\] comp=$COMP " "$T/mal.log" | sort -u | wc -l); [ "$n" = 1 ]; ver $? "C3 y es el mismo"
parar
grep -E '^\[CONFIG-(DEFAULT|RESUMEN)\]' "$T/mal.log" | sort -u | sed 's/^/      /'
if [ "$fallos" = 0 ]; then echo "[CONFIG-RESUMEN-TEST] $COMP: RESULTADO PASA"; exit 0; fi
echo "[CONFIG-RESUMEN-TEST] $COMP: RESULTADO FALLA ($fallos)"; tail -15 "$T/mal.log"
exit 1
