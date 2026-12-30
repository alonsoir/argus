// sniffer/include/ddos_niveles.hpp
// [DDOS-NIVELES-D371] Niveles de tráfico que el administrador ha aceptado, por víctima y hora local.
//
// La base por víctima (ddos_contract_v2.hpp) no cambia: decide sola si una víctima está bajo presión. Encima, sin estado:
// si está bajo presión y su tráfico no pasa de margen * nivel aceptado a esa hora (o en la de antes o la de después), la
// víctima queda ACEPTADA: se sigue mirando, pero no se actúa. Nada se acepta solo: los niveles los escribe argus-ddos
// (root) en su fichero, y el sniffer solo lo lee.
//
// Lo que está bajo presión sin aceptar se apunta por hora (cuántas ventanas, media, máximo y en cuántos días) para que el
// administrador vea qué decide. No se apunta nada de una víctima aceptada.
//
// [DDOS-CADUCIDAD-D372] Un nivel caduca a los N días sin usarse, contados desde que se aceptó (columna dia) o desde la última
// vez que cubrió a su víctima, que se guarda con lo apuntado. Caducado, la víctima vuelve a estar bajo presión y se apunta.
#pragma once

#include <sys/stat.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#include <unordered_map>
#include <vector>

namespace sniffer {

struct DdosHoraPresion {
    uint64_t ventanas = 0;
    double suma_pps = 0.0;
    double max_pps = 0.0;
    uint32_t dias = 0;       // días distintos en que ha pasado a esta hora
    int64_t ultimo_dia = 0;  // días desde 1970, hora local
    double media() const { return ventanas > 0 ? suma_pps / static_cast<double>(ventanas) : 0.0; }
};

class DdosNiveles {
public:
    struct Aceptado {
        double pps = 0.0;
        int64_t dia = 0;  // en que se aceptó: días desde 1970, hora local
        int64_t uso = 0;  // último en que cubrió a su víctima; 0, ninguno
        bool dicho = false;
    };
    using Horas = std::array<Aceptado, 24>;
    using Usos = std::array<int64_t, 24>;
    using Presion = std::array<DdosHoraPresion, 24>;
    static constexpr const char* kCabecera = "argus-ddos-niveles v1";
    static constexpr const char* kColumnas = "dst_ip,proto,hora,pps,dia";
    static constexpr const char* kCabeceraPresion = "argus-ddos-presion v1";
    static constexpr const char* kColumnasPresion = "dst_ip,proto,hora,ventanas,suma_pps,max_pps,dias,ultimo_dia";
    static constexpr const char* kColumnasUsos = "dst_ip,proto,hora,dia";
    static constexpr int64_t kDiaMax = 1000000;
    static constexpr double kPpsMax = 1.0e9;

    struct Lectura {
        bool existe = false;
        bool ok = false;
        std::size_t victimas = 0;
        std::string motivo;
    };

