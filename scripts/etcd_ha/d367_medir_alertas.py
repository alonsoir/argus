#!/usr/bin/env python3
"""d367_medir_alertas.py — [AVISO-ADMIN-D367] cuántas alertas de Wazuh de nivel >= N hay y cuántos avisos darían.

EN LA VM wazuh, con sudo. SOLO LEE: alerts.json y los diarios de /var/ossec/logs/alerts (.json y .json.gz). Un mismo
fichero con dos nombres (enlace duro) se lee una vez. Una pasada por fichero; ordena solo las alertas de nivel >= N.
Nunca escribe una IP: las tapa en la descripción y solo dice cuántas descripciones llevaban una.
Uso: d367_medir_alertas.py [NIVEL (1-16, defecto 12)] [DIRECTORIO]
"""
import collections
import datetime
import gzip
import json
import os
import re
import sys

IP = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
VENTANAS = (60, 300, 600, 3600)


def main(argv):
    nivel = int(argv[0]) if argv else 12
    raiz = argv[1] if len(argv) > 1 else "/var/ossec/logs/alerts"
    if not 1 <= nivel <= 16:
        print("NIVEL fuera de [1, 16]")
        return 2
    vistos, ficheros = set(), []
    for d, _, fs in os.walk(raiz):
        for f in sorted(fs):
            if f.endswith((".json", ".json.gz")):
                r = os.path.join(d, f)
                st = os.stat(r)
                if (st.st_dev, st.st_ino) not in vistos:
                    vistos.add((st.st_dev, st.st_ino))
                    ficheros.append(r)
    total = ilegibles = 0
    altas = []
    for r in ficheros:
        n = 0
        with (gzip.open if r.endswith(".gz") else open)(r, "rb") as fh:
            for linea in fh:
                try:
                    a = json.loads(linea)
                    regla = a["rule"]
                    niv = int(regla["level"])
                    t = datetime.datetime.strptime(a["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z").timestamp()
                except (ValueError, KeyError, TypeError):
                    ilegibles += 1
                    continue
                n += 1
                if niv >= nivel:
                    altas.append((t, str(regla.get("id")), niv, a.get("agent", {}).get("name", "?"),
                                  str(regla.get("description", ""))))
        total += n
        print(f"FICHERO {r}: {n} alertas")
    altas.sort()
    print(f"TOTAL alertas={total} ilegibles={ilegibles} nivel>={nivel}: {len(altas)}")
    if not altas:
        return 0
    iso = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"PRIMERA {iso(altas[0][0])}  ULTIMA {iso(altas[-1][0])}")
    cuenta, desc, con_ip = collections.Counter(), {}, collections.Counter()
    for t, rid, niv, ag, de in altas:
        cuenta[(rid, niv, ag)] += 1
        desc.setdefault(rid, IP.sub("<IP>", de))
        con_ip[rid] += bool(IP.search(de))
    print("\nregla\tnivel\tagente\talertas")
    for (rid, niv, ag), n in sorted(cuenta.items(), key=lambda x: -x[1]):
        print(f"{rid}\t{niv}\t{ag}\t{n}")
    print("\nregla\tdescripciones_con_IP\tdescripcion")
    for rid in sorted(desc):
        print(f"{rid}\t{con_ip[rid]}\t{desc[rid]}")
    print(f"\nmaximo en un minuto de reloj: {max(collections.Counter(int(x[0] // 60) for x in altas).values())}")
    print("\nventana_s\tavisos (el 1.o de cada regla y agente sale ya; los demas, contados en un resumen al cerrarse)")
    for v in VENTANAS:
        abierta, repes, avisos, resumenes = {}, collections.Counter(), 0, 0
        for t, rid, _, ag, _ in altas:
            k = (rid, ag)
            if k in abierta and t - abierta[k] < v:
                repes[k] += 1
                continue
            resumenes += repes.pop(k, 0) > 0
            abierta[k] = t
            avisos += 1
        resumenes += sum(1 for n in repes.values() if n)
        print(f"{v}\t{avisos} + {resumenes} resumenes = {avisos + resumenes}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
