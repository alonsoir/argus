#!/usr/bin/env bash
# test_mitre_ventana.sh — DAY323 [MITRE-VENTANA-D323]: prueba scripts/mitre_ventana.py y scripts/mitre_zeek_cosecha.sh
# con datos fabricados que reproducen lo medido DAY323 (Linux con GNU date: se lanza en la VM zeek con
# `make test-mitre-ventana`). No toca Zeek ni nada del lab: usa un directorio temporal y stubs de zeekctl y pgrep.
set -u
export LC_ALL=C
RAIZ=$(cd "$(dirname "$0")/.." && pwd)
V="python3 -I $RAIZ/scripts/mitre_ventana.py"
C="$RAIZ/scripts/mitre_zeek_cosecha.sh"
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
OK=0; KO=0
pasa() { echo "PASA  $1"; OK=$((OK + 1)); }
falla() { echo "FALLA $1"; KO=$((KO + 1)); }
espera() { # nombre rc_esperado rc_obtenido salida patron
  if [ "$2" = "$3" ] && echo "$4" | tr '\n' ' ' | grep -qE -- "$5"; then pasa "$1"; else falla "$1 (rc=$3, esperado $2): $4"; fi
}
fila() { # sensor sec src dst [firma]
  echo "1,$1,$1:id$RANDOM,cpp_sniffer_v33_day12,1:cid=,$2,500000000,$3,$4,44370,8080,TCP,\"${5:-ET SCAN, con coma}\",Web Application Attack,0.000000,0.000000,0.000000,$1,abcd$RANDOM"
}
A=192.168.100.50; VI=192.168.100.1; T0=1794391100; T1=1794391300

# --- mitre_ventana.py
# V1: eve acumulado de dos corridas (medido DAY323: 32 + 32 = 64): solo cuenta la de esta ventana
{ for i in 1 2 3; do fila suricata $((T0 - 3600 + i)) $A $VI; done
  for i in 1 2; do fila suricata $((T0 + 10 + i)) $A $VI; done
  fila suricata $((T0 + 20)) $VI $A
  fila suricata $((T0 + 30)) 192.168.100.1 192.168.100.20; } > "$T/b1.csv"
s=$($V --sensor suricata --desde $T0 --hasta $T1 --atacante $A --victima $VI "$T/b1.csv" "$T/o1.csv"); r=$?
espera "V1 dos corridas: solo la de la ventana; el ataque en los dos sentidos" 0 $r "$s" 'filas=7 dentro=4 fuera=3 malas=0 ataque=3'
[ "$(cat "$T/o1.csv" | wc -l | tr -d ' ')" = 4 ] && grep -qF "$(sed -n 4p "$T/b1.csv")" "$T/o1.csv" \
  && pasa "V2 las filas de dentro se copian byte a byte (el HMAC sigue valiendo)" || falla "V2 copia byte a byte"
# V3: los bordes T0 y T1 están dentro; T1 + 1 s fuera
{ echo "1,zeek,e,n,c,$T0,0,$A,$VI,1,2,tcp,,,0.000000,0.000000,0.000000,zeek,h"
  echo "1,zeek,e,n,c,$T1,0,$A,$VI,1,2,tcp,,,0.000000,0.000000,0.000000,zeek,h"
  echo "1,zeek,e,n,c,$((T1 + 1)),0,$A,$VI,1,2,tcp,,,0.000000,0.000000,0.000000,zeek,h"; } > "$T/b3.csv"
s=$($V --sensor zeek --desde $T0 --hasta $T1 --atacante $A --victima $VI "$T/b3.csv" "$T/o3.csv"); r=$?
espera "V3 T0 y T1 dentro, T1+1 s fuera" 0 $r "$s" 'dentro=2 fuera=1'
# V4: solo NTP y etcd en la ventana (lo que pasaba en falso DAY323): hay filas pero ataque=0
{ fila zeek $((T0 + 5)) 192.168.100.1 192.168.100.20; fila zeek $((T0 + 6)) $A $VI ntp | sed 's/,TCP,/,udp,/'; } > "$T/b4.csv"
sed -i '2s/,8080,/,123,/' "$T/b4.csv"
fila zeek $((T0 + 7)) 192.168.100.50 192.168.100.11 >> "$T/b4.csv"
s=$($V --sensor zeek --desde $T0 --hasta $T1 --atacante $A --victima 192.168.100.99 "$T/b4.csv" "$T/o4.csv"); r=$?
espera "V4 filas en la ventana sin el ataque: ataque=0 (lo decide el veredicto)" 0 $r "$s" 'dentro=3 .*ataque=0'
# V5: líneas rotas y vacías: se cuentan como malas, no paran
{ echo "basura sin comas"; echo ""; echo "1,zeek,e,n,c,no_numero,0,$A,$VI"; echo "1,zeek,e,n,c,$((T0+1)),0,$A,$VI,1,2"; fila zeek $((T0 + 9)) $A $VI; } > "$T/b5.csv"
s=$($V --sensor zeek --desde $T0 --hasta $T1 --atacante $A --victima $VI "$T/b5.csv" "$T/o5.csv"); r=$?
espera "V5 malas contadas (3) y la buena dentro" 0 $r "$s" 'filas=4 dentro=1 fuera=0 malas=3 ataque=1'
# V6: nada en la ventana -> rc 3
s=$($V --sensor suricata --desde 1 --hasta 2 --atacante $A --victima $VI "$T/b3.csv" "$T/o6.csv"); r=$?
espera "V6 ninguna fila dentro -> rc 3" 3 $r "$s" 'dentro=0'
# V7: T1 < T0 -> rc 2; entrada que no existe -> rc 4
s=$($V --sensor x --desde 10 --hasta 5 --atacante $A --victima $VI "$T/b3.csv" "$T/o7.csv"); r=$?
espera "V7 T1 anterior a T0 -> rc 2" 2 $r "$s" 'anterior a T0'
s=$($V --sensor x --desde 1 --hasta 5 --atacante $A --victima $VI "$T/no_existe.csv" "$T/o8.csv"); r=$?
espera "V8 entrada inexistente -> rc 4" 4 $r "$s" 'FALLA'