    // Todo el fichero o nada: con una fila mal, no se acepta ninguna (la víctima sigue vigilada).
    Lectura cargar(const std::string& ruta) {
        Lectura r;
        std::unordered_map<uint64_t, Horas> nuevo;
        struct stat st {};
        if (::stat(ruta.c_str(), &st) != 0) {
            aceptado_.clear();
            r.motivo = "no existe";
            return r;
        }
        r.existe = true;
        const auto rechaza = [&](std::string m) {
            aceptado_.clear();
            r.motivo = std::move(m);
            return r;
        };
        if (!S_ISREG(st.st_mode)) return rechaza("no es un fichero");
        if (st.st_uid != ::geteuid() || (st.st_mode & (S_IWGRP | S_IWOTH)) != 0) {
            return rechaza("lo puede escribir alguien mas que su propietario");
        }
        std::ifstream f(ruta);
        std::string l;
        unsigned long long filas = 0, leidas = 0;
        int usados = 0;
        if (!f || !std::getline(f, l) || l != kCabecera) return rechaza("cabecera desconocida");
        if (!std::getline(f, l) || std::sscanf(l.c_str(), "filas=%llu%n", &filas, &usados) != 1 ||
            static_cast<std::size_t>(usados) != l.size()) {
            return rechaza("linea de metadatos mal formada");
        }
        if (!std::getline(f, l) || l != kColumnas) return rechaza("columnas desconocidas");
        while (std::getline(f, l)) {
            unsigned long long ip = 0, proto = 0, hora = 0;
            long long dia = 0;
            double pps = 0.0;
            usados = 0;
            if (std::sscanf(l.c_str(), "%llu,%llu,%llu,%lf,%lld%n", &ip, &proto, &hora, &pps, &dia, &usados) != 5 ||
                static_cast<std::size_t>(usados) != l.size() || ip > 0xffffffffULL || proto > 255ULL || hora > 23ULL ||
                !std::isfinite(pps) || pps <= 0.0 || pps > kPpsMax || dia < 1 || dia > kDiaMax) {
                return rechaza("fila " + std::to_string(leidas + 1) + " mal formada");
            }
            nuevo[(ip << 32) | proto][hora] = {pps, dia, 0, false};
            ++leidas;
        }
        if (leidas != filas) return rechaza("filas leidas distintas de la cabecera");
        // El último uso sobrevive a la relectura y al reinicio. El de un nivel retirado se olvida.
        for (auto it = usos_.begin(); it != usos_.end();) {
            const auto a = nuevo.find(it->first);
            if (a == nuevo.end()) {
                it = usos_.erase(it);
                continue;
            }
            for (std::size_t i = 0; i < a->second.size(); ++i) {
                if (a->second[i].pps > 0.0) a->second[i].uso = it->second[i];
                else it->second[i] = 0;
            }
            ++it;
        }
        aceptado_ = std::move(nuevo);
        r.ok = true;
        r.victimas = aceptado_.size();
        return r;
    }

    // true si el fichero ha cambiado desde la última vez (también si aparece o desaparece)
    bool cambiado(const std::string& ruta) {
        struct stat st {};
        Huella h;
        if (::stat(ruta.c_str(), &st) == 0) {
            h = {st.st_ino, st.st_size, static_cast<int64_t>(st.st_mtim.tv_sec), static_cast<int64_t>(st.st_mtim.tv_nsec),
                 static_cast<int64_t>(st.st_ctim.tv_sec), static_cast<int64_t>(st.st_ctim.tv_nsec)};
        }
        if (vista_ && h == huella_) return false;
        vista_ = true;
        huella_ = h;
        return true;
    }

    // ¿Cubre lo aceptado ese tráfico a esa hora? Vale el nivel de esa hora y los de sus dos vecinas (una tarea se adelanta, se
    // alarga o cambia con el horario de verano), si no ha caducado. El que cubre queda usado hoy.
    bool cubre(uint64_t clave, int hora, int64_t dia, double pps, double margen, int64_t caducidad_dias) {
        const auto it = aceptado_.find(clave);
        if (it == aceptado_.end()) return false;
        bool si = false;
        const auto h = static_cast<std::size_t>(hora);
        for (const std::size_t i : {(h + 23) % 24, h, (h + 1) % 24}) {
            Aceptado& a = it->second[i];
            if (pps >= margen * a.pps) continue;
            if (!vigente(a, dia, caducidad_dias)) {
                caducados_ += a.dicho ? 0U : 1U;
                a.dicho = true;
                continue;
            }
            si = true;
            if (a.uso != dia) usos_[clave][i] = a.uso = dia;
        }
        return si;
    }
    // Un día por delante de hoy (reloj corregido, viaje) no alarga nada: el uso se ignora y el nivel no vale.
    static bool vigente(const Aceptado& a, int64_t hoy, int64_t caducidad_dias) {
        const int64_t desde = a.uso > a.dia && a.uso <= hoy + 1 ? a.uso : a.dia;
        return desde <= hoy + 1 && hoy - desde <= caducidad_dias;
    }
    // Niveles caducados que habrían cubierto algo, desde la última vez que se preguntó
    uint64_t caducados() {
        const uint64_t n = caducados_;
        caducados_ = 0;
        return n;
    }

