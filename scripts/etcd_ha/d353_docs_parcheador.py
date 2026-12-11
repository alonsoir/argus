#!/usr/bin/env python3
# scripts/etcd_ha/d353_docs_parcheador.py — DAY353, documentación de la lente E (#236): README (línea 87), BACKLOG
# (título de la deuda madre y sección DAY353) y el prompt de continuidad (DAY354). Desde la raíz del repo. sha256 de
# partida de cada fichero, cada ancla exactamente una vez, sha256 de llegada; si algo falla no escribe nada; conserva
# el modo.
import hashlib, os, sys

def sha(b): return hashlib.sha256(b).hexdigest()

BACKLOG_DAY353 = """
## DAY353 — Lente E de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001: reglas ET Open de Suricata, del fabricante y comprobadas (#236) [SURICATA-REGLAS-D353]

### Hecho DAY353
- **#236** `fix/d353-lente-e-reglas-suricata` (`9c23e23d8`; merge `aa3906869`) [SURICATA-REGLAS-D353], decisión de
  Alonso DAY353: por defecto, las ET Open más recientes del fabricante (Proofpoint), sin imponer un conjunto propio; el
  admin elige qué activa con `/etc/suricata/{enable,disable,modify}.conf`.
  - `scripts/terceros/suricata_reglas_instalar.sh` (VM suricata, aprovisionador `install-suricata`; sustituye al bucle
    de `suricata-update` de DAY323), en un directorio temporal: tarball y `.md5` del fabricante por HTTPS (`wget
    --https-only`), el md5 del tarball tiene que ser el publicado (descarga y `.md5` juntos, 3 intentos: ET puede
    publicar entre una y otra); el tarball, en la caché de `suricata-update` con su nombre (md5 de la URL + nombre del
    fichero); `suricata-update --offline --no-test` (exige «Using latest cached version»); `suricata -T -S`; solo
    entonces, `suricata.rules` y `classification.config` a `/var/lib/suricata/rules/`, y una línea en
    `/var/log/suricata/argus-reglas.log` (fecha, URL, md5, sha256, bytes, líneas, activas).
  - `provisioning/suricata-reglas/URL`: la plantilla (`https://rules.emergingthreats.net/open/suricata-%VERSION%/
    emerging.rules.tar.gz`, la `DEFAULT_ETOPEN_URL` de suricata-update 1.2.7); solo ese dominio, un `%VERSION%` (de
    `suricata -V`), `.tar.gz`.
  - `scripts/terceros/test_suricata_reglas_instalar.sh` y `make test-suricata-reglas-instalar` (Mac, sin VMs ni red),
    paso del EMECAS tras `test-semgrep-reglas-instalar` (uno más que DAY352): 34 casos (URL, versión, nombre en la caché
    medido, md5 publicado, descarga con un `wget` de juguete: md5 distinto, ET publicando entre tarball y `.md5`, sin
    `.md5`, `.md5` con el nombre del fichero detrás, tarball vacío, `http://`; el cableado en el `Vagrantfile`); los 22
    rechazos, también contra funciones que lo aceptan todo.
- **EMECAS+++ de `9c23e23d8`: VERDE en 4h49m09s** (`emecas_20261211_080839.log`, 28/28 hitos).
- Parcheadores y medidas: `archivo/parcheadores-d353` (`d353_medir_reglas_offline.sh`, `d353_medir_test_rota.sh`,
  `d353_lente_e_parcheador.py` y el de esta documentación).

### Medido DAY353
- **Antes**, en el EMECAS verde de DAY352 (`emecas_20261210_133702.log`): un `Fetching https://rules.emergingthreats.net/
  open/suricata-7.0.10/emerging.rules.tar.gz` y ningún `Checking …md5`: las reglas entraban sin comprobar. Leído en
  `fetch()` de suricata-update (tag `1.2.7`, la de la VM): el `.md5` solo se consulta si ya hay copia en la caché, para
  decidir si se vuelve a bajar; una descarga nueva no se compara con nada.
- **VM suricata** (`apt-cache policy`): Suricata 1:7.0.10-1~bpo12+1 de `bookworm-backports` (la única versión en la
  tabla del snapshot `20261115T000000Z`: por eso entra sin `-t`; predije 6.0.x de main y fallé), suricata-update
  1.2.7-1+deb12u1 de `bookworm-security` (la 1.3.4 de backports, sin usar), libhtp2 0.5.50 de backports.
  `suricata-update list-enabled-sources`: ninguna (et/open por defecto). Caché: `f625293e2432dbf07497d06349de6f0b-
  emerging.rules.tar.gz`, el md5 de la URL (calculado).
- **Lo que publica Proofpoint** en `open/suricata-7.0.10/`: los tarball y zip, cada uno con su `.md5`; ningún `.sig`,
  `.asc` ni `.gpg`. El md5 viaja por el mismo HTTPS: detecta una descarga truncada o corrupta, no una manipulación; de
  quién viene lo dice solo el TLS de `rules.emergingthreats.net`.
- **ET cambia a diario**: md5 publicado el 11-dic `a68294f7…`; el de la caché del 10-dic, `343ebac0…`. Dos EMECAS no
  prueban las mismas reglas (aceptado: decisión de Alonso).
- **El flujo, en un directorio propio de la VM** (`d353_medir_reglas_offline.sh`): md5 igual al publicado al primer
  intento, sha256 `c39c70be1e15f95ed85c6d6327490d4c7d62ae6c84e69d9f3127a1916992219d` (5 694 818 bytes); `--offline`:
  «Using latest cached version», sin `Fetching` ni `Checking`; 69 658 líneas, 53 680 activas; `suricata -T` 0.
- **`suricata -T` rechaza** (`d353_medir_test_rota.sh`): con una regla con una palabra clave inexistente, salida 1 y
  `unknown rule keyword` con su línea; sin ella, 0 y «53680 rules successfully loaded, 0 rules failed».
- `test_suricata_reglas_instalar.sh` contra el `Vagrantfile` de main: 31/34, fallan exactamente los 3 del cableado;
  con el parche, 34/34 (también en el Mac: bash, LibreSSL, sed y grep BSD).
- **En el EMECAS**: 4 líneas `[SURICATA-REGLAS]` (md5 `a68294f7…` el publicado, sha256 `c39c70be…`, 69 658 líneas,
  53 680 activas, `suricata -T` sin fallos); la URL de ET, solo en esas líneas; `test-suricata-reglas-instalar` en 2 s.
  Arranque: «53680 rules successfully loaded» y **53 685** *signatures processed*: predije que coincidirían y no; la
  diferencia, las 5 reglas activas bidireccionales (`<>`), que Suricata cuenta como dos firmas internas (medido:
  `rule-files` solo con `suricata.rules`; 5 activas con `<>`).
- 4h49m09s frente a los 5h06m de DAY352 (sin comparar paso a paso; el PR añade un paso de 2 s).

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: lente E **hecha** (#236). Queda la F (caja de Vagrant sin
  `box_download_checksum`).

### Lecciones DAY353
- **Que una herramienta baje un `.md5` no quiere decir que lo compruebe**: se lee en su código para qué lo usa
  (suricata-update: solo para su caché) y se mira en el log qué hizo de verdad.
- **Antes de fiarse de la salida 0 de un validador, hacerle fallar a propósito** (`suricata -T` con una regla rota: 1).
- **Un recuento propio y el de la herramienta pueden contar cosas distintas**: Suricata cuenta dos firmas por cada regla
  `<>`; se mide la diferencia antes de dar uno por bueno.
- **apt sin `-t` instala de backports si es la única versión de la tabla** (`apt-cache policy` antes de predecir).
- **Un ayudante de test que compara la salida de `$(…)` exige también su código de salida**: vacío contra `''` pasaba
  (dos casos de rechazo en verde por error, vistos al correr el test antes de entregarlo).
"""