# --- [FLOW-START-D369] flow_start_bronce.py: un solo flow_start por flujo
FS="python3 -I $RAIZ/scripts/flow_start_bronce.py"; CFG="$RAIZ/sniffer/config/sniffer.json"
paq() { # mono_s inicio_s [puerto]   (fila de aRGus: event_id = <mono_ns>_<xor>)
  echo "1,argus,${1}000000000_9,n,1:c=,$2,123456789,$A,$VI,${3:-40000},2382,TCP,BENIGN,RAW,0.0,0.0,0.0,D,h"
}
{ for i in 0 1 2 3 4; do paq $((5000 + i)) $T0; done; paq 5001 $((T0 + 1)) 41000; fila argus $T0 $A $VI; } > "$T/f1.csv"
s=$($FS --config "$CFG" "$T/f1.csv"); r=$?
espera "F1 la hora del flujo: 4 pares, 0 partidos; la fila sin hora de paquete no cuenta" 0 $r "$s" 'filas=6 otras=1 tuplas=2 pares=4 partidos=0 inicios=2'
for i in 0 1 2 3 4; do paq $((5000 + i)) $((T0 + i)); done > "$T/f2.csv"
s=$($FS --config "$CFG" "$T/f2.csv"); r=$?
espera "F2 la hora de cada paquete (antes de DAY369) -> rc 1" 1 $r "$s" 'pares=4 partidos=4 inicios=5 .*FALLA'
{ paq 5000 $T0; paq 5001 $T0; paq 5400 $((T0 + 400)); paq 5401 $((T0 + 400)); } > "$T/f3.csv"
s=$($FS --config "$CFG" "$T/f3.csv"); r=$?
espera "F3 caducado (400 s callado): otro inicio, y no es un fallo" 0 $r "$s" 'pares=2 partidos=0 inicios=2'
{ paq 5001 $T0; paq 5000 $T0; paq 5002 $T0; } > "$T/f4.csv"
s=$($FS --config "$CFG" "$T/f4.csv"); r=$?
espera "F4 filas desordenadas del mismo flujo" 0 $r "$s" 'pares=2 partidos=0 inicios=1'
s=$($FS --config "$CFG" "$T/b3.csv"); r=$?
espera "F5 sin pares que comparar -> rc 3" 3 $r "$s" 'pares=0'
echo '{"flow_table": {"idle_timeout_s": 300, "active_timeout_s": 600}}' > "$T/tope.json"
s=$($FS --config "$T/tope.json" "$T/f1.csv"); r=$?
espera "F6 con tope de duración no se puede comprobar -> rc 2" 2 $r "$s" 'active_timeout_s=600'
s=$($FS --config "$CFG" "$T/no_existe.csv"); r=$?
espera "F7 bronce inexistente -> rc 4" 4 $r "$s" 'FALLA'

# --- [FLOW-START-D369] mitre_veredicto.sh --solo: la línea del control decide
salida() { # linea_flow_start
  for x in argus suricata zeek; do echo "[MITRE-VENTANA] sensor=$x filas=9 dentro=9 fuera=0 malas=0 ataque=5 -> x"; done
  [ -z "$1" ] || echo "$1"
  printf '%s\n' '-- sensores en el grafo --' 'argus|9' 'suricata|9' 'zeek|9' '(3 filas)' '-- invariante (debe ser 0) --' 0 '(1 filas)' \
    '-- flujos corroborados cross-sensor (EL TITULAR) --' 7 '(1 filas)'
}
juzga() { salida "$1" > "$T/v.txt"; bash "$RAIZ/scripts/mitre_veredicto.sh" --solo "$T/v.txt" 2>&1; }
s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=2 pares=7 partidos=0 inicios=2'); r=$?
espera "R1 todo bien -> PASA" 0 $r "$s" 'un solo flow_start por flujo .pares=7 partidos=0.*VEREDICTO PASA'
s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=2 pares=7 partidos=7 inicios=9'); r=$?
espera "R2 flujos partidos -> FALLA" 1 $r "$s" 'FALLA  argus: un solo flow_start.*VEREDICTO FALLA'
s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=9 pares=0 partidos=0 inicios=9'); r=$?
espera "R3 nada que comparar -> FALLA" 1 $r "$s" 'FALLA  argus: un solo flow_start'
s=$(juzga ''); r=$?
espera "R4 sin la línea del control -> FALLA" 1 $r "$s" 'FALLA  argus: un solo flow_start por flujo .sin dato'

