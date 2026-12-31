#!/usr/bin/env python3
# d372_veredicto_r3.py - DAY372 (REINICIO-R3-ATAQUE-D372). En la raiz del repo, rama fix/d372-veredicto-r3, sobre fix/d372-argus-ddos:
#   python3 scripts/etcd_ha/d372_veredicto_r3.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'scripts/timebase/d303_veredicto_reinicio.sh': (
            'eddfe93319e0ca890509800cce25c7205b72a4b1123806a3fc501dcc21113fa0',
            'f14dabbe040209df612553945838784207e8ca35e6e6fc576066cd33fe9e60a2', [
            (49, 50, [
                '#     ordenada/kill9: marcados_despues >= 0,5 x marcados_antes, contando SOLO los del ataque (192.168.100.1 proto 17):\n',
                '#               eventos_drop de sus episodios en el firewall (el FIN de cada INICIO, por inicio_s), antes o despues segun\n',
                '#               donde este su INICIO respecto a linea_fw_parado. El FIN del primero puede salir tras el corte.\n',
                '#               [REINICIO-R3-ATAQUE-D372] Medido DAY372 con el ataque aceptado por el administrador: 0 episodios del\n',
                '#               ataque y el R3 paso con 69 y 40 marcas, que eran de otros flujos: contaba todas. Con las del EMECAS de\n',
                '#               DAY371 (8448 y 9757; 8343 y 9870) la razon es la misma que con todas, a la centesima.\n',
                '#               Frontera entre los dos regimenes posibles:\n',
            ]),
            (222, 224, [
                '  *) if [ -z "$LF" ]; then ko "R3 marcado: sin linea_fw_parado en $T: no se puede separar antes y despues"\n',
                '     else\n',
                '       # [REINICIO-R3-ATAQUE-D372] episodios del ataque: n antes, eventos antes, n despues, eventos despues\n',
                '       set -- $(awk -v L="$LF" -v V="$VICT" -v P="$PROTO" \'/\\[SOMBRA-DDOS\\] (INICIO|FIN) / {\n',
                '           v = ""; p = ""; s = ""; e = 0; ini = 0\n',
                '           for (i = 1; i <= NF; i++) { split($i, a, "=")\n',
                '             if ($i == "INICIO") ini = 1\n',
                '             if (a[1] == "victima") v = a[2]; if (a[1] == "proto") p = a[2]\n',
                '             if (a[1] == "inicio_s") s = a[2]; if (a[1] == "eventos_drop") e = a[2] + 0 }\n',
                '           if (v != V || p != P || s == "") next\n',
                '           if (ini) desp[s] = (NR > L)\n',
                '           if (e > ev[s]) ev[s] = e }\n',
                '         END { for (s in desp) { n[desp[s]]++; t[desp[s]] += ev[s] }; printf "%d %d %d %d\\n", n[0], t[0], n[1], t[1] }\' "$F")\n',
                '       R3A="ataque ($VICT proto $PROTO): antes=$2 en $1 episodio(s), despues=$4 en $3"\n',
                '       R3A="$R3A, razon=$(awk -v a="$2" -v d="$4" \'BEGIN { if (a > 0) printf "%.3f", d / a; else print "n/a" }\')"\n',
                '       if [ "$2" -gt 0 ] && [ $((2 * $4)) -ge "$2" ]; then ok "R3 marcado: $R3A (frontera 0,5)"\n',
                '       elif [ "$2" -eq 0 ]; then ko "R3 marcado: $R3A: el ataque no se marco antes del corte (\xbftiene $VICT un nivel aceptado? argus-ddos estado)"\n',
                '       else ko "R3 marcado: $R3A (frontera 0,5: el estado no se restauro)"; fi\n',
                '       echo "[VEREDICTO] dato (no decide): marcas de todos los flujos: antes=$MA despues=$MD"\n',
                '     fi ;;\n',
            ]),
        ]),
        'scripts/timebase/test_d303_veredicto_r2.sh': (
            'fbd0a44cf1022bdb632de18ca182ebdbb41647239a08934bc1f89fa97b6073bf',
            '654afb312e4cc5b50f7bf2336e45a81826f61ba3aa226b781fcd4cac9a0f87c5', [
            (33, 34, [
                '  # la linea 1 es el corte (linea_fw_parado 1): el INICIO del primer episodio va antes y su FIN, despues, como en DAY371\n',
                '  local at="victima=${VICTIMA:-192.168.100.1} proto=${PROTO_ATAQUE:-17}"\n',
                '  {\n',
                '    if [ "${ANTES-600}" ]; then echo "[SOMBRA-DDOS] INICIO $at inicio_s=100 eventos_drop=5"; else echo "[SOMBRA-DDOS] otra linea"; fi\n',
                '    [ -z "${ANTES-600}" ] || echo "[SOMBRA-DDOS] FIN $at inicio_s=100 fin_s=270 eventos_drop=${ANTES-600}"\n',
                '    [ -z "${DESPUES-700}" ] || { echo "[SOMBRA-DDOS] INICIO $at inicio_s=300 eventos_drop=5"\n',
                '      echo "[SOMBRA-DDOS] FIN $at inicio_s=300 fin_s=490 eventos_drop=${DESPUES-700}"; }\n',
                '    echo "[SOMBRA-DDOS] resumen: habilitada=1 eventos=1500 flujo=1500 final_decision DROP=1300 ALLOW=200 otro_o_vacio=0"\n',
                '  } > "$d/firewall-agent.log"\n',
            ]),
            (48, 49, [
                '# caso NOMBRE MODO PASA|FALLA TEXTO : codigo de salida del veredicto, linea del R2 (o la de CRIT) y un texto en la salida\n',
            ]),
            (50, 51, [
                '  local n=$1 m=$2 r=$3 txt=$4 out rc esp=0 c=${CRIT:-R2}; local pat="[VEREDICTO] PASA  $c "\n',
            ]),
            (52, 53, [
                '  [ "$r" = FALLA ] && { esp=1; pat="[VEREDICTO] FALLA $c "; }\n',
            ]),
            (55, 56, [
                '    bien=$((bien + 1)); echo "PASA  $n ($m, $c $r)"\n',
            ]),
            (57, 58, [
                '    echo "FALLA $n ($m): rc=$rc (esperado $esp), se buscaba un $c $r y: $txt"; printf \'%s\\n\' "$out" | sed \'s/^/      /\'\n',
            ]),
            (81, 81, [
                '# [REINICIO-R3-ATAQUE-D372] el R3 de ordenada y kill9 cuenta los episodios del ataque, no todas las marcas (aqui, 600 y 700)\n',
                'R3="$NTP,1 $TCP,0 $MGR,0"\n',
                'fabrica r3_bien "3 1" "3 1" $R3;                           CRIT=R3 caso r3_bien ordenada PASA "antes=600 en 1 episodio(s), despues=700 en 1, razon=1.167"\n',
                'fabrica r3_k_bien "" "3 1" $R3;                            CRIT=R3 caso r3_k_bien kill9 PASA "razon=1.167"\n',
                'ANTES="" DESPUES="" fabrica r3_aceptado "3 1" "3 1" $R3;   CRIT=R3 caso r3_aceptado ordenada FALLA "el ataque no se marco antes del corte"\n',
                'VICTIMA=192.168.100.12 fabrica r3_otra "3 1" "3 1" $R3;    CRIT=R3 caso r3_otra ordenada FALLA "antes=0 en 0 episodio(s)"\n',
                'PROTO_ATAQUE=6 fabrica r3_tcp "3 1" "3 1" $R3;             CRIT=R3 caso r3_tcp ordenada FALLA "antes=0 en 0 episodio(s)"\n',
                'DESPUES="" fabrica r3_no_vuelve "3 1" "3 1" $R3;           CRIT=R3 caso r3_no_vuelve ordenada FALLA "despues=0 en 0"\n',
                'DESPUES=299 fabrica r3_poco "3 1" "3 1" $R3;               CRIT=R3 caso r3_poco ordenada FALLA "el estado no se restauro"\n',
                'DESPUES=300 fabrica r3_justo "3 1" "3 1" $R3;              CRIT=R3 caso r3_justo ordenada PASA "razon=0.500"\n',
                'fabrica r3_sin_corte "3 1" "3 1" $R3; sed -i \'/linea_fw_parado/d\' "$TMP/r3_sin_corte/tiempos.txt"\n',
                'CRIT=R3 caso r3_sin_corte ordenada FALLA "sin linea_fw_parado"\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_veredicto_r3.py 1')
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
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
