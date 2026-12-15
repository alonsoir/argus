#!/usr/bin/env python3
"""d357_ruta_config.py - [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2 (sniffer y ml-detector).

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d357_ruta_config.py N      (N = 1..5, un commit por parte)
  1 cabecera comun y firewall   2 ml-detector   3 sniffer   4 inyectores de tools/   5 arranques, test y EMECAS
Comprueba el sha256 de partida de cada fichero de la parte, las lineas que sustituye y el sha256 de llegada. Si algo no
cuadra, no escribe nada. Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

PARTES = {
    1: [
        {"f": 'common/include/argus/config_log.hpp', "antes": '0d1c4a1cfe1be18c1226a4111079fdcf14f174941d79fd624429894f3be07a8b', "despues": 'd156ac9aa51d9f2e2f380f7dedc30b15c4a40a81ab028578abb685372a593a45',
         "trozos": [
             (24, [
                 'enum class Nivel { config, defecto, obsoleto };',
             ], [
                 'enum class Nivel { config, defecto, obsoleto, error };  // error: el proceso no arranca [RUTA-CONFIG-D357]',
             ]),
             (31, [
             ], [
                 '        case Nivel::error:    return "[CONFIG-ERROR]";',
             ]),
             (80, [
                 '    std::string motivo;   // vac\xedo en [CONFIG]; en [CONFIG-DEFAULT] y [CONFIG-OBSOLETO], obligatorio',
             ], [
                 '    std::string motivo;   // vac\xedo en [CONFIG]; en los dem\xe1s niveles, obligatorio',
             ]),
         ]},
        {"f": 'common/include/argus/ruta_config.hpp', "antes": None, "despues": '102041bf1b79ef8aab1277ba57bf6980908504ffc69c856bfd383e5981741ae6',
         "texto": [
             '// common/include/argus/ruta_config.hpp \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2: qu\xe9 JSON usa cada',
             '// proceso, con la misma regla en todos (antes, un bloque en el main del firewall y rutas a mano en los dem\xe1s).',
             '//',
             '//  - Con -c: ese JSON, el que Jenkins/Jinja/Ansible fabrican para cada instalaci\xf3n. Es la forma normal de arrancar.',
             '//        [CONFIG] comp=sniffer campo=fichero valor=/etc/ml-defender/\u2026 origen=-c id=CFG_FICHERO_C msg="\u2026"',
             '//  - Sin -c: el JSON por defecto del componente, solo para una prueba r\xe1pida (decisi\xf3n de Alonso DAY357: un admin no',
             '//    arranca sin el JSON de su entorno). Se dice con [CONFIG-DEFAULT] \u2026 origen=defecto motivo=ausente.',
             '//  - Con un -c vac\xedo o fuera de /etc/ml-defender/: [CONFIG-ERROR] \u2026 motivo=vacio|prefijo y el proceso no arranca. No se',
             '//    cambia por el defecto: arrancar\xeda con una configuraci\xf3n que nadie pidi\xf3.',
             '//',
             '// El prefijo se mira en la ruta absoluta y normalizada, sin seguir enlaces, como safe_path::resolve_config (Consejo',
             '// DAY125): en el lab los JSON de /etc/ml-defender/ son enlaces a /vagrant. Header-only; su test, en',
             '// firewall-acl-agent/tests/unit/test_ruta_config.cpp (los de common/ no se lanzan: DEBT-COMMON-CTEST-SIN-LANZAR-001).',
             '#pragma once',
             '',
             '#include "argus/config_log.hpp"',
             '',
             '#include <filesystem>',
             '#include <optional>',
             '#include <ostream>',
             '#include <string>',
             '#include <system_error>',
             '',
             'namespace argus::ruta_config {',
             '',
             'inline constexpr const char* kPrefijo = "/etc/ml-defender/";',
             '',
             '// Los defectos, uno por componente y en un \xfanico sitio (el del firewall sigue en firewall/config_loader.hpp, DAY356).',
             'inline constexpr const char* kSniffer        = "/etc/ml-defender/sniffer/sniffer.json";',
             'inline constexpr const char* kSnifferLibpcap = "/etc/ml-defender/sniffer/sniffer-libpcap.json";',
             'inline constexpr const char* kMlDetector     = "/etc/ml-defender/ml-detector/ml_detector_config.json";',
             '',
             '// Devuelve la ruta absoluta y normalizada con la que arranca el proceso, o nullopt si no debe arrancar. arg_c: lo que',
             '// lleg\xf3 con -c (nullopt si no lleg\xf3 -c). Escribe siempre una l\xednea en log. No mira si el fichero existe: eso lo dice',
             '// el cargador de cada componente. No lanza por la ruta.',
             'inline std::optional<std::string> resolver(const std::string& comp, const std::optional<std::string>& arg_c,',
             '                                           const char* defecto, std::ostream& log) {',
             '    namespace cl = argus::config_log;',
             '    cl::Campo c;',
             '    c.comp = comp;',
             '    c.campo = "fichero";',
             '    if (!arg_c) {',
             '        c.nivel = cl::Nivel::defecto;',
             '        c.valor = defecto;',
             '        c.origen = "defecto";',
             '        c.motivo = "ausente";',
             '        c.id = "CFG_FICHERO_DEFECTO";',
             '        c.msg = "sin -c: JSON de configuraci\xf3n por defecto, solo para una prueba r\xe1pida; en una instalaci\xf3n, arrancar "',
             '                "con -c y el JSON fabricado para ella";',
             '        cl::escribir(log, c);',
             '        return std::string(defecto);',
             '    }',
             '    c.origen = "-c";',
             '    const auto rechazar = [&](const char* motivo, const char* id, const std::string& msg) -> std::optional<std::string> {',
             '        c.nivel = cl::Nivel::error;',
             '        c.motivo = motivo;',
             '        c.id = id;',
             '        c.msg = msg;',
             '        cl::escribir(log, c);',
             '        return std::nullopt;',
             '    };',
             '    // con += y no con const char* + std::string: GCC 12.2 con -O3 -flto da stringop-overflow (lecci\xf3n DAY355)',
             '    std::string formato = "el proceso no arranca (formato: ruta de un fichero JSON bajo ";',
             '    formato += kPrefijo;',
             "    formato += ')';",
             '    if (arg_c->empty()) {',
             '        std::string msg = "-c lleg\xf3 vac\xedo; ";',
             '        msg += formato;',
             '        return rechazar("vacio", "CFG_FICHERO_VACIO", msg);',
             '    }',
             '    std::error_code ec;',
             '    const auto absoluta = std::filesystem::absolute(*arg_c, ec);',
             '    c.valor = (ec ? std::filesystem::path(*arg_c) : absoluta).lexically_normal().string();',
             '    if (c.valor.rfind(kPrefijo, 0) != 0) {',
             '        std::string msg = "el JSON de -c est\xe1 fuera de ";',
             '        msg += kPrefijo;',
             '        msg += "; ";',
             '        msg += formato;',
             '        return rechazar("prefijo", "CFG_FICHERO_PREFIJO", msg);',
             '    }',
             '    c.nivel = cl::Nivel::config;',
             '    c.id = "CFG_FICHERO_C";',
             '    c.msg = "JSON de configuraci\xf3n recibido con -c";',
             '    cl::escribir(log, c);',
             '    return c.valor;',
             '}',
             '',
             '}  // namespace argus::ruta_config',
             '',
         ]},
        {"f": 'firewall-acl-agent/CMakeLists.txt', "antes": '2928b0d95de6dc0caa216a33b91f62917ed6f490c680b4efe973ff882f47ea83', "despues": '7df43040a466764e800010168d30dd818bd493be5da21a5578ff17f858081cd0',
         "trozos": [
             (496, [
             ], [
                 '    # test_ruta_config - DAY357, common/include/argus/ruta_config.hpp (qu\xe9 JSON usa cada proceso, la misma regla en todos);',
                 '    # aqu\xed por lo mismo que test_config_log. Header-only, CHECK propio [RUTA-CONFIG-D357]',
                 '    add_executable(test_ruta_config',
                 '            tests/unit/test_ruta_config.cpp',
                 '    )',
                 '    target_include_directories(test_ruta_config',
                 '            PRIVATE',
                 '            ${CMAKE_CURRENT_SOURCE_DIR}/../common/include',
                 '    )',
                 '    add_test(NAME test_ruta_config COMMAND test_ruta_config)',
             ]),
         ]},
        {"f": 'firewall-acl-agent/src/main.cpp', "antes": 'ccf46b3d32b8c6030891a61b6c5b6e48eadcf0281453cda169abba18e3b03f84', "despues": '69e3cfa9ff477750013e6f5405e344b02ea8c16cd3502ff53c022cd94b33b320',
         "trozos": [
             (33, [
                 '#include "argus/config_log.hpp"  // [RUTA-CONFIG-D356]',
             ], [
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
                 '#include <optional>',
             ]),
             (641, [
                 '    std::string config_path = mldefender::firewall::kRutaConfigDefecto;',
                 '    std::string config_origen = "defecto";',
             ], [
                 '    std::optional<std::string> arg_config;',
             ]),
             (658, [
                 '                config_path = argv[++i];  // \u2705 Use user-provided path',
                 '                config_origen = "-c";',
             ], [
                 '                arg_config = argv[++i];  // \u2705 Use user-provided path',
             ]),
             (675, [
                 '    {',
                 '        std::error_code ec;',
                 '        const auto absoluta = std::filesystem::absolute(config_path, ec);',
                 '        if (!ec && !config_path.empty()) config_path = absoluta.lexically_normal().string();',
                 '        argus::config_log::Campo c;',
                 '        c.comp = "firewall-acl-agent";',
                 '        c.campo = "fichero";',
                 '        c.valor = config_path;',
                 '        c.origen = config_origen;',
                 '        c.id = config_origen == "-c" ? "CFG_FICHERO_C" : "CFG_FICHERO_DEFECTO";',
                 '        c.msg = config_origen == "-c" ? "JSON de configuraci\xf3n recibido con -c"',
                 '                                      : "sin -c: JSON de configuraci\xf3n por defecto";',
                 '        argus::config_log::escribir(std::cout, c);',
                 '    }',
             ], [
                 '    // [RUTA-CONFIG-D357] con la regla com\xfan de los componentes (argus/ruta_config.hpp).',
                 '    const auto ruta = argus::ruta_config::resolver("firewall-acl-agent", arg_config,',
                 '                                                   mldefender::firewall::kRutaConfigDefecto, std::cout);',
                 '    if (!ruta) return 1;',
                 '    const std::string config_path = *ruta;',
             ]),
         ]},
        {"f": 'firewall-acl-agent/tests/unit/test_ruta_config.cpp', "antes": None, "despues": '96f52df155283492374b7f374e5e1979472c72d3c91d19c11a8c9828aed12654',
         "texto": [
             '// [RUTA-CONFIG-D357] Pruebas de common/include/argus/ruta_config.hpp (header-only, CHECK propio). Va en los tests del',
             '// firewall porque los de common/ no se lanzan (DEBT-COMMON-CTEST-SIN-LANZAR-001). Incluye la cabecera la primera para',
             '// probar que se basta sola. Comprueba la regla com\xfan de los componentes: -c manda; sin -c, el defecto con aviso; un -c',
             '// vac\xedo o fuera de /etc/ml-defender/ no arranca ni se cambia por el defecto; y una sola l\xednea en el log en cada caso.',
             '#include "argus/ruta_config.hpp"',
             '',
             '#include <algorithm>',
             '#include <cstdio>',
             '#include <filesystem>',
             '#include <optional>',
             '#include <sstream>',
             '#include <string>',
             '',
             'namespace {',
             'int g_ok = 0;',
             'int g_fallos = 0;',
             'namespace rc = argus::ruta_config;',
             '',
             '#define CHECK(cond)                                                     \\',
             '    do {                                                                \\',
             '        if (cond) {                                                     \\',
             '            ++g_ok;                                                     \\',
             '        } else {                                                        \\',
             '            ++g_fallos;                                                 \\',
             '            std::printf("FALLO %s:%d %s\\n", __FILE__, __LINE__, #cond); \\',
             '        }                                                               \\',
             '    } while (0)',
             '',
             'struct Salida {',
             '    std::optional<std::string> ruta;',
             '    std::string log;',
             '};',
             '',
             'Salida probar(const std::optional<std::string>& arg) {',
             '    std::ostringstream os;',
             '    Salida s;',
             '    s.ruta = rc::resolver("sniffer", arg, rc::kSniffer, os);',
             '    s.log = os.str();',
             '    return s;',
             '}',
             '',
             'bool una_linea(const std::string& log) {',
             "    return !log.empty() && log.back() == '\\n' && std::count(log.begin(), log.end(), '\\n') == 1;",
             '}',
             'bool tiene(const std::string& log, const std::string& t) { return log.find(t) != std::string::npos; }',
             'bool empieza(const std::string& log, const std::string& t) { return log.rfind(t, 0) == 0; }',
             '',
             'void rechazado(const std::string& arg, const char* motivo) {',
             '    const auto s = probar(arg);',
             '    CHECK(!s.ruta.has_value());',
             '    CHECK(una_linea(s.log));',
             '    CHECK(empieza(s.log, "[CONFIG-ERROR] comp=sniffer campo=fichero "));',
             '    CHECK(tiene(s.log, std::string(" origen=-c motivo=") + motivo + " "));',
             '}',
             '}  // namespace',
             '',
             'int main() {',
             '    // -c bueno: ese y no el defecto',
             '    {',
             '        const auto s = probar(std::string("/etc/ml-defender/hospital-a/sniffer.json"));',
             '        CHECK(s.ruta == std::optional<std::string>("/etc/ml-defender/hospital-a/sniffer.json"));',
             '        CHECK(una_linea(s.log));',
             '        CHECK(empieza(s.log, "[CONFIG] comp=sniffer campo=fichero valor=/etc/ml-defender/hospital-a/sniffer.json "',
             '                             "origen=-c id=CFG_FICHERO_C "));',
             '    }',
             '    // normalizado, tambi\xe9n en el log',
             '    {',
             '        const auto s = probar(std::string("/etc/ml-defender//sniffer/./x/../sniffer.json"));',
             '        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));',
             '        CHECK(tiene(s.log, std::string(" valor=") + rc::kSniffer + " "));',
             '    }',
             '    // sin -c: el defecto, con su aviso',
             '    {',
             '        const auto s = probar(std::nullopt);',
             '        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));',
             '        CHECK(una_linea(s.log));',
             '        CHECK(empieza(s.log, "[CONFIG-DEFAULT] comp=sniffer campo=fichero "));',
             '        CHECK(tiene(s.log, " origen=defecto motivo=ausente id=CFG_FICHERO_DEFECTO "));',
             '    }',
             '    // lo que no arranca',
             '    rechazado("", "vacio");',
             '    rechazado("/vagrant/sniffer/config/sniffer.json", "prefijo");',
             '    rechazado("/etc/ml-defender/../shadow", "prefijo");',
             '    rechazado("/etc/ml-defenderX/sniffer.json", "prefijo");',
             '    rechazado("../config/sniffer.json", "prefijo");',
             '    // una ruta relativa se resuelve contra el directorio de trabajo: desde / y bajo el prefijo, vale',
             '    {',
             '        const auto antes = std::filesystem::current_path();',
             '        std::filesystem::current_path("/");',
             '        const auto s = probar(std::string("etc/ml-defender/sniffer/sniffer.json"));',
             '        std::filesystem::current_path(antes);',
             '        CHECK(s.ruta == std::optional<std::string>(rc::kSniffer));',
             '    }',
             '    // los defectos cumplen su propia regla',
             '    for (const char* d : {rc::kSniffer, rc::kSnifferLibpcap, rc::kMlDetector}) {',
             '        CHECK(probar(std::string(d)).ruta == std::optional<std::string>(d));',
             '    }',
             '',
             '    std::printf("test_ruta_config: %d bien, %d fallos\\n", g_ok, g_fallos);',
             '    return g_fallos == 0 ? 0 : 1;',
             '}',
             '',
         ]},
    ],
    2: [
        {"f": 'ml-detector/include/etcd_client.hpp', "antes": '4d62ea6dc8197550f834e4863a9b118941972615b30a05ac3aed38afeca1b998', "despues": 'e022eea86c96a103af6340cc3080be9b9b85e61bd86813452c74062b318e3036',
         "trozos": [
             (21, [
             ], [
                 '         * @param ruta_config [RUTA-CONFIG-D357] el JSON con el que arranc\xf3 el proceso: de \xe9l sale la semilla del cifrado',
             ]),
             (22, [
                 '        EtcdClient(const etcd_client::Config& base, const std::string& component_name);  // [ETCD-CLIENTE-D316]',
             ], [
                 '        EtcdClient(const etcd_client::Config& base, const std::string& component_name,',
                 '                   const std::string& ruta_config);  // [ETCD-CLIENTE-D316]',
             ]),
         ]},
        {"f": 'ml-detector/include/zmq_handler.hpp', "antes": '105a144668a003dad4c40cd069a5e074747524f293f3397b10e608bc3ac5949a', "despues": '473f30da4e7a66a7dfaf2da6bd02852ce0d3934f70bc7b25db0ff88f0ac96651',
         "trozos": [
             (65, [
             ], [
                 '        // [RUTA-CONFIG-D357] el JSON con el que arranc\xf3 el proceso: de \xe9l saca el SeedClient la semilla del cifrado ZMQ',
                 '        const std::string& ruta_config,',
             ]),
         ]},
        {"f": 'ml-detector/src/etcd_client.cpp', "antes": 'e7cf8b3324386852f43839c7f3892b69d601b126711a4d4854f51dfd188b247d', "despues": 'ccda9b1ab573f1e54ba21cc787c2934098ebc4bf19490f087777bb1b208a6be8',
         "trozos": [
             (19, [
                 '    Impl(const etcd_client::Config& base, const std::string& component_name)',
             ], [
                 '    Impl(const etcd_client::Config& base, const std::string& component_name, const std::string& ruta_config)',
             ]),
             (30, [
                 '            config.component_config_path = "/etc/ml-defender/ml-detector/ml_detector_config.json";',
             ], [
                 '            config.component_config_path = ruta_config;  // [RUTA-CONFIG-D357] el JSON del arranque (antes, una ruta fija)',
             ]),
             (75, [
                 'EtcdClient::EtcdClient(const etcd_client::Config& base, const std::string& component_name)',
                 '    : pImpl(std::make_unique<Impl>(base, component_name)) {',
             ], [
                 'EtcdClient::EtcdClient(const etcd_client::Config& base, const std::string& component_name,',
                 '                       const std::string& ruta_config)',
                 '    : pImpl(std::make_unique<Impl>(base, component_name, ruta_config)) {',
             ]),
         ]},
        {"f": 'ml-detector/src/main.cpp', "antes": '79ab809b01a39cd7446dfe0e9f700c4da68f28b93d0ddb8126cf29dd9d15b536', "despues": '70c0380156838372c34d4ca6bfc4bbadab4e1fe58306f663edf2fcfd0762d2bd',
         "trozos": [
             (6, [
             ], [
                 '#include <optional>',
                 '#include <string>',
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
             ]),
             (54, [
                 '    std::cout << "  --config <path>    Path to configuration file (default: ../config/ml_detector_config.json)\\n";',
             ], [
                 '    std::cout << "  -c, --config <path>  JSON de configuraci\xf3n, bajo " << argus::ruta_config::kPrefijo << "\\n";',
                 '    std::cout << "                     (sin -c, solo para una prueba r\xe1pida: " << argus::ruta_config::kMlDetector << ")\\n";',
             ]),
             (81, [
                 '    std::string config_path = "../config/ml_detector_config.json";',
             ], [
                 '    std::optional<std::string> arg_config;  // [RUTA-CONFIG-D357]',
             ]),
             (101, [
                 '                config_path = argv[++i];',
             ], [
                 '                arg_config = argv[++i];',
             ]),
             (122, [
             ], [
                 '    // [RUTA-CONFIG-D357] una sola ruta para todo el proceso: la reciben el cargador, el plugin-loader, el cliente etcd',
                 '    // (tambi\xe9n para su semilla) y el SeedClient de ZMQHandler. Regla com\xfan en argus/ruta_config.hpp.',
                 '    const auto ruta = argus::ruta_config::resolver("ml-detector", arg_config, argus::ruta_config::kMlDetector, std::cout);',
                 '    if (!ruta) return 1;',
                 '    const std::string config_path = *ruta;',
                 '',
             ]),
             (156, [
                 '            etcd_client = std::make_unique<ml_detector::EtcdClient>(lectura_etcd.config, "ml-detector");',
             ], [
                 '            etcd_client = std::make_unique<ml_detector::EtcdClient>(lectura_etcd.config, "ml-detector", config_path);',
             ]),
             (420, [
             ], [
                 '            config_path,  // [RUTA-CONFIG-D357] la semilla del CryptoTransport, del mismo JSON',
             ]),
         ]},
        {"f": 'ml-detector/src/zmq_handler.cpp', "antes": '6910c480176855c962ea91eedaa530f4cd901b808b6a4f23390527f0f3c1fd2d', "despues": 'd48b848881471eef1465d1c5de17619b36c90b25b50084f749a7ea0e6a8c2397',
         "trozos": [
             (27, [
             ], [
                 '    const std::string& ruta_config,  // [RUTA-CONFIG-D357]',
             ]),
             (51, [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(',
                 '            "/etc/ml-defender/ml-detector/ml_detector_config.json");',
             ], [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_config);  // [RUTA-CONFIG-D357]',
             ]),
         ]},
        {"f": 'ml-detector/tests/integration/test_etcd_client_hmac.cpp', "antes": '32785d97b8c15072c46d92b2816c0f7115c1ab9419af1ffd1f99d29d29e5e533', "despues": '7937afbe518143df079426360b3c5d85ad204313258f40fe1c19b722d735e7ea',
         "trozos": [
             (156, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (167, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (176, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (187, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (198, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (205, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (212, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (221, [
                 '    EtcdClient client(base(puerto), "ml-detector");',
             ], [
                 '    EtcdClient client(base(puerto), "ml-detector", "");',
             ]),
             (235, [
                 '    EtcdClient client(base(mock_->port()), "ml-detector");',
             ], [
                 '    EtcdClient client(base(mock_->port()), "ml-detector", "");',
             ]),
             (249, [
                 '    EtcdClient client(c, "ml-detector");',
             ], [
                 '    EtcdClient client(c, "ml-detector", "");',
             ]),
         ]},
    ],
    3: [
        {"f": 'sniffer/include/config_types.h', "antes": '788b5098310493b68baefc581c3533d0ed8f45f2d59635df4cdcefed6679d2b4', "despues": '0ec2e422b96ac85ce6af4094f3d2f2d7aaf3e96e61066c2527a52089f957c7a5',
         "trozos": [
             (62, [
                 'struct CommandLineArgs {',
                 '    bool verbose = false;',
                 '    int verbosity_level = 0;',
                 '    bool help = false;',
                 '    std::string config_file = "../config/sniffer.json";',
                 '    std::string interface_override = "";',
                 '    std::string profile_override = "";',
                 '    bool dry_run = false;',
                 '    bool show_config_only = false;',
                 '};',
                 '',
             ], [
             ]),
             (436, [
                 '// Command line parsing',
                 'void parse_command_line(int argc, char* argv[], CommandLineArgs& args);',
                 'void print_help(const char* program_name);',
                 '',
             ], [
             ]),
             (504, [
                 'extern CommandLineArgs g_args;',
             ], [
             ]),
         ]},
        {"f": 'sniffer/include/etcd_client.hpp', "antes": '467eca557f17992d06cffcae4eacc981aef8575df290e3e383a9fcbc8e15eef4', "despues": 'd75939a63973e898038203a1b14426a2e6c0aa6ce242256292597a83873d5bd0',
         "trozos": [
             (18, [
                 '        EtcdClient(const etcd_client::Config& base, const std::string& component_name);  // [ETCD-CLIENTE-D316]',
             ], [
                 '        // [RUTA-CONFIG-D357] ruta_config: el JSON con el que arranc\xf3 el sniffer; de \xe9l sale la semilla del cifrado',
                 '        EtcdClient(const etcd_client::Config& base, const std::string& component_name,',
                 '                   const std::string& ruta_config);  // [ETCD-CLIENTE-D316]',
             ]),
         ]},
        {"f": 'sniffer/include/ring_consumer.hpp', "antes": 'b4d0e5ea97f125447945e0eb3ca7734558dc81aaec3d7402bedd0cae03de6912', "despues": 'f4b5037e7daf0e673c6ce47fd47e5915ce94f4f367da7b3c3c818b21832a80a7',
         "trozos": [
             (103, [
                 '    explicit RingBufferConsumer(',
             ], [
                 '    // [RUTA-CONFIG-D357] ruta_config: el JSON con el que arranc\xf3 el sniffer; de \xe9l saca el SeedClient la semilla',
                 '    RingBufferConsumer(',
             ]),
             (105, [
             ], [
                 '        const std::string& ruta_config,',
             ]),
             (198, [
             ], [
                 '    std::string ruta_config_;  // [RUTA-CONFIG-D357]',
             ]),
         ]},
        {"f": 'sniffer/src/userspace/etcd_client.cpp', "antes": '5694d3f0523ae782ddfd4b8f504bf184930bdbf80149375c67ccb663eb23e3fe', "despues": '3e333c324d16d437d4d66e767eeb4308e33731a936615468fc988697d2c43da1',
         "trozos": [
             (16, [
                 '    Impl(const etcd_client::Config& base, const std::string& component_name)',
             ], [
                 '    Impl(const etcd_client::Config& base, const std::string& component_name, const std::string& ruta_config)',
             ]),
             (26, [
                 '        config.component_config_path = "/etc/ml-defender/sniffer/sniffer.json";',
             ], [
                 '        config.component_config_path = ruta_config;  // [RUTA-CONFIG-D357] el JSON del arranque (antes, una ruta fija)',
             ]),
             (48, [
                 'EtcdClient::EtcdClient(const etcd_client::Config& base, const std::string& component_name)',
                 '    : pImpl(std::make_unique<Impl>(base, component_name)) {',
             ], [
                 'EtcdClient::EtcdClient(const etcd_client::Config& base, const std::string& component_name,',
                 '                       const std::string& ruta_config)',
                 '    : pImpl(std::make_unique<Impl>(base, component_name, ruta_config)) {',
             ]),
         ]},
        {"f": 'sniffer/src/userspace/main.cpp', "antes": 'ba6e0e3342e664ba5a5e1ffd2f710dcb49ec854009e05bb69f43b036663f7f00', "despues": '24b49a7bac97696d41d6c722fc276f0792c62947ee7a225311218322add9d8d7',
         "trozos": [
             (6, [
             ], [
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
             ]),
             (50, [
             ], [
                 '#include <optional>',
             ]),
             (156, [
                 '    std::cout << "  -c, --config FILE       Archivo JSON (OBLIGATORIO)\\n";',
             ], [
                 '    std::cout << "  -c, --config FILE       JSON de configuraci\xf3n, bajo " << argus::ruta_config::kPrefijo << "\\n";',
                 '    std::cout << "                          (sin -c, solo para una prueba r\xe1pida: " << argus::ruta_config::kSniffer << ")\\n";',
             ]),
             (236, [
                 '    std::string config_path;',
             ], [
                 '    std::optional<std::string> arg_config;  // [RUTA-CONFIG-D357]',
             ]),
             (256, [
                 '                config_path = optarg;',
             ], [
                 '                arg_config = optarg;',
             ]),
             (283, [
                 '    if (config_path.empty()) {',
                 '        std::cerr << "\u274c Error: Config file is required (-c/--config)\\n";',
                 '        print_usage(argv[0]);',
                 '        return 1;',
                 '    }',
             ], [
                 '    // [RUTA-CONFIG-D357] una sola ruta para todo el proceso: la reciben el cargador, el plugin-loader, los filtros, el',
                 '    // cliente etcd (tambi\xe9n para su semilla) y el SeedClient de RingBufferConsumer. Regla com\xfan en argus/ruta_config.hpp.',
                 '    const auto ruta = argus::ruta_config::resolver("sniffer", arg_config, argus::ruta_config::kSniffer, std::cout);',
                 '    if (!ruta) return 1;',
                 '    const std::string config_path = *ruta;',
             ]),
             (337, [
                 '            etcd_client = std::make_unique<sniffer::EtcdClient>(lectura_etcd.config, "sniffer");',
             ], [
                 '            etcd_client = std::make_unique<sniffer::EtcdClient>(lectura_etcd.config, "sniffer", config_path);',
             ]),
             (669, [
                 '        ring_consumer_ptr = new sniffer::RingBufferConsumer(sniffer_config, fast_detector_config);',
             ], [
                 '        ring_consumer_ptr = new sniffer::RingBufferConsumer(sniffer_config, config_path, fast_detector_config);',
             ]),
         ]},
        {"f": 'sniffer/src/userspace/main_libpcap.cpp', "antes": '5cb2b626e6c579a67c5880dc84e10ed8346818fe5f44c02442993a6235664d95', "despues": '58a5f6f4547a7c632dbbc2fc24df13ee292863d10c473cf35a27e9c9655e674f',
         "trozos": [
             (4, [
             ], [
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
             ]),
             (21, [
             ], [
                 '#include <optional>',
             ]),
             (215, [
                 '    std::string config_path = "/etc/ml-defender/sniffer/sniffer-libpcap.json";',
                 '    for (int i = 1; i < argc - 1; ++i) {',
             ], [
                 '    // [RUTA-CONFIG-D357] la misma regla que los dem\xe1s componentes (argus/ruta_config.hpp); un -c sin ruta detr\xe1s es un',
                 '    // error (antes se ignoraba y arrancaba con el defecto)',
                 '    std::optional<std::string> arg_config;',
                 '    for (int i = 1; i < argc; ++i) {',
             ]),
             (218, [
                 '            config_path = argv[i + 1];',
             ], [
                 '            arg_config = i + 1 < argc ? argv[++i] : "";',
             ]),
             (221, [
                 '    std::cout << "\U0001f4c4 Config: " << config_path << "\\n";',
             ], [
                 '    const auto ruta = argus::ruta_config::resolver("sniffer-libpcap", arg_config, argus::ruta_config::kSnifferLibpcap,',
                 '                                                   std::cout);',
                 '    if (!ruta) return 1;',
                 '    const std::string config_path = *ruta;',
             ]),
         ]},
        {"f": 'sniffer/src/userspace/ring_consumer.cpp', "antes": '3fd163970c70a73096c4517a7d503b785fbfb49aed66e7d7ee3d4371c5ef96b5', "despues": 'a676b07a34ae0480b971cb78362bb927809757008c2a4a72503da5e554f3a02a',
         "trozos": [
             (96, [
             ], [
                 '    const std::string& ruta_config,',
             ]),
             (98, [
             ], [
                 '    , ruta_config_(ruta_config)',
             ]),
             (387, [
                 '            seed_client_ = std::make_unique<ml_defender::SeedClient>(',
                 '                "/etc/ml-defender/sniffer/sniffer.json");',
             ], [
                 '            seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_config_);  // [RUTA-CONFIG-D357]',
             ]),
         ]},
    ],
    4: [
        {"f": 'tools/CMakeLists.txt', "antes": '2fd5a62057d35f2a1c97de4dfe1c85a5a166e267ce98bfc59ccc168dc58c1995', "despues": '71782e91ce5c3e551114c3253dd4d12348906a70a63f68d929b6a454f46c08c3',
         "trozos": [
             (149, [
             ], [
                 '        ${CMAKE_CURRENT_SOURCE_DIR}/../common/include  # argus/ruta_config.hpp [RUTA-CONFIG-D357]',
             ]),
             (189, [
             ], [
                 '        ${CMAKE_CURRENT_SOURCE_DIR}/../common/include  # argus/ruta_config.hpp [RUTA-CONFIG-D357]',
             ]),
         ]},
        {"f": 'tools/synthetic_ml_output_injector.cpp', "antes": '9b6a89f7d841bde842951d458e54170d73681947f295ea35919bd9340d2a1356', "despues": '691e313863b56ea86ac3eb3fecf9496f17e46c12798b6c0baa346f3213bfa005',
         "trozos": [
             (29, [
             ], [
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
             ]),
             (127, [
                 '        const std::string ruta_json = "/etc/ml-defender/ml-detector/ml_detector_config.json";',
             ], [
                 '        const std::string ruta_json = argus::ruta_config::kMlDetector;  // [RUTA-CONFIG-D357] la del componente al que sustituye',
             ]),
             (167, [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(',
                 '            "/etc/ml-defender/ml-detector/ml_detector_config.json");',
             ], [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_json);  // [RUTA-CONFIG-D357]',
             ]),
         ]},
        {"f": 'tools/synthetic_sniffer_injector.cpp', "antes": '4d74782adeea70661d84d9c509c11dfc871b4c941760d2061858b94359e9e4ea', "despues": '83cec991d5f9eebf30ca56fee207f2bbd5b5720f0b5628c8ac37ab04e42ee298',
         "trozos": [
             (31, [
             ], [
                 '#include "argus/ruta_config.hpp"  // [RUTA-CONFIG-D357]',
             ]),
             (543, [
                 '        const std::string ruta_json = "/etc/ml-defender/sniffer/sniffer.json";',
             ], [
                 '        const std::string ruta_json = argus::ruta_config::kSniffer;  // [RUTA-CONFIG-D357] la del componente al que sustituye',
             ]),
             (581, [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(',
                 '            "/etc/ml-defender/sniffer/sniffer.json");',
             ], [
                 '        seed_client_ = std::make_unique<ml_defender::SeedClient>(ruta_json);  // [RUTA-CONFIG-D357]',
             ]),
         ]},
    ],
    5: [
        {"f": 'Makefile', "antes": 'a6bbc1fd7b1c640569b3a7a2d608932d81fc2b8f4d7aed93ac7cbd27a73824b7', "despues": 'ad5ecc92edf1f8b416a8936b6db8e227abe9101c6f7da306bea3bf8fdabb4fee',
         "trozos": [
             (605, [
                 'SNIFFER_CFG := ../config/sniffer.json',
             ], [
                 '# [RUTA-CONFIG-D357] el JSON de cada componente, siempre con -c; lo comprueba test-ruta-config',
                 'SNIFFER_CFG := /etc/ml-defender/sniffer/sniffer.json',
                 'SNIFFER_LIBPCAP_CFG := /etc/ml-defender/sniffer/sniffer-libpcap.json',
                 'ML_DETECTOR_CFG := /etc/ml-defender/ml-detector/ml_detector_config.json',
             ]),
             (630, [
                 '\t   sudo env LD_LIBRARY_PATH=/usr/local/lib ./sniffer -c /vagrant/sniffer/config/sniffer.json \\',
             ], [
                 '\t   sudo env LD_LIBRARY_PATH=/usr/local/lib ./sniffer -c $(SNIFFER_CFG) \\',
             ]),
             (658, [
                 '\t   -c /etc/ml-defender/sniffer/sniffer-libpcap.json \\',
             ], [
                 '\t   -c $(SNIFFER_LIBPCAP_CFG) \\',
             ]),
             (688, [
                 '\t@vagrant ssh -c "tmux new-session -d -s ml-detector \'mkdir -p $(dir $(ML_DETECTOR_LOG)) && cd $(ML_DETECTOR_BUILD_DIR) && export LD_LIBRARY_PATH=/usr/local/lib:$$LD_LIBRARY_PATH && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector $(if $(VERBOSE),--verbose,) $(if $(FORCE_ALL_HEADS),--force-all-heads,) >> $(ML_DETECTOR_LOG) 2>&1\'"',
             ], [
                 '\t@vagrant ssh -c "tmux new-session -d -s ml-detector \'mkdir -p $(dir $(ML_DETECTOR_LOG)) && cd $(ML_DETECTOR_BUILD_DIR) && export LD_LIBRARY_PATH=/usr/local/lib:$$LD_LIBRARY_PATH && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c $(ML_DETECTOR_CFG) $(if $(VERBOSE),--verbose,) $(if $(FORCE_ALL_HEADS),--force-all-heads,) >> $(ML_DETECTOR_LOG) 2>&1\'"',
             ]),
             (1044, [
             ], [
                 '# [RUTA-CONFIG-D357] test-ruta-config (Mac, sin VMs ni red): lo mismo para el sniffer (sus dos variantes) y ml-detector:',
                 '# las rutas de sus JSON, solo en common/include/argus/ruta_config.hpp, y todo arranque de un fichero trackeado (Makefile,',
                 '# Vagrantfile, *.service, *.sh, tambi\xe9n los que no pasan -c) con el -c de su componente. Tambi\xe9n contra copias rotas.',
                 '.PHONY: test-ruta-config',
                 'test-ruta-config:',
                 '\t@python3 scripts/testing/test_ruta_config.py',
                 '',
             ]),
             (1378, [
             ], [
                 '\t@$(EMECAS_PASO) test-ruta-config -- $(MAKE) test-ruta-config',
             ]),
             (2253, [
                 '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && sudo ./sniffer -c /vagrant/sniffer/config/sniffer.json"',
             ], [
                 '\t@vagrant ssh -c "cd $(SNIFFER_BUILD_DIR) && sudo ./sniffer -c $(SNIFFER_CFG)"',
             ]),
             (2257, [
                 '\t@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && ./ml-detector -c /vagrant/ml-detector/config/ml_detector_config.json"',
             ], [
                 '\t@# [RUTA-CONFIG-D357] con sudo, como ml-detector-start: seed.bin es 0400 de root',
                 '\t@vagrant ssh -c "cd $(ML_DETECTOR_BUILD_DIR) && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c $(ML_DETECTOR_CFG)"',
             ]),
             (2287, [
                 '\t-@vagrant ssh -c "pkill -9 -f ml-detector" 2>/dev/null || true',
             ], [
                 '\t-@vagrant ssh -c "sudo pkill -9 -f ml-detector" 2>/dev/null || true',
             ]),
             (2756, [
                 "\t\ttimeout 300 ./sniffer -c /vagrant/sniffer/config/sniffer.json > /vagrant/tsan-reports/day48/sniffer-integration.log 2>&1 &' || true",
             ], [
                 "\t\ttimeout 300 ./sniffer -c $(SNIFFER_CFG) > /vagrant/tsan-reports/day48/sniffer-integration.log 2>&1 &' || true",
             ]),
             (2760, [
                 "\t\ttimeout 300 ./ml-detector --config /vagrant/ml-detector/config/detector.json > /vagrant/tsan-reports/day48/ml-detector-integration.log 2>&1 &' || true",
             ], [
                 "\t\ttimeout 300 ./ml-detector -c $(ML_DETECTOR_CFG) > /vagrant/tsan-reports/day48/ml-detector-integration.log 2>&1 &' || true",
             ]),
             (3485, [
                 '\t   ./sniffer -c /vagrant/sniffer/config/sniffer.json \\',
             ], [
                 '\t   ./sniffer -c $(SNIFFER_CFG) \\',
             ]),
         ]},
        {"f": 'Vagrantfile', "antes": '44ff198e6fc869508a5547be4eb5a726573d7b292297f38840f46a4815322005', "despues": '2f4b6b5b5ff5e640fcb80253315dfdf5b3682757bd4a6096cc75f1a2d9af55f9',
         "trozos": [
             (581, [
                 "alias run-detector='cd /vagrant/ml-detector/build && ./ml-detector -c ../config/ml_detector_config.json'",
                 "alias run-sniffer='cd /vagrant/sniffer/build && sudo ./sniffer -c ../config/sniffer.json'",
             ], [
                 "alias run-detector='cd /vagrant/ml-detector/build && sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json'",
                 "alias run-sniffer='cd /vagrant/sniffer/build && sudo ./sniffer -c /etc/ml-defender/sniffer/sniffer.json'",
             ]),
             (584, [
                 "alias kill-lab='sudo pkill -9 firewall-acl-agent; pkill -9 ml-detector; sudo pkill -9 sniffer'",
             ], [
                 "alias kill-lab='sudo pkill -9 firewall-acl-agent; sudo pkill -9 ml-detector; sudo pkill -9 sniffer'",
             ]),
         ]},
        {"f": 'etcd-server/config/ml-defender-ml-detector.service', "antes": '6f377eef72617220be503b58082ec143fc3283f9993be0c589f2ea2121b5735f', "despues": '600e594370f6bf8638fdc6accd646a8061cebb7f22ddb90696f6d570c87869ee',
         "trozos": [
             (22, [
                 'ExecStart=/vagrant/ml-detector/build-active/ml-detector',
             ], [
                 'ExecStart=/vagrant/ml-detector/build-active/ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json',
             ]),
         ]},
        {"f": 'etcd-server/config/ml-defender-sniffer.service', "antes": '4c406da2185869ca2b0f5d7c6b92b381f7b26641cd589f89ec17f02bc9836901', "despues": '0cc6e86da9bd9a3233eb5bdabc60d1317984da150d71b3177c411d3e287d0b07',
         "trozos": [
             (23, [
                 'ExecStart=/vagrant/sniffer/build-active/sniffer -c ../config/sniffer.json',
             ], [
                 'ExecStart=/vagrant/sniffer/build-active/sniffer -c /etc/ml-defender/sniffer/sniffer.json',
             ]),
         ]},
        {"f": 'etcd-server/config/ml-detector.service', "antes": '08dd62c11a8d2724f14c774ed8d5d54acb90a69aff25781a7362583193946dbd', "despues": '8caeb3dd5d1a601449302ad3037e91f7846cd9242b9326d26fbd410bee57010c',
         "trozos": [
             (32, [
                 'ExecStart=/opt/ml-defender/bin/ml-detector -c /etc/ml-defender/ml_detector_config.json',
             ], [
                 'ExecStart=/opt/ml-defender/bin/ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json',
             ]),
         ]},
        {"f": 'etcd-server/config/sniffer.service', "antes": 'aebc95872c84559067888ecc627412728feb9c811f4444cf1b23b66150d3a95e', "despues": '26dcd1d14e4647ec42e0b35dfd414ed18d5a2efece8cd9c9ceaacd1c23b66a8e',
         "trozos": [
             (32, [
                 'ExecStart=/opt/ml-defender/bin/sniffer -c /etc/ml-defender/sniffer.json',
             ], [
                 'ExecStart=/opt/ml-defender/bin/sniffer -c /etc/ml-defender/sniffer/sniffer.json',
             ]),
         ]},
        {"f": 'scripts/gateway/defender/start_gateway_test.sh', "antes": 'e5026409d47ab8e06ee7f841163c2fb55b1ddf01bdd032a3e822c3c39579997e', "despues": '24c6a1a12eaac9287e722023952ca7708adfa724d0c3c00afa33350587cd2287',
         "trozos": [
             (28, [
                 'CONFIG_FILE="/vagrant/sniffer/config/sniffer.json"',
             ], [
                 'CONFIG_FILE="/etc/ml-defender/sniffer/sniffer.json"',
             ]),
             (47, [
                 'echo "   Config: /vagrant/sniffer/config/sniffer.json"',
             ], [
                 'echo "   Config: /etc/ml-defender/sniffer/sniffer.json"',
             ]),
             (51, [
                 'sudo ./sniffer -c config/sniffer.json > /tmp/sniffer_output.log 2>&1 &',
             ], [
                 'sudo ./sniffer -c /etc/ml-defender/sniffer/sniffer.json > /tmp/sniffer_output.log 2>&1 &',
             ]),
         ]},
        {"f": 'scripts/restart_ml_defender.sh', "antes": 'fb9106bd924bc6aff88ab2875f82a1ee331a66d49eaf563be107c3db99f31187', "despues": '228eacac79ea2403881f25e386df3727043ec36cc2ee0a9244c32ce7b46bcc15',
         "trozos": [
             (25, [
                 'nohup ./ml-detector --config ../config/ml_detector_config.json >> /vagrant/logs/lab/detector.log 2>&1 &',
             ], [
                 'nohup ./ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json >> /vagrant/logs/lab/detector.log 2>&1 &',
             ]),
         ]},
        {"f": 'scripts/run_lab_dev.sh', "antes": '8a7f31fadec436ba60109f7071ea41ff59275dff8807a28a28d0717d51991c5c', "despues": 'c02a310bc57b433fa0c89d0df6aba0b4cc3b406bf6c7112c4dbe7de815e34dbf',
         "trozos": [
             (51, [
                 'pkill -9 ml-detector 2>/dev/null || true',
             ], [
                 'sudo pkill -9 ml-detector 2>/dev/null || true',
             ]),
             (117, [
                 './ml-detector -c ../config/ml_detector_config.json \\',
             ], [
                 'sudo env LD_LIBRARY_PATH=/usr/local/lib ./ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json \\',
             ]),
             (158, [
                 'sudo ./sniffer -c ../config/sniffer.json \\',
             ], [
                 'sudo ./sniffer -c /etc/ml-defender/sniffer/sniffer.json \\',
             ]),
         ]},
        {"f": 'scripts/stress/stress_test_8h.sh', "antes": '53ad3bf248f6f3ec8957e5b0276e9eca210b269a06eb44477e1b51a6f42ac894', "despues": 'e91d2f42bdca69cdb87d24b1313acc783af4cea662dfa7dcd60df40b5b317e99',
         "trozos": [
             (18, [
                 'SNIFFER_BIN="./sniffer"',
                 'SNIFFER_CONFIG="config/sniffer.json"',
             ], [
             ]),
             (22, [
                 'ML_DETECTOR_BIN="./ml-detector"',
                 'ML_DETECTOR_CONFIG="../config/ml_detector_config.json"',
             ], [
             ]),
             (70, [
                 '${ML_DETECTOR_BIN} -c ${ML_DETECTOR_CONFIG} > "${LOGS_DIR}/ml_detector.log" 2>&1 &',
             ], [
                 './ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json > "${LOGS_DIR}/ml_detector.log" 2>&1 &',
             ]),
             (88, [
                 'sudo ${SNIFFER_BIN} -c ${SNIFFER_CONFIG} > "${LOGS_DIR}/sniffer.log" 2>&1 &',
             ], [
                 'sudo ./sniffer -c /etc/ml-defender/sniffer/sniffer.json > "${LOGS_DIR}/sniffer.log" 2>&1 &',
             ]),
         ]},
        {"f": 'scripts/testing/test_ruta_config.py', "antes": None, "despues": '200a9e2a8483cfcf94fe766affdfc64be8c8b4e214507b63789049a946ab0c74',
         "texto": [
             '#!/usr/bin/env python3',
             '"""scripts/testing/test_ruta_config.py \u2014 [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, parte c2: el sniffer (eBPF y',
             'libpcap) y ml-detector arrancan con el JSON de -c y nada lo contradice por detr\xe1s. Mac, sin VMs ni red; solo lee.',
             '',
             ' (1) Las rutas de sus JSON aparecen una vez cada una en common/include/argus/ruta_config.hpp y ninguna en su c\xf3digo ni en',
             '     los inyectores de tools/ (tampoco la relativa ../config/\u2026).',
             ' (2) Todo arranque de uno de los tres binarios en un fichero trackeado que lanza procesos (Makefile, *.mk, Vagrantfile,',
             '     *.service, *.sh) lleva -c con la ruta de su componente, o la variable del Makefile que la vale. Busca en todo el',
             '     repo, no en una lista: un arranque nuevo entra solo. Un arranque SIN -c es un fallo: sin -c, solo a mano, para una',
             '     prueba r\xe1pida (decisi\xf3n de Alonso DAY357).',
             ' (3) Son al menos MINIMO arranques: si un cambio de formato los esconde, el test lo dice.',
             '',
             'Mira solo los ficheros trackeados (git ls-files) con el contenido del disco (lecci\xf3n DAY356). Cada comprobaci\xf3n se prueba',
             'tambi\xe9n contra copias rotas a prop\xf3sito, en memoria. Las l\xedneas se leen una vez: coste lineal.',
             '"""',
             'import os',
             'import re',
             'import subprocess',
             'import sys',
             '',
             'RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))',
             'HPP = "common/include/argus/ruta_config.hpp"',
             'CFG = {',
             '    "sniffer": "/etc/ml-defender/sniffer/sniffer.json",',
             '    "sniffer-libpcap": "/etc/ml-defender/sniffer/sniffer-libpcap.json",',
             '    "ml-detector": "/etc/ml-defender/ml-detector/ml_detector_config.json",',
             '}',
             'VARIABLE = {"sniffer": "SNIFFER_CFG", "sniffer-libpcap": "SNIFFER_LIBPCAP_CFG", "ml-detector": "ML_DETECTOR_CFG"}',
             'MINIMO = 26',
             'CODIGO = re.compile(r"^(sniffer/(src|include)/|ml-detector/(src|include)/|tools/synthetic_[a-z_]+\\.cpp$)")',
             'LANZADOR = re.compile(r"(^|/)(Makefile|Vagrantfile|[^/]+\\.mk|[^/]+\\.service|[^/]+\\.sh)$")',
             '# copias viejas y la web generada: nada las ejecuta',
             'FUERA = re.compile(r"^(docs|site)/|^scripts/archive_")',
             'RELATIVA = re.compile(r"\\.\\./config/(sniffer(-libpcap)?|ml_detector_config)\\.json")',
             '# el binario, con su carpeta delante, en posici\xf3n de orden; detr\xe1s, sus argumentos hasta el fin de la orden',
             'ARRANQUE = re.compile(',
             '    r"(?:(?P<antes>^\\s*|[;&|(\'\\"]\\s*|ExecStart=|\\b(?:sudo|nohup|exec|env|then|do)\\s+(?:-E\\s+)?(?:nohup\\s+)?"',
             '    r"|\\b[A-Z_]+=[^\\s$(]*\\s+|\\btimeout\\s+\\d+\\s+)"',
             '    r")(?P<ruta>(?:\\./|/)(?:[\\w.$()-]+/)*)(?P<bin>sniffer-libpcap|sniffer|ml-detector)(?=[\\s\'\\";]|$)(?P<args>[^;|&>\'\\"]*)")',
             'DASH_C = re.compile(r"(?:^|\\s)(?:-c|--config)(?:\\s+|=)(\\S+)")',
             '',
             '',
             'def leer_repo():',
             '    nombres = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, check=True, capture_output=True).stdout',
             '    ficheros = {}',
             '    for crudo in nombres.split(b"\\0"):',
             '        f = crudo.decode("utf-8", "surrogateescape")',
             '        if f == HPP or ((CODIGO.search(f) or LANZADOR.search(f)) and not FUERA.search(f)):',
             '            p = os.path.join(RAIZ, f)',
             '            if os.path.isfile(p):',
             '                with open(p, encoding="utf-8", errors="replace") as d:',
             '                    ficheros[f] = d.read()',
             '    return ficheros',
             '',
             '',
             'def ordenes(texto):',
             '    """(n\xfamero de l\xednea, orden) con las continuaciones unidas; sin comentarios ni lo que solo se imprime."""',
             '    inicio, acum = 0, []',
             '    for n, linea in enumerate(texto.split("\\n"), 1):',
             '        if not acum:',
             '            inicio = n',
             '        if linea.endswith("\\\\"):',
             '            acum.append(linea[:-1])',
             '            continue',
             '        acum.append(linea)',
             '        orden = " ".join(acum)',
             '        acum = []',
             '        if not re.match(r"\\s*(#|@?echo\\b)", orden):',
             '            yield inicio, orden',
             '',
             '',
             'def arranques(ficheros):',
             '    for f in sorted(ficheros):',
             '        if not LANZADOR.search(f):',
             '            continue',
             '        for n, orden in ordenes(ficheros[f]):',
             '            for m in ARRANQUE.finditer(orden):',
             '                i, j = m.start("ruta"), m.end("bin")',
             '                if i and orden[i - 1] in "\'\\"" and orden[j:j + 1] == orden[i - 1]:',
             '                    continue  # la ruta entera entre comillas es un dato (un mapa, un test -f), no un arranque',
             '                if re.match(r"\\s+--help\\b", m.group("args")):',
             '                    continue',
             '                c = DASH_C.search(m.group("args"))',
             '                # \xab$(if \u2026)\xbb del Makefile corta los argumentos detr\xe1s del -c: el -c va siempre delante',
             '                yield f, n, m.group("bin"), c.group(1) if c else None',
             '',
             '',
             'def comprobar(ficheros):',
             '    """lista de fallos y n\xfamero de arranques."""',
             '    fallos = []',
             '    hpp = ficheros.get(HPP, "")',
             '    for b, ruta in CFG.items():',
             '        n = hpp.count(\'"%s"\' % ruta)',
             '        if n != 1:',
             '            fallos.append("(1) %s: %d veces en %s" % (ruta, n, HPP))',
             '    for f in sorted(ficheros):',
             '        if not CODIGO.search(f):',
             '            continue',
             '        for n, linea in enumerate(ficheros[f].split("\\n"), 1):',
             '            if any(r in linea for r in CFG.values()) or RELATIVA.search(linea):',
             '                fallos.append("(1) ruta a mano en %s:%d" % (f, n))',
             '    for b, v in VARIABLE.items():',
             '        if len(re.findall(r"(?m)^%s := %s$" % (v, re.escape(CFG[b])), ficheros.get("Makefile", ""))) != 1:',
             '            fallos.append("(2) Makefile: %s no vale %s" % (v, CFG[b]))',
             '    total = 0',
             '    for f, n, b, c in arranques(ficheros):',
             '        total += 1',
             '        buenos = {CFG[b]} | ({"$(%s)" % VARIABLE[b]} if f == "Makefile" else set())',
             '        if c is None:',
             '            fallos.append("(2) %s:%d arranca %s sin -c" % (f, n, b))',
             '        elif c not in buenos:',
             '            fallos.append("(2) %s:%d arranca %s con -c %s" % (f, n, b, c))',
             '    if total < MINIMO:',
             '        fallos.append("(3) %d arranques, menos de %d" % (total, MINIMO))',
             '    return fallos, total',
             '',
             '',
             'def main():',
             '    repo = leer_repo()',
             '    mal = 0',
             '    fallos, total = comprobar(repo)',
             '    if fallos:',
             '        mal += 1',
             '        print("\u274c el repo:")',
             '        for x in fallos:',
             '            print("    " + x)',
             '    else:',
             '        print("\u2705 el repo: rutas solo en %s y %d arranques con su -c" % (HPP, total))',
             '    if "-v" in sys.argv:',
             '        for f, n, b, c in arranques(repo):',
             '            print("    %s:%d %s -c %s" % (f, n, b, c))',
             '',
             '    S, M = CFG["sniffer"], CFG["ml-detector"]',
             '    # nombre, fichero, texto, sustituto, lo que tiene que decir el fallo',
             '    rotas = [',
             '        ("seed_sniffer_a_mano", "sniffer/src/userspace/ring_consumer.cpp", "SeedClient>(ruta_config_)", \'SeedClient>("%s")\' % S, "(1) ruta a mano"),',
             '        ("seed_ml_a_mano", "ml-detector/src/zmq_handler.cpp", "SeedClient>(ruta_config)", \'SeedClient>("%s")\' % M, "(1) ruta a mano"),',
             '        ("etcd_ml_a_mano", "ml-detector/src/etcd_client.cpp", "config_path = ruta_config", \'config_path = "%s"\' % M, "(1) ruta a mano"),',
             '        ("defecto_relativo", "ml-detector/src/main.cpp", "argus::ruta_config::kMlDetector, std::cout", \'"../config/ml_detector_config.json", std::cout\', "(1) ruta a mano"),',
             '        ("inyector_a_mano", "tools/synthetic_sniffer_injector.cpp", "SeedClient>(ruta_json)", \'SeedClient>("%s")\' % S, "(1) ruta a mano"),',
             '        ("constante_cambiada", HPP, \'"%s"\' % S, \'"/etc/ml-defender/sniffer.json"\', "(1) " + S),',
             '        ("variable_cambiada", "Makefile", "ML_DETECTOR_CFG := " + M, "ML_DETECTOR_CFG := ../config/ml_detector_config.json", "ML_DETECTOR_CFG no vale"),',
             '        ("tmux_sin_c", "Makefile", "./ml-detector -c $(ML_DETECTOR_CFG) $(if", "./ml-detector $(if", "arranca ml-detector sin -c"),',
             '        ("run_sniffer_vagrant", "Makefile", "sudo ./sniffer -c $(SNIFFER_CFG)", "sudo ./sniffer -c /vagrant/sniffer/config/sniffer.json", "con -c /vagrant/"),',
             '        ("json_de_otro", "Makefile", "-c $(SNIFFER_LIBPCAP_CFG)", "-c $(SNIFFER_CFG)", "arranca sniffer-libpcap con -c $(SNIFFER_CFG)"),',
             '        ("unidad_sin_c", "etcd-server/config/ml-defender-ml-detector.service", " -c " + M, "", "arranca ml-detector sin -c"),',
             '        ("unidad_opt", "etcd-server/config/sniffer.service", "-c " + S, "-c /etc/ml-defender/sniffer.json", "con -c /etc/ml-defender/sniffer.json"),',
             '        ("alias_relativo", "Vagrantfile", "./sniffer -c " + S, "./sniffer -c ../config/sniffer.json", "con -c ../config/"),',
             '        ("script_config_igual", "scripts/run_lab_dev.sh", "./sniffer -c " + S, "./sniffer --config=../config/sniffer.json", "con -c ../config/"),',
             '    ]',
             '    for nombre, f, a, b, dice in rotas:',
             '        antes = repo.get(f, "")',
             '        if a not in antes:',
             '            mal += 1',
             '            print("\u274c variante %s: no encuentro en %s lo que rompe" % (nombre, f))',
             '            continue',
             '        copia = dict(repo)',
             '        copia[f] = antes.replace(a, b, 1)',
             '        nuevos = [x for x in comprobar(copia)[0] if x not in fallos]',
             '        if any(dice in x for x in nuevos):',
             '            print("\u2705 variante %s: %s" % (nombre, next(x for x in nuevos if dice in x)))',
             '        else:',
             '            mal += 1',
             '            print("\u274c variante %s: no cay\xf3 por lo suyo (%s)" % (nombre, nuevos or "la dio por buena"))',
             '    # un arranque nuevo en un fichero que el test no conoce',
             '    copia = dict(repo)',
             '    copia["scripts/nuevo.sh"] = "cd /vagrant/sniffer/build && sudo ./sniffer > /tmp/x.log 2>&1 &\\n"',
             '    if any("scripts/nuevo.sh:1 arranca sniffer sin -c" in x for x in comprobar(copia)[0]):',
             '        print("\u2705 variante arranque_nuevo: lo encuentra sin estar en ninguna lista")',
             '    else:',
             '        mal += 1',
             '        print("\u274c variante arranque_nuevo: no lo ve")',
             '    # los arranques escondidos bajan del m\xednimo',
             '    copia = {f: (t if not LANZADOR.search(f) or f == "Makefile" else "") for f, t in repo.items()}',
             '    if any(x.startswith("(3)") for x in comprobar(copia)[0]):',
             '        print("\u2705 variante arranques_escondidos: cae por el m\xednimo")',
             '    else:',
             '        mal += 1',
             '        print("\u274c variante arranques_escondidos: la dio por buena")',
             '    print("\\n[RUTA-CONFIG] " + ("PASA" if not mal else "FALLA: %d" % mal))',
             '    return 1 if mal else 0',
             '',
             '',
             'if __name__ == "__main__":',
             '    sys.exit(main())',
             '',
         ]},
        {"f": 'scripts/tsan-integration-test.sh', "antes": '6d3e65247353b120eeeb8bc4cf5dc5d4ef03fe9c368b6a915d9cfb504c575077', "despues": '1fe001219d5c1666fa475ab917898253a300a5dad7515be4dc5df3cf1cd2e5c1',
         "trozos": [
             (26, [
                 '    nohup ./ml-detector --config ../config/ml_detector_config.json > "$TSAN_DIR/ml-detector-integration.log" 2>&1 &',
             ], [
                 '    nohup ./ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json > "$TSAN_DIR/ml-detector-integration.log" 2>&1 &',
             ]),
             (32, [
                 '    sudo -E nohup ./sniffer -c ../config/sniffer.json > "$TSAN_DIR/sniffer-integration.log" 2>&1 &',
             ], [
                 '    sudo -E nohup ./sniffer -c /etc/ml-defender/sniffer/sniffer.json > "$TSAN_DIR/sniffer-integration.log" 2>&1 &',
             ]),
         ]},
        {"f": 'scripts/tsan/run_tsan_test.sh', "antes": '7e53542c12842c627c7ecc630d9bddbb2699e48c6f5327165c9852cd7772b2bc', "despues": 'a6f51714dd8967b507e0581c12cfae208a9aa4b06d5f6c0575646e5b34cfadda',
         "trozos": [
             (38, [
                 './build/ml-detector config/ml_detector_config.json 2>&1 | tee -a "$TSAN_LOG" &',
             ], [
                 './build/ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json 2>&1 | tee -a "$TSAN_LOG" &',
             ]),
         ]},
        {"f": 'scripts/tsan/tsan_investigation_inside_vm.sh', "antes": '4e4c3c9726a2e4a2a6fefca7afdca3d291d8ad8eea0f58ccb85f49573eb08071', "despues": 'd6d26537f0047fce298d0c97ff7c295b8810dc1fb33f16785307c0c112539905',
         "trozos": [
             (181, [
                 './build/ml-detector config/ml_detector_config.json 2>&1 | tee -a "$TSAN_LOG" &',
             ], [
                 './build/ml-detector -c /etc/ml-defender/ml-detector/ml_detector_config.json 2>&1 | tee -a "$TSAN_LOG" &',
             ]),
         ]},
        {"f": 'scripts/validate-eth2.sh', "antes": '92fc09eea835e2d4914fc976a43b4d4e7ba3b72d725732e0ec5b2c8c41e89c44', "despues": '7cca1dbc3bdfdd26a9e1ced6ea949aab06004be90fa4d5f6bb9ee234a345d0de',
         "trozos": [
             (174, [
                 '    if timeout 2 sudo /vagrant/sniffer/build/sniffer --verbose 2>&1 | grep -q "eth2\\|Listening"; then',
             ], [
                 '    if timeout 2 sudo /vagrant/sniffer/build/sniffer -c /etc/ml-defender/sniffer/sniffer.json --verbose 2>&1 | grep -q "eth2\\|Listening"; then',
             ]),
         ]},
        {"f": 'sniffer/scripts/testing/start_sniffer_test.sh', "antes": '290f684e44484dd9f8c030ac9bced6816bbf242ac1c3c1416e787d804e9a8e4b', "despues": 'ba83d96c09dd06e9836463af527e3b8285271f3e8f4e1afa5064db625007ffef',
         "trozos": [
             (15, [
                 'sudo nohup ./sniffer -c ../config/sniffer.json -i eth0 -vv \\',
             ], [
                 'sudo nohup ./sniffer -c /etc/ml-defender/sniffer/sniffer.json -i eth0 -vv \\',
             ]),
         ]},
    ],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("1", "2", "3", "4", "5"):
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
