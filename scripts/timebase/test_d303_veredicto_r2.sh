#!/usr/bin/env bash
# [REINICIO-R2-VICTIMA-D357] test del R2 (modos ordenada y kill9) de d303_veredicto_reinicio.sh con logs fabricados,
# con los formatos que escribe ddos_victim_board.hpp, y de que d300_reinicio_e2e.sh copia el CSV cuando debe.
# El caso dos_bajo_presion es DAY357: 11 victimas, 2 bajo presion, bien restauradas; el R2 de antes fallaba.
# [DDOS-MEMORIA-D371] La cabecera y las columnas del CSV fabricado se leen de ddos_victim_board.hpp, no se copian aqui: si el
# sniffer cambia el formato, el caso una falla aqui (minutos) y no en lab-e2e (horas), como paso en DAY371 con la columna silencio.
# Uso: bash test_d303_veredicto_r2.sh [VEREDICTO] [E2E] [HPP]   (por defecto, los de este repo)
set -u
export LC_ALL=C
AQUI=$(dirname "$0")
V=${1:-$AQUI/d303_veredicto_reinicio.sh}
E=${2:-$AQUI/d300_reinicio_e2e.sh}
H=${3:-$AQUI/../../sniffer/include/ddos_victim_board.hpp}
for f in "$V" "$E" "$H"; do [ -f "$f" ] || { echo "no existe $f"; exit 2; }; done
TMP=$(mktemp -d) || exit 2
trap 'rm -rf "$TMP"' EXIT
constante() { sed -n "s/.*constexpr const char\* $1 = \"\([^\"]*\)\".*/\1/p" "$H"; }
CAB=$(constante kEstadoCabecera); COL=$(constante kEstadoColumnas)
[ -n "$CAB" ] && [ -n "$COL" ] || { echo "no se leen kEstadoCabecera y kEstadoColumnas en $H"; exit 2; }
total=0; bien=0
NTP=3232261121,17,10.5,500   # 192.168.100.1 UDP, la victima del ataque (sin las columnas bajo_presion y silencio)
TCP=3232261121,6,1.0,400     # 192.168.100.1 TCP
MGR=3232261132,6,30.25,900   # 192.168.100.12 TCP

# fabrica CASO VOLCADO RESTAURADAS FILA... ; VOLCADO y RESTAURADAS: "N B", "" = sin esa linea, "partida" = linea cortada
#   FILA: fila del CSV copiado (se le anade silencio=5); sin filas = sin copia. Entorno: CABECERA=N (filas= de la cabecera),
#   SIN_PREVIO=N, COLUMNAS=... (otras columnas), COLA=... (lo que se anade a cada fila)
fabrica() {
  local d=$TMP/$1 vol=$2 res=$3 f; shift 3
  mkdir -p "$d"
  printf '%s\n' "modo x" "sniffer_parado 1000.0" "corte 1015.0" "linea_ml_parado 1" "linea_fw_parado 1" > "$d/tiempos.txt"
  printf '%s\n' "[ml-detector] [warning] [DDOS-V2] bajo_presion=700 ataque=600 en los últimos 10 s (k_ratio=3)" \
    "[ml-detector] [warning] [DDOS-V2] bajo_presion=800 ataque=700 en los últimos 10 s (k_ratio=3)" > "$d/ml-detector.log"
  # la linea 1 es el corte (linea_fw_parado 1): el INICIO del primer episodio va antes y su FIN, despues, como en DAY371
  local at="victima=${VICTIMA:-192.168.100.1} proto=${PROTO_ATAQUE:-17}"
  {
    if [ "${ANTES-600}" ]; then echo "[SOMBRA-DDOS] INICIO $at inicio_s=100 eventos_drop=5"; else echo "[SOMBRA-DDOS] otra linea"; fi
    [ -z "${ANTES-600}" ] || echo "[SOMBRA-DDOS] FIN $at inicio_s=100 fin_s=270 eventos_drop=${ANTES-600}"
    [ -z "${DESPUES-700}" ] || { echo "[SOMBRA-DDOS] INICIO $at inicio_s=300 eventos_drop=5"
      echo "[SOMBRA-DDOS] FIN $at inicio_s=300 fin_s=490 eventos_drop=${DESPUES-700}"; }
    echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=1500 flujo=1500 final_decision DROP=1300 ALLOW=200 otro_o_vacio=0"
  } > "$d/firewall-agent.log"
  {
    for f in $(seq 1 "${SIN_PREVIO:-1}"); do echo "[DDOS-ESTADO] sin estado previo en /x.csv: todas las victimas arrancan en frio"; done
    echo "[DDOS-ESTADO] primer volcado: 10 victimas en /x.csv (cada 60 ventanas)"
    case "$vol" in "") ;; partida) echo "[DDOS-ESTADO] volcado de parada: 11 victimas (";;
      *) echo "[DDOS-ESTADO] volcado de parada: ${vol% *} victimas (${vol#* } bajo presion) en /x.csv";; esac
    case "$res" in "") ;; partida) echo "[DDOS-ESTADO] restauradas 11 victimas (";;
      *) echo "[DDOS-ESTADO] restauradas ${res% *} victimas (${res#* } bajo presion) de /x.csv, volcado de hace 49 s";; esac
    echo "[DDOS-ESTADO] volcado de parada: 11 victimas (0 bajo presion) en /x.csv"
  } > "$d/sniffer.log"
  [ $# -eq 0 ] && return 0
  { echo "$CAB"; echo "volcado_wall_ns=1797369866000000000 interval_ms=1000 filas=${CABECERA:-$#}"
    echo "${COLUMNAS:-$COL}"; printf "%s${COLA-,5}\n" "$@"; } > "$d/ddos_victim_estado_parada.csv"
}

