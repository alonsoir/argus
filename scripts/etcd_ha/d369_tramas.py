#!/usr/bin/env python3
# d369_tramas.py - DAY369. Uso, en la raiz del repo: python3 scripts/etcd_ha/d369_tramas.py 1|2
#   1: tramas con etiqueta (TRAMAS-D369), en fix/d369-sniffer-tramas   2: aviso (SIN-ANALIZAR-D369), en fix/d369-sniffer-sin-analizar
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada o None si se borra, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            '6662ceee6162a7fe7022163bb1f90e3b484b7640959657d50481603f843fc746',
            'e96951231e635e44596745b32e13daf733910b8101a815896c570b5cdf2a64bc', [
            (1275, 1275, [
                '# [TRAMAS-D369] El sniffer ve el mismo paquete venga como venga la trama Ethernet. Igual que test-sniffer-puertos.\n',
                '.PHONY: test-sniffer-tramas\n',
                'test-sniffer-tramas:\n',
                '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_tramas_visibles && sudo timeout 300 ./test_tramas_visibles ./sniffer.bpf.o"\n',
                '\n',
            ]),
            (1481, 1481, [
                '\t@$(EMECAS_PASO) test-sniffer-tramas -- $(MAKE) test-sniffer-tramas\n',
            ]),
        ]),
        'sniffer/CMakeLists.txt': (
            'd6f7afe9ca6f18a7149084e0019dbf22c68f2b7b5d67939a5ae472c9c194a64f',
            '39b539c145f683704a88b08a9e4bd3586a7bb5c629a4eb3a2851caaa367c466a', [
            (1232, 1239, [
                '  # [SIN-FILTRO-D369] todos los puertos se miran; [TRAMAS-D369] venga como venga la trama. Sin add_test: necesitan root y\n',
                '  # BPF; las lanzan make test-sniffer-puertos y make test-sniffer-tramas\n',
                '  foreach(prueba test_puertos_visibles test_tramas_visibles)\n',
                '    add_executable(${prueba} tests/${prueba}.cpp)\n',
                '    target_include_directories(${prueba} PRIVATE ${CMAKE_SOURCE_DIR}/include ${LIBBPF_INCLUDE_DIRS})\n',
                '    if(LIBBPF_LIBRARY_DIRS)\n',
                '      target_link_directories(${prueba} PRIVATE ${LIBBPF_LIBRARY_DIRS})\n',
                '    endif()\n',
                '    target_link_libraries(${prueba} PRIVATE ${LIBBPF_LIBRARIES})\n',
                '  endforeach()\n',
            ]),
        ]),
        'sniffer/src/kernel/sniffer.bpf.c': (
            '691b77fbf9ceb1103b9e2785880b8ff7d5b51f6165994a773f2c6af6bb356110',
            '529ed1f57e6542e818ded1f0372bfa4d0ead5111a70cacdc8bf6e0f533f6aa60', [
            (30, 30, [
                '/* [TRAMAS-D369] tipos de la cabecera Ethernet, en el orden de la trama */\n',
                '#define TIPO_IPV4 0x0800\n',
                '#define TIPO_VLAN 0x8100\n',
                '#define TIPO_VLAN_SERVICIO 0x88A8 /* 802.1ad: la etiqueta de fuera cuando hay dos */\n',
                '#define VLAN_HLEN 4\n',
            ]),
            (180, 180, [
                'static __always_inline int es_vlan(__u16 tipo) {\n',
                '    return tipo == TIPO_VLAN || tipo == TIPO_VLAN_SERVICIO;\n',
                '}\n',
                '\n',
            ]),
            (198, 198, [
                '    /* [TRAMAS-D369] Etiquetas VLAN dentro de la trama (hasta dos): se saltan. Que lleguen aqui o que las quite antes la\n',
                '     * tarjeta depende de su driver, y lo que vemos no puede depender de eso. */\n',
                '    __u8 *eth = (__u8*)data;\n',
                '    __u16 tipo = ((__u16)eth[12] << 8) | eth[13];\n',
            ]),
            (199, 199, [
                '\n',
                '    if (es_vlan(tipo)) {\n',
                '        if (ip_start + VLAN_HLEN > data_end)\n',
                '            return XDP_PASS;\n',
                '        tipo = ((__u16)((__u8*)ip_start)[2] << 8) | ((__u8*)ip_start)[3];\n',
                '        ip_start += VLAN_HLEN;\n',
                '        if (es_vlan(tipo)) {\n',
                '            if (ip_start + VLAN_HLEN > data_end)\n',
                '                return XDP_PASS;\n',
                '            tipo = ((__u16)((__u8*)ip_start)[2] << 8) | ((__u8*)ip_start)[3];\n',
                '            ip_start += VLAN_HLEN;\n',
                '        }\n',
                '    }\n',
                '\n',
                '    // Verify IPv4\n',
                '    if (tipo != TIPO_IPV4)\n',
                '        return XDP_PASS;\n',
            ]),
            (206, 207, [
            ]),
        ]),
        'sniffer/tests/test_tramas_visibles.cpp': (
            None,
            '9f813d5c8945508fc6ec7e6bb7d26d313720cb945793a3664728863166148816', [
            (0, 0, [
                '// sniffer/tests/test_tramas_visibles.cpp \u2014 [TRAMAS-D369] DEBT-SNIFFER-TRAMAS-001: el sniffer ve el mismo paquete IPv4 venga\n',
                '// como venga la trama Ethernet. Contra el programa eBPF de verdad, con BPF_PROG_TEST_RUN (carga su propia copia: no toca el\n',
                '// sniffer en marcha). Root y kernel con BPF: make test-sniffer-tramas.\n',
                '//   1 sin etiqueta, con una (802.1Q, 802.1ad) y con dos: un evento, con las mismas direcciones, puertos, cabeceras y carga;\n',
                '//   2 con cada etiqueta, los 4096 identificadores de VLAN y las 8 prioridades;\n',
                '//   3 y se cuenta en ddos_victims, una vez por paquete;\n',
                '//   4 una trama cortada en cualquier byte no da un evento con puertos inventados.\n',
                '// Uso: sudo ./test_tramas_visibles sniffer.bpf.o\n',
                '#include <bpf/bpf.h>\n',
                '#include <bpf/libbpf.h>\n',
                '#include <net/if.h>\n',
                '\n',
                '#include <cstdint>\n',
                '#include <cstdio>\n',
                '#include <cstring>\n',
                '#include <string>\n',
                '#include <vector>\n',
                '\n',
                '#include "main.h"  // SimpleEvent, el mismo que lee el sniffer\n',
                '\n',
                'using sniffer::SimpleEvent;\n',
                '\n',
                'namespace {\n',
                '\n',
                'int g_fallos = 0;\n',
                'void comprueba(bool ok, const std::string& que) {\n',
                '    std::printf("%s  %s\\n", ok ? "PASA " : "FALLA", que.c_str());\n',
                '    if (!ok) ++g_fallos;\n',
                '}\n',
                '\n',
                'struct Visto {\n',
                '    uint32_t eventos = 0;\n',
                '    SimpleEvent ultimo{};\n',
                '};\n',
                'int al_llegar(void* ctx, void* datos, size_t n) {\n',
                '    auto* v = static_cast<Visto*>(ctx);\n',
                '    ++v->eventos;\n',
                '    if (n >= sizeof(SimpleEvent)) std::memcpy(&v->ultimo, datos, sizeof(SimpleEvent));\n',
                '    return 0;\n',
                '}\n',
                '\n',
                'using Bytes = std::vector<uint8_t>;\n',
                'void pon16(Bytes& b, unsigned v) {\n',
                '    b.push_back(static_cast<uint8_t>((v >> 8) & 0xFF));\n',
                '    b.push_back(static_cast<uint8_t>(v & 0xFF));\n',
                '}\n',
                '\n',
                'struct Etiqueta {\n',
                '    unsigned tipo, tci;\n',
                '};\n',
                'const char* const kCarga = "argus-trama-369!";\n',
                'Bytes trama(const std::vector<Etiqueta>& etiquetas, uint8_t proto) {\n',
                '    Bytes b(12, 0x02);\n',
                '    for (const auto& e : etiquetas) {\n',
                '        pon16(b, e.tipo);\n',
                '        pon16(b, e.tci);\n',
                '    }\n',
                '    pon16(b, 0x0800);\n',
                '    const unsigned l4 = proto == 6 ? 20 : 8;\n',
                '    const size_t carga = std::strlen(kCarga);\n',
                '    b.push_back(0x45);\n',
                '    b.push_back(0);\n',
                '    pon16(b, static_cast<unsigned>(20 + l4 + carga));\n',
                '    for (int i = 0; i < 4; ++i) b.push_back(0);\n',
                '    b.push_back(64);\n',
                '    b.push_back(proto);\n',
                '    pon16(b, 0);\n',
                '    for (const uint8_t x : {198, 51, 100, 7, 198, 51, 100, 9}) b.push_back(x);  // TEST-NET-2\n',
                '    pon16(b, 40000);\n',
                '    pon16(b, 443);\n',
                '    if (proto == 6) {\n',
                '        for (int i = 0; i < 8; ++i) b.push_back(0);\n',
                '        b.push_back(0x50);\n',
                '        b.push_back(0x18);  // PSH ACK\n',
                '        for (int i = 0; i < 6; ++i) b.push_back(0);\n',
                '    } else {\n',
                '        pon16(b, static_cast<unsigned>(8 + carga));\n',
                '        pon16(b, 0);\n',
                '    }\n',
                '    b.insert(b.end(), kCarga, kCarga + carga);\n',
                '    return b;\n',
                '}\n',
                '\n',
                'struct Prueba {\n',
                '    int prog;\n',
                '    ring_buffer* anillo;\n',
                '    Visto visto;\n',
                '    bool pasa(const Bytes& b) {\n',
                '        bpf_test_run_opts t;\n',
                '        std::memset(&t, 0, sizeof(t));\n',
                '        t.sz = sizeof(t);\n',
                '        t.data_in = b.data();\n',
                '        t.data_size_in = static_cast<uint32_t>(b.size());\n',
                '        t.repeat = 1;\n',
                '        visto = Visto{};\n',
                '        return bpf_prog_test_run_opts(prog, &t) == 0 && t.retval == 2 /* XDP_PASS */ && ring_buffer__consume(anillo) >= 0;\n',
                '    }\n',
                '    bool integro(uint8_t proto) const {\n',
                '        const auto& e = visto.ultimo;\n',
                '        const size_t carga = std::strlen(kCarga);\n',
                '        return visto.eventos == 1 && e.protocol == proto && e.src_ip == 0xC6336407u && e.dst_ip == 0xC6336409u &&\n',
                '               e.src_port == 40000 && e.dst_port == 443 && e.ip_header_len == 20 && e.l4_header_len == (proto == 6 ? 20 : 8) &&\n',
                '               e.tcp_flags == (proto == 6 ? 0x18 : 0) && e.payload_len == carga && std::memcmp(e.payload, kCarga, carga) == 0;\n',
                '    }\n',
                '};\n',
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
                '    if (bpf_object__load(o) != 0) {\n',
                '        std::fprintf(stderr, "FALLA  el kernel no carga el objeto (\xbfroot?)\\n");\n',
                '        bpf_object__close(o);\n',
                '        return 2;\n',
                '    }\n',
                '    const auto fd = [&](const char* nombre) { return bpf_map__fd(bpf_object__find_map_by_name(o, nombre)); };\n',
                '    Prueba p{bpf_program__fd(bpf_object__find_program_by_name(o, "xdp_sniffer_enhanced")), nullptr, {}};\n',
                '    p.anillo = ring_buffer__new(fd("events"), al_llegar, &p.visto, nullptr);\n',
                '    const uint32_t lo = if_nametoindex("lo");  // sin contexto, el paquete entra por loopback\n',
                '    const struct {\n',
                '        uint32_t ifindex;\n',
                '        uint8_t modo, es_wan, reservado[2];\n',
                '    } alta = {lo, 1, 0, {0, 0}};\n',
                '    if (lo == 0 || p.anillo == nullptr || bpf_map_update_elem(fd("iface_configs"), &lo, &alta, 0) != 0) {\n',
                '        std::fprintf(stderr, "FALLA  no se pudo preparar la prueba\\n");\n',
                '        ring_buffer__free(p.anillo);\n',
                '        bpf_object__close(o);\n',
                '        return 2;\n',
                '    }\n',
                '    const auto victima = [&](uint8_t proto) {\n',
                '        const struct {\n',
                '            uint32_t ip, proto;\n',
                '        } k = {0xC6336409u, proto};\n',
                '        uint64_t v[2] = {0, 0};\n',
                '        return bpf_map_lookup_elem(fd("ddos_victims"), &k, v) == 0 ? v[0] : uint64_t{0};\n',
                '    };\n',
                '\n',
                '    const std::vector<std::pair<std::string, std::vector<Etiqueta>>> casos{\n',
                '        {"sin etiqueta", {}},\n',
                '        {"802.1Q", {{0x8100, 7}}},\n',
                '        {"802.1ad", {{0x88A8, 7}}},\n',
                '        {"802.1ad y 802.1Q", {{0x88A8, 100}, {0x8100, 7}}},\n',
                '        {"802.1Q dos veces", {{0x8100, 100}, {0x8100, 7}}},\n',
                '    };\n',
                '    for (const uint8_t proto : {uint8_t{6}, uint8_t{17}}) {\n',
                '        const std::string pr = proto == 6 ? "TCP, " : "UDP, ";\n',
                '        for (const auto& [nombre, etiquetas] : casos) {\n',
                '            const uint64_t antes = victima(proto);\n',
                '            comprueba(p.pasa(trama(etiquetas, proto)) && p.integro(proto), "1 " + pr + nombre + ": un evento, el mismo paquete");\n',
                '            comprueba(victima(proto) == antes + 1, "3 " + pr + nombre + ": contado una vez en ddos_victims");\n',
                '        }\n',
                '    }\n',
                '    for (const unsigned tipo : {0x8100u, 0x88A8u}) {\n',
                '        uint32_t mal = 0;\n',
                '        for (unsigned tci = 0; tci <= 0xFFFF; ++tci)\n',
                '            if (!(p.pasa(trama({{tipo, tci}}, 17)) && p.integro(17))) ++mal;\n',
                '        comprueba(mal == 0, std::string("2 ") + (tipo == 0x8100 ? "802.1Q" : "802.1ad") + ", los 65536 valores de la etiqueta (mal: " +\n',
                '                                std::to_string(mal) + ")");\n',
                '    }\n',
                '    uint32_t inventados = 0;\n',
                '    for (const auto& [nombre, etiquetas] : casos) {\n',
                '        const Bytes entera = trama(etiquetas, 17);\n',
                '        for (size_t n = 14; n < entera.size(); ++n) {  // menos de 14 bytes no lo acepta el kernel en esta prueba\n',
                '            if (!p.pasa(Bytes(entera.begin(), entera.begin() + static_cast<std::ptrdiff_t>(n)))) ++inventados;\n',
                '            if (p.visto.eventos > 0 && (p.visto.ultimo.src_port != 40000 || p.visto.ultimo.dst_port != 443)) ++inventados;\n',
                '        }\n',
                '    }\n',
                '    comprueba(inventados == 0, "4 cortada en cualquier byte: ning\xfan evento con puertos inventados");\n',
                '\n',
                '    ring_buffer__free(p.anillo);\n',
                '    bpf_object__close(o);\n',
                '    std::printf("[TRAMAS] RESULTADO %s\\n", g_fallos == 0 ? "PASA" : "FALLA");\n',
                '    return g_fallos == 0 ? 0 : 1;\n',
                '}\n',
            ]),
        ]),
    },
    '2': {
        'sniffer/CMakeLists.txt': (
            '39b539c145f683704a88b08a9e4bd3586a7bb5c629a4eb3a2851caaa367c466a',
            '9711c8a86ec7a73abda9ef5a941201522045d5996390091cd62e09e743e70aea', [
            (1232, 1232, [
                '  # [SIN-ANALIZAR-D369] el aviso de las tramas sin analizar, sin root\n',
                '  add_executable(test_sin_analizar tests/test_sin_analizar.cpp)\n',
                '  target_include_directories(test_sin_analizar PRIVATE ${CMAKE_SOURCE_DIR}/include)\n',
                '  add_test(NAME test_sin_analizar COMMAND test_sin_analizar)\n',
                '\n',
            ]),
        ]),
        'sniffer/config/sniffer.json': (
            '7e050ef5375427d7fb133d775cf1b4726b74ee21cd45864cff691fc651d514b4',
            '78d7bef2a819b210ac651ac375da4771aabd640b5083133a5ba6ba701afe79ee', [
            (173, 174, [
                '    "_doc": "[CONFIG-REGISTRO-D359] repetir_segundos: entero en [60, 86400], defecto 3600. Si alg\xfan campo no sale de este JSON (falta, es de otro tipo, est\xe1 fuera de rango o rompe una regla con otro), el sniffer aplica su valor por defecto, lo dice al arrancar con [CONFIG-DEFAULT] y repite cada repetir_segundos una l\xednea [CONFIG-RESUMEN] con los campos que hay que revisar. Con todo bien, no lo repite. Cada repetir_segundos dice tambi\xe9n, con [SIN-ANALIZAR], si han pasado tramas que no analiza (nada, si no ha habido m\xe1s). Ausente o fuera de rango: 3600 con [CONFIG-DEFAULT] y el sniffer arranca igual.",\n',
            ]),
        ]),
        'sniffer/include/ebpf_loader.hpp': (
            '5112381292974186dbdb7b87369657e6e9b30a88d181df0e982e9c49adc20346',
            '2d9eaaafd80eff7aad310c6ccc6f8a9b64b2c66966f8801a3061a09fc236a797', [
            (8, 8, [
                '#include "sin_analizar.hpp"\n',
            ]),
            (51, 51, [
                '    // [SIN-ANALIZAR-D369] un contador del mapa stats; 0 si no se puede leer\n',
                '    uint64_t get_stat(ClaveStat clave) const;\n',
            ]),
        ]),
        'sniffer/include/sin_analizar.hpp': (
            None,
            '6ea8b38009450cf1983bb872f8834f380b54220824369e71d103827afc09fc60', [
            (0, 0, [
                '#pragma once\n',
                '// sniffer/include/sin_analizar.hpp \u2014 [SIN-ANALIZAR-D369] ning\xfan hueco en silencio: el programa eBPF cuenta las tramas que deja\n',
                '// pasar sin analizar y el sniffer lo dice en el log, como mucho una vez cada config_avisos.repetir_segundos y solo si ha\n',
                '// habido m\xe1s desde la \xfaltima vez. No detiene nada: el tr\xe1fico pasa igual.\n',
                '#include <cstdint>\n',
                '#include <string>\n',
                '\n',
                'namespace sniffer {\n',
                '\n',
                '// Claves del mapa stats (STAT_* en src/kernel/sniffer.bpf.c)\n',
                'enum class ClaveStat : uint32_t {\n',
                '    eventos = 0,\n',
                '    sin_hueco = 1,\n',
                '    l4_truncado = 2,\n',
                '    fragmentos = 3,\n',
                '    control_l2 = 4,\n',
                '    sin_analizar = 5,\n',
                '};\n',
                '\n',
                'class AvisoSinAnalizar {\n',
                'public:\n',
                "    // La l\xednea que toca escribir con el contador en 'total', o vac\xeda si no ha crecido desde la \xfaltima\n",
                '    std::string linea(uint64_t total) {\n',
                '        if (total <= dicho_) {\n',
                '            dicho_ = total;  // si ha retrocedido, el programa se volvi\xf3 a cargar: se cuenta desde ah\xed\n',
                '            return {};\n',
                '        }\n',
                '        const uint64_t nuevas = total - dicho_;\n',
                '        dicho_ = total;\n',
                '        return "[SIN-ANALIZAR] comp=sniffer nuevas=" + std::to_string(nuevas) + " total=" + std::to_string(total) +\n',
                '               " mensaje=\\"han pasado tramas que el sniffer no analiza: ese tr\xe1fico no est\xe1 vigilado\\"";\n',
                '    }\n',
                '\n',
                'private:\n',
                '    uint64_t dicho_ = 0;\n',
                '};\n',
                '\n',
                '}  // namespace sniffer\n',
            ]),
        ]),
        'sniffer/src/kernel/sniffer.bpf.c': (
            '529ed1f57e6542e818ded1f0372bfa4d0ead5111a70cacdc8bf6e0f533f6aa60',
            '04c2798263311e5acff2c44af7af85464fd05d48319447b13e54809e46702808', [
            (35, 35, [
                '/* [SIN-ANALIZAR-D369] lo normal en cualquier red que no lleva datos: no es trafico que analizar */\n',
                '#define TIPO_ARP 0x0806\n',
                '#define TIPO_LLDP 0x88CC\n',
                '#define TIPO_MINIMO 0x0600 /* por debajo no es un tipo, es la longitud de una trama 802.3 (STP y parecidos) */\n',
            ]),
            (127, 128, [
                '#define STAT_CONTROL_L2      4  /* [SIN-ANALIZAR-D369] ARP, LLDP y 802.3 */\n',
                '#define STAT_SIN_ANALIZAR    5  /* [SIN-ANALIZAR-D369] lo demas que pasa sin que nadie lo mire: el sniffer avisa */\n',
                '#define STAT_MAX             6  /* las mismas claves, en include/sin_analizar.hpp */\n',
            ]),
            (214, 215, [
                '        if (ip_start + VLAN_HLEN > data_end) {\n',
                '            stat_inc(STAT_SIN_ANALIZAR);\n',
            ]),
            (216, 216, [
                '        }\n',
            ]),
            (219, 220, [
                '            if (ip_start + VLAN_HLEN > data_end) {\n',
                '                stat_inc(STAT_SIN_ANALIZAR);\n',
            ]),
            (221, 221, [
                '            }\n',
            ]),
            (227, 228, [
                '    if (tipo != TIPO_IPV4) {\n',
                '        stat_inc(tipo == TIPO_ARP || tipo == TIPO_LLDP || tipo < TIPO_MINIMO ? STAT_CONTROL_L2 : STAT_SIN_ANALIZAR);\n',
            ]),
            (229, 229, [
                '    }\n',
            ]),
            (231, 232, [
                '    if (ip_start + 20 > data_end) {\n',
                '        stat_inc(STAT_SIN_ANALIZAR);\n',
            ]),
            (233, 233, [
                '    }\n',
            ]),
            (236, 237, [
                '    /* version 4 y una cabecera de al menos 20 bytes: con menos, se leerian los puertos dentro de la propia cabecera IP */\n',
                '    if ((ip[0] >> 4) != 4 || (ip[0] & 0x0F) < 5) {\n',
                '        stat_inc(STAT_SIN_ANALIZAR);\n',
            ]),
            (238, 238, [
                '    }\n',
            ]),
        ]),
        'sniffer/src/userspace/ebpf_loader.cpp': (
            '48439b1c4051fd6ed2155427ce856bba3d513ea7e4ba2f7b69ebf1d9accb48d8',
            'a0a6bf4ab91f52e635a4f7e91ff1af587c62b242bc645a6979b66bd0caad7fef', [
            (288, 302, [
                'uint64_t EbpfLoader::get_packet_count() { return get_stat(ClaveStat::eventos); }\n',
                '\n',
                'uint64_t EbpfLoader::get_stat(ClaveStat clave) const {\n',
                '    if (!program_loaded_ || stats_fd_ < 0) return 0;\n',
                '    const auto k = static_cast<uint32_t>(clave);\n',
                '    uint64_t v = 0;\n',
                '    return bpf_map_lookup_elem(stats_fd_, &k, &v) == 0 ? v : 0;\n',
            ]),
        ]),
        'sniffer/src/userspace/main.cpp': (
            'f99faed442b8b45e630720785d5117c3cf2d4b06fe966ea3c2bdf81c37e7a906',
            '665b89dcc7afbc535c23e5af5ae534da8a81586c7ff54e83d360179b7ac0b517', [
            (552, 554, [
                '        {   // [SIGWAIT-D300] espera la senal de parada sin sondeo; despierta sola cada config_avisos.repetir_segundos para\n',
                '            // repetir [CONFIG-RESUMEN], si hay algo que arreglar en el JSON [CONFIG-REGISTRO-D359], y para decir si han pasado\n',
                '            // tramas sin analizar [SIN-ANALIZAR-D369], que tambien se dice al parar\n',
            ]),
            (555, 557, [
                '            sniffer::AvisoSinAnalizar sin_analizar;\n',
                '            const auto decir_sin_analizar = [&] {\n',
                '                const std::string l = sin_analizar.linea(ebpf_loader.get_stat(sniffer::ClaveStat::sin_analizar));\n',
                '                if (!l.empty()) std::cout << l + "\\n" << std::flush;\n',
                '            };\n',
            ]),
            (558, 559, [
                '                g_senales_parada, g_config.avisos_repetir_segundos * 1000LL,\n',
                '                [&] {\n',
                '                    g_config.registro.escribir_resumen();\n',
                '                    decir_sin_analizar();\n',
                '                },\n',
                '                sig);\n',
                '            decir_sin_analizar();\n',
            ]),
        ]),
        'sniffer/tests/test_sin_analizar.cpp': (
            None,
            '08e0a151833acede5f93c7df4121ad5caf4802250bcbe2caf717a3a1992e6560', [
            (0, 0, [
                '// sniffer/tests/test_sin_analizar.cpp \u2014 [SIN-ANALIZAR-D369] cu\xe1ndo y qu\xe9 se dice de las tramas sin analizar. Sin root.\n',
                '//   1 con el contador a 0, nada; 2 al crecer, una l\xednea con las nuevas y el total; 3 si no crece, nada;\n',
                '//   4 vuelve a crecer: solo las nuevas; 5 si retrocede (programa recargado), nada, y desde ah\xed cuenta bien;\n',
                '//   6 una sola l\xednea, sin saltos.\n',
                '#include "sin_analizar.hpp"\n',
                '\n',
                '#include <cstdio>\n',
                '#include <string>\n',
                '\n',
                'namespace {\n',
                'int g_fallos = 0;\n',
                'void comprueba(bool ok, const char* que) {\n',
                '    std::printf("%s  %s\\n", ok ? "PASA " : "FALLA", que);\n',
                '    if (!ok) ++g_fallos;\n',
                '}\n',
                '}  // namespace\n',
                '\n',
                'int main() {\n',
                '    sniffer::AvisoSinAnalizar a;\n',
                '    comprueba(a.linea(0).empty(), "1 contador a 0: nada");\n',
                '    const std::string l = a.linea(5);\n',
                '    comprueba(l.rfind("[SIN-ANALIZAR] comp=sniffer nuevas=5 total=5 ", 0) == 0, "2 al crecer: las nuevas y el total");\n',
                '    comprueba(l.find(\'\\n\') == std::string::npos, "6 una sola l\xednea");\n',
                '    comprueba(a.linea(5).empty(), "3 sin m\xe1s: nada");\n',
                '    comprueba(a.linea(12).rfind("[SIN-ANALIZAR] comp=sniffer nuevas=7 total=12 ", 0) == 0, "4 vuelve a crecer: solo las nuevas");\n',
                '    comprueba(a.linea(3).empty(), "5 retrocede: nada");\n',
                '    comprueba(a.linea(4).rfind("[SIN-ANALIZAR] comp=sniffer nuevas=1 total=4 ", 0) == 0, "5 y desde ah\xed cuenta bien");\n',
                '    std::printf("RESULTADO %s\\n", g_fallos == 0 ? "PASA" : "FALLA");\n',
                '    return g_fallos == 0 ? 0 : 1;\n',
                '}\n',
            ]),
        ]),
        'sniffer/tests/test_tramas_visibles.cpp': (
            '9f813d5c8945508fc6ec7e6bb7d26d313720cb945793a3664728863166148816',
            'a736257c68a33c4f23ddb4f0fefa0206f3da2d32fe80b74fe0a86509d9c5d97d', [
            (4, 5, [
                '//   2 con cada etiqueta, sus 65536 valores (identificador, prioridad y DEI);\n',
            ]),
            (6, 7, [
                '//   4 una trama cortada en cualquier byte no da un evento con puertos inventados;\n',
                '//   5 [SIN-ANALIZAR-D369] ninguna trama se pierde en silencio: cada una suma uno en un contador, y solo en uno: evento,\n',
                '//     control de nivel 2 (ARP, LLDP, 802.3) o sin analizar. Con todos los tipos de Ethernet, y con cabeceras IP imposibles.\n',
            ]),
            (18, 19, [
                '#include "main.h"          // SimpleEvent, el mismo que lee el sniffer\n',
                '#include "sin_analizar.hpp"  // las claves de los contadores\n',
            ]),
            (179, 179, [
                '    using sniffer::ClaveStat;\n',
                '    constexpr uint32_t kClaves = 6;\n',
                '    const auto contadores = [&] {\n',
                '        std::vector<uint64_t> v(kClaves, 0);\n',
                '        for (uint32_t i = 0; i < kClaves; ++i) (void)bpf_map_lookup_elem(fd("stats"), &i, &v[i]);\n',
                '        return v;\n',
                '    };\n',
                "    // pasa 'b' y dice qu\xe9 contador sube; si no es exactamente uno, y de uno en uno, devuelve kClaves\n",
                '    const auto sube = [&](const Bytes& b) {\n',
                '        const auto antes = contadores();\n',
                '        const bool ok = p.pasa(b);\n',
                '        const auto despues = contadores();\n',
                '        uint32_t cual = kClaves, cuantos = 0;\n',
                '        for (uint32_t i = 0; i < kClaves; ++i)\n',
                '            if (despues[i] != antes[i]) {\n',
                '                cual = despues[i] == antes[i] + 1 ? i : kClaves;\n',
                '                ++cuantos;\n',
                '            }\n',
                '        return ok && cuantos == 1 ? cual : kClaves;\n',
                '    };\n',
                '    const auto clave = [](ClaveStat c) { return static_cast<uint32_t>(c); };\n',
                '    uint32_t mal_tipo = 0;\n',
                '    for (unsigned tipo = 0; tipo <= 0xFFFF; ++tipo) {\n',
                '        if (tipo == 0x8100 || tipo == 0x88A8) continue;  // etiquetas: casos 1 y 2\n',
                '        Bytes b = trama({}, 17);\n',
                '        b[12] = static_cast<uint8_t>(tipo >> 8);\n',
                '        b[13] = static_cast<uint8_t>(tipo & 0xFF);\n',
                '        const bool control = tipo < 0x0600 || tipo == 0x0806 || tipo == 0x88CC;\n',
                '        const uint32_t espera = tipo == 0x0800 ? clave(ClaveStat::eventos)\n',
                '                                : control      ? clave(ClaveStat::control_l2)\n',
                '                                               : clave(ClaveStat::sin_analizar);\n',
                '        if (sube(b) != espera || (tipo != 0x0800 && p.visto.eventos != 0)) ++mal_tipo;\n',
                '    }\n',
                '    comprueba(mal_tipo == 0, "5 los 65534 tipos de Ethernet que no son etiquetas, cada uno en su contador (mal: " + std::to_string(mal_tipo) + ")");\n',
                '    uint32_t mal_ip = 0;\n',
                '    for (unsigned primero = 0; primero <= 0xFF; ++primero) {\n',
                '        Bytes b = trama({}, 17);\n',
                '        b[14] = static_cast<uint8_t>(primero);  // versi\xf3n y longitud de la cabecera\n',
                '        const bool vale = (primero >> 4) == 4 && (primero & 0x0F) >= 5;\n',
                '        const uint32_t c = sube(b);\n',
                '        const bool visto = c == clave(ClaveStat::eventos) || c == clave(ClaveStat::l4_truncado);\n',
                '        if (vale ? !visto : (c != clave(ClaveStat::sin_analizar) || p.visto.eventos != 0)) ++mal_ip;\n',
                '    }\n',
                '    comprueba(mal_ip == 0, "5 los 256 valores de versi\xf3n y longitud de cabecera IP (mal: " + std::to_string(mal_ip) + ")");\n',
                '    comprueba(sube(trama({{0x88A8, 1}, {0x8100, 2}, {0x8100, 3}}, 17)) == clave(ClaveStat::sin_analizar),\n',
                '              "5 con tres etiquetas: sin analizar, y se cuenta");\n',
                '    uint32_t en_silencio = 0;\n',
                '    for (const auto& [nombre, etiquetas] : casos) {\n',
                '        const Bytes entera = trama(etiquetas, 17);\n',
                '        for (size_t n = 14; n <= entera.size(); ++n)\n',
                '            if (sube(Bytes(entera.begin(), entera.begin() + static_cast<std::ptrdiff_t>(n))) == kClaves) ++en_silencio;\n',
                '    }\n',
                '    comprueba(en_silencio == 0, "5 cortada en cualquier byte: tambi\xe9n se cuenta (en silencio: " + std::to_string(en_silencio) + ")");\n',
                '\n',
            ]),
        ]),
    },

}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d369_tramas.py 1|2')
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