# --- mitre_zeek_cosecha.sh (stubs: zeekctl no hace nada; pgrep dice «archivando» las N primeras veces)
Z="$T/zeek"; mkdir -p "$Z/bin" "$Z/spool/tmp" "$T/stub"
printf '#!/usr/bin/env bash\necho "stopping zeek ..."\n' > "$Z/bin/zeekctl"
cat > "$T/stub/pgrep" <<'P'
#!/usr/bin/env bash
n=$(cat "$PGREP_CUENTA" 2>/dev/null || echo 0); echo $((n + 1)) > "$PGREP_CUENTA"
[ "$n" -lt "$PGREP_VECES" ] && { echo "123 bash archive-log conn.log"; exit 0; }; exit 1
P
printf '#!/usr/bin/env bash\n:\n' > "$T/stub/sleep"
chmod +x "$Z/bin/zeekctl" "$T/stub/"*
D=$(date -u -d "@$T0" +%F); mkdir -p "$Z/logs/$D"
cab='#separator \x09
#fields	ts	uid	id.orig_h	id.orig_p	id.resp_h	id.resp_p	proto'
# la rotación de las 10:00 de DAY323: el barrido en el archivado de 09:59:34-10:00:00, lo de después en el siguiente
{ echo "$cab"; for i in $(seq 1 1072); do printf '%s.1\tC%d\t%s\t%d\t%s\t%d\ttcp\n' $((T0 + 30)) $i $A $((40000 + i)) $VI $((i)); done; echo '#close	x'; } | gzip > "$Z/logs/$D/conn.09:59:34-10:00:00.log.gz"
{ echo "$cab"; for i in $(seq 1 8); do printf '%s.1\tE%d\t%s\t%d\t%s\t2379\ttcp\n' $((T0 + 70)) $i $VI $((38000 + i)) 192.168.100.20; done; echo '#close	x'; } | gzip > "$Z/logs/$D/conn.10:00:00-10:00:48.log.gz"
echo "$cab" | gzip > "$Z/logs/$D/conn-summary.10:00:00-10:00:48.log.gz"
corre() { PATH="$T/stub:$PATH" ZEEK_DIR="$Z" PGREP_CUENTA="$T/pgrep.n" PGREP_VECES=$1 bash "$C" "${@:2}" 2>&1; }
rm -f "$T/pgrep.n"; s=$(corre 5 $T0.25 $T1.75 "$T/conn.log" 300); r=$?
espera "Z1 rotación a mitad de la corrida: junta los dos archivados (1072 + 8 filas)" 0 $r "$s" 'archivado terminado en 5 s.*2 ficheros.* 1080 filas'
[ "$(grep -c '^#fields' "$T/conn.log")" = 2 ] && ! grep -q 'conn-summary' "$T/conn.log" \
  && pasa "Z2 #fields repetidos (el adapter los acepta) y sin conn-summary" || falla "Z2 cabeceras / conn-summary"
rm -f "$T/pgrep.n"; s=$(corre 1000 $T0 $T1 "$T/conn2.log" 3); r=$?
espera "Z3 el archivado no termina en el máximo -> rc 1" 1 $r "$s" 'sigue tras 3 s'
touch "$Z/spool/tmp/conn.log"; rm -f "$T/pgrep.n"; s=$(corre 0 $T0 $T1 "$T/conn3.log" 2); r=$?
espera "Z4 queda un conn* en spool/tmp (a medio mover) -> espera y rc 1" 1 $r "$s" 'sigue tras 2 s'
rm -f "$Z/spool/tmp/conn.log"
head -c 300 "$Z/logs/$D/conn.09:59:34-10:00:00.log.gz" > "$Z/logs/$D/conn.10:00:48-10:00:50.log.gz"
rm -f "$T/pgrep.n"; s=$(corre 0 $T0 $T1 "$T/conn4.log" 5); r=$?
espera "Z5 un .gz cortado -> rc 4" 4 $r "$s" 'no se puede descomprimir'
rm -f "$Z/logs/$D/conn.10:00:48-10:00:50.log.gz"
rm -f "$T/pgrep.n"; s=$(corre 0 $((T0 + 86400 * 3)) $((T1 + 86400 * 3)) "$T/conn5.log" 5); r=$?
espera "Z6 días sin ficheros conn -> rc 3" 3 $r "$s" 'ningún conn'
s=$(corre 0 abc $T1 "$T/conn6.log"); r=$?
espera "Z7 T0 mal formado -> rc 2" 2 $r "$s" 'uso'

echo "[TEST-MITRE-VENTANA] $OK PASA, $KO FALLA"
[ "$KO" -eq 0 ]