# caso NOMBRE MODO PASA|FALLA TEXTO : codigo de salida del veredicto, linea del R2 (o la de CRIT) y un texto en la salida
caso() {
  local n=$1 m=$2 r=$3 txt=$4 out rc esp=0 c=${CRIT:-R2}; local pat="[VEREDICTO] PASA  $c "
  total=$((total + 1))
  [ "$r" = FALLA ] && { esp=1; pat="[VEREDICTO] FALLA $c "; }
  out=$(bash "$V" "$m" "$TMP/$n" 2>&1); rc=$?
  if [ "$rc" -eq "$esp" ] && printf '%s\n' "$out" | grep -q -F -- "$pat" && printf '%s\n' "$out" | grep -q -F -- "$txt"; then
    bien=$((bien + 1)); echo "PASA  $n ($m, $c $r)"
  else
    echo "FALLA $n ($m): rc=$rc (esperado $esp), se buscaba un $c $r y: $txt"; printf '%s\n' "$out" | sed 's/^/      /'
  fi
}

fabrica una "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0;              caso una ordenada PASA "csv_parado=3/1"
fabrica dos_bajo_presion "3 2" "3 2" $NTP,1 $TCP,1 $MGR,0; caso dos_bajo_presion ordenada PASA "otra victima bajo presion al parar: 192.168.100.1 proto=6"
fabrica k_dos "" "3 2" $NTP,1 $TCP,0 $MGR,1;               caso k_dos kill9 PASA "otra victima bajo presion al parar: 192.168.100.12 proto=6"
fabrica otra_victima "3 1" "3 1" $NTP,0 $TCP,1 $MGR,0;     caso otra_victima ordenada FALLA "bajo presion en el csv=0"
fabrica k_otra_victima "" "3 1" $NTP,0 $TCP,1 $MGR,0;      caso k_otra_victima kill9 FALLA "bajo presion en el csv=0"
fabrica pierde_presion "3 2" "3 1" $NTP,1 $TCP,1 $MGR,0;   caso pierde_presion ordenada FALLA "csv_parado=3/2 restauradas=3/1"
fabrica pierde_victimas "3 1" "2 1" $NTP,1 $TCP,0 $MGR,0;  caso pierde_victimas ordenada FALLA "csv_parado=3/1 restauradas=2/1"
fabrica k_pierde "" "3 0" $NTP,1 $TCP,0 $MGR,0;            caso k_pierde kill9 FALLA "csv_parado=3/1 restauradas=3/0"
fabrica volcado_distinto "3 2" "3 1" $NTP,1 $TCP,0 $MGR,0; caso volcado_distinto ordenada FALLA "volcado_de_parada=3/2 csv_parado=3/1"
fabrica sin_copia "3 1" "3 1";                             caso sin_copia ordenada FALLA "csv_parado=falta"
CABECERA=4 fabrica copia_corta "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso copia_corta ordenada FALLA "csv_parado=incompleto"
fabrica linea_partida "3 1" partida $NTP,1 $TCP,0 $MGR,0;  caso linea_partida ordenada FALLA "restauradas=ilegible"
fabrica no_restaura "3 1" "" $NTP,1 $TCP,0 $MGR,0;         caso no_restaura ordenada FALLA "restauradas=0"
SIN_PREVIO=2 fabrica en_frio "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso en_frio ordenada FALLA "sin_estado_previo=2"
fabrica k_con_volcado "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0;    caso k_con_volcado kill9 FALLA "volcados_antes_de_restaurar=1"
fabrica sin_volcado "" "3 1" $NTP,1 $TCP,0 $MGR,0;         caso sin_volcado ordenada FALLA "volcados_antes_de_restaurar=0"
COLUMNAS=dst_ip,proto,ewma,seen,bajo_presion COLA="" fabrica sin_silencio "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso sin_silencio ordenada PASA "csv_parado=3/1"
COLA="" fabrica fila_corta "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso fila_corta ordenada FALLA "csv_parado=incompleto"
COLA=,1 fabrica silencio_1 "3 1" "3 1" $NTP,0 $TCP,1 $MGR,0; caso silencio_1 ordenada FALLA "bajo presion en el csv=0"

