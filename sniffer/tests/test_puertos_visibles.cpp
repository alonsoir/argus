// sniffer/tests/test_puertos_visibles.cpp — [SIN-FILTRO-D369] DEBT-SNIFFER-FILTRO-PUERTOS-001: el sniffer mira todos los
// puertos. Contra el programa eBPF de verdad, con BPF_PROG_TEST_RUN (sin interfaz ni tráfico; no toca el sniffer que esté
// en marcha: carga su propia copia). Root y kernel con BPF: make test-sniffer-puertos.
//   1 cada puerto, de 0 a 65535, como origen y como destino, en TCP y en UDP: sale un evento, y solo uno, con sus puertos;
//   2 ninguno descartado ni perdido, según los contadores del propio programa;
//   3 el objeto solo trae los mapas de esta lista. Uno nuevo hace fallar el test a propósito: si sirve para dejar de mirar
//     algo, 1 no lo vería con el mapa vacío.
// Uso: sudo ./test_puertos_visibles sniffer.bpf.o      Coste: lineal en el número de paquetes (262144).
#include <bpf/bpf.h>
#include <bpf/libbpf.h>
#include <net/if.h>

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <set>
#include <string>

namespace {

int g_fallos = 0;
void comprueba(bool ok, const char* que) {
    std::printf("%s  %s\n", ok ? "PASA " : "FALLA", que);
    if (!ok) ++g_fallos;
}

// El principio de simple_event (sniffer.bpf.c), empaquetado
struct [[gnu::packed]] Evento {
    uint32_t src_ip, dst_ip;
    uint16_t src_port, dst_port;
    uint8_t protocol;
};

struct Visto {
    uint32_t eventos = 0;
    Evento ultimo{};
};
int al_llegar(void* ctx, void* datos, size_t n) {
    auto* v = static_cast<Visto*>(ctx);
    ++v->eventos;
    if (n >= sizeof(Evento)) std::memcpy(&v->ultimo, datos, sizeof(Evento));
    return 0;
}

constexpr uint32_t kLargo = 14 + 20 + 20;
void paquete(uint8_t* p, uint8_t proto, uint16_t origen, uint16_t destino) {
    std::memset(p, 0, kLargo);
    p[12] = 0x08;  // IPv4
    uint8_t* ip = p + 14;
    ip[0] = 0x45;
    ip[3] = kLargo - 14;
    ip[8] = 64;
    ip[9] = proto;
    const uint8_t dirs[8] = {198, 51, 100, 7, 198, 51, 100, 9};  // TEST-NET-2
    std::memcpy(ip + 12, dirs, sizeof(dirs));
    uint8_t* l4 = ip + 20;
    l4[0] = static_cast<uint8_t>(origen >> 8);
    l4[1] = static_cast<uint8_t>(origen & 0xFF);
    l4[2] = static_cast<uint8_t>(destino >> 8);
    l4[3] = static_cast<uint8_t>(destino & 0xFF);
    if (proto == 6) l4[12] = 0x50;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) {
        std::fprintf(stderr, "uso: sudo %s sniffer.bpf.o\n", argv[0]);
        return 2;
    }
    bpf_object* o = bpf_object__open_file(argv[1], nullptr);
    if (o == nullptr) {
        std::fprintf(stderr, "FALLA  no se abre %s\n", argv[1]);
        return 2;
    }
    bpf_program* prog = nullptr;
    bpf_object__for_each_program(prog, o) bpf_program__set_type(prog, BPF_PROG_TYPE_XDP);

    const std::set<std::string> conocidos{"iface_configs", "events", "stats", "ddos_victims"};
    std::set<std::string> hay;
    bpf_map* m = nullptr;
    bpf_object__for_each_map(m, o) {
        const std::string nombre = bpf_map__name(m);
        if (nombre.find('.') == std::string::npos) hay.insert(nombre);  // .rodata y .bss los pone el compilador
    }
    comprueba(hay == conocidos, "el objeto trae los mapas conocidos y ninguno más");
    for (const auto& x : hay)
        if (conocidos.count(x) == 0) std::printf("       mapa desconocido: %s\n", x.c_str());

