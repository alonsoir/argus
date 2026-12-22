#!/usr/bin/env python3
# d364_fw_check_1_fichero.py - sin fichero o sin JSON, una linea [CONFIG-ERROR] campo=fichero [CONFIG-CHECK-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "firewall-acl-agent/include/firewall/config_loader.hpp",
"partida": "bd42b1a83bdcc42b0353587ed84123796944b9ff475c2c5254f9e17efc90593e",
"llegada": "b0cca12f06f89196f09ea6a325dbf74babff6cc17d78fa7054794750cd44f934",
"anclas": [
[
"    // tipo, vac\u00eda o fuera del prefijo -> kRutaIsolateDefecto con [CONFIG-DEFAULT] y su motivo; si vale, [CONFIG].\n    // Nunca lanza (regla DAY291). Una l\u00ednea clave=valor por llamada, en el registro (argus/config_registro.hpp).\n    static std::string leer_ruta_isolate(const Json::Value& root, ::argus::config_log::Registro& reg);\n    // [CONFIG-RETIRADOS-D361] campos y bloques que el firewall ya no lee y que salieron del JSON de referencia (alerting\n    // incluido, DEBT-ALERTING-VAULT-001): una l\u00ednea [CONFIG-OBSOLETO] por cada uno que traiga el JSON, para que una\n",
"    // tipo, vac\u00eda o fuera del prefijo -> kRutaIsolateDefecto con [CONFIG-DEFAULT] y su motivo; si vale, [CONFIG].\n    // Nunca lanza (regla DAY291). Una l\u00ednea clave=valor por llamada, en el registro (argus/config_registro.hpp).\n    static std::string leer_ruta_isolate(const Json::Value& root, ::argus::config_log::Registro& reg,\n                                         const std::string& prefijo = kPrefijoConfig);\n    // [CONFIG-RETIRADOS-D361] campos y bloques que el firewall ya no lee y que salieron del JSON de referencia (alerting\n    // incluido, DEBT-ALERTING-VAULT-001): una l\u00ednea [CONFIG-OBSOLETO] por cada uno que traiga el JSON, para que una\n"
],
[
"    static AutonomyConfig parse_autonomy(const Json::Value& json, ::argus::config_log::Registro& reg);\n    // Load configuration from JSON file. [CONFIG-ARRANQUE-D361] Ning\u00fan campo impide arrancar: solo lanza si el fichero\n    // no se puede abrir, no es JSON o est\u00e1 fuera de allowed_prefix (decisi\u00f3n de Alonso DAY360).\n    static FirewallAgentConfig load_from_file(const std::string& config_path,\n                                                const std::string& allowed_prefix = kPrefijoConfig);\n    static void log_config_summary(const FirewallAgentConfig& config);\n\n",
"    static AutonomyConfig parse_autonomy(const Json::Value& json, ::argus::config_log::Registro& reg);\n    // Load configuration from JSON file. [CONFIG-ARRANQUE-D361] Ning\u00fan campo impide arrancar: solo lanza si el fichero\n    // no se puede abrir, no es JSON o est\u00e1 fuera de allowed_prefix (decisi\u00f3n de Alonso DAY360). [CONFIG-CHECK-D364] Sin\n    // fichero, o si no es un objeto JSON, antes de lanzar escribe una l\u00ednea [CONFIG-ERROR] campo=fichero\n    // motivo=vacio|no_existe|no_abre|no_json. prefijo_isolate: bajo qu\u00e9 directorio tiene que estar irp.isolate_json; en el\n    // proceso, siempre kPrefijoConfig (los tests, su directorio temporal).\n    static FirewallAgentConfig load_from_file(const std::string& config_path,\n                                                const std::string& allowed_prefix = kPrefijoConfig,\n                                                const std::string& prefijo_isolate = kPrefijoConfig);\n    static void log_config_summary(const FirewallAgentConfig& config);\n\n"
]
]
},
{
"ruta": "firewall-acl-agent/src/core/config_loader.cpp",
"partida": "f949cd080efb644a6d5d48cc2fab84ddf438d4c6e5c7a988e6973a32de9ee7b5",
"llegada": "68021718895f9b65b37093454e47921b770590ad49e681cdf2f067ab673cb39f",
"anclas": [
[
"\nFirewallAgentConfig ConfigLoader::load_from_file(const std::string& config_path,\n                                                    const std::string& allowed_prefix) {\n    std::cout << \"[INFO] Loading configuration from: \" << config_path << std::endl;\n\n    // allowed_prefix es SIEMPRE fijo \u2014 nunca derivado del input.\n",
"\nFirewallAgentConfig ConfigLoader::load_from_file(const std::string& config_path,\n                                                    const std::string& allowed_prefix,\n                                                    const std::string& prefijo_isolate) {\n    std::cout << \"[INFO] Loading configuration from: \" << config_path << std::endl;\n\n    // [CONFIG-CHECK-D364] sin fichero no hay configuraci\u00f3n: una l\u00ednea [CONFIG-ERROR], como el sniffer (DAY362) y el\n    // ml-detector (DAY363), y la excepci\u00f3n, que main convierte en salida 1 y --check-config en resultado=ilegible\n    const auto sin_fichero = [&](const char* motivo, const char* id, const std::string& msg) {\n        ::argus::config_log::Campo c;\n        c.nivel = ::argus::config_log::Nivel::error;\n        c.comp = \"firewall-acl-agent\";\n        c.campo = \"fichero\";\n        c.valor = config_path;\n        c.origen = \"-c\";\n        c.motivo = motivo;\n        c.id = id;\n        c.msg = msg;\n        ::argus::config_log::escribir(std::cout, c);  // el mismo flujo que el registro\n        std::string e = \"[CONFIG-ERROR] fichero \";\n        e += motivo;\n        e += \": \";\n        e += config_path;\n        throw std::runtime_error(e);\n    };\n    if (config_path.empty()) sin_fichero(\"vacio\", \"CFG_FICHERO_VACIO\", \"la ruta del fichero de configuraci\u00f3n est\u00e1 vac\u00eda\");\n\n    // allowed_prefix es SIEMPRE fijo \u2014 nunca derivado del input.\n"
],
[
"    // (DEBT-DEV-PROD-SYMLINK-001 DAY 127)\n    namespace fs = std::filesystem;\n    const auto safe_config_path =\n        argus::safe_path::resolve_config(config_path, allowed_prefix);\n    std::ifstream file(safe_config_path);\n    if (!file.is_open()) {\n        throw std::runtime_error(\n            \"\u274c CANNOT OPEN CONFIG FILE: \" + config_path + \"\\n\"\n            \"   Check that the file exists and has read permissions\"\n        );\n    }\n    \n",
"    // (DEBT-DEV-PROD-SYMLINK-001 DAY 127)\n    namespace fs = std::filesystem;\n    std::string safe_config_path;\n    try {\n        safe_config_path = argus::safe_path::resolve_config(config_path, allowed_prefix);\n    } catch (const fs::filesystem_error&) {  // un directorio de la ruta que no se puede recorrer\n        sin_fichero(\"no_abre\", \"CFG_FICHERO_NO_ABRE\", \"el fichero de configuraci\u00f3n no se puede abrir (permisos)\");\n    }\n    std::error_code ec;\n    if (!fs::exists(safe_config_path, ec) && !ec) {\n        sin_fichero(\"no_existe\", \"CFG_FICHERO_NO_EXISTE\", \"el fichero de configuraci\u00f3n no existe\");\n    }\n    std::ifstream file(safe_config_path);\n    if (!file.is_open()) {\n        sin_fichero(\"no_abre\", \"CFG_FICHERO_NO_ABRE\", \"el fichero de configuraci\u00f3n no se puede abrir (permisos)\");\n    }\n    \n"
],
[
"    \n    if (!Json::parseFromStream(builder, file, &root, &errors)) {\n        throw std::runtime_error(\n            \"\u274c INVALID JSON in \" + config_path + \"\\n\"\n            \"   Parse error: \" + errors + \"\\n\"\n            \"   Fix the JSON syntax and restart\"\n        );\n    }\n    \n",
"    \n    if (!Json::parseFromStream(builder, file, &root, &errors)) {\n        std::string msg = \"el fichero no es un JSON v\u00e1lido: \";\n        msg += ::argus::config_log::acotado(errors, 160);\n        sin_fichero(\"no_json\", \"CFG_FICHERO_NO_JSON\", msg);\n    }\n    if (!root.isObject()) {  // antes, una lista lanzaba desde jsoncpp al buscar el primer campo\n        sin_fichero(\"no_json\", \"CFG_FICHERO_NO_JSON\", \"el fichero es JSON, pero no un objeto { \u2026 }\");\n    }\n    \n"
],
[
"    // ADR-042: cargar IRP config desde isolate.json. [RUTA-CONFIG-D356] su ruta, del campo irp.isolate_json de este\n    // JSON (antes, fija en el c\u00f3digo); y los bloques que ya no se aplican, avisados.\n    config.irp = parse_irp(leer_ruta_isolate(root, reg), reg);\n\n    {   // [DDOS-SHADOW-D293] pol\u00edtica por v\u00edctima en sombra\n",
"    // ADR-042: cargar IRP config desde isolate.json. [RUTA-CONFIG-D356] su ruta, del campo irp.isolate_json de este\n    // JSON (antes, fija en el c\u00f3digo); y los bloques que ya no se aplican, avisados.\n    config.irp = parse_irp(leer_ruta_isolate(root, reg, prefijo_isolate), reg);\n\n    {   // [DDOS-SHADOW-D293] pol\u00edtica por v\u00edctima en sombra\n"
],
[
"\n// [RUTA-CONFIG-D356] irp.isolate_json (ver config_loader.hpp)\nstd::string ConfigLoader::leer_ruta_isolate(const Json::Value& root, Registro& reg) {\n    const std::string campo = \"irp.isolate_json\";\n    const auto l = cj::texto(cj::bloque(root, \"irp\"), \"isolate_json\");\n",
"\n// [RUTA-CONFIG-D356] irp.isolate_json (ver config_loader.hpp)\nstd::string ConfigLoader::leer_ruta_isolate(const Json::Value& root, Registro& reg, const std::string& prefijo) {\n    const std::string campo = \"irp.isolate_json\";\n    const auto l = cj::texto(cj::bloque(root, \"irp\"), \"isolate_json\");\n"
],
[
"    if (motivo.empty()) {\n        const std::string normal = std::filesystem::path(*l.valor).lexically_normal().string();\n        if (normal.rfind(kPrefijoConfig, 0) == 0) {\n            reg.json(campo, normal);  // lo que se aplica es lo que se dice\n            return normal;\n",
"    if (motivo.empty()) {\n        const std::string normal = std::filesystem::path(*l.valor).lexically_normal().string();\n        if (normal.rfind(prefijo, 0) == 0) {\n            reg.json(campo, normal);  // lo que se aplica es lo que se dice\n            return normal;\n"
],
[
"    }\n    std::string formato = \"ruta absoluta de isolate.json, bajo \";\n    formato += kPrefijoConfig;\n    reg.defecto(campo, kRutaIsolateDefecto, motivo, formato, l.crudo);\n    return kRutaIsolateDefecto;\n",
"    }\n    std::string formato = \"ruta absoluta de isolate.json, bajo \";\n    formato += prefijo;\n    reg.defecto(campo, kRutaIsolateDefecto, motivo, formato, l.crudo);\n    return kRutaIsolateDefecto;\n"
]
]
},
{
"ruta": "firewall-acl-agent/tests/unit/test_config_arranque.cpp",
"partida": "1e03954ed0b21991f16136bc680f48f5e664e675be316d38e5d675d3a7439de6",
"llegada": "482d36d7be8196889aa0ef5a7014b208d62179e22e7ae87980b3a7af4a809691",
"anclas": [
[
"//   5 iptables.chain_name que no vale (antes, validate_config no dejaba arrancar si estaba vac\u00eda): su defecto;\n//   6 comment de texto (el formato de antes de DAY361): el defecto true, motivo=tipo.\n// Solo el fichero que no se abre, que no es JSON o que est\u00e1 fuera del prefijo sigue impidiendo arrancar (DAY360).\n#include \"firewall/config_loader.hpp\"\n",
"//   5 iptables.chain_name que no vale (antes, validate_config no dejaba arrancar si estaba vac\u00eda): su defecto;\n//   6 comment de texto (el formato de antes de DAY361): el defecto true, motivo=tipo.\n//   7 un fichero que no es JSON, o que es una lista: no carga, con una l\u00ednea [CONFIG-ERROR] motivo=no_json [CONFIG-CHECK-D364].\n// Solo el fichero que no se abre, que no es JSON o que est\u00e1 fuera del prefijo sigue impidiendo arrancar (DAY360).\n#include \"firewall/config_loader.hpp\"\n"
],
[
"    // lo que sigue impidiendo arrancar: el fichero que no es JSON\n    const auto roto = cargar(Json::Value(), \"{ esto no es JSON\");\n    comprueba(!roto.ok && tiene(roto.excepcion, \"INVALID JSON\"), \"7 un fichero que no es JSON no carga\", roto.excepcion);\n\n    std::cout << \"[test_config_arranque] \" << (g_casos - g_fallos) << \"/\" << g_casos << \" comprobaciones OK\" << std::endl;\n",
"    // lo que sigue impidiendo arrancar: el fichero que no es JSON\n    const auto roto = cargar(Json::Value(), \"{ esto no es JSON\");\n    const auto errores = [](const std::string& log) { return lineas(log, \"[CONFIG-ERROR] comp=firewall-acl-agent campo=fichero \"); };\n    comprueba(!roto.ok && errores(roto.log) == 1 && tiene(roto.log, \" motivo=no_json \"),\n              \"7 un fichero que no es JSON no carga y lo dice en una l\u00ednea [CONFIG-ERROR]\", roto.excepcion + roto.log);\n    // [CONFIG-CHECK-D364] una lista es JSON, pero no una configuraci\u00f3n (antes, un error interno de jsoncpp)\n    const auto lista = cargar(Json::Value(), \"[]\");\n    comprueba(!lista.ok && errores(lista.log) == 1 && tiene(lista.log, \" motivo=no_json \"),\n              \"7 una lista no carga y lo dice en una l\u00ednea [CONFIG-ERROR]\", lista.excepcion + lista.log);\n\n    std::cout << \"[test_config_arranque] \" << (g_casos - g_fallos) << \"/\" << g_casos << \" comprobaciones OK\" << std::endl;\n"
]
]
},
{
"ruta": "scripts/testing/test_firewall_ruta_config.sh",
"partida": "a0edbca8a261b545c07436704b00c07b0a458253694b1720238b934cde969a48",
"llegada": "24fd29d37acb5382c8393a125d07e9abe47b9c4c0b6981ecb485cc0c8829bb72",
"anclas": [
[
"# isolate.json fija otra vez en el cargador\nrota isolate_a_mano firewall-acl-agent/src/core/config_loader.cpp \\\n  \"s|config.irp = parse_irp(leer_ruta_isolate(root, reg), reg);|config.irp = parse_irp(\\\"$ISO\\\", reg);|\"\n# una unidad con el -c relativo de antes\nrota unidad_relativa etcd-server/config/ml-defender-firewall-acl-agent.service \\\n",
"# isolate.json fija otra vez en el cargador\nrota isolate_a_mano firewall-acl-agent/src/core/config_loader.cpp \\\n  \"s|config.irp = parse_irp(leer_ruta_isolate(root, reg, prefijo_isolate), reg);|config.irp = parse_irp(\\\"$ISO\\\", reg);|\"\n# una unidad con el -c relativo de antes\nrota unidad_relativa etcd-server/config/ml-defender-firewall-acl-agent.service \\\n"
]
]
}
]
""")
REQUIERE = {}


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
