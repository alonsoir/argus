#!/usr/bin/env python3
# d369_sin_filtro.py - DAY369 [SIN-FILTRO-D369]. Uso, en la raiz del repo: python3 scripts/etcd_ha/d369_sin_filtro.py 1|2|3
#   1: se retira capture.filter del sniffer   2: test-sniffer-puertos, en el EMECAS   3: docs y un script obsoleto
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada o None si se borra, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'scripts/testing/config_resumen_vm.sh': (
            'c12223443fa1a11d75ad59455443c0bb085b74106da0567c046be228da679d13',
            '4eb6cea14c8f31cab867aec6a3b2fa0bbc808e5c868552635c0bd3323eb52f84', [
            (123, 124, [
                '  n=$(grep "^\\[CONFIG\\] comp=$COMP .* origen=json " "$T/bien.log" | grep -vc " campo=etcd\\."); [ "$n" = 69 ]; ver $? "C1 sus otros 69 campos del JSON, cada uno dicho ($n)"\n',
            ]),
        ]),
        'sniffer/CMakeLists.txt': (
            '3169ec28d7d034bc01b4b1827e11a418e0097d4d798477a13d4d53f6371aa7e2',
            '8183c6f09a3f12b34fd6c55d71e6e8c4ce94fadacd24eb7ee77705bda89bebbc', [
            (294, 295, [
            ]),
        ]),
        'sniffer/config/sniffer-libpcap.json': (
            '2ad3b24113fd287b6033268088301f3a769034596d0ef92f3053b698bc159782',
            'e4fd5ba0e06ee14abb44af00f0e54df74906db0f0a10849baa69cf033c992556', [
            (35, 46, [
            ]),
        ]),
        'sniffer/config/sniffer.json': (
            'b943c9287fca7599d643e5879100b2f266d7766ffca5883f37aa21d1007ddc5f',
            '7e050ef5375427d7fb133d775cf1b4726b74ee21cd45864cff691fc651d514b4', [
            (81, 82, [
            ]),
            (83, 94, [
                '    "interface": "eth1"\n',
            ]),
        ]),
        'sniffer/include/bpf_map_manager.h': (
            'eedd730dfeb51ff5148ceeddb6db6258ce58c51d986f8bb124ad8560f0ec923c',
            None, [
        ]),
        'sniffer/include/config_manager.hpp': (
            'fc33df86480ea2a74dbfd2a6e45f3c70ed6ea6ac50301ee3e4cb45a2cc913027',
            'f91b7a2fa5ecfae510e9adc5457cee5be3b1f30d0190644c638355fc1f970a60', [
            (52, 58, [
            ]),
        ]),
        'sniffer/include/config_types.h': (
            'f775ed587d56aaef5b58fd766fef76dfe4243d7805206715a39b7d4757c5ef52',
            '98e9f20a9a9bf465547165f9a25aff4b906e578105228a304ceeb703836e097e', [
            (30, 49, [
            ]),
            (59, 60, [
            ]),
        ]),
        'sniffer/include/ebpf_backend.hpp': (
            'ec4f68581d4ab8c5637e81dc5e546ae5ac8b9fc6bde7e8d565fd3b267dbc00d4',
            'a8109ca8d3997f89690d9d5cdc1316e4917bf76a47f4865d4255d5755120854b', [
            (21, 24, [
            ]),
            (33, 34, [
                '    // Acceso directo al loader (main.cpp)\n',
            ]),
        ]),
        'sniffer/include/ebpf_loader.hpp': (
            '82b9542b52fa3aac37c6ea774b433c7776f9c00f46d3ed1aa92384a3e75a586f',
            '5112381292974186dbdb7b87369657e6e9b30a88d181df0e982e9c49adc20346', [
            (38, 42, [
            ]),
            (62, 65, [
            ]),
            (70, 73, [
            ]),
        ]),
        'sniffer/src/kernel/sniffer.bpf.c': (
            '8a1ffd773bd62352d709065151bfd1885603d5b076e8dc9605c25fb689dc5e80',
            '691b77fbf9ceb1103b9e2785880b8ff7d5b51f6165994a773f2c6af6bb356110', [
            (1, 3, [
                '// Enhanced eBPF sniffer v3.3 - Dual-NIC deployment\n',
                '// [SIN-FILTRO-D369] Todos los puertos se miran: ni mapa ni campo del JSON que excluya alguno. Lo prueba, con los 65536,\n',
                '// tests/test_puertos_visibles.cpp.\n',
            ]),
            (47, 51, [
            ]),
            (109, 139, [
            ]),
            (148, 149, [
                ' *                        + stats[STAT_L4_TRUNCADO]\n',
            ]),
            (153, 154, [
                '#define STAT_L4_TRUNCADO  2\n',
            ]),
            (195, 220, [
            ]),
            (270, 272, [
                '     * interfaz activa. */\n',
            ]),
            (336, 337, [
                '            stat_inc(STAT_L4_TRUNCADO); /* [RING-LOSS-D275:DISCARD] */\n',
            ]),
            (345, 359, [
            ]),
            (370, 371, [
                '            stat_inc(STAT_L4_TRUNCADO); /* [RING-LOSS-D275:DISCARD] */\n',
            ]),
            (379, 393, [
            ]),
        ]),
        'sniffer/src/kernel/sniffer.bpf.c.backup': (
            'c1a7f3b6e27b416ea34764ec367075c989107cfa4b3029cd159780795399ce3e',
            None, [
        ]),
        'sniffer/src/userspace/bpf_map_manager.cpp': (
            'b61ed4796d08960240fdd14b30b7d59167235b6dc21899d1b75d756b6ae03952',
            None, [
        ]),
        'sniffer/src/userspace/config_manager.cpp': (
            '7321f87c87fff5bdf721ddca4875fef9bf1bd8fd159ec75dead1581a3491aeeb',
            'f6a0f43d1a9d85bc5bfb76c2c57fbd32ededb2f505ec4d712ea816babc828602', [
            (42, 44, [
                '    "capture.filter",  // [SIN-FILTRO-D369] ning\xfan puerto se deja de mirar\n',
            ]),
            (250, 251, [
            ]),
            (375, 384, [
            ]),
        ]),
        'sniffer/src/userspace/config_types.cpp': (
            'c880e65aaf742994cef9ba0ea470dc55e3506ce82dc98528210d107902796d3e',
            'e551489f3602b0cb361a8d4529f70cbb4ada5d39cbf7c5256653549ef900fb3c', [
            (34, 38, [
                '        // [CONFIG-CAMPOS-D362] el despliegue, ya validado por el cargador\n',
            ]),
        ]),
        'sniffer/src/userspace/ebpf_backend.cpp': (
            '825783118c9d5e54a197c75690db9f8bca460623c46a72a147a02c004cc9560a',
            '310367848fbef976b6eae8375e54aae6e621777aa571d5ed8d1b90a48a730ff1', [
            (56, 59, [
            ]),
        ]),
        'sniffer/src/userspace/ebpf_loader.cpp': (
            '601bacbe3f1d36d6729415c556ceb02caa0232dcc1b09cc00ecb2a3f54e19132',
            '48439b1c4051fd6ed2155427ce856bba3d513ea7e4ba2f7b69ebf1d9accb48d8', [
            (17, 20, [
            ]),
            (23, 26, [
            ]),
            (125, 150, [
            ]),
        ]),
        'sniffer/src/userspace/main.cpp': (
            '784ab3d3aa4b5a0d9b048e58a4d492ca5f48c94ad41a1a376a7f58fde57fea2c',
            'f99faed442b8b45e630720785d5117c3cf2d4b06fe966ea3c2bdf81c37e7a906', [
            (19, 20, [
            ]),
            (65, 66, [
                '    std::cout << "\u2551           Enhanced Sniffer v3.2            \u2551\\n";\n',
            ]),
            (68, 69, [
                '    std::cout << "\\n";\n',
            ]),
            (82, 89, [
            ]),
            (302, 311, [
            ]),
            (403, 426, [
            ]),
        ]),
        'sniffer/tests/test_config_campos.cpp': (
            '4bc2a3574a5fe50de1a06c9bb7e1be352f76cb296d1695d936f60bd943754a42',
            '948342b774d07225d778c5f3e6b84c60abe476874749f5c108969d7f3fd637d2', [
            (0, 1, [
                '// sniffer/tests/test_config_campos.cpp \u2014 [CONFIG-CAMPOS-D362] los 41 campos del sniffer.json que el sniffer le\xeda en\n',
            ]),
            (3, 4, [
                '//   1 con el sniffer.json del repo, cada uno de los 41 sale una vez con [CONFIG] y ninguno con [CONFIG-DEFAULT]; el valor\n',
            ]),
            (180, 186, [
            ]),
            (206, 210, [
            ]),
            (269, 270, [
                '    comprueba(cs.size() == 41, "la tabla tiene los 41 campos", std::to_string(cs.size()));\n',
            ]),
        ]),
        'sniffer/tests/test_config_retirados.cpp': (
            '228f53f348751c69def167c66c16219c41784633b42e271beff783322b08c339',
            '71cd7d774c9a218ae4126f4e3d1da9d79ebe710df20259944f467da08f3a8b4a', [
            (3, 4, [
                '//   1 la lista tiene 84 entradas, sin repetidas; el sniffer.json del repo no trae ninguna: carga con 0 [CONFIG-OBSOLETO]\n',
            ]),
            (5, 6, [
                '//   2 con todas devueltas al JSON: carga igual, una l\xednea [CONFIG-OBSOLETO] por cada una (84), con el mensaje que pide\n',
            ]),
            (95, 96, [
                '    comprueba(retirados.size() == 84, "1 la lista tiene 84 entradas", std::to_string(retirados.size()));\n',
            ]),
            (109, 110, [
                '    comprueba(cuenta(todos.log, kObs) == 84, "2 una l\xednea [CONFIG-OBSOLETO] por cada uno (84)", std::to_string(cuenta(todos.log, kObs)));\n',
            ]),
            (111, 112, [
                '    comprueba(cuenta(todos.log, "abre una PR para que desaparezca tambi\xe9n de la plantilla") == 84, "2 cada una pide la PR");\n',
            ]),
        ]),
        'sniffer/tests/test_config_sniffer.cpp': (
            '4e9741ca3907c4e57bf090de1eccdda617bec819af3f72bc9d1090fd80d39962',
            '0be97bc9214d4b0cf891d6abf0ea1ef964aac3f77c87772615fe9f0e9c9bb5f1', [
            (158, 160, [
                '    // y los 41 que se leian en directo (test_config_campos) [CONFIG-CAMPOS-D362]\n',
                '    comprueba(n == 69, "sniffer.json: 69 campos dichos con [CONFIG]", std::to_string(n));\n',
            ]),
            (215, 216, [
                '    comprueba(una_linea_por_campo(mal.log, "JSON roto") == 69, "JSON roto: los mismos 69 campos");\n',
            ]),
        ]),
        'sniffer/tests/test_ddos_kernel_agg.cpp': (
            '3e7a883d0dc5bd60620baa2d605a8378a4956ce61f5fdce1be92bd924bf24a73',
            '2327440eb15203b42187c7b52907de84cc32e8575403d57f52d08eeb7f71b0e8', [
            (133, 136, [
            ]),
        ]),
    },
    '2': {
        'Makefile': (
            'e65731c7f95bbba9f2634656a1bc1e21f1aa39929815467f78f306bde8a3ba32',
            '6662ceee6162a7fe7022163bb1f90e3b484b7640959657d50481603f843fc746', [
            (1269, 1269, [
                '# [SIN-FILTRO-D369] El sniffer mira todos los puertos: el sniffer.bpf.o reci\xe9n compilado, con BPF_PROG_TEST_RUN (root). No\n',
                '# toca el sniffer en marcha: carga su propia copia. En el EMECAS, despu\xe9s de test-plano-control.\n',
                '.PHONY: test-sniffer-puertos\n',
                'test-sniffer-puertos:\n',
                '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_puertos_visibles && sudo timeout 300 ./test_puertos_visibles ./sniffer.bpf.o"\n',
                '\n',
            ]),
            (1474, 1474, [
                '\t@$(EMECAS_PASO) test-sniffer-puertos -- $(MAKE) test-sniffer-puertos\n',
            ]),
        ]),
        'sniffer/CMakeLists.txt': (
            '8183c6f09a3f12b34fd6c55d71e6e8c4ce94fadacd24eb7ee77705bda89bebbc',
            'd6f7afe9ca6f18a7149084e0019dbf22c68f2b7b5d67939a5ae472c9c194a64f', [
            (1231, 1231, [
                '\n',
                '  # [SIN-FILTRO-D369] todos los puertos se miran. Sin add_test: necesita root y BPF; la lanza make test-sniffer-puertos\n',
                '  add_executable(test_puertos_visibles tests/test_puertos_visibles.cpp)\n',
                '  target_include_directories(test_puertos_visibles PRIVATE ${LIBBPF_INCLUDE_DIRS})\n',
                '  if(LIBBPF_LIBRARY_DIRS)\n',
                '    target_link_directories(test_puertos_visibles PRIVATE ${LIBBPF_LIBRARY_DIRS})\n',
                '  endif()\n',
                '  target_link_libraries(test_puertos_visibles PRIVATE ${LIBBPF_LIBRARIES})\n',
            ]),
        ]),
        'sniffer/tests/test_puertos_visibles.cpp': (
            None,
            'b66b213933236b017306b8ee9be83d6ba88c80a1c50720eabb5d664eb32e1c35', [
            (0, 0, [
                '// sniffer/tests/test_puertos_visibles.cpp \u2014 [SIN-FILTRO-D369] DEBT-SNIFFER-FILTRO-PUERTOS-001: el sniffer mira todos los\n',
                '// puertos. Contra el programa eBPF de verdad, con BPF_PROG_TEST_RUN (sin interfaz ni tr\xe1fico; no toca el sniffer que est\xe9\n',
                '// en marcha: carga su propia copia). Root y kernel con BPF: make test-sniffer-puertos.\n',
                '//   1 cada puerto, de 0 a 65535, como origen y como destino, en TCP y en UDP: sale un evento, y solo uno, con sus puertos;\n',
                '//   2 ninguno descartado ni perdido, seg\xfan los contadores del propio programa;\n',
                '//   3 el objeto solo trae los mapas de esta lista. Uno nuevo hace fallar el test a prop\xf3sito: si sirve para dejar de mirar\n',
                '//     algo, 1 no lo ver\xeda con el mapa vac\xedo.\n',
                '// Uso: sudo ./test_puertos_visibles sniffer.bpf.o      Coste: lineal en el n\xfamero de paquetes (262144).\n',
                '#include <bpf/bpf.h>\n',
                '#include <bpf/libbpf.h>\n',
                '#include <net/if.h>\n',
                '\n',
                '#include <cstdint>\n',
                '#include <cstdio>\n',
                '#include <cstring>\n',
                '#include <set>\n',
                '#include <string>\n',
                '\n',
                'namespace {\n',
                '\n',
                'int g_fallos = 0;\n',
                'void comprueba(bool ok, const char* que) {\n',
                '    std::printf("%s  %s\\n", ok ? "PASA " : "FALLA", que);\n',
                '    if (!ok) ++g_fallos;\n',
                '}\n',
                '\n',
                '// El principio de simple_event (sniffer.bpf.c), empaquetado\n',
                'struct [[gnu::packed]] Evento {\n',
                '    uint32_t src_ip, dst_ip;\n',
                '    uint16_t src_port, dst_port;\n',
                '    uint8_t protocol;\n',
                '};\n',
                '\n',
                'struct Visto {\n',
                '    uint32_t eventos = 0;\n',
                '    Evento ultimo{};\n',
                '};\n',
                'int al_llegar(void* ctx, void* datos, size_t n) {\n',
                '    auto* v = static_cast<Visto*>(ctx);\n',
                '    ++v->eventos;\n',
                '    if (n >= sizeof(Evento)) std::memcpy(&v->ultimo, datos, sizeof(Evento));\n',
                '    return 0;\n',
                '}\n',
                '\n',
                'constexpr uint32_t kLargo = 14 + 20 + 20;\n',
                'void paquete(uint8_t* p, uint8_t proto, uint16_t origen, uint16_t destino) {\n',
                '    std::memset(p, 0, kLargo);\n',
                '    p[12] = 0x08;  // IPv4\n',
                '    uint8_t* ip = p + 14;\n',
                '    ip[0] = 0x45;\n',
                '    ip[3] = kLargo - 14;\n',
                '    ip[8] = 64;\n',
                '    ip[9] = proto;\n',
                '    const uint8_t dirs[8] = {198, 51, 100, 7, 198, 51, 100, 9};  // TEST-NET-2\n',
                '    std::memcpy(ip + 12, dirs, sizeof(dirs));\n',
                '    uint8_t* l4 = ip + 20;\n',
                '    l4[0] = static_cast<uint8_t>(origen >> 8);\n',
                '    l4[1] = static_cast<uint8_t>(origen & 0xFF);\n',
                '    l4[2] = static_cast<uint8_t>(destino >> 8);\n',
                '    l4[3] = static_cast<uint8_t>(destino & 0xFF);\n',
                '    if (proto == 6) l4[12] = 0x50;\n',
                '}\n',
                '\n',
                '}  // namespace\n',
                '\n',
                'int main(int argc, char** argv) {\n',
                '    if (argc != 2) {\n',
                '        std::fprintf(stderr, "uso: sudo %s sniffer.bpf.o\\n", argv[0]);\n',
                '        return 2;\n',
                '    }\n',
                '    bpf_object* o = bpf_object__open_file(argv[1], nullptr);\n',
                '    if (o == nullptr) {\n',
                '        std::fprintf(stderr, "FALLA  no se abre %s\\n", argv[1]);\n',
                '        return 2;\n',
                '    }\n',
                '    bpf_program* prog = nullptr;\n',
                '    bpf_object__for_each_program(prog, o) bpf_program__set_type(prog, BPF_PROG_TYPE_XDP);\n',
                '\n',
                '    const std::set<std::string> conocidos{"iface_configs", "events", "stats", "ddos_victims"};\n',
                '    std::set<std::string> hay;\n',
                '    bpf_map* m = nullptr;\n',
                '    bpf_object__for_each_map(m, o) {\n',
                '        const std::string nombre = bpf_map__name(m);\n',
                "        if (nombre.find('.') == std::string::npos) hay.insert(nombre);  // .rodata y .bss los pone el compilador\n",
                '    }\n',
                '    comprueba(hay == conocidos, "el objeto trae los mapas conocidos y ninguno m\xe1s");\n',
                '    for (const auto& x : hay)\n',
                '        if (conocidos.count(x) == 0) std::printf("       mapa desconocido: %s\\n", x.c_str());\n',
                '\n',
                '    if (bpf_object__load(o) != 0) {\n',
                '        std::fprintf(stderr, "FALLA  el kernel no carga el objeto (\xbfroot?)\\n");\n',
                '        bpf_object__close(o);\n',
                '        return 2;\n',
                '    }\n',
                '    const auto fd = [&](const char* nombre) { return bpf_map__fd(bpf_object__find_map_by_name(o, nombre)); };\n',
                '    const int pfd = bpf_program__fd(bpf_object__find_program_by_name(o, "xdp_sniffer_enhanced"));\n',
                '\n',
                '    // Sin contexto, el paquete entra por loopback: el programa solo mira las interfaces dadas de alta\n',
                '    const uint32_t lo = if_nametoindex("lo");\n',
                '    const struct {\n',
                '        uint32_t ifindex;\n',
                '        uint8_t modo, es_wan, reservado[2];\n',
                '    } alta = {lo, 1, 0, {0, 0}};\n',
                '    Visto visto;\n',
                '    ring_buffer* anillo = ring_buffer__new(fd("events"), al_llegar, &visto, nullptr);\n',
                '    if (lo == 0 || bpf_map_update_elem(fd("iface_configs"), &lo, &alta, 0) != 0 || anillo == nullptr) {\n',
                '        std::fprintf(stderr, "FALLA  no se pudo preparar la prueba\\n");\n',
                '        ring_buffer__free(anillo);\n',
                '        bpf_object__close(o);\n',
                '        return 2;\n',
                '    }\n',
                '\n',
                '    uint64_t enviados = 0;\n',
                '    for (const uint8_t proto : {uint8_t{6}, uint8_t{17}}) {\n',
                '        for (const bool como_origen : {true, false}) {\n',
                '            uint32_t mal = 0;\n',
                '            int primero = -1;\n',
                '            for (uint32_t puerto = 0; puerto <= 65535; ++puerto) {\n',
                '                const uint16_t p = static_cast<uint16_t>(puerto);\n',
                '                const uint16_t otro = 40000;\n',
                '                uint8_t pkt[kLargo];\n',
                '                paquete(pkt, proto, como_origen ? p : otro, como_origen ? otro : p);\n',
                '                bpf_test_run_opts t;\n',
                '                std::memset(&t, 0, sizeof(t));\n',
                '                t.sz = sizeof(t);\n',
                '                t.data_in = pkt;\n',
                '                t.data_size_in = kLargo;\n',
                '                t.repeat = 1;\n',
                '                visto = Visto{};\n',
                '                const bool ok = bpf_prog_test_run_opts(pfd, &t) == 0 && t.retval == 2 /* XDP_PASS */ &&\n',
                '                                ring_buffer__consume(anillo) >= 0 && visto.eventos == 1 &&\n',
                '                                visto.ultimo.protocol == proto && visto.ultimo.src_port == (como_origen ? p : otro) &&\n',
                '                                visto.ultimo.dst_port == (como_origen ? otro : p);\n',
                '                ++enviados;\n',
                '                if (!ok) {\n',
                '                    ++mal;\n',
                '                    if (primero < 0) primero = static_cast<int>(puerto);\n',
                '                }\n',
                '            }\n',
                '            const std::string que = std::string(proto == 6 ? "TCP" : "UDP") + ", los 65536 puertos de " +\n',
                '                                    (como_origen ? "origen" : "destino") + ": un evento cada uno";\n',
                '            comprueba(mal == 0, que.c_str());\n',
                '            if (mal != 0) std::printf("       sin su evento: %u; el primero, %d\\n", mal, primero);\n',
                '        }\n',
                '    }\n',
                '\n',
                '    // Contadores del programa: 0 eventos, 1 reservas fallidas, 2 descartes\n',
                '    uint64_t c[3] = {0, 0, 0};\n',
                '    bool leidos = true;\n',
                '    for (uint32_t i = 0; i < 3; ++i) leidos = bpf_map_lookup_elem(fd("stats"), &i, &c[i]) == 0 && leidos;\n',
                '    comprueba(leidos && c[0] == enviados && c[1] == 0 && c[2] == 0, "los contadores: todos emitidos, 0 perdidos y 0 descartados");\n',
                '    std::printf("       enviados=%llu eventos=%llu perdidos=%llu descartados=%llu\\n",\n',
                '                static_cast<unsigned long long>(enviados), static_cast<unsigned long long>(c[0]),\n',
                '                static_cast<unsigned long long>(c[1]), static_cast<unsigned long long>(c[2]));\n',
                '\n',
                '    ring_buffer__free(anillo);\n',
                '    bpf_object__close(o);\n',
                '    std::printf("[PUERTOS] RESULTADO %s\\n", g_fallos == 0 ? "PASA" : "FALLA");\n',
                '    return g_fallos == 0 ? 0 : 1;\n',
                '}\n',
            ]),
        ]),
    },
    '3': {
        'docs/KNOWN-DEBTS-v0.6.md': (
            'b4092c0ea745d191ecf0d1e4ec08409b3356ed011d46308018fb0a56ed2accf9',
            '2e8647fd48f2b3d90a85c1765e0d86ba2488028450ec2698a1fc559c79fa831d', [
            (45, 46, [
                '- `capture.interface`, `capture.timeout_ms`\n',
            ]),
        ]),
        'docs/TROUBLESHOOTING.md': (
            'e9f4a087ffb6cd5dd0277b5407d781b846c13c9702616a64141d43f1faca44f6',
            'c1addeddda9e2ee3461f3863b42bd22e28bd379f5ca50ccd09597c2d7fd7a48c', [
            (292, 301, [
            ]),
        ]),
        'docs/config_refactoring_proposal.md': (
            'cb6322f1300dec5e72db570ea1c92e38c999df9eb5c94ce862507f19559fb54e',
            '09db85b87c58238bb1ace7e2a8168b2283146f8c84c2fe6ad60afdc0cccbc20c', [
            (92, 93, [
            ]),
            (143, 144, [
                '        // (merge technical settings like buffer_size, etc.)\n',
            ]),
        ]),
        'docs/contracts/JSON contracts.md': (
            '35d6d56c755252c6d5b82769850d743aa84cff0d326f4080efd18e591739f301',
            'e19cb3c5bfde9cc425673637169004241e94d99ecb853b13fb62c7a452151115', [
            (63, 65, [
            ]),
        ]),
        'scripts/apply_sniffer_config_corrected.sh': (
            '6f1eb7e3399db61c7c8e5014f0bd29a7fa56e19c107e43d859f11dc7b7113ba6',
            None, [
        ]),
        'sniffer/README.md': (
            'd6d3933a5ffd777ef24a86a260b5cc8011b68e7594efbe786f52b9144e84e2af',
            '7fd1edc9f98676e7da2ee256a4a24539a6999790702565c25f2fc14ae9f75424', [
            (165, 171, [
            ]),
            (388, 393, [
                '# High: >200 evt/s\n',
            ]),
        ]),
    },

}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d369_sin_filtro.py 1|2|3')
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