PROMPT_DAY353 = """- **DAY353** (detalle en `docs/BACKLOG.md`, sección DAY353): main en el merge del PR de docs de DAY353; antes,
  `aa3906869` (merge del #236). Entró, con su EMECAS+++ verde (4h49m, sobre `9c23e23d8`):
  - **#236**: lente **E** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 **HECHA**. `suricata_reglas_instalar.sh`
    (VM suricata): tarball de ET Open y su `.md5` del fabricante por HTTPS, md5 igual al publicado (3 intentos), a la
    caché de `suricata-update` con su nombre (md5 de la URL), `suricata-update --offline`, `suricata -T` y solo
    entonces a `/var/lib/suricata/rules/`; cada conjunto en `/var/log/suricata/argus-reglas.log`. Plantilla de la URL
    en `provisioning/suricata-reglas/URL`. `test-suricata-reglas-instalar` (34 casos) en el EMECAS.
  - Decisión de Alonso DAY353: las ET Open más recientes del fabricante, sin conjunto propio (cambian a diario). ET Open
    no va firmado (solo `.md5`): el md5 detecta corrupción, no manipulación.
  - Rama `fix/d353-lente-e-reglas-suricata`: mergeada (borrar en local). Archivo: `archivo/parcheadores-d353`.
  - Lab al cerrar DAY353: el del EMECAS verde de `9c23e23d8`.
"""

