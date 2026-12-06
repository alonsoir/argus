#!/usr/bin/env bash
# DAY303 [ARGUS-VEREDICTO-D303]: veredicto PASA/FALLA del E2E del reinicio del sniffer (d300_reinicio_e2e.sh).
# Criterios del DISENO (decision de Alonso DAY303: EMECAS estricto y determinista), no de tiempos:
#  R1 identidad: marcados del ml-detector (suma de ataque= en [DDOS-V2]) = DROP de los resumenes del firewall
#     ([SOMBRA-DDOS] resumen: DROP=), diferencia 0. Transporte sin perdidas. DAY300: 19967=19967, 19864=19864.
#  R2 restauracion, segun el modo:
#     antes:    2 x "sin estado previo" (arranque + reinicio con CSV borrado) y 0 "restauradas"
#     ordenada: 1 x "sin estado previo", 1 x "restauradas ... (1 bajo presion)", y antes de ella un
#               "volcado de parada ... (1 bajo presion)"
#     kill9:    1 x "sin estado previo", 1 x "restauradas ... (1 bajo presion)", y NINGUN "volcado de parada"
#               antes de ella (restaura del volcado periodico; el volcado del pipeline-stop final va despues)
#  R3 marcado tras el reinicio:
#     antes:    0 marcados DEL ATAQUE despues del corte (70 pps < abs_pps=200: en frio el ataque se aprende como
#               base). [REINICIO-R3-FLUJO-D322] Medido DAY322 en EMECAS+++: 3 marcas tras el reinicio que no eran del
#               ataque sino dos AISLADO de 192.168.100.12 (manager de Wazuh) -> .1 por TCP (ratio 3,19 >= k_in), sin
#               episodio ni bloqueo; el R3 viejo contaba TODAS las marcas y fallo. Ahora, en el log del firewall tras
#               linea_fw_parado: 0 INICIO y 0 eventos AISLADO del flujo del ataque (victima 192.168.100.1 proto 17),
#               y las marcas del ml-detector tras el corte = eventos AISLADO de los demas flujos (todas explicadas).
#               Los demas flujos salen como dato (no decide). Los FIN no cuentan: el del episodio del ataque, empezado
#               antes del reinicio, puede imprimirse despues del corte con los eventos de antes.
#               [REINICIO-R3-PROTEGIDO-D327] Medido DAY327 en EMECAS+++: 4 marcas tres minutos despues del reinicio
#               y ningun AISLADO; el R3 de DAY322 fallo. Una marca cuyo ORIGEN esta en el manifiesto de protegidos
#               (desde DAY323 los sensores y desde DAY324 los nodos de control son infraestructura) no entra en
#               episodio ni en AISLADO: el firewall escribe [SOMBRA-DDOS] ALERTA_PROTEGIDO y no bloquea
#               (zmq_subscriber.cpp, [PROTEGIDOS-D300]). Tambien esta explicada: marcas del ml-detector tras el
#               corte = eventos AISLADO de los demas flujos + lineas ALERTA_PROTEGIDO tras linea_fw_parado.
#               [REINICIO-R3-CONTADOR-D347] Medido DAY347 en EMECAS+++: 84 marcas tras el reinicio, todas de origen
#               protegido (.12 -> .1, 28 por minuto), y el R3 de DAY327 fallo con 30: el firewall solo detalla
#               anomalias_detalle_max (10) lineas ALERTA_PROTEGIDO y AISLADO por periodo de resumen; el resto solo
#               suma en sus contadores ([SOMBRA-DDOS] protegidos: alertas= acumulado; aislados: drop= del periodo).
#               Ahora se cuenta con los CONTADORES. La frontera es el primer resumen tras linea_fw_parado: el
#               firewall escribe el resumen al llegar un evento si han pasado resumen_s, y antes de sumar ese evento,
#               asi que con el sniffer parado mas de resumen_s el primer evento tras el arranque lo dispara y su
#               protegidos: alertas= es el total de antes del corte. Despues del corte: protegidas = ultima alertas=
#               - la de la frontera + lineas ALERTA_PROTEGIDO tras el ultimo resumen; aislados = suma de aislados:
#               drop= posteriores a la frontera - drop_pendientes_fuera de la frontera (DROP de antes que salen
#               despues como AISLADO) + eventos_drop de las lineas AISLADO tras el ultimo resumen. Si el detalle
#               pudo quedar topado donde hace falta (detalle_omitido > 0 tras la frontera, o tantas lineas como el
#               tope tras el ultimo resumen), el R3 dice que no se puede determinar y FALLA. d300_reinicio_e2e.sh
#               espera ESPERA_CORTE_S con el sniffer parado antes de marcar el corte (marca corte); el veredicto
#               comprueba que corte - sniffer_parado >= resumen_s del firewall y >= el periodo de los resumenes
#               [DDOS-V2] del ml-detector, y si no, FALLA. DAY347 con este R3: 8511 antes y 84 despues, exactos.
#     ordenada/kill9: marcados_despues >= 0,5 x marcados_antes. Frontera entre los dos regimenes posibles:
#               con estado ~1,2-1,3 (DAY300: 1,305 y 1,236), sin estado 0. La banda 1,15-1,40 se imprime
#               como dato y NO decide (depende de lo que tarde vagrant ssh en parar el sniffer).
# Corte: linea del ml-detector.log con el sniffer YA parado (linea_ml_parado; si falta, linea_ml_reinicio).
# Uso (Mac o defender): bash d303_veredicto_reinicio.sh antes|ordenada|kill9 DIRECTORIO_CORRIDA ; rc 0 = PASA
set -u
export LC_ALL=C
MODO=${1:?modo: antes|ordenada|kill9}
D=${2:?directorio de la corrida}
case "$MODO" in antes|ordenada|kill9) ;; *) echo "[VEREDICTO] modo invalido: $MODO"; exit 2;; esac
T=$D/tiempos.txt; M=$D/ml-detector.log; S=$D/sniffer.log; F=$D/firewall-agent.log
for f in "$T" "$M" "$S" "$F"; do
  [ -s "$f" ] || { echo "[VEREDICTO] FALLA: falta o esta vacio $f"; exit 1; }