# [REINICIO-R3-ATAQUE-D372] el R3 de ordenada y kill9 cuenta los episodios del ataque, no todas las marcas (aqui, 600 y 700)
R3="$NTP,1 $TCP,0 $MGR,0"
fabrica r3_bien "3 1" "3 1" $R3;                           CRIT=R3 caso r3_bien ordenada PASA "antes=600 en 1 episodio(s), despues=700 en 1, razon=1.167"
fabrica r3_k_bien "" "3 1" $R3;                            CRIT=R3 caso r3_k_bien kill9 PASA "razon=1.167"
ANTES="" DESPUES="" fabrica r3_aceptado "3 1" "3 1" $R3;   CRIT=R3 caso r3_aceptado ordenada FALLA "el ataque no se marco antes del corte"
VICTIMA=192.168.100.12 fabrica r3_otra "3 1" "3 1" $R3;    CRIT=R3 caso r3_otra ordenada FALLA "antes=0 en 0 episodio(s)"
PROTO_ATAQUE=6 fabrica r3_tcp "3 1" "3 1" $R3;             CRIT=R3 caso r3_tcp ordenada FALLA "antes=0 en 0 episodio(s)"
DESPUES="" fabrica r3_no_vuelve "3 1" "3 1" $R3;           CRIT=R3 caso r3_no_vuelve ordenada FALLA "despues=0 en 0"
DESPUES=299 fabrica r3_poco "3 1" "3 1" $R3;               CRIT=R3 caso r3_poco ordenada FALLA "el estado no se restauro"
DESPUES=300 fabrica r3_justo "3 1" "3 1" $R3;              CRIT=R3 caso r3_justo ordenada PASA "razon=0.500"
fabrica r3_sin_corte "3 1" "3 1" $R3; sed -i '/linea_fw_parado/d' "$TMP/r3_sin_corte/tiempos.txt"
CRIT=R3 caso r3_sin_corte ordenada FALLA "sin linea_fw_parado"

# el E2E: borra la copia vieja al empezar y copia con el sniffer parado, antes de volver a arrancarlo
total=$((total + 1))
if awk '/^marca sniffer_parado$/ { p = NR } /^make sniffer-start / { s = NR }
    /sudo rm -f \$CSV \$COPIA / { if (!p) b = NR } /sudo cp \$CSV \$COPIA / { if (p && !s) c = NR }
    END { exit !(b && p && c && s) }' "$E"; then bien=$((bien + 1)); echo "PASA  e2e_copia (borra la vieja y copia con el sniffer parado)"
else echo "FALLA e2e_copia: $E no borra la copia vieja al empezar, o no copia el CSV entre sniffer_parado y sniffer-start"; fi

echo "test_d303_veredicto_r2: $bien/$total casos"
[ "$bien" -eq "$total" ]
