#!/usr/bin/env python3
# d370_promiscuo.py - DAY370 (PROMISCUO-D370). En la raiz del repo, sobre fix/d369-sniffer-sin-analizar con d370_largo.py 1 y 2:
#   python3 scripts/etcd_ha/d370_promiscuo.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            'e96951231e635e44596745b32e13daf733910b8101a815896c570b5cdf2a64bc',
            '5b803731163bc3b1960ade80907bd3affd904cef75e28d5398b7f50093b286ac', [
            (1275, 1276, [
                '# [TRAMAS-D369] El sniffer ve el mismo paquete venga como venga la trama Ethernet. Igual que test-sniffer-puertos. Y\n',
                '# [PROMISCUO-D370] pone sus interfaces en modo promiscuo.\n',
            ]),
            (1278, 1279, [
                '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target bpf_program && cmake --build . --target test_tramas_visibles test_promiscuo && sudo timeout 300 ./test_tramas_visibles ./sniffer.bpf.o && sudo timeout 60 ./test_promiscuo"\n',
            ]),
        ]),
        'sniffer/CMakeLists.txt': (
            '9711c8a86ec7a73abda9ef5a941201522045d5996390091cd62e09e743e70aea',
            '0cdb1890339fde52766b49ed2e5281e4fd7420ec534c5b304b7bce7f34fe632e', [
            (1247, 1247, [
                '  add_executable(test_promiscuo tests/test_promiscuo.cpp)  # [PROMISCUO-D370] root; la lanza make test-sniffer-tramas\n',
                '  target_include_directories(test_promiscuo PRIVATE ${CMAKE_SOURCE_DIR}/include)\n',
            ]),
        ]),
        'sniffer/include/promiscuo.hpp': (
            None,
            '447f46b0ac55acfb0748160150a7a877b48dde333f709e3890a16f6c4d5c4107', [
            (0, 0, [
                '#pragma once\n',
                '// sniffer/include/promiscuo.hpp \u2014 [PROMISCUO-D370] el sniffer pone \xe9l mismo sus interfaces en modo promiscuo mientras vive. Sin\n',
                '// \xe9l, la tarjeta descarta tramas antes de que lleguen al programa eBPF, y nadie lo ve. Se pide con un socket de paquetes\n',
                '// (PACKET_MR_PROMISC): el kernel lleva la cuenta, as\xed que un \xabip link set \u2026 promisc off\xbb no lo quita, y al morir el proceso, como\n',
                '// sea que muera, se deshace solo. El socket lleva protocolo 0: no recibe ning\xfan paquete.\n',
                '#include <linux/if_packet.h>\n',
                '#include <net/if.h>\n',
                '#include <sys/socket.h>\n',
                '#include <unistd.h>\n',
                '\n',
                '#include <cerrno>\n',
                '#include <cstring>\n',
                '#include <string>\n',
                '\n',
                'namespace sniffer {\n',
                '\n',
                'class Promiscuo {\n',
                'public:\n',
                '    Promiscuo() = default;\n',
                '    ~Promiscuo() {\n',
                '        if (fd_ >= 0) ::close(fd_);\n',
                '    }\n',
                '    Promiscuo(const Promiscuo&) = delete;\n',
                '    Promiscuo& operator=(const Promiscuo&) = delete;\n',
                '\n',
                '    // Vac\xedo si la interfaz queda en modo promiscuo; si no, el motivo. No impide arrancar: se avisa.\n',
                '    std::string activar(const std::string& interfaz) {\n',
                '        const unsigned indice = ::if_nametoindex(interfaz.c_str());\n',
                '        if (indice == 0) return anota(interfaz, errno);\n',
                '        if (fd_ < 0) fd_ = ::socket(AF_PACKET, SOCK_RAW | SOCK_CLOEXEC, 0);\n',
                '        if (fd_ < 0) return anota(interfaz, errno);\n',
                '        packet_mreq pide{};\n',
                '        pide.mr_ifindex = static_cast<int>(indice);\n',
                '        pide.mr_type = PACKET_MR_PROMISC;\n',
                '        if (::setsockopt(fd_, SOL_PACKET, PACKET_ADD_MEMBERSHIP, &pide, sizeof(pide)) != 0) return anota(interfaz, errno);\n',
                '        return {};\n',
                '    }\n',
                '\n',
                '    // La l\xednea del log mientras alguna interfaz siga sin \xe9l (al arrancar y cada config_avisos.repetir_segundos), o vac\xeda\n',
                '    std::string aviso() const {\n',
                '        if (fallos_.empty()) return {};\n',
                '        return "[PROMISCUO] comp=sniffer resultado=fallo interfaces=" + fallos_ +\n',
                '               " msg=\\"sin modo promiscuo: la tarjeta puede descartar tramas antes de que el sniffer las vea\\"";\n',
                '    }\n',
                '\n',
                'private:\n',
                '    std::string anota(const std::string& interfaz, int error) {\n',
                "        if (!fallos_.empty()) fallos_ += ',';\n",
                '        fallos_ += interfaz;\n',
                '        return std::strerror(error);\n',
                '    }\n',
                '\n',
                '    int fd_ = -1;\n',
                '    std::string fallos_;\n',
                '};\n',
                '\n',
                '}  // namespace sniffer\n',
            ]),
        ]),
        'sniffer/src/userspace/main.cpp': (
            '665b89dcc7afbc535c23e5af5ae534da8a81586c7ff54e83d360179b7ac0b517',
            '0e19b86cd6b224f7a31a8ad8ba47024decb1a206edee8e70c4d313cc21291410', [
            (16, 16, [
                '#include "promiscuo.hpp"  // [PROMISCUO-D370]\n',
            ]),
            (378, 378, [
                '        // [PROMISCUO-D370] lo pone el sniffer, no la instalaci\xf3n. Si no puede, arranca igual y avisa\n',
                '        sniffer::Promiscuo promiscuo;\n',
                '        for (const auto& iface : destinos) {\n',
                '            const std::string motivo = promiscuo.activar(iface);\n',
                '            std::cout << (motivo.empty() ? "[PROMISCUO] comp=sniffer resultado=activado interfaz=" + iface + "\\n"\n',
                '                                         : "[PROMISCUO] comp=sniffer resultado=fallo interfaz=" + iface + " motivo=\\"" + motivo + "\\"\\n")\n',
                '                      << std::flush;\n',
                '        }\n',
                '\n',
            ]),
            (566, 566, [
                '                    const std::string l = promiscuo.aviso();  // [PROMISCUO-D370]\n',
                '                    if (!l.empty()) std::cout << l + "\\n" << std::flush;\n',
            ]),
        ]),
        'sniffer/tests/test_promiscuo.cpp': (
            None,
            'ae7c6ebf279898528060a9186b246f16ca3115001ddaa1468caf6e39d555798c', [
            (0, 0, [
                '// sniffer/tests/test_promiscuo.cpp \u2014 [PROMISCUO-D370] el modo promiscuo que pide el sniffer, contra el kernel. Usa \xablo\xbb. Root:\n',
                '// lo lanza make test-sniffer-tramas.\n',
                '//   1 al activarlo, la interfaz queda en modo promiscuo y no hay aviso; 2 quitarlo desde fuera (lo que hace \xabip link set lo promisc\n',
                '//   off\xbb) no lo quita; 3 al destruirse, la interfaz queda como estaba; 4 una interfaz que no existe: motivo, aviso con su nombre y\n',
                '//   las dem\xe1s siguen; 5 el aviso, una sola l\xednea.\n',
                '#include "promiscuo.hpp"\n',
                '\n',
                '#include <sys/ioctl.h>\n',
                '\n',
                '#include <cstdio>\n',
                '#include <fstream>\n',
                '#include <memory>\n',
                '\n',
                'namespace {\n',
                'int g_fallos = 0;\n',
                'void comprueba(bool ok, const char* que) {\n',
                '    std::printf("%s  %s\\n", ok ? "PASA " : "FALLA", que);\n',
                '    if (!ok) ++g_fallos;\n',
                '}\n',
                'bool promiscua() {  // dev->flags, con lo que piden los sockets (ip link show no lo ense\xf1a)\n',
                '    std::ifstream f("/sys/class/net/lo/flags");\n',
                '    std::string s;\n',
                '    f >> s;\n',
                '    return !s.empty() && (std::stoul(s, nullptr, 16) & IFF_PROMISC) != 0;\n',
                '}\n',
                'bool desde_fuera(bool poner) {\n',
                '    const int s = ::socket(AF_INET, SOCK_DGRAM, 0);\n',
                '    ifreq r{};\n',
                '    std::strcpy(r.ifr_name, "lo");\n',
                '    bool ok = s >= 0 && ::ioctl(s, SIOCGIFFLAGS, &r) == 0;\n',
                '    const int marcas = poner ? (r.ifr_flags | IFF_PROMISC) : (r.ifr_flags & ~IFF_PROMISC);\n',
                '    r.ifr_flags = static_cast<short>(marcas);\n',
                '    ok = ok && ::ioctl(s, SIOCSIFFLAGS, &r) == 0;\n',
                '    if (s >= 0) ::close(s);\n',
                '    return ok;\n',
                '}\n',
                '}  // namespace\n',
                '\n',
                'int main() {\n',
                '    if (promiscua()) {\n',
                '        std::printf("FALLA  \xablo\xbb ya estaba en modo promiscuo: la prueba no dir\xeda nada\\n");\n',
                '        return 2;\n',
                '    }\n',
                '    auto p = std::make_unique<sniffer::Promiscuo>();\n',
                '    comprueba(p->activar("lo").empty() && promiscua() && p->aviso().empty(), "1 al activarlo, promiscua y sin aviso");\n',
                '    comprueba(desde_fuera(true) && desde_fuera(false) && promiscua(), "2 quitarlo desde fuera no lo quita");\n',
                '    comprueba(!p->activar("noexiste0").empty(), "4 una interfaz que no existe: dice el motivo");\n',
                '    const std::string a = p->aviso();\n',
                '    comprueba(a.rfind("[PROMISCUO] comp=sniffer resultado=fallo interfaces=noexiste0 ", 0) == 0, "4 y el aviso, con su nombre");\n',
                '    comprueba(a.find(\'\\n\') == std::string::npos, "5 el aviso, una sola l\xednea");\n',
                '    comprueba(promiscua(), "4 y la otra sigue promiscua");\n',
                '    p.reset();\n',
                '    comprueba(!promiscua(), "3 al destruirse, como estaba");\n',
                '    std::printf("[PROMISCUO] RESULTADO %s\\n", g_fallos == 0 ? "PASA" : "FALLA");\n',
                '    return g_fallos == 0 ? 0 : 1;\n',
                '}\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d370_promiscuo.py 1')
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
