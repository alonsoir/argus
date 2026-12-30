#!/usr/bin/env python3
# d370_silencio.py - DAY370 (DDOS-SILENCIO-D370). En la raiz del repo, sobre fix/d370-sniffer-promiscuo:
#   python3 scripts/etcd_ha/d370_silencio.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/ml-heads/diseno_etapa1_histeresis_day298.md': (
            '302a8d1b20a56b28548fcf34237982d7c50ce4707574da2f640e83a42e37a416',
            '7c09b56f1b340379b6ee983c4a82ba0bbd54eee79b57a7d93bff6b7b94f1d30d', [
            (50, 53, [
                '- Una ventana sin tr\xe1fico de la v\xedctima cuenta como pps 0: ratio 0 < k_out y el episodio termina. Por eso no hace\n',
                '  falta publicar v\xedctimas en presi\xf3n ausentes: ausente = sin tr\xe1fico = sin presi\xf3n = NORMAL al sellar.\n',
                '  [DDOS-ETAPA1-D298, paso 2] Desde DAY370 el hueco no cambia la EWMA (antes deca\xeda con alpha): el silencio no ense\xf1a\n',
                '  cu\xe1l es el tr\xe1fico normal de la v\xedctima. [DDOS-SILENCIO-D370]\n',
            ]),
        ]),
        'sniffer/config/sniffer.json': (
            '78d7bef2a819b210ac651ac375da4771aabd640b5083133a5ba6ba701afe79ee',
            'a96992711181547c728d873fcbc8b1ba7f8d70f789ff8af261b30ff8400f2a3c', [
            (140, 141, [
                '    "_doc_ddos_victim_ewma": "[DDOS-HYST-D291] EWMA por victima {dst_ip, proto} con histeresis. ratio = pps_ventana / max(EWMA previa, floor_pps). Entra en bajo_presion con ratio >= k_in si la clave lleva >= warm_windows ventanas vistas; sale con ratio < k_out. Fuera del estado la EWMA aprende con alpha; dentro se CONGELA ([DDOS-ETAPA1-D298]: con alfa lento absorbia un ataque sostenido en ~15-25 min, medido DAY297-298). Una clave fria (menos de warm_windows ventanas vistas) entra con pps >= abs_pps. Una ventana sin trafico de la victima la saca del estado y no cambia su EWMA [DDOS-SILENCIO-D370]. Si un campo falta, no es numerico o esta fuera de rango, se usa el defecto y el log muestra [CONFIG-DEFAULT]; el sniffer arranca igual. Regla cruzada: k_out < k_in. Defectos medidos DAY291 (offline 18 dias + pilotos 30/60 pps). La linea [DDOS-HYST] del log muestra los valores activos.",\n',
            ]),
        ]),
        'sniffer/include/ddos_contract_v2.hpp': (
            '45b4dfcf016b42abc56179fe34774ba7d595afe0e82ba6283328e0a61ca397ce',
            '751288b968c9fca3400787eebc071dfb8fdc00579d1ece830b87353792fdd922', [
            (44, 45, [
                '// clave FRIA entra con pps >= abs_pps; una ventana sin trafico termina el episodio y no toca la EWMA. Medido DAY291: sin\n',
            ]),
            (119, 122, [
                '// [DDOS-SILENCIO-D370] Las ventanas sin trafico terminan el episodio, si lo habia, y no ensenan nada: la EWMA se queda como\n',
                '// estaba. Antes contaban como pps 0 y la bajaban: tras un corte de 11 s, una victima estable de 30 pps o mas volvia con\n',
                '// ratio >= k_in, entraba en bajo_presion con la base por los suelos y ya no salia (medido DAY370).\n',
                '// [DDOS-ETAPA1-D298] Dentro de bajo_presion la EWMA no cambia (congelada: no aprende del trafico de presion). Entrada: clave caliente con\n',
            ]),
            (131, 135, [
                '        if (gap > 1) s.bajo_presion = false;  // ventanas sin trafico = pps 0 < k_out: el episodio termino\n',
            ]),
        ]),
        'sniffer/tests/test_ddos_victim_board.cpp': (
            'b9c6d023d022cb580a57795dd7222d1a19af29bbb9518266451ab8e18ad0cb93',
            'e139e1965fb471784f419a4502a397abe2b590f1f018dd6027fbd804849e8589', [
            (377, 378, [
                '        // 11d. 100 ventanas sin trafico: la EWMA no cambia -> el mismo ratio que antes del hueco [DDOS-SILENCIO-D370]\n',
            ]),
            (379, 380, [
                '        CHECK(std::fabs(k.lookup(GW, UDP).rate_ratio - r2) < 1e-4f);\n',
            ]),
            (439, 440, [
                '    //     una ventana sin trafico termina el episodio, estado de la victima en el tablero\n',
            ]),
            (505, 506, [
                '        //      sin trafico y vuelve a 20 -> ratio 20 / 19,70 = 1,015: NORMAL\n',
            ]),
            (514, 515, [
                '        CHECK(std::fabs(g_47.rate_ratio - 1.015f) < 0.01f);\n',
            ]),
            (518, 518, [
                '    }\n',
                '\n',
                '    // 16. [DDOS-SILENCIO-D370] un corte no ensena: victima estable de 55 pps, cortes de 11 s, 180 s y casi una hora\n',
                '    {\n',
                '        namespace dd = ::argus::ddos;\n',
                '        auto win1s = [](uint64_t i, uint64_t pkts, uint32_t ip) {\n',
                "            DdosWindow w = make_window(i * 1'000'000'000ULL, (i + 1) * 1'000'000'000ULL);\n",
                '            if (pkts) w.victims.push_back({ip, 6u, pkts, pkts * 482});\n',
                '            return w;\n',
                '        };\n',
                '        for (const uint64_t corte : {uint64_t{11}, uint64_t{180}, uint64_t{3500}}) {\n',
                '            // 16a. el trafico vuelve como estaba: ni entra en presion ni cambia el ratio\n',
                '            // 16b. vuelve con un ataque de 300 pps: entra en la primera ventana, y al cesar el ataque sale\n',
                '            DdosVictimBoard igual, ataque;\n',
                '            for (uint64_t i = 1; i <= 300; ++i) {\n',
                '                igual.publish_window(i, win1s(i, 55, GW));\n',
                '                ataque.publish_window(i, win1s(i, 55, GW));\n',
                '            }\n',
                '            const uint64_t v = 301 + corte;\n',
                '            bool nunca = true, siempre = true;\n',
                '            for (uint64_t i = v; i < v + 60; ++i) {\n',
                '                igual.publish_window(i, win1s(i, 55, GW));\n',
                '                const auto r = igual.lookup(GW, 6u);\n',
                '                if (r.estado != dd::VictimEwmaEstado::Normal || std::fabs(r.rate_ratio - 1.0f) > 0.01f) nunca = false;\n',
                '                ataque.publish_window(i, win1s(i, 300, GW));\n',
                '                if (ataque.lookup(GW, 6u).estado != dd::VictimEwmaEstado::BajoPresion) siempre = false;\n',
                '            }\n',
                '            ataque.publish_window(v + 60, win1s(v + 60, 55, GW));\n',
                '            CHECK(nunca);\n',
                '            CHECK(siempre);\n',
                '            CHECK(ataque.lookup(GW, 6u).estado == dd::VictimEwmaEstado::Normal);\n',
                '        }\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d370_silencio.py 1')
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
