// sniffer/tests/test_promiscuo.cpp — [PROMISCUO-D370] el modo promiscuo que pide el sniffer, contra el kernel. Usa «lo». Root:
// lo lanza make test-sniffer-tramas.
//   1 al activarlo, la interfaz queda en modo promiscuo y no hay aviso; 2 quitarlo desde fuera (lo que hace «ip link set lo promisc
//   off») no lo quita; 3 al destruirse, la interfaz queda como estaba; 4 una interfaz que no existe: motivo, aviso con su nombre y
//   las demás siguen; 5 el aviso, una sola línea.
#include "promiscuo.hpp"

#include <sys/ioctl.h>

#include <cstdio>
#include <fstream>
#include <memory>

namespace {
int g_fallos = 0;
void comprueba(bool ok, const char* que) {
    std::printf("%s  %s\n", ok ? "PASA " : "FALLA", que);
    if (!ok) ++g_fallos;
}
bool promiscua() {  // dev->flags, con lo que piden los sockets (ip link show no lo enseña)
    std::ifstream f("/sys/class/net/lo/flags");
    std::string s;
    f >> s;
    return !s.empty() && (std::stoul(s, nullptr, 16) & IFF_PROMISC) != 0;
}
bool desde_fuera(bool poner) {
    const int s = ::socket(AF_INET, SOCK_DGRAM, 0);
    ifreq r{};
    std::strcpy(r.ifr_name, "lo");
    bool ok = s >= 0 && ::ioctl(s, SIOCGIFFLAGS, &r) == 0;
    const int marcas = poner ? (r.ifr_flags | IFF_PROMISC) : (r.ifr_flags & ~IFF_PROMISC);
    r.ifr_flags = static_cast<short>(marcas);
    ok = ok && ::ioctl(s, SIOCSIFFLAGS, &r) == 0;
    if (s >= 0) ::close(s);
    return ok;
}
}  // namespace

int main() {
    if (promiscua()) {
        std::printf("FALLA  «lo» ya estaba en modo promiscuo: la prueba no diría nada\n");
        return 2;
    }
    auto p = std::make_unique<sniffer::Promiscuo>();
    comprueba(p->activar("lo").empty() && promiscua() && p->aviso().empty(), "1 al activarlo, promiscua y sin aviso");
    comprueba(desde_fuera(true) && desde_fuera(false) && promiscua(), "2 quitarlo desde fuera no lo quita");
    comprueba(!p->activar("noexiste0").empty(), "4 una interfaz que no existe: dice el motivo");
    const std::string a = p->aviso();
    comprueba(a.rfind("[PROMISCUO] comp=sniffer resultado=fallo interfaces=noexiste0 ", 0) == 0, "4 y el aviso, con su nombre");
    comprueba(a.find('\n') == std::string::npos, "5 el aviso, una sola línea");
    comprueba(promiscua(), "4 y la otra sigue promiscua");
    p.reset();
    comprueba(!promiscua(), "3 al destruirse, como estaba");
    std::printf("[PROMISCUO] RESULTADO %s\n", g_fallos == 0 ? "PASA" : "FALLA");
    return g_fallos == 0 ? 0 : 1;
}
