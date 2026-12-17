#!/bin/bash
# [MONTAJE-VAGRANT-D359] (dentro de cada VM) montaje_vagrant.sh lo lanza por su ruta, sin bash delante: si el montaje no
# da permiso de ejecución, ni arranca. En git va en 644 a propósito: el permiso lo tiene que dar el montaje.
set -u
echo "fichero=$(stat -c %a "$0")"
echo "dir=$(stat -c %a "$(dirname "$0")")"
