#!/usr/bin/env python3
"""scripts/testing/test_ruta_config.py — [RUTA-CONFIG-D357] DEBT-LAB-RUNTIME-STANDARD-001, partes c2 y c3: el sniffer (eBPF y
libpcap), ml-detector y etcd-server arrancan con el JSON de -c y nada lo contradice por detrás. Mac, sin VMs ni red; solo lee.

 (1) Las rutas de sus JSON aparecen una vez cada una en common/include/argus/ruta_config.hpp y ninguna en su código ni en
     los inyectores de tools/ (tampoco la relativa ../config/…).
 (2) Todo arranque de uno de los cuatro binarios en un fichero trackeado que lanza procesos (Makefile, *.mk, Vagrantfile,
     *.service, *.sh) lleva -c con la ruta de su componente, o la variable del Makefile que la vale. Busca en todo el
     repo, no en una lista: un arranque nuevo entra solo. Un arranque SIN -c es un fallo: sin -c, solo a mano, para una
     prueba rápida (decisión de Alonso DAY357).
 (3) Son al menos MINIMO arranques: si un cambio de formato los esconde, el test lo dice.

Mira solo los ficheros trackeados (git ls-files) con el contenido del disco (lección DAY356). Cada comprobación se prueba
también contra copias rotas a propósito, en memoria. Las líneas se leen una vez: coste lineal.
"""
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HPP = "common/include/argus/ruta_config.hpp"
CFG = {
    "sniffer": "/etc/ml-defender/sniffer/sniffer.json",
    "sniffer-libpcap": "/etc/ml-defender/sniffer/sniffer-libpcap.json",
    "ml-detector": "/etc/ml-defender/ml-detector/ml_detector_config.json",
    "etcd-server": "/etc/ml-defender/etcd-server/etcd-server.json",
}
VARIABLE = {"sniffer": "SNIFFER_CFG", "sniffer-libpcap": "SNIFFER_LIBPCAP_CFG", "ml-detector": "ML_DETECTOR_CFG",
            "etcd-server": "ETCD_SERVER_CFG"}
# el smoke enterprise de emecas++ (http, memoria), solo desde el Makefile y bajo el mismo prefijo
SMOKE = ("ETCD_SERVER_SMOKE_CFG", "/etc/ml-defender/smoke-enterprise/etcd-server.json")
MINIMO = 32
CODIGO = re.compile(r"^(sniffer/(src|include)/|ml-detector/(src|include)/|etcd-server/(src|include)/|tools/synthetic_[a-z_]+\.cpp$)")
LANZADOR = re.compile(r"(^|/)(Makefile|Vagrantfile|[^/]+\.mk|[^/]+\.service|[^/]+\.sh)$")
# copias viejas y la web generada: nada las ejecuta
FUERA = re.compile(r"^(docs|site)/|^scripts/archive_")
RELATIVA = re.compile(r"\.\./config/(sniffer(-libpcap)?|ml_detector_config|etcd-server)\.json")
# la carpeta de un componente escrita en el código (la identidad de etcd-server, antes de DAY357)
CARPETA = re.compile(r'"/etc/ml-defender/(sniffer|ml-detector|etcd-server)/?"')
# el binario, con su carpeta delante, en posición de orden; detrás, sus argumentos hasta el fin de la orden
ARRANQUE = re.compile(
    r"(?:(?P<antes>^\s*|[;&|('\"]\s*|(?<!\^)ExecStart=|\b(?:sudo|nohup|exec|env|then|do)\s+(?:-E\s+)?(?:nohup\s+)?"
    r"|\b[A-Z_]+=[^\s(]*\s+|\btimeout\s+\d+s?\s+)"
    r")(?P<ruta>(?:\./|/)(?:[\w.$()-]+/)*)(?P<bin>sniffer-libpcap|sniffer|ml-detector|etcd-server)(?=[\s'\";]|$)(?P<args>[^;|&>'\"]*)")
DASH_C = re.compile(r"(?:^|\s)(?:-c|--config)(?:\s+|=)(\S+)")


def leer_repo():
    nombres = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, check=True, capture_output=True).stdout
    ficheros = {}
    for crudo in nombres.split(b"\0"):
        f = crudo.decode("utf-8", "surrogateescape")
        if f == HPP or ((CODIGO.search(f) or LANZADOR.search(f)) and not FUERA.search(f)):
            p = os.path.join(RAIZ, f)
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as d:
                    ficheros[f] = d.read()
    return ficheros