    void apuntar(uint64_t clave, int hora, int64_t dia, double pps, std::size_t tope) {
        auto it = presion_.find(clave);
        if (it == presion_.end()) {
            if (presion_.size() >= tope) {  // llena: se cuenta, y hacer_sitio deja hueco
                ++sin_apuntar_;
                return;
            }
            it = presion_.emplace(clave, Presion{}).first;
        }
        DdosHoraPresion& h = it->second[static_cast<std::size_t>(hora)];
        if (h.ventanas == 0 || h.ultimo_dia != dia) ++h.dias;
        h.ultimo_dia = dia;
        ++h.ventanas;
        h.suma_pps += pps;
        h.max_pps = std::max(h.max_pps, pps);
    }

    // Si ha quedado algo sin apuntar, fuera la décima parte con menos ventanas. Lineal. Devuelve cuántas veces no se apuntó.
    uint64_t hacer_sitio(std::size_t tope) {
        const uint64_t perdidas = sin_apuntar_;
        sin_apuntar_ = 0;
        if (perdidas == 0 || presion_.size() < tope) return perdidas;
        const auto total = [](const Presion& p) {
            uint64_t v = 0;
            for (const auto& h : p) v += h.ventanas;
            return v;
        };
        std::vector<uint64_t> o;
        o.reserve(presion_.size());
        for (const auto& kv : presion_) o.push_back(total(kv.second));
        std::size_t fuera = std::max<std::size_t>(tope / 10, 1);
        const auto corte = o.begin() + static_cast<std::ptrdiff_t>(fuera - 1);
        std::nth_element(o.begin(), corte, o.end());
        const uint64_t limite = *corte;
        for (auto it = presion_.begin(); it != presion_.end() && fuera > 0;) {
            if (total(it->second) <= limite) {
                it = presion_.erase(it);
                --fuera;
            } else {
                ++it;
            }
        }
        return perdidas;
    }

    bool volcar_presion(const std::string& ruta, std::string& err) const {
        std::error_code ec;
        const std::filesystem::path dest(ruta);
        if (dest.has_parent_path()) std::filesystem::create_directories(dest.parent_path(), ec);
        const std::string tmp = ruta + ".tmp";
        std::size_t filas = 0;
        for (const auto& kv : presion_) {
            for (const auto& h : kv.second) filas += h.ventanas > 0 ? 1U : 0U;
        }
        std::size_t usos = 0;
        for (const auto& kv : usos_) {
            for (const auto d : kv.second) usos += d > 0 ? 1U : 0U;
        }
        {
            std::ofstream f(tmp, std::ios::trunc);
            if (!f) {
                err = "no se puede abrir " + tmp;
                return false;
            }
            f.precision(17);
            f << kCabeceraPresion << "\nfilas=" << filas << '\n' << kColumnasPresion << '\n';
            for (const auto& [clave, horas] : presion_) {
                for (std::size_t i = 0; i < horas.size(); ++i) {
                    const auto& h = horas[i];
                    if (h.ventanas == 0) continue;
                    f << (clave >> 32) << ',' << (clave & 0xffffffffULL) << ',' << i << ',' << h.ventanas << ',' << h.suma_pps
                      << ',' << h.max_pps << ',' << h.dias << ',' << h.ultimo_dia << '\n';
                }
            }
            f << "usos=" << usos << '\n' << kColumnasUsos << '\n';
            for (const auto& [clave, dias] : usos_) {
                for (std::size_t i = 0; i < dias.size(); ++i) {
                    if (dias[i] > 0) f << (clave >> 32) << ',' << (clave & 0xffffffffULL) << ',' << i << ',' << dias[i] << '\n';
                }
            }
            f.flush();
            if (!f) {
                err = "error de escritura en " + tmp;
                return false;
            }
        }
        std::filesystem::permissions(tmp, std::filesystem::perms::owner_read | std::filesystem::perms::owner_write,
                                     std::filesystem::perm_options::replace, ec);
        std::filesystem::rename(tmp, dest, ec);
        if (ec) {
            err = "no se puede renombrar " + tmp + ": " + ec.message();
            return false;
        }
        return true;
    }

