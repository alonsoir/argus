#!/usr/bin/env python3
# fix_d340_docs.py — DAY340, PR de docs (rama docs/d340). En docs/BACKLOG.md, la cabecera de
# DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (D hecha; E, F y G nuevas) y la sección DAY340 al final; en README.md, la
# frase de la línea 87 sobre el software de terceros, por lo medido DAY340; docs/continuity/PROMPT_CONTINUE_CLAUDE.md,
# entera, la de DAY341. Comprueba el sha256 de partida de los tres, cada ancla las veces exactas; si algo falla, no
# escribe nada. Conserva el modo. Uso, desde la raíz del repo: python3 scripts/etcd_ha/fix_d340_docs.py
import hashlib, os, sys, tempfile

PARTIDA = {
    "docs/BACKLOG.md": "c4ac7203ace49387ec571622146835ad17af4bd5826a555625e6264a7b692ae1",
    "README.md": "279d6aea619912759ee154527f15b0b3e34c43c37a6bf392d111b3cfbb92e8f3",
    "docs/continuity/PROMPT_CONTINUE_CLAUDE.md": "85f43ef17f7f8973f2c5a3cae427ba456fefe7af69cfc37c5aa2d2de7226c8b3",
}
CAB_V = 'C hecho DAY338 (#200 pyarrow 26.0.1 con su hash, instalado por la provisión), queda D semgrep; ver DAY336 a DAY338)'
CAB_N = 'C hecho DAY338 (#200 pyarrow 26.0.1 con su hash, instalado por la provisión), D hecho DAY340 (#205 semgrep 1.187.0 a un venv opcional con el lock de su cierre); quedan E (reglas de suricata-update), F (caja de Vagrant sin checksum) y G (reglas p/c de make audit), DAY340; ver DAY336 a DAY340)'
README_V = "All third-party software (Wazuh, Falco, Jenkins) is installed from its maintainer's signed apt repository, with a pinned version and the key checked by fingerprint."
README_N = "Third-party software comes from its maintainers and is verified before it is installed: apt packages (Wazuh, Falco, Zeek, Vault, Arrow, Temurin, Jenkins) from the maintainer's signed repository, with the key checked by fingerprint and a pinned version (Zeek, its 9.0 series; Jenkins, not yet pinned); Debian itself from `snapshot.debian.org` at the lab's fixed date; release files (etcd, Kuzu, ONNX Runtime, libsodium) by SHA256, SHA512 or minisign; source builds (libbpf, cpp-httplib, etcd-cpp-apiv3) by commit; Python packages (pyarrow, the ML training environment, semgrep) from lock files with a hash for every wheel of the whole dependency closure. Measured exceptions, tracked as debt: Suricata's ET Open rules (`suricata-update`, fetched at each provision), the Vagrant box (pinned version, no checksum) and the `p/c` ruleset that `make audit` fetches from semgrep's registry."
SECCION = r'''
## DAY340 — semgrep en su venv con lock de hashes (lente pip D); inventario de lo que aún baja sin verificar [SEMGREP-D340]

### Hecho DAY340
- **#205, `fix/d340-semgrep-venv`** (`94ca3f83`, `ac8ce134`, `be637966`; merge `e7849156`): semgrep sale de la
  provisión base. `provisioning/semgrep/requirements.txt` fija semgrep 1.187.0 y su cierre entero, extras incluidos: 67
  wheels cp311 con su sha256. `scripts/terceros/semgrep_instalar.sh` lo instala como root en el venv
  `/opt/argus/semgrep` con `--require-hashes --no-deps --only-binary=:all:` y comprueba `pip check`, que `pip freeze` es
  exactamente el lock y que la primera línea de `semgrep --version` es la del lock; si ya lo es, no baja nada.
  `contrib/audit/audit.mk`: `SEMGREP_VENV := /opt/argus/semgrep`, target `audit-semgrep` (opcional, fuera del EMECAS) y
  `$(SEMGREP_VENV)/bin/semgrep` en `audit-tools` y en los dos `semgrep scan` de `audit-taint`. `Vagrantfile`: fuera el
  bloque `pip3 install semgrep --break-system-packages`. Test `test-semgrep-instalar` (Mac, sin VMs ni red), paso nuevo
  del EMECAS tras `test-pyarrow-instalar`: 46 casos; los 27 de rechazo fallan contra funciones que lo aceptan todo; antes
  del parcheador fallaban exactamente los 4 de estructura; también con `mawk` 1.3.4.
- **Hashes por tres caminos**: `pip download --only-binary=:all: semgrep==1.187.0` en el defender (venv desechable en
  `/tmp`, 67 wheels), el mismo fuera del lab (67) y la API JSON de PyPI: 67 de 67 iguales. Los dos `pip download` solo
  difieren en el fichero de cryptography 50.0.2 (`manylinux_2_34` en el defender, `manylinux2014` fuera); los dos
  coinciden con PyPI. El lock lleva el del defender, el que elige su pip.
- **En el defender, antes del EMECAS**: `make audit-semgrep` instaló las 67 wheels, `pip check` limpio («No broken
  requirements found»), semgrep 1.187.0; la segunda pasada no bajó nada; `make audit-tools` verde con el venv; `semgrep
  scan --metrics off --config contrib/audit/argus-taint.yml` sobre `firewall-acl-agent/src/core/autonomy_reactor.cpp`:
  2 reglas, 1 fichero, 0 hallazgos.
- **EMECAS+++ production desde cero sobre `be637966`**: la primera corrida (`emecas_20261128_080529.log`) cayó a las
  2h06m en `test-firewall-e2e` (paso 39): `FALLA linea 158` de `test_protegidos_antispoof_root`, 15/16 comprobaciones
  (el A8 intermitente, ver Deudas); `test-semgrep-instalar` había pasado (3 s). La segunda, **VERDE en 4h41m**
  (`emecas_20261128_103851.log`, hito 28/28); el A8, 16/16. `git diff --stat be637966 main` tras el merge, vacío.
- Rama `fix/d340-semgrep-venv` borrada en local y en GitHub (`git merge-base --is-ancestor be637966 main` antes).

### Medido DAY340
- **El cierre de semgrep en el Python del sistema del defender** (lab del EMECAS de DAY339, antes del #205): 63
  paquetes con la raíz; 57 de pip en `/usr/local/lib/python3.11/dist-packages` (la cifra de DAY336) y 6 de apt en
  `/usr/lib/python3/dist-packages`: colorama 0.4.6, idna 3.3, mdurl 0.1.2, packaging 23.0, pygments 2.14.0 y requests
  2.28.1. El recorrido (`semgrep_cierre_d340.py`, en el archivo) no seguía los extras: `mcp` pide `pyjwt[crypto]`, que
  trae cryptography (en el defender, de apt). El cierre real lo da `pip download`: 67 wheels, que añaden cffi 2.1.1,
  charset-normalizer 3.5.3, cryptography 50.0.2 y pycparser 3.12, y traen sus propias idna 3.20, packaging 26.4,
  pygments 2.21.0 y requests 2.34.2.
- **La versión instalada era 1.187.0, no la 1.186.0 de DAY336**: el `pip install semgrep` sin versión bajaba la última
  de PyPI en cada VM nueva (1.187.0 es del 24-nov-2026); dos EMECAS no probaban el mismo código.
- **urllib3 y protobuf**: el `import` resolvía a urllib3 2.8.0 y protobuf 6.33.6 en `/usr/local`. urllib3 tapaba al
  `python3-urllib3` 1.26.12-1+deb12u4 de apt, del que depende (instalado) `python3-requests`, del que dependen a su vez
  python3-dnspython, python3-reportbug, python3-winrm, python3-requests-toolbelt, python3-requests-ntlm,
  python3-requests-kerberos y python3-libcloud. **protobuf no está en apt** (`dpkg-query`: no existe
  `python3-protobuf`): solo existía porque lo traía semgrep. En el repo, nada carga en el Python del sistema un paquete
  que solo traiga semgrep: `protobuf/network_security_pb2.py` es lo único con `google.protobuf` y nadie lo importa
  (`protobuf/generate.sh` solo cuenta sus líneas); cryptography y requests llegan de apt.
- **Después del #205, en el lab del EMECAS verde**: en `/usr/local/lib/python3.11/dist-packages`, solo pyarrow 26.0.1;
  semgrep, fuera del PATH; `/opt/argus/semgrep` no existe (es opcional); urllib3 1.26.12 y requests 2.28.1 de
  `/usr/lib/python3/dist-packages`; `import google.protobuf`, `ModuleNotFoundError`; «Instalando semgrep», 0 veces en el
  log.
- **Dependabot** (`gh api …/dependabot/alerts`, 8 abiertas, todas creadas el 28-nov-2026 y todas sobre
  `provisioning/semgrep/requirements.txt`): mcp 1.29.0, 5 (1 high y 4 medium; parcheada en 1.30.0); opentelemetry-api
  1.37.0, 2 medium (parcheadas en 1.45.1 y 1.45.2); wcmatch 8.5.2, 1 medium (parcheada en 11.2). No se arreglan en el
  lock: semgrep 1.187.0, la última en PyPI, declara `mcp==1.29.0`, `opentelemetry-api~=1.37.0` y `wcmatch~=8.3`. Las
  mismas versiones estaban antes del #205 en `/usr/local` de cada VM; ahora, solo en el venv opcional, que nadie
  instala si no se pide.
- **Inventario de lo que se sigue bajando sin verificar** (en la copia de Claude, main `e7849156`; `git grep` de
  `wget`/`curl`, `git clone`, `pip install`, repositorios apt y `suricata-update`, más `box_*` en el `Vagrantfile`):
  - en lo que corre el lab: **`suricata-update`** (`Vagrantfile:1238`) baja las reglas ET Open en cada provisión de la VM
    `suricata`, sin versión ni hash; **la caja** `debian/bookworm64` tiene `box_version` (`12.20240905.1`) pero no
    `box_download_checksum`;
  - en `make audit`: las reglas `--config p/c`, del registro de semgrep.dev en cada ejecución, sin hash (y, sin medir,
    las métricas que semgrep envía por defecto con reglas del registro);
  - en scripts que no llama nadie: `scripts/install-ml-detector-deps.sh` (CMake 3.25.0 y ONNX Runtime con `wget`),
    `scripts/vagrant-provision.sh` (docker, docker-compose `latest`, backports y experimental) y
    `setup_zeek_experiment.py` (el repositorio apt de Zeek, con la clave por `curl` sin huella);
  - fuera del lab: `.github/workflows/docs.yml` hace `pip install mkdocs-material` sin versión.
  Y una versión sin fijar con el origen verificado: **Jenkins** (`Vagrantfile:675` → `scripts/jenkins/jenkins_instalar.sh`)
  se instala con `apt-get install jenkins`, la última de pkg.jenkins.io; la clave sí va por huella
  (`provisioning/jenkins/` solo tiene `CLAVE`). El README decía «with a pinned version» también para Jenkins: corregido.
  Lo demás que instala el lab llega verificado: apt de terceros con huella de la clave y versión fijada
  (`lib_apt_oficial.sh`), Debian de `snapshot.debian.org` a la fecha del lab, etcd, Kuzu, ONNX Runtime y libsodium por
  SHA256, SHA512 o minisign, libbpf, cpp-httplib y etcd-cpp-apiv3 por commit, y pyarrow, `ml-entreno` y semgrep por lock
  con hashes. El «Vagrantfile, sin descargas sin verificar» de DAY335 se quedaba corto: aquellos `git grep` no veían
  `suricata-update` ni la caja.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. Lente pip **D** hecha (#205). Sigue ABIERTA con tres lentes
  nuevas (decisión de Alonso DAY340): **E**, las reglas de `suricata-update` (versión y hash, o una copia fijada y
  verificada); **F**, la caja de Vagrant (`box_download_checksum` con el hash que publica Debian para la versión
  fijada); **G**, las reglas `p/c` de `make audit` (una copia fijada en el repo, o fuera, y `--metrics off`). Una lente
  por PR.
- **DEBT-AUDIT-SEMGREP-DEPENDABOT-001 — ABIERTA (nueva DAY340)**: las 8 alertas de Dependabot sobre el lock de semgrep
  (ver Medido). No hay arreglo dentro del lock mientras semgrep fije `mcp==1.29.0`, `opentelemetry-api~=1.37.0` y
  `wcmatch~=8.3`. Vigilar cada versión nueva de semgrep; cuando las suelte, subir el lock con los hashes medidos otra
  vez por los tres caminos y su EMECAS. Si se cierran las alertas en GitHub mientras tanto, lo decide Alonso, y con
  la razón escrita (semgrep solo en el venv opcional de `make audit`; nunca se ejecuta `semgrep mcp`).
- **DEBT-TERCEROS-PIP-COMUN-001 — ABIERTA (nueva DAY340, menor)**: `ml_entreno_instalar.sh` (`me_*`),
  `pyarrow_instalar.sh` (`pya_*`) y `semgrep_instalar.sh` (`sg_*`) repiten las funciones de lock (validarlo,
  normalizar nombres como pip, comparar con `pip freeze`, que el `Vagrantfile` no instale con pip). Llevarlas a una
  biblioteca, como `lib_git_fijado.sh`, sin cambiar lo que hacen; un PR con su EMECAS.
- **DEBT-CI-DOCS-PIP-SIN-VERSION-001 — ABIERTA (nueva DAY340, menor)**: `.github/workflows/docs.yml` instala
  `mkdocs-material` sin versión ni hashes (GitHub Actions; no toca el lab).
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001**: se añade `setup_zeek_experiment.py` (raíz del repo; añade el repositorio apt
  de Zeek con la clave por `curl`, sin huella; no lo llama nadie).
- **DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001**: en los logs de corrida guardados (`logs/lab/emecas/emecas_2026*.log`),
  el test aparece en 19 y falla en 2, las dos con `FALLA linea 158`: `emecas_20261124_074510.log` y
  `emecas_20261128_080529.log`.
- **DEBT-LAB-VERSIONES-TERCEROS-001**: se añade Jenkins (sin `provisioning/jenkins/VERSION`; `apt-get install jenkins`
  sin versión), con su EMECAS.
- **DEBT-SEMGREP-CPP-HANG-001**: su «pendiente asociado» (semgrep con pipx en `/home/vagrant/.local/bin`) queda
  sustituido por el venv del #205; el `--metrics off`, con la lente G.

### Lecciones DAY340
- **Un `pip install` sin versión hace que dos corridas no prueben lo mismo** (1.186.0 en DAY336, 1.187.0 en el lab de
  DAY339): fijar es también poder repetir.
- **El cierre de un paquete incluye lo que piden sus extras** (`pyjwt[crypto]` → cryptography): recorrer
  `Requires-Dist` sin extras se queda corto; el cierre real, el de `pip download` en un entorno limpio.
- **El mismo paquete y versión puede bajar otro fichero según el pip y la plataforma** (cryptography `manylinux_2_34`
  frente a `manylinux2014`): el hash del lock, el del fichero que elige el pip donde se instala.
- **Un lock nuevo trae las alertas de Dependabot de su cierre**. Antes de prometer un arreglo, leer en el METADATA del
  paquete raíz si fija sus dependencias por arriba.
- **`git grep` de `wget`/`curl` no ve todas las descargas**: tampoco `suricata-update`, la caja de Vagrant ni las reglas
  de un registro. Inventariar por canal (apt, fichero, git, pip, reglas, cajas).
- **Un fallo conocido en un EMECAS se cuenta antes de repetir** (`FALLA linea N` en todos los logs guardados) y se
  repite el EMECAS entero: el método exige un verde de punta a punta sobre la rama.
- **`git pull` enseña el stat del fast-forward**: no confundirlo con la salida (vacía) del `git diff --stat` que va
  detrás.
'''
CONTINUIDAD = r'''# aRGus NDR — prompt de continuidad DAY341 (sigue de DAY340)

Responde siempre en español. Alonso es el único desarrollador de aRGus NDR (C++20, NDR para infraestructura crítica,
arXiv:2604.04952). Principio: «medir, no votar». El repo es SOLO LECTURA para Claude: Alonso hace commits, push y PR.
Claude no ejecuta en el repo ningún `git` que escriba, ni siquiera `fetch` (DAY333 dejó un `.lock`), ni nada en el Mac.
Raíz del repo en el Mac: `~/CLionProjects/test-zeromq-docker` (remoto `github.com/alonsoir/argus`, público: Claude
puede clonarlo en su entorno para leer y probar, nunca en el Mac).

**Ningún número inventado, jamás** (DAY337): todo sha256, conteo, duración o cifra que se presente como medida sale de
una herramienta ejecutada en la sesión sobre los mismos bytes que se entregan. Si no se ha calculado, se dice («sin
sha256: no lo he calculado»). Un script escrito directamente en el mensaje se guarda y se mide antes de dar su sha256.
**También las cuentas** (DAY339: una resta hecha de cabeza salió 2 millones mal): se ejecutan, no se calculan a ojo.

## Dónde estamos
- **DAY340** (detalle en `docs/BACKLOG.md`, sección DAY340): main en `e7849156` (merge del #205). Entraron:
  - **#205** (lente pip **D** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001): semgrep 1.187.0 fuera de la base, en el
    venv opcional `/opt/argus/semgrep` (`make audit-semgrep`; lo usa solo `make audit`), desde
    `provisioning/semgrep/requirements.txt` (67 wheels cp311 con sha256, comprobados por tres caminos: 67/67).
    `test-semgrep-instalar`, paso nuevo del EMECAS.
  - El PR de docs de DAY340 (BACKLOG, esta continuidad y la línea 87 del README).
- EMECAS+++ desde cero de `be637966`: la primera corrida cayó en el A8 (`FALLA linea 158`; 2 de 19 corridas guardadas);
  la segunda, **VERDE en 4h41m** (`emecas_20261128_103851.log`). `git diff --stat be637966 main`, vacío. En el lab del
  verde: en `/usr/local` solo pyarrow 26.0.1; urllib3 1.26.12 y requests 2.28.1, de apt.
- **Dependabot**: 8 alertas abiertas el 28-nov, todas sobre el lock de semgrep (mcp 1.29.0 ×5, una high;
  opentelemetry-api 1.37.0 ×2; wcmatch 8.5.2 ×1). Sin arreglo en el lock: semgrep 1.187.0, la última, fija esas tres
  (DEBT-AUDIT-SEMGREP-DEPENDABOT-001). Cerrarlas o no en GitHub, decisión de Alonso.
- La deuda madre de terceros sigue ABIERTA con tres lentes nuevas (decisión DAY340): **E** reglas de `suricata-update`,
  **F** caja de Vagrant sin `box_download_checksum`, **G** reglas `p/c` de `make audit` (y `--metrics off`).
- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.
- Ramas: `fix/d340-semgrep-venv`, borrada. Archivo: `archivo/parcheadores-d340` (parcheador del #205, el de docs y
  `semgrep_cierre_d340.py`).
- Lab al cerrar DAY340: el del EMECAS verde.
- Pendiente de Alonso (DAY336): revocar sesiones y claves en OpenAI y en el proveedor de opencode; vaciar la Papelera.

## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336, DAY337, DAY338, DAY339 y DAY340)
1. **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: caché de descargas opcional (apagada por defecto), autoridad el hash del
   repo, por producto empezando por Falco; partir de `dist/vendor/` (su `CHECKSUMS` hoy es circular). DAY337 midió lo
   que cuesta no tenerla: 28 min de apt más lento en una corrida.
2. **Lentes E, F y G** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 (nuevas DAY340; el orden entre ellas, por
   decidir): E, las reglas de `suricata-update` (`Vagrantfile:1238`; hoy, las del día en cada provisión); F,
   `box_download_checksum` para `debian/bookworm64` 12.20240905.1 (el hash, del que publique Debian); G, las reglas
   `p/c` de `audit-taint`, fijadas, y `--metrics off`. Una lente por PR, con su EMECAS (G, sin él: no toca el lab).
   Al cerrar E y F, el README de la línea 87 (hoy las nombra como excepciones).
3. Menores: DEBT-EMECAS-RESUMEN-APT-001, DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 (partir el CHECK de la línea 158),
   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001, DEBT-LAB-PROVISION-SCRIPT-MUERTO-001, DEBT-TERCEROS-DESCARGA-COMUN-001,
   DEBT-LAB-CURL-NODOS-001, DEBT-LAB-HARDENED-VAULT-CLAVE-001, DEBT-MAKE-CHECK-LIBBPF-001,
   DEBT-SNIFFER-LIBBPF-ORDEN-LDCONFIG-001 (RUNPATH o `libbpf.a`; medir con `/proc/<pid>/maps`),
   DEBT-BRONCE-SINTETICO-EN-LAB-001 (medir qué generador escribe `synthetic-*` en el bronce real),
   DEBT-TERCEROS-PIP-COMUN-001 (`me_*`, `pya_*`, `sg_*` a una biblioteca), DEBT-AUDIT-SEMGREP-DEPENDABOT-001 (vigilar
   cada semgrep nuevo), DEBT-CI-DOCS-PIP-SIN-VERSION-001. En DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 entran también
   `scripts/install-ml-detector-deps.sh` y `setup_zeek_experiment.py`. En DEBT-LAB-VERSIONES-TERCEROS-001, Jenkins (se
   instala la última de pkg.jenkins.io; clave por huella, versión sin fijar; medido DAY340).
4. **DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001**: medir cuántos paquetes lleva cada flujo partido en el bronce (un número fijo
   apunta al tope de DEBT-SNIFFER-FLOW-PACKET-CAP-200; un tiempo fijo, a la caducidad de DAY307).
5. **PR2c** (Vault en clúster Raft; se borran `disco-sin-vault.json` y `VIGILANCIA_DISCO_JSON`): épico, partido si se
   puede. Dos o tres semanas (estimación de Alonso).
6. **Cabezas** (decisión de Alonso DAY337): la siguiente es **ransomware**. Su ruta llena la ventana que lee DDoS
   (`ring_consumer.cpp`: `set_aggregator(ransomware_processor_->get_aggregator())`, el único `add_event`), así que se
   mide que DDoS v2 y ransomware funcionan bien a la par. Justo antes de empezarla, un **inventario por cabeza** (DDoS
   v2, ransomware, internal, traffic): qué features consume, de dónde sale cada una (ventana del aggregator,
   estadísticas del flujo u otro sitio) y con qué ventana; después, antes la que comparta ruta y features con las ya
   hechas. La v1 de ransomware no vale (DEBT-RANSOMWARE-ML-HEAD-INERT-001); datos reales en red (DAY195, DAY316): el lab
   no tiene VMs Windows y Atomic Red Team entra con su commit fijado (RESEARCH-MITRE-ATTACK-RANSOMWARE-001). El
   entorno, `make ml-entreno`. `new_external_ips_30s` ya sale con `is_external_ip` medido y sin multicast (DAY339). El
   bronce anterior al 24-jul tiene IPs invertidas en el texto (DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001): no usarlo
   para entrenar sin tratarlo. Después de la v2 de ransomware, investigación: CPU por etapa (captura, extracción, cada
   cabeza) a varias tasas, para decidir entre un ml-detector con todas las cabezas o varios (repartir por flujo, no por
   cabeza; las ventanas compartidas, en un único sniffer).
7. **Documentación** (decidida DAY326): ADR-060 sección 7 y el procedimiento de DEBT-VAULT-SELLADO-ALERTA-001, contra la
   documentación de Vault 2.2.1; ADR-048 (DAY324-329) y ADR-060; y DEBT-DOCS-XGBOOST-001 (ADR-026 Track 1,
   `docs/XGBOOST-VALIDATION.md`, `docs/xgboost/`, README).
8. Por medir: suelo del manifiesto (b) (DEBT-PROTEGIDOS-SUELO-REVAULT-001); después, borrar en el defender
   `/var/lib/ml-defender/firewall-linaje-anterior/`.
9. Otras: DEBT-REPO-PARCHEADORES-EN-MAIN-001 (con `tools/fix_vagrantfile_day160.py` y `fix_firewall_odr.py`),
   DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001 (medir antes `/proc/<pid>/maps`), DEBT-CRYPTO-NONCE-REINICIO-001 (medir
   primero), DEBT-DDOS-COLATERAL-LEGITIMO-001 (después del PR2, antes de REA; para dar por buena la v2),
   DEBT-EMECAS-PROGRESO-REFERENCIA-001, DEBT-EMECAS-ESPERA-ANFITRION-001, DEBT-E2E-VAGRANT-SSH-RESTO-001,
   DEBT-ONNX-RUNTIME-ORIGEN-001 (seguimiento), DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 (marcar, apartar o
   reescribir, nunca en silencio), subir de versión etcd-cpp-apiv3 (v0.15.4) y Temurin 21
   (DEBT-LAB-VERSIONES-TERCEROS-001, cada una con su EMECAS). Ramas locales del Mac con el remoto `gone` (24 en el
   `git branch -vv` de DAY338, de DAY202 a DAY337): revisar y borrar con `git branch -d`.
10. **Subir la fecha de Debian**: un commit que cambia `argus_debian_snapshot` y su EMECAS+++. No a una fecha con el
    `6.1.0-55` mientras el #1154153 siga abierto.
11. **2-dic-2026**: caduca la clave de OBS de Zeek; comprobar que OBS la ha prorrogado con la misma huella.

## Lecciones medidas (DAY334-340)
- **Un `pip install` sin versión: dos corridas no prueban lo mismo** (DAY340: 1.186.0 en DAY336, 1.187.0 en DAY339).
- **El cierre de un paquete incluye sus extras** (DAY340: `mcp` → `pyjwt[crypto]` → cryptography): el cierre real, el de
  `pip download` en un entorno limpio, no un recorrido de `Requires-Dist` sin extras.
- **El hash del lock, el del fichero que elige el pip de destino** (DAY340: cryptography `manylinux_2_34` en el
  defender, `manylinux2014` fuera; los dos en PyPI).
- **Un lock nuevo trae las alertas de Dependabot de su cierre**: antes de prometer un arreglo, leer en el METADATA del
  paquete raíz si fija sus dependencias (`mcp==1.29.0` en semgrep 1.187.0).
- **Inventariar descargas por canal** (apt, fichero, git, pip, reglas, cajas): `git grep -e wget -e curl` no ve
  `suricata-update`, la caja de Vagrant ni las reglas de un registro.
- **Un fallo conocido en el EMECAS**: contar `FALLA linea N` en todos los logs guardados y repetir el EMECAS entero
  (DAY340: A8, 2 de 19, siempre la 158; la repetición, verde).
- **`git pull` enseña el stat del fast-forward**: no es la salida del `git diff --stat` que va detrás.
- **Las cuentas se ejecutan** (DAY339): una resta de cabeza dio 41 430 272 donde eran 39 430 272.
- **Un criterio de «sospechoso» ancho da cifras sin significado** (DAY339: toda IP acabada en `.10` o `.127` contaba
  como «privada al revés»). Antes de contar, calcular lo que daría el azar.
- **`sort | head` con `pipefail` sale con 141** (SIGPIPE): `sed -n '1,Np'`.
- **Mirar el valor tal cual antes de agrupar**: `int(x/86400)` mete en el «día 0» vacíos, negativos y segundos desde
  el arranque. La fecha de modificación de los ficheros fecha lo que la columna no puede.
- **Un parcheador que sustituye un fichero conserva su modo** (`os.replace` dejaba `100644` un `100755`):
  `git diff --summary` vacío antes del `git add`.
- **Antes del EMECAS, `make pipeline-build` y `make test-components` en el defender**: el CMake entero con los flags de
  production; un fallo ahí no cuesta una corrida de 4 h.
- **`gh pr create` siempre con `--title` y `--body-file`**, y con la rama ya en GitHub («Head ref must be a branch» es
  que falta el push); sin `--title` entra en modo interactivo y «Continue in browser» no crea nada.
- **En el Mac, un fichero descargado con el mismo nombre sustituye al anterior** en Descargas (sin `(1)`): el nombre,
  con `shasum`, no supuesto.
- **Un test se prueba también contra el código roto a propósito** (DAY339: con la IP invertida, 9 y 13 fallos; contra
  el código anterior, exactamente los casos nuevos).
- **`/tmp` del Mac no es archivo** (DAY338: se perdieron los parcheadores de DAY336 con un reinicio): todo
  parcheador, también los de documentación, a `scripts/etcd_ha/` y desde ahí, hasta su rama de archivo.
- Un parcheador con ficheros enteros dentro (líneas de miles de caracteres) se entrega como fichero, no con
  `cat <<'EOF'`; Alonso comprueba su sha256 en el Mac antes de ejecutarlo.
- Lo que no se ha medido se dice como predicción; el EMECAS la convierte en medida (DAY338: pip como root en
  `/usr/local`, comprobado en el log).
- Antes de borrar una rama con commits propios: `git merge-base --is-ancestor <commit> main`. Un `git diff` no vacío
  puede ser main por delante (`fix/lab-terceros-vault`, DAY338).
- **Pilas de PRs** (DAY335 #184-#189, DAY336 #193, DAY337 #197: tres veces): mergear un PR cuya base no es main no lo
  lleva a main, y avisar de cambiar la base antes de pulsar no ha bastado. Método desde DAY337 (DAY339 #202+#203: bien):
  el EMECAS se corre sobre la punta de la pila; se abre y mergea el primer PR contra main; el siguiente se abre
  **después**, ya contra main. Al final, `git diff --stat <commit del EMECAS> main` vacío.
- Ningún número sin su medida (ver arriba). Un sha256 que no coincide es motivo para no ejecutar, aunque luego resulte
  que el error estaba en el número.
- Antes de quitar algo de la base, buscar quién lo usa también por debajo: `to_numpy()` de pyarrow necesita numpy
  aunque pyarrow no lo declare. Mejor quitar la dependencia que verificarla.
- `sys.modules['x'] = None` en un test prueba que el código no usa `x` aunque `x` siga instalado.
- Un EMECAS lento: sumar los `Fetched <MB> in <tiempo>` de apt por VM y paso antes de sospechar del PR (DAY337: los
  mismos MB, 3,5 veces más lento).
- En zsh, nada de `<…>` en un comando (lo toma por redirección): escribir el valor; `gh pr view|diff|edit` aceptan el
  nombre de la rama.
- Al aplicar dos piezas seguidas, commitear cada una antes de empezar la siguiente.
- `git grep -e wget -e curl` no ve los `git clone` ni los `pip install`: también son descargas.
- Antes de fijar algo, preguntar quién lo usa (Atomic Red Team, CMake y Crypto++, semgrep: solo `make audit`; el
  entorno ML: nadie del pipeline ni del EMECAS).
- Un `pip install` sin `--upgrade` da por bueno lo de apt: ver a qué fichero resuelve el `import` antes de fijar.
- `--require-hashes` pide el cierre entero: medir el árbol (`pip3 show`, `Requires:`), no solo las versiones (DAY337:
  `six`, que llegaba por apt).
- `vagrant ssh -c` corre como `vagrant`: un `pip install` sin root acaba en `~/.local`.
- `apt-get update` sale con 0 con un repositorio caído: `--error-on=any` (apt 2.6.2 la tiene).
- Un servidor intermitente no deja patrón: contar en los logs por VM y corrida antes de construir hipótesis.
- Un test que falla una vez: repetirlo y contar en los logs antiguos antes de culpar al PR (antispoof A8: 1 de 36).
- Tras destruir el lab, esperar a que la carga a 5 min baje de 6 antes de lanzar (el EMECAS mide en el paso 3).
- El sha256 de algo compilado no es una referencia (etcd-cpp-apiv3 no es reproducible): se contrasta el commit.
- Con dos alternativas de igual prioridad, `update-alternatives` mantiene la que estaba: rutas explícitas.
- Antes del EMECAS, `git status`.
- A las ramas de archivo no se les abre PR: GitHub deja mergearlas con un clic (#171).
- Dos instaladores de lo mismo esconden cuál manda. Lo importante, en un único lugar.
- `ldd` de una biblioteca suelta no dice qué carga un proceso; para eso, `/proc/<pid>/maps`. Si un resultado
  contradice algo que funciona desde hace meses, sospechar primero de la medida.
- `pgrep -f <nombre>` dentro de `vagrant ssh -c` se encuentra a sí mismo: `pgrep -x`.
- Una clave de repositorio sin comprobar se cambia sin que nadie lo vea: huella en `provisioning/<producto>/CLAVE`,
  contrastada con el mantenedor por otro canal. Si el mantenedor no firma, su hash o el commit del tag.
- Antes de afirmar qué hace un `.deb`, abrirlo (`dpkg-deb -e`/`-c`). Antes de predecir, leer el bloque.
- En awk, nada de intervalos `{n}`; los tests del Mac, también con `mawk`.
- Tras cambiar de rama, `git log --oneline -3` antes de commitear; si los commits caen en otra rama,
  `git merge --ff-only`, sin reescribir.
- El log del EMECAS está en `logs/lab/emecas/emecas_<fecha>.log` (y `emecas_actual.log`); el resumen, en
  `logs/lab/emecas/<fecha>T<hora>_emecas+++/resumen.md` (`sed -n '/^## Falló/,$p'`), con un log por paso.
- Los `.py`/`.sh` se entregan como bloque `cat > f <<'EOF'`, con su sha256 comprobado en el sitio.
- Un programa que da a un agente el teclado de tus terminales es un shell remoto: no en el Mac del lab.

## Datos útiles
- Nodos: control-1 `192.168.100.20`, control-2 `.21`, control-3 `.22`; 1024 MB, 2 vCPU. etcd 3.6.16 (cliente 2381,
  peers 2382, mTLS, RBAC por CN). Vault 2.2.1 (solo en control-1). Clave transit: huella `a1b73e22cf85899a`.
- VMs en VirtualBox: `ml-defender-gateway-lab`, `ml-defender-client`, `argus-suricata`, `argus-zeek`, `argus-wazuh`,
  `argus-control-1/2/3`; en Vagrant: `defender`, `client`, `suricata`, `zeek`, `wazuh`, `control-1/2/3`. VirtualBox
  7.2.10; Guest Additions de la caja 6.0.0. Caja `debian/bookworm64` 12.20240905.1 en todas. apt 2.6.2.
- Kernels: caja `6.1.0-25-amd64` (6.1.106-3); el del lab, el de la fecha: `6.1.0-54-amd64` (6.1.190-1).
- Terceros en `provisioning/<producto>/`: Falco 0.43.1, Wazuh 4.14.10-1, Zeek serie 9.0 (hoy 9.0.1-0), ONNX Runtime
  1.17.1 (NuGet, SHA512), libsodium 1.0.19 (minisign + SHA256), Vault 2.2.1-1 (clave apt `D55C0D1A…CA026560`),
  Arrow/Parquet 24.0.0-1 (las 25 claves de `downloads.apache.org/arrow/KEYS`), etcd 3.6.16 (SHA256 `c8c0d96d…`),
  libbpf 1.4.6 (commit `fdf402b3…`), cpp-httplib 0.67.0 (commit `7800c3dc…`), etcd-cpp-apiv3 0.15.3 (commit
  `e31ac4d4…`), Kuzu 0.11.3 (SHA256 `e99f9671…`), Temurin `21.0.7.0.0+6-0` (clave `3B04D753…F8F04B`), pyarrow 26.0.1
  (`provisioning/pyarrow/requirements.txt`, wheel cp311 con sha256), el entorno de entrenamiento ML
  (`provisioning/ml-entreno/requirements.txt`, 10 wheels cp311 con sha256) y semgrep 1.187.0
  (`provisioning/semgrep/requirements.txt`, 67 wheels cp311 con sha256; venv `/opt/argus/semgrep`). Los de git, con
  `scripts/terceros/lib_git_fijado.sh`; los de apt, con `scripts/vigilancia/lib_apt_oficial.sh` (`repo_oficial`,
  `actualizar_indices`, `instalar_fijado`; usa `curl` para la clave). Esperas de apt en `provisioning/apt-oficial/`.
- Python del defender (Python 3.11.2, `python3-venv` en el `apt-get` de Python del `Vagrantfile`): jinja2,
  cryptography, six, requests 2.28.1 y urllib3 1.26.12 de apt; de pip, en `/usr/local`, solo pyarrow 26.0.1, de la
  provisión con su hash (`pyarrow_instalar.sh`; `parquet-convert` solo comprueba), medido DAY340. protobuf no está en
  apt ni hace falta (nadie importa `network_security_pb2.py`). semgrep, solo en su venv opcional
  `/opt/argus/semgrep` (`make audit-semgrep`); `make audit` usa `/opt/argus/semgrep/bin/semgrep`.
  numpy, pandas y scikit-learn, solo en el venv opcional `/opt/argus/ml-entreno` (`make ml-entreno`; pip 23.0.1 de
  Debian; uso: `/opt/argus/ml-entreno/bin/python3 <script>`). La v2 de DDoS se entrenó con sklearn 1.9.0
  (`ddos_v2_fact_rf@day293-f3d6b261`); su consolidado está en `logs/lab/day292/`, fuera del repo (en el Mac).
  `download.falco.org` falla de vez en cuando (503/504).
- Binarios visibles desde el Mac: `ml-detector/build-production/ml-detector`, `sniffer/build-production/sniffer`.
- libsodium: bookworm trae la 1.0.18 (`.so.23`); la nuestra, 1.0.19 (`.so.26`) en `/usr/local`, marca
  `/usr/local/lib/argus-libsodium.verificado`. libbpf: bookworm trae la 1.1.2; la nuestra, 1.4.6 en `/usr/lib64`, marca
  `/usr/local/lib/argus-libbpf.commit`.
- **Orden de bytes de las IPs del sniffer** (medido DAY339): el eBPF ensambla `src_ip`/`dst_ip` como número de host
  (`a<<24|b<<16|c<<8|d`, `sniffer.bpf.c:314-315`); a texto, solo con `ip_host_to_buffer` (`sniffer/include/ip_format.hpp`,
  `htonl` + `inet_ntop`). `is_external_ip` no excluye la clase E ni los demás rangos especiales de IANA (solo RFC 1918,
  loopback, link-local, multicast y broadcast limitado).
- **Bronce del lab**: `/vagrant/logs/correlation` (en el Mac, `logs/correlation`; 38 814 ficheros en DAY339), CSV de 19
  columnas: `source_sensor` 2, `flow_start_sec` 6, `src_ip` 8, `dst_ip` 9 (contadas desde 1). Leerlo entero con perl
  tarda unos 2-3 min en el Mac.
- Llamadas del anfitrión a una VM: `perl scripts/emecas/con_limite.pl <s> vagrant ssh <vm> …`, con
  `argus_lab_llamada_vm_limite_s` (60) de `all.yml`.
- Lanzar EMECAS: con el lab encendido, `vagrant destroy -f` y esperar a que la carga a 5 min baje de 6
  (`sysctl -n vm.loadavg`); después `nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null
  2>&1 &`. Vigilar: `bash scripts/emecas/emecas_watch.sh 60`. Parar: `ps -axo pid,ppid,pgid,command | grep 'make
  emecas'` para el pgid del `make`, y `kill -TERM -<pgid>; sleep 5; kill -KILL -<pgid>`.
- PRs con `gh` (instalado y con sesión; 2.96.0): `gh pr create --base main --head <rama> --title "<t>" --body-file <f>`
  (rama ya subida), `gh pr view <rama> --json number,baseRefName,state`, `gh pr diff <rama> --name-only`; el merge lo
  hace Alonso en la web, con «Create a merge commit». CodeRabbit comenta en cada PR pero no revisa (menos de 10
  estrellas).
- Duraciones EMECAS+++ (verdes): DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:
  vagrant-up 44m20s, provision 56m23s); DAY336 A+B′ 4h27m; DAY335 siete lentes 4h30m; DAY334 etcd 4h52m, libbpf 4h33m;
  DAY333 Vault 4h25m, Arrow 4h37m; DAY332 4h29m; DAY331 4h27m. DAY336 por pasos: vagrant-up 27m, reload 6m, provision
  43m, bootstrap 29m, test-all 14m, lab-e2e 1h48m, mitre-check 10m.
- Anfitrión (MacBook Pro, 16 hilos, 32 GB): sin lab carga ~2-3, swap 0; lab sano carga 5-8, swap hasta 7,2 GB;
  `anfitrion-recursos` (perfil emecas): carga 12, swap 4096 MB.

## Forma de trabajar (siguen en vigor)
- Predicción escrita antes de cada medida; si no sale, parar y mirar. Tests que también prueban que fallan cuando
  deben (y que la herramienta no se salte la prueba). Complejidad lineal como mucho. El JSON es la ley; lo importante,
  en un único lugar (JSON, Makefile, protobuf, Ansible, Jinja2, `provisioning/<producto>/`).
- Parcheadores: sha256 de partida, cada ancla las veces exactas, nada escrito si algo falla, sha256 de llegada,
  conservan el modo; se copian a `scripts/etcd_ha/` y se ejecutan desde ahí, con su sha256 (también los de
  documentación). Lo que lleve tabuladores, por parcheador. Claude los prueba antes en su copia del repo. Al acabar, a
  la rama de archivo del día, solo con push.
- Comandos exactos, en orden, diciendo dónde se ejecutan; salida a `/tmp/…` y `; cat`; no encadenar salidas grandes.
  `git grep`, nunca `grep -rn .` en la raíz. Un commit por cambio lógico, con el mensaje propuesto y `git status`
  antes del `git add`, y `git log` después. Nunca reescribir la historia. Software de terceros solo de sus
  mantenedores, con su hash o firma. Sin usos nuevos de curl. Mientras corre un EMECAS no se aplica nada al repo ni se
  toca el lab. Toda llamada a una VM, con límite.
- Claves privadas nunca en el repo ni por /vagrant.
- **PRs cortos** (decisión de Alonso DAY329): una deuda o un tema por PR, cada uno con su EMECAS; los gordos, solo si
  son de tipo épico. Dos PRs pueden compartir EMECAS si van apilados (y se abren uno tras otro, ver lecciones). Los de
  documentación o que no tocan ni el lab ni el pipeline, sin EMECAS. La documentación puede ir en español; el README,
  en inglés.
- **Entorno** (desde DAY329): Alonso trabaja en local con la Terminal de macOS (zsh); Claude, en su cliente de
  escritorio. En zsh, las variables siempre con llaves (`"${C}:refs/…"`), nada que empiece por `=` sin comillas, y lo
  que lleve bucles o aritmética, mejor dentro de `bash -c '…'`.
'''