def ordenes(texto):
    """(número de línea, orden) con las continuaciones unidas; sin comentarios ni lo que solo se imprime."""
    inicio, acum = 0, []
    for n, linea in enumerate(texto.split("\n"), 1):
        if not acum:
            inicio = n
        if linea.endswith("\\"):
            acum.append(linea[:-1])
            continue
        acum.append(linea)
        orden = " ".join(acum)
        acum = []
        if not re.match(r"\s*(#|@?echo\b)", orden):
            yield inicio, orden


def arranques(ficheros):
    for f in sorted(ficheros):
        if not LANZADOR.search(f):
            continue
        for n, orden in ordenes(ficheros[f]):
            for m in ARRANQUE.finditer(orden):
                i, j = m.start("ruta"), m.end("bin")
                if i and orden[i - 1] in "'\"" and orden[j:j + 1] == orden[i - 1]:
                    continue  # la ruta entera entre comillas es un dato (un mapa, un test -f), no un arranque
                if re.match(r"\s+--help\b", m.group("args")):
                    continue
                c = DASH_C.search(m.group("args"))
                # «$(if …)» del Makefile corta los argumentos detrás del -c: el -c va siempre delante
                yield f, n, m.group("bin"), c.group(1) if c else None


def comprobar(ficheros):
    """lista de fallos y número de arranques."""
    fallos = []
    hpp = ficheros.get(HPP, "")
    for b, ruta in CFG.items():
        n = hpp.count('"%s"' % ruta)
        if n != 1:
            fallos.append("(1) %s: %d veces en %s" % (ruta, n, HPP))
    for f in sorted(ficheros):
        if not CODIGO.search(f):
            continue
        for n, linea in enumerate(ficheros[f].split("\n"), 1):
            if any(r in linea for r in CFG.values()) or RELATIVA.search(linea) or CARPETA.search(linea):
                fallos.append("(1) ruta a mano en %s:%d" % (f, n))
    for b, v in VARIABLE.items():
        if len(re.findall(r"(?m)^%s := %s$" % (v, re.escape(CFG[b])), ficheros.get("Makefile", ""))) != 1:
            fallos.append("(2) Makefile: %s no vale %s" % (v, CFG[b]))
    if "%s := %s\n" % SMOKE not in ficheros.get("Makefile", ""):
        fallos.append("(2) Makefile: %s no vale %s" % SMOKE)
    total = 0
    for f, n, b, c in arranques(ficheros):
        total += 1
        buenos = {CFG[b]} | ({"$(%s)" % VARIABLE[b]} if f == "Makefile" else set())
        if b == "etcd-server" and f == "Makefile":
            buenos.add("$(%s)" % SMOKE[0])
        if c is None:
            fallos.append("(2) %s:%d arranca %s sin -c" % (f, n, b))
        elif c not in buenos:
            fallos.append("(2) %s:%d arranca %s con -c %s" % (f, n, b, c))
    if total < MINIMO:
        fallos.append("(3) %d arranques, menos de %d" % (total, MINIMO))
    return fallos, total


