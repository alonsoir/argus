#!/usr/bin/env python3
# d370_nombre.py — DAY370 [NOMBRE-D370]: aviso en README.md de que aRGus NDR no tiene relación con el Argus de QoSient.
# Uso (Mac, raíz del repo): python3 scripts/etcd_ha/d370_nombre.py
import hashlib, os, sys
F = "README.md"
ANTES = "20b0d405d50fc3c16303714943eb962bf5ab487e779dd736ef6758a529738d2d"
DESPUES = "ab1b3aed758007df4149027d61f3d9219183396bb03a48432745f1de18827f33"
ANCLA = "> *Via Appia Quality — systems built like Roman roads, designed to endure.*\n\n---\n"
TEXTO = ANCLA + """
## A note on the name: not QoSient's Argus

**aRGus NDR is not related to, derived from, affiliated with or endorsed by [Argus](https://openargus.org/)**, the network flow monitoring system by Carter Bullard and QoSient, LLC, open source since the 1990s and packaged in Debian. If you were looking for that project, please go to [openargus.org](https://openargus.org/) or [github.com/openargus](https://github.com/openargus).

On 28 December 2026 we realised that the two names collide, in the same field. We chose ours for Argus Panoptes, the hundred-eyed giant of Greek mythology, simply because we liked it, and we did not check properly whether it was taken. The clue was in front of us: the labelled flows of the CTU-13 dataset that we use as ground truth are generated with QoSient's Argus, and we did not make the connection. There was no intention to infringe on their intellectual property or to benefit from their reputation, and we apologise for any confusion.

**We intend to rename this project**, here and in the next revision of the [paper](https://arxiv.org/abs/2604.04952). Until then, "aRGus" in this repository and in the paper means this project, except where the CTU-13 label files (`.binetflow`) are described.

---
"""
h = lambda b: hashlib.sha256(b).hexdigest()
if not (os.path.isfile(F) and os.path.isdir(".git")):
    sys.exit("FALLA: ejecútalo en la raíz del repo")
b = open(F, "rb").read()
if h(b) == DESPUES:
    sys.exit("ya aplicado: no se toca nada")
if h(b) != ANTES:
    sys.exit(f"FALLA: {F} no es el esperado ({h(b)}); no se toca nada")
s = b.decode("utf-8")
if s.count(ANCLA) != 1:
    sys.exit("FALLA: el ancla no aparece una sola vez; no se toca nada")
n = s.replace(ANCLA, TEXTO).encode("utf-8")
if h(n) != DESPUES:
    sys.exit(f"FALLA: el resultado no es el esperado ({h(n)}); no se toca nada")
open(F, "wb").write(n)
print(f"OK {F}")