done
fallos=0
ok() { echo "[VEREDICTO] PASA  $*"; }
ko() { echo "[VEREDICTO] FALLA $*"; fallos=$((fallos + 1)); }

L=$(awk '$1=="linea_ml_parado"{print $2}' "$T" | tail -n 1)
if [ -z "$L" ]; then
  L=$(awk '$1=="linea_ml_reinicio"{print $2}' "$T" | tail -n 1)
  echo "[VEREDICTO] AVISO: sin linea_ml_parado, corte en linea_ml_reinicio"
fi
[ -n "$L" ] || { echo "[VEREDICTO] FALLA: sin linea de corte en $T"; exit 1; }
echo "[VEREDICTO] modo=$MODO corrida=$D corte_ml=$L"
# [REINICIO-R3-FLUJO-D322] flujo del ataque de d300_reinicio_client.sh (reflexion NTP y base DNS/NTP: UDP a .1)
VICT=192.168.100.1; PROTO=17
LF=$(awk '$1=="linea_fw_parado"{print $2}' "$T" | tail -n 1)

set -- $(awk -v L="$L" '/\[DDOS-V2\] bajo_presion=/ {
    t = 0
    for (i = 1; i <= NF; i++) if ($i ~ /^ataque=/) { split($i, b, "="); t = b[2] + 0 }
    if (NR <= L) a += t; else d += t
  } END { printf "%d %d\n", a, d }' "$M")
