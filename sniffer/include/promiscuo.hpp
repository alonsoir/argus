#pragma once
// sniffer/include/promiscuo.hpp — [PROMISCUO-D370] el sniffer pone él mismo sus interfaces en modo promiscuo mientras vive. Sin
// él, la tarjeta descarta tramas antes de que lleguen al programa eBPF, y nadie lo ve. Se pide con un socket de paquetes
// (PACKET_MR_PROMISC): el kernel lleva la cuenta, así que un «ip link set … promisc off» no lo quita, y al morir el proceso, como
// sea que muera, se deshace solo. El socket lleva protocolo 0: no recibe ningún paquete.
#include <linux/if_packet.h>
#include <net/if.h>
#include <sys/socket.h>
#include <unistd.h>

#include <cerrno>
#include <cstring>
#include <string>

namespace sniffer {

class Promiscuo {
public:
    Promiscuo() = default;
    ~Promiscuo() {
        if (fd_ >= 0) ::close(fd_);
    }
    Promiscuo(const Promiscuo&) = delete;
    Promiscuo& operator=(const Promiscuo&) = delete;

    // Vacío si la interfaz queda en modo promiscuo; si no, el motivo. No impide arrancar: se avisa.
    std::string activar(const std::string& interfaz) {
        const unsigned indice = ::if_nametoindex(interfaz.c_str());
        if (indice == 0) return anota(interfaz, errno);
        if (fd_ < 0) fd_ = ::socket(AF_PACKET, SOCK_RAW | SOCK_CLOEXEC, 0);
        if (fd_ < 0) return anota(interfaz, errno);
        packet_mreq pide{};
        pide.mr_ifindex = static_cast<int>(indice);
        pide.mr_type = PACKET_MR_PROMISC;
        if (::setsockopt(fd_, SOL_PACKET, PACKET_ADD_MEMBERSHIP, &pide, sizeof(pide)) != 0) return anota(interfaz, errno);
        return {};
    }

    // La línea del log mientras alguna interfaz siga sin él (al arrancar y cada config_avisos.repetir_segundos), o vacía
    std::string aviso() const {
        if (fallos_.empty()) return {};
        return "[PROMISCUO] comp=sniffer resultado=fallo interfaces=" + fallos_ +
               " msg=\"sin modo promiscuo: la tarjeta puede descartar tramas antes de que el sniffer las vea\"";
    }

private:
    std::string anota(const std::string& interfaz, int error) {
        if (!fallos_.empty()) fallos_ += ',';
        fallos_ += interfaz;
        return std::strerror(error);
    }

    int fd_ = -1;
    std::string fallos_;
};

}  // namespace sniffer