    Lectura restaurar_presion(const std::string& ruta) {
        Lectura r;
        std::ifstream f(ruta);
        if (!f) {
            r.motivo = "no existe";
            return r;
        }
        r.existe = true;
        std::string l;
        unsigned long long filas = 0, leidas = 0;
        std::unordered_map<uint64_t, Presion> nuevo;
        if (!std::getline(f, l) || l != kCabeceraPresion || !std::getline(f, l) ||
            std::sscanf(l.c_str(), "filas=%llu", &filas) != 1 || !std::getline(f, l) || l != kColumnasPresion) {
            r.motivo = "cabecera desconocida";
            return r;
        }
        while (leidas < filas && std::getline(f, l)) {
            unsigned long long ip = 0, proto = 0, hora = 0, ventanas = 0, dias = 0;
            long long ultimo = 0;
            double suma = 0.0, maximo = 0.0;
            int usados = 0;
            if (std::sscanf(l.c_str(), "%llu,%llu,%llu,%llu,%lf,%lf,%llu,%lld%n", &ip, &proto, &hora, &ventanas, &suma, &maximo,
                            &dias, &ultimo, &usados) != 8 ||
                static_cast<std::size_t>(usados) != l.size() || ip > 0xffffffffULL || proto > 255ULL || hora > 23ULL ||
                ventanas == 0 || ventanas > (1ULL << 40) || dias == 0 || dias > ventanas || dias > 1000000ULL ||
                !std::isfinite(suma) || suma < 0.0 || !std::isfinite(maximo) || maximo < 0.0) {
                r.motivo = "fila " + std::to_string(leidas + 1) + " mal formada";
                return r;
            }
            nuevo[(ip << 32) | proto][hora] = {ventanas, suma, maximo, static_cast<uint32_t>(dias), ultimo};
            ++leidas;
        }
        if (leidas != filas) {
            r.motivo = "filas leidas distintas de la cabecera";
            return r;
        }
        unsigned long long usos = 0, usos_leidos = 0;
        std::unordered_map<uint64_t, Usos> nuevos_usos;
        if (!std::getline(f, l) || std::sscanf(l.c_str(), "usos=%llu", &usos) != 1 || !std::getline(f, l) || l != kColumnasUsos) {
            r.motivo = "faltan los usos";
            return r;
        }
        while (std::getline(f, l)) {
            unsigned long long ip = 0, proto = 0, hora = 0;
            long long dia = 0;
            int usados = 0;
            if (std::sscanf(l.c_str(), "%llu,%llu,%llu,%lld%n", &ip, &proto, &hora, &dia, &usados) != 4 ||
                static_cast<std::size_t>(usados) != l.size() || ip > 0xffffffffULL || proto > 255ULL || hora > 23ULL || dia < 1 ||
                dia > kDiaMax) {
                r.motivo = "uso " + std::to_string(usos_leidos + 1) + " mal formado";
                return r;
            }
            nuevos_usos[(ip << 32) | proto][hora] = dia;
            ++usos_leidos;
        }
        if (usos_leidos != usos) {
            r.motivo = "usos leidos distintos de los anunciados";
            return r;
        }
        presion_ = std::move(nuevo);
        usos_ = std::move(nuevos_usos);
        r.ok = true;
        r.victimas = presion_.size();
        return r;
    }

    const std::unordered_map<uint64_t, Presion>& presion() const { return presion_; }
    std::size_t aceptadas() const { return aceptado_.size(); }

private:
    struct Huella {
        uint64_t ino = 0;
        int64_t tam = -1, ms = 0, mn = 0, cs = 0, cn = 0;
        bool operator==(const Huella&) const = default;
    };
    std::unordered_map<uint64_t, Horas> aceptado_;
    std::unordered_map<uint64_t, Presion> presion_;
    std::unordered_map<uint64_t, Usos> usos_;  // solo de lo aceptado
    uint64_t sin_apuntar_ = 0;
    uint64_t caducados_ = 0;
    Huella huella_{};
    bool vista_ = false;
};

}  // namespace sniffer
