#!/usr/bin/env python3
"""d357_c3_etcd_server.py - [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c3 (etcd-server).

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_c3_etcd_server.py N      (N = 1, 2; un commit por parte)
  1 etcd-server: una sola ruta, tambien para su identidad; y sus tests   2 arranques, smoke enterprise y test-ruta-config
Comprueba el sha256 de partida de cada fichero de la parte, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'common/crypto_provider.h', "antes": '514b9a8990a065b012641d45bd0faf5baa70ac4c31e7f101abb4036493c5c8f4', "despues": '6248001cdfed00b163ab77077c7114024c152313bba7bdbb5d12d6ebe5a718fe',
         "trozos": [
             (72, [
                 '    // Ruta al directorio de claves del componente.',
             ], [
                 '    // [RUTA-CONFIG-D357] El fichero JSON con el que arranc\xf3 el componente (el de -c); de su identity.keys_dir sale la',
                 '    // semilla. Antes era un directorio y se le a\xf1ad\xeda <component_name>.json: ignoraba el fichero de -c.',
             ]),
             (74, [
                 '    // Ejemplo: /etc/ml-defender/sniffer/',
             ], [
                 '    // Ejemplo: /etc/ml-defender/etcd-server/etcd-server.json',
             ]),
         ]},
        {"f": 'common/include/argus/ruta_config.hpp', "antes": '102041bf1b79ef8aab1277ba57bf6980908504ffc69c856bfd383e5981741ae6', "despues": 'edaea2d47e6d55a09ac535eccdfdc450e8fc17d1b43214fdd6aaaa5e9d063a26',
         "trozos": [
             (0, [
                 '// common/include/argus/ruta_config.hpp \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2: qu\xe9 JSON usa cada',
             ], [
                 '// common/include/argus/ruta_config.hpp \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, partes c2 y c3: qu\xe9 JSON usa cada',
             ]),
             (31, [
             ], [
                 'inline constexpr const char* kEtcdServer     = "/etc/ml-defender/etcd-server/etcd-server.json";  // c3',
             ]),
         ]},
        {"f": 'common/seed_file_provider.cpp', "antes": 'be6dffcd3ef3d81b687978a93987066349c403097b3909eb96609501ae1f93b4', "despues": '665cac1bebc0bbd805c89b62624f042215820e585d76e85021e9df75f3edd57a',
         "trozos": [
             (66, [
                 'std::string SeedFileProvider::json_path() const {',
                 '    std::string path = config_.component_config_path;',
                 '    // Asegurar trailing slash',
                 "    if (!path.empty() && path.back() != '/') {",
                 "        path += '/';",
                 '    }',
                 '    return path + config_.component_name + ".json";',
                 '}',
                 '',
             ], [
             ]),
             (76, [
                 '    SeedClient client(json_path());',
             ], [
                 '    SeedClient client(config_.component_config_path);  // [RUTA-CONFIG-D357] el fichero, tal cual',
             ]),
         ]},
        {"f": 'common/seed_file_provider.h', "antes": '93f7dc7d00cbdc3cbff20c221d4be2cf3c0d87e0da73b4970e66e16387f62f9c', "despues": 'b323f5350526db9478a9697018a043cba10136760e8f87bfbc35162acd607bba',
         "trozos": [
             (58, [
                 '    // Construye el path al JSON del componente:',
                 '    //   config_.component_config_path + config_.component_name + ".json"',
                 '    // Ejemplo: /etc/ml-defender/etcd-server/etcd-server.json',
                 '    std::string json_path() const;',
                 '',
                 '    // Carga seed via SeedClient y deriva CryptoMaterial.',
             ], [
                 '    // Carga seed via SeedClient, con el JSON de config_.component_config_path [RUTA-CONFIG-D357], y deriva CryptoMaterial.',
             ]),
         ]},
        {"f": 'common/tests/test_crypto_provider.cpp', "antes": '14145b76cd4fb54110a99573a50c83f987bc0f0f790f7aefe08666279265d380', "despues": '01938f4eb25912ca042d73edc9305fd08f0667ea6635f3f30587bbbf2fd9ce93',
         "trozos": [
             (69, [
                 '        cfg.component_config_path = dir.string() + "/";',
             ], [
                 '        cfg.component_config_path = (dir / "test-component.json").string();',
             ]),
             (226, [
                 '    cfg.component_config_path = "/tmp/argus-noexiste-XXXXXX/";',
             ], [
                 '    cfg.component_config_path = "/tmp/argus-noexiste-XXXXXX/noexiste.json";',
             ]),
             (241, [
             ], [
                 '// [RUTA-CONFIG-D357] la identidad sale del fichero que se le da, no de <component_name>.json de su carpeta',
                 'static void test_uses_the_given_file() {',
                 '#ifndef ARGUS_VAULT_ENABLED',
                 '    TestFixture propio, otro;',
                 '    const fs::path hospital = propio.dir / "hospital-a.json";  // al lado de test-component.json, con otra semilla',
                 '    std::ofstream f(hospital);',
                 '    f << "{\\"identity\\": {\\"component_id\\": \\"test-component\\", \\"keys_dir\\": \\"" << otro.dir.string() << "\\"}}\\n";',
                 '    f.close();',
                 '    CryptoProviderConfig cfg = propio.config();',
                 '    cfg.component_config_path = hospital.string();',
                 '    const auto pk = CryptoProvider::create(cfg)->get_material().pk;',
                 '    assert(pk == CryptoProvider::create(otro.config())->get_material().pk);',
                 '    assert(pk != CryptoProvider::create(propio.config())->get_material().pk);',
                 '    passed++;',
                 '    std::cout << "\u2705 PASS: test_uses_the_given_file\\n";',
                 '#else',
                 '    std::cout << "\u26a0\ufe0f  SKIP: test_uses_the_given_file (enterprise)\\n";',
                 '#endif',
                 '}',
                 '',
             ]),
             (283, [
             ], [
                 '    test_uses_the_given_file();',
             ]),
         ]},
        {"f": 'etcd-server/CMakeLists.txt', "antes": '99adcd677721e899aec8a8ddf2029549d1b4f263fdfc749ffd97a072a3dff135', "despues": '5391e59d56b90e033145e95a5c7b36884f0fce9ef873c1c4aa54e05a72297403',
         "trozos": [
             (386, [
             ], [
                 '    # [RUTA-CONFIG-D357] el binario de verdad con -c bueno, vac\xedo, fuera del prefijo y con --check-config. No llega a',
                 '    # escuchar en ning\xfan puerto ni escribe fuera de su temporal',
                 '    add_test(NAME test_etcd_server_ruta',
                 '            COMMAND bash ${CMAKE_CURRENT_SOURCE_DIR}/tests/test_etcd_server_ruta.sh $<TARGET_FILE:etcd-server>',
                 '                    ${CMAKE_CURRENT_SOURCE_DIR}/config/etcd-server.json)',
                 '    set_tests_properties(test_etcd_server_ruta PROPERTIES TIMEOUT 60)',
             ]),
         ]},
        {"f": 'etcd-server/src/main.cpp', "antes": '7e7103879b81931374dac24eebe3782961e15067e1f89b730fc043e990965a41', "despues": '75822811e1e23147e2c6398af5c4218665eb70c508e5461082a4de9b7dc07f2e',
         "trozos": [
             (28, [
             ], [
                 '#include "argus/ruta_config.hpp"   // [RUTA-CONFIG-D357]',
             ]),
             (29, [
             ], [
                 '#include <optional>',
             ]),
             (52, [
                 '    // [ETCD-CONFIG-D312] -c/--config RUTA (defecto: la de siempre) y --check-config (lee y valida el JSON y sale:',
             ], [
                 '    // [ETCD-CONFIG-D312] -c/--config RUTA y --check-config (lee y valida el JSON y sale:',
             ]),
             (55, [
                 '    std::string config_path = "/etc/ml-defender/etcd-server/etcd-server.json";',
             ], [
                 '    std::optional<std::string> arg_config;',
             ]),
             (60, [
                 '            config_path = argv[++i];',
             ], [
                 '            arg_config = argv[++i];',
             ]),
             (68, [
             ], [
                 '    // [RUTA-CONFIG-D357] la misma regla que firewall, sniffer y ml-detector (argus/ruta_config.hpp), y una sola ruta para',
                 '    // todo el proceso: lector, identidad Ed25519 y registro. --check-config no arranca nada y acepta cualquier ruta:',
                 '    // Ansible valida con \xe9l el fichero temporal ANTES de escribirlo en /etc/ml-defender/ (deploy_configs.yml).',
                 '    std::string config_path;',
                 '    if (check_only) {',
                 '        config_path = arg_config.value_or(argus::ruta_config::kEtcdServer);',
                 '    } else {',
                 '        const auto ruta = argus::ruta_config::resolver("etcd-server", arg_config, argus::ruta_config::kEtcdServer, std::cout);',
                 '        if (!ruta) return 1;',
                 '        config_path = *ruta;',
                 '    }',
             ]),
             (214, [
                 '        crypto_cfg.component_config_path = "/etc/ml-defender/etcd-server/";',
             ], [
                 '        crypto_cfg.component_config_path = config_path;  // [RUTA-CONFIG-D357] el JSON de -c (antes, un directorio fijo)',
             ]),
         ]},
        {"f": 'etcd-server/tests/test_etcd_server_ruta.sh', "antes": None, "despues": 'a60530d37b64af6933c7829825db3fc8e437fd0ef32d590f92a3b0e429a7a175',
         "texto": [
             '#!/usr/bin/env bash',
             '# etcd-server/tests/test_etcd_server_ruta.sh BINARIO JSON \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c3.',
             '# Lanza el binario y mira qu\xe9 hace con -c. Todos los casos terminan antes de escuchar en un puerto:',
             '#   fuera de /etc/ml-defender/ o vac\xedo: [CONFIG-ERROR], c\xf3digo 1 y ni llega a leer el JSON',
             '#   ruta buena que no existe, con --check-config: la lee (no la encuentra) y lo dice',
             '#   --check-config con un JSON fuera del prefijo: lo valida (Ansible comprueba as\xed el temporal antes de instalarlo)',
             '# No ejecuta como root ni escribe fuera de su temporal.',
             'set -uo pipefail',
             'BIN=${1:?falta el binario}; JSON=${2:?falta el JSON}',
             'T=$(mktemp -d) || exit 1',
             'trap \'rm -rf "$T"\' EXIT',
             'cp "$JSON" "$T/candidato.json" || exit 1',
             'N=0; MAL=0',
             'lanzar() { LD_LIBRARY_PATH="/usr/local/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" timeout 10 "$BIN" "$@" > "$T/sal.txt" 2>&1; RC=$?; }',
             'comprobar() {  # descripci\xf3n orden...',
             '    local d=$1; shift; N=$((N+1))',
             '    if "$@"; then echo "\u2705 $d"; else MAL=$((MAL+1)); echo "\u274c $d (c\xf3digo $RC)"; head -n 15 "$T/sal.txt"; fi',
             '}',
             'sale() { [ "$RC" -eq "$1" ]; }',
             'dice() { grep -qF -- "$1" "$T/sal.txt"; }',
             'calla() { ! grep -qF -- "$1" "$T/sal.txt"; }',
             '',
             'lanzar -c "$T/candidato.json"',
             'comprobar "fuera del prefijo: c\xf3digo 1" sale 1',
             'comprobar "fuera del prefijo: motivo=prefijo" dice "[CONFIG-ERROR] comp=etcd-server campo=fichero valor=$T/candidato.json origen=-c motivo=prefijo"',
             'comprobar "fuera del prefijo: no lee el JSON" calla "[ETCD-CONFIG]"',
             '',
             'lanzar -c ""',
             'comprobar "-c vac\xedo: c\xf3digo 1" sale 1',
             'comprobar "-c vac\xedo: motivo=vacio" dice " origen=-c motivo=vacio "',
             '',
             'lanzar -c /etc/ml-defender/../../etc/hostname',
             'comprobar "salir del prefijo con ..: c\xf3digo 1" sale 1',
             'comprobar "salir del prefijo con ..: motivo=prefijo" dice "valor=/etc/hostname origen=-c motivo=prefijo"',
             '',
             'lanzar --check-config -c "$T/candidato.json"',
             'comprobar "--check-config fuera del prefijo: valida ese fichero" dice "[ETCD-CONFIG-CHECK] $T/candidato.json: "',
             'comprobar "--check-config fuera del prefijo: sin [CONFIG-ERROR]" calla "[CONFIG-ERROR]"',
             '',
             'lanzar --check-config -c "$T/no-existe.json"',
             'comprobar "--check-config de un fichero que no existe: c\xf3digo 1" sale 1',
             'comprobar "--check-config de un fichero que no existe: lo dice" dice "no se puede abrir $T/no-existe.json"',
             '',
             'lanzar -c',
             'comprobar "-c sin ruta: c\xf3digo 2" sale 2',
             '',
             'echo "[ETCD-RUTA] comprobaciones=$N fallos=$MAL"',
             '[ "$MAL" -eq 0 ]',
             '',
         ]},
        {"f": 'firewall-acl-agent/tests/unit/test_ruta_config.cpp', "antes": '96f52df155283492374b7f374e5e1979472c72d3c91d19c11a8c9828aed12654', "despues": 'c80a5da1d09581e99c6c8055a1f7a6b70409ec49864a0620fe1a70baa5d511ef',
         "trozos": [
             (94, [
                 '    for (const char* d : {rc::kSniffer, rc::kSnifferLibpcap, rc::kMlDetector}) {',
             ], [
                 '    for (const char* d : {rc::kSniffer, rc::kSnifferLibpcap, rc::kMlDetector, rc::kEtcdServer}) {',
             ]),
         ]},
    ],
    2: [
        {"f": 'Makefile', "antes": 'ad5ecc92edf1f8b416a8936b6db8e227abe9101c6f7da306bea3bf8fdabb4fee', "despues": 'a9f48d19c1fea7cd7f65645acd25f17098eb0f59882982b9a275d41b9c46f065',
         "trozos": [
             (609, [
             ], [
                 'ETCD_SERVER_CFG := /etc/ml-defender/etcd-server/etcd-server.json',
                 '# el del smoke enterprise (http, memoria): copia que solo existe mientras dura la prueba, y fuera de la carpeta de',
                 '# etcd-server, que d312_etcd_vm_deploy.sh lleva entera a los nodos de control',
                 'ETCD_SERVER_SMOKE_CFG := /etc/ml-defender/smoke-enterprise/etcd-server.json',
             ]),
             (1047, [
                 '# [RUTA-CONFIG-D357] test-ruta-config (Mac, sin VMs ni red): lo mismo para el sniffer (sus dos variantes) y ml-detector:',
             ], [
                 '# [RUTA-CONFIG-D357] test-ruta-config (Mac, sin VMs ni red): lo mismo para el sniffer (dos variantes), ml-detector y etcd-server:',
             ]),
             (1985, [
                 '\t@vagrant ssh -c "sudo timeout -k 2 8 env LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json 2>&1 | tee /tmp/etcd_vault_smoke.log | grep -E \'VaultProvider|ICryptoProvider|epoch|fatal\' ; grep -q \'ICryptoProvider OK\' /tmp/etcd_vault_smoke.log && echo \'\u2705 Acto I: VaultProvider OK\' || (echo \'\u274c Acto I FAILED\' && exit 1)"',
             ], [
                 '\t@vagrant ssh -c "sudo install -D -m 0640 /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json $(ETCD_SERVER_SMOKE_CFG)"',
                 '\t@vagrant ssh -c "sudo timeout -k 2 8 env LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG) 2>&1 | tee /tmp/etcd_vault_smoke.log | grep -E \'VaultProvider|ICryptoProvider|epoch|fatal\' ; grep -q \'ICryptoProvider OK\' /tmp/etcd_vault_smoke.log && echo \'\u2705 Acto I: VaultProvider OK\' || (echo \'\u274c Acto I FAILED\' && exit 1)"',
                 '\t@vagrant ssh -c "sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG))"',
             ]),
             (2005, [
                 '\t@vagrant ssh -c "CHILD_TOKEN=\\$$(cat /tmp/argus_fault_token.txt) && sudo bash -c \'LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=\'\\$$CHILD_TOKEN\' /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json > /tmp/etcd_fault_test.log 2>&1 &\' && sleep 3 && grep -a -E \'VaultProvider|ICryptoProvider OK\' /tmp/etcd_fault_test.log && echo \'\u2705 etcd-server arrancado con token hijo\'"',
             ], [
                 '\t@vagrant ssh -c "sudo install -D -m 0640 /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json $(ETCD_SERVER_SMOKE_CFG)"',
                 '\t@vagrant ssh -c "CHILD_TOKEN=\\$$(cat /tmp/argus_fault_token.txt) && sudo bash -c \'LD_LIBRARY_PATH=/usr/local/lib VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=\'\\$$CHILD_TOKEN\' /vagrant/etcd-server/build-vault-$(PROFILE)/etcd-server -c $(ETCD_SERVER_SMOKE_CFG) > /tmp/etcd_fault_test.log 2>&1 &\' && sleep 3 && grep -a -E \'VaultProvider|ICryptoProvider OK\' /tmp/etcd_fault_test.log && echo \'\u2705 etcd-server arrancado con token hijo\'"',
             ]),
             (2013, [
             ], [
                 '\t@vagrant ssh -c "sudo rm -rf $(dir $(ETCD_SERVER_SMOKE_CFG))"',
             ]),
             (2776, [
                 "\t\ttimeout 300 ./etcd-server > /vagrant/tsan-reports/day48/etcd-server-integration.log 2>&1 &' || true",
             ], [
                 "\t\ttimeout 300 ./etcd-server -c $(ETCD_SERVER_CFG) > /vagrant/tsan-reports/day48/etcd-server-integration.log 2>&1 &' || true",
             ]),
         ]},
        {"f": 'etcd-server/Makefile', "antes": 'b0ab9fb264d9afabe60e8302589b44997855e1e3604910f705f9cbf630d69f81', "despues": '4fd1ec6fb943036ed8ca23cad952c19bfda0d0f1785a2f9efdb43cfa96d9adb3',
         "trozos": [
             (23, [
                 '\t@cd $(BUILD_DIR) && timeout 2s ./etcd-server 2>&1 | head -5 || true',
             ], [
                 '\t@cd $(BUILD_DIR) && timeout 2s ./etcd-server -c /etc/ml-defender/etcd-server/etcd-server.json 2>&1 | head -5 || true',
             ]),
             (27, [
                 '\t@cd $(BUILD_DIR) && ./etcd-server',
             ], [
                 '\t@cd $(BUILD_DIR) && ./etcd-server -c /etc/ml-defender/etcd-server/etcd-server.json',
             ]),
         ]},
        {"f": 'scripts/etcd_ha/d315_paso3_medir.sh', "antes": '2026dff4741c4e08d38efcdffbee4c3da960a0407ed8551555227ecadc047caa', "despues": 'f62e86b58bd36aee495c0fe1a99baafa646f62c732a4fa0cc04d25de6ec9ecd0',
         "trozos": [
             (9, [
                 '# Los JSON de prueba van a un directorio temporal de root y se borran al salir.',
             ], [
                 '# Los JSON de prueba van a un directorio temporal de root bajo /etc/ml-defender/ (fuera, el etcd-server no arranca:',
                 '# [RUTA-CONFIG-D357]) y se borran al salir.',
             ]),
             (20, [
                 'T=$(sudo mktemp -d /root/d315p3.XXXXXX) || falla "mktemp"',
             ], [
                 'T=$(sudo mktemp -d /etc/ml-defender/d315p3.XXXXXX) || falla "mktemp"',
             ]),
         ]},
        {"f": 'scripts/testing/test_ruta_config.py', "antes": '068f8f37ee518a18e5d68f9e36b02c56ec352c3db629f0ed814682419ca5349c', "despues": '587170b9ace6263091e1995576f634b1f41d9672f1bb6704ef9ddcfd4f06dde0',
         "trozos": [
             (1, [
                 '"""scripts/testing/test_ruta_config.py \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2: el sniffer (eBPF y',
                 'libpcap) y ml-detector arrancan con el JSON de -c y nada lo contradice por detr\xe1s. Mac, sin VMs ni red; solo lee.',
             ], [
                 '"""scripts/testing/test_ruta_config.py \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, partes c2 y c3: el sniffer (eBPF y',
                 'libpcap), ml-detector y etcd-server arrancan con el JSON de -c y nada lo contradice por detr\xe1s. Mac, sin VMs ni red; solo lee.',
             ]),
             (6, [
                 ' (2) Todo arranque de uno de los tres binarios en un fichero trackeado que lanza procesos (Makefile, *.mk, Vagrantfile,',
             ], [
                 ' (2) Todo arranque de uno de los cuatro binarios en un fichero trackeado que lanza procesos (Makefile, *.mk, Vagrantfile,',
             ]),
             (26, [
             ], [
                 '    "etcd-server": "/etc/ml-defender/etcd-server/etcd-server.json",',
             ]),
             (27, [
                 'VARIABLE = {"sniffer": "SNIFFER_CFG", "sniffer-libpcap": "SNIFFER_LIBPCAP_CFG", "ml-detector": "ML_DETECTOR_CFG"}',
                 'MINIMO = 25',
                 'CODIGO = re.compile(r"^(sniffer/(src|include)/|ml-detector/(src|include)/|tools/synthetic_[a-z_]+\\.cpp$)")',
             ], [
                 'VARIABLE = {"sniffer": "SNIFFER_CFG", "sniffer-libpcap": "SNIFFER_LIBPCAP_CFG", "ml-detector": "ML_DETECTOR_CFG",',
                 '            "etcd-server": "ETCD_SERVER_CFG"}',
                 '# el smoke enterprise de emecas++ (http, memoria), solo desde el Makefile y bajo el mismo prefijo',
                 'SMOKE = ("ETCD_SERVER_SMOKE_CFG", "/etc/ml-defender/smoke-enterprise/etcd-server.json")',
                 'MINIMO = 32',
                 'CODIGO = re.compile(r"^(sniffer/(src|include)/|ml-detector/(src|include)/|etcd-server/(src|include)/|tools/synthetic_[a-z_]+\\.cpp$)")',
             ]),
             (33, [
                 'RELATIVA = re.compile(r"\\.\\./config/(sniffer(-libpcap)?|ml_detector_config)\\.json")',
             ], [
                 'RELATIVA = re.compile(r"\\.\\./config/(sniffer(-libpcap)?|ml_detector_config|etcd-server)\\.json")',
                 '# la carpeta de un componente escrita en el c\xf3digo (la identidad de etcd-server, antes de DAY357)',
                 'CARPETA = re.compile(r\'"/etc/ml-defender/(sniffer|ml-detector|etcd-server)/?"\')',
             ]),
             (36, [
                 '    r"(?:(?P<antes>^\\s*|[;&|(\'\\"]\\s*|ExecStart=|\\b(?:sudo|nohup|exec|env|then|do)\\s+(?:-E\\s+)?(?:nohup\\s+)?"',
                 '    r"|\\b[A-Z_]+=[^\\s$(]*\\s+|\\btimeout\\s+\\d+\\s+)"',
                 '    r")(?P<ruta>(?:\\./|/)(?:[\\w.$()-]+/)*)(?P<bin>sniffer-libpcap|sniffer|ml-detector)(?=[\\s\'\\";]|$)(?P<args>[^;|&>\'\\"]*)")',
             ], [
                 '    r"(?:(?P<antes>^\\s*|[;&|(\'\\"]\\s*|(?<!\\^)ExecStart=|\\b(?:sudo|nohup|exec|env|then|do)\\s+(?:-E\\s+)?(?:nohup\\s+)?"',
                 '    r"|\\b[A-Z_]+=[^\\s(]*\\s+|\\btimeout\\s+\\d+s?\\s+)"',
                 '    r")(?P<ruta>(?:\\./|/)(?:[\\w.$()-]+/)*)(?P<bin>sniffer-libpcap|sniffer|ml-detector|etcd-server)(?=[\\s\'\\";]|$)(?P<args>[^;|&>\'\\"]*)")',
             ]),
             (99, [
                 '            if any(r in linea for r in CFG.values()) or RELATIVA.search(linea):',
             ], [
                 '            if any(r in linea for r in CFG.values()) or RELATIVA.search(linea) or CARPETA.search(linea):',
             ]),
             (104, [
             ], [
                 '    if "%s := %s\\n" % SMOKE not in ficheros.get("Makefile", ""):',
                 '        fallos.append("(2) Makefile: %s no vale %s" % SMOKE)',
             ]),
             (108, [
             ], [
                 '        if b == "etcd-server" and f == "Makefile":',
                 '            buenos.add("$(%s)" % SMOKE[0])',
             ]),
             (132, [
                 '    S, M = CFG["sniffer"], CFG["ml-detector"]',
             ], [
                 '    S, M, E = CFG["sniffer"], CFG["ml-detector"], CFG["etcd-server"]',
             ]),
             (149, [
             ], [
                 '        ("identidad_a_mano", "etcd-server/src/main.cpp", "component_config_path = config_path", \'component_config_path = "/etc/ml-defender/etcd-server/"\', "(1) ruta a mano"),',
                 '        ("defecto_etcd_a_mano", "etcd-server/src/main.cpp", "argus::ruta_config::kEtcdServer, std::cout", \'"%s", std::cout\' % E, "(1) ruta a mano"),',
                 '        ("unidad_etcd_sin_c", "Vagrantfile", "bin/etcd-server -c " + E, "bin/etcd-server", "arranca etcd-server sin -c"),',
                 '        ("smoke_de_vagrant", "Makefile", "-c $(ETCD_SERVER_SMOKE_CFG)", "-c /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json", "con -c /vagrant/"),',
                 '        ("smoke_en_la_unidad", "Vagrantfile", "bin/etcd-server -c " + E, "bin/etcd-server -c " + SMOKE[1], "con -c " + SMOKE[1]),',
                 '        ("smoke_movido", "Makefile", "%s := %s" % SMOKE, "%s := /etc/ml-defender/etcd-server/smoke.json" % SMOKE[0], SMOKE[0] + " no vale"),',
             ]),
         ]},
        {"f": 'scripts/tsan-integration-test.sh', "antes": '1fe001219d5c1666fa475ab917898253a300a5dad7515be4dc5df3cf1cd2e5c1', "despues": 'f96626088ed24e280a976c329ba2d51b049fb222bc0785b8631239be2ed6ad5d',
         "trozos": [
             (20, [
                 '    nohup ./etcd-server > "$TSAN_DIR/etcd-server-integration.log" 2>&1 &',
             ], [
                 '    nohup ./etcd-server -c /etc/ml-defender/etcd-server/etcd-server.json > "$TSAN_DIR/etcd-server-integration.log" 2>&1 &',
             ]),
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2"):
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
