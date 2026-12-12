#!/usr/bin/env python3
# DAY354 — DEBT-TEST-APT-DEB-FIJADO-TMP-001: test-apt-deb-fijado dejaba 2 tmp.* en /tmp por corrida (los temporales
# del modo directo de ao_deb_obtener, que borra quien llama). Ahora
# limpio() y el trap de salida borran el AO_DEB_TMP de cada caso, y un caso nuevo lo comprueba. No depende de TMPDIR:
# el mktemp -d de macOS no lo respeta (medido DAY354: con TMPDIR=/tmp/x354 creó el temporal en /var/folders/.../T/).
# Se ejecuta desde la raíz del repo: python3 scripts/etcd_ha/d354_test_apt_tmp.py
# sha256 de partida, cada ancla una vez, sha256 de llegada; si algo falla no escribe nada; escribe en el mismo fichero
# (conserva el modo).
import hashlib
import sys

RUTA = "scripts/vigilancia/test_apt_deb_fijado.sh"
PARTIDA = "aadad3f83af1a2ae0f2010659f993ba8d113eb569b99aa2c2e52b9302953ce2d"
LLEGADA = "da19fa981f653c5625f3f82c007ce42e75f0a3cefa5526529e18b7f1912c4b58"

CAMBIOS = [
    (
        "tmp=$(mktemp -d); trap 'rm -rf \"$tmp\"' EXIT\n",
        "tmp=$(mktemp -d); trap 'rm -rf \"$tmp\" \"${AO_DEB_TMP:-}\"' EXIT  # [D354] y el temporal del modo directo\n",
    ),
    (
        "limpio() { rm -rf \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"; mkdir -p \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"\n"
        "  AO_DEB=\"\"; AO_DEB_TMP=\"\"; }\n",
        "limpio() { rm -rf \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"; mkdir -p \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"\n"
        "  [ -z \"${AO_DEB_TMP:-}\" ] || rm -rf \"$AO_DEB_TMP\"; AO_DEB=\"\"; AO_DEB_TMP=\"\"; }\n",
    ),
    (
        "r_directo_malo() { limpio; AO_TEST_CARGA=carga-mala obtener directo; }\n",
        "r_directo_malo() { limpio; AO_TEST_CARGA=carga-mala obtener directo; }\n"
        "# [D354] DEBT-TEST-APT-DEB-FIJADO-TMP-001: el temporal del modo directo existe tras obtener y limpio() lo borra,\n"
        "# esté donde esté (el mktemp -d de macOS no respeta TMPDIR).\n"
        "directo_sin_restos() { local t; limpio; obtener directo || return 1; t=$AO_DEB_TMP\n"
        "  [ -n \"$t\" ] && [ -d \"$t\" ] || return 1; limpio; [ ! -e \"$t\" ]; }\n",
    ),
    (
        "  rechaza \"directo, otros bytes: falla\" r_directo_malo\n",
        "  rechaza \"directo, otros bytes: falla\" r_directo_malo\n"
        "  acepta \"directo: limpio() borra su temporal (no queda nada fuera del test)\" directo_sin_restos\n",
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
