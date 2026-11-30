#!/usr/bin/env python3
# scripts/etcd_ha/d342_docs.py — [CACHE-DESCARGAS-D342] parcheador de documentación de DAY342: BACKLOG (sección
# DAY342, la deuda madre y la corrección de DAY341), continuidad DAY343 y la línea 87 del README. Desde la raíz del
# repo, sobre main 2f8188a7:
#   python3 -I scripts/etcd_ha/d342_docs.py
# Comprueba el sha256 de partida de cada fichero, cada ancla exactamente una vez y el sha256 de llegada; si algo falla
# no escribe NADA. Conserva el modo de los ficheros que modifica; no crea ficheros. No ejecuta git.
import hashlib, json, os, sys

PLAN = json.loads(r'''{
 "modificados": [
  {
   "f": "docs/BACKLOG.md",
   "sha_partida": "0c8b0ee5cf1a39075b6668a1cfcd4891f10011a69d5b70a94d5e87974ca4770e",
   "sha_llegada": "be58a18dcc63c86a7135d4aa8aa5c7ced299a20a0e7645d006c917bd423e574d",
   "anclas": [
    [
     "- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 \u2014 ABIERTA (nueva DAY336; Falco hecho DAY341, #207, encendida por decisi\u00f3n de\n  Alonso DAY341; ver DAY341)**:",
     "- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 \u2014 ABIERTA (nueva DAY336; Falco hecho DAY341, #207, encendida por decisi\u00f3n de\n  Alonso DAY341; el agente de Wazuh, DAY342, #209; ver DAY341 y DAY342)**:"
    ],
    [
     "cach\u00e9 (no se baja)\u00bb (12962, 13089, 13217). `git diff --stat e286c7e7 main` tras el merge, vac\u00edo.\n",
     "cach\u00e9 (no se baja)\u00bb (12962, 13089, 13217). `git diff --stat e286c7e7 main` tras el merge, vac\u00edo. **Corregido\n  DAY342**: no era una sola; el defender volv\u00eda a bajar Falco en el `apt-get install` (l\u00edneas 9362 y 9377 son los dos\n  `Get:`); arreglado en el #209 (ver DAY342).\n"
    ],
    [
     "- **`gh pr create` con un 504**: repetirlo y comprobar despu\u00e9s con `gh pr view` que hay un solo PR (DAY341: #207, uno).\n",
     "- **`gh pr create` con un 504**: repetirlo y comprobar despu\u00e9s con `gh pr view` que hay un solo PR (DAY341: #207, uno).\n\n## DAY342 \u2014 cach\u00e9 de descargas por corrida: el agente de Wazuh, y una sola descarga de verdad [CACHE-DESCARGAS-D342]\n\n### Hecho DAY342\n- **#209, `fix/d342-cache-wazuh-agente`** (`68000017`, `a8671628`; merge `2f8188a7`), segundo producto de\n  DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisi\u00f3n de Alonso DAY342: el agente de Wazuh antes que etcd):\n  - `provisioning/wazuh/SHA256`: el sha256 de `wazuh-agent_4.14.10-1_amd64.deb`, `873cfec3\u202611db94`, del \u00edndice\n    `Packages` firmado de packages.wazuh.com/4.x/apt (clave de `provisioning/wazuh/CLAVE`), le\u00eddo en el defender\n    (`Size: 13599160`). El .deb bajado da ese valor en la VM y en el Mac (`shasum`).\n  - `wazuh_agente_instalar.sh ORIGEN [NOTA]`, como `falco_instalar.sh`: el defender (`descarga`) consigue siempre el\n    .deb, tambi\u00e9n con el agente ya puesto, porque la cach\u00e9 sirve a las dem\u00e1s VMs; las dem\u00e1s (`cache` o `directo`), solo\n    si hay que instalar. El repositorio de Wazuh y su `apt-get update`, solo si hay que bajar (`preparar_repo`). Instala\n    con `ao_instalar_deb_fijado`, con `WAZUH_MANAGER`, `WAZUH_AGENT_NAME` y `WAZUH_AGENT_GROUP` delante de la llamada\n    (bash las pasa a los hijos de la funci\u00f3n: comprobado).\n  - `Vagrantfile`: `ARGUS_LAB_CACHE_ORIGEN` (`cache` con la cach\u00e9 encendida, `directo` apagada), en un \u00fanico sitio y\n    tambi\u00e9n para Falco. El defender pasa `descarga`; client, suricata, zeek y los tres nodos de control,\n    `ARGUS_LAB_CACHE_ORIGEN`. `WAZUH_AGENT_INSTALL` pasa los argumentos (`\"$@\"`).\n  - `ao_instalar_deb_fijado` (segundo commit): antes del `apt-get install`, una copia del .deb comprobado en\n    `/var/cache/apt/archives` (`AO_APT_ARCHIVOS`) con el nombre que apt espera (`paquete_versi\u00f3n_arquitectura.deb`, el\n    epoch como `%3a`), comprobada con `cmp` y borrada al acabar, salga bien o mal; sin poder dejarla, FALLA sin llamar a\n    apt. El log lo dice: \u00ab(copia en /var/cache/apt/archives: apt no lo vuelve a bajar)\u00bb.\n  - `all.yml` y `lab_comun.rb`: la descripci\u00f3n de `argus_lab_cache_descargas` acaba en \u00abHoy: Falco y el agente de\n    Wazuh.\u00bb, la misma en los dos.\n- **Tests**: `test-apt-deb-fijado` 58/58 en el Mac (bash 3.2); sus 18 rechazos fallan contra funciones que lo aceptan\n  todo. Contra el c\u00f3digo roto a prop\u00f3sito: con el script y el `Vagrantfile` de antes, 10 fallos; con el `exit 0` del\n  \u00abnada que hacer\u00bb antes de `ao_deb_obtener`, 1; con el `ao_instalar_deb_fijado` de antes, los 5 casos nuevos que\n  deben fallar. `test-apt-oficial-reintento` y `test_lab_comun.rb` (24/24), verdes.\n- **EMECAS+++ production desde cero sobre `68000017`: VERDE en 4h37m** (`emecas_20261130_090852.log`). **Sobre\n  `a8671628`: VERDE en 4h39m** (`emecas_20261130_153124.log`, hito 28/28). `git diff --stat a8671628 main` tras el\n  merge, vac\u00edo.\n- Rama `fix/d342-cache-wazuh-agente` borrada en local y en GitHub. Archivo: `archivo/parcheadores-d342`\n  (`d342_cache_wazuh_agente.py`, `d342_cache_apt_archivos.py` y el de docs).\n\n### Medido DAY342\n- **El agente de Wazuh se bajaba 7 veces por corrida**, una por VM (verde de DAY341: defender, client, suricata, zeek y\n  control-1/2/3, 13,6 MB cada vez). Su .deb depende de `libc6`, `lsb-release`, `debconf`, `adduser` y `procps`, todos\n  de Debian: en las VMs sin el repositorio de Wazuh salen de los \u00edndices que deja `debian-fecha` (instalado en las 7).\n- **apt vuelve a bajar el .deb local si el repositorio del mantenedor est\u00e1 en las fuentes**: en el defender,\n  `apt-get install -y /vagrant/dist/vendor/<deb>` baj\u00f3 otra vez el paquete del repositorio (misma versi\u00f3n, mismo hash\n  del \u00edndice). Pasaba con Falco desde el #207 (l\u00edneas 9362 y 9377 de `emecas_20261129_090438.log`, 52,2 MB cada vez) y\n  con el agente en la corrida de `68000017` (5809 y 5823). Reproducido en el defender con `apt-get install --reinstall\n  --download-only`: \u00abSe necesita descargar 13,6 MB\u00bb sin la copia, \u00ab0 B/13,6 MB\u00bb con ella en `/var/cache/apt/archives`.\n  En el client, sin el repositorio de Wazuh, apt ya usaba el fichero.\n- **Descargas por red en un EMECAS+++ desde cero** (`Get:` con `https://`): DAY341, el agente 7 y Falco 2;\n  `68000017`, 2 y 2; `a8671628`, 1 y 1, las dos en el defender (l\u00edneas 5810 y 9367). Instalaciones \u00abcopia en\u00bb, 11 (el\n  agente en 7 VMs y Falco en 4).\n- **3 de los 7 agentes reciben su grupo al aprovisionarse**, los de control: defender, client, suricata y zeek se\n  provisionan antes que la VM wazuh y quedan en `pending` (aviso, no fallo, desde DAY321). Igual en DAY341 (3): no es\n  del PR.\n- **`W: Download is performed unsandboxed as root`**: una vez por cada .deb que el defender baja a `/vagrant/dist/vendor`\n  (vboxsf, donde `_apt` no escribe): 1 en DAY341 (Falco), 2 en DAY342 (Falco y el agente). No para nada; el hash se\n  comprueba despu\u00e9s.\n- **Vault se instala en dos VMs**, el defender y control-1 (`Vagrantfile:704` y `:1584`, dentro de `if primero`): dos\n  descargas de 188 MB por corrida, sin medir a\u00fan en el log.\n\n### Deudas\n- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: avanza. Falco (#207) y el agente de Wazuh (#209). Sigue ABIERTA para los\n  dem\u00e1s. Candidatos, por medir con los `Get:` del log: Vault (defender y control-1, 188 MB) y etcd (3 nodos, tarball\n  con `wget`: hace falta el equivalente de `ao_deb_obtener` para ficheros y decidir qui\u00e9n descarga, porque el defender\n  no lo usa). El manager de Wazuh (solo la VM wazuh) no gana nada.\n- **Correcci\u00f3n de DAY341**: el #207 no dej\u00f3 una sola descarga de Falco (ver Medido); arreglado en el #209.\n\n### Lecciones DAY342\n- **apt vuelve a bajar un .deb local si el repositorio del mantenedor est\u00e1 en las fuentes** (DAY342: en el defender,\n  `apt-get install ./<deb>` baj\u00f3 otra vez Falco y el agente de Wazuh, misma versi\u00f3n y mismo hash): una copia comprobada\n  en `/var/cache/apt/archives`, con el nombre que apt espera, lo evita (\u00ab0 B/13,6 MB\u00bb).\n- **\u00abUna sola descarga\u00bb se mide contando los `Get:` por red de todo el log** (DAY342: en DAY341 se mir\u00f3 la l\u00ednea del\n  paso de descarga y se escap\u00f3 la del `apt-get install`).\n- **Antes de predecir un recuento, leer el orden de las VMs** (DAY342: predije 7 agentes con su grupo y eran 3; los\n  cuatro primeros se provisionan antes que el manager, igual que en DAY341).\n- **`vagrant ssh -c` habla el idioma de la VM**: apt escribe `Des:` donde el log del EMECAS escribe `Get:`.\n- **Un comando con un hueco (`FECHA`) no es un comando**: se da con el nombre real.\n"
    ]
   ]
  },
  {
   "f": "README.md",
   "sha_partida": "859936588c3a318f55d556244ef5ec991d7af467b98c682b27a1d2238e92fa89",
   "sha_llegada": "60e5c94f27fb094f29ef2cd6424296c60053690646f184092e689303cc5f5cdb",
   "anclas": [
    [
     "Falco's package is also checked against a SHA256 kept in the repo, downloaded once per run by the defender and installed from that same verified file on the control nodes;",
     "Falco's and the Wazuh agent's packages are also checked against a SHA256 kept in the repo, each downloaded once per run by the defender and installed from that same verified file on the other machines;"
    ]
   ]
  },
  {
   "f": "docs/continuity/PROMPT_CONTINUE_CLAUDE.md",
   "sha_partida": "c9a9943866d2b7337373bec43d165256fe09d3c900ac9d93477a218046e34411",
   "sha_llegada": "21c7e5ff3a9cec89d1c042809dc9e255cece967bcbef8874d710f6c98c5753d4",
   "anclas": [
    [
     "# aRGus NDR \u2014 prompt de continuidad DAY342 (sigue de DAY341)",
     "# aRGus NDR \u2014 prompt de continuidad DAY343 (sigue de DAY342)"
    ],
    [
     "- **DAY341** (detalle en `docs/BACKLOG.md`, secci\u00f3n DAY341): main en `d3f2847d` (merge del #207). Entraron:\n  - **#207** (Falco, primer producto de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001): `provisioning/falco/SHA256` (sha256 del\n    .deb, del \u00edndice firmado de Falco); en `lib_apt_oficial.sh`, `ao_deb_obtener` (or\u00edgenes `descarga`, `cache`,\n    `directo`) y `ao_instalar_deb_fijado`, gen\u00e9ricas; `falco_instalar.sh ORIGEN`: el defender baja el .deb una vez por\n    corrida a `dist/vendor/` y los control lo toman de ah\u00ed (sin \u00e9l, FALLAN), siempre comprobado con el hash. En\n    `all.yml`, `argus_lab_cache_descargas: true` y su `_descripcion` (defecto del c\u00f3digo: `true`). Paso nuevo del EMECAS\n    `cache-descargas-vaciar` tras `vagrant-destroy`; `test-apt-deb-fijado`, tambi\u00e9n. Fuera `dist/vendor/CHECKSUMS`.\n  - El PR de docs de DAY341 (BACKLOG, esta continuidad y la l\u00ednea 87 del README).\n- EMECAS+++ desde cero de `e286c7e7`: **VERDE en 4h33m35s** (`emecas_20261129_090438.log`); una sola descarga de Falco\n  (defender), los tres control \u00abde la cach\u00e9 (no se baja)\u00bb. `git diff --stat e286c7e7 main`, vac\u00edo.\n- **Dependabot**: las 8 alertas del lock de semgrep siguen (DEBT-AUDIT-SEMGREP-DEPENDABOT-001); decisi\u00f3n de Alonso.\n- La deuda madre de terceros sigue ABIERTA con las lentes **E** (reglas de `suricata-update`), **F** (caja de Vagrant\n  sin `box_download_checksum`) y **G** (reglas `p/c` de `make audit` y `--metrics off`).\n- Nuevas DAY341: DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 (un 503 en `apt-get download` para la corrida) y\n  DEBT-HARDENED-FALCO-DEB-SIN-HASH-001 (`setup-falco.sh` de la hardened no comprueba el hash).\n- Siguen abiertas de DAY339: DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n- Ramas: `fix/d341-cache-falco`, borrada. Archivo: `archivo/parcheadores-d341` (`d341_cache_falco.py`; el mensaje de\n  su commit dice \u00ab#PR\u00bb por \u00ab#207\u00bb) y el parcheador de docs de DAY341.\n- Lab al cerrar DAY341: el del EMECAS verde.\n",
     "- **DAY342** (detalle en `docs/BACKLOG.md`, secci\u00f3n DAY342): main en `2f8188a7` (merge del #209). Entraron:\n  - **#209** (segundo producto de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, el agente de Wazuh, y un arreglo de la funci\u00f3n\n    gen\u00e9rica): `provisioning/wazuh/SHA256` (sha256 del .deb de `wazuh-agent` 4.14.10-1, del \u00edndice firmado de Wazuh);\n    `wazuh_agente_instalar.sh ORIGEN [NOTA]`, como Falco; en el `Vagrantfile`, `ARGUS_LAB_CACHE_ORIGEN` (cache o\n    directo, en un \u00fanico sitio; tambi\u00e9n para Falco). `ao_instalar_deb_fijado` deja una copia del .deb comprobado en\n    `/var/cache/apt/archives` antes del `apt-get install`: con el repositorio del mantenedor en las fuentes (el\n    defender), apt volv\u00eda a bajar el paquete (Falco, desde el #207). `test-apt-deb-fijado`, 58 casos.\n  - El PR de docs de DAY342 (BACKLOG, esta continuidad y la l\u00ednea 87 del README).\n- EMECAS+++ desde cero de `a8671628`: **VERDE en 4h39m** (`emecas_20261130_153124.log`). Descargas por red: el agente\n  1 y Falco 1, las dos en el defender (DAY341: 7 y 2); 11 instalaciones \u00abcopia en /var/cache/apt/archives\u00bb. El de\n  `68000017`, VERDE en 4h37m (agente 2, Falco 2). `git diff --stat a8671628 main`, vac\u00edo.\n- **Correcci\u00f3n de DAY341**: el #207 no dej\u00f3 \u00abuna sola descarga\u00bb de Falco; el defender la bajaba dos veces. Corregido en\n  el BACKLOG (secci\u00f3n DAY341) y arreglado en el #209.\n- **Dependabot**: las 8 alertas del lock de semgrep siguen (DEBT-AUDIT-SEMGREP-DEPENDABOT-001); decisi\u00f3n de Alonso.\n- La deuda madre de terceros sigue ABIERTA con las lentes **E** (reglas de `suricata-update`), **F** (caja de Vagrant\n  sin `box_download_checksum`) y **G** (reglas `p/c` de `make audit` y `--metrics off`).\n- Siguen abiertas de DAY341: DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 y DEBT-HARDENED-FALCO-DEB-SIN-HASH-001; de\n  DAY339, DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 y DEBT-BRONCE-SINTETICO-EN-LAB-001.\n- Ramas: `fix/d342-cache-wazuh-agente`, borrada. Archivo: `archivo/parcheadores-d342` (`d342_cache_wazuh_agente.py`,\n  `d342_cache_apt_archivos.py` y el parcheador de docs de DAY342).\n- Lab al cerrar DAY342: el del EMECAS verde de `a8671628`.\n"
    ],
    [
     "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336, DAY337, DAY338, DAY339, DAY340 y DAY341)",
     "## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336, DAY337, DAY338, DAY339, DAY340, DAY341 y DAY342)"
    ],
    [
     "1. **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, el siguiente producto** (Falco hecho, #207; el orden entre wazuh-agent, etcd\n   y los dem\u00e1s, por decidir): su `provisioning/<producto>/SHA256` desde el canal que firme el mantenedor, y\n   `ao_deb_obtener`/`ao_instalar_deb_fijado` (o su equivalente para ficheros que no son .deb). Una VM descarga, el\n   defender; las dem\u00e1s, de la cach\u00e9. Antes de dise\u00f1ar: dependencias del paquete (`dpkg-deb -f`) y si el log ense\u00f1a que\n   ya se bajaba o \u00abya estaba\u00bb. Un producto por PR, con su EMECAS.\n",
     "1. **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, el siguiente producto** (Falco, #207; el agente de Wazuh, #209; el\n   orden entre los dem\u00e1s, por decidir). Antes de elegir, contar en el log del \u00faltimo verde los `Get:` por red de cada\n   artefacto y VM (`grep -n -E 'Get:[0-9]+ https://' logs/lab/emecas/emecas_20261130_153124.log`): lo que se baje en\n   m\u00e1s de una VM es candidato (los de `wget`, como etcd, no salen ah\u00ed). Sin medir: Vault (defender y control-1,\n   188 MB) y etcd (3 nodos, tarball con `wget`; el defender no lo usa, as\u00ed que hay que decidir qui\u00e9n descarga). Su `provisioning/<producto>/SHA256` desde el canal que\n   firme el mantenedor, y `ao_deb_obtener`/`ao_instalar_deb_fijado` (o su equivalente para ficheros que no son .deb).\n   Una VM descarga, el defender; las dem\u00e1s, de la cach\u00e9. Antes de dise\u00f1ar: dependencias del paquete (`dpkg-deb -f`) y\n   si el log ense\u00f1a que ya se bajaba o \u00abya estaba\u00bb. Al comprobarlo, los `Get:` por red de todo el log, tambi\u00e9n los del\n   `apt-get install`. Un producto por PR, con su EMECAS.\n"
    ],
    [
     "## Lecciones medidas (DAY334-341)\n",
     "## Lecciones medidas (DAY334-342)\n- **apt vuelve a bajar un .deb local si el repositorio del mantenedor est\u00e1 en las fuentes** (DAY342: en el defender,\n  `apt-get install ./<deb>` baj\u00f3 otra vez Falco y el agente de Wazuh, misma versi\u00f3n y mismo hash): una copia comprobada\n  en `/var/cache/apt/archives`, con el nombre que apt espera, lo evita (\u00ab0 B/13,6 MB\u00bb).\n- **\u00abUna sola descarga\u00bb se mide contando los `Get:` por red de todo el log** (DAY342: en DAY341 se mir\u00f3 la l\u00ednea del\n  paso de descarga y se escap\u00f3 la del `apt-get install`).\n- **Antes de predecir un recuento, leer el orden de las VMs** (DAY342: predije 7 agentes con su grupo y eran 3; los\n  cuatro primeros se provisionan antes que el manager, igual que en DAY341).\n- **`vagrant ssh -c` habla el idioma de la VM**: apt escribe `Des:` donde el log del EMECAS escribe `Get:`.\n- **Un comando con un hueco (`FECHA`) no es un comando**: se da con el nombre real.\n"
    ],
    [
     "Wazuh 4.14.10-1, Zeek serie 9.0",
     "Wazuh 4.14.10-1 (`SHA256` del .deb del agente, `873cfec3\u2026`; cach\u00e9 de descargas DAY342),\n  Zeek serie 9.0"
    ],
    [
     "- Duraciones EMECAS+++ (verdes): DAY341 #207 4h33m;",
     "- Duraciones EMECAS+++ (verdes): DAY342 #209 4h37m y 4h39m; DAY341 #207 4h33m;"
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
        tmp = f + ".d342d-nuevo"
        with open(tmp, "wb") as h:
            h.write(nb)
        os.chmod(tmp, modo)
        os.replace(tmp, f)
        que = f"{anclas} anclas" if anclas is not None else "nuevo"
        print(f"✅ {f}: {que}, modo {oct(modo)}, sha256 {sha(nb)}")
    print(f"✅ {len(escribir)} ficheros")


if __name__ == "__main__":
    main()
