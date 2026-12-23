#!/usr/bin/env python3
# d364_parada_3_logger.py - el logger del firewall no espera 5 s de mas al parar [PARADA-ORDENADA-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "firewall-acl-agent/include/firewall/logger.hpp",
"partida": "a4994ae819454732a72338f08e215d866821165ed2656e2ff19e08b155b1cf6e",
"llegada": "96e3ac543d288a843497a27e52ae3556e4ae24f060d4133253069cbf6fe371a2",
"anclas": [
[
"    std::thread worker_thread_;\n    std::atomic<bool> running_{false};\n\n    // Event queue\n",
"    std::thread worker_thread_;\n    std::atomic<bool> running_{false};\n    std::atomic<bool> terminado_{false};  ///< [PARADA-ORDENADA-D364] worker_loop ha acabado\n\n    // Event queue\n"
]
]
},
{
"ruta": "firewall-acl-agent/src/core/logger.cpp",
"partida": "c34f863e2903cef443653f6fbaf7ab499b05fcca880f1684646826920cbbad36",
"llegada": "6eb5d1e48aea3d0257b4a1e09608fbc9013deff8052e40e74d35ca06efd603f9",
"anclas": [
[
"    }\n\n    worker_thread_ = std::thread(&FirewallLogger::worker_loop, this);\n}\n\n",
"    }\n\n    terminado_.store(false);\n    worker_thread_ = std::thread([this] {\n        worker_loop();\n        terminado_.store(true);\n    });\n}\n\n"
],
[
"        // Detach if timeout expires\n        auto start = std::chrono::steady_clock::now();\n        while (worker_thread_.joinable()) {\n            auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(\n                std::chrono::steady_clock::now() - start\n",
"        // Detach if timeout expires\n        auto start = std::chrono::steady_clock::now();\n        while (!terminado_.load()) {  // [PARADA-ORDENADA-D364] joinable() no cambia al acabar el hilo: esperaba todo el plazo\n            auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(\n                std::chrono::steady_clock::now() - start\n"
]
]
},
{
"ruta": "firewall-acl-agent/tests/unit/test_parada_resumen.cpp",
"partida": "1b56d78b5ee782a20cd7375e195b2d4f0a1e2410241369e2bb9eac09a4dd8c9b",
"llegada": "ae6555b4bc490beda6a2e1d3abf3f59248a17bfb5aae5eb984d99336bcbbcce6",
"anclas": [
[
"    c.ddos_shadow.resumen_s = 3600;\n    Captura cap;\n    ZMQSubscriber sub(procesador, c, nullptr);\n    std::thread hilo([&] { sub.run(); });\n    const auto limite = reloj::now() + std::chrono::seconds(10);\n",
"    c.ddos_shadow.resumen_s = 3600;\n    Captura cap;\n    auto sub_p = std::make_unique<ZMQSubscriber>(procesador, c, nullptr);\n    ZMQSubscriber& sub = *sub_p;\n    std::thread hilo([&] { sub.run(); });\n    const auto limite = reloj::now() + std::chrono::seconds(10);\n"
],
[
"    sub.stop();\n    hilo.join();\n    ms_parada = std::chrono::duration_cast<std::chrono::milliseconds>(reloj::now() - t0).count();\n    return cap.texto();\n",
"    sub.stop();\n    hilo.join();\n    sub_p.reset();  // con su logger: esperaba 5 s de m\u00e1s en cada parada\n    ms_parada = std::chrono::duration_cast<std::chrono::milliseconds>(reloj::now() - t0).count();\n    return cap.texto();\n"
],
[
"        comprueba(\"y sus l\u00edneas de protegidos y aislados\", veces(t, \"[SOMBRA-DDOS] protegidos: alertas=\") == 1 &&\n                                                               veces(t, \"[SOMBRA-DDOS] aislados: drop=\") == 1);\n        comprueba(\"para en menos de 2 s\", ms < 2000);\n    }\n    {\n",
"        comprueba(\"y sus l\u00edneas de protegidos y aislados\", veces(t, \"[SOMBRA-DDOS] protegidos: alertas=\") == 1 &&\n                                                               veces(t, \"[SOMBRA-DDOS] aislados: drop=\") == 1);\n        comprueba(\"para y se destruye en menos de 2 s\", ms < 2000);\n    }\n    {\n"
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