MA=$1; MD=$2
FWD=$(awk '/\[SOMBRA-DDOS\] resumen:/ { for (i = 1; i <= NF; i++) if ($i ~ /^DROP=/) { split($i, a, "="); s += a[2] } }
  END { printf "%d\n", s }' "$F")

# R1
if [ $((MA + MD)) -eq "$FWD" ]; then ok "R1 identidad: ml marcados $MA+$MD=$((MA + MD)) = firewall DROP_resumenes $FWD"
else ko "R1 identidad: ml marcados $((MA + MD)) != firewall DROP_resumenes $FWD (diferencia $((MA + MD - FWD)))"; fi

# R2
set -- $(awk '
  /\[DDOS-ESTADO\] sin estado previo/ { nsin++ }
  /\[DDOS-ESTADO\] restauradas / { res++; if ($0 ~ /\(1 bajo presion\)/) res1++; if (!lr) lr = NR }
  /\[DDOS-ESTADO\] volcado de parada/ { if (!lr) { vb++; if ($0 ~ /\(1 bajo presion\)/) vb1++ } }
  END { printf "%d %d %d %d %d\n", nsin, res, res1, vb, vb1 }' "$S")
# (nsin, no sin: en awk sin() es la funcion seno)
SIN=$1; RES=$2; RES1=$3; VB=$4; VB1=$5
R2="sin_estado_previo=$SIN restauradas=$RES (1_bajo_presion=$RES1) volcados_antes_de_restaurar=$VB (1_bajo_presion=$VB1)"
case "$MODO" in
  antes)    if [ "$SIN" -eq 2 ] && [ "$RES" -eq 0 ]; then ok "R2 restauracion: $R2"; else ko "R2 restauracion (esperado 2 sin estado previo y 0 restauradas): $R2"; fi ;;
  ordenada) if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$RES1" -eq 1 ] && [ "$VB1" -ge 1 ]; then ok "R2 restauracion: $R2"
            else ko "R2 restauracion (esperado 1 sin estado, 1 restauradas con 1 bajo presion tras un volcado de parada con 1 bajo presion): $R2"; fi ;;
  kill9)    if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$RES1" -eq 1 ] && [ "$VB" -eq 0 ]; then ok "R2 restauracion: $R2"
            else ko "R2 restauracion (esperado 1 sin estado, 1 restauradas con 1 bajo presion y 0 volcados de parada antes): $R2"; fi ;;
esac

