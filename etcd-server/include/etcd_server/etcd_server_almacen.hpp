#pragma once
// etcd-server/include/etcd_server/etcd_server_almacen.hpp — [ETCD-ALMACEN-D313]
// Almacén del registro de componentes (DEBT-ETCD-HA-TLS-RAFT-001, paso 4b.3).
//   - Bloque "almacen" de etcd-server.json: modo (etcd | memoria), endpoints, ca_file, cert_file, key_file, prefijo,
//     timeout_ms, aviso_intervalo_s. El JSON es la ley: ausente o mal formado -> defecto validado + [CONFIG-DEFAULT].
//   - [ETCD-ALMACEN-FATAL-D315] Excepción (decisión de Alonso DAY315, como vault_addrs en DAY314): en modo etcd,
//     endpoints, prefijo, ca_file, cert_file y key_file NO tienen defecto. Ausentes o mal formados (endpoints
//     repetidos incluidos) son [ETCD-ALMACEN-FATAL] y el etcd-server no arranca (--check-config lo cuenta). Los
//     rellena Ansible por despliegue (DEBT-ANSIBLE-DEPLOY-CONFIGS-001): un prefijo con errata nunca cae en /argus/ en
//     silencio, donde dos despliegues del mismo clúster se pisarían. En modo memoria no se usan: solo se avisa.
//     Un modo ausente o mal escrito va a "etcd". "memoria" solo queda para el smoke enterprise de
//     emecas++ (etcd-server.smoke-enterprise.json; DEBT-VAULT-ENTERPRISE-SMOKE-VM-001) y se borra entonces.
//   - IRegistryStore: clave -> valor (texto) bajo un prefijo. Tres resultados: Ok, NoEncontrado, NoDisponible.
//     NoDisponible = el almacén no responde (etcd caído o inalcanzable): quien llama decide (503 en escrituras, caché
//     en lecturas; decisión de Alonso DAY313).
//   - MemoriaRegistryStore: para el modo de transición y para los tests. EtcdRegistryStore (gRPC, TLS) va aparte
//     (etcd_registry_store.hpp) para que esta cabecera no dependa de etcd-cpp-apiv3.
#include "etcd_server/etcd_server_config.hpp"  // los ayudantes de lectura [CONFIG-REGISTRO-D359]
#include <nlohmann/json.hpp>
#include <algorithm>
#include <iostream>
#include <map>
#include <mutex>
#include <optional>
#include <string>
#include <vector>

