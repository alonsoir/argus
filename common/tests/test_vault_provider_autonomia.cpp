// common/tests/test_vault_provider_autonomia.cpp — [VAULT-VIGIA-D358] VaultProvider cuando Vault cae y vuelve.
// Transporte y caché falsos: sin red ni disco. Medido DAY358 con el código anterior: con la caché válida, refresh() con
// Vault caído devolvía true y el modo seguía en NORMAL.
#ifdef NDEBUG
#error "test con assert: compilar con -UNDEBUG (regla DAY144)"
#endif
#include "vault_provider.h"
#include <cassert>
#include <iostream>
#include <stdexcept>

using namespace ml_defender;
namespace {
struct Mundo {
    std::optional<std::string> semilla = std::string(64, 'a');  // lo que da Vault; nullopt = no responde
    std::optional<CryptoMaterial> cache;
    bool cache_valida = true;
};
struct Transporte : IVaultTransport {
    Mundo& m;
    explicit Transporte(Mundo& x) : m(x) {}
    std::optional<std::string> fetch_seed(const VaultClientConfig&) override { return m.semilla; }
};
struct Cache : ICacheManager {
    Mundo& m;
    explicit Cache(Mundo& x) : m(x) {}
    bool write(const CryptoMaterial& c) override { m.cache = c; return true; }
    std::optional<CryptoMaterial> read() override { return m.cache; }
    std::string path() const override { return "(memoria)"; }
    bool is_valid() const override { return m.cache_valida && m.cache.has_value(); }
};
std::unique_ptr<VaultProvider> hacer(Mundo& m) {
    CryptoProviderConfig c;
    c.component_name = c.vault_config.component_name = "etcd-server";
    return std::make_unique<VaultProvider>(
        c, std::make_unique<VaultClient>(c.vault_config, std::make_unique<Transporte>(m), std::make_unique<Cache>(m)));
}
void pasa(const char* t) { std::cout << "✅ PASS: " << t << "\n"; }
}  // namespace

int main() {
    {   // cae con la caché válida, y vuelve
        Mundo m;
        auto p = hacer(m);
        assert(p->source_is_remote());
        const auto huella = p->get_material().fingerprint;
        assert(p->is_healthy() && p->get_operational_mode() == OperationalMode::NORMAL);
        m.semilla.reset();
        assert(!p->refresh());
        assert(!p->is_healthy() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);
        assert(p->get_material().fingerprint == huella);
        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);
        m.semilla = std::string(64, 'a');
        assert(p->refresh());
        assert(p->is_healthy() && p->get_operational_mode() == OperationalMode::NORMAL);
        assert(p->get_material().fingerprint == huella);
        pasa("cae con cache valida -> AUTONOMOUS, misma identidad, y vuelve a NORMAL");
    }
    {   // cae con la caché caducada: sigue con lo que tiene en memoria
        Mundo m;
        auto p = hacer(m);
        const auto huella = p->get_material().fingerprint;
        m.semilla.reset(); m.cache_valida = false;
        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);
        assert(p->get_material().fingerprint == huella);
        pasa("cae con cache caducada -> AUTONOMOUS, misma identidad");
    }
    {   // arranca sin Vault y con caché
        Mundo m;
        const auto huella = hacer(m)->get_material().fingerprint;
        m.semilla.reset();
        auto p = hacer(m);
        const auto mat = p->get_material();
        assert(mat.from_cache && mat.fingerprint == huella);
        assert(!p->is_healthy() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);
        pasa("arranca de la cache -> AUTONOMOUS");
    }
    {   // arranca sin Vault y sin caché: no hay identidad
        Mundo m;
        m.semilla.reset();
        bool lanza = false;
        try { (void)hacer(m)->get_material(); } catch (const std::runtime_error&) { lanza = true; }
        assert(lanza);
        pasa("sin Vault ni cache no arranca");
    }
    {   // una semilla que no se puede derivar: DEGRADED, y no se recupera sola
        Mundo m;
        auto p = hacer(m);
        (void)p->get_material();
        m.semilla = "esto no es una semilla";
        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::DEGRADED);
        m.semilla = std::string(64, 'a');
        (void)p->refresh();
        assert(p->get_operational_mode() == OperationalMode::DEGRADED);
        pasa("derivacion fallida -> DEGRADED terminal");
    }
    return 0;
}