# R3
RAZON=$(awk -v a="$MA" -v d="$MD" 'BEGIN { if (a > 0) printf "%.3f", d / a; else print "n/a" }')
case "$MODO" in
  antes)
    if ! [[ "$LF" =~ ^[0-9]+$ ]]; then
      ko "R3 marcado: sin linea_fw_parado en $T (corrida anterior a DAY322: no se puede separar el ataque de los demas flujos)"
    else
      set -- $(awk -v L="$LF" -v V="$VICT" -v P="$PROTO" 'NR > L && /\[SOMBRA-DDOS\] (INICIO|AISLADO) / {
          v = ""; p = ""; e = 0
          for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "victima") v = a[2]; if (a[1] == "proto") p = a[2]; if (a[1] == "eventos_drop") e = a[2] + 0 }
          ini = ($0 ~ /\[SOMBRA-DDOS\] INICIO /)
          if (v == V && p == P) { if (ini) ai++; else aa += e } else if (!ini) aj += e }
        END { printf "%d %d %d\n", ai, aa, aj }' "$F")
      AI=${1:-0}; AA=${2:-0}; AJ=${3:-0}
      # [REINICIO-R3-CONTADOR-D347] las marcas tras el corte, con los contadores del firewall (no con las lineas de
      # detalle, topadas a anomalias_detalle_max por periodo). AJ (lineas AISLADO de otros flujos) queda como dato.
      set -- $(awk -v L="$LF" '
        /\[SOMBRA-DDOS\] pol.*resumen_s=/ { for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "resumen_s") rs = a[2] + 0; if (a[1] == "anomalias_detalle_max") cap = a[2] + 0 } }
        NR > L && /\[SOMBRA-DDOS\] protegidos: / { for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "alertas") v = a[2] + 0 }
          if (!lbp) { lbp = NR; pini = v } plast = v; nrp = NR }
        NR > L && /\[SOMBRA-DDOS\] aislados: / { d = 0; om = 0; pf = 0
          for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "drop") d = a[2] + 0; if (a[1] == "detalle_omitido") om = a[2] + 0
            if (a[1] == "drop_pendientes_fuera") pf = a[2] + 0 }
          if (!lba) { lba = NR; dpf = pf } else { aisl += d; omit += om } nra = NR }
        NR > L && /\[SOMBRA-DDOS\] ALERTA_PROTEGIDO / { nap++; ap_nr[nap] = NR }
        NR > L && /\[SOMBRA-DDOS\] AISLADO / { e = 0
          for (i = 1; i <= NF; i++) { split($i, a, "="); if (a[1] == "eventos_drop") e = a[2] + 0 }
          nal++; al_nr[nal] = NR; al_e[nal] = e }
        END {
          tap = 0; for (i = 1; i <= nap; i++) if (ap_nr[i] > nrp) tap++
          taj = 0; tajn = 0; for (i = 1; i <= nal; i++) if (al_nr[i] > nra) { taj += al_e[i]; tajn++ }
          printf "%d %d %d %d %d %d %d %d %d %d %d %d\n", (lbp ? 1 : 0), (lba ? 1 : 0), rs, cap, pini, plast, tap,
                 aisl, dpf, omit, taj, tajn }' "$F")
      HAYP=$1; HAYA=$2; RS=$3; CAP=$4; PINI=$5; PLAST=$6; TAP=$7; AISL=$8; DPF=$9; OMIT=${10}; TAJ=${11}; TAJN=${12}
      # periodo de los resumenes [DDOS-V2] del ml-detector: los segundos que el propio ml-detector dice ("en los
      # ultimos N s"); kSummaryInterval esta fijado en el codigo (zmq_handler.cpp), no en su JSON
      MLI=$(awk '/\[DDOS-V2\] bajo_presion=/ { for (i = 1; i < NF; i++) if ($i == "ultimos" || $i ~ /^[^ ]*ltimos$/) {
          n = $(i + 1) + 0; if (n > m) m = n } } END { printf "%d\n", m }' "$M")
      T0=$(awk '$1=="sniffer_parado"{print $2}' "$T" | tail -n 1)
      TC=$(awk '$1=="corte"{print $2}' "$T" | tail -n 1)
      ESP=$(awk -v a="$T0" -v b="$TC" 'BEGIN { if (a != "" && b != "") printf "%.1f", b - a; else print "" }')
      AP=$((PLAST - PINI + TAP)); AJT=$((AISL - DPF + TAJ))
      R3D="frontera protegidos alertas=$PINI, ultima=$PLAST, ALERTA_PROTEGIDO tras el ultimo resumen=$TAP; aislados tras la frontera drop=$AISL - pendientes_fuera=$DPF + AISLADO tras el ultimo resumen=$TAJ; detalle_omitido=$OMIT; tope=$CAP"
      INDET=""
      [ "$HAYP" -eq 1 ] && [ "$HAYA" -eq 1 ] || INDET="no hay resumen del firewall tras linea_fw_parado (sin frontera)"
      [ -n "$INDET" ] || [ "$RS" -gt 0 ] || INDET="no se lee resumen_s en el log del firewall"
      [ -n "$INDET" ] || [ "$OMIT" -eq 0 ] || INDET="detalle de AISLADO omitido tras la frontera ($OMIT): no se puede separar el flujo del ataque"
      [ -n "$INDET" ] || [ "$TAP" -lt "$CAP" ] || INDET="$TAP lineas ALERTA_PROTEGIDO tras el ultimo resumen = el tope $CAP: pudo haber mas sin detalle"
      [ -n "$INDET" ] || [ "$TAJN" -lt "$CAP" ] || INDET="$TAJN lineas AISLADO tras el ultimo resumen = el tope $CAP: pudo haber mas sin detalle"
      if [ -z "$INDET" ]; then
        if [ -z "$ESP" ]; then
          echo "[VEREDICTO] AVISO: sin marca corte en $T (corrida anterior a DAY347): la espera con el sniffer parado no se comprueba"
        else
          LIM=$RS; [ "$MLI" -gt "$LIM" ] && LIM=$MLI
          awk -v e="$ESP" -v l="$LIM" 'BEGIN { exit !(e >= l) }' \
            || INDET="corte - sniffer_parado = $ESP s < $LIM s (max de resumen_s=$RS del firewall y del periodo [DDOS-V2]=$MLI s del ml-detector): el corte no separa antes y despues"
        fi
      fi
      if [ -n "$INDET" ]; then
        ko "R3 marcado: no se puede determinar: $INDET; $R3D"
      elif [ "$AI" -eq 0 ] && [ "$AA" -eq 0 ] && [ "$MD" -eq $((AJT + AP)) ]; then
        ok "R3 marcado: antes=$MA; tras el reinicio 0 del ataque ($VICT proto $PROTO, en frio) y $MD marcas, todas explicadas por los contadores del firewall: $AP de origen protegido + $AJT aislados ($R3D)"
      else
        ko "R3 marcado: tras el reinicio el ataque ($VICT proto $PROTO) tiene $AI INICIO y $AA eventos aislados (esperado 0 y 0); marcas del ml-detector $MD, contadores del firewall: protegidas $AP + aislados $AJT = $((AP + AJT)) (tienen que ser iguales); antes=$MA; $R3D"
      fi
      echo "[VEREDICTO] dato (no decide): lineas AISLADO de otros flujos tras el corte: $AJ eventos; espera con el sniffer parado ${ESP:-?} s"
      awk -v L="$LF" 'NR > L && /\[SOMBRA-DDOS\] ALERTA_PROTEGIDO / {
          o = ""; c = ""; v = ""; p = ""
          for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "origen") o = a[2]; if (a[1] == "categoria") c = a[2]; if (a[1] == "victima") v = a[2]; if (a[1] == "proto") p = a[2] }
          n[o " categoria=" c " victima=" v " proto=" p]++ }
        END { for (k in n) printf "[VEREDICTO] dato (no decide): tras el reinicio, %d lineas ALERTA_PROTEGIDO (detalle, topado por periodo) origen=%s\n", n[k], k }' "$F"
      awk -v L="$LF" -v V="$VICT" -v P="$PROTO" 'NR > L && /\[SOMBRA-DDOS\] AISLADO / {
          v = ""; p = ""; e = ""; o = ""
          for (i = 1; i <= NF; i++) { split($i, a, "=")
            if (a[1] == "victima") v = a[2]; if (a[1] == "proto") p = a[2]; if (a[1] == "eventos_drop") e = a[2]
            if (a[1] == "origenes") o = substr($i, 10) }
          if (!(v == V && p == P)) printf "[VEREDICTO] dato (no decide): tras el reinicio, aislado de otro flujo victima=%s proto=%s eventos_drop=%s origenes=%s\n", v, p, e, o }' "$F"
    fi ;;
  *)     if [ "$MA" -gt 0 ] && [ $((2 * MD)) -ge "$MA" ]; then ok "R3 marcado: antes=$MA despues=$MD razon=$RAZON (frontera 0,5)"
         else ko "R3 marcado: antes=$MA despues=$MD razon=$RAZON (frontera 0,5: el estado no se restauro)"; fi ;;
esac
echo "[VEREDICTO] dato (no decide): razon despues/antes=$RAZON; banda DAY300 para ordenada/kill9 1,15-1,40"

if [ "$fallos" -eq 0 ]; then echo "[VEREDICTO] RESULTADO PASA (reinicio $MODO)"; exit 0; fi
echo "[VEREDICTO] RESULTADO FALLA (reinicio $MODO): $fallos criterio(s)"
exit 1
