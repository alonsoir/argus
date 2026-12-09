#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# [DOCS-D351] documentación de DAY351: sección DAY351 al final de docs/BACKLOG.md y continuidad DAY352 en
# docs/continuity/PROMPT_CONTINUE_CLAUDE.md. sha256 de partida de los dos ficheros, cada ancla exactamente una vez,
# nada escrito si algo falla (se comprueba todo antes de escribir el primero), conserva el modo, sha256 de llegada.
# Uso, desde la raíz del repo, en una rama docs/d351 sacada de main (1d4407afe):
#   python3 scripts/etcd_ha/d351_docs.py
import hashlib, os, sys, tempfile

BACKLOG = "docs/BACKLOG.md"
PROMPT = "docs/continuity/PROMPT_CONTINUE_CLAUDE.md"
SHA = {
    BACKLOG: "d3364a1638cf6af75dc48cd020d0493ec72cac539520be086614cc72012f66b7",
    PROMPT: "71554902a8cd9066ff8c4bed418233673bb667616a29fea2e7d119cbf67eaeb2",
}

SECCION_D351 = """
## DAY351 — clang-tidy en `make audit` (#230): DEBT-AUDIT-CLANG-TIDY-001 CERRADA [CLANG-TIDY-D351]

### Hecho DAY351 (un PR, con su EMECAS)
- **#230** `fix/d350-clang-tidy` (punta `c29c4d9dd`; merge `1d4407afe`) [CLANG-TIDY-D350]: los dos commits de DAY350
  (`cce7aaa93`, `d4082bce7`), `git merge main` (`a7ac294a0`, sin conflictos) y tres más:
  - `e9c902f91`: `class PcapBackend final` (`sniffer/include/pcap_backend.hpp`); quita el `optin.cplusplus.VirtualCall`
    de `~PcapBackend()` (llama a `close()`, virtual). Nadie hereda de `PcapBackend` (`git grep`: solo comentarios y
    tres tests que lo usan).
  - `a0dbe3f88` (de `d350_clang_tidy_target.py`): `.clang-tidy` único en la raíz (`clang-analyzer-*`,
    `clang-diagnostic-*`, `bugprone-*` sin narrowing-conversions, branch-clone, reserved-identifier ni
    easily-swappable-parameters; `WarningsAsErrors: 'clang-analyzer-*'`), `contrib/audit/clang-tidy-componentes` (12),
    `contrib/audit/clang_tidy_auditar.sh`, `contrib/audit/test_clang_tidy_auditar.sh` (34 casos),
    `audit-clang-tidy` en `make audit` (`audit: audit-static audit-taint audit-clang-tidy`), `test-clang-tidy-auditar`
    en el EMECAS y `git rm ml-detector/.clang-tidy`. Los dos `.sh` entran como `100644`: se llaman con `bash`, como
    `test_audit_static.sh`.
  - `c29c4d9dd` (de `d351_deadstore_integration.py`): fuera `size_t original_size = data.size();` de
    `test_conditional_compression` (`crypto-transport/tests/test_integration.cpp:201`), que nadie leía.
- **EMECAS+++ de `c29c4d9dd`: VERDE en 4h26m** (`emecas_20261209_073038.log`): 59 pasos terminados
  (`grep -c '^\\[EMECAS-PROGRESO\\] ✅'`), `test-clang-tidy-auditar` con `34/34 casos`. `git diff --stat c29c4d9dd
  origin/fix/d350-clang-tidy`, vacío.
- Parcheadores: `archivo/parcheadores-d351` (`d350_clang_tidy_target.py`, `d351_deadstore_integration.py` y el de
  esta documentación).

### Medido DAY351
- **`make audit-clang-tidy-instalar`** sobre el defender de DAY350 (`vagrant halt` y `up`): bajó 1 paquete,
  `clang-tidy` 1:14.0-55.7~deb12u1, 5028 B; `clang-tools-14` y `clang-tidy-14` ya estaban (no se ha medido por qué).
  Debian LLVM 14.0.6, en hold.
- **1.ª corrida de `make audit-clang-tidy`** (J=6, `make pipeline-build` antes): **71 diagnósticos, 1 del analyzer**:
  `clang-analyzer-deadcode.DeadStores` en `test_integration.cpp:201` (`original_size`), `salida 2`, 710 s. El
  `VirtualCall` ya no sale con el `final` también con clang-tidy 14 (antes, medido con el 18).
- **Con el arreglo: 70 diagnósticos, 0 del analyzer**, `✅ sin avisos del analyzer`, `salida 0`, 686 s. Por check:
  14 `bugprone-macro-parentheses`, 13 `clang-diagnostic-gnu-zero-variadic-macro-arguments`, 12
  `bugprone-implicit-widening-of-multiplication-result`, 12 `bugprone-exception-escape`, 5
  `clang-diagnostic-unused-private-field`, 4 `clang-diagnostic-defaulted-function-deleted`, 3
  `clang-diagnostic-unused-result`, 2 `clang-diagnostic-unused-lambda-capture`, 2 `clang-diagnostic-unused-function`, 2
  `clang-diagnostic-unused-but-set-variable`, 1 `bugprone-suspicious-memory-comparison`. Por componente, lo más largo:
  etcd-server (20 unidades, 156 s), firewall-acl-agent (46, 139 s), sniffer (50, 129 s).
- **Corrección de DAY350**: «los `DeadStores` eran los `assert` muertos de #228» era cierto para uno solo. El otro,
  `original_size` sin leer, sigue con `-UNDEBUG` (no depende de `assert`).
- **Revisados, sin fallo**: los 3 `unused-result` (`test_crypto_transport.cpp:165` y `:173`,
  `test_integ_contexts.cpp:205`) son `decrypt` dentro de `EXPECT_THROW`; el `suspicious-memory-comparison`
  (`sniffer/tests/test_ddos_flow_snap.cpp:30`) es `mismos_bits()`, un `memcmp` de dos `float` a propósito (exige los
  mismos bits: distingue `-0` de `+0` y un NaN de otro).
- `make crypto-transport-test`: 5/5 `Passed` (`test_integration` incluido). `make test-components`: 95/95, pero no
  corre los de crypto-transport.
- El watch del EMECAS mostró `paso 42/57` en `test-clang-tidy-auditar` con 59 pasos en la corrida. Hipótesis, sin
  medir: el total sale de la corrida de referencia anterior (DEBT-EMECAS-PROGRESO-REFERENCIA-001).

### Deudas
- **DEBT-AUDIT-CLANG-TIDY-001 — CERRADA DAY351 (#230)**: `make audit-clang-tidy` en `make audit`; el analyzer, como
  error; `test-clang-tidy-auditar` en el EMECAS.
- **DEBT-CODIGO-AVISOS-CLANG-TIDY-001 — ampliada DAY351**: hoy, 70 diagnósticos con el `.clang-tidy` de la raíz
  (desglose arriba). Revisados y descartados como fallo: los 3 `unused-result` y el `suspicious-memory-comparison`.
  Quedan sin revisar uno por uno: `macro-parentheses`, `implicit-widening-of-multiplication-result`,
  `exception-escape` y los `clang-diagnostic-*` (los de DAY350 siguen apuntados ahí).
- **DEBT-AUDIT-EN-EMECAS-001 — la siguiente**: `make audit` en el EMECAS. Hoy pide semgrep (`audit-tools`, DAY349) y,
  desde #230, `make audit-clang-tidy-instalar` y `make pipeline-build` antes; `audit-clang-tidy` tardó 686 s.
- **DEBT-EMECAS-PROGRESO-REFERENCIA-001 — ampliada DAY351**: `/57` en el progreso con 59 pasos (ver arriba).

### Lecciones DAY351
- **Un test que lee el índice (`git ls-files`) se pasa después del `git add`**: antes falla aunque el disco esté bien
  (`raiz_unica`: el `.clang-tidy` nuevo sin trackear y el viejo con su `git rm`).
- **`make test-components` no corre los tests de crypto-transport**: van en `test-libs` (`make
  crypto-transport-test`); se busca `Test #N: <nombre> … Passed`, no el nombre en el build.
- **Un recuento atribuido a una causa se comprueba aviso por aviso** (DAY350: dos `DeadStores` dados por `assert`
  muertos; uno era una variable sin leer).
- **`git commit -m … -- <ruta>` confirma solo esa ruta**: el `git rm` que estaba en el índice siguió ahí para el
  commit siguiente.
"""

