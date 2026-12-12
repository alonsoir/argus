#!/usr/bin/env python3
# DAY354 — documentación del cierre del día: sección DAY354 (continuación) del BACKLOG y prompt de continuidad DAY355.
# Se ejecuta desde la raíz del repo: python3 scripts/etcd_ha/d354_docs_cierre.py
# sha256 de partida de cada fichero, cada ancla las veces exactas, sha256 de llegada; si algo falla no escribe nada;
# escribe en el mismo fichero (conserva el modo).
import hashlib
import sys

BACKLOG = "docs/BACKLOG.md"
PROMPT = "docs/continuity/PROMPT_CONTINUE_CLAUDE.md"

PR_A = "246"          # número del PR de DEBT-TEST-APT-DEB-FIJADO-TMP-001
PR_B = "247"          # número del PR de DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001
EMECAS = "4h40m"      # duración del EMECAS+++ verde, tal cual la da el resumen (p. ej. 4h33m)

SHA = {
    BACKLOG: ("6a3154f851c58fb54b2634dd8b2be305fddbdc665690247cd766e0e603d509c2", "4187a87bcd9b44c11f1f5a1c31fb8ae549e3fb2b532a42b6342857a3a0f2dd88"),
    PROMPT: ("ace48bef2c73c8623ea802cd5172dd87c0a4f425244d07f045c942d6d2072593", "5014d646becff8c6cfb70cb7bc385572a42249815bd8773ef1d59f12fac82b68"),
}

BACKLOG_ANCLA_FINAL = "- **`vagrant destroy` no vuelve a bajar la caja**: un checksum de descarga solo actúa en un anfitrión nuevo.\n"

