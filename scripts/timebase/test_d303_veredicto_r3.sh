#!/usr/bin/env bash
# [REINICIO-R3-CONTADOR-D347] test del R3 (modo antes) de d303_veredicto_reinicio.sh con logs fabricados.
# Cada caso escribe tiempos.txt, ml-detector.log, sniffer.log y firewall-agent.log minimos (los mismos formatos que
# escriben el ml-detector y el firewall) y comprueba el codigo de salida y la linea del R3. Caso 1 = DAY347: 84 marcas
# tras el reinicio, 28 por periodo, y solo 10 lineas ALERTA_PROTEGIDO por periodo (el tope): el R3 de DAY327 fallaba.
# Uso: bash test_d303_veredicto_r3.sh [VEREDICTO]   (por defecto, el d303_veredicto_reinicio.sh de esta carpeta)
set -u
export LC_ALL=C
V=${1:-$(dirname "$0")/d303_veredicto_reinicio.sh}
[ -f "$V" ] || { echo "no existe $V"; exit 2; }
TMP=$(mktemp -d) || exit 2
trap 'rm -rf "$TMP"' EXIT
total=0; bien=0

# fabrica CASO ESPERA ML_DESPUES FW_PERIODOS [opciones]
#   ESPERA: segundos entre sniffer_parado y corte ("" = sin marca corte)
#   ML_DESPUES: marcas del ml-detector tras el corte
#   FW_PERIODOS: "a1,d1 a2,d2 ..." alertas protegidas y lineas de detalle de cada periodo tras la frontera
#   opciones (entorno): INICIO_ATAQUE=1, SIN_FRONTERA=1, COLA_DETALLE=N (lineas ALERTA_PROTEGIDO tras el ultimo resumen)
fabrica() {
  local d=$TMP/$1 espera=$2 mld=$3 periodos=$4 p a det i total_drop alertas
  mkdir -p "$d"
  {
    echo "modo antes"
    echo "sniffer_parado 1000.0"
    [ -n "$espera" ] && echo "corte $((1000 + espera)).0"
    echo "linea_ml_parado 3"
    echo "linea_fw_parado 6"
  } > "$d/tiempos.txt"
  {
    echo "[2026-12-05 14:05:06.619] [ml-detector] [warning] [DDOS-V2] bajo_presion=700 ataque=600 en los últimos 10 s (k_ratio=3)"
    echo "[2026-12-05 14:05:16.620] [ml-detector] [warning] [DDOS-V2] bajo_presion=290 ataque=249 en los últimos 10 s (k_ratio=3)"
    echo "[2026-12-05 14:05:36.539] [ml-detector] [info] linea de relleno"
    [ "$mld" -gt 0 ] && echo "[2026-12-05 14:07:46.635] [ml-detector] [warning] [DDOS-V2] bajo_presion=$mld ataque=$mld en los últimos 10 s (k_ratio=3)"
  } > "$d/ml-detector.log"
  printf '%s\n' "[DDOS-ESTADO] sin estado previo en /x: frio" "[Signal] Terminated (15)" "[DDOS-ESTADO] sin estado previo en /x: frio" > "$d/sniffer.log"
  alertas=8
  total_drop=$((600 + 249 - 9))
  {
    echo "[SOMBRA-DDOS] política por víctima ACTIVA: m=5 k=3 n=5 hold_windows=30 resumen_s=10 lag_max_valid_s=600 anomalias_detalle_max=10 seq_ventana=4096 (solo registra, no bloquea)"
    echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=900 flujo=900 final_decision DROP=$total_drop ALLOW=60 otro_o_vacio=0"
    echo "[SOMBRA-DDOS] protegidos: alertas=$alertas dmz=0 intranet=0 externos_criticos=0 infraestructura=$alertas manifiesto=version 1"
    echo "[SOMBRA-DDOS] aislados: drop=0 victimas=0 detalle_omitido=0 drop_pendientes_fuera=0 drop_pendientes_episodio=840"
    echo "[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=192.168.100.12 categoria=infraestructura victima=192.168.100.1 proto=17 ts_s=6727 (no se bloquea)"
    echo "linea 6: aqui se marca linea_fw_parado"
    if [ -z "${SIN_FRONTERA:-}" ]; then
      echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=634 flujo=634 final_decision DROP=9 ALLOW=625 otro_o_vacio=0"
      alertas=9
      echo "[SOMBRA-DDOS] protegidos: alertas=$alertas dmz=0 intranet=0 externos_criticos=0 infraestructura=$alertas manifiesto=version 1"
      echo "[SOMBRA-DDOS] aislados: drop=0 victimas=0 detalle_omitido=0 drop_pendientes_fuera=0 drop_pendientes_episodio=840"
    fi
    echo "[SOMBRA-DDOS] FIN victima=192.168.100.1 proto=17 inicio_s=6588 fin_s=6758 eventos_drop=840"
    [ -n "${INICIO_ATAQUE:-}" ] && echo "[SOMBRA-DDOS] INICIO victima=192.168.100.1 proto=17 inicio_s=6800 eventos_drop=5"
    for p in $periodos; do
      a=${p%,*}; det=${p#*,}
      for i in $(seq 1 "$det"); do
        echo "[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=192.168.100.12 categoria=infraestructura victima=192.168.100.1 proto=6 ts_s=6900 (no se bloquea)"
      done
      alertas=$((alertas + a))
      echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=2000 flujo=2000 final_decision DROP=$a ALLOW=1900 otro_o_vacio=0"
      echo "[SOMBRA-DDOS] protegidos: alertas=$alertas dmz=0 intranet=0 externos_criticos=0 infraestructura=$alertas manifiesto=version 1"
      echo "[SOMBRA-DDOS] aislados: drop=0 victimas=0 detalle_omitido=0 drop_pendientes_fuera=0 drop_pendientes_episodio=0"
    done
    for i in $(seq 1 "${COLA_DETALLE:-0}"); do
      echo "[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=192.168.100.12 categoria=infraestructura victima=192.168.100.1 proto=6 ts_s=7100 (no se bloquea)"
    done
  } > "$d/firewall-agent.log"
}

# caso NOMBRE R3_ESPERADO(PASA|FALLA) TEXTO_ESPERADO_EN_LA_LINEA_R3 [RC_ESPERADO_DEL_VEREDICTO]
# Se juzga la linea del R3; el codigo de salida del veredicto entero solo si se da (R1 tambien mira la cola).
caso() {
  local n=$1 r3=$2 txt=$3 rc_esp=${4:-} out rc pat
  total=$((total + 1))
  out=$(bash "$V" antes "$TMP/$n" 2>&1); rc=$?
  if [ "$r3" = PASA ]; then pat='[VEREDICTO] PASA  R3 marcado'; else pat='[VEREDICTO] FALLA R3 marcado'; fi
  if printf '%s\n' "$out" | grep -F -- "$pat" | grep -q -F -- "$txt" && { [ -z "$rc_esp" ] || [ "$rc" -eq "$rc_esp" ]; }; then
    bien=$((bien + 1)); echo "PASA  $n (R3 $r3, rc=$rc)"
  else
    echo "FALLA $n: rc=$rc${rc_esp:+ (esperado $rc_esp)}, se buscaba un R3 $r3 con: $txt"
    printf '%s\n' "$out" | grep -e 'R3' -e 'R1' -e 'AVISO' | sed 's/^/      /'
  fi
}

fabrica d347_tope 15 84 "28,10 28,10 28,10";              caso d347_tope PASA "84 marcas, todas explicadas" 0
fabrica bajo_tope 15 4 "4,4";                              caso bajo_tope PASA "4 marcas, todas explicadas" 0
fabrica sin_marca_corte "" 84 "28,10 28,10 28,10";        caso sin_marca_corte PASA "84 marcas, todas explicadas" 0
fabrica espera_corta 5 84 "28,10 28,10 28,10";            caso espera_corta FALLA "corte - sniffer_parado = 5.0 s < 10 s" 1
INICIO_ATAQUE=1 fabrica ataque_tras_corte 15 84 "28,10 28,10 28,10"; caso ataque_tras_corte FALLA "tiene 1 INICIO" 1
fabrica una_de_mas 15 85 "28,10 28,10 28,10";             caso una_de_mas FALLA "protegidas 84 + aislados 0 = 84"
SIN_FRONTERA=1 fabrica sin_frontera 15 0 "";              caso sin_frontera FALLA "sin frontera" 1
COLA_DETALLE=10 fabrica cola_topada 15 94 "28,10 28,10 28,10"; caso cola_topada FALLA "10 lineas ALERTA_PROTEGIDO tras el ultimo resumen = el tope 10" 1
COLA_DETALLE=3 fabrica cola_corta 15 87 "28,10 28,10 28,10";   caso cola_corta PASA "87 marcas, todas explicadas"

echo "test_d303_veredicto_r3: $bien/$total casos"
[ "$bien" -eq "$total" ]
