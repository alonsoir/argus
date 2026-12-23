#!/usr/bin/env python3
# d364_etcd_test_r2.py - test_etcd_cliente_tls espera tambien a la linea del log en R2 y R4 [D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "etcd-client/tests/test_etcd_cliente_tls.cpp",
"partida": "cfd3de22a90172bb6ae72c7dcb1194c31f1c48120e1aec21f8589906f89ba2a9",
"llegada": "3aca7d4eb4e59227caecd48eb01e2e5800d9bf80bd4ae84b039b2a26f24d8c5a",
"anclas": [
[
"        auto srv = std::make_unique<Falso>(p, \"servidor.crt\", \"servidor.key\", pf);\n        const bool reg = espera([&] { return cl->is_connected(); }, 3000);\n        espera([&] { return srv->cuenta(\"/v1/config/sniffer\") >= 1; }, 2000);\n        COMPRUEBA(\"R2 el etcd-server aparece: se registra en <= 1 latido y sube la config del JSON de arranque\",\n                  reg && srv->cuenta(\"/register\") == 1 && srv->cuenta(\"/v1/config/sniffer\") == 1 &&\n",
"        auto srv = std::make_unique<Falso>(p, \"servidor.crt\", \"servidor.key\", pf);\n        const bool reg = espera([&] { return cl->is_connected(); }, 3000);\n        // [ETCD-TEST-R2-D364] el servidor cuenta la petici\u00f3n antes de que el mantenedor escriba su l\u00ednea: se espera al log\n        espera([&] { return srv->cuenta(\"/v1/config/sniffer\") >= 1 &&\n                            cap.str().find(\"[ETCD-CLIENTE-REGISTRADO] sniffer\") != std::string::npos &&\n                            cap.str().find(\"config subida: \" + ruta_cfg) != std::string::npos; }, 2000);\n        COMPRUEBA(\"R2 el etcd-server aparece: se registra en <= 1 latido y sube la config del JSON de arranque\",\n                  reg && srv->cuenta(\"/register\") == 1 && srv->cuenta(\"/v1/config/sniffer\") == 1 &&\n"
],
[
"        srv = std::make_unique<Falso>(p, \"servidor.crt\", \"servidor.key\", pf);  // vuelve con el registro conservado\n        const bool vuelve = espera([&] { return cl->is_connected(); }, 4000);\n        COMPRUEBA(\"R4 cae y vuelve: SIN-SERVICIO y luego REANUDADO, sin nuevo /register\",\n                  cae && vuelve && srv->cuenta(\"/register\") == 0 && srv->cuenta(\"/v1/heartbeat/sniffer\") >= 1 &&\n",
"        srv = std::make_unique<Falso>(p, \"servidor.crt\", \"servidor.key\", pf);  // vuelve con el registro conservado\n        const bool vuelve = espera([&] { return cl->is_connected(); }, 4000);\n        // [ETCD-TEST-R2-D364] is_connected() es cierto antes de que salga la l\u00ednea (la misma carrera que R2)\n        espera([&] { return cap.str().find(\"[ETCD-CLIENTE-REANUDADO] sniffer\") != std::string::npos; }, 2000);\n        COMPRUEBA(\"R4 cae y vuelve: SIN-SERVICIO y luego REANUDADO, sin nuevo /register\",\n                  cae && vuelve && srv->cuenta(\"/register\") == 0 && srv->cuenta(\"/v1/heartbeat/sniffer\") >= 1 &&\n"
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
