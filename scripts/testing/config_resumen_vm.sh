#!/bin/bash
# [CONFIG-REGISTRO-D359] (defender, root; lo lanza make test-config-resumen con el pipeline parado) el proceso de verdad:
#   C1 con su JSON, ningún [CONFIG-DEFAULT] ni [CONFIG-RESUMEN] suyos, y los valores dichos con [CONFIG];
#   C2 con un JSON con tres defectos puestos a propósito (y, en el firewall, sin un campo que no tiene defecto) arranca igual,
#      los dice y escribe un [CONFIG-RESUMEN] que los nombra;
#   C3 lo repite a los config_avisos.repetir_segundos (aquí 60), igual;
#   C4 (sniffer) mientras lo repite, SIGTERM lo sigue parando de forma ordenada: es el mismo hilo el que hace las dos cosas;
#   C5 y C6 (sniffer) [ARRANQUE-ERROR-D362] sin claves de cifrado, o con el puerto de salida ya ocupado, no arranca y lo dice
#      en una sola línea [CONFIG-ERROR] (motivo sin_claves / bind);
#   C7-C10 (sniffer, ml-detector y firewall) [CONFIG-CHECK-D363] --check-config no arranca nada (ni plugins, ni eBPF, ni
#      modelos, ni autonomía) y dice en una línea si el JSON se puede desplegar: con su JSON, 0 y resultado=ok; con los campos mal, 1 y
#      con_defectos; un JSON fuera de /etc/ml-defender/ (el temporal que valida Ansible), 0; un fichero que no existe, 1,
#      ilegible y su línea [CONFIG-ERROR] motivo=no_existe;
#   C11 (ml-detector) sin ninguna cabeza (modo solo captura, decisión de Alonso DAY363): 0, resultado=ok y su línea
#      CFG_SOLO_CAPTURA;
#   C12 (firewall) [CONFIG-CHECK-D364] un argumento que no conoce no se ignora: 1, y sin arrancar;
#   C13 [JSON-ESTRICTO-D369] con una clave repetida (y, menos en el etcd-server, que ya lo rechazaba, texto detrás del
#      cierre) arranca igual, con el último valor, y lo dice; --check-config sale con 1.
# El JSON de prueba va en un directorio propio bajo /etc/ml-defender/ y con etcd.endpoints en un puerto local cerrado: así lee
# el bloque etcd entero, pero no se registra en el etcd-server ni le sube esa configuración. Se borra al salir. Tarda unos
# 100 s por componente. El sniffer se engancha a sus interfaces como siempre y las suelta al parar; su CSV va apagado y su
# estado por víctima, en el directorio de prueba. El firewall lee además el isolate.json instalado, sin tocarlo;
# va en dry_run (no toca ipset ni iptables) y escribe su log, su CSV y la caché del manifiesto en ese directorio.
# Uso: config_resumen_vm.sh <ml-detector|sniffer|firewall-acl-agent|etcd-server> <directorio del binario>   (el de make <componente>-start, según PROFILE)
set -u
COMP=${1:?uso: config_resumen_vm.sh <componente> <directorio del binario>}
DIR=${2:?uso: config_resumen_vm.sh <componente> <directorio del binario>}
PREPARAR=""  # lo que cambia en los dos JSON para que la prueba no toque nada del pipeline
AVISOS=0     # [CONFIG-AVISO] que provoca ROMPER
[ "$(id -u)" = 0 ] || { echo "❌ hace falta root"; exit 1; }
T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
case "$COMP" in
  ml-detector)
    ORIGEN=/etc/ml-defender/ml-detector/ml_detector_config.json
    ROMPER='d["ml"]["ddos_v2"].pop("k_ratio"); d["bronze_key"]["check_interval_seconds"] = 5; d["monitoring"]["heads_log_interval_seconds"] = "60"'
    CAMPOS=ml.ddos_v2.k_ratio,monitoring.heads_log_interval_seconds,bronze_key.check_interval_seconds
    ;;
  sniffer)
    ORIGEN=/etc/ml-defender/sniffer/sniffer.json
    PREPARAR='d["kernel_space"]["ddos_kernel_agg_csv_path"] = ""; d["kernel_space"]["ddos_victim_estado_ruta"] = "/etc/ml-defender/config-resumen-prueba/estado.csv"; '
    ROMPER='d["kernel_space"]["ddos_victim_ewma_k_in"] = 500; d["flow_table"].pop("idle_timeout_s"); d["monitoring"]["stats_interval_seconds"] = "30"'
    CAMPOS=kernel_space.ddos_victim_ewma_k_in,flow_table.idle_timeout_s,monitoring.stats_interval_seconds
    ;;
  firewall-acl-agent)
    ORIGEN=/etc/ml-defender/firewall-acl-agent/firewall.json
    PREPARAR='q = "/etc/ml-defender/config-resumen-prueba/"; d["operation"]["dry_run"] = True; d["logging"]["file"] = q + "firewall.log"; d["csv_batch_logger"]["output_dir"] = q + "csv"; d["recidivism"]["overflow_log_path"] = q + "desbordes.log"; d["protegidos"]["manifiesto_cache"] = q + "protegidos.manifiesto"; '
    ROMPER='d["ddos_shadow"]["m"] = 0; d["hmac_key"].pop("check_interval_seconds"); d["protegidos"].pop("hospital_id"); d["protegidos"]["aviso_sec"] = "300"'
    AVISOS=1
    CAMPOS=ddos_shadow.m,hmac_key.check_interval_seconds,protegidos.hospital_id,protegidos.aviso_sec
    ;;
  etcd-server)
    # el de los Actos I y III: HTTP en 127.0.0.1, registro y claves en memoria. Con otro puerto y con una semilla propia, de
    # usar y tirar: con la del defender, Falco daría un CRITICAL (allí no hay ningún etcd-server de producción que la lea)
    ORIGEN=/vagrant/etcd-server/config/etcd-server.smoke-enterprise.json
    head -c 32 /dev/urandom > "$T/seed.bin" && chmod 0400 "$T/seed.bin" || { echo "❌ no se pudo crear la semilla"; exit 1; }
    PREPARAR="d['server']['port'] = 23790; d['identity']['keys_dir'] = '$T'; "
    ROMPER='d["server"]["port"] = 80; d["secrets"]["default_key_length_bytes"] = "32"; d["heartbeat"].pop("check_interval_seconds"); d["protegidos"].pop("hospital_id")'
    AVISOS=1
    CAMPOS=server.port,secrets.default_key_length_bytes,heartbeat.check_interval_seconds,protegidos.hospital_id
    ;;
  *) echo "❌ componente desconocido: $COMP"; exit 1 ;;
