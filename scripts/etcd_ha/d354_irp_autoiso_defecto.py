#!/usr/bin/env python3
# DAY354 — DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001: en isolate.hpp, auto_isolate tenía defecto true y
# config/isolate.json trae false (DEBT-IRP-AUTOISO-FALSE-001). El defecto del código pasa a false, el TEST-2a deja
# de exigir true y TEST-2e/2f comprueban que el defecto del código es el valor del fichero (regla DAY308).
# Se ejecuta desde la raíz del repo: python3 scripts/etcd_ha/d354_irp_autoiso_defecto.py
# sha256 de partida de cada fichero, cada ancla una vez, sha256 de llegada; si algo falla no escribe nada; escribe en
# el mismo fichero (conserva el modo).
import hashlib
import sys

D = "tools/argus-network-isolate/"

FICHEROS = {
    D + "isolate.hpp": (
        "c982d31b11c8fcd1ca568f263a1ce4fc50ad115c2298ca4999a2e8b91dc551af",
        "3741e6f41cac84d7562a45fd9a54085d0a65cb4960f3207b7b093091a8cd05ce",
        [(
            "    bool                     auto_isolate           = true;\n",
            "    // [D354] DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001: el valor de config/isolate.json (DEBT-IRP-AUTOISO-FALSE-001).\n"
            "    bool                     auto_isolate           = false;\n",
        )],
    ),
    D + "test_isolate_config.cpp": (
        "e927ce89d65ec2c08df1ccc3911c20b1b4244a3c4793d43c5b366db9b5f58a12",
        "6b9909fe1662eea8363d3228df7031b682188ddfd344bf91c8c955da9397b2b4",
        [
            (
                "#include \"isolate.hpp\"\n",
                "#include \"isolate.hpp\"\n#include <nlohmann/json.hpp>\n",
            ),
            (
                "        check(cfg.auto_isolate, \"TEST-2a: default auto_isolate=true\");\n",
                "        check(!cfg.auto_isolate, \"TEST-2a: default auto_isolate=false\");\n",
            ),
            (
                "    // ── TEST 3: auto_isolate=false ────────────────────────────────────────\n",
                "    // ── TEST 2e-2f [D354]: el defecto del código, el valor de config/isolate.json ──\n"
                "    {\n"
                "        std::ifstream in(ARGUS_ISOLATE_JSON);\n"
                "        nlohmann::json j;\n"
                "        bool leido = false;\n"
                "        try { in >> j; leido = j.contains(\"auto_isolate\") && j[\"auto_isolate\"].is_boolean(); }\n"
                "        catch (const std::exception& e) { std::cerr << \"   \" << ARGUS_ISOLATE_JSON << \": \" << e.what() << \"\\n\"; }\n"
                "        check(leido, \"TEST-2e: config/isolate.json trae auto_isolate booleano\");\n"
                "        check(leido && j[\"auto_isolate\"].get<bool>() == argus::irp::IsolateConfig{}.auto_isolate,\n"
                "              \"TEST-2f: defecto del código de auto_isolate == config/isolate.json\");\n"
                "    }\n"
                "\n"
                "    // ── TEST 3: auto_isolate=false ────────────────────────────────────────\n",
            ),
        ],
    ),
    D + "CMakeLists.txt": (
        "10a41530b596a92f4eeb13096d2b6a5316d949e4abada8cb51dd0f6eaef33a5e",
        "a0ad49e7668061410768db167437cbb703598705bb16421db327425232778653",
        [(
            "target_link_libraries(test_isolate_config PRIVATE spdlog::spdlog nlohmann_json::nlohmann_json Threads::Threads)\n",
            "target_link_libraries(test_isolate_config PRIVATE spdlog::spdlog nlohmann_json::nlohmann_json Threads::Threads)\n"
            "# [D354] TEST-2e/2f leen el JSON del repo: el defecto del código tiene que ser su valor.\n"
            "target_compile_definitions(test_isolate_config PRIVATE\n"
            "    ARGUS_ISOLATE_JSON=\"${CMAKE_CURRENT_SOURCE_DIR}/config/isolate.json\")\n",
        )],
    ),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    salida = {}
    for ruta, (partida, llegada, cambios) in FICHEROS.items():
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != partida:
            sys.exit(f"ERROR: sha256 de partida de {ruta}: {sha(datos)}, esperado {partida}. Nada escrito.")
        texto = datos.decode("utf-8")
        for viejo, nuevo in cambios:
            n = texto.count(viejo)
            if n != 1:
                sys.exit(f"ERROR: {ruta}: ancla {viejo[:50]!r}… {n} veces, esperada 1. Nada escrito.")
            texto = texto.replace(viejo, nuevo)
        b = texto.encode("utf-8")
        if sha(b) != llegada:
            sys.exit(f"ERROR: sha256 de llegada de {ruta}: {sha(b)}, esperado {llegada}. Nada escrito.")
        salida[ruta] = b
    for ruta, b in salida.items():
        with open(ruta, "wb") as f:  # mismo inodo: conserva el modo
            f.write(b)
        print(f"OK {ruta} {FICHEROS[ruta][1]}")


if __name__ == "__main__":
    main()
