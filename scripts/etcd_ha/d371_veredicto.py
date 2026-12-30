#!/usr/bin/env python3
# d371_veredicto.py - DAY371 (DDOS-MEMORIA-D371). En la raiz del repo, sobre fix/d371-ddos-memoria (8f64a54c2):
#   python3 scripts/etcd_ha/d371_veredicto.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'scripts/timebase/d303_veredicto_reinicio.sh': (
            '8d5f3eea31f9e671c70dd72c4dd9ef47585a9e4ee816555d492e0814db8469ec',
            'eddfe93319e0ca890509800cce25c7205b72a4b1123806a3fc501dcc21113fa0', [
            (107, 107, [
                '# [DDOS-MEMORIA-D371] las columnas se buscan por su nombre en la linea "dst_ip,...": el v2 del fichero lleva una mas\n',
            ]),
            (112, 113, [
                '    $1 == "dst_ip" { nc = NF; for (i = 1; i <= NF; i++) c[$i] = i; next }\n',
                '    nc && NF == nc && c["proto"] && c["bajo_presion"] && $1 ~ /^[0-9]+$/ {\n',
                '      n++; if ($(c["bajo_presion"]) == 1) { b++; if ($1 + 0 == ip && $(c["proto"]) + 0 == P + 0) at = 1 } }\n',
            ]),
            (129, 130, [
                '  awk -F, -v V="$VICT" -v P="$PROTO" \'$1 == "dst_ip" { nc = NF; for (i = 1; i <= NF; i++) k[$i] = i; next }\n',
                '    nc && NF == nc && k["bajo_presion"] && $1 ~ /^[0-9]+$/ && $(k["bajo_presion"]) == 1 {\n',
            ]),
            (131, 133, [
                '      if (!(ip == V && $(k["proto"]) + 0 == P + 0))\n',
                '        printf "[VEREDICTO] dato (no decide): otra victima bajo presion al parar: %s proto=%d ewma=%s seen=%s\\n", ip, $(k["proto"]), $(k["ewma"]), $(k["seen"]) }\' "$C"\n',
            ]),
        ]),
        'scripts/timebase/test_d303_veredicto_r2.sh': (
            'd98ec23027f580457904e7fd5b894c55352689d3057d174fb5080b2fb16d6e3a',
            'fbd0a44cf1022bdb632de18ca182ebdbb41647239a08934bc1f89fa97b6073bf', [
            (4, 5, [
                '# [DDOS-MEMORIA-D371] La cabecera y las columnas del CSV fabricado se leen de ddos_victim_board.hpp, no se copian aqui: si el\n',
                '# sniffer cambia el formato, el caso una falla aqui (minutos) y no en lab-e2e (horas), como paso en DAY371 con la columna silencio.\n',
                '# Uso: bash test_d303_veredicto_r2.sh [VEREDICTO] [E2E] [HPP]   (por defecto, los de este repo)\n',
            ]),
            (10, 11, [
                'H=${3:-$AQUI/../../sniffer/include/ddos_victim_board.hpp}\n',
                'for f in "$V" "$E" "$H"; do [ -f "$f" ] || { echo "no existe $f"; exit 2; }; done\n',
            ]),
            (13, 13, [
                'constante() { sed -n "s/.*constexpr const char\\* $1 = \\"\\([^\\"]*\\)\\".*/\\1/p" "$H"; }\n',
                'CAB=$(constante kEstadoCabecera); COL=$(constante kEstadoColumnas)\n',
                '[ -n "$CAB" ] && [ -n "$COL" ] || { echo "no se leen kEstadoCabecera y kEstadoColumnas en $H"; exit 2; }\n',
            ]),
            (14, 15, [
                'NTP=3232261121,17,10.5,500   # 192.168.100.1 UDP, la victima del ataque (sin las columnas bajo_presion y silencio)\n',
            ]),
            (19, 20, [
                '#   FILA: fila del CSV copiado (se le anade silencio=5); sin filas = sin copia. Entorno: CABECERA=N (filas= de la cabecera),\n',
                '#   SIN_PREVIO=N, COLUMNAS=... (otras columnas), COLA=... (lo que se anade a cada fila)\n',
            ]),
            (37, 39, [
                '  { echo "$CAB"; echo "volcado_wall_ns=1797369866000000000 interval_ms=1000 filas=${CABECERA:-$#}"\n',
                '    echo "${COLUMNAS:-$COL}"; printf "%s${COLA-,5}\\n" "$@"; } > "$d/ddos_victim_estado_parada.csv"\n',
            ]),
            (70, 70, [
                'COLUMNAS=dst_ip,proto,ewma,seen,bajo_presion COLA="" fabrica sin_silencio "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso sin_silencio ordenada PASA "csv_parado=3/1"\n',
                'COLA="" fabrica fila_corta "3 1" "3 1" $NTP,1 $TCP,0 $MGR,0; caso fila_corta ordenada FALLA "csv_parado=incompleto"\n',
                'COLA=,1 fabrica silencio_1 "3 1" "3 1" $NTP,0 $TCP,1 $MGR,0; caso silencio_1 ordenada FALLA "bajo presion en el csv=0"\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d371_veredicto.py 1')
    if not os.path.exists('.git') or not os.path.exists('Vagrantfile'):
        sys.exit('NO: esto no es la raiz del repo')
    listos = []
    for ruta, (partida, llegada, trozos) in PASOS[sys.argv[1]].items():
        if partida is None:
            if os.path.exists(ruta):
                sys.exit('NO: ya existe %s (nada escrito)' % ruta)
            lineas = []
        else:
            with open(ruta, 'rb') as f:
                datos = f.read()
            if sha(datos) != partida:
                sys.exit('NO: %s no es el de partida: %s (nada escrito)' % (ruta, sha(datos)))
            lineas = datos.decode('utf-8').splitlines(True)
        if llegada is None:
            listos.append((ruta, None))
            continue
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        if salida is None:
            os.remove(ruta)
            print('BORRADO %s' % ruta)
            continue
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