    if (bpf_object__load(o) != 0) {
        std::fprintf(stderr, "FALLA  el kernel no carga el objeto (¿root?)\n");
        bpf_object__close(o);
        return 2;
    }
    const auto fd = [&](const char* nombre) { return bpf_map__fd(bpf_object__find_map_by_name(o, nombre)); };
    const int pfd = bpf_program__fd(bpf_object__find_program_by_name(o, "xdp_sniffer_enhanced"));

    // Sin contexto, el paquete entra por loopback: el programa solo mira las interfaces dadas de alta
    const uint32_t lo = if_nametoindex("lo");
    const struct {
        uint32_t ifindex;
        uint8_t modo, es_wan, reservado[2];
    } alta = {lo, 1, 0, {0, 0}};
    Visto visto;
    ring_buffer* anillo = ring_buffer__new(fd("events"), al_llegar, &visto, nullptr);
    if (lo == 0 || bpf_map_update_elem(fd("iface_configs"), &lo, &alta, 0) != 0 || anillo == nullptr) {
        std::fprintf(stderr, "FALLA  no se pudo preparar la prueba\n");
        ring_buffer__free(anillo);
        bpf_object__close(o);
        return 2;
    }

    uint64_t enviados = 0;
    for (const uint8_t proto : {uint8_t{6}, uint8_t{17}}) {
        for (const bool como_origen : {true, false}) {
            uint32_t mal = 0;
            int primero = -1;
            for (uint32_t puerto = 0; puerto <= 65535; ++puerto) {
                const uint16_t p = static_cast<uint16_t>(puerto);
                const uint16_t otro = 40000;
                uint8_t pkt[kLargo];
                paquete(pkt, proto, como_origen ? p : otro, como_origen ? otro : p);
                bpf_test_run_opts t;
                std::memset(&t, 0, sizeof(t));
                t.sz = sizeof(t);
                t.data_in = pkt;
                t.data_size_in = kLargo;
                t.repeat = 1;
                visto = Visto{};
                const bool ok = bpf_prog_test_run_opts(pfd, &t) == 0 && t.retval == 2 /* XDP_PASS */ &&
                                ring_buffer__consume(anillo) >= 0 && visto.eventos == 1 &&
                                visto.ultimo.protocol == proto && visto.ultimo.src_port == (como_origen ? p : otro) &&
                                visto.ultimo.dst_port == (como_origen ? otro : p);
                ++enviados;
                if (!ok) {
                    ++mal;
                    if (primero < 0) primero = static_cast<int>(puerto);
                }
            }
            const std::string que = std::string(proto == 6 ? "TCP" : "UDP") + ", los 65536 puertos de " +
                                    (como_origen ? "origen" : "destino") + ": un evento cada uno";
            comprueba(mal == 0, que.c_str());
            if (mal != 0) std::printf("       sin su evento: %u; el primero, %d\n", mal, primero);
        }
    }

    // Contadores del programa: 0 eventos, 1 reservas fallidas, 2 descartes
    uint64_t c[3] = {0, 0, 0};
    bool leidos = true;
    for (uint32_t i = 0; i < 3; ++i) leidos = bpf_map_lookup_elem(fd("stats"), &i, &c[i]) == 0 && leidos;
    comprueba(leidos && c[0] == enviados && c[1] == 0 && c[2] == 0, "los contadores: todos emitidos, 0 perdidos y 0 descartados");
    std::printf("       enviados=%llu eventos=%llu perdidos=%llu descartados=%llu\n",
                static_cast<unsigned long long>(enviados), static_cast<unsigned long long>(c[0]),
                static_cast<unsigned long long>(c[1]), static_cast<unsigned long long>(c[2]));

    ring_buffer__free(anillo);
    bpf_object__close(o);
    std::printf("[PUERTOS] RESULTADO %s\n", g_fallos == 0 ? "PASA" : "FALLA");
    return g_fallos == 0 ? 0 : 1;
}
