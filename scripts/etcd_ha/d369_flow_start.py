#!/usr/bin/env python3
# d369_flow_start.py - DAY369 [FLOW-START-D369]. Uso, en la raiz del repo: python3 scripts/etcd_ha/d369_flow_start.py 1|2
#   1: el sniffer escribe en flow_start_time la hora del flujo, y su test     2: control en mitre-check, y sus casos
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'sniffer/include/flow/sharded_flow_manager.hpp': (
            '88d7f52001d1bcbbdb264dbee1ab4c1502072ab615a5bb1c39af2f7302c84498',
            '5324e64059e43193238809d435555a144acde51263ba34bf14fcc290e686477b', [
            (41, 42, [
                '    // [FLOW-START-D369] Devuelve la hora de inicio del flujo del paquete, en epoch ns: la marca del paquete que lo abrio\n',
                '    // mas ancla_ns (REALTIME - MONOTONIC), convertida una sola vez, al abrirlo. No se recalcula con cada paquete: el\n',
                '    // ancla se relee cada anchor_period_s y varia (hasta 510 us en un mismo fichero del bronce, medido DAY369), y un\n',
                '    // microsegundo de diferencia ya es otro flow_uid. 0 = tabla sin inicializar. Sin ancla, la hora va en MONOTONIC.\n',
                '    uint64_t add_packet(const FlowKey& key, const SimpleEvent& event, int64_t ancla_ns = 0);\n',
            ]),
            (82, 82, [
                '        uint64_t inicio_epoch_ns = 0;  // [FLOW-START-D369] se fija al abrir el flujo\n',
            ]),
        ]),
        'sniffer/include/flow_start.hpp': (
            None,
            '1ad8b489b761c152096eba5e428cab806108ff2a00ecbff31458a06aa1718d59', [
            (0, 0, [
                '// sniffer/include/flow_start.hpp - [FLOW-START-D369] DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001\n',
                '// flow_start_time es la hora en que se abrio el FLUJO, no la del paquete: con ella se calcula flow_uid (ADR-052), y con\n',
                '// la del paquete cada paquete era un flujo nuevo en el grafo (medido DAY369: 8 848 111 inicios en 8 858 695 filas).\n',
                '// La hora la fija ShardedFlowManager::add_packet, en epoch y una sola vez, al abrir el flujo.\n',
                '#pragma once\n',
                '\n',
                '#include <cstdint>\n',
                '\n',
                'namespace argus::flowstart {\n',
                '\n',
                '// inicio_ns: lo que devolvio add_packet. 0 = el paquete no paso por la tabla (sin inicializar, que ya lo dice con un\n',
                '// ERROR): se escribe la hora del paquete.\n',
                'template <typename Features>\n',
                'void escribir(Features& features, uint64_t inicio_ns, uint64_t paquete_ns) {\n',
                '    const uint64_t ns = inicio_ns != 0 ? inicio_ns : paquete_ns;\n',
                '    auto* ts = features.mutable_flow_start_time();\n',
                "    ts->set_seconds(static_cast<int64_t>(ns / 1'000'000'000ULL));\n",
                "    ts->set_nanos(static_cast<int32_t>(ns % 1'000'000'000ULL));\n",
                '}\n',
                '\n',
                '}  // namespace argus::flowstart\n',
            ]),
        ]),
        'sniffer/include/ring_consumer.hpp': (
            '12054056fbd998cead712215e3feaa92dba8b6fb4c17311db0fc94c736dccb3a',
            '9cdead87d97e90cd5d5fe8ee76e53954534cf1b5f6d277126826a7ba18783d3f', [
            (85, 85, [
                '    uint64_t flow_start_epoch_ns = 0;  // [FLOW-START-D369] inicio del flujo en el instante del paquete\n',
            ]),
        ]),
        'sniffer/src/flow/sharded_flow_manager.cpp': (
            '14ebeb0615dbdda1cba3ca42c191e13666ee65966a09fa97ac92b1c43a2c910e',
            '393b94da69adabb3b60f7dd7fdfff8a3514abbef652f162dcf507c4b04b59501', [
            (3, 3, [
                '#include "timebase.hpp"  // [FLOW-START-D369] epoch_ns\n',
            ]),
            (48, 49, [
                'uint64_t ShardedFlowManager::add_packet(const FlowKey& key, const SimpleEvent& event, int64_t ancla_ns) {\n',
            ]),
            (51, 52, [
                '        return 0;\n',
            ]),
            (79, 79, [
                '        entry.inicio_epoch_ns = ::argus::timebase::epoch_ns(event.timestamp, ancla_ns);  // [FLOW-START-D369]\n',
                '        const uint64_t inicio = entry.inicio_epoch_ns;\n',
            ]),
            (85, 85, [
                '        return inicio;\n',
            ]),
            (94, 94, [
                '            it->second.inicio_epoch_ns = ::argus::timebase::epoch_ns(event.timestamp, ancla_ns);  // [FLOW-START-D369]\n',
            ]),
            (105, 105, [
                '        return it->second.inicio_epoch_ns;\n',
            ]),
        ]),
        'sniffer/src/userspace/ring_consumer.cpp': (
            '40d5820aabd677ea1b7c633670e4e335301849d81b1c9e936344898498552f3c',
            '7092b316267e999379fb981c66e5f531b013ef8543224600722436ae6905f364', [
            (14, 14, [
                '#include "flow_start.hpp"  // [FLOW-START-D369]\n',
            ]),
            (697, 698, [
                '    // [FLOW-START-D369] el inicio del flujo se toma aqui, en el instante del paquete: en el hilo que rellena el evento, el\n',
                '    // flujo ya puede haber caducado o ser otro\n',
                '    const uint64_t flow_start_epoch_ns =\n',
                '        flow_manager.add_packet(flow_key, event, tb_anchor_ns_.load(std::memory_order_relaxed));\n',
            ]),
            (801, 802, [
                '    add_to_batch(QueuedEvent{event, ddos_snap, snap_have_victim, snap_victim, flow_start_epoch_ns});  // [DDOS-SNAP-D290]\n',
            ]),
            (1119, 1122, [
                '    // Hora del paquete. [TIMEBASE-D295:FLOWSTART] epoch derivado (mono + ancla), como event_timestamp: el bronce\n',
            ]),
            (1125, 1127, [
                '    // [FLOW-START-D369] flow_start_time: la hora del flujo, no la del paquete\n',
                '    ::argus::flowstart::escribir(*features, queued ? queued->flow_start_epoch_ns : 0, fst_epoch_ns);\n',
            ]),
        ]),
        'sniffer/tests/test_flow_expiry.cpp': (
            '6e4ea8f59b80b0a964296ecfd7b15f582bec8e590170eb347892937120163029',
            '3cf02a0ad8cf3d598b2617773046bada9a2ca7dc7adfe1c14587af9d2c900233', [
            (6, 7, [
                '//      contadas, y el matiz de la LRU con marcas desordenadas;\n',
                '//   3. [FLOW-START-D369] hora de inicio del flujo (add_packet la devuelve; flow_start.hpp la escribe).\n',
            ]),
            (10, 10, [
                '#include "flow_start.hpp"\n',
            ]),
            (248, 248, [
                '// [FLOW-START-D369] Va detras de pruebas_tabla: usa su tabla (1 shard, 4 flujos, inactividad 10 s, tope activo 60 s).\n',
                'struct MarcaFalsa {\n',
                '    int64_t s = -1;\n',
                '    int32_t n = -1;\n',
                '    void set_seconds(int64_t v) { s = v; }\n',
                '    void set_nanos(int32_t v) { n = v; }\n',
                '};\n',
                'struct RasgosFalsos {\n',
                '    MarcaFalsa m;\n',
                '    MarcaFalsa* mutable_flow_start_time() { return &m; }\n',
                '};\n',
                '\n',
                'void pruebas_inicio() {\n',
                '    auto& mgr = ShardedFlowManager::instance();\n',
                "    constexpr int64_t ANCLA = 1'798'000'000'123'456'789;\n",
                '    const auto entra = [&](uint32_t id, uint64_t ts, int64_t ancla) {\n',
                '        return mgr.add_packet(clave(id), paquete(id, ts), ancla);\n',
                '    };\n',
                '    const auto epoch = [](uint64_t ts, int64_t ancla) { return ts + static_cast<uint64_t>(ancla); };\n',
                '    // una conexion larga: 600 paquetes cada 100 ms y el ancla movida en cada uno (hasta 510 us): un solo inicio\n',
                '    {\n',
                '        int distintos = 0;\n',
                '        for (uint64_t i = 0; i < 600; ++i) {\n',
                '            const int64_t ancla = ANCLA + static_cast<int64_t>((i * 7919) % 511) * 1000;\n',
                '            if (entra(40, 400 * S + i * (S / 10), ancla) != epoch(400 * S, ANCLA)) ++distintos;\n',
                '        }\n',
                '        comprobar(distintos == 0, "inicio: 600 paquetes de un flujo, un solo inicio aunque el ancla se mueva");\n',
                '        vaciar();\n',
                '    }\n',
                '    // dos flujos a la vez: cada uno el suyo, sin mezclarse\n',
                '    {\n',
                '        const uint64_t a = entra(41, 500 * S, ANCLA);\n',
                '        const uint64_t b = entra(42, 501 * S, ANCLA);\n',
                '        comprobar(a == epoch(500 * S, ANCLA) && b == epoch(501 * S, ANCLA) && entra(41, 502 * S, ANCLA) == a &&\n',
                '                      entra(42, 503 * S, ANCLA) == b,\n',
                '                  "inicio: dos flujos intercalados conservan cada uno el suyo");\n',
                '        vaciar();\n',
                '    }\n',
                '    // caducado: el paquete siguiente abre otro flujo, con su hora y el ancla de ese momento\n',
                '    {\n',
                '        const uint64_t a = entra(43, 600 * S, ANCLA);\n',
                '        mgr.cleanup_expired_flows(611 * S);\n',
                '        const uint64_t b = entra(43, 612 * S, ANCLA + 1000);\n',
                '        comprobar(a == epoch(600 * S, ANCLA) && b == epoch(612 * S, ANCLA + 1000), "inicio: tras caducar, inicio nuevo");\n',
                '        vaciar();\n',
                '    }\n',
                '    // tope de duracion activa: el corte abre flujo nuevo con inicio nuevo, y los siguientes lo conservan\n',
                '    {\n',
                '        entra(44, 700 * S, ANCLA);\n',
                '        const uint64_t antes = entra(44, 759 * S, ANCLA);\n',
                '        const uint64_t corte = entra(44, 761 * S, ANCLA + 2000);\n',
                '        const uint64_t luego = entra(44, 762 * S, ANCLA + 9000);\n',
                '        comprobar(antes == epoch(700 * S, ANCLA) && corte == epoch(761 * S, ANCLA + 2000) && luego == corte,\n',
                '                  "inicio: el tope activo abre inicio nuevo y se conserva");\n',
                '        vaciar();\n',
                '    }\n',
                '    // desalojado por la LRU (4 huecos) y vuelto: inicio nuevo\n',
                '    {\n',
                '        for (uint32_t id = 50; id < 55; ++id) entra(id, (800 + id) * S, ANCLA);\n',
                '        comprobar(entra(50, 860 * S, ANCLA) == epoch(860 * S, ANCLA), "inicio: tras un desalojo, inicio nuevo");\n',
                '        vaciar();\n',
                '    }\n',
                '    // salto del reloj de pared a mitad del flujo (NTP): el flujo abierto conserva su inicio; el nuevo, ancla nueva\n',
                '    {\n',
                '        const uint64_t a = entra(60, 900 * S, ANCLA);\n',
                '        const int64_t salto = ANCLA + static_cast<int64_t>(3600 * S);\n',
                '        comprobar(entra(60, 901 * S, salto) == a && entra(61, 901 * S, salto) == epoch(901 * S, salto),\n',
                '                  "inicio: un salto de reloj no parte el flujo abierto");\n',
                '        vaciar();\n',
                '    }\n',
                '    // escritura en el evento: la del flujo si la hay; si no (0), la del paquete\n',
                '    {\n',
                '        RasgosFalsos r;\n',
                "        argus::flowstart::escribir(r, 1'798'000'400'123'456'789ULL, 1'798'000'500'000'000'001ULL);\n",
                '        comprobar(r.m.s == 1\'798\'000\'400 && r.m.n == 123\'456\'789, "escribir: la hora del flujo, no la del paquete");\n',
                "        argus::flowstart::escribir(r, 0, 1'798'000'500'000'000'001ULL);\n",
                '        comprobar(r.m.s == 1\'798\'000\'500 && r.m.n == 1, "escribir: sin inicio, la hora del paquete");\n',
                '    }\n',
                '}\n',
                '\n',
            ]),
            (251, 251, [
                '    comprobar(ShardedFlowManager::instance().add_packet(clave(1), paquete(1, S), 1) == 0,\n',
                '              "inicio: con la tabla sin inicializar, 0");\n',
            ]),
            (253, 253, [
                '    pruebas_inicio();\n',
            ]),
        ]),
    },
    '2': {
        'scripts/flow_start_bronce.py': (
            None,
            '7fd2b5191a304a977d69f990c7fec4d5d334c097cf09caebd4ffbf396a266984', [
            (0, 0, [
                '#!/usr/bin/env python3\n',
                '# flow_start_bronce.py - [FLOW-START-D369] DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001: comprueba en un bronce de aRGus que\n',
                '# flow_start (columnas 6 y 7) es la hora del flujo y no la de cada paquete.\n',
                '# El bronce tiene que ser de un solo arranque del pipeline (event_id lleva la hora MONOTONIC, que vuelve a empezar).\n',
                '# Lo que debe cumplirse siempre: dos filas seguidas de la misma tupla (un sentido)\n',
                '# separadas menos de la mitad de flow_table.idle_timeout_s, son del mismo flujo y llevan el mismo flow_start. La mitad,\n',
                '# y no el tiempo entero, porque la limpieza mira el reloj y no la marca del paquete.\n',
                '# Lo romper\xeda sin ser un fallo: un tope active_timeout_s distinto de 0 (se rechaza: no se puede comprobar), un reinicio\n',
                '# del sniffer dentro del fichero o un desalojo con la tabla llena.\n',
                '# La hora de cada paquete sale de event_id (<mono_ns>_<xor>); las filas con otro event_id (sint\xe9ticas) no se miran.\n',
                '# Una pasada: lineal.\n',
                '# Uso: python3 -I scripts/flow_start_bronce.py --config sniffer/config/sniffer.json BRONCE\n',
                '# Salida: una l\xednea \xab[FLOW-START] filas=N otras=O tuplas=T pares=P partidos=X inicios=I\xbb.\n',
                '# rc: 0 bien; 1 hay pares partidos; 3 ning\xfan par que comparar; 2 uso o configuraci\xf3n; 4 no se puede leer.\n',
                'import argparse\n',
                'import csv\n',
                'import json\n',
                'import re\n',
                'import sys\n',
                '\n',
                'CAMPOS = 19\n',
                'NS = 1000000000\n',
                "ID_FLUJO = re.compile(r'^(\\d+)_\\d+$')\n",
                '\n',
                '\n',
                'def leer_inactividad_ns(ruta):\n',
                "    with open(ruta, encoding='utf-8') as f:\n",
                "        tabla = json.load(f)['flow_table']\n",
                "    idle, tope = tabla['idle_timeout_s'], tabla['active_timeout_s']\n",
                '    if isinstance(idle, bool) or not isinstance(idle, int) or not 1 <= idle <= 86400:\n',
                "        raise ValueError('flow_table.idle_timeout_s=%r: entero en [1, 86400]' % (idle,))\n",
                '    if tope != 0:\n',
                "        raise ValueError('flow_table.active_timeout_s=%r: con tope de duraci\xf3n no se puede comprobar' % (tope,))\n",
                '    return idle * NS\n',
                '\n',
                '\n',
                'def main(argv):\n',
                '    ap = argparse.ArgumentParser()\n',
                "    ap.add_argument('--config', required=True)\n",
                "    ap.add_argument('bronce')\n",
                '    try:\n',
                '        a = ap.parse_args(argv)\n',
                '    except SystemExit:\n',
                '        return 2\n',
                '    try:\n',
                '        margen = leer_inactividad_ns(a.config) // 2\n',
                '    except (OSError, ValueError, KeyError, TypeError) as e:\n',
                "        print('[FLOW-START] FALLA: configuraci\xf3n %s: %s: %s' % (a.config, type(e).__name__, e))\n",
                '        return 2\n',
                '    ultima = {}\n',
                '    filas = otras = pares = partidos = inicios = 0\n',
                "    ejemplo = ''\n",
                '    try:\n',
                "        with open(a.bronce, encoding='utf-8', newline='') as ent:\n",
                '            for f in csv.reader(ent):\n',
                "                m = ID_FLUJO.match(f[2]) if len(f) == CAMPOS and f[1] == 'argus' else None\n",
                '                if m is None or not (f[5].isdigit() and f[6].isdigit()):\n',
                '                    otras += 1\n',
                '                    continue\n',
                '                filas += 1\n',
                '                mono, inicio = int(m.group(1)), int(f[5]) * NS + int(f[6])\n',
                '                tupla = (f[7], f[9], f[8], f[10], f[11])\n',
                '                previa = ultima.get(tupla)\n',
                '                ultima[tupla] = (mono, inicio)\n',
                '                if previa is None:\n',
                '                    inicios += 1\n',
                '                    continue\n',
                '                inicios += previa[1] != inicio\n',
                '                if abs(mono - previa[0]) >= margen:\n',
                '                    continue\n',
                '                pares += 1\n',
                '                if previa[1] != inicio:\n',
                '                    partidos += 1\n',
                '                    if not ejemplo:\n',
                "                        ejemplo = '%s:%s > %s:%s %s: %d y %d ns' % (tupla + (previa[1], inicio))\n",
                '    except (OSError, UnicodeDecodeError, csv.Error) as e:\n',
                "        print('[FLOW-START] FALLA: %s: %s' % (a.bronce, e))\n",
                '        return 4\n',
                "    print('[FLOW-START] filas=%d otras=%d tuplas=%d pares=%d partidos=%d inicios=%d'\n",
                '          % (filas, otras, len(ultima), pares, partidos, inicios))\n',
                '    if partidos:\n',
                "        print('[FLOW-START] FALLA: el mismo flujo con dos inicios; el primero, ' + ejemplo)\n",
                '        return 1\n',
                '    return 0 if pares else 3\n',
                '\n',
                '\n',
                "if __name__ == '__main__':\n",
                '    sys.exit(main(sys.argv[1:]))\n',
            ]),
        ]),
        'scripts/mitre_start.sh': (
            'd9c48bc40215091de7afde97d1e1d885fe073abaf653376a10beb6a282175830',
            '1b355f11c8f57cdcf37a9a9c59e553ff141c97fbef5b629b0ff0c21e1a225dce', [
            (86, 86, [
                '# [FLOW-START-D369] cada flujo con un solo flow_start (lo juzga mitre_veredicto.sh); sobre el bronce sin filtrar, que es\n',
                '# de un solo arranque del pipeline (mitre-check parte de uno limpio)\n',
                'python3 -I scripts/flow_start_bronce.py --config sniffer/config/sniffer.json "$HLAB/argus-$STAMP.bronce.csv"\n',
            ]),
        ]),
        'scripts/mitre_veredicto.sh': (
            '7f19fc3681460afa42f30aa83043ca791e9e7528ef33ccb70aa32969b638154f',
            '9a7b8bd22f63bfd04ce56c5efb945a99806983627235eadcc53d2ae4933b7b15', [
            (10, 10, [
                '# [FLOW-START-D369] y aRGus, un solo flow_start por flujo: l\xednea \xab[FLOW-START] ... pares=P partidos=0\xbb con P > 0.\n',
            ]),
            (33, 33, [
                '  /^\\[FLOW-START\\] filas=/             { for (i = 2; i <= NF; i++) { split($i, kv, "=")\n',
                '                                           if (kv[1] == "pares") pa = kv[2] + 0; else if (kv[1] == "partidos") { pt = kv[2] + 0; vf = 1 } }; next }\n',
            ]),
            (42, 42, [
                '    c = (vf && pa > 0 && pt == 0); printf "  %s  argus: un solo flow_start por flujo (%s)\\n", (c ? "OK   " : "FALLA"), (vf ? "pares=" pa " partidos=" pt : "sin dato"); ok = ok && c\n',
            ]),
        ]),
        'scripts/test_mitre_ventana.sh': (
            'a17bb7a9b4a2b3bf186942999a68d1b44fc1dbeed54388939bd1722a02c043fd',
            '3c3f7a9c34fc2da162589a663adf066f135254150c8c271fc763a1d7cbf3ba6f', [
            (56, 56, [
                '# --- [FLOW-START-D369] flow_start_bronce.py: un solo flow_start por flujo\n',
                'FS="python3 -I $RAIZ/scripts/flow_start_bronce.py"; CFG="$RAIZ/sniffer/config/sniffer.json"\n',
                'paq() { # mono_s inicio_s [puerto]   (fila de aRGus: event_id = <mono_ns>_<xor>)\n',
                '  echo "1,argus,${1}000000000_9,n,1:c=,$2,123456789,$A,$VI,${3:-40000},2382,TCP,BENIGN,RAW,0.0,0.0,0.0,D,h"\n',
                '}\n',
                '{ for i in 0 1 2 3 4; do paq $((5000 + i)) $T0; done; paq 5001 $((T0 + 1)) 41000; fila argus $T0 $A $VI; } > "$T/f1.csv"\n',
                's=$($FS --config "$CFG" "$T/f1.csv"); r=$?\n',
                'espera "F1 la hora del flujo: 4 pares, 0 partidos; la fila sin hora de paquete no cuenta" 0 $r "$s" \'filas=6 otras=1 tuplas=2 pares=4 partidos=0 inicios=2\'\n',
                'for i in 0 1 2 3 4; do paq $((5000 + i)) $((T0 + i)); done > "$T/f2.csv"\n',
                's=$($FS --config "$CFG" "$T/f2.csv"); r=$?\n',
                'espera "F2 la hora de cada paquete (antes de DAY369) -> rc 1" 1 $r "$s" \'pares=4 partidos=4 inicios=5 .*FALLA\'\n',
                '{ paq 5000 $T0; paq 5001 $T0; paq 5400 $((T0 + 400)); paq 5401 $((T0 + 400)); } > "$T/f3.csv"\n',
                's=$($FS --config "$CFG" "$T/f3.csv"); r=$?\n',
                'espera "F3 caducado (400 s callado): otro inicio, y no es un fallo" 0 $r "$s" \'pares=2 partidos=0 inicios=2\'\n',
                '{ paq 5001 $T0; paq 5000 $T0; paq 5002 $T0; } > "$T/f4.csv"\n',
                's=$($FS --config "$CFG" "$T/f4.csv"); r=$?\n',
                'espera "F4 filas desordenadas del mismo flujo" 0 $r "$s" \'pares=2 partidos=0 inicios=1\'\n',
                's=$($FS --config "$CFG" "$T/b3.csv"); r=$?\n',
                'espera "F5 sin pares que comparar -> rc 3" 3 $r "$s" \'pares=0\'\n',
                'echo \'{"flow_table": {"idle_timeout_s": 300, "active_timeout_s": 600}}\' > "$T/tope.json"\n',
                's=$($FS --config "$T/tope.json" "$T/f1.csv"); r=$?\n',
                'espera "F6 con tope de duraci\xf3n no se puede comprobar -> rc 2" 2 $r "$s" \'active_timeout_s=600\'\n',
                's=$($FS --config "$CFG" "$T/no_existe.csv"); r=$?\n',
                'espera "F7 bronce inexistente -> rc 4" 4 $r "$s" \'FALLA\'\n',
                '\n',
                '# --- [FLOW-START-D369] mitre_veredicto.sh --solo: la l\xednea del control decide\n',
                'salida() { # linea_flow_start\n',
                '  for x in argus suricata zeek; do echo "[MITRE-VENTANA] sensor=$x filas=9 dentro=9 fuera=0 malas=0 ataque=5 -> x"; done\n',
                '  [ -z "$1" ] || echo "$1"\n',
                "  printf '%s\\n' '-- sensores en el grafo --' 'argus|9' 'suricata|9' 'zeek|9' '(3 filas)' '-- invariante (debe ser 0) --' 0 '(1 filas)' \\\n",
                "    '-- flujos corroborados cross-sensor (EL TITULAR) --' 7 '(1 filas)'\n",
                '}\n',
                'juzga() { salida "$1" > "$T/v.txt"; bash "$RAIZ/scripts/mitre_veredicto.sh" --solo "$T/v.txt" 2>&1; }\n',
                "s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=2 pares=7 partidos=0 inicios=2'); r=$?\n",
                'espera "R1 todo bien -> PASA" 0 $r "$s" \'un solo flow_start por flujo .pares=7 partidos=0.*VEREDICTO PASA\'\n',
                "s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=2 pares=7 partidos=7 inicios=9'); r=$?\n",
                'espera "R2 flujos partidos -> FALLA" 1 $r "$s" \'FALLA  argus: un solo flow_start.*VEREDICTO FALLA\'\n',
                "s=$(juzga '[FLOW-START] filas=9 otras=0 tuplas=9 pares=0 partidos=0 inicios=9'); r=$?\n",
                'espera "R3 nada que comparar -> FALLA" 1 $r "$s" \'FALLA  argus: un solo flow_start\'\n',
                "s=$(juzga ''); r=$?\n",
                'espera "R4 sin la l\xednea del control -> FALLA" 1 $r "$s" \'FALLA  argus: un solo flow_start por flujo .sin dato\'\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d369_flow_start.py 1|2')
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
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