BACKLOG_NUEVO = """
---

## DAY354 (continuación) — la web con lock, limpieza del repo, SECURITY.md y dos menores con su EMECAS [DOCS-CI-LOCK-D354] [LIMPIEZA-REPO-D354] [SECURITY-MD-D354] [APT-TMP-D354] [IRP-AUTOISO-D354]

### Hecho DAY354 (después del #238)
- **#239**: DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 **CERRADA**. Borrados seis ficheros que no llamaba nadie (`git grep` por
  nombre, vacío fuera de `docs/` y `site/`): `scripts/vagrant-provision.sh`, `scripts/install-ml-detector-deps.sh`,
  `scripts/install-sniffer-deps.sh` y su marca `sniffer/.deps-installed`, `setup_zeek_experiment.py` y
  `ml-training/scripts/Vagrantfile_optimized`.
- **#240**: DEBT-CI-DOCS-PIP-SIN-VERSION-001 **CERRADA**. `.github/workflows/docs.yml`: mkdocs-material desde
  `provisioning/mkdocs/requirements.txt` (cierre de 9.8.2, 29 wheels con sha256 para CPython 3.12 manylinux x86_64,
  medidos por pip download en Python 3.12 sobre Ubuntu 24.04 y por la API JSON de PyPI, 29 de 29 iguales),
  `--require-hashes --no-deps --only-binary=:all:` y `pip check`; Python 3.12; `actions/checkout` y
  `actions/setup-python` por commit (`11d5960a…`, v4.4.0; `a26af69b…`, v5.6.0).
- **#241** y **#244**: DEBT-REPO-PARCHEADORES-EN-MAIN-001 avanza: fuera de la raíz y de `tools/` 54 parcheadores ya
  aplicados (entre ellos `tools/fix_vagrantfile_day160.py` y `fix_firewall_odr.py`) y 4 scripts de un solo uso
  (`build-hostfile.sh`, `verify_host_gold.py`, `validate_correlation_v1_scaffold.py`,
  `tools/audit_config_boundaries.py`). Copia íntegra en `archivo/parcheadores-main-d354` (main en `91e829d`).
- **#243**: DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 avanza: fuera `ml-detector/build_detector_test/test_unit`, un
  ejecutable Mach-O compilado en el Mac (ya lo ignora `.gitignore:118`, `**/*_test`).
- **#242** (desde la web, Alonso) puso la plantilla de GitHub de `SECURITY.md`; **#245** la sustituye por la política
  real: solo `main`, reporte privado por GitHub con el arreglo dentro del aviso, acuse en 7 días, divulgación a 90,
  alcance y exclusiones; sin correo (decisión de Alonso DAY354: el contacto, por la plataforma). Private vulnerability
  reporting, **activado** (Settings, Advanced Security).
- **#""" + PR_A + """**: DEBT-TEST-APT-DEB-FIJADO-TMP-001 **CERRADA**. `limpio()` y el `trap` de salida de
  `test_apt_deb_fijado.sh` borran el `AO_DEB_TMP` del modo directo; caso nuevo `directo_sin_restos`.
- **#""" + PR_B + """**: DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 **CERRADA**. `isolate.hpp`: `auto_isolate` por defecto
  `false`, el valor de `config/isolate.json`; TEST-2a exigía `true` (el defecto equivocado) y ahora `false`; TEST-2e/2f
  leen el JSON del repo (`ARGUS_ISOLATE_JSON` por `target_compile_definitions`) y exigen que el defecto sea su valor.
- Los dos últimos, apilados (B incorpora A con `git merge`), con un solo EMECAS+++ **VERDE en """ + EMECAS + """** sobre
  `681e9fbc1`.

### Medido DAY354
- **Qué está vivo en la raíz y en `tools/`** (main `91e829d`): 126 candidatos (`.py`/`.sh`/`.rb` de la raíz y el primer
  nivel de `tools/`); cierre transitivo de quién nombra a quién en los ficheros trackeados (sin `docs/`, `site/` ni
  `*.md`): 23 vivos y 103 muertos; de los muertos, 54 parcheadores por su nombre. Ningún glob los llama. Con los 54
  borrados, ningún fichero restante los nombra (0); con los 4, tampoco.
- **Los 45 muertos que se quedan**: 44 son la procedencia de la cabeza DDoS v2 y de las cifras de
  `docs/ml-heads/paper_apoyo_ddos_v2.md` (DAY270-294: `day287_*` a `day292_*`, `join_flood_escalation*.py`,
  `profile_flood_pcap.py`, `ddos_signature_l1.py`, `snap_ddos.sh`, `snap_delta.py`, `check_mldetector_backlog.sh`);
  `day292_consolidar.py` genera el consolidado `f3d6b261…` que declara `ddos_v2_forest_inline.hpp`. Y
  `tools/scaffold_adapter.py`, que citan los README de los adapters. Los scripts solos no reproducen: leen
  `logs/lab/day28x-29x/`, fuera del repo.
- **Entre los 23 «vivos» hay falsos**: los nombra un `scripts/<tema>/dNNN_*` probablemente muerto (`d303_cierre.py`,
  `d307_backlog.py`…), y `tools/provision.sh` sale vivo porque «provision» aparece en `provisioning/mkdocs`.
- **La web**: la ejecución 48953141476 del workflow (merge del #240): 29 `Collecting`, los 29 instalados idénticos al
  lock (`diff` vacío), `pip check` sin rotos, `success`. Al pasar el workflow por el parser de YAML: `- run: pip install
  … --only-binary=:all: -r …` sin comillas es un mapeo (`: ` dentro del escalar); va entre comillas.
- **`test-apt-deb-fijado`**: en el entorno de Claude, 2 temporales por corrida en `$TMPDIR` (69/69 casos). La primera
  versión del arreglo ponía `TMPDIR` dentro del temporal del test y falló en el Mac: **el `mktemp -d` de macOS no
  respeta `TMPDIR`** (con `TMPDIR=/tmp/x354` creó `/var/folders/…/T/tmp.…`). La segunda no depende de dónde nace el
  temporal: 70/70; en el Mac, `getconf DARWIN_USER_TEMP_DIR` con 1 `tmp.*` antes y 1 después; rota a propósito (sin el
  `rm` de `limpio()` ni el del `trap`): falla el caso nuevo y quedan 3 temporales.
- **`test_isolate_config`** (en el entorno de Claude, g++ con `-Wall -Wextra -Wpedantic`, spdlog y nlohmann): 32/32
  antes; 34/34 con el arreglo y 0 avisos; con el defecto en `true` a propósito, fallan TEST-2a y TEST-2f (2 de 34).
- **Otros defectos de `isolate.hpp` que no son los de `isolate.json`** (sin tocar): `isolate_interface` `eth0` frente a
  `eth1`; `whitelist_ips`, `whitelist_ports` y `auto_isolate_event_types`, vacías en el código y con valores en el JSON.

### Deudas
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 — CERRADA** (#239).
- **DEBT-CI-DOCS-PIP-SIN-VERSION-001 — CERRADA** (#240).
- **DEBT-TEST-APT-DEB-FIJADO-TMP-001 — CERRADA** (#""" + PR_A + """).
- **DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 — CERRADA** (#""" + PR_B + """).
- **DEBT-REPO-PARCHEADORES-EN-MAIN-001**: avanza (raíz y `tools/`, #241 y #244). Quedan los ~185 `dNNN_*` de `scripts/`
  (calcular el cierre de las vivas incluyéndolos como candidatos) y los 44 de la evidencia DDoS v2, que no se borran.
- **DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001**: avanza (#243). Queda `plugin-loader/build-enterprise/`:
  `make test-dual-compilation` (`Makefile:1901`, fuera del EMECAS) hace `cd` a ese directorio y usa el Vault de
  desarrollo del defender (`127.0.0.1:8200`, `argus-dev-token`); medir antes si ese target sigue funcionando.
- **DEBT-PAPER-EVIDENCIA-DDOS-V2-001 — ABIERTA (nueva DAY354, menor)**. Decisión de Alonso DAY354: los 44 scripts de
  la raíz que sostienen la cabeza DDoS v2 y las cifras de `docs/ml-heads/paper_apoyo_ddos_v2.md` se llevan a un sitio
  propio, con sus targets en el Makefile y, como en `paper-artifacts/`, decidiendo qué datos pequeños se suben (hoy
  leen `logs/lab/day28x-29x/`, fuera del repo). Las rutas entre ellos (`day292_post.sh` → `day292_medir.py`…), medidas
  antes de mover.
- Pendiente de decisión de Alonso: los otros defectos de `isolate.hpp` distintos de `isolate.json` (ver Medido; una
  lista blanca vacía por defecto puede ser lo prudente o dejar sin SSH). `ml-detector/compile_test.sh` tampoco lo llama
  nadie.

### Lecciones DAY354
- **El `mktemp -d` de macOS no respeta `TMPDIR`** (crea en `/var/folders/…/T/`): un test que corre en el Mac no puede
  apoyarse en `TMPDIR` para encerrar los temporales; se comprueba que el temporal existe y que se borra, esté donde
  esté. Y en el Mac los temporales se cuentan en `getconf DARWIN_USER_TEMP_DIR`, no en `/tmp`.
- **En YAML, `: ` dentro de un escalar sin comillas lo parte**: un `run:` con `--only-binary=:all: -r` se pasa por el
  parser antes de entregarlo.
- **Antes de borrar un script muerto, mirar si es la procedencia de un dato publicado o por publicar**: «nadie lo
  llama» no basta (DAY354: 44 de 49 sostenían cifras de la cabeza DDoS v2).
- **«Nadie lo nombra» por subcadena da falsos vivos** (`provision` en `provisioning/`): sirve para no borrar de más, no
  para decidir que algo está vivo.
- **Un merge desde la web entre dos `git pull` (#242) trae cambios que no son de la sesión**: se leen en el stat del
  fast-forward antes de seguir.
"""

