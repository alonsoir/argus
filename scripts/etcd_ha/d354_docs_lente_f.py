#!/usr/bin/env python3
# DAY354 — documentación de la lente F (caja de Vagrant sin hash del fabricante).
# Toca README.md (una frase de la línea 87) y docs/BACKLOG.md (sección DAY354 al final).
# Se ejecuta desde la raíz del repo: python3 scripts/etcd_ha/d354_docs_lente_f.py
# Comprueba el sha256 de partida de cada fichero, que cada ancla aparece las veces exactas y el
# sha256 de llegada; si algo falla, no escribe nada. Escribe en el mismo fichero (conserva el modo).
import hashlib
import os
import sys

README = "README.md"
BACKLOG = "docs/BACKLOG.md"

SHA_PARTIDA = {
    README: "f048ba0ac1d4cdd30c750841ad3236a90611e69b72da374c718ce552776fa3a1",
    BACKLOG: "233a4ff0fe3bdf650e3efac32aaa06639b8d1897bb1740e770f1bcaf44b42171",
}
# Medidos en la copia de Claude (main 0a2ef61) con este mismo parcheador.
SHA_LLEGADA = {
    README: "9ec5892b94248a00ef642cade0c50eaf9961d27aaf47618df5c01e2044b9ccaa",
    BACKLOG: "6a3154f851c58fb54b2634dd8b2be305fddbdc665690247cd766e0e603d509c2",
}

README_VIEJO = "Measured exception, tracked as debt: the Vagrant box (pinned version, no checksum)."
README_NUEVO = (
    "Measured exception, tracked as debt: the Vagrant box `debian/bookworm64` (pinned version, no checksum). "
    "Debian publishes no hash for its Vagrant boxes (the box metadata says `checksum_type: none`, the box is "
    "hosted by HashiCorp, and Debian stopped maintaining its boxes in 2025), and aRGus does not stand in for "
    "the vendor with a hash of its own. The way out, a base box built by the lab from Debian's official cloud "
    "image and checked against Debian's `SHA512SUMS`, is planned together with the move to Debian 13 (trixie), "
    "for which Debian publishes no box."
)

BACKLOG_ANCLA_FINAL = (
    "- **Un ayudante de test que compara la salida de `$(…)` exige también su código de salida**: vacío contra `''` pasaba\n"
    "  (dos casos de rechazo en verde por error, vistos al correr el test antes de entregarlo).\n"
)

