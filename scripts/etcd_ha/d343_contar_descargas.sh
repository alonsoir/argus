#!/usr/bin/env bash
# d343_contar_descargas.sh LOG — DAY343, DEBT-LAB-TERCEROS-CACHE-CORRIDA-001: descargas por red (Get:N https://) de
# paquetes (no índices) en un log de EMECAS, agrupadas por servidor, paquete y versión, con las VMs que las bajaron.
# Solo lee. La "VM" es lo que el log pone delante de "Get:" (vagrant antepone "    <vm>: ").
set -euo pipefail
LC_ALL=C; export LC_ALL
log=${1:?uso: d343_contar_descargas.sh LOG}
[ -r "$log" ] || { echo "no leo $log"; exit 1; }
awk '
  /Get:[0-9]+ https:\/\// {
    i = index($0, "Get:"); pre = substr($0, 1, i - 1)
    gsub(/^[ \t]+|[ \t:]+$/, "", pre); if (pre == "") pre = "(sin prefijo)"
    n = split(substr($0, i), f, " ")
    # paquete: Get:N URL suite/comp arch pkg arch ver [tam unidad]; un índice (InRelease, Packages...) no lleva la 2.ª arch
    if (n < 9 || f[3] !~ /\// || f[6] !~ /^(amd64|all|i386|arm64)$/) { indices++; next }
    url = f[2]; sub(/^https:\/\//, "", url); sub(/\/.*/, "", url)
    k = url " " f[5] " " f[7] " " f[n-1] " " f[n]
    cuenta[k]++; total++
    if (index(" " vms[k] " ", " " pre " ") == 0) vms[k] = (vms[k] == "" ? pre : vms[k] " " pre)
  }
  END {
    printf "paquetes por red: %d; lineas Get: de indices (no contadas): %d\n", total, indices > "/dev/stderr"
    for (k in cuenta) printf "%3d  %s  <- %s\n", cuenta[k], k, vms[k]
  }' "$log" | sort -k1,1nr -k2
