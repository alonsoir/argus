#!/usr/bin/env python3
"""d357_veredicto_r2.py - [REINICIO-R2-VICTIMA-D357] el R2 del veredicto del reinicio del sniffer.

El E2E copia el CSV de estado con el sniffer parado; el R2 (ordenada y kill9) exige que se restauren esas mismas cifras
y que la victima del ataque este bajo presion, en vez de "1 bajo presion" a secas. Con su test.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_veredicto_r2.py
Comprueba el sha256 de partida de cada fichero de la parte, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'Makefile', "antes": 'ad5ecc92edf1f8b416a8936b6db8e227abe9101c6f7da306bea3bf8fdabb4fee', "despues": '83d7fe86bdce241dc8a6053d81e997acc7c5b8d538e637caa0116fac0e806d80',
         "trozos": [
             (1680, [
             ], [
                 '# [REINICIO-R2-VICTIMA-D357] y el R2 de ordenada y kill9 (DAY357: dos victimas bajo presion, estado bien restaurado).',
             ]),
             (1682, [
             ], [
                 '\t@vagrant ssh defender -c "bash /vagrant/scripts/timebase/test_d303_veredicto_r2.sh"',
             ]),
         ]},
        {"f": 'scripts/timebase/d300_reinicio_e2e.sh', "antes": '636c2cba87adee0f2a4b1abb799bab355f2f0272d5770d8c715604dae37bc2f1', "despues": '38caf15092f2b81cd6df4f0a5725e31d9d004ebf34a5f51b2f2be11c75c0f431',
         "trozos": [
             (15, [
             ], [
                 '# [REINICIO-R2-VICTIMA-D357] copia del estado con el sniffer parado: lo que tiene que restaurar (R2 del veredicto)',
                 'COPIA=$D/ddos_victim_estado_parada.csv',
             ]),
             (40, [
                 'vagrant ssh defender -c "sudo rm -f $CSV && mkdir -p $D && : > $D/tiempos.txt && echo modo $MODO >> $D/tiempos.txt" || falla "borrar CSV"',
             ], [
                 'vagrant ssh defender -c "sudo rm -f $CSV $COPIA && mkdir -p $D && : > $D/tiempos.txt && echo modo $MODO >> $D/tiempos.txt" || falla "borrar CSV"',
             ]),
             (82, [
             ], [
                 'if [ "$MODO" != antes ]; then',
                 '  vagrant ssh defender -c "sudo cp $CSV $COPIA && test -s $COPIA" || falla "no se puede copiar el CSV de estado con el sniffer parado"',
                 'fi',
             ]),
         ]},
        {"f": 'scripts/timebase/d303_veredicto_reinicio.sh', "antes": '8cb4c3ffd84156d367e0d17a90ca5f83cc14c3a7217f6552820c8c3345ef79b1', "despues": '8d5f3eea31f9e671c70dd72c4dd9ef47585a9e4ee816555d492e0814db8469ec',
         "trozos": [
             (7, [
                 '#     ordenada: 1 x "sin estado previo", 1 x "restauradas ... (1 bajo presion)", y antes de ella un',
                 '#               "volcado de parada ... (1 bajo presion)"',
                 '#     kill9:    1 x "sin estado previo", 1 x "restauradas ... (1 bajo presion)", y NINGUN "volcado de parada"',
             ], [
                 '#     ordenada: 1 x "sin estado previo", 1 x "restauradas N victimas (B bajo presion)", y antes de ella un',
                 '#               "volcado de parada: N victimas (B bajo presion)" con las mismas N y B',
                 '#     kill9:    1 x "sin estado previo", 1 x "restauradas N victimas (B bajo presion)", y NINGUN "volcado de parada"',
             ]),
             (11, [
             ], [
                 '#     las dos:  N y B son las del CSV de estado que d300_reinicio_e2e.sh copia con el sniffer parado',
                 '#               (ddos_victim_estado_parada.csv), y en esa copia la victima del ataque (192.168.100.1 proto 17)',
                 '#               esta bajo presion.',
                 '#               [REINICIO-R2-VICTIMA-D357] Hasta DAY357 se exigia "(1 bajo presion)" a secas, suponiendo que en el lab',
                 '#               solo lo estaba la victima del ataque. Medido DAY357 en EMECAS+++: volcado de parada y restauracion con',
                 '#               11 victimas y 2 bajo presion, estado conservado, R1 y R3 bien, y el R2 fallo. Ademas, con 1 no',
                 '#               comprobaba que esa victima fuera la del ataque. Las otras victimas bajo presion salen como dato.',
             ]),
             (85, [
             ], [
                 '# cifras de una linea "... N victimas (B bajo presion) ...": "N/B", o "ilegible" si la linea no las trae enteras',
             ]),
             (86, [
             ], [
                 '  function cifras(   i, b) {',
                 '    for (i = 2; i + 3 <= NF; i++)',
                 '      if ($i == "victimas" && $(i - 1) ~ /^[0-9]+$/ && $(i + 1) ~ /^\\([0-9]+$/ && $(i + 2) == "bajo" && $(i + 3) ~ /^presion\\)/) {',
                 '        b = substr($(i + 1), 2); return ($(i - 1) + 0) "/" (b + 0) }',
                 '    return "ilegible" }',
             ]),
             (87, [
                 '  /\\[DDOS-ESTADO\\] restauradas / { res++; if ($0 ~ /\\(1 bajo presion\\)/) res1++; if (!lr) lr = NR }',
                 '  /\\[DDOS-ESTADO\\] volcado de parada/ { if (!lr) { vb++; if ($0 ~ /\\(1 bajo presion\\)/) vb1++ } }',
                 '  END { printf "%d %d %d %d %d\\n", nsin, res, res1, vb, vb1 }\' "$S")',
             ], [
                 '  /\\[DDOS-ESTADO\\] restauradas / { res++; if (!lr) { lr = NR; cr = cifras() } }',
                 '  /\\[DDOS-ESTADO\\] volcado de parada/ { if (!lr) { vb++; cv = cifras() } }',
                 '  END { printf "%d %d %s %d %s\\n", nsin, res, (cr == "" ? "-" : cr), vb, (cv == "" ? "-" : cv) }\' "$S")',
             ]),
             (91, [
                 'SIN=$1; RES=$2; RES1=$3; VB=$4; VB1=$5',
                 'R2="sin_estado_previo=$SIN restauradas=$RES (1_bajo_presion=$RES1) volcados_antes_de_restaurar=$VB (1_bajo_presion=$VB1)"',
             ], [
                 'SIN=$1; RES=$2; CR=$3; VB=$4; CV=$5',
                 '# [REINICIO-R2-VICTIMA-D357] el CSV de estado copiado con el sniffer parado: "N/B", y si la victima del ataque esta',
                 '# bajo presion. Las filas tienen que ser las que dice su cabecera. La IP va en el CSV como entero.',
                 'C=$D/ddos_victim_estado_parada.csv; CC="falta"; CATQ=0',
                 'if [ "$MODO" != antes ] && [ -s "$C" ]; then',
                 '  set -- $(awk -F, -v V="$VICT" -v P="$PROTO" \'',
                 '    BEGIN { split(V, o, "."); ip = ((o[1] * 256 + o[2]) * 256 + o[3]) * 256 + o[4]; filas = -1 }',
                 '    /^volcado_wall_ns=/ { if (match($0, /filas=[0-9]+/)) filas = substr($0, RSTART + 6, RLENGTH - 6) + 0; next }',
                 '    NF == 5 && $1 ~ /^[0-9]+$/ { n++; if ($5 == 1) { b++; if ($1 + 0 == ip && $2 + 0 == P + 0) at = 1 } }',
                 '    END { if (n + 0 != filas) print "incompleto 0"; else printf "%d/%d %d\\n", n, b, at }\' "$C")',
                 '  CC=$1; CATQ=$2',
                 'fi',
                 'if [ "$MODO" = antes ]; then R2="sin_estado_previo=$SIN restauradas=$RES"',
                 'else',
                 '  R2="sin_estado_previo=$SIN restauradas=$RES volcados_antes_de_restaurar=$VB; victimas/bajo_presion: volcado_de_parada=$CV csv_parado=$CC restauradas=$CR; ataque ($VICT proto $PROTO) bajo presion en el csv=$CATQ"',
                 '  R2E="1 sin estado previo, 1 restauradas, las mismas victimas/bajo_presion en el csv y al restaurar, y el ataque bajo presion en el csv"',
                 'fi',
             ]),
             (95, [
                 '  ordenada) if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$RES1" -eq 1 ] && [ "$VB1" -ge 1 ]; then ok "R2 restauracion: $R2"',
                 '            else ko "R2 restauracion (esperado 1 sin estado, 1 restauradas con 1 bajo presion tras un volcado de parada con 1 bajo presion): $R2"; fi ;;',
                 '  kill9)    if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$RES1" -eq 1 ] && [ "$VB" -eq 0 ]; then ok "R2 restauracion: $R2"',
                 '            else ko "R2 restauracion (esperado 1 sin estado, 1 restauradas con 1 bajo presion y 0 volcados de parada antes): $R2"; fi ;;',
             ], [
                 '  ordenada) if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$VB" -eq 1 ] && [ "$CV" = "$CC" ] && [ "$CR" = "$CC" ] && [ "$CATQ" -eq 1 ]; then ok "R2 restauracion: $R2"',
                 '            else ko "R2 restauracion (esperado $R2E, y 1 volcado de parada antes con esas cifras): $R2"; fi ;;',
                 '  kill9)    if [ "$SIN" -eq 1 ] && [ "$RES" -eq 1 ] && [ "$VB" -eq 0 ] && [ "$CR" = "$CC" ] && [ "$CATQ" -eq 1 ]; then ok "R2 restauracion: $R2"',
                 '            else ko "R2 restauracion (esperado $R2E, y 0 volcados de parada antes): $R2"; fi ;;',
             ]),
             (100, [
             ], [
                 'if [ "$MODO" != antes ] && [ -s "$C" ]; then',
                 '  awk -F, -v V="$VICT" -v P="$PROTO" \'NF == 5 && $1 ~ /^[0-9]+$/ && $5 == 1 {',
                 '      a = $1 + 0; d = a % 256; a = int(a / 256); c = a % 256; a = int(a / 256); ip = int(a / 256) "." (a % 256) "." c "." d',
                 '      if (!(ip == V && $2 + 0 == P + 0))',
                 '        printf "[VEREDICTO] dato (no decide): otra victima bajo presion al parar: %s proto=%d ewma=%s seen=%s\\n", ip, $2, $3, $4 }\' "$C"',
                 'fi',
             ]),
         ]},
        {"f": 'scripts/timebase/test_d303_veredicto_r2.sh', "antes": None, "despues": '9563e2b7bb0f80e04efd41a3702f243de2122c5ef9ae799718ed548d254956fa',
         "texto": [
             '#!/usr/bin/env bash',
             '# [REINICIO-R2-VICTIMA-D357] test del R2 (modos ordenada y kill9) de d303_veredicto_reinicio.sh con logs fabricados,',
             '# con los formatos que escribe ddos_victim_board.hpp, y de que d300_reinicio_e2e.sh copia el CSV cuando debe.',
             '# El caso dos_bajo_presion es DAY357: 11 victimas, 2 bajo presion, bien restauradas; el R2 de antes fallaba.',
             '# Uso: bash test_d303_veredicto_r2.sh [VEREDICTO] [E2E]   (por defecto, los de esta carpeta)',
             'set -u',
             'export LC_ALL=C',
             'AQUI=$(dirname "$0")',
             'V=${1:-$AQUI/d303_veredicto_reinicio.sh}',
             'E=${2:-$AQUI/d300_reinicio_e2e.sh}',
             'for f in "$V" "$E"; do [ -f "$f" ] || { echo "no existe $f"; exit 2; }; done',
             'TMP=$(mktemp -d) || exit 2',
             'trap \'rm -rf "$TMP"\' EXIT',
             'total=0; bien=0',
             'NTP=3232261121,17,10.5,500   # 192.168.100.1 UDP, la victima del ataque (sin la columna bajo_presion)',
             'TCP=3232261121,6,1.0,400     # 192.168.100.1 TCP',
             'MGR=3232261132,6,30.25,900   # 192.168.100.12 TCP',
             '',
             '# fabrica CASO VOLCADO RESTAURADAS FILA... ; VOLCADO y RESTAURADAS: "N B", "" = sin esa linea, "partida" = linea cortada',
             '#   FILA: fila del CSV copiado; sin filas = sin copia. Entorno: CABECERA=N (filas= de la cabecera), SIN_PREVIO=N',
             'fabrica() {',
             '  local d=$TMP/$1 vol=$2 res=$3 f; shift 3',
             '  mkdir -p "$d"',
             '  printf \'%s\\n\' "modo x" "sniffer_parado 1000.0" "corte 1015.0" "linea_ml_parado 1" "linea_fw_parado 1" > "$d/tiempos.txt"',
             '  printf \'%s\\n\' "[ml-detector] [warning] [DDOS-V2] bajo_presion=700 ataque=600 en los \xfaltimos 10 s (k_ratio=3)" \\',
             '    "[ml-detector] [warning] [DDOS-V2] bajo_presion=800 ataque=700 en los \xfaltimos 10 s (k_ratio=3)" > "$d/ml-detector.log"',
             '  echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=1500 flujo=1500 final_decision DROP=1300 ALLOW=200 otro_o_vacio=0" > "$d/firewall-agent.log"',
             '  {',
             '    for f in $(seq 1 "${SIN_PREVIO:-1}"); do echo "[DDOS-ESTADO] sin estado previo en /x.csv: todas las victimas arrancan en frio"; done',
             '    echo "[DDOS-ESTADO] primer volcado: 10 victimas en /x.csv (cada 60 ventanas)"',
             '    case "$vol" in "") ;; partida) echo "[DDOS-ESTADO] volcado de parada: 11 victimas (";;',
             '      *) echo "[DDOS-ESTADO] volcado de parada: ${vol% *} victimas (${vol#* } bajo presion) en /x.csv";; esac',
             '    case "$res" in "") ;; partida) echo "[DDOS-ESTADO] restauradas 11 victimas (";;',
             '      *) echo "[DDOS-ESTADO] restauradas ${res% *} victimas (${res#* } bajo presion) de /x.csv, volcado de hace 49 s";; esac',
             '    echo "[DDOS-ESTADO] volcado de parada: 11 victimas (0 bajo presion) en /x.csv"',
             '  } > "$d/sniffer.log"',
             '  [ $# -eq 0 ] && return 0',
             '  { echo "argus-ddos-victim-estado v1"; echo "volcado_wall_ns=1797369866000000000 interval_ms=1000 filas=${CABECERA:-$#}"',
             '    echo "dst_ip,proto,ewma,seen,bajo_presion"; printf \'%s\\n\' "$@"; } > "$d/ddos_victim_estado_parada.csv"',
             '}',
             '',
             '# caso NOMBRE MODO PASA|FALLA TEXTO : codigo de salida del veredicto, linea del R2 y un texto en la salida',
             'caso() {',
             '  local n=$1 m=$2 r=$3 txt=$4 out rc esp=0 pat="[VEREDICTO] PASA  R2 "',
             '  total=$((total + 1))',
             '  [ "$r" = FALLA ] && { esp=1; pat="[VEREDICTO] FALLA R2 "; }',
             '  out=$(bash "$V" "$m" "$TMP/$n" 2>&1); rc=$?',
             '  if [ "$rc" -eq "$esp" ] && printf \'%s\\n\' "$out" | grep -q -F -- "$pat" && printf \'%s\\n\' "$out" | grep -q -F -- "$txt"; then',
             '    bien=$((bien + 1)); echo "PASA  $n ($m, R2 $r)"',
             '  else',
             '    echo "FALLA $n ($m): rc=$rc (esperado $esp), se buscaba un R2 $r y: $txt"; printf \'%s\\n\' "$out" | sed \'s/^/      /\'',
             '  fi',
             '}',
             '',
             'fabrica una "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0;              caso una ordenada PASA "csv_parado=3/1"',
             'fabrica dos_bajo_presion "3 2" "3 2" $NTP,1 $TCP,1 $MGR,0; caso dos_bajo_presion ordenada PASA "otra victima bajo presion al parar: 192.168.100.1 proto=6"',
             'fabrica k_dos "" "3 2" $NTP,1 $TCP,0 $MGR,1;               caso k_dos kill9 PASA "otra victima bajo presion al parar: 192.168.100.12 proto=6"',
             'fabrica otra_victima "3 1" "3 1" $NTP,0 $TCP,1 $MGR,0;     caso otra_victima ordenada FALLA "bajo presion en el csv=0"',
             'fabrica k_otra_victima "" "3 1" $NTP,0 $TCP,1 $MGR,0;      caso k_otra_victima kill9 FALLA "bajo presion en el csv=0"',
             'fabrica pierde_presion "3 2" "3 1" $NTP,1 $TCP,1 $MGR,0;   caso pierde_presion ordenada FALLA "csv_parado=3/2 restauradas=3/1"',
             'fabrica pierde_victimas "3 1" "2 1" $NTP,1 $TCP,0 $MGR,0;  caso pierde_victimas ordenada FALLA "csv_parado=3/1 restauradas=2/1"',
             'fabrica k_pierde "" "3 0" $NTP,1 $TCP,0 $MGR,0;            caso k_pierde kill9 FALLA "csv_parado=3/1 restauradas=3/0"',
             'fabrica volcado_distinto "3 2" "3 1" $NTP,1 $TCP,0 $MGR,0; caso volcado_distinto ordenada FALLA "volcado_de_parada=3/2 csv_parado=3/1"',
             'fabrica sin_copia "3 1" "3 1";                             caso sin_copia ordenada FALLA "csv_parado=falta"',
             'CABECERA=4 fabrica copia_corta "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso copia_corta ordenada FALLA "csv_parado=incompleto"',
             'fabrica linea_partida "3 1" partida $NTP,1 $TCP,0 $MGR,0;  caso linea_partida ordenada FALLA "restauradas=ilegible"',
             'fabrica no_restaura "3 1" "" $NTP,1 $TCP,0 $MGR,0;         caso no_restaura ordenada FALLA "restauradas=0"',
             'SIN_PREVIO=2 fabrica en_frio "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso en_frio ordenada FALLA "sin_estado_previo=2"',
             'fabrica k_con_volcado "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0;    caso k_con_volcado kill9 FALLA "volcados_antes_de_restaurar=1"',
             'fabrica sin_volcado "" "3 1" $NTP,1 $TCP,0 $MGR,0;         caso sin_volcado ordenada FALLA "volcados_antes_de_restaurar=0"',
             '',
             '# el E2E: borra la copia vieja al empezar y copia con el sniffer parado, antes de volver a arrancarlo',
             'total=$((total + 1))',
             "if awk '/^marca sniffer_parado$/ { p = NR } /^make sniffer-start / { s = NR }",
             '    /sudo rm -f \\$CSV \\$COPIA / { if (!p) b = NR } /sudo cp \\$CSV \\$COPIA / { if (p && !s) c = NR }',
             '    END { exit !(b && p && c && s) }\' "$E"; then bien=$((bien + 1)); echo "PASA  e2e_copia (borra la vieja y copia con el sniffer parado)"',
             'else echo "FALLA e2e_copia: $E no borra la copia vieja al empezar, o no copia el CSV entre sniffer_parado y sniffer-start"; fi',
             '',
             'echo "test_d303_veredicto_r2: $bien/$total casos"',
             '[ "$bien" -eq "$total" ]',
             '',
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[1]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: %d ficheros" % len(escribir))


if __name__ == "__main__":
    main()