esac
[ -x "$DIR/$COMP" ] || { echo "❌ falta $DIR/$COMP: compílalo antes"; exit 1; }
for _ in $(seq 30); do pgrep -x "${COMP:0:15}" > /dev/null || break; sleep 0.5; done  # recién parado, puede tardar en salir
if pgrep -x "${COMP:0:15}" > /dev/null; then echo "❌ $COMP ya está en marcha: make pipeline-stop"; exit 1; fi
P=/etc/ml-defender/config-resumen-prueba
PID=""
parar() {  # 0 si paró con SIGTERM; si no, SIGKILL y 1
  local orden=1
  [ -n "$PID" ] || return 0
  kill -TERM "$PID" 2>/dev/null
  for _ in $(seq 30); do kill -0 "$PID" 2>/dev/null || { orden=0; break; }; sleep 0.5; done
  kill -KILL "$PID" 2>/dev/null
  wait "$PID" 2>/dev/null
  PID=""
  return $orden
}
limpiar() { parar; rm -rf "$T" "$P"; }
trap limpiar EXIT
mkdir -p "$P"
fallos=0
ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }

preparar() {  # destino código_python
  python3 -I - "$ORIGEN" "$1" "$2" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    d = json.load(f)
if "etcd" in d:  # el etcd-server no tiene ese bloque
    d["etcd"]["endpoints"] = ["https://127.0.0.1:1"]
exec(sys.argv[3])
with open(sys.argv[2], "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False)
PY
}
arrancar() {  # json log
  (cd "$DIR" && exec env LD_LIBRARY_PATH=/usr/local/lib "./$COMP" -c "$1") > "$2" 2>&1 < /dev/null &
  PID=$!
}
resumenes() { grep -c "^\[CONFIG-RESUMEN\] comp=$COMP " "$1"; }

preparar "$P/bien.json" "${PREPARAR}d[\"config_avisos\"][\"repetir_segundos\"] = 60" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
arrancar "$P/bien.json" "$T/bien.log"; sleep 10
kill -0 "$PID" 2>/dev/null; ver $? "C1 $COMP sigue en marcha a los 10 s con su JSON"
parar
n=$(grep -c "^\[CONFIG\] comp=$COMP .* origen=json " "$T/bien.log"); [ "$n" -gt 0 ]; ver $? "C1 dice de dónde salen sus valores ($n líneas [CONFIG] origen=json)"
n=$(grep -cE "^\[CONFIG-(DEFAULT|AVISO)\] comp=$COMP " "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún valor por defecto ni aviso ($n)"
n=$(resumenes "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún resumen ($n)"
if [ "$COMP" != etcd-server ]; then
  n=$(grep -c "^\[CONFIG\] comp=$COMP campo=etcd\..* origen=json " "$T/bien.log"); [ "$n" = 8 ]; ver $? "C1 y entre ellos, los 8 del bloque etcd ($n)"
fi
if [ "$COMP" = firewall-acl-agent ]; then
  n=$(grep -c "^\[CONFIG\] comp=$COMP campo=isolate\..* origen=json " "$T/bien.log"); [ "$n" = 16 ]; ver $? "C1 y los 16 de isolate.json ($n)"
  # [CONFIG-RETIRADOS-D361] su JSON ya no trae nada que el firewall no lea
  n=$(grep -c "^\[CONFIG-OBSOLETO\] comp=$COMP " "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún campo obsoleto ($n)"
fi
if [ "$COMP" = sniffer ]; then
  # [CONFIG-RETIRADOS-D362] su JSON ya no trae nada que el sniffer no lea
  n=$(grep -c "^\[CONFIG-OBSOLETO\] comp=$COMP " "$T/bien.log"); [ "$n" = 0 ]; ver $? "C1 ningún campo obsoleto ($n)"
  # [CONFIG-CAMPOS-D362] además de los 8 de etcd: los 28 de antes y los 44 que se leían en directo, con la regla común,
  # los dos de [DDOS-MEMORIA-D371] y los cuatro de [DDOS-NIVELES-D371].
  # Solo los del JSON (origen=json): la línea campo=fichero origen=-c es la ruta del -c (argus/ruta_config.hpp), no un
  # campo del JSON (EMECAS DAY362 contó 73 con ella)
  n=$(grep "^\[CONFIG\] comp=$COMP .* origen=json " "$T/bien.log" | grep -vc " campo=etcd\."); [ "$n" = 75 ]; ver $? "C1 sus otros 75 campos del JSON, cada uno dicho ($n)"
fi

preparar "$P/mal.json" "${PREPARAR}d[\"config_avisos\"][\"repetir_segundos\"] = 60; $ROMPER" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
arrancar "$P/mal.json" "$T/mal.log"; sleep 10
kill -0 "$PID" 2>/dev/null; ver $? "C2 $COMP arranca y sigue con tres campos mal"
n=$(grep -c "^\[CONFIG-DEFAULT\] comp=$COMP " "$T/mal.log"); [ "$n" = 3 ]; ver $? "C2 los tres, dichos con [CONFIG-DEFAULT] ($n)"
if [ "$AVISOS" != 0 ]; then
  n=$(grep -c "^\[CONFIG-AVISO\] comp=$COMP .* origen=ninguno " "$T/mal.log"); [ "$n" = "$AVISOS" ]; ver $? "C2 lo que no tiene defecto, dicho con [CONFIG-AVISO] ($n)"
fi
n=$(resumenes "$T/mal.log"); [ "$n" = 1 ]; ver $? "C2 un resumen al arrancar ($n)"
grep -q "^\[CONFIG-RESUMEN\] comp=$COMP defectos=3 avisos=$AVISOS campos=$CAMPOS id=CFG_RESUMEN " "$T/mal.log"; ver $? "C2 el resumen los nombra"
sleep 70
kill -0 "$PID" 2>/dev/null; ver $? "C3 sigue en marcha a los 80 s"
n=$(resumenes "$T/mal.log"); [ "$n" = 2 ]; ver $? "C3 el resumen se repite a los 60 s ($n)"
n=$(grep "^\[CONFIG-RESUMEN\] comp=$COMP " "$T/mal.log" | sort -u | wc -l); [ "$n" = 1 ]; ver $? "C3 y es el mismo"
parar; orden=$?
if [ "$COMP" = sniffer ]; then
  ver $orden "C4 SIGTERM lo para sin SIGKILL"
  grep -q 'recibida: parada ordenada' "$T/mal.log" && grep -q 'All components stopped cleanly' "$T/mal.log"; ver $? "C4 y la parada es la ordenada"

  # [ARRANQUE-ERROR-D362] no arranca(json, log, motivo, campo, caso): sale solo en 30 s como mucho y lo dice una vez
  no_arranca() {
    arrancar "$1" "$2"
    for _ in $(seq 60); do kill -0 "$PID" 2>/dev/null || break; sleep 0.5; done
    if kill -0 "$PID" 2>/dev/null; then ver 1 "$5 no arranca (sigue en marcha a los 30 s)"; parar; else ver 0 "$5 no arranca"; PID=""; fi
    n=$(grep -c "^\[CONFIG-ERROR\] comp=sniffer campo=$4 .* motivo=$3 " "$2"); [ "$n" = 1 ]; ver $? "$5 y lo dice en una línea [CONFIG-ERROR] motivo=$3 ($n)"
    n=$(grep -c "^\[CONFIG-ERROR\] " "$2"); [ "$n" = 1 ]; ver $? "$5 sin otros [CONFIG-ERROR] ($n)"
  }
  mkdir -p "$P/sin-claves"
  preparar "$P/sin_claves.json" "${PREPARAR}d[\"identity\"][\"keys_dir\"] = \"$P/sin-claves\"" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
  no_arranca "$P/sin_claves.json" "$T/sin_claves.log" sin_claves identity C5
  # el puerto de salida, ocupado por otro proceso antes de arrancar
  python3 -I -c 'import socket,time; s=socket.socket(); s.bind(("127.0.0.1", 45571)); s.listen(); time.sleep(60)' &
  BLOQUEO=$!
  sleep 1
  preparar "$P/ocupado.json" "${PREPARAR}d[\"network\"][\"output_socket\"][\"port\"] = 45571" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
  no_arranca "$P/ocupado.json" "$T/ocupado.log" bind network.output_socket C6
  kill "$BLOQUEO" 2>/dev/null; wait "$BLOQUEO" 2>/dev/null
fi
if [ "$COMP" != etcd-server ]; then
  # [CONFIG-CHECK-D363] chequear(json, log): el código de salida de --check-config (timeout: 124 si no sale solo en 30 s)
  chequear() { (cd "$DIR" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib "./$COMP" --check-config -c "$1") > "$2" 2>&1 < /dev/null; }
  rm -f "$P/firewall.log"  # el de los arranques de C1-C3: --check-config no debe crear otro
  linea_check() { grep -c "^\[CONFIG-CHECK\] comp=$COMP fichero=$1 resultado=$2 " "$3"; }
  chequear "$P/bien.json" "$T/check_bien.log"; rc=$?
  [ "$rc" = 0 ]; ver $? "C7 --check-config con su JSON sale con 0 ($rc)"
  n=$(linea_check "$P/bien.json" "ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK" "$T/check_bien.log"); [ "$n" = 1 ]; ver $? "C7 y lo dice en una línea resultado=ok ($n)"
  n=$(grep -cE 'Loading and attaching eBPF|\[plugin-loader\]|Loading .*model|\[autonomy_subscriber\]|Initializing logger' "$T/check_bien.log"); [ "$n" = 0 ]; ver $? "C7 sin cargar plugins, eBPF ni modelos, ni abrir el log o la autonomía ($n)"
  chequear "$P/mal.json" "$T/check_mal.log"; rc=$?
  [ "$rc" = 1 ]; ver $? "C8 con los campos mal sale con 1 ($rc)"
  n=$(linea_check "$P/mal.json" "con_defectos defectos=3 avisos=$AVISOS etcd_fatales=0 id=CFG_CHECK_DEFECTOS" "$T/check_mal.log"); [ "$n" = 1 ]; ver $? "C8 y lo dice en una línea resultado=con_defectos ($n)"
  cp "$P/bien.json" "$T/fuera.json"
  chequear "$T/fuera.json" "$T/check_fuera.log"; rc=$?
  [ "$rc" = 0 ]; ver $? "C9 un JSON fuera de /etc/ml-defender/ se valida igual: sale con 0 ($rc)"
  chequear "$P/no-existe.json" "$T/check_no.log"; rc=$?
  [ "$rc" = 1 ]; ver $? "C10 un fichero que no existe sale con 1 ($rc)"
  n=$(linea_check "$P/no-existe.json" "ilegible id=CFG_CHECK_ILEGIBLE" "$T/check_no.log"); [ "$n" = 1 ]; ver $? "C10 y lo dice en una línea resultado=ilegible ($n)"
  n=$(grep -c "^\[CONFIG-ERROR\] comp=$COMP campo=fichero .* motivo=no_existe " "$T/check_no.log"); [ "$n" = 1 ]; ver $? "C10 con su línea [CONFIG-ERROR] motivo=no_existe ($n)"
fi
if [ "$COMP" = firewall-acl-agent ]; then
  # [CONFIG-CHECK-D364] ningún --check-config de C7-C10 abrió el log del agente; y un argumento desconocido no arranca
  [ ! -e "$P/firewall.log" ]; ver $? "C10 y ninguno de los cuatro creó el log del agente"
  (cd "$DIR" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib "./$COMP" --chek-config -c "$P/bien.json") > "$T/check_arg.log" 2>&1 < /dev/null; rc=$?
  [ "$rc" = 1 ]; ver $? "C12 con un argumento desconocido sale con 1 ($rc)"
  n=$(grep -c '^\[ERROR\] argumento desconocido: --chek-config$' "$T/check_arg.log"); [ "$n" = 1 ] && [ ! -e "$P/firewall.log" ]; ver $? "C12 lo dice en una línea y no arranca ($n)"
fi
if [ "$COMP" = ml-detector ]; then
  preparar "$P/solo_captura.json" "${PREPARAR}d[\"config_avisos\"][\"repetir_segundos\"] = 60; [d[\"ml\"].pop(k, None) for k in (\"ddos_v2\", \"level1\", \"level2\", \"level3\")]" || { echo "❌ no se pudo preparar el JSON"; exit 1; }
  chequear "$P/solo_captura.json" "$T/check_solo.log"; rc=$?
  [ "$rc" = 0 ]; ver $? "C11 sin ninguna cabeza (modo solo captura) sale con 0 ($rc)"
  n=$(linea_check "$P/solo_captura.json" "ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK" "$T/check_solo.log"); [ "$n" = 1 ]; ver $? "C11 y lo dice en una línea resultado=ok ($n)"
  n=$(grep -c "^\[CONFIG\] comp=ml-detector campo=ml valor=ninguna_cabeza origen=json id=CFG_SOLO_CAPTURA " "$T/check_solo.log"); [ "$n" = 1 ]; ver $? "C11 con su línea CFG_SOLO_CAPTURA ($n)"
fi
# [JSON-ESTRICTO-D369] C13: bien.json con config_avisos dos veces (vale la última, 60) y, detrás, otro objeto
{ printf '{"config_avisos": {"repetir_segundos": 77}, '; tail -c +2 "$P/bien.json"; } > "$P/estricto.json"
EXTRA=1
if [ "$COMP" != etcd-server ]; then echo ' {}' >> "$P/estricto.json"; EXTRA=2; fi
arrancar "$P/estricto.json" "$T/estricto.log"; sleep 10
kill -0 "$PID" 2>/dev/null; ver $? "C13 $COMP arranca y sigue con una clave repetida"
n=$(grep -c "^\[CONFIG-AVISO\] comp=$COMP campo=config_avisos .* id=CFG_JSON_REPETIDA " "$T/estricto.log"); [ "$n" = 1 ]; ver $? "C13 y la dice ($n)"
n=$(grep -c "^\[CONFIG-AVISO\] comp=$COMP campo=fichero .* id=CFG_JSON_NO_ESTRICTO " "$T/estricto.log"); [ "$n" = $((EXTRA - 1)) ]; ver $? "C13 y el texto detrás del cierre, si lo hay ($n)"
grep -q "^\[CONFIG\] comp=$COMP campo=config_avisos.repetir_segundos valor=60 origen=json " "$T/estricto.log"; ver $? "C13 vale la última"
n=$(grep -c "^\[CONFIG-RESUMEN\] comp=$COMP defectos=0 avisos=$EXTRA " "$T/estricto.log"); [ "$n" = 1 ]; ver $? "C13 y sale en el resumen ($n)"
parar
(cd "$DIR" && exec timeout 30 env LD_LIBRARY_PATH=/usr/local/lib "./$COMP" --check-config -c "$P/estricto.json") > "$T/check_estricto.log" 2>&1 < /dev/null; rc=$?
[ "$rc" = 1 ] && grep -q " id=CFG_JSON_REPETIDA " "$T/check_estricto.log"; ver $? "C13 --check-config sale con 1 por eso ($rc)"
grep -E '^\[CONFIG-(DEFAULT|AVISO|RESUMEN)\]' "$T/mal.log" | sort -u | sed 's/^/      /'
if [ "$fallos" = 0 ]; then echo "[CONFIG-RESUMEN-TEST] $COMP: RESULTADO PASA"; exit 0; fi
echo "[CONFIG-RESUMEN-TEST] $COMP: RESULTADO FALLA ($fallos)"; tail -15 "$T/mal.log"
exit 1