def main():
    repo = leer_repo()
    mal = 0
    fallos, total = comprobar(repo)
    if fallos:
        mal += 1
        print("❌ el repo:")
        for x in fallos:
            print("    " + x)
    else:
        print("✅ el repo: rutas solo en %s y %d arranques con su -c" % (HPP, total))
    if "-v" in sys.argv:
        for f, n, b, c in arranques(repo):
            print("    %s:%d %s -c %s" % (f, n, b, c))

    S, M, E = CFG["sniffer"], CFG["ml-detector"], CFG["etcd-server"]
    # nombre, fichero, texto, sustituto, lo que tiene que decir el fallo
    rotas = [
        ("seed_sniffer_a_mano", "sniffer/src/userspace/ring_consumer.cpp", "SeedClient>(ruta_config_)", 'SeedClient>("%s")' % S, "(1) ruta a mano"),
        ("seed_ml_a_mano", "ml-detector/src/zmq_handler.cpp", "SeedClient>(ruta_config)", 'SeedClient>("%s")' % M, "(1) ruta a mano"),
        ("etcd_ml_a_mano", "ml-detector/src/etcd_client.cpp", "config_path = ruta_config", 'config_path = "%s"' % M, "(1) ruta a mano"),
        ("defecto_relativo", "ml-detector/src/main.cpp", "argus::ruta_config::kMlDetector, std::cout", '"../config/ml_detector_config.json", std::cout', "(1) ruta a mano"),
        ("inyector_a_mano", "tools/synthetic_sniffer_injector.cpp", "SeedClient>(ruta_json)", 'SeedClient>("%s")' % S, "(1) ruta a mano"),
        ("constante_cambiada", HPP, '"%s"' % S, '"/etc/ml-defender/sniffer.json"', "(1) " + S),
        ("variable_cambiada", "Makefile", "ML_DETECTOR_CFG := " + M, "ML_DETECTOR_CFG := ../config/ml_detector_config.json", "ML_DETECTOR_CFG no vale"),
        ("tmux_sin_c", "Makefile", "./ml-detector -c $(ML_DETECTOR_CFG) $(if", "./ml-detector $(if", "arranca ml-detector sin -c"),
        ("run_sniffer_vagrant", "Makefile", "sudo ./sniffer -c $(SNIFFER_CFG)", "sudo ./sniffer -c /vagrant/sniffer/config/sniffer.json", "con -c /vagrant/"),
        ("json_de_otro", "Makefile", "-c $(SNIFFER_LIBPCAP_CFG)", "-c $(SNIFFER_CFG)", "arranca sniffer-libpcap con -c $(SNIFFER_CFG)"),
        ("unidad_sin_c", "etcd-server/config/ml-defender-ml-detector.service", " -c " + M, "", "arranca ml-detector sin -c"),
        ("unidad_opt", "etcd-server/config/sniffer.service", "-c " + S, "-c /etc/ml-defender/sniffer.json", "con -c /etc/ml-defender/sniffer.json"),
        ("alias_relativo", "Vagrantfile", "./sniffer -c " + S, "./sniffer -c ../config/sniffer.json", "con -c ../config/"),
        ("script_config_igual", "scripts/run_lab_dev.sh", "./sniffer -c " + S, "./sniffer --config=../config/sniffer.json", "con -c ../config/"),
        ("identidad_a_mano", "etcd-server/src/main.cpp", "component_config_path = config_path", 'component_config_path = "/etc/ml-defender/etcd-server/"', "(1) ruta a mano"),
        ("defecto_etcd_a_mano", "etcd-server/src/main.cpp", "argus::ruta_config::kEtcdServer, std::cout", '"%s", std::cout' % E, "(1) ruta a mano"),
        ("unidad_etcd_sin_c", "Vagrantfile", "bin/etcd-server -c " + E, "bin/etcd-server", "arranca etcd-server sin -c"),
        ("smoke_de_vagrant", "Makefile", "-c $(ETCD_SERVER_SMOKE_CFG)", "-c /vagrant/etcd-server/config/etcd-server.smoke-enterprise.json", "con -c /vagrant/"),
        ("smoke_en_la_unidad", "Vagrantfile", "bin/etcd-server -c " + E, "bin/etcd-server -c " + SMOKE[1], "con -c " + SMOKE[1]),
        ("smoke_movido", "Makefile", "%s := %s" % SMOKE, "%s := /etc/ml-defender/etcd-server/smoke.json" % SMOKE[0], SMOKE[0] + " no vale"),
    ]
    for nombre, f, a, b, dice in rotas:
        antes = repo.get(f, "")
        if a not in antes:
            mal += 1
            print("❌ variante %s: no encuentro en %s lo que rompe" % (nombre, f))
            continue
        copia = dict(repo)
        copia[f] = antes.replace(a, b, 1)
        nuevos = [x for x in comprobar(copia)[0] if x not in fallos]
        if any(dice in x for x in nuevos):
            print("✅ variante %s: %s" % (nombre, next(x for x in nuevos if dice in x)))
        else:
            mal += 1
            print("❌ variante %s: no cayó por lo suyo (%s)" % (nombre, nuevos or "la dio por buena"))
    # un arranque nuevo en un fichero que el test no conoce
    copia = dict(repo)
    copia["scripts/nuevo.sh"] = "cd /vagrant/sniffer/build && sudo ./sniffer > /tmp/x.log 2>&1 &\n"
    if any("scripts/nuevo.sh:1 arranca sniffer sin -c" in x for x in comprobar(copia)[0]):
        print("✅ variante arranque_nuevo: lo encuentra sin estar en ninguna lista")
    else:
        mal += 1
        print("❌ variante arranque_nuevo: no lo ve")
    # los arranques escondidos bajan del mínimo
    copia = {f: (t if not LANZADOR.search(f) or f == "Makefile" else "") for f, t in repo.items()}
    if any(x.startswith("(3)") for x in comprobar(copia)[0]):
        print("✅ variante arranques_escondidos: cae por el mínimo")
    else:
        mal += 1
        print("❌ variante arranques_escondidos: la dio por buena")
    print("\n[RUTA-CONFIG] " + ("PASA" if not mal else "FALLA: %d" % mal))
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
