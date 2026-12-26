#!/usr/bin/env python3
"""d368_tests_dormidos.py — rama fix/d368-tests-dormidos [PLUGIN-LOADER-TESTS-D368] (DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001)

Uso (Mac, raíz del repo, desde main):  python3 scripts/etcd_ha/d368_tests_dormidos.py 1|2|3
  1  el test de plugin-loader se compila, se ejecuta y usa el plugin que el lab instala y firma
  2  fuera cuatro ficheros de test que nadie compila: tres vacíos y un duplicado
  3  los demás ctest del Makefile fallan si no encuentran tests
Cada pieza es un commit y parte de la anterior. Si un sha256 o un ancla no cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

PIEZAS = {1: {'borra': [],
     'cambia': [('Makefile',
                 'b06b1219a8593cafc0e8c8088021ac16f6b45e4e88a5f8fd59965c343b7c6103',
                 '5b45a9d472d0283c005814fe0dff328b16892d863f6e0f99976769d17cdef31c',
                 [(1,
                   "\t@vagrant ssh -c 'cd /vagrant/plugin-loader && \\\n"
                   '\t\trm -rf build && \\\n'
                   '\t\tmkdir -p build && \\\n'
                   '\t\tcd build && \\\n'
                   '\t\tcmake -DCMAKE_BUILD_TYPE=Release .. && \\\n',
                   "\t@vagrant ssh -c 'cd /vagrant/plugin-loader && \\\n"
                   '\t\trm -rf build && \\\n'
                   '\t\tmkdir -p build && \\\n'
                   '\t\tcd build && \\\n'
                   '\t\tcmake -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=ON .. && \\\n'),
                  (1,
                   'cd /vagrant/plugin-loader/build && ctest --output-on-failure',
                   'cd /vagrant/plugin-loader/build && ctest --no-tests=error --output-on-failure')]),
                ('plugin-loader/CMakeLists.txt',
                 '0e65e24d2c36d9d8f1f23033c57381641327d67560961f740557322699e77d03',
                 '5d6b1177884570cc9b25b1267305c5ef230cdb05d4a77f2d5656d1a9b65d8ce3',
                 [(1,
                   'option(BUILD_TESTS "Build tests" OFF)  # tests/ se añade en DAY 94\n',
                   'option(BUILD_TESTS "Build tests" OFF)  # [PLUGIN-LOADER-TESTS-D368] lo pone en ON el Makefile raíz '
                   '(plugin-loader-build)\n')])],
     'reescribe': [('plugin-loader/tests/CMakeLists.txt',
                    '37a9ac024aa13d05b4168cd15ec8f501fb9c4a39cfcac200178c42bf99c95ece',
                    'c2bf3c6dd877ba885ce94b4bdfd4fa69b17df1bff250eb4b62c10bbd799e886d',
                    '# ============================================================================\n'
                    '# plugin-loader/tests/CMakeLists.txt — TEST-PLUGIN-INVOKE-1 (DAY 102)\n'
                    '# [PLUGIN-LOADER-TESTS-D368] Lo activa plugin-loader-build (-DBUILD_TESTS=ON). Enlaza la biblioteca que se '
                    'está compilando, no\n'
                    '# la de /usr/local: en una VM nueva aún no está instalada y el test se omitía con un WARNING.\n'
                    '# ============================================================================\n'
                    'add_executable(test_invoke_all test_invoke_all.cpp)\n'
                    'target_link_libraries(test_invoke_all PRIVATE plugin_loader)\n'
                    'target_compile_options(test_invoke_all PRIVATE -Wall -Wextra -Wpedantic -UNDEBUG)  # assert() vivo en '
                    'Release (regla DAY144)\n'
                    'add_test(NAME TEST-PLUGIN-INVOKE-1 COMMAND test_invoke_all)\n'
                    'set_tests_properties(TEST-PLUGIN-INVOKE-1 PROPERTIES TIMEOUT 30)\n'),
                   ('plugin-loader/tests/test_invoke_all.cpp',
                    'b945ac969ae0cc0277e2d96b822724de8ef86fc19762e7cca3bb707f6161abab',
                    'f99fa81554a12dc36000b2a402840c08c6b9fb684e86d071e826e6965d2d0f0e',
                    '// ============================================================================\n'
                    '// TEST-PLUGIN-INVOKE-1 — invoke_all(PacketContext&): carga con firma, invocación por paquete y contadores\n'
                    '// DAY 102 — ADR-012 PHASE 1b\n'
                    '// [PLUGIN-LOADER-TESTS-D368] Con libplugin_test_message.so, que el lab instala y firma (antes '
                    'libplugin_hello.so, solo de\n'
                    '// desarrollo: no está en el lab). Sin MLD_ALLOW_DEV_MODE: si la firma no vale, load_plugins() termina el '
                    'proceso y el test cae.\n'
                    '// Los excesos de tiempo se muestran y no se exigen: dependen de la carga de la máquina.\n'
                    '// ============================================================================\n'
                    '#include <cassert>\n'
                    '#include <cstdint>\n'
                    '#include <cstdio>\n'
                    '#include <cstdlib>\n'
                    '#include <string>\n'
                    '#include <unistd.h>\n'
                    '\n'
                    '#include "plugin_loader/plugin_loader.hpp"\n'
                    '#include "plugin_loader/plugin_api.h"\n'
                    '\n'
                    '#ifdef NDEBUG\n'
                    '#error "este test usa assert(): compilar con -UNDEBUG (regla DAY144)"\n'
                    '#endif\n'
                    '\n'
                    'static const char TEST_CONFIG_JSON[] = R"json({\n'
                    '  "plugins": {\n'
                    '    "enabled": [\n'
                    '      { "name": "test-message", "path": "/usr/lib/ml-defender/plugins/libplugin_test_message.so", "active": '
                    'true }\n'
                    '    ]\n'
                    '  }\n'
                    '}\n'
                    ')json";\n'
                    '\n'
                    'int main() {\n'
                    '    const bool sin_modo_dev = unsetenv("MLD_ALLOW_DEV_MODE") == 0;\n'
                    '    assert(sin_modo_dev);\n'
                    '\n'
                    '    char ruta[] = "/tmp/test_plugin_invoke_XXXXXX";\n'
                    '    const int fd = mkstemp(ruta);\n'
                    '    assert(fd >= 0 && "no se pudo crear la config temporal");\n'
                    '    const ssize_t escrito = write(fd, TEST_CONFIG_JSON, sizeof(TEST_CONFIG_JSON) - 1);\n'
                    '    close(fd);\n'
                    '    assert(escrito == static_cast<ssize_t>(sizeof(TEST_CONFIG_JSON) - 1));\n'
                    '\n'
                    '    ml_defender::PluginLoader loader(ruta);\n'
                    '    loader.load_plugins();\n'
                    '    unlink(ruta);\n'
                    '    printf("[TEST-PLUGIN-INVOKE-1] plugins cargados: %zu\\n", loader.loaded_count());\n'
                    '    assert(loader.loaded_count() == 1 && "se esperaba el plugin test-message");\n'
                    '\n'
                    '    PacketContext ctx{};\n'
                    '    static const uint8_t bytes[] = {0x45, 0x00, 0x00, 0x28};\n'
                    '    ctx.raw_bytes = bytes;\n'
                    '    ctx.length    = sizeof(bytes);\n'
                    '    ctx.src_ip    = 0xC0A80001;\n'
                    '    ctx.dst_ip    = 0xC0A80002;\n'
                    '    ctx.src_port  = 12345;\n'
                    '    ctx.dst_port  = 80;\n'
                    '    ctx.protocol  = 6;\n'
                    '\n'
                    '    assert(loader.stats().size() == 1);\n'
                    '    assert(loader.stats()[0].invocations == 0 && "cargar no es invocar");\n'
                    '    constexpr uint64_t VECES = 3;\n'
                    '    for (uint64_t i = 0; i < VECES; ++i) loader.invoke_all(ctx);\n'
                    '\n'
                    '    const auto& s = loader.stats()[0];\n'
                    '    printf("[TEST-PLUGIN-INVOKE-1] plugin=%s invocaciones=%llu errores=%llu excesos_de_tiempo=%llu\\n", '
                    's.name.c_str(),\n'
                    '           static_cast<unsigned long long>(s.invocations), static_cast<unsigned long long>(s.errors),\n'
                    '           static_cast<unsigned long long>(s.budget_overruns));\n'
                    '    assert(s.name == "test-message");\n'
                    '    assert(s.invocations == VECES && "una invocación por paquete");\n'
                    '    assert(s.errors == 0);\n'
                    '\n'
                    '    loader.shutdown();\n'
                    '    assert(loader.loaded_count() == 0 && "shutdown() descarga los plugins");\n'
                    '    printf("[TEST-PLUGIN-INVOKE-1] PASS\\n");\n'
                    '    return 0;\n'
                    '}\n')]},
 2: {'borra': [('firewall-acl-agent/tests/unit/test_acl_manager.cpp',
                'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
               ('firewall-acl-agent/tests/unit/test_iptables_wrapper.cpp',
                'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
               ('firewall-acl-agent/tests/unit/test_rule_generator.cpp',
                'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'),
               ('sniffer/tests/test_payload_analyzer_no_gtest.cpp',
                'a509859a4ff52c5ffe6b35cc6888299571ba68d5d21260c689426f9e0961e7d4')],
     'cambia': [],
     'reescribe': []},
 3: {'borra': [],
     'cambia': [('Makefile',
                 '5b45a9d472d0283c005814fe0dff328b16892d863f6e0f99976769d17cdef31c',
                 '40043320f715e23f21e30d28252e003fa55bd136db9a226bfe78c8390ff41c77',
                 [(1,
                   '\t@vagrant ssh -c "cd /vagrant/crypto-transport/build && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd /vagrant/crypto-transport/build && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd /vagrant/etcd-client/build && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd /vagrant/etcd-client/build && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(ARGUS_ISOLATE_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(ARGUS_ISOLATE_BUILD_DIR) && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_kernel_agg && ctest -R test_ddos_kernel_agg --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_kernel_agg && ctest --no-tests=error -R test_ddos_kernel_agg --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_kernel_reader && ctest -R test_ddos_kernel_reader --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_kernel_reader && ctest --no-tests=error -R test_ddos_kernel_reader --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_victim_board && ctest -R test_ddos_victim_board --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && cmake . > /dev/null && cmake --build . --target '
                   'test_ddos_victim_board && ctest --no-tests=error -R test_ddos_victim_board --output-on-failure"\n'),
                  (2,
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"\n'),
                  (2,
                   '\t@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(ETCD_SERVER_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(ETCD_SERVER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh -c "cd $(FIREWALL_BUILD_DIR) && ctest -LE \'e2e|root|perf\' --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd $(FIREWALL_BUILD_DIR) && ctest --no-tests=error -LE \'e2e|root|perf\' '
                   '--output-on-failure"\n'),
                  (1,
                   "\t@vagrant ssh -c 'cd /vagrant/libs/seed-client/build && ctest --output-on-failure'\n",
                   "\t@vagrant ssh -c 'cd /vagrant/libs/seed-client/build && ctest --no-tests=error --output-on-failure'\n"),
                  (1, '\t\tctest --output-on-failure"\n', '\t\tctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   "\t@vagrant ssh -c 'cd /vagrant/libs/correlation-v1/build && ctest --output-on-failure'\n",
                   "\t@vagrant ssh -c 'cd /vagrant/libs/correlation-v1/build && ctest --no-tests=error --output-on-failure'\n"),
                  (1,
                   '\t\tctest -LE "e2e|root|perf" --output-on-failure\'\n',
                   '\t\tctest --no-tests=error -LE "e2e|root|perf" --output-on-failure\'\n'),
                  (1,
                   '\t@vagrant ssh suricata -c "cd $(SURICATA_ADAPTER_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh suricata -c "cd $(SURICATA_ADAPTER_BUILD_DIR) && ctest --no-tests=error '
                   '--output-on-failure"\n'),
                  (1,
                   '\t@vagrant ssh zeek -c "cd $(ZEEK_ADAPTER_BUILD_DIR) && ctest --output-on-failure"\n',
                   '\t@vagrant ssh zeek -c "cd $(ZEEK_ADAPTER_BUILD_DIR) && ctest --no-tests=error --output-on-failure"\n'),
                  (1,
                   "\t@vagrant ssh -c 'cd /vagrant/libs/host-domain-v1/build && ctest --output-on-failure'\n",
                   "\t@vagrant ssh -c 'cd /vagrant/libs/host-domain-v1/build && ctest --no-tests=error --output-on-failure'\n"),
                  (1,
                   "\tvagrant ssh wazuh -c 'cd /vagrant/wazuh-adapter/build-wazuh && ctest --output-on-failure'\n",
                   "\tvagrant ssh wazuh -c 'cd /vagrant/wazuh-adapter/build-wazuh && ctest --no-tests=error "
                   "--output-on-failure'\n"),
                  (1,
                   '\t@vagrant ssh -c "cd /vagrant/host-engine/build && ctest --output-on-failure"\n',
                   '\t@vagrant ssh -c "cd /vagrant/host-engine/build && ctest --no-tests=error --output-on-failure"\n')])],
     'reescribe': []}}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def leer(ruta, partida, llegada=None):
    if not os.path.isfile(ruta):
        fin("no está " + ruta)
    with open(ruta, "rb") as f:
        datos = f.read()
    if sha(datos) != partida:
        fin("%s: sha256 %s, esperaba %s%s" % (ruta, sha(datos), partida, " (ya está aplicado)" if sha(datos) == llegada else ""))
    return datos


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2", "3"):
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    pieza = PIEZAS[int(sys.argv[1])]
    listos = []
    for ruta, partida, llegada, pares in pieza["cambia"]:
        texto = leer(ruta, partida, llegada).decode("utf-8")
        for veces, viejo, nuevo in pares:
            if texto.count(viejo) != veces:
                fin("%s: ancla %d veces, esperaba %d: %r" % (ruta, texto.count(viejo), veces, viejo[:70]))
            texto = texto.replace(viejo, nuevo)
        listos.append((ruta, texto.encode("utf-8"), llegada))
    for ruta, partida, llegada, contenido in pieza["reescribe"]:
        leer(ruta, partida, llegada)
        listos.append((ruta, contenido.encode("utf-8"), llegada))
    for ruta, datos, llegada in listos:
        if sha(datos) != llegada:
            fin(ruta + ": el resultado no da el sha256 de llegada")
    for ruta, partida in pieza["borra"]:
        leer(ruta, partida)
    for ruta, datos, _ in listos:
        tmp = ruta + ".d368tmp"
        with open(tmp, "wb") as f:
            f.write(datos)
        os.chmod(tmp, stat.S_IMODE(os.stat(ruta).st_mode))
        os.replace(tmp, ruta)
    for ruta, _ in pieza["borra"]:
        os.remove(ruta)
        print("borrado  " + ruta)
    for ruta, _, _ in listos:
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] pieza %s aplicada" % sys.argv[1])


main()
