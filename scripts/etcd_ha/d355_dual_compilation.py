#!/usr/bin/env python3
# d355_dual_compilation.py — DAY355, DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 (lo que queda: plugin-loader/build-enterprise).
# Cambia Makefile y .gitignore; no toca el índice (el git rm --cached va aparte, a mano).
#  Makefile: en test-dual-compilation, los 4 pasos con «vagrant ssh defender -c», «set -o pipefail» (el código de salida
#            de «make | tail -2» era el de tail) y, en el paso 2, «mkdir -p» de build-enterprise antes del cd;
#            nuevo target test-dual-compilation-receta (fuera del EMECAS), con su .PHONY propio.
#  .gitignore: plugin-loader/build-enterprise/ tras «*/build/».
# Uso, desde la raíz del repo: python3 scripts/etcd_ha/d355_dual_compilation.py
# Comprueba el sha256 de partida de los dos ficheros y cada ancla las veces exactas; si algo falla, no escribe nada.
# Conserva el modo de cada fichero.
import hashlib, os, sys

PARTIDA = {
    "Makefile": "ca87a9c3146d151dfb2e59c8d9aa74feed649991c9de789f3fda308be16bbc41",
    ".gitignore": "cb31756b2ed0bdb092b76cd53fff85c8ae57ea06038666e553577d210ad2ef29",
}
T = "\t"

P1_VIEJO = (T + '@vagrant ssh -c "cd /vagrant/plugin-loader/build && cmake -DCMAKE_BUILD_TYPE=Debug .. > /dev/null 2>&1 '
            '&& make -j$$(nproc) 2>&1 | tail -2"\n')
P1_NUEVO = (T + '@vagrant ssh defender -c "set -o pipefail && cd /vagrant/plugin-loader/build && cmake -DCMAKE_BUILD_TYPE=Debug '
            '.. > /dev/null 2>&1 && make -j$$(nproc) 2>&1 | tail -2"\n')
P2_VIEJO = (T + "@vagrant ssh -c 'PUBKEY_HEX=$$(VAULT_ADDR=http://127.0.0.1:8200 VAULT_TOKEN=argus-dev-token vault kv get "
            "-field=hex secret/argus/enterprise/vendor-pubkey) && cd /vagrant/plugin-loader/build-enterprise && cmake "
            "-DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=ON -DARGUS_ENTERPRISE_PUBKEY_HEX=$$PUBKEY_HEX .. > /dev/null 2>&1 "
            "&& make -j$$(nproc) 2>&1 | tail -2'\n")
P2_NUEVO = (T + "@vagrant ssh defender -c 'set -o pipefail && PUBKEY_HEX=$$(VAULT_ADDR=http://127.0.0.1:8200 "
            "VAULT_TOKEN=argus-dev-token vault kv get -field=hex secret/argus/enterprise/vendor-pubkey) && mkdir -p "
            "/vagrant/plugin-loader/build-enterprise && cd /vagrant/plugin-loader/build-enterprise && cmake "
            "-DCMAKE_BUILD_TYPE=Debug -DARGUS_VAULT_ENABLED=ON -DARGUS_ENTERPRISE_PUBKEY_HEX=$$PUBKEY_HEX .. > /dev/null 2>&1 "
            "&& make -j$$(nproc) 2>&1 | tail -2'\n")
P3_VIEJO = (T + '@vagrant ssh -c "cd /vagrant/common/build && cmake -DARGUS_VAULT_ENABLED=OFF .. > /dev/null 2>&1 '
            '&& make -j$$(nproc) 2>&1 | tail -2"\n')
P3_NUEVO = (T + '@vagrant ssh defender -c "set -o pipefail && cd /vagrant/common/build && cmake -DARGUS_VAULT_ENABLED=OFF '
            '.. > /dev/null 2>&1 && make -j$$(nproc) 2>&1 | tail -2"\n')
P4_VIEJO = P3_VIEJO.replace("ENABLED=OFF", "ENABLED=ON")
P4_NUEVO = P3_NUEVO.replace("ENABLED=OFF", "ENABLED=ON")

CABECERA_VIEJA = "test-dual-compilation:\n" + T + '@echo ""\n'
CABECERA_NUEVA = (
    "# [DUAL-COMP-D355] DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001: cada paso, con «set -o pipefail» (sin él, el código de\n"
    "# salida de «make | tail -2» es el de tail y un make roto salía verde) y con el nombre de la VM; build-enterprise ya no\n"
    "# está en el índice (lo ignora .gitignore) y el paso 2 lo crea. Fuera del EMECAS; necesita el Vault de desarrollo del\n"
    "# defender. Pendiente: el límite de cada llamada y que los pasos 3 y 4 dejan common/build con ARGUS_VAULT_ENABLED=ON.\n"
    + CABECERA_VIEJA)

SEED_VIEJO = "vault-dev-seed:\n"
SEED_NUEVO = (
    "# [DUAL-COMP-D355] test-dual-compilation-receta (Mac, sin VMs ni red): con vagrant, cmake, make, vault y nproc falsos,\n"
    "# un make roto en cualquiera de los 4 pasos hace fallar test-dual-compilation y para ahí; el paso 2 crea\n"
    "# build-enterprise si falta; las 4 llamadas, a «defender». Cada comprobación, también contra la receta rota a propósito.\n"
    ".PHONY: test-dual-compilation-receta\n"
    "test-dual-compilation-receta:\n"
    + T + "@bash scripts/testing/test_dual_compilation_receta.sh\n\n"
    + SEED_VIEJO)

GI_VIEJO = "*/build/\n"
GI_NUEVO = ("*/build/\n"
            "# [DUAL-COMP-D355] lo crea make test-dual-compilation (paso 2); antes, 4 ficheros trackeados desde DAY162\n"
            "plugin-loader/build-enterprise/\n")

CAMBIOS = {
    "Makefile": [
        (P1_VIEJO, P1_NUEVO, 1), (P2_VIEJO, P2_NUEVO, 1), (P3_VIEJO, P3_NUEVO, 1), (P4_VIEJO, P4_NUEVO, 1),
        (CABECERA_VIEJA, CABECERA_NUEVA, 1), (SEED_VIEJO, SEED_NUEVO, 1),
    ],
    ".gitignore": [(GI_VIEJO, GI_NUEVO, 1)],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if not os.path.isfile("Makefile") or not os.path.isdir("plugin-loader"):
        sys.exit("FALLA: hay que ejecutarlo desde la raíz del repo")
    nuevos = {}
    for nombre, cambios in CAMBIOS.items():
        with open(nombre, "rb") as f:
            datos = f.read()
        if sha(datos) != PARTIDA[nombre]:
            sys.exit(f"FALLA: sha256 de partida de {nombre}: {sha(datos)} (esperado {PARTIDA[nombre]}); nada escrito")
        texto = datos.decode("utf-8")
        for viejo, nuevo, veces in cambios:
            n = texto.count(viejo)
            if n != veces:
                sys.exit(f"FALLA: en {nombre} el ancla sale {n} veces (esperadas {veces}): {viejo[:70]!r}; nada escrito")
            texto = texto.replace(viejo, nuevo)
        nuevos[nombre] = texto.encode("utf-8")
    for nombre, datos in nuevos.items():
        modo = os.stat(nombre).st_mode & 0o7777
        tmp = nombre + ".d355tmp"
        with open(tmp, "wb") as f:
            f.write(datos)
        os.chmod(tmp, modo)
        os.replace(tmp, nombre)
        print(f"{nombre}: escrito, modo {oct(modo)}, sha256 de llegada {sha(datos)}")


main()
