#!/usr/bin/env python3
# d364_fw_check_2_opcion.py - firewall-acl-agent --check-config y su test [CONFIG-CHECK-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "firewall-acl-agent/CMakeLists.txt",
"partida": "a590bdb92720583de693e7a0283971ae8aa23d17f403dfa9d0187d83462a48aa",
"llegada": "3927f358de7dfe0ea2c097432e82235bf348786df533009fe5baa7a28264862d",
"anclas": [
[
"        src/core/batch_processor.cpp\n        src/core/config_loader.cpp\n        src/core/etcd_client.cpp\n        src/core/autonomy_reactor.cpp\n",
"        src/core/batch_processor.cpp\n        src/core/config_loader.cpp\n        src/core/comprobar_config.cpp    # [CONFIG-CHECK-D364] --check-config\n        src/core/etcd_client.cpp\n        src/core/autonomy_reactor.cpp\n"
],
[
"    add_test(NAME test_config_arranque COMMAND test_config_arranque)\n\n# \u2500\u2500 Test A: Autonomy E2E DAY 156 \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\nadd_executable(test_autonomy_e2e\n",
"    add_test(NAME test_config_arranque COMMAND test_config_arranque)\n\n    # test_config_check - DAY364 [CONFIG-CHECK-D364] firewall-acl-agent --check-config: el cargador, el isolate.json y el\n    # bloque etcd de verdad, y la l\u00ednea [CONFIG-CHECK] de common/include/argus/config_check.hpp. Sin root\n    add_executable(test_config_check\n            tests/unit/test_config_check.cpp\n    )\n    target_compile_definitions(test_config_check PRIVATE\n            ARGUS_ISOLATE_JSON=\"${CMAKE_CURRENT_SOURCE_DIR}/../tools/argus-network-isolate/config/isolate.json\"\n            FIREWALL_JSON=\"${CMAKE_CURRENT_SOURCE_DIR}/config/firewall.json\")\n    target_link_libraries(test_config_check PRIVATE firewall_core)\n    add_test(NAME test_config_check COMMAND test_config_check)\n\n# \u2500\u2500 Test A: Autonomy E2E DAY 156 \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\nadd_executable(test_autonomy_e2e\n"
]
]
},
{
"ruta": "firewall-acl-agent/apply_fixes.sh",
"partida": "47a9dedaf2f501e976bf05bde98d3bdecfad1a822fae94adbf5069869f28f20d",
"llegada": "eb4084707ec80bf1c969dee4e55d18c5d32b122b080d38a2d174e232dea4f0c0",
"anclas": [
[
"echo \"\"\necho -e \"${BLUE}2. Probar la configuraci\u00f3n:${NC}\"\necho \"   sudo ./firewall-acl-agent --test-config -c ../config/firewall.json\"\necho \"\"\necho -e \"${BLUE}3. Ejecutar el agente:${NC}\"\n",
"echo \"\"\necho -e \"${BLUE}2. Probar la configuraci\u00f3n:${NC}\"\necho \"   sudo ./firewall-acl-agent --check-config -c ../config/firewall.json\"\necho \"\"\necho -e \"${BLUE}3. Ejecutar el agente:${NC}\"\n"
]
]
},
{
"ruta": "firewall-acl-agent/include/firewall/comprobar_config.hpp",
"partida": null,
"llegada": "c9106e7541ffd134ba85e5ebcdbd637900265dd4706217732952fabc7368fce7",
"contenido": "// firewall-acl-agent/include/firewall/comprobar_config.hpp \u2014 [CONFIG-CHECK-D364] firewall-acl-agent --check-config\n// [-c RUTA]: lee el JSON con el cargador de verdad (ConfigLoader) y el bloque etcd con su lector\n// (etcd_client::leer_bloque_etcd), sin arrancar nada (ni log, ni plugins, ni etcd, ni autonom\u00eda, ni ipset, ni iptables), y\n// sale con 0 si se puede desplegar. La regla y la l\u00ednea final, en common/include/argus/config_check.hpp (las mismas que el\n// sniffer y el ml-detector).\n//\n// El firewall lee adem\u00e1s el isolate.json al que apunta irp.isolate_json: sus campos (isolate.*) cuentan igual, porque al\n// arrancar cuentan en el mismo [CONFIG-RESUMEN]. Se valida la pareja que se va a aplicar, as\u00ed que isolate.json tiene que\n// estar en su sitio antes de validar el firewall.json.\n#pragma once\n\n#include <ostream>\n#include <string>\n\n#include \"argus/config_check.hpp\"\n#include \"firewall/config_loader.hpp\"\n\nnamespace mldefender::firewall::comprobar_config {\n\n// El registro del cargador escribe en std::cout; `log` recibe las l\u00edneas del bloque etcd. No escribe la l\u00ednea final.\n// Acepta cualquier ruta, tambi\u00e9n relativa: Ansible valida el temporal antes de escribirlo en /etc/ml-defender/.\n// prefijo_isolate: ver ConfigLoader::load_from_file (solo lo cambian los tests).\n::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log,\n                                           const std::string& prefijo_isolate = kPrefijoConfig);\n\n// comprobar + la l\u00ednea [CONFIG-CHECK]; devuelve el c\u00f3digo de salida del proceso.\nint ejecutar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate = kPrefijoConfig);\n\n}  // namespace mldefender::firewall::comprobar_config\n"
},
{
"ruta": "firewall-acl-agent/src/core/comprobar_config.cpp",
"partida": null,
"llegada": "4c549b4c9cbd306cd5dcead3d3bed7b9d99cba948425c21173cd4c5775b90ad0",
"contenido": "// firewall-acl-agent/src/core/comprobar_config.cpp \u2014 [CONFIG-CHECK-D364] ver include/firewall/comprobar_config.hpp\n#include \"firewall/comprobar_config.hpp\"\n\n#include <exception>\n#include <filesystem>\n#include <system_error>\n\n#include <etcd_client/etcd_client.hpp>\n\nnamespace mldefender::firewall::comprobar_config {\n\n::argus::config_check::Resultado comprobar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate) {\n    ::argus::config_check::Resultado r;\n    FirewallAgentConfig config;\n    try {\n        // el cargador mira el prefijo en una ruta absoluta; con \"/\" vale cualquiera\n        std::error_code ec;\n        const auto absoluta = std::filesystem::absolute(ruta, ec);\n        config = ConfigLoader::load_from_file(ec ? ruta : absoluta.string(), \"/\", prefijo_isolate);\n    } catch (const std::exception&) {  // sin fichero o sin JSON, la l\u00ednea [CONFIG-ERROR] ya est\u00e1 escrita\n        return r;\n    }\n    r.leido = true;\n    // el mismo orden que al arrancar (main.cpp): el bloque etcd entra en el mismo registro, y despu\u00e9s el resumen\n    const auto etcd = etcd_client::leer_bloque_etcd(config.etcd.bloque_json, config.registro, log);\n    config.registro.escribir_resumen();\n    r.defectos = config.registro.defectos();\n    r.avisos = config.registro.avisos();\n    r.etcd_fatales = etcd.fatales.size();\n    return r;\n}\n\nint ejecutar(const std::string& ruta, std::ostream& log, const std::string& prefijo_isolate) {\n    const auto r = comprobar(ruta, log, prefijo_isolate);\n    std::string s = ::argus::config_check::linea(\"firewall-acl-agent\", ruta, r);\n    s += '\\n';\n    log.write(s.data(), static_cast<std::streamsize>(s.size()));\n    log.flush();\n    return ::argus::config_check::salida(r);\n}\n\n}  // namespace mldefender::firewall::comprobar_config\n"
},
{
"ruta": "firewall-acl-agent/src/main.cpp",
"partida": "faab34f63c8d675abbf46291cc9bc3493feced777767d24aa11dec25fd1a7de8",
"llegada": "d1fe42b08d1bb4ae1b2bc9df6687188f2d294c5d411b20f003b4f0b071ab3b63",
"anclas": [
[
"#include \"firewall/avisos_config.hpp\"  // [CONFIG-REGISTRO-D359]\n#include \"firewall/config_loader.hpp\"\n#include \"firewall/ipset_wrapper.hpp\"\n#include \"firewall/iptables_wrapper.hpp\"\n",
"#include \"firewall/avisos_config.hpp\"  // [CONFIG-REGISTRO-D359]\n#include \"firewall/config_loader.hpp\"\n#include \"firewall/comprobar_config.hpp\"  // [CONFIG-CHECK-D364]\n#include \"firewall/ipset_wrapper.hpp\"\n#include \"firewall/iptables_wrapper.hpp\"\n"
],
[
"              << \"Usage: \" << program_name << \" [options]\\n\\n\"\n              << \"Options:\\n\"\n              << \"  -c, --config <file>    Configuration file (required)\\n\"\n              << \"  -d, --daemonize        Run as daemon\\n\"\n              << \"  -t, --test-config      Test configuration and exit\\n\"\n              << \"  --verbose              Enable verbose logging (DEBUG level)\\n\"\n              << \"  --quiet                Quiet mode (ERROR level only)\\n\"\n",
"              << \"Usage: \" << program_name << \" [options]\\n\\n\"\n              << \"Options:\\n\"\n              << \"  -c, --config <file>    JSON de configuraci\u00f3n, bajo \" << mldefender::firewall::kPrefijoConfig << \"\\n\"\n              << \"                         (sin -c, solo para una prueba r\u00e1pida: \" << mldefender::firewall::kRutaConfigDefecto << \")\\n\"\n              << \"      --check-config     Leer y validar el JSON de -c (y su isolate.json) y salir sin arrancar nada: 0 si se\\n\"\n              << \"                         puede desplegar (cada campo sale del JSON), 1 si no; acepta cualquier ruta (el\\n\"\n              << \"                         despliegue valida el temporal antes de escribirlo)\\n\"\n              << \"  --verbose              Enable verbose logging (DEBUG level)\\n\"\n              << \"  --quiet                Quiet mode (ERROR level only)\\n\"\n"
],
[
"    // [RUTA-CONFIG-D356] el JSON de -c manda; el defecto (config_loader.hpp), solo si no llega -c\n    std::optional<std::string> arg_config;\n    bool test_config = false;\n    bool verbose = false;\n    bool quiet = false;\n",
"    // [RUTA-CONFIG-D356] el JSON de -c manda; el defecto (config_loader.hpp), solo si no llega -c\n    std::optional<std::string> arg_config;\n    bool check_only = false;  // [CONFIG-CHECK-D364]\n    bool verbose = false;\n    bool quiet = false;\n"
],
[
"                return 1;\n            }\n        } else if (arg == \"-t\" || arg == \"--test-config\") {\n            test_config = true;\n        } else if (arg == \"--verbose\") {\n            verbose = true;\n        } else if (arg == \"--quiet\") {\n            quiet = true;\n        }\n    }\n\n",
"                return 1;\n            }\n        } else if (arg == \"--check-config\") {  // [CONFIG-CHECK-D364]\n            check_only = true;\n        } else if (arg == \"--verbose\") {\n            verbose = true;\n        } else if (arg == \"--quiet\") {\n            quiet = true;\n        } else {\n            // [CONFIG-CHECK-D364] antes se ignoraba en silencio y el agente arrancaba: una errata en --check-config\n            // habr\u00eda puesto en marcha el firewall en vez de validar\n            std::cerr << \"[ERROR] argumento desconocido: \" << arg << std::endl;\n            print_usage(argv[0]);\n            return 1;\n        }\n    }\n\n    // [CONFIG-CHECK-D364] --check-config: lee el JSON, dice si se puede desplegar y sale, sin arrancar nada. Sin la regla\n    // del prefijo, como el etcd-server, el sniffer y el ml-detector: Ansible valida el temporal antes de escribirlo en\n    // /etc/ml-defender/. Sustituye a -t/--test-config, que daba por bueno un JSON con defectos y antes de salir abr\u00eda el\n    // log, cargaba los plugins, se registraba en etcd y arrancaba la autonom\u00eda\n    if (check_only) {\n        return mldefender::firewall::comprobar_config::ejecutar(\n            arg_config.value_or(mldefender::firewall::kRutaConfigDefecto), std::cout);\n    }\n\n"
],
[
"\n\n\n    // Test config mode\n    if (test_config) {\n        FIREWALL_LOG_INFO(\"Configuration test mode - exiting\");\n        std::cout << \"[INFO] Configuration test passed \u2713\" << std::endl;\n        return 0;\n    }\n\n    // Permission check\n",
"\n\n\n    // Permission check\n"
]
]
},
{
"ruta": "firewall-acl-agent/tests/unit/test_config_check.cpp",
"partida": null,
"llegada": "eb32a9e12427236f22c962d527d9fb28e67ab8ff7fdb3ea25c4189153c7ced4b",
"contenido": "// firewall-acl-agent/tests/unit/test_config_check.cpp \u2014 [CONFIG-CHECK-D364] firewall-acl-agent --check-config: el cargador\n// de verdad, el lector del bloque etcd de verdad y la l\u00ednea [CONFIG-CHECK] (common/include/argus/config_check.hpp). Sin\n// root y sin arrancar nada: los PEM y el isolate.json son temporales propios. El binario entero se prueba en la VM\n// (scripts/testing/config_resumen_vm.sh, C7-C10 y C12). Predicciones escritas antes de compilar:\n//   1 el JSON del repo con el isolate.json del repo, fuera de /etc/ml-defender/: 0/0/0, sale con 0, una sola l\u00ednea\n//     [CONFIG-CHECK] resultado=ok, ning\u00fan [CONFIG-DEFAULT] ni [CONFIG-AVISO], los 8 campos de etcd y los 16 de isolate;\n//   2 con los cuatro campos mal del C2 de la VM: defectos=3 avisos=1, sale con 1, resultado=con_defectos;\n//   3 con etcd.key_file ilegible: avisos=1 etcd_fatales=1, sale con 1;\n//   4 isolate.json cuenta: si no existe, avisos=1; con un campo mal, defectos=1; y fuera de /etc/ml-defender/ (el prefijo\n//     del proceso, sin el del test), motivo=prefijo: en los tres sale con 1;\n//   5 con un bloque retirado (alerting): un [CONFIG-OBSOLETO] y sale con 0;\n//   6 ilegibles, con 1 y una l\u00ednea [CONFIG-ERROR] campo=fichero: no existe, no es JSON, una lista y la ruta vac\u00eda;\n//   7 una ruta relativa vale igual: sale con 0.\n#include \"firewall/comprobar_config.hpp\"\n\n#include <json/json.h>\n\n#include <cstdlib>\n#include <filesystem>\n#include <fstream>\n#include <iostream>\n#include <sstream>\n#include <string>\n\nnamespace {\nint g_casos = 0;\nint g_fallos = 0;\nvoid comprueba(bool ok, const std::string& que, const std::string& extra = \"\") {\n    ++g_casos;\n    if (!ok) {\n        ++g_fallos;\n        std::cerr << \"FALLA: \" << que << (extra.empty() ? \"\" : \": \") << extra << \"\\n\";\n    }\n}\nint lineas_con(const std::string& log, const std::string& prefijo) {\n    std::istringstream in(log);\n    int n = 0;\n    for (std::string l; std::getline(in, l);) n += l.rfind(prefijo, 0) == 0 ? 1 : 0;\n    return n;\n}\nbool hay(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }\n\nstruct Corrida {\n    int rc = -1;\n    ::argus::config_check::Resultado r;\n    std::string log;\n};\nCorrida correr(const std::string& ruta, const std::string& prefijo) {\n    namespace cc = mldefender::firewall::comprobar_config;\n    Corrida c;\n    std::ostringstream uno, dos;\n    auto* o = std::cout.rdbuf(uno.rdbuf());\n    c.r = cc::comprobar(ruta, std::cout, prefijo);\n    std::cout.rdbuf(dos.rdbuf());\n    c.rc = cc::ejecutar(ruta, std::cout, prefijo);\n    std::cout.rdbuf(o);\n    c.log = dos.str();\n    return c;\n}\nstd::string n3(const Corrida& c) {\n    return \"rc=\" + std::to_string(c.rc) + \" \" + std::to_string(c.r.defectos) + \"/\" + std::to_string(c.r.avisos) + \"/\" +\n           std::to_string(c.r.etcd_fatales);\n}\nbool es(const Corrida& c, int rc, std::size_t d, std::size_t a, std::size_t f) {\n    return c.r.leido && c.rc == rc && c.r.defectos == d && c.r.avisos == a && c.r.etcd_fatales == f;\n}\nJson::Value leer(const std::string& ruta) {\n    Json::Value v;\n    std::ifstream f(ruta);\n    Json::CharReaderBuilder b;\n    std::string err;\n    comprueba(f.is_open() && Json::parseFromStream(b, f, &v, &err), \"se lee \" + ruta, err);\n    return v;\n}\ntemplate <typename T>\nstd::string escribir(const std::filesystem::path& p, const T& que) {\n    std::ofstream f(p);\n    f << que;\n    return p.string();\n}\n}  // namespace\n\nint main() {\n    namespace fs = std::filesystem;\n    char plantilla[] = \"/tmp/test_fw_config_check_XXXXXX\";\n    if (mkdtemp(plantilla) == nullptr) {\n        std::cerr << \"FALLA: mkdtemp\\n\";\n        return 1;\n    }\n    const fs::path dir(plantilla);\n    const std::string pre = dir.string() + \"/\";\n    for (const char* pem : {\"ca.crt\", \"fw.crt\", \"fw.key\"}) escribir(dir / pem, \"-----BEGIN PRUEBA-----\\n\");\n    const auto isolate = leer(ARGUS_ISOLATE_JSON);\n    auto base = leer(FIREWALL_JSON);\n    base[\"etcd\"][\"ca_file\"] = pre + \"ca.crt\";\n    base[\"etcd\"][\"cert_file\"] = pre + \"fw.crt\";\n    base[\"etcd\"][\"key_file\"] = pre + \"fw.key\";\n    base[\"irp\"][\"isolate_json\"] = escribir(dir / \"isolate.json\", isolate);\n    const std::string linea = \"[CONFIG-CHECK] comp=firewall-acl-agent fichero=\";\n    const std::string error = \"[CONFIG-ERROR] comp=firewall-acl-agent campo=fichero \";\n\n    const auto bien = escribir(dir / \"bien.json\", base);\n    {\n        const auto c = correr(bien, pre);\n        comprueba(es(c, 0, 0, 0, 0), \"1 repo: sale con 0 y 0/0/0\", n3(c));\n        comprueba(lineas_con(c.log, \"[CONFIG-CHECK] \") == 1, \"1 una l\u00ednea [CONFIG-CHECK]\");\n        comprueba(lineas_con(c.log, linea + bien + \" resultado=ok defectos=0 avisos=0 etcd_fatales=0 id=CFG_CHECK_OK \") == 1,\n                  \"1 resultado=ok con su ruta\", c.log);\n        comprueba(lineas_con(c.log, \"[CONFIG-DEFAULT] \") + lineas_con(c.log, \"[CONFIG-AVISO] \") == 0,\n                  \"1 ning\u00fan [CONFIG-DEFAULT] ni [CONFIG-AVISO]\");\n        comprueba(lineas_con(c.log, \"[CONFIG] comp=firewall-acl-agent campo=etcd.\") == 8, \"1 los 8 campos de etcd\");\n        comprueba(lineas_con(c.log, \"[CONFIG] comp=firewall-acl-agent campo=isolate.\") == 16, \"1 los 16 de isolate.json\");\n    }\n    {\n        auto j = base;\n        j[\"ddos_shadow\"][\"m\"] = 0;\n        j[\"hmac_key\"].removeMember(\"check_interval_seconds\");\n        j[\"protegidos\"].removeMember(\"hospital_id\");\n        j[\"protegidos\"][\"aviso_sec\"] = \"300\";\n        const auto ruta = escribir(dir / \"mal.json\", j);\n        const auto c = correr(ruta, pre);\n        comprueba(es(c, 1, 3, 1, 0), \"2 sale con 1, defectos=3 avisos=1\", n3(c));\n        comprueba(lineas_con(c.log, linea + ruta + \" resultado=con_defectos defectos=3 avisos=1 etcd_fatales=0 id=CFG_CHECK_DEFECTOS \") == 1,\n                  \"2 la l\u00ednea lo dice\", c.log);\n        comprueba(lineas_con(c.log, \"[CONFIG-RESUMEN] comp=firewall-acl-agent defectos=3 avisos=1 \") == 1, \"2 y el resumen, una vez\");\n    }\n    {\n        auto j = base;\n        j[\"etcd\"][\"key_file\"] = pre + \"no-existe.key\";\n        const auto c = correr(escribir(dir / \"etcd.json\", j), pre);\n        comprueba(es(c, 1, 0, 1, 1), \"3 key_file ilegible: sale con 1, avisos=1 etcd_fatales=1\", n3(c));\n        comprueba(lineas_con(c.log, \"[CONFIG-AVISO] comp=firewall-acl-agent campo=etcd.key_file \") == 1, \"3 el aviso nombra el campo\");\n    }\n    {\n        auto j = base;\n        j[\"irp\"][\"isolate_json\"] = pre + \"sin-isolate.json\";\n        const auto c = correr(escribir(dir / \"sin_isolate.json\", j), pre);\n        comprueba(es(c, 1, 0, 1, 0), \"4 sin isolate.json: sale con 1, avisos=1\", n3(c));\n        comprueba(lineas_con(c.log, \"[CONFIG-AVISO] comp=firewall-acl-agent campo=isolate.fichero \") == 1, \"4 y dice cu\u00e1l falta\");\n        auto i = isolate;\n        i[\"rollback_timeout_sec\"] = 5;\n        j[\"irp\"][\"isolate_json\"] = escribir(dir / \"isolate_mal.json\", i);\n        const auto m = correr(escribir(dir / \"con_isolate_mal.json\", j), pre);\n        comprueba(es(m, 1, 1, 0, 0), \"4 isolate.json con un campo mal: sale con 1, defectos=1\", n3(m));\n        comprueba(lineas_con(m.log, \"[CONFIG-DEFAULT] comp=firewall-acl-agent campo=isolate.rollback_timeout_sec \") == 1, \"4 y lo nombra\");\n        const auto p = correr(bien, mldefender::firewall::kPrefijoConfig);  // como el binario; los isolate.*, los de la m\u00e1quina\n        comprueba(p.rc == 1 && lineas_con(p.log, \"[CONFIG-DEFAULT] comp=firewall-acl-agent campo=irp.isolate_json \") == 1 &&\n                      hay(p.log, \" motivo=prefijo \"),\n                  \"4 isolate.json fuera de /etc/ml-defender/: no se despliega\", n3(p));\n    }\n    {\n        auto j = base;\n        j[\"alerting\"][\"enabled\"] = true;\n        const auto c = correr(escribir(dir / \"obsoleto.json\", j), pre);\n        comprueba(es(c, 0, 0, 0, 0), \"5 un bloque retirado: sale con 0\", n3(c));\n        comprueba(lineas_con(c.log, \"[CONFIG-OBSOLETO] comp=firewall-acl-agent campo=alerting \") == 1, \"5 un [CONFIG-OBSOLETO]\");\n    }\n    {\n        const auto ilegible = [&](const std::string& ruta, const std::string& motivo) {\n            const auto c = correr(ruta, pre);\n            comprueba(!c.r.leido && c.rc == 1 && lineas_con(c.log, error) == 1 && hay(c.log, \" motivo=\" + motivo + \" \") &&\n                          lineas_con(c.log, \"[CONFIG-CHECK] \") == 1 && hay(c.log, \" resultado=ilegible id=CFG_CHECK_ILEGIBLE \"),\n                      \"6 ilegible, motivo=\" + motivo, c.log);\n        };\n        ilegible(pre + \"no-existe.json\", \"no_existe\");\n        ilegible(escribir(dir / \"roto.json\", \"{ \\\"logging\\\": \"), \"no_json\");\n        ilegible(escribir(dir / \"lista.json\", \"[]\"), \"no_json\");\n        ilegible(\"\", \"vacio\");\n    }\n    {\n        const auto antes = fs::current_path();\n        fs::current_path(dir);\n        const auto c = correr(\"bien.json\", pre);\n        fs::current_path(antes);\n        comprueba(es(c, 0, 0, 0, 0), \"7 una ruta relativa vale igual\", n3(c));\n    }\n\n    fs::remove_all(dir);\n    std::cout << \"test_config_check: \" << (g_casos - g_fallos) << \"/\" << g_casos << \" casos PASAN\\n\";\n    return g_fallos == 0 ? 0 : 1;\n}\n"
}
]
""")
REQUIERE = {
    "firewall-acl-agent/include/firewall/config_loader.hpp": "b0cca12f06f89196f09ea6a325dbf74babff6cc17d78fa7054794750cd44f934",
    "firewall-acl-agent/src/core/config_loader.cpp": "68021718895f9b65b37093454e47921b770590ad49e681cdf2f067ab673cb39f",
    "firewall-acl-agent/tests/unit/test_config_arranque.cpp": "482d36d7be8196889aa0ef5a7014b208d62179e22e7ae87980b3a7af4a809691",
    "scripts/testing/test_firewall_ruta_config.sh": "24fd29d37acb5382c8393a125d07e9abe47b9c4c0b6981ecb485cc0c8829bb72"
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
for ruta, esperado in REQUIERE.items():
    if not os.path.isfile(ruta) or sha(open(ruta, "rb").read()) != esperado:
        fuera("antes va el parcheador anterior (" + ruta + " no tiene su sha256 de llegada)")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo = c["contenido"]
        modo = 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + ": sha256 " + sha(datos) + (" (ya aplicado)" if sha(datos) == c["llegada"] else ", esperado " + c["partida"]))
        nuevo = datos.decode("utf-8")
        for viejo, pone in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces: " + ascii(viejo[:60]))
            nuevo = nuevo.replace(viejo, pone)
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + ": el resultado no da el sha256 de llegada")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    tmp = ruta + ".d364.tmp"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print(sha(nuevo) + "  " + ruta)
print("OK: " + str(len(salida)) + " ficheros")