PROMPT_CAMBIOS = [
    (
        "# aRGus NDR — prompt de continuidad DAY354 (sigue de DAY353)\n",
        "# aRGus NDR — prompt de continuidad DAY355 (sigue de DAY354)\n",
    ),
    (
        "## Dónde estamos\n",
        "## Dónde estamos\n"
        "- **DAY354** (detalle en `docs/BACKLOG.md`, secciones DAY354 y DAY354 continuación): ocho PR sin EMECAS y dos\n"
        "  apilados con uno.\n"
        "  - **#238**: lente **F** medida: Debian no publica hash de la caja (`checksum_type: none`; la aloja HashiCorp; dejó\n"
        "    las cajas en 2025). Decisión de Alonso DAY354: no se fija un hash propio (se leería como del fabricante); la caja\n"
        "    queda como excepción documentada (README línea 87) y nueva DEBT-LAB-CAJA-PROPIA-DEBIAN-001 (épica, con trixie).\n"
        "  - **#239** DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 y **#240** DEBT-CI-DOCS-PIP-SIN-VERSION-001, **CERRADAS** (la web,\n"
        "    con `provisioning/mkdocs/requirements.txt`, 29 wheels con hash, y las acciones por commit).\n"
        "  - **#241**, **#244** (DEBT-REPO-PARCHEADORES-EN-MAIN-001) y **#243** (DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001),\n"
        "    avanzan: 58 ficheros fuera de la raíz y `tools/` y el `test_unit` Mach-O. Copia en `archivo/parcheadores-main-d354`.\n"
        "  - **#245**: `SECURITY.md` real (sobre la plantilla del #242); private vulnerability reporting activado; sin correo.\n"
        "  - **#" + PR_A + "** DEBT-TEST-APT-DEB-FIJADO-TMP-001 y **#" + PR_B + "** DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001,\n"
        "    **CERRADAS**, con un EMECAS+++ verde (" + EMECAS + ", sobre `681e9fbc1`).\n"
        "  - Ramas mergeadas (borrar en local): `docs/d354-lente-f-excepcion`, `fix/d354-scripts-muertos`,\n"
        "    `fix/d354-docs-ci-lock`, `fix/d354-parcheadores-raiz-tools`, `fix/d354-artefacto-test-unit`,\n"
        "    `fix/d354-scripts-sueltos`, `docs/d354-security-md`, `fix/d354-test-apt-tmp`, `fix/d354-irp-autoiso-defecto`.\n"
        "    Archivo: `archivo/parcheadores-d354`.\n"
        "  - Lab al cerrar DAY354: el del EMECAS verde de `681e9fbc1`.\n",
    ),
    (
        "- Nueva DAY345, abierta (menor): DEBT-TEST-APT-DEB-FIJADO-TMP-001 (`test-apt-deb-fijado` deja 2 `tmp.*` en `/tmp` por\n"
        "  corrida, medido en el entorno de Claude).\n",
        "",
    ),
    (
        "- La deuda madre de terceros (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001) sigue ABIERTA con la lente **F** (caja de\n"
        "  Vagrant sin `box_download_checksum`); la **G**, hecha DAY346 (#219); la **E**, DAY353 (#236).\n",
        "- La deuda madre de terceros (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001) sigue ABIERTA solo por la caja de Vagrant\n"
        "  (lente **F** medida DAY354: sin hash del fabricante, excepción documentada), hasta DEBT-LAB-CAJA-PROPIA-DEBIAN-001;\n"
        "  la **G**, hecha DAY346 (#219); la **E**, DAY353 (#236).\n",
    ),
    (
        "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY353)\n"
        "1. **Primero la auditoría y después las lentes E y F** (decisión de Alonso DAY346; cada paso en su PR):\n"
        "   (a) **Auditoría: HECHA** (el reactor, #223; cppcheck sobre todo el repo, #225; clang-tidy, #230; `make audit` en el\n"
        "   EMECAS, #233, DAY352). flawfinder, descartado.\n"
        "   (b) **La siguiente: lente F** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (G hecha DAY346; E hecha DAY353,\n"
        "   #236): `box_download_checksum` para `debian/bookworm64` 12.20240905.1 (el hash, del que publique Debian; medir\n"
        "   antes de dónde sale la caja y qué checksum da su metadato). Con su EMECAS. Al cerrarla, el README de la línea 87\n"
        "   (hoy la nombra como excepción) y la deuda madre.\n"
        "2. Menores: DEBT-CODIGO-AVISOS-CLANG-TIDY-001 y DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 (nuevas DAY350),\n",
        "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY354)\n"
        "1. **Auditoría y lentes E y F: HECHAS** (auditoría, #223-#233; E, #236; F, medida y documentada como excepción, #238).\n"
        "   Pendiente de decisión de Alonso (DAY354): los otros defectos de `isolate.hpp` distintos de `isolate.json`\n"
        "   (`isolate_interface` y tres listas). Nueva DEBT-PAPER-EVIDENCIA-DDOS-V2-001: los 44 scripts de la evidencia DDoS v2\n"
        "   de la raíz, a un sitio propio con sus targets (decisión de Alonso DAY354).\n"
        "2. Menores: DEBT-CODIGO-AVISOS-CLANG-TIDY-001 y DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 (nuevas DAY350; de la\n"
        "   segunda queda `plugin-loader/build-enterprise/`, medir antes `make test-dual-compilation`),\n",
    ),
    (
        "   DAY347), DEBT-COMMON-CTEST-SIN-LANZAR-001 y DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 (nuevas DAY346),\n"
        "   DEBT-TEST-APT-DEB-FIJADO-TMP-001 (DAY345), DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001,\n",
        "   DAY347), DEBT-COMMON-CTEST-SIN-LANZAR-001 (nueva DAY346), DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001,\n",
    ),
    (
        "   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001, DEBT-LAB-PROVISION-SCRIPT-MUERTO-001,\n",
        "   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001,\n",
    ),
    (
        "   cada semgrep nuevo), DEBT-CI-DOCS-PIP-SIN-VERSION-001. En DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 entran también\n"
        "   `scripts/install-ml-detector-deps.sh` y `setup_zeek_experiment.py`. En DEBT-LAB-VERSIONES-TERCEROS-001, Jenkins (se\n",
        "   cada semgrep nuevo). En DEBT-LAB-VERSIONES-TERCEROS-001, Jenkins (se\n",
    ),
    (
        "8. Otras: DEBT-REPO-PARCHEADORES-EN-MAIN-001 (con `tools/fix_vagrantfile_day160.py` y `fix_firewall_odr.py`),\n",
        "8. Otras: DEBT-REPO-PARCHEADORES-EN-MAIN-001 (hechas la raíz y `tools/`, DAY354; quedan los `dNNN_*` de `scripts/`),\n"
        "   DEBT-LAB-CAJA-PROPIA-DEBIAN-001 (épica, con la migración a trixie; no antes de estabilizar),\n",
    ),
    (
        "## Lecciones medidas (DAY334-353)\n",
        "## Lecciones medidas (DAY334-354)\n"
        "- **El `mktemp -d` de macOS no respeta `TMPDIR`** (DAY354: crea en `/var/folders/…/T/`): un test del Mac comprueba\n"
        "  que el temporal existe y se borra; los temporales del Mac se cuentan en `getconf DARWIN_USER_TEMP_DIR`.\n"
        "- **En YAML, `: ` dentro de un escalar sin comillas lo parte** (`--only-binary=:all: -r`): pasar el fichero por el\n"
        "  parser antes de entregarlo.\n"
        "- **Antes de borrar un script muerto, mirar si es la procedencia de un dato publicado o por publicar** (DAY354: 44 de\n"
        "  49 sostenían cifras de la cabeza DDoS v2). «Nadie lo nombra» por subcadena da falsos vivos, nunca falsos muertos.\n"
        "- **Una lente que pide «el hash del fabricante» empieza midiendo si el fabricante lo publica** (DAY354: la caja,\n"
        "  `checksum_type: none`); un hash propio no se presenta como del fabricante (decisión de Alonso).\n",
    ),
    (
        "- Duraciones EMECAS+++ (verdes): DAY353 #236 4h49m;",
        "- Duraciones EMECAS+++ (verdes): DAY354 #" + PR_A + "+#" + PR_B + " " + EMECAS + "; DAY353 #236 4h49m;",
    ),
    (
        "  (`provisioning/semgrep/requirements.txt`, 67 wheels cp311 con sha256; venv `/opt/argus/semgrep`) y sus reglas de C\n",
        "  (`provisioning/semgrep/requirements.txt`, 67 wheels cp311 con sha256; venv `/opt/argus/semgrep`), mkdocs-material\n"
        "  9.8.2 para la web en GitHub Actions (`provisioning/mkdocs/requirements.txt`, 29 wheels cp312; DAY354) y sus reglas de C\n",
    ),
]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    for v in (PR_A, PR_B, EMECAS):
        if v.startswith("@@"):
            sys.exit("ERROR: faltan los datos del EMECAS (PR_A, PR_B, EMECAS). Nada escrito.")
    salida = {}
    for ruta in (BACKLOG, PROMPT):
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != SHA[ruta][0]:
            sys.exit(f"ERROR: sha256 de partida de {ruta}: {sha(datos)}, esperado {SHA[ruta][0]}. Nada escrito.")
        salida[ruta] = datos.decode("utf-8")

    t = salida[BACKLOG]
    if t.count(BACKLOG_ANCLA_FINAL) != 1 or not t.endswith(BACKLOG_ANCLA_FINAL):
        sys.exit("ERROR: ancla final del BACKLOG. Nada escrito.")
    if "[LIMPIEZA-REPO-D354]" in t:
        sys.exit("ERROR: la sección ya está en el BACKLOG. Nada escrito.")
    salida[BACKLOG] = t + BACKLOG_NUEVO

    t = salida[PROMPT]
    for viejo, nuevo in PROMPT_CAMBIOS:
        n = t.count(viejo)
        if n != 1:
            sys.exit(f"ERROR: {PROMPT}: ancla {viejo[:60]!r}… {n} veces, esperada 1. Nada escrito.")
        t = t.replace(viejo, nuevo)
    salida[PROMPT] = t

    for ruta in (BACKLOG, PROMPT):
        h = sha(salida[ruta].encode("utf-8"))
        if h != SHA[ruta][1]:
            sys.exit(f"ERROR: sha256 de llegada de {ruta}: {h}, esperado {SHA[ruta][1]}. Nada escrito.")
    for ruta in (BACKLOG, PROMPT):
        with open(ruta, "wb") as f:  # mismo inodo: conserva el modo
            f.write(salida[ruta].encode("utf-8"))
        print(f"OK {ruta} {SHA[ruta][1]}")


if __name__ == "__main__":
    main()
