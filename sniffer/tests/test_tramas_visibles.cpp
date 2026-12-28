// sniffer/tests/test_tramas_visibles.cpp — [TRAMAS-D369] DEBT-SNIFFER-TRAMAS-001: el sniffer ve el mismo paquete IPv4 venga
// como venga la trama Ethernet. Contra el programa eBPF de verdad, con BPF_PROG_TEST_RUN (carga su propia copia: no toca el
// sniffer en marcha). Root y kernel con BPF: make test-sniffer-tramas.
//   1 sin etiqueta, con una (802.1Q, 802.1ad) y con dos: un evento, con las mismas direcciones, puertos, cabeceras y carga;
//   2 con cada etiqueta, los 4096 identificadores de VLAN y las 8 prioridades;
//   3 y se cuenta en ddos_victims, una vez por paquete;
//   4 una trama cortada en cualquier byte no da un evento con puertos inventados.
// Uso: sudo ./test_tramas_visibles sniffer.bpf.o
#include <bpf/bpf.h>
#include <bpf/libbpf.h>
#include <net/if.h>

#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

#include "main.h"  // SimpleEvent, el mismo que lee el sniffer

using sniffer::SimpleEvent;

namespace {

int g_fallos = 0;
void comprueba(bool ok, const std::string& que) {
    std::printf("%s  %s\n", ok ? "PASA " : "FALLA", que.c_str());
    if (!ok) ++g_fallos;
}

struct Visto {
    uint32_t eventos = 0;
    SimpleEvent ultimo{};
};
int al_llegar(void* ctx, void* datos, size_t n) {
    auto* v = static_cast<Visto*>(ctx);
    ++v->eventos;
    if (n >= sizeof(SimpleEvent)) std::memcpy(&v->ultimo, datos, sizeof(SimpleEvent));
    return 0;
}

using Bytes = std::vector<uint8_t>;
void pon16(Bytes& b, unsigned v) {
    b.push_back(static_cast<uint8_t>((v >> 8) & 0xFF));
    b.push_back(static_cast<uint8_t>(v & 0xFF));
}

struct Etiqueta {
    unsigned tipo, tci;
};
const char* const kCarga = "argus-trama-369!";
Bytes trama(const std::vector<Etiqueta>& etiquetas, uint8_t proto) {
    Bytes b(12, 0x02);
    for (const auto& e : etiquetas) {
        pon16(b, e.tipo);
        pon16(b, e.tci);
    }
    pon16(b, 0x0800);
    const unsigned l4 = proto == 6 ? 20 : 8;
    const size_t carga = std::strlen(kCarga);
    b.push_back(0x45);
    b.push_back(0);
    pon16(b, static_cast<unsigned>(20 + l4 + carga));
    for (int i = 0; i < 4; ++i) b.push_back(0);
    b.push_back(64);
    b.push_back(proto);
    pon16(b, 0);
    for (const uint8_t x : {198, 51, 100, 7, 198, 51, 100, 9}) b.push_back(x);  // TEST-NET-2
    pon16(b, 40000);
    pon16(b, 443);
    if (proto == 6) {
        for (int i = 0; i < 8; ++i) b.push_back(0);
        b.push_back(0x50);
        b.push_back(0x18);  // PSH ACK
        for (int i = 0; i < 6; ++i) b.push_back(0);
    } else {
        pon16(b, static_cast<unsigned>(8 + carga));
        pon16(b, 0);
    }
    b.insert(b.end(), kCarga, kCarga + carga);
    return b;
}

struct Prueba {
    int prog;
    ring_buffer* anillo;
    Visto visto;
    bool pasa(const Bytes& b) {
        bpf_test_run_opts t;
        std::memset(&t, 0, sizeof(t));
        t.sz = sizeof(t);
        t.data_in = b.data();
        t.data_size_in = static_cast<uint32_t>(b.size());
        t.repeat = 1;
        visto = Visto{};
        return bpf_prog_test_run_opts(prog, &t) == 0 && t.retval == 2 /* XDP_PASS */ && ring_buffer__consume(anillo) >= 0;
    }
    bool integro(uint8_t proto) const {
        const auto& e = visto.ultimo;
        const size_t carga = std::strlen(kCarga);
        return visto.eventos == 1 && e.protocol == proto && e.src_ip == 0xC6336407u && e.dst_ip == 0xC6336409u &&
               e.src_port == 40000 && e.dst_port == 443 && e.ip_header_len == 20 && e.l4_header_len == (proto == 6 ? 20 : 8) &&
               e.tcp_flags == (proto == 6 ? 0x18 : 0) && e.payload_len == carga && std::memcmp(e.payload, kCarga, carga) == 0;
    }
};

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
    if (bpf_object__load(o) != 0) {
        std::fprintf(stderr, "FALLA  el kernel no carga el objeto (¿root?)\n");
        bpf_object__close(o);
        return 2;
    }
    const auto fd = [&](const char* nombre) { return bpf_map__fd(bpf_object__find_map_by_name(o, nombre)); };
    Prueba p{bpf_program__fd(bpf_object__find_program_by_name(o, "xdp_sniffer_enhanced")), nullptr, {}};
    p.anillo = ring_buffer__new(fd("events"), al_llegar, &p.visto, nullptr);
    const uint32_t lo = if_nametoindex("lo");  // sin contexto, el paquete entra por loopback
    const struct {
        uint32_t ifindex;
        uint8_t modo, es_wan, reservado[2];
    } alta = {lo, 1, 0, {0, 0}};
    if (lo == 0 || p.anillo == nullptr || bpf_map_update_elem(fd("iface_configs"), &lo, &alta, 0) != 0) {
        std::fprintf(stderr, "FALLA  no se pudo preparar la prueba\n");
        ring_buffer__free(p.anillo);
        bpf_object__close(o);
        return 2;
    }
    const auto victima = [&](uint8_t proto) {
        const struct {
            uint32_t ip, proto;
        } k = {0xC6336409u, proto};
        uint64_t v[2] = {0, 0};
        return bpf_map_lookup_elem(fd("ddos_victims"), &k, v) == 0 ? v[0] : uint64_t{0};
    };