BACKLOG_NUEVO = """
---

## DAY354 — Lente F de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001: la caja de Vagrant no tiene hash del fabricante; excepción documentada [CAJA-VAGRANT-D354]

### Hecho DAY354
- Medida la lente F (en el entorno de Claude, sobre main `0a2ef61`): Debian no publica ningún hash de la caja
  `debian/bookworm64`, así que el plan de DAY340 («`box_download_checksum` con el hash que publica Debian») no tiene
  hash que comprobar.
- **Decisión de Alonso DAY354**: no se fija un hash propio de la caja. Un hash calculado por aRGus no es la garantía
  del fabricante, y ponerlo junto a los verificados se leería como si lo fuera. La caja queda como **excepción
  documentada** en el README (línea 87), con la razón; la salida es construir la caja desde la imagen oficial de
  Debian (DEBT-LAB-CAJA-PROPIA-DEBIAN-001, nueva).
- PR solo de documentación (README y BACKLOG), sin EMECAS.

### Medido DAY354
- **Dónde se declara**: `Vagrantfile` raíz, 6 veces (`box = "debian/bookworm64"`, `box_version = "12.20240905.1"`, líneas
  258, 1118, 1196, 1304, 1393 y 1507), sin checksum. Ningún fichero trackeado usa `vagrant box` ni `VAGRANT_HOME`:
  `vagrant destroy` no borra la caja de `~/.vagrant.d`, así que un `box_download_checksum` solo actuaría al bajarla en
  un anfitrión nuevo, no en cada EMECAS.
- **El metadato** (`vagrantcloud.com/api/v2/vagrant/debian/bookworm64`): la 12.20240905.1 trae, en sus dos proveedores
  (virtualbox y libvirt), `checksum: ""` y `checksum_type: "none"`. De las 12 versiones publicadas, solo la entrada
  libvirt de `12.20260519.1` lleva checksum (sha256); ninguna de virtualbox.
- **De dónde sale**: `vagrantcloud.com` redirige dos veces (302) hasta `api.cloud.hashicorp.com/vagrant-archivist`. La
  caja la aloja HashiCorp, no Debian.
- **La caja, bajada en el entorno de Claude**: 347 929 473 bytes (12,8 s), sha256 `631bd358…`; dentro, `Vagrantfile`,
  `box.ovf`, `box.vmdk` (1 320 878 080 bytes, `abe945cf…`) y `metadata.json` (`{"provider": "virtualbox"}`). Solo
  como registro de la medida: no se fija ni se usa para verificar.
- **Debian**: el wiki del equipo cloud (`Teams/Cloud/VagrantBaseBoxes`) lo presenta como trabajo en curso; quien
  mantenía las cajas lo dejó en 2025 (#1104105, abril; lista debian-cloud, agosto: los problemas al subir a HashiCorp
  Cloud Platform) y no hay `trixie64`.
- **La imagen oficial** (`cloud.debian.org/images/cloud/bookworm/latest/`, 85 enlaces): `SHA512SUMS` del fabricante
  junto a `debian-12-genericcloud-amd64` y `debian-12-nocloud-amd64` (`.qcow2`, `.raw`, `.tar.xz` y su `.json`). Ningún
  `.sign`, `.asc` ni `gpg` en el listado. Sin medir: si hay directorios con fecha para fijar una imagen y si el
  `SHA512SUMS` va firmado en otro sitio.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: lente F **medida**: no hay hash del fabricante; la caja queda
  como excepción documentada (README línea 87). Sigue ABIERTA solo por la caja, hasta DEBT-LAB-CAJA-PROPIA-DEBIAN-001.
- **DEBT-LAB-CAJA-PROPIA-DEBIAN-001 — ABIERTA (nueva DAY354, épica)**: la caja base del lab, construida desde la
  imagen cloud oficial de Debian, comprobada contra su `SHA512SUMS` y fijada por fecha; convertida a VirtualBox en el
  lab. Reproducir lo que trae la caja de hoy (usuario `vagrant` y su acceso, Guest Additions, el `grub` de DAY330) y
  medir la diferencia; cambia la base de las 8 VMs; su EMECAS. Va con la migración a Debian 13 (trixie), para la que
  Debian no publica caja; antes, medir si hay firma del `SHA512SUMS` y directorios con fecha. No antes de estabilizar
  (decisión de Alonso DAY353).

### Lecciones DAY354
- **Una lente que pide «el hash del fabricante» empieza midiendo si el fabricante lo publica** (aquí, `checksum_type:
  none` en el metadato): el plan de DAY340 lo daba por hecho.
- **Un hash propio no sustituye al del fabricante** (decisión de Alonso DAY354): fijado junto a los verificados, se lee
  como verificación oficial. Si no hay hash del mantenedor, se dice y se documenta la excepción.
- **`vagrant destroy` no vuelve a bajar la caja**: un checksum de descarga solo actúa en un anfitrión nuevo.
"""


def sha(datos):
    return hashlib.sha256(datos).hexdigest()


def main():
    if not os.path.isfile(README) or not os.path.isfile(BACKLOG):
        sys.exit("ERROR: ejecutar desde la raíz del repo (no encuentro README.md o docs/BACKLOG.md)")
    salida = {}
    for ruta in (README, BACKLOG):
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != SHA_PARTIDA[ruta]:
            sys.exit(f"ERROR: sha256 de partida de {ruta}: {sha(datos)}, esperado {SHA_PARTIDA[ruta]}. Nada escrito.")
        salida[ruta] = datos.decode("utf-8")

    texto = salida[README]
    n = texto.count(README_VIEJO)
    if n != 1:
        sys.exit(f"ERROR: ancla del README {n} veces, esperada 1. Nada escrito.")
    salida[README] = texto.replace(README_VIEJO, README_NUEVO)

    texto = salida[BACKLOG]
    n = texto.count(BACKLOG_ANCLA_FINAL)
    if n != 1 or not texto.endswith(BACKLOG_ANCLA_FINAL):
        sys.exit(f"ERROR: ancla final del BACKLOG {n} veces o no al final. Nada escrito.")
    if "[CAJA-VAGRANT-D354]" in texto:
        sys.exit("ERROR: la sección DAY354 ya está en el BACKLOG. Nada escrito.")
    salida[BACKLOG] = texto + BACKLOG_NUEVO

    for ruta in (README, BACKLOG):
        nuevo = sha(salida[ruta].encode("utf-8"))
        if nuevo != SHA_LLEGADA[ruta]:
            sys.exit(f"ERROR: sha256 de llegada de {ruta}: {nuevo}, esperado {SHA_LLEGADA[ruta]}. Nada escrito.")

    for ruta in (README, BACKLOG):
        with open(ruta, "wb") as f:  # mismo inodo: conserva el modo
            f.write(salida[ruta].encode("utf-8"))
        print(f"OK {ruta} {SHA_LLEGADA[ruta]}")


if __name__ == "__main__":
    main()