PROMPT_LECCIONES = """## Lecciones medidas (DAY334-353)
- **Que una herramienta baje un `.md5` no quiere decir que lo compruebe** (DAY353, suricata-update: solo para su
  caché): leer en su código para qué lo usa y mirar en el log qué hizo.
- **Antes de fiarse de la salida 0 de un validador, hacerle fallar a propósito** (`suricata -T` con una regla rota: 1).
- **Un recuento propio y el de la herramienta pueden contar cosas distintas** (Suricata: dos firmas por regla `<>`).
- **Un ayudante de test que compara la salida de `$(…)` exige también su código de salida** (vacío contra `''` pasaba).
"""

CAMBIOS = {
  "README.md": ("84719f4b3a9ba71b941045bdcdec5d28a814a9a5175301e726e77549820914b7", [
    ("Measured exceptions, tracked as debt: Suricata's ET Open rules (`suricata-update`, fetched at each provision) and "
     "the Vagrant box (pinned version, no checksum).",
     "Suricata's ET Open rules: the vendor's (Proofpoint) latest set at each provision, checked against the MD5 it "
     "publishes, applied offline by `suricata-update` and tested with `suricata -T` before use, its SHA256 logged; "
     "the vendor publishes no signature, so the MD5 catches a corrupt download, not tampering, and where the set comes "
     "from rests on TLS to `rules.emergingthreats.net`. Measured exception, tracked as debt: the Vagrant box (pinned "
     "version, no checksum)."),
  ]),
  "docs/BACKLOG.md": ("685c49b9b08fc573e431402650048846e1a8f9c3cc98097e83fb6ea8409dc5da", [
    ("; quedan E (reglas de suricata-update), F (caja de Vagrant sin checksum) y G (reglas p/c de make audit), DAY340; "
     "ver DAY336 a DAY340)",
     "; quedaban E (reglas de suricata-update), F (caja de Vagrant sin checksum) y G (reglas p/c de make audit), DAY340; "
     "G hecha DAY346 (#219), E hecha DAY353 (#236); queda F; ver DAY336 a DAY353)"),
    ("- **Una pila de dos PR sin reescribir nada** (DAY352, bien): la rama B incorpora A con `git merge`; EMECAS sobre la\n"
     "  punta; A contra main y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.\n",
     "- **Una pila de dos PR sin reescribir nada** (DAY352, bien): la rama B incorpora A con `git merge`; EMECAS sobre la\n"
     "  punta; A contra main y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.\n" + BACKLOG_DAY353),
  ]),
  "docs/continuity/PROMPT_CONTINUE_CLAUDE.md": ("d13ed1fdcfed1a05afabc6c4b9bad3ea0062bf3a597a7afdeb78db941c3d77ad", [
    ("# aRGus NDR — prompt de continuidad DAY353 (sigue de DAY352)",
     "# aRGus NDR — prompt de continuidad DAY354 (sigue de DAY353)"),
    ("- **DAY352** (detalle en `docs/BACKLOG.md`, sección DAY352): main en el merge del PR de docs de DAY352; antes,\n",
     PROMPT_DAY353 + "- **DAY352** (detalle en `docs/BACKLOG.md`, sección DAY352): main en el merge del PR de docs de DAY352; antes,\n"),
    ("- La deuda madre de terceros (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001) sigue ABIERTA con las lentes **E** (reglas\n"
     "  de `suricata-update`) y **F** (caja de Vagrant sin `box_download_checksum`); la **G**, hecha DAY346 (#219).",
     "- La deuda madre de terceros (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001) sigue ABIERTA con la lente **F** (caja de\n"
     "  Vagrant sin `box_download_checksum`); la **G**, hecha DAY346 (#219); la **E**, DAY353 (#236)."),
    ("## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY352)",
     "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY353)"),
    ("   (b) **La siguiente: lentes E y F** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (G hecha DAY346): E, las reglas de\n"
     "   `suricata-update` (`Vagrantfile`, hoy las del día en cada provisión); F, `box_download_checksum` para\n"
     "   `debian/bookworm64` 12.20240905.1 (el hash, del que publique Debian). Una lente por PR, con su EMECAS. Al cerrarlas,\n"
     "   el README de la línea 87 (hoy las nombra como excepciones).",
     "   (b) **La siguiente: lente F** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (G hecha DAY346; E hecha DAY353,\n"
     "   #236): `box_download_checksum` para `debian/bookworm64` 12.20240905.1 (el hash, del que publique Debian; medir\n"
     "   antes de dónde sale la caja y qué checksum da su metadato). Con su EMECAS. Al cerrarla, el README de la línea 87\n"
     "   (hoy la nombra como excepción) y la deuda madre."),
    ("## Lecciones medidas (DAY334-352)\n", PROMPT_LECCIONES),
    ("- Direcciones de prueba de los tests con root: TEST-NET-2 (198.51.100.0/24); el antispoof, 198.51.100.20-23 (DAY347).\n",
     "- Direcciones de prueba de los tests con root: TEST-NET-2 (198.51.100.0/24); el antispoof, 198.51.100.20-23 (DAY347).\n"
     "- Suricata (VM suricata, DAY353): 7.0.10 de `bookworm-backports` (la única de la tabla; entra sin `-t`),\n"
     "  suricata-update 1.2.7-1+deb12u1 de `bookworm-security`. Reglas: `suricata_reglas_instalar.sh`; registro en\n"
     "  `/var/log/suricata/argus-reglas.log`. ET Open, solo con `.md5`. 53 680 activas el 11-dic (53 685 firmas internas:\n"
     "  5 reglas `<>`).\n"),
    ("- Duraciones EMECAS+++ (verdes): DAY352 #232+#233 5h06m",
     "- Duraciones EMECAS+++ (verdes): DAY353 #236 4h49m; DAY352 #232+#233 5h06m"),
  ]),
}
LLEGADA = {
  "README.md": "f048ba0ac1d4cdd30c750841ad3236a90611e69b72da374c718ce552776fa3a1",
  "docs/BACKLOG.md": "233a4ff0fe3bdf650e3efac32aaa06639b8d1897bb1740e770f1bcaf44b42171",
  "docs/continuity/PROMPT_CONTINUE_CLAUDE.md": "ace48bef2c73c8623ea802cd5172dd87c0a4f425244d07f045c942d6d2072593",
}

nuevos = {}
for f, (antes, anclas) in CAMBIOS.items():
  b = open(f, "rb").read()
  if sha(b) != antes:
    sys.exit(f"FALLA: {f}: sha256 de partida {sha(b)}; esperaba {antes}. No escribo nada.")
  s = b.decode("utf-8")
  for viejo, nuevo in anclas:
    n = s.count(viejo)
    if n != 1:
      sys.exit(f"FALLA: {f}: un ancla sale {n} veces (esperaba 1): {viejo[:60]!r}. No escribo nada.")
    s = s.replace(viejo, nuevo)
  nb = s.encode("utf-8")
  if sha(nb) != LLEGADA[f]:
    sys.exit(f"FALLA: {f}: sha256 de llegada {sha(nb)}; esperaba {LLEGADA[f]}. No escribo nada.")
  nuevos[f] = nb

for f, nb in nuevos.items():
  modo = os.stat(f).st_mode & 0o7777
  tmp = f + ".d353.tmp"
  with open(tmp, "wb") as o: o.write(nb)
  os.chmod(tmp, modo)
  os.replace(tmp, f)
  print(f"OK {f}: sha256 {sha(nb)}, modo {oct(modo)}")
