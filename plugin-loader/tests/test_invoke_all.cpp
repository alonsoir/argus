// ============================================================================
// TEST-PLUGIN-INVOKE-1 — invoke_all(PacketContext&): carga con firma, invocación por paquete y contadores
// DAY 102 — ADR-012 PHASE 1b
// [PLUGIN-LOADER-TESTS-D368] Con libplugin_test_message.so, que el lab instala y firma (antes libplugin_hello.so, solo de
// desarrollo: no está en el lab). Sin MLD_ALLOW_DEV_MODE: si la firma no vale, load_plugins() termina el proceso y el test cae.
// Los excesos de tiempo se muestran y no se exigen: dependen de la carga de la máquina.
// ============================================================================
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <unistd.h>

#include "plugin_loader/plugin_loader.hpp"
#include "plugin_loader/plugin_api.h"

#ifdef NDEBUG
#error "este test usa assert(): compilar con -UNDEBUG (regla DAY144)"
#endif

static const char TEST_CONFIG_JSON[] = R"json({
  "plugins": {
    "enabled": [
      { "name": "test-message", "path": "/usr/lib/ml-defender/plugins/libplugin_test_message.so", "active": true }
    ]
  }
}
)json";

int main() {
    const bool sin_modo_dev = unsetenv("MLD_ALLOW_DEV_MODE") == 0;
    assert(sin_modo_dev);

    char ruta[] = "/tmp/test_plugin_invoke_XXXXXX";
    const int fd = mkstemp(ruta);
    assert(fd >= 0 && "no se pudo crear la config temporal");
    const ssize_t escrito = write(fd, TEST_CONFIG_JSON, sizeof(TEST_CONFIG_JSON) - 1);
    close(fd);
    assert(escrito == static_cast<ssize_t>(sizeof(TEST_CONFIG_JSON) - 1));

    ml_defender::PluginLoader loader(ruta);
    loader.load_plugins();
    unlink(ruta);
    printf("[TEST-PLUGIN-INVOKE-1] plugins cargados: %zu\n", loader.loaded_count());
    assert(loader.loaded_count() == 1 && "se esperaba el plugin test-message");

    PacketContext ctx{};
    static const uint8_t bytes[] = {0x45, 0x00, 0x00, 0x28};
    ctx.raw_bytes = bytes;
    ctx.length    = sizeof(bytes);
    ctx.src_ip    = 0xC0A80001;
    ctx.dst_ip    = 0xC0A80002;
    ctx.src_port  = 12345;
    ctx.dst_port  = 80;
    ctx.protocol  = 6;

    assert(loader.stats().size() == 1);
    assert(loader.stats()[0].invocations == 0 && "cargar no es invocar");
    constexpr uint64_t VECES = 3;
    for (uint64_t i = 0; i < VECES; ++i) loader.invoke_all(ctx);

    const auto& s = loader.stats()[0];
    printf("[TEST-PLUGIN-INVOKE-1] plugin=%s invocaciones=%llu errores=%llu excesos_de_tiempo=%llu\n", s.name.c_str(),
           static_cast<unsigned long long>(s.invocations), static_cast<unsigned long long>(s.errors),
           static_cast<unsigned long long>(s.budget_overruns));
    assert(s.name == "test-message");
    assert(s.invocations == VECES && "una invocación por paquete");
    assert(s.errors == 0);

    loader.shutdown();
    assert(loader.loaded_count() == 0 && "shutdown() descarga los plugins");
    printf("[TEST-PLUGIN-INVOKE-1] PASS\n");
    return 0;
}
