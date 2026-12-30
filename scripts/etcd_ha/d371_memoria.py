#!/usr/bin/env python3
# d371_memoria.py - DAY371 (DDOS-MEMORIA-D371). En la raiz del repo, sobre fix/d371-ipv6-reenvio con d371_accept_ra.py 1:
#   python3 scripts/etcd_ha/d371_memoria.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/operaciones/GUIA_OPERACIONES.md': (
            'f4648459fb67412d86cbea2fa6bcefce5730aa967b9aab2e048db94f7010e41a',
            '8a7d281a34b772343ffb774ee5ba6dec34dfb234c70addf91dee202d59d2c87d', [
            (107, 107, [
                'Una v\xedctima ya conocida se recuerda aunque est\xe9 apagada (`ddos_victim_memoria_ventanas`, 35 d\xedas por defecto); una que\n',
                'apenas se ha visto, una hora. El tiempo con el sniffer parado tambi\xe9n cuenta.\n',
                '\n',
            ]),
            (116, 116, [
                '- `[DDOS-ESTADO] AVISO tabla de victimas llena: olvidadas N ...`: hay m\xe1s v\xedctimas que `ddos_victim_memoria_max`. Se\n',
                '  olvidan primero las que apenas se han visto y despu\xe9s las que m\xe1s tiempo llevan sin tr\xe1fico. Si la red es\n',
                '  grande, subir el tope. Si no lo es, alguien est\xe1 enviando tr\xe1fico a muchas direcciones distintas: investigarlo.\n',
            ]),
            (123, 124, [
                '  - `cabecera desconocida`: normal una sola vez, al actualizar desde una versi\xf3n anterior a DAY371. Si no es\n',
                '    ese caso, como el siguiente.\n',
                '  - `columnas desconocidas`, `fila N mal formada`, `filas le\xeddas distintas`: el\n',
            ]),
        ]),
        'scripts/testing/config_resumen_vm.sh': (
            '4eb6cea14c8f31cab867aec6a3b2fa0bbc808e5c868552635c0bd3323eb52f84',
            'd32d25150ae6a3b7a82f9af46c5db585fa1f2c81bb4025474a740ea6290d0ae6', [
            (120, 121, [
                '  # [CONFIG-CAMPOS-D362] adem\xe1s de los 8 de etcd: los 28 de antes y los 44 que se le\xedan en directo, con la regla com\xfan,\n',
                '  # y los dos de [DDOS-MEMORIA-D371].\n',
            ]),
            (123, 124, [
                '  n=$(grep "^\\[CONFIG\\] comp=$COMP .* origen=json " "$T/bien.log" | grep -vc " campo=etcd\\."); [ "$n" = 71 ]; ver $? "C1 sus otros 71 campos del JSON, cada uno dicho ($n)"\n',
            ]),
        ]),
        'scripts/timebase/test_d303_veredicto_r2.sh': (
            '9563e2b7bb0f80e04efd41a3702f243de2122c5ef9ae799718ed548d254956fa',
            'd98ec23027f580457904e7fd5b894c55352689d3057d174fb5080b2fb16d6e3a', [
            (37, 38, [
                '  { echo "argus-ddos-victim-estado v2"; echo "volcado_wall_ns=1797369866000000000 interval_ms=1000 filas=${CABECERA:-$#}"\n',
            ]),
        ]),
        'sniffer/config/sniffer.json': (
            'a96992711181547c728d873fcbc8b1ba7f8d70f789ff8af261b30ff8400f2a3c',
            'af88769b74d84e79b167a350050356ac8fa46eb108230f721a4d2af35fa7330b', [
            (153, 154, [
                '    "_doc_ddos_victim_ewma_evict_windows": "entero, rango [60, 86400], defecto 3600. Ventanas sin aparecer tras las que se olvida una clave sin historia (vista en menos de ddos_victim_ewma_warm_windows ventanas).",\n',
            ]),
            (155, 155, [
                '    "_doc_ddos_victim_memoria_ventanas": "entero, rango [3600, 31536000], defecto 3024000 (35 dias con ventanas de 1000 ms). [DDOS-MEMORIA-D371] Ventanas sin aparecer tras las que se olvida una victima con historia (vista en ddos_victim_ewma_warm_windows ventanas o mas): cubre los equipos que se encienden una vez al mes. El tiempo con el sniffer parado cuenta. Si es menor que ddos_victim_ewma_evict_windows, vale este ultimo. Si falta o esta fuera de rango: defecto con [CONFIG-DEFAULT].",\n',
                '    "ddos_victim_memoria_ventanas": 3024000,\n',
                '    "_doc_ddos_victim_memoria_max": "entero, rango [1000, 1000000], defecto 200000. [DDOS-MEMORIA-D371] Victimas {dst_ip, proto} recordadas como mucho. Si se supera, se olvidan primero las que no tienen historia y despues las que mas tiempo llevan sin trafico, con aviso [DDOS-ESTADO] en el log (docs/operaciones/GUIA_OPERACIONES.md). Defecto SEGURO, no optimo. Si falta o esta fuera de rango: defecto con [CONFIG-DEFAULT].",\n',
                '    "ddos_victim_memoria_max": 200000,\n',
            ]),
            (161, 163, [
                '    "_doc_ddos_victim_estado_max_edad_ventanas": "entero, rango [60, 31536000], defecto 3024000 (35 dias con ventanas de 1000 ms, como ddos_victim_memoria_ventanas). [DDOS-ESTADO-PERSIST-D299] Un volcado mas viejo se descarta al arrancar (aviso y arranque en frio). Largo a proposito: un DDoS puede durar dias y el estado restaurado se corrige solo (una victima normal reaprende en unas 10 ventanas; una bajo presion sale cuando su trafico vuelve a la base). Tambien se descarta un volcado con fecha futura o con otro ddos_kernel_agg_interval_ms. Defecto SEGURO, no optimo.",\n',
                '    "ddos_victim_estado_max_edad_ventanas": 3024000\n',
            ]),
        ]),
        'sniffer/include/ddos_contract_v2.hpp': (
            '751288b968c9fca3400787eebc071dfb8fdc00579d1ece830b87353792fdd922',
            '6b1d2a158dc008af157648cee00b60202f876db075b55fe104086254bcefc7a3', [
            (57, 58, [
                '    uint64_t evict_windows = 3600;  // ventanas sin aparecer -> la clave se olvida, si no tiene historia\n',
                '    uint64_t memoria_ventanas = 3024000;  // [DDOS-MEMORIA-D371] idem para una victima con historia (35 dias a 1000 ms)\n',
                '    uint64_t memoria_max = 200000;        // [DDOS-MEMORIA-D371] victimas recordadas como mucho\n',
            ]),
            (62, 63, [
                '    uint64_t estado_max_edad_ventanas = 3024000;  // [DDOS-ESTADO-PERSIST-D299] [DDOS-MEMORIA-D371] caducidad al restaurar\n',
            ]),
            (73, 73, [
                'inline constexpr double kVictimMemoriaMin = 3600.0, kVictimMemoriaMax = 31536000.0;      // [DDOS-MEMORIA-D371]\n',
                'inline constexpr double kVictimMemoriaTopeMin = 1000.0, kVictimMemoriaTopeMax = 1000000.0;  // [DDOS-MEMORIA-D371]\n',
            ]),
            (75, 76, [
                'inline constexpr double kVictimEstadoEdadMin = 60.0, kVictimEstadoEdadMax = 31536000.0;    // [DDOS-ESTADO-PERSIST-D299]\n',
            ]),
            (93, 93, [
                '           victim_ewma_in_range(static_cast<double>(p.memoria_ventanas), kVictimMemoriaMin, kVictimMemoriaMax) &&\n',
                '           victim_ewma_in_range(static_cast<double>(p.memoria_max), kVictimMemoriaTopeMin, kVictimMemoriaTopeMax) &&\n',
            ]),
            (108, 108, [
                '    // [DDOS-MEMORIA-D371] lo que trae una restauracion, para que un reinicio no alargue la memoria de nadie:\n',
                '    uint32_t prestadas = 0;        // ventanas de seen que no son suyas (al restaurar, seen sube a warm_windows)\n',
                '    uint64_t silencio_previo = 0;  // ventanas sin trafico que ya llevaba al arrancar\n',
            ]),
            (109, 109, [
                '\n',
                '// [DDOS-MEMORIA-D371] con historia = vista de verdad en warm_windows ventanas o mas\n',
                'inline bool victim_ewma_con_historia(const VictimEwmaState& s, const VictimEwmaParams& p) noexcept {\n',
                '    return s.seen >= p.warm_windows + s.prestadas;\n',
                '}\n',
                '\n',
                '// Ventanas seguidas sin trafico de la victima, contadas en la ventana seq\n',
                'inline uint64_t victim_ewma_silencio(const VictimEwmaState& s, uint64_t seq) noexcept {\n',
                '    return s.silencio_previo + (seq > s.last_seq ? seq - s.last_seq : 0);\n',
                '}\n',
                '\n',
                '// Una victima con historia se recuerda memoria_ventanas aunque calle; las demas, evict_windows\n',
                'inline bool victim_ewma_olvidada(const VictimEwmaState& s, uint64_t seq, const VictimEwmaParams& p) noexcept {\n',
                '    const uint64_t larga = p.memoria_ventanas > p.evict_windows ? p.memoria_ventanas : p.evict_windows;\n',
                '    return victim_ewma_silencio(s, seq) > (victim_ewma_con_historia(s, p) ? larga : p.evict_windows);\n',
                '}\n',
            ]),
            (124, 125, [
                '// Si la clave reaparece cuando ya estaba olvidada (victim_ewma_olvidada), empieza de cero.\n',
            ]),
            (127, 128, [
                '    if (s.seen > 0 && victim_ewma_olvidada(s, seq, p)) s = VictimEwmaState{};\n',
            ]),
            (140, 140, [
                '    s.silencio_previo = 0;\n',
            ]),
        ]),
        'sniffer/include/ddos_victim_board.hpp': (
            '7ac569f8b6f7894d69ce6e3e75dbdca95143aed586f2bd24cee2b3257008f502',
            '04148e4a52ddd136524ce2bd9fca07ab98d3bc7e7383f34bbc4ad015726f2abf', [
            (36, 36, [
                '#include <vector>  // [DDOS-MEMORIA-D371]\n',
            ]),
            (129, 129, [
                '        ultimo_seq_ = seq;\n',
            ]),
            (130, 130, [
                '        if (ewma_.size() > ewma_params_.memoria_max) recortar_memoria(seq);  // [DDOS-MEMORIA-D371]\n',
                '        if (seq % 60 == 0) avisar_recorte();\n',
            ]),
            (196, 198, [
                '    static constexpr const char* kEstadoCabecera = "argus-ddos-victim-estado v2";\n',
                '    static constexpr const char* kEstadoColumnas = "dst_ip,proto,ewma,seen,bajo_presion,silencio";  // [DDOS-MEMORIA-D371]\n',
            ]),
            (222, 224, [
                "                f << (key >> 32) << ',' << (key & 0xffffffffULL) << ',' << st.ewma << ','\n",
                "                  << st.seen - st.prestadas << ',' << (st.bajo_presion ? 1 : 0) << ','\n",
                "                  << ::argus::ddos::victim_ewma_silencio(st, ultimo_seq_) << '\\n';\n",
            ]),
            (279, 279, [
                '        // [DDOS-MEMORIA-D371] el tiempo parado tambien es silencio\n',
                '        const uint64_t parado = static_cast<uint64_t>(static_cast<double>(r.edad_ns) / (ewma_params_.interval_ms * 1.0e6));\n',
            ]),
            (283, 284, [
                '            unsigned long long ip = 0, proto = 0, seen = 0, silencio = 0;\n',
            ]),
            (286, 287, [
                '            if (std::sscanf(l.c_str(), "%llu,%llu,%lf,%llu,%d,%llu%n", &ip, &proto, &ewma, &seen, &bajo, &silencio,\n',
                '                            &usados) != 6 ||\n',
            ]),
            (288, 289, [
                '                seen > (1ULL << 40) || silencio > (1ULL << 40) || !std::isfinite(ewma) || ewma < 0.0 || (bajo != 0 && bajo != 1)) {\n',
            ]),
            (295, 295, [
                '            st.prestadas = static_cast<uint32_t>(st.seen - seen);\n',
                '            // atacada hasta el momento de parar: no callaba, asi que el tiempo parado no la acerca al olvido\n',
                '            st.silencio_previo = (bajo == 1 && silencio <= 1) ? 0 : silencio + parado;\n',
            ]),
            (378, 378, [
                '    uint64_t ultimo_seq_ = 0;            // [DDOS-MEMORIA-D371] ultima ventana publicada\n',
                '    uint64_t recortadas_ = 0;            // [DDOS-MEMORIA-D371] olvidadas por el tope desde el ultimo aviso\n',
            ]),
            (406, 407, [
                '            if (::argus::ddos::victim_ewma_olvidada(it->second, seq, ewma_params_)) it = ewma_.erase(it);\n',
            ]),
            (409, 409, [
                '    }\n',
                '\n',
                '    // [DDOS-MEMORIA-D371] tabla llena: se olvida hasta el 90 % del tope (asi no se recorta en cada ventana). Primero las que no\n',
                '    // tienen historia y, dentro de cada grupo, las que mas tiempo llevan calladas; las que estan bajo presion, las ultimas.\n',
                '    // Quien haga aparecer direcciones nuevas no echa de la tabla a las conocidas que esten apagadas. Lineal (nth_element).\n',
                '    void recortar_memoria(uint64_t seq) {\n',
                '        const auto orden = [&](const ::argus::ddos::VictimEwmaState& s) -> uint64_t {\n',
                '            const uint64_t silencio = ::argus::ddos::victim_ewma_silencio(s, seq);\n',
                '            if (s.bajo_presion && silencio <= 1) return 0;\n',
                '            const uint64_t callada = std::min<uint64_t>(silencio, (1ULL << 62) - 2) + 1;\n',
                '            return callada + (::argus::ddos::victim_ewma_con_historia(s, ewma_params_) ? 0 : (1ULL << 62));\n',
                '        };\n',
                '        const std::size_t quedan = static_cast<std::size_t>(ewma_params_.memoria_max) / 10 * 9;\n',
                '        std::vector<uint64_t> o;\n',
                '        o.reserve(ewma_.size());\n',
                '        for (const auto& kv : ewma_) o.push_back(orden(kv.second));\n',
                '        const auto corte = o.begin() + static_cast<std::ptrdiff_t>(quedan);\n',
                '        std::nth_element(o.begin(), corte, o.end());\n',
                '        const uint64_t limite = *corte;  // por encima, fuera; con el mismo valor, solo las que sobren\n',
                '        std::size_t sobran = ewma_.size() - quedan;\n',
                '        for (const uint64_t v : o) if (v > limite) --sobran;\n',
                '        for (auto it = ewma_.begin(); it != ewma_.end();) {\n',
                '            const uint64_t v = orden(it->second);\n',
                '            const bool fuera = v > limite || (v == limite && sobran > 0);\n',
                '            if (fuera && v == limite) --sobran;\n',
                '            if (fuera) {\n',
                '                ++recortadas_;\n',
                '                it = ewma_.erase(it);\n',
                '            } else {\n',
                '                ++it;\n',
                '            }\n',
                '        }\n',
                '    }\n',
                '    void avisar_recorte() {\n',
                '        if (recortadas_ == 0) return;\n',
                '        std::ostringstream o;\n',
                '        o << "[DDOS-ESTADO] AVISO tabla de victimas llena: olvidadas " << recortadas_ << " en las ultimas 60 ventanas (tope "\n',
                '          << ewma_params_.memoria_max << "). Guia: docs/operaciones/GUIA_OPERACIONES.md seccion DDOS-ESTADO";\n',
                '        escribir_linea(std::cerr, o.str());\n',
                '        recortadas_ = 0;\n',
            ]),
        ]),
        'sniffer/src/userspace/config_manager.cpp': (
            'f6a0f43d1a9d85bc5bfb76c2c57fbd32ededb2f505ec4d712ea816babc828602',
            '7eb2bf1c7d6cd7ea2065a955ee5781c4f0e8af0bd409c5d492c3141ebad044f4', [
            (440, 440, [
                '    p.memoria_ventanas = entero("ddos_victim_memoria_ventanas", d.memoria_ventanas, dd::kVictimMemoriaMin,\n',
                '                                dd::kVictimMemoriaMax);  // [DDOS-MEMORIA-D371]\n',
                '    p.memoria_max = entero("ddos_victim_memoria_max", d.memoria_max, dd::kVictimMemoriaTopeMin, dd::kVictimMemoriaTopeMax);\n',
            ]),
            (453, 453, [
                '              << " memoria_ventanas=" << p.memoria_ventanas << " memoria_max=" << p.memoria_max\n',
            ]),
        ]),
        'sniffer/tests/test_config_sniffer.cpp': (
            '0be97bc9214d4b0cf891d6abf0ea1ef964aac3f77c87772615fe9f0e9c9bb5f1',
            'b2c46d63db3a86285e03421863c33cce4f10bd220470bb72efbf0a801e45b824', [
            (159, 160, [
                '    comprueba(n == 71, "sniffer.json: 71 campos dichos con [CONFIG]", std::to_string(n));\n',
            ]),
            (167, 169, [
                '    // ddos_kernel_agg_csv_path y 6 de fast_detector) [CONFIG-CAMPOS-D362], y los dos de [DDOS-MEMORIA-D371]\n',
                '    comprueba(sin.ok && sin.c.registro.defectos() == 39 && una_linea_por_campo(sin.log, "sin secciones") == n,\n',
            ]),
            (175, 175, [
                '                  ea.memoria_ventanas == eb.memoria_ventanas && ea.memoria_max == eb.memoria_max &&\n',
            ]),
            (215, 216, [
                '    comprueba(una_linea_por_campo(mal.log, "JSON roto") == 71, "JSON roto: los mismos 71 campos");\n',
            ]),
        ]),
        'sniffer/tests/test_ddos_victim_board.cpp': (
            'e139e1965fb471784f419a4502a397abe2b590f1f018dd6027fbd804849e8589',
            'fca0f5214a81b74f3e1cb88da893271aee5e24806d7506642e156173c8f6863e', [
            (90, 92, [
                '        const std::string cab = "argus-ddos-victim-estado v2\\n";\n',
                '        const std::string col = "dst_ip,proto,ewma,seen,bajo_presion,silencio\\n";\n',
            ]),
            (96, 97, [
                '        const std::string filas2 = "3232261121,17,10.5,5,1,0\\n3232261132,6,30.25,100,0,0\\n";  // .1 UDP, .12 TCP\n',
            ]),
            (141, 142, [
                '        escribe(f3, cab + meta(W, "1000", 1) + col + "3232261121,17,nan,5,1,0\\n");\n',
            ]),
            (143, 144, [
                '        escribe(f3, cab + meta(W, "1000", 1) + col + "3232261121,17,10.5,5,1,0 x\\n");\n',
            ]),
            (198, 200, [
                '        const std::string cab = "argus-ddos-victim-estado v2\\n", col = "dst_ip,proto,ewma,seen,bajo_presion,silencio\\n";\n',
                '        const std::string filas2 = "3232261121,17,10.5,5,1,0\\n3232261132,6,30.25,100,0,0\\n";  // .1 UDP bajo presion, .12 TCP\n',
            ]),
            (552, 552, [
                '    // 17. [DDOS-MEMORIA-D371] una victima con historia se recuerda aunque este apagada; las demas, una hora\n',
                '    {\n',
                '        namespace dd = ::argus::ddos;\n',
                '        using E = dd::VictimEwmaEstado;\n',
                '        const std::string dir = "/tmp/argus_d371_memoria_test";\n',
                '        std::filesystem::remove_all(dir);\n',
                '        std::filesystem::create_directories(dir);\n',
                "        constexpr uint64_t DIA = 86400, S = 1'000'000'000ULL;\n",
                '        const uint64_t K = ddos_victim_key(GW, 6u);\n',
                '        const auto ventana = [](DdosVictimBoard& b, uint64_t i, uint64_t pkts, uint32_t ip) {\n',
                '            DdosWindow w = make_window(i * S, (i + 1) * S);\n',
                '            if (pkts) w.victims.push_back({ip, 6u, pkts, pkts * 482});\n',
                '            b.publish_window(i, w);\n',
                '        };\n',
                '        // servidor que sube hasta pps (300: mas que abs_pps) y se queda\n',
                '        const auto servidor = [&](DdosVictimBoard& b, uint64_t ventanas, uint64_t pps) {\n',
                '            for (uint64_t i = 1; i <= ventanas; ++i) {\n',
                '                ventana(b, i, i <= 60 ? pps * i / 60 + 1 : pps, GW);  // sube poco a poco: se aprende sin presion\n',
                '            }\n',
                '        };\n',
                '        const auto tras = [&](uint64_t silencio, uint64_t vuelve) {\n',
                '            DdosVictimBoard b;\n',
                '            servidor(b, 300, 300);\n',
                '            CHECK(b.lookup(GW, 6u).estado == E::Normal);\n',
                '            const uint64_t v = 300 + silencio;\n',
                '            ventana(b, v / 60 * 60, 0, GW);  // una limpieza en medio\n',
                '            ventana(b, v, vuelve, GW);\n',
                '            return b.lookup(GW, 6u).estado;\n',
                '        };\n',
                '        // 17a mantenimiento de dos horas, y 34 dias: vuelve como estaba, y un ataque a la vuelta se ve\n',
                '        CHECK(tras(7200, 300) == E::Normal);\n',
                '        CHECK(tras(34 * DIA, 300) == E::Normal);\n',
                '        CHECK(tras(7200, 1000) == E::BajoPresion);\n',
                '        CHECK(tras(34 * DIA, 1000) == E::BajoPresion);\n',
                '        // 17b a los 36 dias esta olvidada: es una desconocida de 300 pps\n',
                '        CHECK(tras(36 * DIA, 300) == E::BajoPresion);\n',
                '        // 17c sin historia (10 ventanas), una hora como siempre\n',
                '        for (const uint64_t silencio : {uint64_t{3000}, uint64_t{3700}}) {\n',
                '            DdosVictimBoard b;\n',
                '            for (uint64_t i = 1; i <= 10; ++i) ventana(b, i, 20, GW);\n',
                '            ventana(b, (10 + silencio) / 60 * 60, 0, GW);\n',
                '            CHECK(b.estado_ewma(K).has_value() == (silencio == 3000));\n',
                '        }\n',
                '        // 17d reiniciar no alarga la memoria: 20 dias callada + 10 parado + 4 = recordada; + 6 = olvidada\n',
                '        const uint64_t W = 1700000000000000000ULL;\n',
                '        std::string err;\n',
                '        {\n',
                '            DdosVictimBoard b;\n',
                '            servidor(b, 300, 300);\n',
                '            ventana(b, 300 + 20 * DIA, 0, GW);\n',
                '            CHECK(b.volcar_estado(dir + "/d.csv", W, err));\n',
                '            for (const uint64_t dias : {uint64_t{4}, uint64_t{6}}) {\n',
                '                DdosVictimBoard c;\n',
                '                CHECK(c.restaurar_estado(dir + "/d.csv", W + 10 * DIA * S, 35 * DIA * S).ok);\n',
                '                ventana(c, 2, 0, GW);\n',
                '                ventana(c, dias * DIA, 0, GW);\n',
                '                CHECK(c.estado_ewma(K).has_value() == (dias == 4));\n',
                '            }\n',
                '        }\n',
                '        // 17e ni regala historia: 10 ventanas vistas y un reinicio siguen siendo 10\n',
                '        {\n',
                '            DdosVictimBoard b, c, d;\n',
                '            for (uint64_t i = 1; i <= 10; ++i) ventana(b, i, 20, GW);\n',
                '            CHECK(b.volcar_estado(dir + "/e.csv", W, err));\n',
                '            CHECK(c.restaurar_estado(dir + "/e.csv", W + S, DIA * S).ok);\n',
                '            CHECK(c.volcar_estado(dir + "/e2.csv", W + 2 * S, err));  // y otro reinicio encima\n',
                '            CHECK(d.restaurar_estado(dir + "/e2.csv", W + 3 * S, DIA * S).ok);\n',
                '            for (uint64_t i = 2; i <= 11; ++i) ventana(d, i, 20, GW);  // 20 vistas de verdad\n',
                '            const auto s = d.estado_ewma(K);\n',
                '            CHECK(s && !dd::victim_ewma_con_historia(*s, d.ewma_params()));\n',
                '            ventana(d, 3720, 0, GW);\n',
                '            CHECK(!d.estado_ewma(K));\n',
                '            for (uint64_t i = 3721; i <= 3750; ++i) ventana(d, i, 20, GW);  // 30: ya tiene\n',
                '            const auto h = d.estado_ewma(K);\n',
                '            CHECK(h && dd::victim_ewma_con_historia(*h, d.ewma_params()));\n',
                '        }\n',
                '        // 17f atacada al parar, aunque sea nueva: tres horas parado no la olvidan\n',
                '        {\n',
                '            DdosVictimBoard b, c;\n',
                '            for (uint64_t i = 1; i <= 10; ++i) ventana(b, i, i <= 5 ? 50 : 250, GW);\n',
                '            CHECK(b.lookup(GW, 6u).estado == E::BajoPresion);\n',
                '            CHECK(b.volcar_estado(dir + "/f.csv", W, err));\n',
                '            CHECK(c.restaurar_estado(dir + "/f.csv", W + 3 * 3600 * S, DIA * S).ok);\n',
                '            ventana(c, 2, 190, GW);  // por debajo de abs_pps: solo se ve si se recuerda\n',
                '            CHECK(c.lookup(GW, 6u).estado == E::BajoPresion);\n',
                '        }\n',
                '        // 17g tabla llena: 900 conocidas y apagadas, una atacada y 5000 direcciones nuevas. Caen nuevas\n',
                '        {\n',
                '            DdosVictimBoard b;\n',
                '            dd::VictimEwmaParams p;\n',
                '            p.memoria_max = 2000;\n',
                '            b.set_ewma_params(p);\n',
                '            for (uint64_t i = 1; i <= 40; ++i) {\n',
                '                DdosWindow w = make_window(i * S, (i + 1) * S);\n',
                '                for (uint32_t n = 0; n < 900; ++n) w.victims.push_back({0x0A000000u + n, 6u, 20, 9640});\n',
                '                b.publish_window(i, w);\n',
                '            }\n',
                '            DdosWindow w = make_window(5000 * S, 5001 * S);\n',
                "            w.victims.push_back({GW, 6u, 5000, 2'410'000});\n",
                '            for (uint32_t n = 0; n < 5000; ++n) w.victims.push_back({0x0B000000u + n, 6u, 1, 60});\n',
                '            b.publish_window(5000, w);\n',
                '            std::size_t conocidas = 0, nuevas = 0;\n',
                '            for (uint32_t n = 0; n < 900; ++n) conocidas += b.estado_ewma(ddos_victim_key(0x0A000000u + n, 6u)).has_value();\n',
                '            for (uint32_t n = 0; n < 5000; ++n) nuevas += b.estado_ewma(ddos_victim_key(0x0B000000u + n, 6u)).has_value();\n',
                '            CHECK(conocidas == 900 && nuevas == 899 && b.estado_ewma(K));\n',
                '            std::ostringstream log;\n',
                '            std::streambuf* antes = std::cerr.rdbuf(log.rdbuf());\n',
                '            ventana(b, 5040, 0, GW);\n',
                '            ventana(b, 5100, 0, GW);  // sin recortes nuevos no se repite\n',
                '            std::cerr.rdbuf(antes);\n',
                '            CHECK(log.str() == "[DDOS-ESTADO] AVISO tabla de victimas llena: olvidadas 4101 en las ultimas 60 ventanas (tope "\n',
                '                               "2000). Guia: docs/operaciones/GUIA_OPERACIONES.md seccion DDOS-ESTADO\\n");\n',
                '        }\n',
                '        std::filesystem::remove_all(dir);\n',
                '        std::printf("MEMORIA: 17a-17g\\n");\n',
                '    }\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d371_memoria.py 1')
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
