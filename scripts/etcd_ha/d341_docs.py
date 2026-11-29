#!/usr/bin/env python3
# scripts/etcd_ha/d341_docs.py — [CACHE-DESCARGAS-D341] parcheador de documentación de DAY341: BACKLOG (sección
# DAY341), continuidad para DAY342 y la línea 87 del README. Desde la raíz del repo, sobre main d3f2847d:
#   python3 -I scripts/etcd_ha/d341_docs.py
# Comprueba el sha256 de partida de cada fichero, cada ancla exactamente una vez y el sha256 de llegada; si algo falla
# no escribe NADA. Conserva el modo de los ficheros que modifica. No ejecuta git.
import hashlib, json, os, sys

PLAN = json.loads(r'''{
 "modificados": [
  {
   "f": "docs/BACKLOG.md",
   "sha_partida": "02e6fcbc5e646a2b5c21459fd4332c7c8c8f5a845c66391febfa05a6eaa313ee",
   "sha_llegada": "0c8b0ee5cf1a39075b6668a1cfcd4891f10011a69d5b70a94d5e87974ca4770e",
   "anclas": [
    [
     "  300 ms de `usleep` o el `DROP` de raw aún no aplicado.\n- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 — ABIERTA (nueva DAY336)**: bajar cada artefacto una vez y copiarlo a las VMs\n  que lo usan (Falco en 4, wazuh-agent en varias, etcd en 3). Opcional, apagada por defecto, encendida desde el JSON del\n",
     "  300 ms de `usleep` o el `DROP` de raw aún no aplicado.\n- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 — ABIERTA (nueva DAY336; Falco hecho DAY341, #207, encendida por decisión de\n  Alonso DAY341; ver DAY341)**: bajar cada artefacto una vez y copiarlo a las VMs\n  que lo usan (Falco en 4, wazuh-agent en varias, etcd en 3). Opcional, apagada por defecto, encendida desde el JSON del\n"
    ],
    [
     "  detrás.\n",
     "  detrás.\n\n## DAY341 — caché de descargas por corrida: Falco, una sola descarga y el hash en el repo [CACHE-DESCARGAS-D341]\n\n### Hecho DAY341\n- **#207, `fix/d341-cache-falco`** (`7b897900`, `e286c7e7`; merge `d3f2847d`), primer producto de\n  DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisiones de Alonso DAY336 y DAY341):\n  - `provisioning/falco/SHA256`: el sha256 de `falco_0.43.1_amd64.deb`, `7b89e294…6e3cb`, del índice `Packages` firmado\n    de download.falco.org (clave de `provisioning/falco/CLAVE`). Falco no lo publica por otro canal; la firma del índice\n    basta (decisión de Alonso DAY341).\n  - `lib_apt_oficial.sh`, funciones genéricas para los demás productos: `ao_sha256_esperado`, `ao_deb_comprobado`,\n    `ao_descargar_fijado`, `ao_deb_obtener` (orígenes `descarga`, `cache` y `directo`) y `ao_instalar_deb_fijado`\n    (instala desde la ruta del .deb, comprueba antes con `dpkg-deb -f` que es el paquete y la versión, y lo deja en\n    hold).\n  - `falco_instalar.sh ORIGEN [NOTA]`: el defender (`descarga`, la VM de desarrollo, decisión de Alonso DAY341) deja el\n    .deb en `dist/vendor/`, y lo reutiliza si ya está con el hash del repo; los nodos, `cache` con la caché encendida\n    (sin el .deb, FALLAN: no descargan; decisión de Alonso DAY341, opción a) o `directo` apagada. En todos los casos se\n    comprueba el hash antes de instalar.\n  - `all.yml`: `argus_lab_cache_descargas: true` y, al lado, `argus_lab_cache_descargas_descripcion`, que dice qué hace\n    encendido y apagado (lo pidió Alonso); los valida `lab_comun.rb`. Falta o mal: `true` y la descripción del código,\n    con aviso. El defecto del código es el valor del fichero (regla DAY308; decisión de Alonso DAY341, que sustituye el\n    «apagada por defecto» de DAY336). El valor aplicado, de dónde sale y la descripción van al log de cada aprovisionador\n    `falco` y al paso nuevo del EMECAS.\n  - Makefile: `cache-descargas-vaciar`, paso nuevo del EMECAS justo tras `vagrant-destroy` (vacía `dist/vendor/` y dice\n    cada fichero que borra: cada corrida baja Falco una vez de su mantenedor); `vendor-download` compara con\n    `provisioning/falco/SHA256`; `test-apt-deb-fijado`, paso nuevo del EMECAS tras `test-apt-oficial-reintento`.\n  - Fuera: el bloque de `dist/vendor/` del `Vagrantfile` (bajaba el .deb una segunda vez en el defender y regeneraba\n    `CHECKSUMS` con el `sha256sum` de lo bajado: un hash circular) y `dist/vendor/CHECKSUMS`. Su borrado entró en\n    `7b897900`, el commit del `all.yml`, porque el `git rm` se hizo antes del primer commit; no se reescribe.\n- **Tests**: `test-apt-deb-fijado` 39/39 en el Mac (bash 3.2); sus 16 rechazos fallan contra funciones que lo aceptan\n  todo; contra main, 23 fallos (todos los casos que acaban bien y los estáticos). `test_lab_comun.rb` 24/24; contra un\n  validador que lo acepta todo fallan exactamente los 7 rechazos nuevos. `falco_instalar.sh` entero, en la copia de\n  Claude con apt, dpkg, systemctl y falco de juguete: sin origen, con la caché vacía y con otro hash, falla; con el .deb\n  bueno, instala desde su ruta y con hold; la segunda pasada, 0 `apt-get install`.\n- **EMECAS+++ production desde cero sobre `e286c7e7`: VERDE en 4h33m35s** (`emecas_20261129_090438.log`, hito 28/28).\n  `cache-descargas-vaciar` borró `dist/vendor/falco_0.43.1_amd64.deb` (línea 28); `origen del .deb`: `descarga` en el\n  defender y `cache` en control-1/2/3; **una sola descarga**, la del defender (línea 9366); los tres control, «de la\n  caché (no se baja)» (12962, 13089, 13217). `git diff --stat e286c7e7 main` tras el merge, vacío.\n- Rama `fix/d341-cache-falco` borrada en local y en GitHub (`git merge-base --is-ancestor e286c7e7 main` antes).\n- Archivo: `archivo/parcheadores-d341` (`fdd740b3`, `d341_cache_falco.py`). El mensaje de su commit dice «#PR» en vez de\n  «#207»; no se reescribe.\n\n### Medido DAY341\n- **El .deb de Falco 0.43.1 no declara dependencias**: `apt-cache show falco=0.43.1` y `dpkg-deb -f` del .deb, sin\n  `Depends`, `Pre-Depends` ni `Recommends`. Se instala desde el fichero sin el repositorio de Falco en la VM.\n- **Los tres sha256 coinciden** (`sort -u`, una línea): el del .deb de `dist/vendor/`, el de su `CHECKSUMS` y el campo\n  `SHA256` del índice firmado (`Filename: stable/falco-0.43.1-x86_64.deb`).\n- **El orden de provisión** (log del verde de DAY340): el defender (8418, 9352) antes que control-1, control-2 y\n  control-3 (12945, 13071, 13198). La caché depende de ese orden.\n- **El EMECAS «desde cero» no bajaba Falco**: en el verde de DAY340, «Falco 0.43.1 .deb ya presente en\n  /vagrant/dist/vendor/» (línea 8418). El .deb de corridas anteriores sobrevivía en el Mac y el `CHECKSUMS` se rehacía\n  con él. Desde el #207, cada corrida lo baja una vez.\n- **El YAML de Ruby (Psych, YAML 1.1) lee `yes` como `true`**: `argus_lab_cache_descargas: yes` es válido; `\"false\"`\n  entre comillas, `0` o `\"no\"` son mal formados.\n\n### Deudas\n- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: avanza. Falco hecho (#207). Sigue ABIERTA para los demás productos, cada uno\n  con su `provisioning/<producto>/SHA256` y con `ao_deb_obtener`: wazuh-agent (varias VMs), etcd (3 nodos) y los\n  demás. El orden, por decidir.\n- **DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 — ABIERTA (nueva DAY341, menor)**: `ao_descargar_fijado` hace un solo\n  `apt-get download`. `actualizar_indices` reintenta el `apt-get update`, pero un 503 de download.falco.org (DAY336)\n  justo en la descarga para la corrida. Antes, la caché que sobrevivía entre corridas lo escondía.\n- **DEBT-HARDENED-FALCO-DEB-SIN-HASH-001 — ABIERTA (nueva DAY341)**: `vagrant/hardened-x86/scripts/setup-falco.sh`\n  instala el `falco_*.deb` que haya en `dist/vendor/` sin comprobar su hash; solo lo comprueba `make vendor-download`,\n  si se llama antes. Que compruebe `provisioning/falco/SHA256` él mismo.\n\n### Lecciones DAY341\n- **Una caché que sobrevive entre corridas esconde la descarga**: «desde cero» tiene que incluir la caché. Antes de\n  diseñar, mirar en el log si el artefacto se bajó o ya estaba.\n- **Antes de instalar desde el fichero, leer sus dependencias** (`dpkg-deb -f <deb> Depends Pre-Depends Recommends`):\n  si alguna solo está en el repositorio del tercero, `apt-get install ./<deb>` sin ese repositorio falla.\n- **El defecto del código, el valor del fichero** (DAY308): un «apagado por defecto» que el fichero enciende deja dos\n  verdades. Si cambia lo decidido, cambian los dos.\n- **Un mensaje con un comando también se prueba**: `test_provision_with.sh` cazó un `--provision-with falco` escrito en\n  el mensaje de `vendor-download` (con solo `name:`, «is not a known provisioner»).\n- **Un `git rm` deja el borrado en el índice**: entra en el siguiente commit, aunque el `git add` nombre otros\n  ficheros. Para separar commits, el `git rm` justo antes del commit al que pertenece.\n- **Un YAML booleano se prueba con el parser que lo lee**: Psych acepta `yes` como `true`; no suponer YAML 1.2.\n- **`gh pr create` con un 504**: repetirlo y comprobar después con `gh pr view` que hay un solo PR (DAY341: #207, uno).\n"
    ]
   ]
  },
  {
   "f": "docs/continuity/PROMPT_CONTINUE_CLAUDE.md",
   "sha_partida": "0e37a2859fd40b2c426b7d6852a457c5bf6d178b8c7275e49af95cece482f142",
   "sha_llegada": "c9a9943866d2b7337373bec43d165256fe09d3c900ac9d93477a218046e34411",
   "anclas": [
    [
     "# aRGus NDR — prompt de continuidad DAY341 (sigue de DAY340)\n\n",
     "# aRGus NDR — prompt de continuidad DAY342 (sigue de DAY341)\n\n"
    ],
    [
     "## Dónde estamos\n- **DAY340** (detalle en `docs/BACKLOG.md`, sección DAY340): main en `e7849156` (merge del #205). Entraron:\n  - **#205** (lente pip **D** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001): semgrep 1.187.0 fuera de la base, en el\n    venv opcional `/opt/argus/semgrep` (`make audit-semgrep`; lo usa solo `make audit`), desde\n    `provisioning/semgrep/requirements.txt` (67 wheels cp311 con sha256, comprobados por tres caminos: 67/67).\n    `test-semgrep-instalar`, paso nuevo del EMECAS.\n  - El PR de docs de DAY340 (BACKLOG, esta continuidad y la línea 87 del README).\n- EMECAS+++ desde cero de `be637966`: la primera corrida cayó en el A8 (`FALLA linea 158`; 2 de 19 corridas guardadas);\n  la segunda, **VERDE en 4h41m** (`emecas_20261128_103851.log`). `git diff --stat be637966 main`, vacío. En el lab del\n  verde: en `/usr/local` solo pyarrow 26.0.1; urllib3 1.26.12 y requests 2.28.1, de apt.\n- **Dependabot**: 8 alertas abiertas el 28-nov, todas sobre el lock de semgrep (mcp 1.29.0 ×5, una high;\n  opentelemetry-api 1.37.0 ×2; wcmatch 8.5.2 ×1). Sin arreglo en el lock: semgrep 1.187.0, la última, fija esas tres\n  (DEBT-AUDIT-SEMGREP-DEPENDABOT-001). Cerrarlas o no en GitHub, decisión de Alonso.\n- La deuda madre de terceros sigue ABIERTA con tres lentes nuevas (decisión DAY340): **E** reglas de `suricata-update`,\n  **F** caja de Vagrant sin `box_download_checksum`, **G** reglas `p/c` de `make audit` (y `--metrics off`).\n- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n",
     "## Dónde estamos\n- **DAY341** (detalle en `docs/BACKLOG.md`, sección DAY341): main en `d3f2847d` (merge del #207). Entraron:\n  - **#207** (Falco, primer producto de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001): `provisioning/falco/SHA256` (sha256 del\n    .deb, del índice firmado de Falco); en `lib_apt_oficial.sh`, `ao_deb_obtener` (orígenes `descarga`, `cache`,\n    `directo`) y `ao_instalar_deb_fijado`, genéricas; `falco_instalar.sh ORIGEN`: el defender baja el .deb una vez por\n    corrida a `dist/vendor/` y los control lo toman de ahí (sin él, FALLAN), siempre comprobado con el hash. En\n    `all.yml`, `argus_lab_cache_descargas: true` y su `_descripcion` (defecto del código: `true`). Paso nuevo del EMECAS\n    `cache-descargas-vaciar` tras `vagrant-destroy`; `test-apt-deb-fijado`, también. Fuera `dist/vendor/CHECKSUMS`.\n  - El PR de docs de DAY341 (BACKLOG, esta continuidad y la línea 87 del README).\n- EMECAS+++ desde cero de `e286c7e7`: **VERDE en 4h33m35s** (`emecas_20261129_090438.log`); una sola descarga de Falco\n  (defender), los tres control «de la caché (no se baja)». `git diff --stat e286c7e7 main`, vacío.\n- **Dependabot**: las 8 alertas del lock de semgrep siguen (DEBT-AUDIT-SEMGREP-DEPENDABOT-001); decisión de Alonso.\n- La deuda madre de terceros sigue ABIERTA con las lentes **E** (reglas de `suricata-update`), **F** (caja de Vagrant\n  sin `box_download_checksum`) y **G** (reglas `p/c` de `make audit` y `--metrics off`).\n- Nuevas DAY341: DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 (un 503 en `apt-get download` para la corrida) y\n  DEBT-HARDENED-FALCO-DEB-SIN-HASH-001 (`setup-falco.sh` de la hardened no comprueba el hash).\n- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n"
    ],
    [
     "- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n- Ramas: `fix/d340-semgrep-venv`, borrada. Archivo: `archivo/parcheadores-d340` (parcheador del #205, el de docs y\n  `semgrep_cierre_d340.py`).\n- Lab al cerrar DAY340: el del EMECAS verde.\n- Pendiente de Alonso (DAY336): revocar sesiones y claves en OpenAI y en el proveedor de opencode; vaciar la Papelera.\n",
     "- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n- Ramas: `fix/d341-cache-falco`, borrada. Archivo: `archivo/parcheadores-d341` (`d341_cache_falco.py`; el mensaje de\n  su commit dice «#PR» por «#207») y el parcheador de docs de DAY341.\n- Lab al cerrar DAY341: el del EMECAS verde.\n- Pendiente de Alonso (DAY336): revocar sesiones y claves en OpenAI y en el proveedor de opencode; vaciar la Papelera.\n"
    ],
    [
     "\n## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336, DAY337, DAY338, DAY339 y DAY340)\n1. **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: caché de descargas opcional (apagada por defecto), autoridad el hash del\n   repo, por producto empezando por Falco; partir de `dist/vendor/` (su `CHECKSUMS` hoy es circular). DAY337 midió lo\n   que cuesta no tenerla: 28 min de apt más lento en una corrida.\n2. **Lentes E, F y G** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (nuevas DAY340; el orden entre ellas, por\n",
     "\n## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336, DAY337, DAY338, DAY339, DAY340 y DAY341)\n1. **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, el siguiente producto** (Falco hecho, #207; el orden entre wazuh-agent, etcd\n   y los demás, por decidir): su `provisioning/<producto>/SHA256` desde el canal que firme el mantenedor, y\n   `ao_deb_obtener`/`ao_instalar_deb_fijado` (o su equivalente para ficheros que no son .deb). Una VM descarga, el\n   defender; las demás, de la caché. Antes de diseñar: dependencias del paquete (`dpkg-deb -f`) y si el log enseña que\n   ya se bajaba o «ya estaba». Un producto por PR, con su EMECAS.\n2. **Lentes E, F y G** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (nuevas DAY340; el orden entre ellas, por\n"
    ],
    [
     "   Al cerrar E y F, el README de la línea 87 (hoy las nombra como excepciones).\n3. Menores: DEBT-EMECAS-RESUMEN-APT-001, DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 (partir el CHECK de la línea 158),\n   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001, DEBT-LAB-PROVISION-SCRIPT-MUERTO-001, DEBT-TERCEROS-DESCARGA-COMUN-001,\n",
     "   Al cerrar E y F, el README de la línea 87 (hoy las nombra como excepciones).\n3. Menores: DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001, DEBT-HARDENED-FALCO-DEB-SIN-HASH-001,\n   DEBT-EMECAS-RESUMEN-APT-001, DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 (partir el CHECK de la línea 158),\n   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001, DEBT-LAB-PROVISION-SCRIPT-MUERTO-001, DEBT-TERCEROS-DESCARGA-COMUN-001,\n"
    ],
    [
     "\n## Lecciones medidas (DAY334-340)\n- **Un `pip install` sin versión: dos corridas no prueban lo mismo** (DAY340: 1.186.0 en DAY336, 1.187.0 en DAY339).\n",
     "\n## Lecciones medidas (DAY334-341)\n- **Una caché que sobrevive entre corridas esconde la descarga** (DAY341: el EMECAS «desde cero» no bajaba Falco,\n  «ya presente»): «desde cero» incluye la caché; mirar en el log si el artefacto se bajó.\n- **Antes de instalar desde el fichero, leer sus dependencias** (`dpkg-deb -f <deb> Depends Pre-Depends Recommends`).\n- **El defecto del código, el valor del fichero** (DAY308): si cambia lo decidido, cambian los dos.\n- **Un mensaje con un comando también se prueba** (DAY341: `--provision-with falco` en un mensaje; `falco` solo tiene\n  `name:`).\n- **Un `git rm` deja el borrado en el índice**: entra en el siguiente commit aunque el `git add` nombre otros\n  ficheros; el `git rm`, justo antes del commit al que pertenece.\n- **Psych (YAML 1.1) lee `yes` como `true`**: un booleano se prueba con el parser que lo lee.\n- **`gh pr create` con un 504**: repetirlo y comprobar con `gh pr view` que hay un solo PR.\n- **Un `pip install` sin versión: dos corridas no prueban lo mismo** (DAY340: 1.186.0 en DAY336, 1.187.0 en DAY339).\n"
    ],
    [
     "- Kernels: caja `6.1.0-25-amd64` (6.1.106-3); el del lab, el de la fecha: `6.1.0-54-amd64` (6.1.190-1).\n- Terceros en `provisioning/<producto>/`: Falco 0.43.1, Wazuh 4.14.10-1, Zeek serie 9.0 (hoy 9.0.1-0), ONNX Runtime\n  1.17.1 (NuGet, SHA512), libsodium 1.0.19 (minisign + SHA256), Vault 2.2.1-1 (clave apt `D55C0D1A…CA026560`),\n",
     "- Kernels: caja `6.1.0-25-amd64` (6.1.106-3); el del lab, el de la fecha: `6.1.0-54-amd64` (6.1.190-1).\n- Terceros en `provisioning/<producto>/`: Falco 0.43.1 (`SHA256` del .deb, `7b89e294…`; caché de descargas DAY341),\n  Wazuh 4.14.10-1, Zeek serie 9.0 (hoy 9.0.1-0), ONNX Runtime\n  1.17.1 (NuGet, SHA512), libsodium 1.0.19 (minisign + SHA256), Vault 2.2.1-1 (clave apt `D55C0D1A…CA026560`),\n"
    ],
    [
     "  estrellas).\n- Duraciones EMECAS+++ (verdes): DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:\n  vagrant-up 44m20s, provision 56m23s); DAY336 A+B′ 4h27m; DAY335 siete lentes 4h30m; DAY334 etcd 4h52m, libbpf 4h33m;\n",
     "  estrellas).\n- Duraciones EMECAS+++ (verdes): DAY341 #207 4h33m;\n  DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:\n  vagrant-up 44m20s, provision 56m23s); DAY336 A+B′ 4h27m; DAY335 siete lentes 4h30m; DAY334 etcd 4h52m, libbpf 4h33m;\n"
    ]
   ]
  },
  {
   "f": "README.md",
   "sha_partida": "9cfc60f3192fc50a47b0a3e0fca981734e3724a66ebec66dae52acd7050226e8",
   "sha_llegada": "859936588c3a318f55d556244ef5ec991d7af467b98c682b27a1d2238e92fa89",
   "anclas": [
    [
     "- **`argus-infra`**, the admin tool (a single Python file, standard library only): `init`, `list`, `add`, `del`, `diff`, `verificar`, `deshacer N`. It signs with the admin's own Vault identity, from an authorized CIDR, recorded by Vault's audit device. It is a separate role from day-to-day administration (`admin`, which rotates HMAC keys and cannot sign): measured, `argus-infra` gets 403 reading, rotating or exporting HMAC keys, and the etcd-server gets 403 signing. In the lab it lives on `control-1` and the bootstrap provisions the manifest with it.\n- **Watched \"like hawks\".** The firewall compares the kernel's protected set with the manifest every N seconds (any divergence is an alarm and is reconciled); drops spoofed sources in `raw PREROUTING`, one rule per entry generated from the manifest (a protected source arriving on the wrong interface or with the wrong MAC), with counters and sample packets; reports the applied manifest version in its heartbeat and in `pipeline-status`. **Falco** (on the defender and the three control nodes, with a gate step that requires zero CRITICAL alerts from aRGus' rules since the VMs were created) and **Wazuh** agents (file integrity of configuration, PKI and binaries on every one of those machines; Vault errors, including audit-device failures; disk usage of the audit partition; the firewall's log) report to the Wazuh manager. Third-party software comes from its maintainers and is verified before it is installed: apt packages (Wazuh, Falco, Zeek, Vault, Arrow, Temurin, Jenkins) from the maintainer's signed repository, with the key checked by fingerprint and a pinned version (Zeek, its 9.0 series; Jenkins, not yet pinned); Debian itself from `snapshot.debian.org` at the lab's fixed date; release files (etcd, Kuzu, ONNX Runtime, libsodium) by SHA256, SHA512 or minisign; source builds (libbpf, cpp-httplib, etcd-cpp-apiv3) by commit; Python packages (pyarrow, the ML training environment, semgrep) from lock files with a hash for every wheel of the whole dependency closure. Measured exceptions, tracked as debt: Suricata's ET Open rules (`suricata-update`, fetched at each provision), the Vagrant box (pinned version, no checksum) and the `p/c` ruleset that `make audit` fetches from semgrep's registry.\n- **`pipeline-status` shows real state** for the control plane: etcd-server (systemd and `/health`), each etcd member (healthy, leader, term, lag) and each Vault node. Components on the defender are still checked as processes only.\n",
     "- **`argus-infra`**, the admin tool (a single Python file, standard library only): `init`, `list`, `add`, `del`, `diff`, `verificar`, `deshacer N`. It signs with the admin's own Vault identity, from an authorized CIDR, recorded by Vault's audit device. It is a separate role from day-to-day administration (`admin`, which rotates HMAC keys and cannot sign): measured, `argus-infra` gets 403 reading, rotating or exporting HMAC keys, and the etcd-server gets 403 signing. In the lab it lives on `control-1` and the bootstrap provisions the manifest with it.\n- **Watched \"like hawks\".** The firewall compares the kernel's protected set with the manifest every N seconds (any divergence is an alarm and is reconciled); drops spoofed sources in `raw PREROUTING`, one rule per entry generated from the manifest (a protected source arriving on the wrong interface or with the wrong MAC), with counters and sample packets; reports the applied manifest version in its heartbeat and in `pipeline-status`. **Falco** (on the defender and the three control nodes, with a gate step that requires zero CRITICAL alerts from aRGus' rules since the VMs were created) and **Wazuh** agents (file integrity of configuration, PKI and binaries on every one of those machines; Vault errors, including audit-device failures; disk usage of the audit partition; the firewall's log) report to the Wazuh manager. Third-party software comes from its maintainers and is verified before it is installed: apt packages (Wazuh, Falco, Zeek, Vault, Arrow, Temurin, Jenkins) from the maintainer's signed repository, with the key checked by fingerprint and a pinned version (Zeek, its 9.0 series; Jenkins, not yet pinned); Falco's package is also checked against a SHA256 kept in the repo, downloaded once per run by the defender and installed from that same verified file on the control nodes; Debian itself from `snapshot.debian.org` at the lab's fixed date; release files (etcd, Kuzu, ONNX Runtime, libsodium) by SHA256, SHA512 or minisign; source builds (libbpf, cpp-httplib, etcd-cpp-apiv3) by commit; Python packages (pyarrow, the ML training environment, semgrep) from lock files with a hash for every wheel of the whole dependency closure. Measured exceptions, tracked as debt: Suricata's ET Open rules (`suricata-update`, fetched at each provision), the Vagrant box (pinned version, no checksum) and the `p/c` ruleset that `make audit` fetches from semgrep's registry.\n- **`pipeline-status` shows real state** for the control plane: etcd-server (systemd and `/health`), each etcd member (healthy, leader, term, lag) and each Vault node. Components on the defender are still checked as processes only.\n"
    ]
   ]
  }
 ],
 "nuevos": []
}''')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if not (os.path.isfile("Makefile") and os.path.isfile("Vagrantfile")):
        sys.exit("❌ ejecutar desde la raíz del repo")
    escribir = []  # (ruta, bytes, modo, anclas)
    errores = []
    for m in PLAN["modificados"]:
        f = m["f"]
        try:
            b = open(f, "rb").read()
        except OSError as e:
            errores.append(f"{f}: no se puede leer ({e})")
            continue
        if sha(b) != m["sha_partida"]:
            errores.append(f"{f}: sha256 de partida {sha(b)}; se exige {m['sha_partida']}")
            continue
        t = b.decode("utf-8")
        ok = True
        for i, (vieja, nueva) in enumerate(m["anclas"], 1):
            n = t.count(vieja)
            if n != 1:
                errores.append(f"{f}: el ancla {i} aparece {n} veces (se exige 1)")
                ok = False
                break
            t = t.replace(vieja, nueva)
        if not ok:
            continue
        nb = t.encode("utf-8")
        if sha(nb) != m["sha_llegada"]:
            errores.append(f"{f}: sha256 de llegada {sha(nb)}; se exige {m['sha_llegada']}")
            continue
        escribir.append((f, nb, os.stat(f).st_mode & 0o7777, len(m["anclas"])))
    for n in PLAN["nuevos"]:
        f = n["f"]
        if os.path.exists(f):
            errores.append(f"{f}: ya existe (¿parcheador ya aplicado?)")
            continue
        nb = n["contenido"].encode("utf-8")
        if sha(nb) != n["sha_llegada"]:
            errores.append(f"{f}: sha256 {sha(nb)}; se exige {n['sha_llegada']}")
            continue
        escribir.append((f, nb, n["modo"], None))
    if errores:
        for e in errores:
            print(f"❌ {e}")
        sys.exit("❌ no se ha escrito nada")
    for f, nb, modo, anclas in escribir:
        tmp = f + ".d341-nuevo"
        with open(tmp, "wb") as h:
            h.write(nb)
        os.chmod(tmp, modo)
        os.replace(tmp, f)
        que = f"{anclas} anclas" if anclas is not None else "nuevo"
        print(f"✅ {f}: {que}, modo {oct(modo)}, sha256 {sha(nb)}")
    print(f"✅ {len(escribir)} ficheros")


if __name__ == "__main__":
    main()