    const std::vector<std::pair<std::string, std::vector<Etiqueta>>> casos{
        {"sin etiqueta", {}},
        {"802.1Q", {{0x8100, 7}}},
        {"802.1ad", {{0x88A8, 7}}},
        {"802.1ad y 802.1Q", {{0x88A8, 100}, {0x8100, 7}}},
        {"802.1Q dos veces", {{0x8100, 100}, {0x8100, 7}}},
    };
    for (const uint8_t proto : {uint8_t{6}, uint8_t{17}}) {
        const std::string pr = proto == 6 ? "TCP, " : "UDP, ";
        for (const auto& [nombre, etiquetas] : casos) {
            const uint64_t antes = victima(proto);
            comprueba(p.pasa(trama(etiquetas, proto)) && p.integro(proto), "1 " + pr + nombre + ": un evento, el mismo paquete");
            comprueba(victima(proto) == antes + 1, "3 " + pr + nombre + ": contado una vez en ddos_victims");
        }
    }
    for (const unsigned tipo : {0x8100u, 0x88A8u}) {
        uint32_t mal = 0;
        for (unsigned tci = 0; tci <= 0xFFFF; ++tci)
            if (!(p.pasa(trama({{tipo, tci}}, 17)) && p.integro(17))) ++mal;
        comprueba(mal == 0, std::string("2 ") + (tipo == 0x8100 ? "802.1Q" : "802.1ad") + ", los 65536 valores de la etiqueta (mal: " +
                                std::to_string(mal) + ")");
    }
    uint32_t inventados = 0;
    for (const auto& [nombre, etiquetas] : casos) {
        const Bytes entera = trama(etiquetas, 17);
        for (size_t n = 14; n < entera.size(); ++n) {  // menos de 14 bytes no lo acepta el kernel en esta prueba
            if (!p.pasa(Bytes(entera.begin(), entera.begin() + static_cast<std::ptrdiff_t>(n)))) ++inventados;
            if (p.visto.eventos > 0 && (p.visto.ultimo.src_port != 40000 || p.visto.ultimo.dst_port != 443)) ++inventados;
        }
    }
    comprueba(inventados == 0, "4 cortada en cualquier byte: ningún evento con puertos inventados");

    ring_buffer__free(p.anillo);
    bpf_object__close(o);
    std::printf("[TRAMAS] RESULTADO %s\n", g_fallos == 0 ? "PASA" : "FALLA");
    return g_fallos == 0 ? 0 : 1;
}
