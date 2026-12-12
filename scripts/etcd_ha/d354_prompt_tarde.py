#!/usr/bin/env python3
# DAY354 (tarde) — prompt de continuidad DAY355: lo medido con make test-dual-compilation y el Vault de desarrollo del
# defender, y el lab parado. Solo docs/continuity/PROMPT_CONTINUE_CLAUDE.md.
# Se ejecuta desde la raíz del repo: python3 scripts/etcd_ha/d354_prompt_tarde.py
# sha256 de partida, cada ancla una vez, sha256 de llegada; si algo falla no escribe nada; escribe en el mismo fichero
# (conserva el modo).
import hashlib
import sys

RUTA = "docs/continuity/PROMPT_CONTINUE_CLAUDE.md"
PARTIDA = "5014d646becff8c6cfb70cb7bc385572a42249815bd8773ef1d59f12fac82b68"
LLEGADA = "023b5ed3e9b2de51ca962c6ac62148a3df0880e6b42000f7a869229ce1dab94c"

CAMBIOS = [
    (
        "  - Lab al cerrar DAY354: el del EMECAS verde de `681e9fbc1`.\n",
        "  - Medido por la tarde (lab del EMECAS de `681e9fbc1`), para el arreglo de DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001:\n"
        "    `make test-dual-compilation` sale verde, pero su verde no prueba que compile (cada paso acaba en `make … | tail\n"
        "    -2`: el código de salida es el de `tail`); compila dentro de `plugin-loader/build-enterprise/` y ensucia el árbol\n"
        "    (modificó el trackeado `libplugin_loader.so.1.0.0`, los otros 3 trackeados salieron idénticos, y dejó un\n"
        "    `compile_commands.json` que nadie ignora); y los pasos 3 y 4 dejan `common/build` del pipeline con\n"
        "    `ARGUS_VAULT_ENABLED=ON`. Árbol restaurado a mano (`git restore` y `rm`).\n"
        "  - Lab al cerrar DAY354: el del EMECAS verde de `681e9fbc1`, parado con `make halt` (8 VMs en poweroff, 146 s).\n",
    ),
    (
        "   segunda queda `plugin-loader/build-enterprise/`, medir antes `make test-dual-compilation`),\n",
        "   segunda queda `plugin-loader/build-enterprise/`: PR corto sin EMECAS, con lo medido DAY354 por la tarde: fuera del\n"
        "   índice sus 4 ficheros y el directorio ignorado, `mkdir -p` en el target y que cada paso falle si falla `make`),\n",
    ),
    (
        "  peers 2382, mTLS, RBAC por CN). Vault 2.2.1 (solo en control-1). Clave transit: huella `a1b73e22cf85899a`.\n",
        "  peers 2382, mTLS, RBAC por CN). Vault 2.2.1 en control-1. Además, el defender corre un Vault de desarrollo (medido\n"
        "  DAY354: `vault server -dev`, 2.2.1, `inmem`, `argus-dev-token`, `127.0.0.1:8200`) del que leen `make\n"
        "  test-dual-compilation` y `test-e2e-vault`. Clave transit: huella `a1b73e22cf85899a`.\n",
    ),
]


def main():
    with open(RUTA, "rb") as f:
        datos = f.read()
    h = hashlib.sha256(datos).hexdigest()
    if h != PARTIDA:
        sys.exit(f"ERROR: sha256 de partida de {RUTA}: {h}, esperado {PARTIDA}. Nada escrito.")
    texto = datos.decode("utf-8")
    for viejo, nuevo in CAMBIOS:
        n = texto.count(viejo)
        if n != 1:
            sys.exit(f"ERROR: ancla {viejo[:50]!r}… {n} veces, esperada 1. Nada escrito.")
        texto = texto.replace(viejo, nuevo)
    nuevo = texto.encode("utf-8")
    h = hashlib.sha256(nuevo).hexdigest()
    if h != LLEGADA:
        sys.exit(f"ERROR: sha256 de llegada de {RUTA}: {h}, esperado {LLEGADA}. Nada escrito.")
    with open(RUTA, "wb") as f:  # mismo inodo: conserva el modo
        f.write(nuevo)
    print(f"OK {RUTA} {LLEGADA}")


if __name__ == "__main__":
    main()