namespace argus::etcdcfg {

// Defectos validados: iguales a etcd-server.json (el del smoke enterprise lleva modo "memoria").
// [ETCD-ALMACEN-FATAL-D315] endpoints, ca_file, cert_file, key_file y prefijo NO se sustituyen por su defecto en modo
// etcd: ausentes o mal formados son fatales. Su valor de abajo es el del JSON del lab y solo sirve de ejemplo.
struct AlmacenConfig {
    std::string modo = "etcd";                                   // almacen.modo: "etcd" | "memoria"
    std::vector<std::string> endpoints{"https://127.0.0.1:2381"}; // almacen.endpoints: 1-7 "https://IPv4:puerto"
    std::string ca_file = "/etc/argus-pki/ca.crt";               // almacen.ca_file: ruta absoluta
    std::string cert_file = "/etc/argus-pki/etcd-server.crt";    // almacen.cert_file: ruta absoluta (CN = usuario RBAC)
    std::string key_file = "/etc/argus-pki/etcd-server.key";     // almacen.key_file: ruta absoluta
    std::string prefijo = "/argus/";                             // almacen.prefijo: empieza y acaba en /, [a-z0-9/-]
    int timeout_ms = 2000;                                       // almacen.timeout_ms: [100, 30000]
    int aviso_intervalo_s = 60;                                  // almacen.aviso_intervalo_s: [10, 3600]
    // almacen.reconexion_max_ms: [100, 60000]. Tras un fallo, intervalo mínimo entre canales gRPC nuevos. Medido
    // DAY313: un canal que ha fallado tarda ~30 s en volver a usar etcd aunque etcd ya esté de vuelta (los argumentos de
    // backoff de gRPC no lo cambian); un canal nuevo conecta en 0,37 s.
    int reconexion_max_ms = 1000;
};

struct ResultadoAlmacen {
    AlmacenConfig cfg;
    int defectos = 0;
    std::vector<std::string> fatales;  // [ETCD-ALMACEN-FATAL-D315] en modo etcd: campos sin defecto ausentes o mal formados
};

namespace detalle_almacen {
inline bool ruta_ok(const std::string& s) {
    if (s.empty() || s.size() > 4096 || s[0] != '/') return false;
    for (unsigned char ch : s) {
        if (ch < 0x20 || ch == 0x7f) return false;
    }
    return true;
}
// "https://" + IPv4 con puntos + ":" + puerto [1, 65535]
inline bool endpoint_ok(const std::string& s) {
    const std::string pre = "https://";
    if (s.rfind(pre, 0) != 0) return false;
    const std::string resto = s.substr(pre.size());
    const size_t dos = resto.rfind(':');
    if (dos == std::string::npos) return false;
    const std::string ip = resto.substr(0, dos), puerto = resto.substr(dos + 1);
    if (puerto.empty() || puerto.size() > 5) return false;
    for (char c : puerto) {
        if (c < '0' || c > '9') return false;
    }
    const long p = std::stol(puerto);
    if (p < 1 || p > 65535) return false;
    int partes = 0;
    size_t i = 0;
    while (i <= ip.size()) {
        const size_t j = ip.find('.', i);
        const std::string oct = ip.substr(i, (j == std::string::npos ? ip.size() : j) - i);
        if (oct.empty() || oct.size() > 3) return false;
        for (char c : oct) {
            if (c < '0' || c > '9') return false;
        }
        if (std::stoi(oct) > 255) return false;
        ++partes;
        if (j == std::string::npos) break;
        i = j + 1;
    }
    return partes == 4;
}
inline bool prefijo_ok(const std::string& s) {
    if (s.size() < 2 || s.size() > 64 || s.front() != '/' || s.back() != '/') return false;
    for (char c : s) {
        const bool ok = (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-' || c == '/';
        if (!ok) return false;
    }
    return s.find("//") == std::string::npos;
}

// [ETCD-ALMACEN-FATAL-D315] [ETCD-CLAVES-D314] campos del despliegue (direcciones, certificados, prefijo): no tienen defecto.
// Si el modo los usa, ausentes o mal formados son fatales (una línea con su etiqueta, y main no arranca). En modo memoria no
// se usan: cuentan como defecto, con el valor de ejemplo. Los comparten almacen y almacen_claves [CONFIG-REGISTRO-D359].
class CamposDespliegue {
public:
    CamposDespliegue(argus::config_log::Registro& reg, std::ostream& aviso, const nlohmann::json& blk, std::string ctx,
                     bool obligatorios, std::string etiqueta, std::string consecuencia, std::vector<std::string>& fatales)
        : reg_(reg), aviso_(aviso), blk_(blk), ctx_(std::move(ctx)), obligatorios_(obligatorios),
          etiqueta_(std::move(etiqueta)), consecuencia_(std::move(consecuencia)), fatales_(fatales) {}

    // Lista de 1 a 7 "https://IPv4:puerto", sin repetir (7 como mucho: compararlas todas es constante)
    void direcciones(const char* clave, std::vector<std::string>& out) {
        const auto* v = argus::config_nlohmann::campo(blk_, clave);
        std::vector<std::string> lista;
        bool ok = v != nullptr && v->is_array() && !v->empty() && v->size() <= 7;
        for (size_t i = 0; ok && i < v->size(); ++i) {
            const auto& e = (*v)[i];
            ok = e.is_string() && endpoint_ok(e.get<std::string>()) &&
                 std::find(lista.begin(), lista.end(), e.get<std::string>()) == lista.end();
            if (ok) lista.push_back(e.get<std::string>());
        }
        if (ok) {
            out = lista;
            reg_.json(ctx_ + "." + clave, v->dump());
        } else {
            falta(clave, nlohmann::json(out).dump(), "lista de 1 a 7 \"https://IPv4:puerto\", sin repetir", v);
        }
    }

    void texto(const char* clave, std::string& out, bool (*vale)(const std::string&), const std::string& formato) {
        const auto* v = argus::config_nlohmann::campo(blk_, clave);
        if (v != nullptr && v->is_string() && vale(v->get<std::string>())) {
            out = v->get<std::string>();
            reg_.json(ctx_ + "." + clave, out);
        } else {
            falta(clave, out, formato, v);
        }
    }
    void ruta(const char* clave, std::string& out) {
        texto(clave, out, ruta_ok, "ruta absoluta, sin caracteres de control, hasta 4096");
    }

private:
    argus::config_log::Registro& reg_;
    std::ostream& aviso_;
    const nlohmann::json& blk_;
    std::string ctx_;
    bool obligatorios_;
    std::string etiqueta_;
    std::string consecuencia_;
    std::vector<std::string>& fatales_;

    void falta(const std::string& clave, const std::string& ejemplo, const std::string& formato, const nlohmann::json* v) {
        const std::string crudo = v == nullptr ? std::string() : v->dump();
        if (!obligatorios_) {
            reg_.defecto(ctx_ + "." + clave, ejemplo, v == nullptr ? "ausente" : "formato", formato, crudo,
                         "no se usa en modo memoria");
            return;
        }
        std::string m = ctx_;
        m += '.';
        m += clave;
        m += v == nullptr ? " ausente" : " mal formado: ";
        m += argus::config_log::acotado(crudo);
        m += " (";
        m += formato;
        m += ")";
        fatales_.push_back(m);
        aviso_ << etiqueta_ << " " << m << ": " << consecuencia_ << std::endl;
    }
};
}  // namespace detalle_almacen

inline ResultadoAlmacen parse_almacen_config(const nlohmann::json& root, argus::config_log::Registro& reg,
                                             std::ostream& aviso = std::cerr, std::ostream& info = std::cout) {
    ResultadoAlmacen r;
    AlmacenConfig& c = r.cfg;
    const AlmacenConfig d{};
    const auto antes = reg.defectos();
    const auto blk = detalle::cn::bloque(root, "almacen");
    c.modo = detalle::texto(reg, blk, "almacen", "modo", d.modo,
                            [](const std::string& v) { return v == "etcd" || v == "memoria"; }, "etcd|memoria",
                            "una errata nunca rebaja a memoria");
    detalle_almacen::CamposDespliegue campos(reg, aviso, blk, "almacen", c.modo == "etcd", "[ETCD-ALMACEN-FATAL]",
                                             "sin defecto (lo pone el inventario del despliegue); no se arranca", r.fatales);
    campos.direcciones("endpoints", c.endpoints);
    campos.ruta("ca_file", c.ca_file);
    campos.ruta("cert_file", c.cert_file);
    campos.ruta("key_file", c.key_file);
    campos.texto("prefijo", c.prefijo, detalle_almacen::prefijo_ok, "empieza y acaba en /, [a-z0-9-/], hasta 64, sin //");
    c.timeout_ms = detalle::entero(reg, blk, "almacen", "timeout_ms", d.timeout_ms, 100, 30000);
    c.aviso_intervalo_s = detalle::entero(reg, blk, "almacen", "aviso_intervalo_s", d.aviso_intervalo_s, 10, 3600);
    c.reconexion_max_ms = detalle::entero(reg, blk, "almacen", "reconexion_max_ms", d.reconexion_max_ms, 100, 60000);
    r.defectos = static_cast<int>(reg.defectos() - antes);
    info << "[ETCD-ALMACEN] almacen.modo=" << c.modo << " almacen.endpoints=" << nlohmann::json(c.endpoints).dump()
         << " almacen.ca_file=" << c.ca_file << " almacen.cert_file=" << c.cert_file << " almacen.key_file=" << c.key_file
         << " almacen.prefijo=" << c.prefijo << " almacen.timeout_ms=" << c.timeout_ms
         << " almacen.aviso_intervalo_s=" << c.aviso_intervalo_s << " almacen.reconexion_max_ms=" << c.reconexion_max_ms
         << std::endl;
    return r;
}

}  // namespace argus::etcdcfg

namespace argus::almacen {

enum class Estado { Ok, NoEncontrado, NoDisponible };

inline const char* texto(Estado e) {
    switch (e) {
        case Estado::Ok: return "ok";
        case Estado::NoEncontrado: return "no encontrado";
        case Estado::NoDisponible: return "no disponible";
    }
    return "?";
}

// Claves relativas al prefijo ("registro/sniffer"); cada implementación antepone su prefijo.
class IRegistryStore {
public:
    virtual ~IRegistryStore() = default;
    virtual Estado poner(const std::string& clave, const std::string& valor) = 0;
    virtual Estado leer(const std::string& clave, std::string& valor) = 0;
    virtual Estado borrar(const std::string& clave) = 0;  // borrar algo que no existe = Ok (idempotente)
    // Todas las claves que empiezan por subprefijo ("registro/"), con la clave relativa completa.
    virtual Estado listar(const std::string& subprefijo, std::map<std::string, std::string>& out) = 0;
    virtual std::string descripcion() const = 0;
    virtual std::string ultimo_error() const = 0;
};

class MemoriaRegistryStore : public IRegistryStore {
public:
    Estado poner(const std::string& clave, const std::string& valor) override {
        std::lock_guard<std::mutex> lk(m_);
        if (caido_) return Estado::NoDisponible;
        datos_[clave] = valor;
        return Estado::Ok;
    }
    Estado leer(const std::string& clave, std::string& valor) override {
        std::lock_guard<std::mutex> lk(m_);
        if (caido_) return Estado::NoDisponible;
        auto it = datos_.find(clave);
        if (it == datos_.end()) return Estado::NoEncontrado;
        valor = it->second;
        return Estado::Ok;
    }
    Estado borrar(const std::string& clave) override {
        std::lock_guard<std::mutex> lk(m_);
        if (caido_) return Estado::NoDisponible;
        datos_.erase(clave);
        return Estado::Ok;
    }
    Estado listar(const std::string& subprefijo, std::map<std::string, std::string>& out) override {
        std::lock_guard<std::mutex> lk(m_);
        if (caido_) return Estado::NoDisponible;
        out.clear();
        for (auto it = datos_.lower_bound(subprefijo); it != datos_.end() && it->first.rfind(subprefijo, 0) == 0; ++it)
            out.insert(*it);
        return Estado::Ok;
    }
    std::string descripcion() const override { return "memoria (SIN persistencia: transición o tests)"; }
    std::string ultimo_error() const override { return caido_ ? "simulado caído" : ""; }
    // Solo para tests: simular un etcd caído
    void simular_caido(bool c) {
        std::lock_guard<std::mutex> lk(m_);
        caido_ = c;
    }

private:
    std::mutex m_;
    std::map<std::string, std::string> datos_;
    bool caido_ = false;
};

}  // namespace argus::almacen
