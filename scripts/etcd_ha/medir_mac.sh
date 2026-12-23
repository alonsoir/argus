#!/bin/bash
# medir_mac.sh — DAY364, DEBT-EMECAS-ANFITRION-POR-PASO-001 (medida previa): qué le cuesta al Mac un EMECAS. Solo lee, sin
# sudo y sin tocar el repo ni el lab. Una fila por minuto en logs/lab/emecas/desgaste_<fecha>.tsv, desde la raíz del repo.
#   bash medir_mac.sh una      una muestra por pantalla, para ver que en este Mac salen todos los datos
#   bash medir_mac.sh seguir   hasta que acaba el EMECAS en marcha (emecas_actual.rc), con un tope de 12 h
# Un dato que no se pueda leer sale como «-»: nunca un número supuesto. Bash 3.2 y awk de macOS.
LC_ALL=C; export LC_ALL
D=logs/lab/emecas
CAB="epoch	hora	carga5	swap_mb	mem_libre_pct	cpu_limite_pct	disco_escrito_mb	disco_leido_mb	bateria_c	ciclos"
o() { if [ -n "$1" ]; then printf '%s' "$1"; else printf '%s' -; fi; }
# acumulado desde el arranque del Mac: el disco que más ha escrito es el interno (los demás son imágenes montadas)
disco() { ioreg -r -w0 -c IOBlockStorageDriver 2> /dev/null | awk -v k="\"Bytes ($1)\"=" '
  { i = index($0, k); if (i) { v = substr($0, i + length(k)) + 0; if (v > m) m = v; h = 1 } } END { if (h) printf "%.0f", m / 1048576 }'; }
bat() { ioreg -r -w0 -c AppleSmartBattery 2> /dev/null | awk -v k="\"$1\"" '$1 == k && $2 == "=" { print $3; exit }'; }
muestra() {
  local c s m l w r t n
  c=$(sysctl -n vm.loadavg 2> /dev/null | awk '{ print $3 }')
  s=$(sysctl -n vm.swapusage 2> /dev/null | awk '{ for (i = 1; i < NF; i++) if ($i == "used") { v = $(i + 2); sub(/M$/, "", v); print v } }')
  m=$(sysctl -n kern.memorystatus_level 2> /dev/null)
  l=$(pmset -g therm 2> /dev/null | awk '/CPU_Speed_Limit/ { print $NF }')
  w=$(disco Write); r=$(disco Read)
  t=$(bat Temperature | awk '{ printf "%.1f", $1 / 100 }'); n=$(bat CycleCount)
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$(date +%s)" "$(date +%H:%M:%S)" "$(o "$c")" "$(o "$s")" "$(o "$m")" \
    "$(o "$l")" "$(o "$w")" "$(o "$r")" "$(o "$t")" "$(o "$n")"
}
[ -d "$D" ] || { echo "no estoy en la raíz del repo: falta $D"; exit 1; }
case "${1:-}" in
  una) printf '%s\n' "$CAB"; muestra ;;
  seguir)
    [ -f "$D/emecas_actual.rc" ] && { echo "no hay un EMECAS en marcha: lánzalo antes"; exit 1; }
    F="$D/desgaste_$(date +%Y%m%d_%H%M%S).tsv"; printf '%s\n' "$CAB" > "$F"
    n=0; while [ $n -lt 720 ]; do muestra >> "$F"; [ -f "$D/emecas_actual.rc" ] && break; sleep 60; n=$((n + 1)); done ;;
  *) echo "uso: bash $0 una|seguir"; exit 2 ;;
esac
