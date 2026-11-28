#!/usr/bin/env python3
# semgrep_cierre_d340.py — DAY340, lente pip D (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001). Solo LEE.
# Recorre, en el Python que lo ejecuta, el cierre de dependencias instaladas de una distribución (por defecto semgrep),
# evaluando los marcadores de Requires-Dist (los extras no se siguen). Por cada paquete: nombre==versión, dónde está su
# dist-info, su INSTALLER y quién lo pide. Al final, los requisitos que no están instalados y los que no cumplen.
import sys
from importlib import metadata
try:
    from packaging.requirements import Requirement
except ImportError:
    from pip._vendor.packaging.requirements import Requirement

def norm(n):
    return n.lower().replace("_", "-").replace(".", "-")

def main(raiz):
    dists = {}
    for d in metadata.distributions():
        k = norm(d.metadata["Name"])
        dists.setdefault(k, d)   # el primero en sys.path, el que se importa
    pendientes, visto, quien, faltan, nocumplen = [norm(raiz)], set(), {norm(raiz): ["(raíz)"]}, [], []
    while pendientes:
        k = pendientes.pop()
        if k in visto:
            continue
        visto.add(k)
        d = dists.get(k)
        if d is None:
            faltan.append(k)
            continue
        for r in d.requires or []:
            req = Requirement(r)
            if req.marker is not None and not req.marker.evaluate({"extra": ""}):
                continue
            h = norm(req.name)
            quien.setdefault(h, []).append(k)
            hd = dists.get(h)
            if hd is not None and req.specifier and not req.specifier.contains(hd.version, prereleases=True):
                nocumplen.append(f"{h}=={hd.version} no cumple {k}: {req}")
            pendientes.append(h)
    for k in sorted(visto):
        d = dists.get(k)
        if d is None:
            continue
        inst = (d.read_text("INSTALLER") or "-").strip()
        print(f"{k}=={d.version}\t{d._path.parent}\t{inst}\t<- {','.join(sorted(set(quien.get(k, []))))}")
    print(f"# python: {sys.version.split()[0]} {sys.executable}")
    print(f"# en el cierre de {raiz}: {len([k for k in visto if k in dists])} instalados (con la raíz), "
          f"{len(faltan)} sin instalar: {' '.join(sorted(faltan)) or '-'}")
    for x in nocumplen:
        print(f"# NO CUMPLE: {x}")
    return 1 if faltan or nocumplen else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "semgrep"))
