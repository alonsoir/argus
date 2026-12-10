#!/usr/bin/env python3
# d352_readme.py — README: qué es el EMECAS+++ (definición de DAY352, decisión de Alonso: «tiene que acabar en el
# README») y qué queda fuera de una puerta por PR; y la auditoría estática en el paso 3 (en el EMECAS desde #233).
#
# Uso, desde la raíz del repo, en una rama sacada de main: python3 scripts/etcd_ha/d352_readme.py
# Comprueba el sha256 de partida, que cada ancla aparece una vez y el sha256 de llegada; si algo falla no escribe nada.
# Conserva el modo del fichero.
import hashlib
import os
import stat
import sys

README = [
    ("### Quality gate — EMECAS+++, from scratch for real\n\n",
     "### Quality gate — EMECAS+++, from scratch for real\n\n"
     "**What it is.** EMECAS+++ is a from-scratch, end-to-end release qualification gate: it brings up the whole "
     "environment from nothing, builds it, audits it and puts it through functional, adversarial and operational tests. "
     "A version ships only if the whole run passes. In one run it brings together what larger organisations usually "
     "split across teams and phases: continuous integration and regression, acceptance testing, a production-readiness "
     "review (restarts, resources, bad configuration), supply-chain verification (third-party software from its maintainers, "
     "with its signature or hash; the two measured exceptions are listed under the control plane) and a recovery drill.\n\n"
     "**What it is not.** It is a gate for every pull request, so it has to fit in hours. Soak tests (days under "
     "sustained load), chaos testing (unscripted faults), production-scale load on real hardware and SLA measurement are "
     "different kinds of tests, with a different rhythm: campaigns for a major release or a large change, not for every "
     "pull request. They are outside the gate by design.\n\n"),
    ("and runs all unit and component tests, the firewall's root-only tests",
     "and runs all unit and component tests, then the static audit of the whole repository (cppcheck, semgrep and "
     "clang-tidy; a cppcheck error, a semgrep finding or a clang-analyzer warning fails the gate; DAY352), the "
     "firewall's root-only tests"),
]

CAMBIOS = [("README.md", README)]

SHA = {
    "README.md": ("5be47be5388c42821e0343bdb20351fa4a9e899bba679b31235d8d1b5b4283d7", "84719f4b3a9ba71b941045bdcdec5d28a814a9a5175301e726e77549820914b7"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    calcular = os.environ.get("D352_CALCULAR") == "1"  # solo para calcular la tabla SHA; nunca al aplicar
    escribir, fallos = {}, []
    for ruta, anclas in CAMBIOS:
        with open(ruta, "rb") as f:
            antes = f.read()
        if not calcular and sha(antes) != SHA[ruta][0]:
            fallos.append(f"{ruta}: sha256 de partida {sha(antes)}, se esperaba {SHA[ruta][0]}")
            continue
        texto = antes.decode("utf-8")
        for i, (viejo, nuevo) in enumerate(anclas):
            n = texto.count(viejo)
            if n != 1:
                fallos.append(f"{ruta}: ancla {i} aparece {n} veces (se esperaba 1)")
                continue
            texto = texto.replace(viejo, nuevo, 1)
        despues = texto.encode("utf-8")
        if not calcular and sha(despues) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 de llegada {sha(despues)}, se esperaba {SHA[ruta][1]}")
        escribir[ruta] = (antes, despues)
    if calcular:
        for ruta, (antes, despues) in escribir.items():
            print(f'    "{ruta}": ("{sha(antes)}", "{sha(despues)}"),')
        print("fallos:", fallos)
        return 0 if not fallos else 1
    if fallos:
        for x in fallos:
            print("❌", x)
        print("❌ nada escrito")
        return 1
    for ruta, (_, despues) in escribir.items():
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
        tmp = ruta + ".d352.tmp"
        with open(tmp, "wb") as f:
            f.write(despues)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
        print(f"✅ {ruta} (modo {oct(modo)})")
    print("✅ d352_readme: hecho")
    return 0


if __name__ == "__main__":
    sys.exit(main())
