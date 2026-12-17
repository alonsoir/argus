#!/usr/bin/env python3
"""d358_vault_vigia.py - [VAULT-VIGIA-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001: que se vea caer a Vault, y el Acto III.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_vault_vigia.py N      (N = 1, 2, 3; un commit por parte)
  1 firewall: AUTONOMOUS avisa y no corta      2 etcd-server: pregunta a Vault cada autonomy.vault_check_seconds
  3 Acto III de emecas++ (vault-fault-inject) y su test
Comprueba el sha256 de partida de cada fichero de la parte, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'firewall-acl-agent/include/firewall/autonomy_reactor.hpp', "antes": 'b415b429ca5a8d11a5a268303e3dd333081e71be216a8b6baacf38d7045d52d3', "despues": 'dee56a4d840f5b9f6cbbb463907845d6de476395a4a9285c350414b8fd3b4b55',
         "trozos": [
             (8, [
                 '// Apply (AUTONOMOUS / DEGRADED):',
             ], [
                 '// [VAULT-VIGIA-D358] AUTONOMOUS (Vault ca\xeddo, claves v\xe1lidas) solo avisa: no corta nada (decisi\xf3n de Alonso DAY358).',
                 '//',
                 '// Apply (DEGRADED):',
             ]),
             (34, [
                 '    AUTONOMOUS,  // Vault KO, cache v\xe1lida \u2014 default-deny nuevas conexiones',
             ], [
                 '    AUTONOMOUS,  // Vault KO, cache v\xe1lida \u2014 solo aviso (DAY358)',
             ]),
         ]},
        {"f": 'firewall-acl-agent/src/core/autonomy_reactor.cpp', "antes": '339f416fb8697c058de0882f57e6a54ed3cc50ade7bcb6ebaa7b393b6c2150b5', "despues": '9ee7a7075a06dd407e14e227ad55760b177f86346bbbbfaf38bd112817ee000d',
         "trozos": [
             (82, [
             ], [
                 '            // [VAULT-VIGIA-D358] decisi\xf3n de Alonso DAY358: que caiga Vault no es un ataque; se avisa y no se corta nada',
                 '            std::cerr << "[autonomy_reactor] AVISO: Vault no responde y se sigue con las claves ya cargadas; "',
                 '                         "no se corta ninguna conexi\xf3n\\n";',
                 '            break;',
             ]),
         ]},
        {"f": 'firewall-acl-agent/tests/test_auto_isolate.cpp', "antes": '4525c819ba3776bc103b913218284fff9d7df897172d235016947acc6b6f74ae', "despues": 'e8421877d79e3938d3f8914586490fae5a0ee1c752e13729b4b7047008cef76a',
         "trozos": [
             (34, [
                 '    // \u2500\u2500 T1: NORMAL \u2192 AUTONOMOUS activa cadena selectiva \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ], [
                 '    // \u2500\u2500 T1: NORMAL \u2192 DEGRADED activa cadena selectiva \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ]),
             (42, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (44, [
                 '        assert(reactor.current_mode() == FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        assert(reactor.current_mode() == FirewallAutonomyMode::DEGRADED);',
             ]),
             (51, [
                 '        std::cout << "T1 PASS: NORMAL\u2192AUTONOMOUS activa cadena selectiva\\n";',
             ], [
                 '        std::cout << "T1 PASS: NORMAL\u2192DEGRADED activa cadena selectiva\\n";',
             ]),
             (53, [
                 '    // \u2500\u2500 T2: AUTONOMOUS \u2192 NORMAL retira cadena (D\u2192F\u2192X) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ], [
                 '    // \u2500\u2500 T2: DEGRADED \u2192 NORMAL retira cadena (D\u2192F\u2192X) \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ]),
             (58, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (69, [
                 '        std::cout << "T2 PASS: AUTONOMOUS\u2192NORMAL retira cadena (D\u2192F\u2192X)\\n";',
             ], [
                 '        std::cout << "T2 PASS: DEGRADED\u2192NORMAL retira cadena (D\u2192F\u2192X)\\n";',
             ]),
             (82, [
                 '    // \u2500\u2500 T4: DEGRADED tambi\xe9n activa cadena selectiva \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ], [
                 '    // \u2500\u2500 T4: [VAULT-VIGIA-D358] AUTONOMOUS (Vault ca\xeddo) avisa y no toca iptables \u2500\u2500\u2500',
             ]),
             (87, [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
                 '        assert(reactor.is_deny_active());',
                 '        assert(has_cmd(ex.cmds, "-I INPUT 1 -j argus-autonomy"));',
                 '        std::cout << "T4 PASS: DEGRADED activa cadena selectiva\\n";',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
                 '        assert(reactor.current_mode() == FirewallAutonomyMode::AUTONOMOUS);',
                 '        assert(!reactor.is_deny_active());',
                 '        assert(ex.cmds.empty());',
                 '        reactor.set_mode(FirewallAutonomyMode::NORMAL);',
                 '        assert(ex.cmds.empty());',
                 '        std::cout << "T4 PASS: AUTONOMOUS no corta nada\\n";',
             ]),
             (97, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (102, [
                 '    // \u2500\u2500 T6: AUTONOMOUS \u2192 DEGRADED no duplica deny \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500',
             ], [
                 '    // \u2500\u2500 T6: [VAULT-VIGIA-D358] AUTONOMOUS \u2192 DEGRADED corta; DEGRADED \u2192 AUTONOMOUS no quita el corte \u2500\u2500',
             ]),
             (108, [
                 '        [[maybe_unused]] const auto cmds_after_autonomous = ex.cmds.size();',
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED); // deny ya activo',
                 '        assert(ex.cmds.size() == cmds_after_autonomous); // sin comandos adicionales',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (112, [
                 '        std::cout << "T6 PASS: AUTONOMOUS\u2192DEGRADED no duplica deny\\n";',
             ], [
                 '        [[maybe_unused]] const auto ordenes = ex.cmds.size();',
                 '        assert((int)ordenes == apply_cmd_count(1));',
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
                 '        assert(ex.cmds.size() == ordenes);',
                 '        assert(reactor.is_deny_active());',
                 '        std::cout << "T6 PASS: AUTONOMOUS\u2192DEGRADED corta una vez\\n";',
             ]),
             (119, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (148, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (173, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (188, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (192, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (206, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (228, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
             (255, [
                 '        reactor.set_mode(FirewallAutonomyMode::AUTONOMOUS);',
             ], [
                 '        reactor.set_mode(FirewallAutonomyMode::DEGRADED);',
             ]),
         ]},
        {"f": 'firewall-acl-agent/tests/test_autonomy_e2e.cpp', "antes": 'a39b8ca17f2ce2340b979510ef076f90cf9bdc0908655aeffce69feb7b073661', "despues": '239b798fbb30c9b7d95cbdc4f41deda533b80aabd7d5f5cc981338929a2d4021',
         "trozos": [
             (49, [
                 '// E2E-1: Vault KO -> publisher emite AUTONOMOUS -> reactor aplica deny',
             ], [
                 '// E2E-1: Vault KO -> publisher emite AUTONOMOUS -> el reactor lo sabe y NO corta nada [VAULT-VIGIA-D358]',
             ]),
             (67, [
             ], [
                 '    EXPECT_FALSE(reactor_->is_deny_active());',
                 '}',
                 '',
                 '// E2E-1b: la derivaci\xf3n de claves falla -> DEGRADED -> el reactor s\xed corta',
                 'TEST_F(AutonomyE2ETest, TamperTriggersDeny) {',
                 '    ml_defender::common::AutonomyPublisher pub(E2E_ENDPOINT, "etcd-server", 0);',
                 '    ml_defender::CryptoAutonomy sm("etcd-server", pub.make_callback());',
                 '    start_subscriber([]() { return mldefender::firewall::FirewallAutonomyMode::NORMAL; });',
                 '',
                 '    sm.on_vault_unreachable();',
                 '    sm.on_tamper_detected();',
                 '    std::this_thread::sleep_for(std::chrono::milliseconds(SETTLE_MS));',
                 '',
                 '    EXPECT_EQ(reactor_->current_mode(), mldefender::firewall::FirewallAutonomyMode::DEGRADED);',
             ]),
         ]},
        {"f": 'firewall-acl-agent/tests/test_autonomy_subscriber.cpp', "antes": '5a87b84a1873a8910fd3769395d9be3741dd06b1500325639c20e31c1626f650', "despues": '7f97e011cf459eb56d231b914f3b33955457ad1c2c79d6fa53e45fd5fd6782b4',
         "trozos": [
             (62, [
                 '        assert(reactor.is_deny_active());',
             ], [
                 '        assert(!reactor.is_deny_active());  // [VAULT-VIGIA-D358] Vault ca\xeddo: aviso, sin cortar',
             ]),
         ]},
    ],
    2: [
        {"f": 'common/CMakeLists.txt', "antes": '1c2c426a4357c9b4d2003b7e3fd9137aad8b602f403560b5d55b6db1d815aaec', "despues": '3fcc73878320b0fc12ead839efccbd5c580a3f2123360989d580cc1c27ff8d97',
         "trozos": [
             (223, [
             ], [
                 '    # [VAULT-VIGIA-D358] VaultProvider con un Vault y una cach\xe9 falsos (sin red): qu\xe9 dice cuando Vault cae y vuelve.',
                 '    # Compila vault_provider.cpp aqu\xed: as\xed corre siempre, aunque la biblioteca sea la community.',
                 '    add_executable(test_vault_provider_autonomia',
                 '            tests/test_vault_provider_autonomia.cpp',
                 '            vault_provider.cpp',
                 '    )',
                 '    target_include_directories(test_vault_provider_autonomia PRIVATE',
                 '            ${CMAKE_CURRENT_SOURCE_DIR}',
                 '            ${LIBSODIUM_INCLUDE_DIRS}',
                 '            ${CURL_INCLUDE_DIRS}',
                 '    )',
                 '    target_compile_options(test_vault_provider_autonomia PRIVATE -UNDEBUG)',
                 '    target_link_libraries(test_vault_provider_autonomia PRIVATE vault_client ${LIBSODIUM_LIBRARIES})',
                 '    add_test(NAME test_vault_provider_autonomia COMMAND test_vault_provider_autonomia)',
             ]),
         ]},
        {"f": 'common/crypto_provider.h', "antes": '6248001cdfed00b163ab77077c7114024c152313bba7bdbb5d12d6ebe5a718fe', "despues": 'e06076e5fdc82fd77073e8d03c0bee84b46e6b6e28128e644a4e6aa2d0ef3c77',
         "trozos": [
             (64, [
             ], [
                 '',
                 '    // [VAULT-VIGIA-D358] true si la fuente es un servicio que puede caerse y hay que volver a preguntarle con refresh()',
                 '    // (Vault). Con la semilla en un fichero local no: releerla cada poco no dice nada.',
                 '    virtual bool source_is_remote() const noexcept { return false; }',
             ]),
         ]},
        {"f": 'common/tests/test_vault_provider_autonomia.cpp', "antes": None, "despues": '0b3ffea7ef1066e8d9ec111032abe131ab747393e407325e3f189bb9db66f2e5',
         "texto": [
             '// common/tests/test_vault_provider_autonomia.cpp \u2014 [VAULT-VIGIA-D358] VaultProvider cuando Vault cae y vuelve.',
             '// Transporte y cach\xe9 falsos: sin red ni disco. Medido DAY358 con el c\xf3digo anterior: con la cach\xe9 v\xe1lida, refresh() con',
             '// Vault ca\xeddo devolv\xeda true y el modo segu\xeda en NORMAL.',
             '#ifdef NDEBUG',
             '#error "test con assert: compilar con -UNDEBUG (regla DAY144)"',
             '#endif',
             '#include "vault_provider.h"',
             '#include <cassert>',
             '#include <iostream>',
             '#include <stdexcept>',
             '',
             'using namespace ml_defender;',
             'namespace {',
             'struct Mundo {',
             "    std::optional<std::string> semilla = std::string(64, 'a');  // lo que da Vault; nullopt = no responde",
             '    std::optional<CryptoMaterial> cache;',
             '    bool cache_valida = true;',
             '};',
             'struct Transporte : IVaultTransport {',
             '    Mundo& m;',
             '    explicit Transporte(Mundo& x) : m(x) {}',
             '    std::optional<std::string> fetch_seed(const VaultClientConfig&) override { return m.semilla; }',
             '};',
             'struct Cache : ICacheManager {',
             '    Mundo& m;',
             '    explicit Cache(Mundo& x) : m(x) {}',
             '    bool write(const CryptoMaterial& c) override { m.cache = c; return true; }',
             '    std::optional<CryptoMaterial> read() override { return m.cache; }',
             '    std::string path() const override { return "(memoria)"; }',
             '    bool is_valid() const override { return m.cache_valida && m.cache.has_value(); }',
             '};',
             'std::unique_ptr<VaultProvider> hacer(Mundo& m) {',
             '    CryptoProviderConfig c;',
             '    c.component_name = c.vault_config.component_name = "etcd-server";',
             '    return std::make_unique<VaultProvider>(',
             '        c, std::make_unique<VaultClient>(c.vault_config, std::make_unique<Transporte>(m), std::make_unique<Cache>(m)));',
             '}',
             'void pasa(const char* t) { std::cout << "\u2705 PASS: " << t << "\\n"; }',
             '}  // namespace',
             '',
             'int main() {',
             '    {   // cae con la cach\xe9 v\xe1lida, y vuelve',
             '        Mundo m;',
             '        auto p = hacer(m);',
             '        assert(p->source_is_remote());',
             '        const auto huella = p->get_material().fingerprint;',
             '        assert(p->is_healthy() && p->get_operational_mode() == OperationalMode::NORMAL);',
             '        m.semilla.reset();',
             '        assert(!p->refresh());',
             '        assert(!p->is_healthy() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);',
             '        assert(p->get_material().fingerprint == huella);',
             '        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);',
             "        m.semilla = std::string(64, 'a');",
             '        assert(p->refresh());',
             '        assert(p->is_healthy() && p->get_operational_mode() == OperationalMode::NORMAL);',
             '        assert(p->get_material().fingerprint == huella);',
             '        pasa("cae con cache valida -> AUTONOMOUS, misma identidad, y vuelve a NORMAL");',
             '    }',
             '    {   // cae con la cach\xe9 caducada: sigue con lo que tiene en memoria',
             '        Mundo m;',
             '        auto p = hacer(m);',
             '        const auto huella = p->get_material().fingerprint;',
             '        m.semilla.reset(); m.cache_valida = false;',
             '        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);',
             '        assert(p->get_material().fingerprint == huella);',
             '        pasa("cae con cache caducada -> AUTONOMOUS, misma identidad");',
             '    }',
             '    {   // arranca sin Vault y con cach\xe9',
             '        Mundo m;',
             '        const auto huella = hacer(m)->get_material().fingerprint;',
             '        m.semilla.reset();',
             '        auto p = hacer(m);',
             '        const auto mat = p->get_material();',
             '        assert(mat.from_cache && mat.fingerprint == huella);',
             '        assert(!p->is_healthy() && p->get_operational_mode() == OperationalMode::AUTONOMOUS);',
             '        pasa("arranca de la cache -> AUTONOMOUS");',
             '    }',
             '    {   // arranca sin Vault y sin cach\xe9: no hay identidad',
             '        Mundo m;',
             '        m.semilla.reset();',
             '        bool lanza = false;',
             '        try { (void)hacer(m)->get_material(); } catch (const std::runtime_error&) { lanza = true; }',
             '        assert(lanza);',
             '        pasa("sin Vault ni cache no arranca");',
             '    }',
             '    {   // una semilla que no se puede derivar: DEGRADED, y no se recupera sola',
             '        Mundo m;',
             '        auto p = hacer(m);',
             '        (void)p->get_material();',
             '        m.semilla = "esto no es una semilla";',
             '        assert(!p->refresh() && p->get_operational_mode() == OperationalMode::DEGRADED);',
             "        m.semilla = std::string(64, 'a');",
             '        (void)p->refresh();',
             '        assert(p->get_operational_mode() == OperationalMode::DEGRADED);',
             '        pasa("derivacion fallida -> DEGRADED terminal");',
             '    }',
             '    return 0;',
             '}',
             '',
         ]},
        {"f": 'common/vault_provider.cpp', "antes": '8c7194630be10a8f40a51b6d8b0f38c48fb1d262ae88f0bd7ca6b7c7716b30d7', "despues": 'bcb186e640feea0449b5b7f776e05a843be9ba79a8679be3024b81605f8439c8',
         "trozos": [
             (10, [
             ], [
                 '    : VaultProvider(config, std::make_unique<VaultClient>(config.vault_config)) {}',
                 '',
                 'VaultProvider::VaultProvider(const CryptoProviderConfig& config, std::unique_ptr<VaultClient> client)',
             ]),
             (11, [
                 '    , vault_client_(std::make_unique<VaultClient>(config.vault_config))',
             ], [
                 '    , vault_client_(std::move(client))',
             ]),
             (36, [
                 '        case VaultClientStatus::OK_FROM_CACHE:',
             ], [
             ]),
             (42, [
             ], [
                 '        case VaultClientStatus::OK_FROM_CACHE:',
                 '            // [VAULT-VIGIA-D358] se arranca, pero Vault no responde: AUTONOMOUS (\xabVault KO, cache v\xe1lida\xbb), no NORMAL',
                 '            cached_material_ = result.material.value();',
                 '            healthy_         = false;',
                 '            autonomy_.on_vault_unreachable();',
                 '            vault_client_->start_etcd_keepalive();',
                 '            return cached_material_.value();',
                 '',
             ]),
             (70, [
                 '        case VaultClientStatus::OK_FROM_CACHE:',
             ], [
             ]),
             (84, [
             ], [
                 '        // [VAULT-VIGIA-D358] con la cach\xe9 v\xe1lida tambi\xe9n es Vault KO (el contrato de refresh(): false si la fuente no',
                 '        // est\xe1). Antes contaba como sano. El material en uso no cambia.',
                 '        case VaultClientStatus::OK_FROM_CACHE:',
             ]),
         ]},
        {"f": 'common/vault_provider.h', "antes": 'c3002d0eb2896d8a0ca74bee35f7117cd65637f8a3102082ed6c578e7c05bead', "despues": '57a6aecef836fbd91a13899bbb76ed355b0923bf109b4e3e83a864043ab4dc9f',
         "trozos": [
             (15, [
             ], [
                 '    // [VAULT-VIGIA-D358] con el cliente ya hecho: los tests le dan un transporte y una cach\xe9 sin red',
                 '    VaultProvider(const CryptoProviderConfig& config, std::unique_ptr<VaultClient> client);',
             ]),
             (30, [
             ], [
                 '    bool source_is_remote() const noexcept override { return true; }',
                 '',
             ]),
         ]},
        {"f": 'etcd-server/CMakeLists.txt', "antes": '5391e59d56b90e033145e95a5c7b36884f0fce9ef873c1c4aa54e05a72297403', "despues": '44efe782bd1834b5a05d6d4f0640fb30d03b0f40403b70f76415d0ae49b085f3',
         "trozos": [
             (384, [
             ], [
                 '    target_compile_definitions(test_etcd_server_config PRIVATE',
                 '            ETCD_SERVER_CONFIG_DIR="${CMAKE_CURRENT_SOURCE_DIR}/config")',
             ]),
             (386, [
             ], [
                 '    # [VAULT-VIGIA-D358] qu\xe9 hace el etcd-server al volver a preguntar a Vault: entrar, salir, degradar, repetir el aviso',
                 '    add_executable(test_vigia_vault tests/test_vigia_vault.cpp)',
                 '    target_include_directories(test_vigia_vault PRIVATE ${CMAKE_CURRENT_SOURCE_DIR}/include /usr/local/include)',
                 '    target_link_libraries(test_vigia_vault PRIVATE GTest::gtest_main)',
                 '    add_test(NAME test_vigia_vault COMMAND test_vigia_vault)',
             ]),
         ]},
        {"f": 'etcd-server/config/etcd-server.json', "antes": 'a7246f36c5a09e82face705dfb3daa00b31d367b24ff1fbfe7ff1f7b17f0ff91', "despues": '215ab2fea40a30d218c601bdb17d26b059fea54cc4811f9fd1b16aff1a07dd72',
         "trozos": [
             (185, [
             ], [
                 '  "autonomy": {',
                 '    "_doc": "[VAULT-VIGIA-D358] Solo en la versi\xf3n enterprise (identidad en Vault); en community no se usa. Enteros. vault_check_seconds [5, 3600]: cada cu\xe1nto se pregunta a Vault si sigue vivo. notice_seconds [10, 3600]: cada cu\xe1nto se repite el aviso [autonomy] mientras Vault no responda. Ausente, de otro tipo o fuera de rango (tambi\xe9n 0): [CONFIG-DEFAULT] y el defecto, 30 y 300. Sin Vault se sigue con las claves ya cargadas (o las de la cach\xe9 al arrancar) y el firewall no corta nada (decisi\xf3n de Alonso DAY358).",',
                 '    "vault_check_seconds": 30,',
                 '    "notice_seconds": 300',
                 '  },',
             ]),
         ]},
        {"f": 'etcd-server/config/etcd-server.smoke-enterprise.json', "antes": '2465cf3275faa1b183de49abc00111455f6447e411c67f23cf23b49c53baeee8', "despues": 'd9b072a4c781c1e295fe299315deae993de618557b5e63fbafe022cdffdc63fc',
         "trozos": [
             (185, [
             ], [
                 '  "autonomy": {',
                 '    "_doc": "[VAULT-VIGIA-D358] Solo en la versi\xf3n enterprise (identidad en Vault); en community no se usa. Enteros. vault_check_seconds [5, 3600]: cada cu\xe1nto se pregunta a Vault si sigue vivo. notice_seconds [10, 3600]: cada cu\xe1nto se repite el aviso [autonomy] mientras Vault no responda. Ausente, de otro tipo o fuera de rango (tambi\xe9n 0): [CONFIG-DEFAULT] y el defecto, 30 y 300. Sin Vault se sigue con las claves ya cargadas (o las de la cach\xe9 al arrancar) y el firewall no corta nada (decisi\xf3n de Alonso DAY358).",',
                 '    "vault_check_seconds": 5,',
                 '    "notice_seconds": 10',
                 '  },',
             ]),
         ]},
        {"f": 'etcd-server/include/etcd_server/etcd_server_config.hpp', "antes": 'fe22bb84bdad4fba46da5c9f9203c1f9af773724661fd6d9cc1f3a774e5ee752', "despues": '0a1b7aa12af193cb3edc086e15abeffe5c9472a3c22d6113dea7138dcd5f5e4b',
         "trozos": [
             (2, [
                 '// Configuraci\xf3n del etcd-server: bloques "server", "secrets" y "heartbeat" de etcd-server.json',
             ], [
                 '// Configuraci\xf3n del etcd-server: bloques "server", "secrets", "heartbeat" y "autonomy" de',
                 '// etcd-server.json',
             ]),
             (28, [
             ], [
                 '    int vault_check_seconds = 30;            // autonomy.vault_check_seconds: [5, 3600] [VAULT-VIGIA-D358]',
                 '    int autonomy_notice_seconds = 300;       // autonomy.notice_seconds: [10, 3600]',
             ]),
             (122, [
             ], [
                 '    const auto& aut = detalle::bloque(root, "autonomy", aviso);',
             ]),
             (138, [
             ], [
                 '    std::string o_vck = detalle::entero(aut, "autonomy", "vault_check_seconds", d.vault_check_seconds, 5, 3600,',
                 '                                        c.vault_check_seconds, n, aviso);',
                 '    std::string o_avi = detalle::entero(aut, "autonomy", "notice_seconds", d.autonomy_notice_seconds, 10, 3600,',
                 '                                        c.autonomy_notice_seconds, n, aviso);',
             ]),
             (187, [
                 '         << ") heartbeat.check_interval_seconds=" << c.heartbeat_check_interval_seconds << " (" << o_hbc << ")"',
             ], [
                 '         << ") heartbeat.check_interval_seconds=" << c.heartbeat_check_interval_seconds << " (" << o_hbc',
                 '         << ") autonomy.vault_check_seconds=" << c.vault_check_seconds << " (" << o_vck',
                 '         << ") autonomy.notice_seconds=" << c.autonomy_notice_seconds << " (" << o_avi << ")"',
             ]),
         ]},
        {"f": 'etcd-server/include/etcd_server/vigia_vault.hpp', "antes": None, "despues": '02736c4d8f01ebbe7c60b63664e57b076fe3816c02b6c0a1ef32b1b54241bc4d',
         "texto": [
             '#pragma once',
             '// etcd-server/include/etcd_server/vigia_vault.hpp \u2014 [VAULT-VIGIA-D358] DEBT-VAULT-SMOKE-SIN-VAULT-001',
             '// Qu\xe9 hace el bucle del etcd-server con el resultado de volver a preguntar a Vault (ICryptoProvider::refresh()). Antes',
             '// miraba is_healthy() cada 5 s, y ese valor solo cambia al llamar a refresh(), que nadie llamaba: una ca\xedda de Vault no se',
             '// ve\xeda nunca (medido DAY358). Se decide con el modo actual y no con el resultado anterior: si se arranca con un estado',
             '// AUTONOMOUS guardado y Vault ya est\xe1 bien, se vuelve a NORMAL.',
             '// Funci\xf3n pura, sin reloj ni red, para probarla suelta (tests/test_vigia_vault.cpp).',
             '#include <vault_client/crypto_autonomy.h>',
             '',
             'namespace argus::vigia {',
             '',
             'enum class Accion {',
             '    Nada,',
             '    Entrar,    // NORMAL -> AUTONOMOUS: Vault no responde, se sigue con las claves que ya se tienen',
             '    Salir,     // AUTONOMOUS -> NORMAL: Vault responde otra vez',
             '    Degradar,  // cualquiera -> DEGRADED: la derivaci\xf3n falla (posible manipulaci\xf3n); terminal',
             '    Avisar,    // sigue en AUTONOMOUS o DEGRADED y toca repetir el aviso',
             '};',
             '',
             '// modo: el de la m\xe1quina de estados del etcd-server. vault_ok: lo que devolvi\xf3 refresh(). proveedor: el modo del',
             '// proveedor (DEGRADED si fall\xf3 la derivaci\xf3n). s_desde_aviso y aviso_s: segundos.',
             'inline Accion decidir(ml_defender::OperationalMode modo, bool vault_ok, ml_defender::OperationalMode proveedor,',
             '                      long long s_desde_aviso, int aviso_s) {',
             '    using M = ml_defender::OperationalMode;',
             '    if (proveedor == M::DEGRADED && modo != M::DEGRADED) return Accion::Degradar;',
             '    if (modo == M::NORMAL && !vault_ok) return Accion::Entrar;',
             '    if (modo == M::AUTONOMOUS && vault_ok) return Accion::Salir;',
             '    if (modo != M::NORMAL && s_desde_aviso >= aviso_s) return Accion::Avisar;',
             '    return Accion::Nada;',
             '}',
             '',
             '}  // namespace argus::vigia',
             '',
         ]},
        {"f": 'etcd-server/src/main.cpp', "antes": '75822811e1e23147e2c6398af5c4218665eb70c508e5461082a4de9b7dc07f2e', "despues": '8373e0f33d47fbd98f0a355a5b631386b17df7ac0840e469d600158349b8ed25',
         "trozos": [
             (13, [
             ], [
                 '#include "etcd_server/vigia_vault.hpp"          // [VAULT-VIGIA-D358]',
             ]),
             (417, [
                 '            {"started_with_cache", false}',
             ], [
                 '            {"started_with_cache", crypto_material.from_cache}',
             ]),
             (435, [
                 '        auto   last_vault_check = std::chrono::steady_clock::now();',
                 '        bool   was_vault_healthy = true;',
             ], [
                 '        // [VAULT-VIGIA-D358] si ya se sabe que Vault no responde (se arranc\xf3 de la cach\xe9) o el estado guardado no es',
                 '        // NORMAL, la primera comprobaci\xf3n es inmediata',
                 '        auto last_vault_check = std::chrono::steady_clock::now();',
                 '        auto last_autonomy_notice = last_vault_check;',
                 '        if (!crypto_provider->is_healthy() || autonomy_sm.current_mode() != ml_defender::OperationalMode::NORMAL) {',
                 '            last_vault_check -= std::chrono::seconds(cfg.vault_check_seconds);',
                 '        }',
             ]),
             (467, [
                 '            if (elapsed >= 5) {',
                 '                const bool healthy = crypto_provider->is_healthy();',
                 '                if (!healthy && was_vault_healthy) {',
                 '                    std::cout << "[autonomy] Vault KO \u2192 AUTONOMOUS" << std::endl;',
                 '                    autonomy_sm.on_vault_unreachable();',
                 '                    alert_client.send_sos({',
                 '                        .node            = "etcd-server",',
                 '                        .component       = "etcd-server",',
                 '                        .event           = "AUTONOMOUS_STATE_ACTIVATED",',
                 '                        .pipeline_status = "vault_unreachable"',
                 '                    });',
                 '                    try {',
                 '                        autonomy_writer.write(',
                 '                            ml_defender::OperationalMode::AUTONOMOUS,',
                 '                            crypto_material.sk,',
                 '                            "etcd-server",',
                 '                            "vault_unreachable",',
                 '                            ++autonomy_sequence);',
                 '                        std::cout << "[autonomy] Estado AUTONOMOUS persistido (seq="',
                 '                                  << autonomy_sequence << ")" << std::endl;',
                 '                    } catch (const std::exception& e) {',
                 '                        std::cerr << "[autonomy] WARN: no se pudo persistir estado: "',
                 '                                  << e.what() << std::endl;',
                 '                    }',
                 '                } else if (healthy && !was_vault_healthy) {',
                 '                    std::cout << "[autonomy] Vault OK \u2192 RECONCILING" << std::endl;',
                 '                    autonomy_sm.on_vault_restored();',
                 '                    // on_reconciliation_ok() se llamar\xe1 tras validar material',
                 '                    // DEBT-CRYPTO-RECONCILIATION-001',
                 '                    autonomy_sm.on_reconciliation_ok();',
             ], [
                 '            // [VAULT-VIGIA-D358] solo si la identidad sale de un servicio (Vault): se le vuelve a preguntar. Puede tardar',
                 '            // hasta el timeout del cliente (5 s) m\xe1s su jitter (1 s); las peticiones HTTP van en otros hilos.',
                 '            if (crypto_provider->source_is_remote() && elapsed >= cfg.vault_check_seconds) {',
                 '                using argus::vigia::Accion;',
                 '                const bool vault_ok = crypto_provider->refresh();',
                 '                now = std::chrono::steady_clock::now();',
                 '                const auto desde_aviso =',
                 '                    std::chrono::duration_cast<std::chrono::seconds>(now - last_autonomy_notice).count();',
                 '                const auto persistir = [&](ml_defender::OperationalMode modo, const char* motivo) {',
             ]),
             (498, [
                 '                        autonomy_writer.write(',
                 '                            ml_defender::OperationalMode::NORMAL,',
                 '                            crypto_material.sk,',
                 '                            "etcd-server",',
                 '                            "vault_restored",',
                 '                            ++autonomy_sequence);',
                 '                        std::cout << "[autonomy] Estado NORMAL persistido (seq="',
                 '                                  << autonomy_sequence << ")" << std::endl;',
             ], [
                 '                        autonomy_writer.write(modo, crypto_material.sk, "etcd-server", motivo, ++autonomy_sequence);',
                 '                        std::cout << "[autonomy] Estado " << ml_defender::operational_mode_str(modo)',
                 '                                  << " persistido (seq=" << autonomy_sequence << ")" << std::endl;',
             ]),
             (507, [
                 '                        std::cerr << "[autonomy] WARN: no se pudo persistir estado: "',
                 '                                  << e.what() << std::endl;',
             ], [
                 '                        std::cerr << "[autonomy] WARN: no se pudo persistir estado: " << e.what() << std::endl;',
             ]),
             (510, [
             ], [
                 '                };',
                 '                switch (argus::vigia::decidir(autonomy_sm.current_mode(), vault_ok,',
                 '                                              crypto_provider->get_operational_mode(), desde_aviso,',
                 '                                              cfg.autonomy_notice_seconds)) {',
                 '                    case Accion::Entrar:',
                 '                        std::cout << "[autonomy] Vault KO \u2192 AUTONOMOUS: se sigue con las claves ya cargadas" << std::endl;',
                 '                        autonomy_sm.on_vault_unreachable();',
                 '                        alert_client.send_sos({',
                 '                            .node            = "etcd-server",',
                 '                            .component       = "etcd-server",',
                 '                            .event           = "AUTONOMOUS_STATE_ACTIVATED",',
                 '                            .pipeline_status = "vault_unreachable"',
                 '                        });',
                 '                        persistir(ml_defender::OperationalMode::AUTONOMOUS, "vault_unreachable");',
                 '                        last_autonomy_notice = now;',
                 '                        break;',
                 '                    case Accion::Salir:',
                 '                        std::cout << "[autonomy] Vault OK \u2192 RECONCILING" << std::endl;',
                 '                        autonomy_sm.on_vault_restored();',
                 '                        // on_reconciliation_ok() se llamar\xe1 tras validar material',
                 '                        // DEBT-CRYPTO-RECONCILIATION-001',
                 '                        autonomy_sm.on_reconciliation_ok();',
                 '                        persistir(ml_defender::OperationalMode::NORMAL, "vault_restored");',
                 '                        break;',
                 '                    case Accion::Degradar:',
                 '                        std::cerr << "[autonomy] la derivaci\xf3n de claves falla con lo que da Vault \u2192 DEGRADED (posible "',
                 '                                     "manipulaci\xf3n); hay que revisar Vault y reiniciar" << std::endl;',
                 '                        autonomy_sm.on_tamper_detected();',
                 '                        alert_client.send_sos({',
                 '                            .node            = "etcd-server",',
                 '                            .component       = "etcd-server",',
                 '                            .event           = "DEGRADED_STATE_ACTIVATED",',
                 '                            .pipeline_status = "tamper_detected"',
                 '                        });',
                 '                        last_autonomy_notice = now;',
                 '                        break;',
                 '                    case Accion::Avisar:',
                 '                        std::cerr << "[autonomy] AVISO: sigue en "',
                 '                                  << ml_defender::operational_mode_str(autonomy_sm.current_mode())',
                 '                                  << " (autonomy.notice_seconds=" << cfg.autonomy_notice_seconds << ")" << std::endl;',
                 '                        last_autonomy_notice = now;',
                 '                        break;',
                 '                    case Accion::Nada:',
                 '                        break;',
             ]),
             (511, [
                 '                was_vault_healthy = healthy;',
                 '                last_vault_check  = now;',
             ], [
                 '                last_vault_check = now;',
             ]),
         ]},
        {"f": 'etcd-server/tests/test_etcd_server_config.cpp', "antes": '2c58e884d10a57e458521884992f4db0212ffcc61e5b023e7c9c53084972c859', "despues": 'cd4a4467ca111ccf6d4ae64cb883f4e915975b7dbcda5f7676d1662e26f468fe',
         "trozos": [
             (5, [
             ], [
                 '#include <fstream>',
             ]),
             (16, [
             ], [
                 '      "autonomy": {"vault_check_seconds": 45, "notice_seconds": 120},',
             ]),
             (39, [
                 '    EXPECT_EQ(r.defectos, 8);',
             ], [
                 '    EXPECT_EQ(r.defectos, 10);',
             ]),
             (52, [
                 '    EXPECT_EQ(r.defectos, 8);',
             ], [
                 '    EXPECT_EQ(r.defectos, 10);',
             ]),
             (159, [
             ], [
                 '',
                 '// [VAULT-VIGIA-D358] autonomy: cada cu\xe1nto se pregunta a Vault y cada cu\xe1nto se repite el aviso',
                 'TEST(EtcdServerConfig, AutonomiaDelJson) {',
                 '    Salida o;',
                 '    auto r = parse_etcd_server_config(bueno(), o.aviso, o.info);',
                 '    EXPECT_EQ(r.cfg.vault_check_seconds, 45);',
                 '    EXPECT_EQ(r.cfg.autonomy_notice_seconds, 120);',
                 '    EXPECT_NE(o.info.str().find("autonomy.vault_check_seconds=45 (JSON) autonomy.notice_seconds=120 (JSON)"),',
                 '              std::string::npos) << o.info.str();',
                 '}',
                 '',
                 'TEST(EtcdServerConfig, AutonomiaCeroYFueraDeRangoAvisanYVanADefecto) {',
                 '    for (int malo : {0, -1, 4, 3601}) {',
                 '        auto j = bueno();',
                 '        j["autonomy"]["vault_check_seconds"] = malo;',
                 '        j["autonomy"]["notice_seconds"] = malo;',
                 '        Salida o;',
                 '        auto r = parse_etcd_server_config(j, o.aviso, o.info);',
                 '        EXPECT_EQ(r.defectos, 2) << malo;',
                 '        EXPECT_EQ(r.cfg.vault_check_seconds, 30) << malo;',
                 '        EXPECT_EQ(r.cfg.autonomy_notice_seconds, 300) << malo;',
                 '        EXPECT_NE(o.aviso.str().find("[CONFIG-DEFAULT] autonomy.vault_check_seconds=" + std::to_string(malo) +',
                 '                                     " fuera de rango (entero en [5, 3600]): se usa 30"), std::string::npos)',
                 '            << o.aviso.str();',
                 '        EXPECT_NE(o.aviso.str().find("[CONFIG-DEFAULT] autonomy.notice_seconds=" + std::to_string(malo) +',
                 '                                     " fuera de rango (entero en [10, 3600]): se usa 300"), std::string::npos)',
                 '            << o.aviso.str();',
                 '    }',
                 '    for (auto [v, a] : {std::pair{5, 10}, std::pair{3600, 3600}}) {  // los l\xedmites valen',
                 '        auto j = bueno();',
                 '        j["autonomy"] = {{"vault_check_seconds", v}, {"notice_seconds", a}};',
                 '        Salida o;',
                 '        EXPECT_EQ(parse_etcd_server_config(j, o.aviso, o.info).defectos, 0) << o.aviso.str();',
                 '    }',
                 '}',
                 '',
                 'TEST(EtcdServerConfig, LosJsonDelRepoTraenTodosLosCampos) {',
                 '    for (const char* f : {"/etcd-server.json", "/etcd-server.smoke-enterprise.json"}) {',
                 '        std::ifstream is(std::string(ETCD_SERVER_CONFIG_DIR) + f);',
                 '        ASSERT_TRUE(is) << f;',
                 '        Salida o;',
                 '        auto r = parse_etcd_server_config(json::parse(is), o.aviso, o.info);',
                 '        EXPECT_EQ(r.defectos, 0) << f << "\\n" << o.aviso.str();',
                 '        if (std::string(f) == "/etcd-server.json") {  // los defectos del c\xf3digo son los del JSON',
                 '            EXPECT_EQ(r.cfg.vault_check_seconds, argus::etcdcfg::EtcdServerConfig{}.vault_check_seconds);',
                 '            EXPECT_EQ(r.cfg.autonomy_notice_seconds, argus::etcdcfg::EtcdServerConfig{}.autonomy_notice_seconds);',
                 '        }',
                 '    }',
                 '}',
             ]),
         ]},
        {"f": 'etcd-server/tests/test_vigia_vault.cpp', "antes": None, "despues": 'dd3d1b16c8a38bd246ee4e5877bc17a499869739e63c99051c83b3ab01df952f',
         "texto": [
             '// etcd-server/tests/test_vigia_vault.cpp \u2014 [VAULT-VIGIA-D358] la decisi\xf3n del bucle del etcd-server sobre Vault. Sin red.',
             '#include "etcd_server/vigia_vault.hpp"',
             '#include <gtest/gtest.h>',
             '',
             'using argus::vigia::Accion;',
             'using argus::vigia::decidir;',
             'using M = ml_defender::OperationalMode;',
             '',
             'TEST(VigiaVault, CaeYVuelve) {',
             '    EXPECT_EQ(decidir(M::NORMAL, true, M::NORMAL, 9999, 300), Accion::Nada);',
             '    EXPECT_EQ(decidir(M::NORMAL, false, M::AUTONOMOUS, 0, 300), Accion::Entrar);',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 0, 300), Accion::Nada);',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, true, M::NORMAL, 0, 300), Accion::Salir);',
             '}',
             '',
             '// Arranque con AUTONOMOUS guardado en disco y Vault ya bien: antes se quedaba en AUTONOMOUS (miraba el resultado anterior)',
             'TEST(VigiaVault, EstadoGuardadoConVaultBienSale) {',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, true, M::NORMAL, 30, 300), Accion::Salir);',
             '}',
             '',
             'TEST(VigiaVault, RepiteElAviso) {',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 299, 300), Accion::Nada);',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::AUTONOMOUS, 300, 300), Accion::Avisar);',
             '    EXPECT_EQ(decidir(M::DEGRADED, true, M::DEGRADED, 300, 300), Accion::Avisar);',
             '}',
             '',
             'TEST(VigiaVault, DerivacionFallidaDegradaYEsTerminal) {',
             '    EXPECT_EQ(decidir(M::NORMAL, false, M::DEGRADED, 0, 300), Accion::Degradar);',
             '    EXPECT_EQ(decidir(M::AUTONOMOUS, false, M::DEGRADED, 0, 300), Accion::Degradar);',
             '    EXPECT_EQ(decidir(M::DEGRADED, true, M::DEGRADED, 0, 300), Accion::Nada);',
             '}',
             '',
         ]},
    ],
    3: [
        {"f": 'Makefile', "antes": '97660f9a6ecb9d96afa7b3f2e55fc9cb6778224527728fb4567098da42601c8c', "despues": '4b52a0ea47ab224754c43461bfc52ea74003d7c0990632fcc871378a12a81712',
         "trozos": [
             (1391, [
             ], [
                 '\t@$(EMECAS_PASO) test-vault-acto3 -- $(MAKE) test-vault-acto3',
             ]),
             (1976, [
             ], [
                 '# [VAULT-VIGIA-D358] scripts/testing/vault_acto3.sh con un Vault y un etcd-server falsos, en el defender, sin tocar el Vault',
                 '# de desarrollo: cae si no se ve la ca\xedda, si no se guarda, si no se avisa, si no se vuelve o si cambia la identidad.',
                 '.PHONY: test-vault-acto3',
                 'test-vault-acto3:',
                 '\t@vagrant ssh defender -c "bash /vagrant/scripts/testing/test_vault_acto3.sh"',
                 '',
             ]),
             (2009, [
                 '# Crea token hijo para etcd-server, arranca el proceso, revoca el token,',
                 '# verifica AUTONOMOUS (cache RCU), restaura, verifica NORMAL.',
             ], [
                 '# [VAULT-VIGIA-D358] Con la biblioteca y el binario que dej\xf3 el Acto I: Vault colgado y de vuelta, token revocado, reinicio',
                 '# de la cach\xe9 y sin ella; cada paso falla si no se ve en el log del etcd-server (scripts/testing/vault_acto3.sh). ~1 min.',
             ]),
             (2018, [
                 '\t@echo "\u2500\u2500 Fase 1: Crear token hijo para etcd-server \u2500\u2500"',
                 '\t@vagrant ssh -c "CHILD_TOKEN=\\$$(VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault token create -ttl=120s -display-name=argus-etcd-server-fault -field=token) && echo \\$$CHILD_TOKEN > /tmp/argus_fault_token.txt && echo \'\u2705 Token hijo creado\'"',
                 '\t@echo "\u2500\u2500 Fase 2: Arrancar etcd-server con token hijo \u2500\u2500"',
             ], [
             ]),
             (2022, [
                 '\t@vagrant ssh -c "CHILD_TOKEN=\\$$(cat /tmp/argus_fault_token.txt) && sudo bash -c \'LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=\'\\$$CHILD_TOKEN\' /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG) > /tmp/etcd_fault_test.log 2>&1 &\' && sleep 3 && grep -a -E \'VaultProvider|ICryptoProvider OK\' /tmp/etcd_fault_test.log && echo \'\u2705 etcd-server arrancado con token hijo\'"',
                 '\t@echo "\u2500\u2500 Fase 3: Revocar token hijo (simular Vault KO) \u2500\u2500"',
                 '\t@vagrant ssh -c "CHILD_TOKEN=\\$$(cat /tmp/argus_fault_token.txt) && VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault token revoke \\$$CHILD_TOKEN > /dev/null && echo \'\u2705 Token revocado \u2014 Vault KO simulado\'"',
                 '\t@echo "\u2500\u2500 Fase 4: Verificar modo AUTONOMOUS (cache RCU) \u2500\u2500"',
                 '\t@sleep 8',
                 '\t@vagrant ssh -c "grep -a -E \'AUTONOMOUS|vault_unreachable|cache|Vault KO\' /tmp/etcd_fault_test.log | tail -5; true && echo \'\u2705 Fase 4 OK \u2014 componente en cache RCU\'"',
                 '\t@echo "\u2500\u2500 Fase 5: Detener etcd-server \u2500\u2500"',
                 '\t@vagrant ssh -c "sudo bash -c \'pkill -x etcd-server &\'"; sleep 2; echo "\u2705 etcd-server detenido"',
                 '\t@vagrant ssh -c "sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG))"',
                 '\t@echo ""',
                 '\t@echo \'{"event":"vault_fault_inject","status":"passed","acto":"III","component":"etcd-server","vault_fault":"token_revoked","result":"autonomous_cache_rcu"}\'',
             ], [
                 '\t@vagrant ssh defender -c "sudo bash /vagrant/scripts/testing/vault_acto3.sh env /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG); rc=\\$$?; sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG)); exit \\$$rc"',
                 '\t@echo ""',
                 '\t@echo \'{"event":"vault_fault_inject","status":"passed","acto":"III","component":"etcd-server","vault_fault":"hung,token_revoked","result":"autonomous_and_recovered"}\'',
             ]),
         ]},
        {"f": 'scripts/testing/test_vault_acto3.sh', "antes": None, "despues": '81f22d6efb051c8ae1e6bf725309c8fefbd08026b15d3475dfeab96317450dc8',
         "texto": [
             '#!/usr/bin/env bash',
             '# scripts/testing/test_vault_acto3.sh \u2014 [VAULT-VIGIA-D358] test de vault_acto3.sh con un Vault y un etcd-server falsos (en un',
             '# temporal, sin tocar el Vault de desarrollo): pasa si el etcd-server ve caer y volver a Vault, y cae en cada forma de no hacerlo.',
             '# Uso: bash test_vault_acto3.sh [SCRIPT]   (por defecto, el vault_acto3.sh de esta carpeta)',
             'set -u',
             'export LC_ALL=C',
             'S=${1:-$(dirname "$0")/vault_acto3.sh}',
             '[ -f "$S" ] || { echo "no existe $S"; exit 2; }',
             'T=$(mktemp -d) || exit 2',
             'sleep 600 & VP=$!   # hace de Vault: parado con SIGSTOP = colgado',
             'trap \'kill -CONT "$VP" 2>/dev/null; kill "$VP" 2>/dev/null; rm -rf "$T"\' EXIT',
             'mkdir -p "$T/bin" "$T/v/common" "$T/local"; touch "$T/v/common/libcrypto_provider.so.1"; echo \'{}\' > "$T/s.json"',
             'cat > "$T/bin/vault" <<\'F\'',
             '#!/usr/bin/env bash',
             'case "$1 $2" in',
             '  "write "*) echo "${3#value=}" > "$T/semilla" ;;',
             '  "token create") echo hijo > "$T/tokens"; echo hijo ;;',
             '  "token revoke") : > "$T/tokens" ;;',
             'esac',
             'F',
             'cat > "$T/etcd-server" <<\'F\'',
             '#!/usr/bin/env python3',
             'import hashlib, os, signal, socket, sys, threading, time',
             'T, VP, MODO = os.environ["T"], os.environ["ARGUS_VAULT_PID"], os.environ.get("MODO", "")',
             'CACHE, ESTADO = os.environ["ARGUS_VAULT_CACHE"], os.environ["ARGUS_VAULT_ESTADO"]',
             'signal.signal(signal.SIGTERM, lambda *a: os._exit(0))',
             'def di(s): print(s, flush=True)',
             'def lee(p):',
             '    try:',
             '        with open(p) as f: return f.read().strip()',
             '    except OSError: return ""',
             'def colgado():',
             '    with open("/proc/%s/stat" % VP) as f: return f.read().rsplit(")", 1)[1].split()[0] == "T"',
             'def revocado(): return os.environ["VAULT_TOKEN"] not in lee(T + "/tokens").split()',
             'def cae():',
             '    if MODO == "cae_siempre": return True',
             '    if MODO == "no_detecta": return False',
             '    return colgado() or (revocado() and MODO != "no_ve_revocado")',
             'def guarda(m):',
             '    if MODO == "no_persiste": return',
             '    with open(ESTADO, "w") as f: f.write(m)',
             '    di("[autonomy] Estado %s persistido (seq=1)" % m)',
             'if MODO != "community": di("[VaultProvider] Arrancando modo enterprise")',
             'reinicio = revocado()',
             'semilla = lee(CACHE + "/k") if reinicio else lee(T + "/semilla")',
             'if reinicio and not semilla:',
             '    if MODO != "arranca_sin_nada": di("Excepci\xf3n fatal: VaultProvider: Vault KO y sin cache"); sys.exit(1)',
             'os.makedirs(CACHE, exist_ok=True)',
             'with open(CACHE + "/k", "w") as f: f.write(semilla)',
             'h = hashlib.sha256((semilla + ("x" if MODO == "otra_huella" and reinicio else "")).encode()).hexdigest()[:16]',
             'di("\u2705 ICryptoProvider OK \u2014 fingerprint: %s..." % h)',
             's = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)',
             's.bind(("127.0.0.1", int(os.environ["ARGUS_PUERTO"]))); s.listen(5)',
             'def web():',
             '    while True:',
             '        c, _ = s.accept(); c.recv(1000)',
             '        c.sendall(b"HTTP/1.1 %s X\\r\\n\\r\\n" % (b"503" if MODO == "sin_salud" else b"200")); c.close()',
             'threading.Thread(target=web, daemon=True).start()',
             'di("Escuchando en http://127.0.0.1")',
             'auto, aviso = reinicio, 0',
             'while True:',
             '    time.sleep(0.2)',
             '    if cae() and not auto:',
             '        if MODO == "muere": sys.exit(1)',
             '        auto, aviso = True, 0',
             '        di("[autonomy] Vault KO \u2192 AUTONOMOUS: se sigue"); guarda("AUTONOMOUS")',
             '        if MODO == "degrada" and revocado(): di("[autonomy] \u2192 DEGRADED")',
             '    elif auto and not cae() and MODO != "no_vuelve":',
             '        auto = False; di("[autonomy] Vault OK \u2192 RECONCILING"); guarda("NORMAL")',
             '    elif auto:',
             '        aviso += 1',
             '        if aviso % 3 == 0 and MODO != "no_avisa": di("[autonomy] AVISO: sigue en AUTONOMOUS")',
             'F',
             'chmod +x "$T/bin/vault" "$T/etcd-server"',
             'export T PATH="$T/bin:$PATH" ARGUS_VAULT_PID=$VP ARGUS_VAULT_DIR=$T/v ARGUS_LIB_LOCAL=$T/local ARGUS_VAULT_CACHE=$T/cache',
             'export ARGUS_VAULT_ESTADO=$T/estado.json ARGUS_PUERTO=${ARGUS_PUERTO:-23791} ARGUS_TRANQUILO_S=1 ARGUS_ESPERA_S=3',
             'total=0; bien=0',
             'caso() {  # MODO RC TEXTO',
             '  local out rc',
             '  total=$((total + 1))',
             '  out=$(MODO=$1 bash "$S" env "$T/etcd-server" -c "$T/s.json" 2>&1); rc=$?',
             '  if [ "$rc" -eq "$2" ] && printf \'%s\\n\' "$out" | grep -q -F -- "$3" && ! grep -q \'^State:.*T\' "/proc/$VP/status" \\',
             '     && [ ! -e "$T/cache" ] && [ ! -e "$T/estado.json" ]; then bien=$((bien + 1)); echo "PASA  $1 (rc=$rc)"',
             '  else echo "FALLA $1: rc=$rc (esperado $2), se buscaba: $3 (y Vault en marcha, sin cach\xe9 ni estado)"; printf \'%s\\n\' "$out" | sed \'s/^/      /\'; fi',
             '}',
             'caso bueno 0 "RESULTADO PASA"',
             'caso community 1 "FALLA F1 no usa VaultProvider"',
             'caso cae_siempre 1 "FALLA F1 con Vault en marcha"',
             'caso no_detecta 1 "FALLA F2 Vault colgado"',
             'caso muere 1 "FALLA F2 Vault colgado"',
             'caso no_persiste 1 "FALLA F2 no guarda"',
             'caso no_avisa 1 "FALLA F2 no repite el aviso"',
             'caso sin_salud 1 "FALLA F2 /health"',
             'caso no_vuelve 1 "FALLA F3"',
             'caso no_ve_revocado 1 "FALLA F4 token revocado"',
             'caso degrada 1 "FALLA F4 una ca\xedda"',
             'caso otra_huella 1 "FALLA F5 la huella"',
             'caso arranca_sin_nada 1 "FALLA F6 sin Vault ni cach\xe9 ha arrancado"',
             'echo "test_vault_acto3: $bien/$total casos"',
             '[ "$bien" -eq "$total" ]',
             '',
         ]},
        {"f": 'scripts/testing/vault_acto3.sh', "antes": None, "despues": 'a0918ddc40fd8c119ef3e0aeddbcc5bb0c7aca1f58b700cb66122d49b3a3c412',
         "texto": [
             '#!/usr/bin/env bash',
             '# scripts/testing/vault_acto3.sh \u2014 [VAULT-VIGIA-D358] Acto III de emecas++ (make vault-fault-inject), en el defender y con',
             '# sudo: el etcd-server enterprise ve que Vault cae, sigue con la misma identidad y lo ve volver (DEBT-VAULT-SMOKE-SIN-VAULT-001).',
             '# Uso: sudo bash vault_acto3.sh env BINARIO -c JSON     (despu\xe9s de \xabvault_acto1.sh compila\xbb, la biblioteca con Vault)',
             '# Antes, la fase que miraba AUTONOMOUS acababa en \xab; true\xbb: nunca se llegaba, y sal\xeda verde (medido DAY357-358).',
             '# Se exige: F1 arranca con Vault y, tras varias comprobaciones, sigue en NORMAL; F2 Vault colgado (SIGSTOP) -> AUTONOMOUS,',
             '# guardado en disco, vivo, /health 200 y el aviso repetido; F3 Vault vuelve -> NORMAL; F4 token revocado (403) ->',
             '# AUTONOMOUS; F5 reinicio sin acceso y con cach\xe9 -> misma huella y AUTONOMOUS; F6 sin cach\xe9 -> no arranca.',
             '# Vault se deja siempre en marcha (SIGCONT en la salida). ARGUS_* solo se cambian en su test.',
             'set -uo pipefail',
             'export LC_ALL=C',
             'dir=${ARGUS_VAULT_DIR:-/tmp/argus-vault-smoke}',
             'lib_local=${ARGUS_LIB_LOCAL:-/usr/local/lib}',
             'cache=${ARGUS_VAULT_CACHE:-/run/argus/crypto-cache}',
             'estado=${ARGUS_VAULT_ESTADO:-/var/lib/argus/crypto-autonomy-state.json}   # DEFAULT_STATE_PATH de autonomy_state_writer.h',
             'puerto=${ARGUS_PUERTO:-2379}        # server.port del JSON del smoke',
             'tranquilo=${ARGUS_TRANQUILO_S:-15}  # segundos en NORMAL de F1 (m\xe1s de dos comprobaciones de 5 s)',
             'espera=${ARGUS_ESPERA_S:-40}        # l\xedmite de cada espera: comprobaci\xf3n 5 s + timeout 5 s + jitter 1 s + aviso 10 s, y margen',
             'export VAULT_ADDR=http://127.0.0.1:8200',
             'raiz_token=argus-dev-token',
             '{ [ $# -eq 4 ] && [ "$1" = env ] && [ "$3" = -c ]; } || { echo "uso: $0 env BINARIO -c JSON"; exit 2; }',
             'binario=$2; json=$4',
             'pid=""; vpid=""; log=""',
             '',
             'ok() { echo "[VAULT-ACTO-III] \u2705 $*"; }',
             'falla() { echo "[VAULT-ACTO-III] \u274c FALLA $*"; [ -n "$log" ] && tail -20 "$log"; exit 1; }',
             'para() {',
             '  [ -n "$pid" ] || return 0',
             '  kill -TERM "$pid" 2>/dev/null',
             '  for _ in $(seq 1 24); do kill -0 "$pid" 2>/dev/null || break; sleep 0.5; done',
             '  kill -KILL "$pid" 2>/dev/null',
             '  wait "$pid" 2>/dev/null',
             '  pid=""',
             '}',
             'limpia() { [ -n "$vpid" ] && kill -CONT "$vpid" 2>/dev/null; para; rm -rf "$cache" "$estado"; }',
             'trap limpia EXIT',
             '',
             'arranca() {  # NOMBRE TOKEN',
             '  log=$dir/$1.log',
             '  VAULT_TOKEN=$2 LD_LIBRARY_PATH="$dir/common:$lib_local" "$binario" -c "$json" > "$log" 2>&1 &',
             '  pid=$!',
             '}',
             'cuenta() { grep -a -c -F -- "$1" "$log"; }',
             '# espera_mas TEXTO N: hasta que TEXTO salga m\xe1s de N veces, con el proceso vivo',
             'espera_mas() {',
             '  local i=0',
             '  while [ "$i" -lt $((espera * 2)) ]; do',
             '    [ "$(cuenta "$1")" -gt "$2" ] && return 0',
             '    kill -0 "$pid" 2>/dev/null || return 1',
             '    sleep 0.5; i=$((i + 1))',
             '  done',
             '  return 1',
             '}',
             'huella() { sed -n \'s/.*ICryptoProvider OK.*fingerprint: \\([0-9a-f]\\{16\\}\\).*/\\1/p\' "$log" | head -n 1; }',
             'salud() {  # sin herramientas de descarga: el /dev/tcp de bash',
             '  local l=""',
             '  exec 9<>"/dev/tcp/127.0.0.1/$puerto" || return 1',
             "  printf 'GET /health HTTP/1.0\\r\\nHost: 127.0.0.1\\r\\n\\r\\n' >&9",
             '  IFS= read -r -t 5 l <&9',
             '  exec 9<&- 9>&-',
             '  [[ "$l" == *" 200 "* ]]',
             '}',
             "CAE='[autonomy] Vault KO \u2192 AUTONOMOUS'; VUELVE='[autonomy] Vault OK \u2192 RECONCILING'; AVISO='[autonomy] AVISO: sigue en AUTONOMOUS'",
             '',
             '[ -x "$binario" ] && [ -s "$json" ] || falla "falta $binario o $json"',
             '[ -e "$dir/common/libcrypto_provider.so.1" ] || falla "falta la biblioteca con Vault en $dir/common (vault_acto1.sh compila)"',
             'vpid=${ARGUS_VAULT_PID:-$(pgrep -x vault | head -n 1)}',
             '[ -n "$vpid" ] || falla "no hay ning\xfan Vault en marcha (make vault-dev-start)"',
             'rm -rf "$cache" "$estado"',
             'VAULT_TOKEN=$raiz_token vault write argus/dev/families/family_A/seed \\',
             '  value="$(od -An -N32 -tx1 /dev/urandom | tr -d \' \\n\')" > /dev/null || falla "no se puede escribir la semilla en Vault"',
             'hijo=$(VAULT_TOKEN=$raiz_token vault token create -ttl=1h -display-name=argus-etcd-server-fault -field=token) \\',
             '  && [ -n "$hijo" ] || falla "no se puede crear el token hijo"',
             '',
             'arranca fallo_1 "$hijo"',
             'espera_mas \'Escuchando en\' 0 || falla "F1 no arranca con el token hijo"',
             'grep -a -q \'\\[VaultProvider\\]\' "$log" || falla "F1 no usa VaultProvider"',
             'h1=$(huella); [ -n "$h1" ] || falla "F1 sin huella"',
             'sleep "$tranquilo"',
             '[ "$(cuenta "$CAE")" -eq 0 ] && kill -0 "$pid" 2>/dev/null || falla "F1 con Vault en marcha no se queda en NORMAL"',
             'ok "F1 con Vault, huella $h1, en NORMAL tras $tranquilo s"',
             '',
             'kill -STOP "$vpid"',
             'espera_mas "$CAE" 0 || falla "F2 Vault colgado y el etcd-server no pasa a AUTONOMOUS en $espera s"',
             'espera_mas \'Estado AUTONOMOUS persistido\' 0 || falla "F2 no guarda el estado AUTONOMOUS"',
             '[ -s "$estado" ] || falla "F2 no est\xe1 $estado"',
             'espera_mas "$AVISO" 0 || falla "F2 no repite el aviso en $espera s"',
             'salud || falla "F2 /health no responde 200 sin Vault"',
             'ok "F2 Vault colgado: AUTONOMOUS, guardado, aviso repetido y /health 200"',
             '',
             'kill -CONT "$vpid"',
             'espera_mas "$VUELVE" 0 || falla "F3 Vault vuelve y el etcd-server no lo ve en $espera s"',
             'espera_mas \'Estado NORMAL persistido\' 0 || falla "F3 no guarda el estado NORMAL"',
             'ok "F3 Vault vuelve: NORMAL"',
             '',
             'VAULT_TOKEN=$raiz_token vault token revoke "$hijo" > /dev/null || falla "no se puede revocar el token hijo"',
             'espera_mas "$CAE" 1 || falla "F4 token revocado y no pasa a AUTONOMOUS en $espera s"',
             'espera_mas \'Estado AUTONOMOUS persistido\' 1 || falla "F4 no guarda el estado AUTONOMOUS"',
             '[ "$(cuenta DEGRADED)" -eq 0 ] || falla "F4 una ca\xedda de Vault no es una manipulaci\xf3n: ha salido DEGRADED"',
             'ok "F4 token revocado: AUTONOMOUS"',
             '',
             'para; arranca fallo_5 "$hijo"',
             'espera_mas \'Escuchando en\' 0 || falla "F5 con cach\xe9 no arranca sin Vault"',
             'h5=$(huella); [ "$h5" = "$h1" ] || falla "F5 la huella de la cach\xe9 ($h5) no es la de antes ($h1)"',
             'espera_mas "$AVISO" 0 || falla "F5 arranca de la cach\xe9 y no avisa de que sigue en AUTONOMOUS"',
             'ok "F5 reinicio sin acceso a Vault, de la cach\xe9: misma huella $h5 y AUTONOMOUS"',
             '',
             'para; rm -rf "$cache"; arranca fallo_6 "$hijo"',
             'if espera_mas \'Escuchando en\' 0; then falla "F6 sin Vault ni cach\xe9 ha arrancado"; fi',
             'kill -0 "$pid" 2>/dev/null && falla "F6 sin Vault ni cach\xe9 se queda colgado"',
             'grep -a -q \'Vault KO y sin cache\' "$log" || falla "F6 no dice por qu\xe9 no arranca"',
             'ok "F6 sin Vault ni cach\xe9 no arranca, y lo dice"',
             'echo "[VAULT-ACTO-III] RESULTADO PASA: el etcd-server enterprise ve caer y volver a Vault sin perder su identidad"',
             '',
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2", "3"):
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile") and os.path.isdir("ml-detector")):
        sys.exit("PARAR: ejecutar desde la raiz del repo")
    errores, escribir = [], []
    for e in PARTES[int(sys.argv[1])]:
        f = e["f"]
        if e["antes"] is None:
            if os.path.exists(f):
                errores.append(f + ": ya existe" + (" (con el sha256 de llegada)" if sha(open(f, "rb").read()) == e["despues"] else ""))
                continue
            nuevo = "\n".join(e["texto"]).encode("utf-8")
        else:
            if not os.path.isfile(f):
                errores.append(f + ": no existe")
                continue
            with open(f, "rb") as d:
                viejo = d.read()
            if sha(viejo) != e["antes"]:
                errores.append(f + ": sha256 de partida distinto" + (" (ya es el de llegada)" if sha(viejo) == e["despues"] else ""))
                continue
            lineas, res, p = viejo.decode("utf-8").split("\n"), [], 0
            for i, quita, pone in e["trozos"]:
                if i < p or lineas[i:i + len(quita)] != quita:
                    errores.append("%s: la linea %d no es la esperada" % (f, i + 1))
                    break
                res += lineas[p:i] + pone
                p = i + len(quita)
            nuevo = "\n".join(res + lineas[p:]).encode("utf-8")
        if sha(nuevo) != e["despues"]:
            errores.append(f + ": sha256 de llegada distinto")
        escribir.append((f, nuevo))
    if errores:
        print("PARAR, no se ha escrito nada:")
        for x in errores:
            print("  " + x)
        sys.exit(1)
    for f, nuevo in escribir:
        with open(f, "wb") as d:  # en el sitio: conserva el modo
            d.write(nuevo)
        print("%s  %s" % (sha(open(f, "rb").read()), f))
    print("OK: parte %s, %d ficheros" % (sys.argv[1], len(escribir)))


if __name__ == "__main__":
    main()