def sha(b):
    return hashlib.sha256(b).hexdigest()

def cambia(t, v, n, donde):
    c = t.count(v)
    if c != 1:
        sys.exit(f"❌ {donde}: el ancla aparece {c} veces y se esperaba 1: {v[:80]}")
    return t.replace(v, n)

def main():
    if not os.path.isfile("Makefile") or not os.path.isdir(".git"):
        sys.exit("❌ hay que ejecutarlo desde la raíz del repo")
    txt = {}
    for f, esperado in PARTIDA.items():
        b = open(f, "rb").read()
        if sha(b) != esperado:
            sys.exit(f"❌ {f}: sha256 de partida {sha(b)}, se esperaba {esperado}")
        txt[f] = b.decode("utf-8")
    bl = cambia(txt["docs/BACKLOG.md"], CAB_V, CAB_N, "docs/BACKLOG.md")
    if not bl.endswith("\n"):
        sys.exit("❌ docs/BACKLOG.md no acaba en salto de línea")
    if "## DAY340" in bl:
        sys.exit("❌ docs/BACKLOG.md ya tiene una sección DAY340")
    salida = {
        "docs/BACKLOG.md": bl + SECCION,
        "README.md": cambia(txt["README.md"], README_V, README_N, "README.md"),
        "docs/continuity/PROMPT_CONTINUE_CLAUDE.md": CONTINUIDAD,
    }
    for f, t in salida.items():
        modo = os.stat(f).st_mode & 0o7777
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(f) or ".")
        with os.fdopen(fd, "wb") as h:
            h.write(t.encode("utf-8"))
        os.chmod(tmp, modo)
        os.replace(tmp, f)
    for f in salida:
        print(f"{sha(open(f, 'rb').read())}  {oct(os.stat(f).st_mode & 0o7777)}  {f}")
    print("✅ aplicado")

if __name__ == "__main__":
    main()