# (ancla, nuevo) sobre el prompt de continuidad; cada ancla, exactamente una vez.
CAMBIOS_PROMPT = [
    ("# aRGus NDR — prompt de continuidad DAY351 (sigue de DAY350)\n",
     "# aRGus NDR — prompt de continuidad DAY352 (sigue de DAY351)\n"),
    ("## Dónde estamos\n- **DAY350** (detalle en `docs/BACKLOG.md`, sección DAY350): main en el merge del PR de docs de DAY350; antes,\n",
     "## Dónde estamos\n"
     "- **DAY351** (detalle en `docs/BACKLOG.md`, sección DAY351): main en el merge del PR de docs de DAY351; antes,\n"
     "  `1d4407afe` (merge del #230). Entró, con su EMECAS+++ verde (4h26m, 59 pasos):\n"
     "  - **#230**: DEBT-AUDIT-CLANG-TIDY-001 **CERRADA**. `make audit-clang-tidy` en `make audit` (`.clang-tidy` único en\n"
     "    la raíz; el analyzer, como error); `test-clang-tidy-auditar` (34 casos) en el EMECAS; `PcapBackend final`;\n"
     "    fuera `original_size` sin leer en `test_integration.cpp:201` (el `DeadStores` que quedaba: no era un `assert`\n"
     "    muerto, corrección de DAY350). Medido: 70 diagnósticos, 0 del analyzer, 686 s.\n"
     "  - Revisados sin fallo: 3 `unused-result` (`EXPECT_THROW`) y 1 `suspicious-memory-comparison` (`memcmp` de bits a\n"
     "    propósito); el resto, en DEBT-CODIGO-AVISOS-CLANG-TIDY-001.\n"
     "  - Ramas: `fix/d350-clang-tidy`, mergeada y borrada en local. Archivo: `archivo/parcheadores-d351`.\n"
     "  - Lab al cerrar DAY351: el del EMECAS verde de `c29c4d9dd`.\n"
     "- **DAY350** (detalle en `docs/BACKLOG.md`, sección DAY350): main en el merge del PR de docs de DAY350; antes,\n"),
    ("  - **DEBT-AUDIT-CLANG-TIDY-001, en curso**: medido en los 12 componentes (34 avisos con los checks por defecto, 3 del\n"
     "    analyzer; 220 de bugprone, un fallo real: el de #227). Rama `fix/d350-clang-tidy` local, sin subir (`cce7aaa93`,\n"
     "    `d4082bce7`); falta `git merge main` y `d350_clang_tidy_target.py` (en `scripts/etcd_ha/`; pasos en el BACKLOG).\n",
     "  - **DEBT-AUDIT-CLANG-TIDY-001**: medido en los 12 componentes (34 avisos con los checks por defecto, 3 del analyzer;\n"
     "    220 de bugprone, un fallo real: el de #227). Cerrada DAY351 (#230).\n"),
    ("## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY350)\n",
     "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY351)\n"),
    ("   (a) **Auditoría** (el reactor, #223, y cppcheck sobre todo el repo, #225, hechos): DEBT-AUDIT-CLANG-TIDY-001 **en\n"
     "   curso** (medida hecha DAY350; queda el target: `git merge main` en `fix/d350-clang-tidy`, `d350_clang_tidy_target.py`,\n"
     "   `git rm ml-detector/.clang-tidy`, `make pipeline-build`, `make audit-clang-tidy-instalar`, `make audit-clang-tidy`,\n"
     "   commit y EMECAS; detalle en el BACKLOG, DAY350); y al final DEBT-AUDIT-EN-EMECAS-001 (`make audit` en el EMECAS; `audit-static` exige hoy semgrep vía `audit-tools`).\n",
     "   (a) **Auditoría** (el reactor, #223, cppcheck sobre todo el repo, #225, y clang-tidy, #230, hechos): **la siguiente,\n"
     "   DEBT-AUDIT-EN-EMECAS-001** (`make audit` en el EMECAS; `audit-static` exige hoy semgrep vía `audit-tools`, y\n"
     "   `audit-clang-tidy` pide antes `make audit-clang-tidy-instalar` y `make pipeline-build`; 686 s medidos DAY351).\n"),
    ("## Lecciones medidas (DAY334-350)\n",
     "## Lecciones medidas (DAY334-351)\n"
     "- **Un test que lee el índice (`git ls-files`) se pasa después del `git add`** (DAY351): antes falla aunque el disco\n"
     "  esté bien.\n"
     "- **`make test-components` no corre los tests de crypto-transport** (van en `test-libs`, `make crypto-transport-test`):\n"
     "  se busca `Test #N: <nombre> … Passed`, no el nombre en el build.\n"
     "- **Un recuento atribuido a una causa se comprueba aviso por aviso** (DAY350: dos `DeadStores` dados por `assert`\n"
     "  muertos; uno era una variable sin leer, DAY351).\n"
     "- **`git commit -m … -- <ruta>` confirma solo esa ruta**: lo demás del índice sigue ahí para el siguiente commit.\n"),
    ("- clang-tidy (DAY350): opcional, `make audit-clang-tidy-instalar` (en la rama `fix/d350-clang-tidy`); versiones en\n",
     "- clang-tidy (DAY350-351): opcional, `make audit-clang-tidy-instalar` y después `make audit-clang-tidy` (en `make audit`\n"
     "  desde #230; necesita `make pipeline-build` antes; 70 diagnósticos, 0 del analyzer, 686 s, DAY351); versiones en\n"),
    ("- Duraciones EMECAS+++ (verdes): DAY350 #227 4h26m,",
     "- Duraciones EMECAS+++ (verdes): DAY351 #230 4h26m; DAY350 #227 4h26m,"),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def leer(ruta):
    if not os.path.isfile(ruta):
        sys.exit("ERROR: no existe %s (¿estás en la raíz del repo?)" % ruta)
    with open(ruta, "rb") as f:
        datos = f.read()
    s = sha(datos)
    if s != SHA[ruta]:
        sys.exit("ERROR: %s sha256 de partida %s, se esperaba %s; nada escrito" % (ruta, s, SHA[ruta]))
    return datos.decode("utf-8")


def escribir(ruta, texto):
    modo = os.stat(ruta).st_mode & 0o7777
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(ruta), prefix=".d351_")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(texto.encode("utf-8"))
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    print("OK %s %s (modo %o)" % (ruta, sha(texto.encode("utf-8")), modo))


def main():
    backlog = leer(BACKLOG)
    prompt = leer(PROMPT)
    if "[CLANG-TIDY-D351]" in backlog:
        sys.exit("ERROR: %s ya tiene la sección DAY351; nada escrito" % BACKLOG)
    if not backlog.endswith("\n"):
        sys.exit("ERROR: %s no acaba en salto de línea; nada escrito" % BACKLOG)
    nuevo_backlog = backlog + SECCION_D351
    nuevo_prompt = prompt
    for i, (ancla, nuevo) in enumerate(CAMBIOS_PROMPT, 1):
        n = nuevo_prompt.count(ancla)
        if n != 1:
            sys.exit("ERROR: ancla %d del prompt aparece %d veces, se esperaba 1; nada escrito" % (i, n))
        nuevo_prompt = nuevo_prompt.replace(ancla, nuevo, 1)
    escribir(BACKLOG, nuevo_backlog)
    escribir(PROMPT, nuevo_prompt)


if __name__ == "__main__":
    main()
