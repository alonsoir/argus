#!/usr/bin/env python3
# scripts/etcd_ha/d344_zeek_clave_api.py -- DAY344, DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001: la clave de Zeek, de la API
# de OBS (zeek_instalar.sh, CLAVE y su test). Se ejecuta desde la raiz del repo. sha256 de partida de cada fichero;
# cada ancla, exactamente 1 vez; nada escrito si algo falla; conserva el modo; imprime el sha256 de llegada.
import hashlib, os, sys, tempfile
EDICIONES = [('scripts/vigilancia/zeek_instalar.sh', '0365d21ab7cc1bcf16a56f9d3c18f11672dac943fda9bc0726c5e2360870bf49', [('  repo_oficial zeek https://download.opensuse.org/repositories/security:/zeek/Debian_12/Release.key "$src/CLAVE" \\\n', '  # [ZEEK-CLAVE-API-D344] DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001: la clave, de la API de OBS y no del espejo. Medido\n  # DAY344: el 2-dic-2026 el espejo segu\xeda dando la clave que caducaba ese d\xeda y la API, la misma huella prorrogada\n  # (sin medir: el espejo la renovar\xeda al volver a publicar el repositorio). Se comprueba igual: la huella de CLAVE.\n  repo_oficial zeek \'https://build.opensuse.org/projects/security:zeek/signing_keys/download?kind=gpg\' "$src/CLAVE" \\\n')]), ('provisioning/zeek/CLAVE', '5efc3f44c9688d2a452aae40c8cad581352920fa2a76eda8469914b84ce308e2', [('# (https://download.opensuse.org/repositories/security:/zeek/Debian_12/Release.key,\n', '# (https://build.opensuse.org/projects/security:zeek/signing_keys/download?kind=gpg, la API de OBS,\n'), ('# Medida DAY330 en la clave que el lab ten\xeda instalada (creada el 23-sep-2024; caduca el 2-dic-2026 12:27 UTC: OBS suele\n# prorrogarla con la MISMA huella, y entonces aqu\xed no cambia nada; una VM aprovisionada antes de la pr\xf3rroga deja de\n# poder hacer apt update contra Zeek hasta que se vuelve a aprovisionar). No la publica nadie m\xe1s (b\xfasqueda DAY330):\n', '# Medida DAY330 en la clave que el lab ten\xeda instalada (creada el 23-sep-2024; caducaba el 2-dic-2026 12:27:55 UTC).\n# DAY344 (2-dic-2026, 06:46 UTC): OBS la prorrog\xf3 con la MISMA huella (autofirma del 18-nov-2026; caduca el\n# 26-ene-2029 12:32:49 UTC), pero solo en la API: el espejo (download.opensuse.org, .../Debian_12/ + Release.key)\n# segu\xeda dando la antigua; su Release, del 11-nov, es anterior a la pr\xf3rroga. Por eso la clave se baja de la API. Una\n# VM aprovisionada con la clave antigua deja de poder hacer apt update contra Zeek hasta que se vuelve a aprovisionar.\n# No la publica nadie m\xe1s (b\xfasqueda DAY330):\n')]), ('scripts/vigilancia/test_zeek_instalar.sh', '5a4b50ae3fc1e38e7fc46ef7baed1b63e010ca5c5024a8ab055c9d7fad6d6d42', [('[ "$total" = 0 ]\n', '\n# [ZEEK-CLAVE-API-D344] la clave, de la API de OBS y no del espejo (el espejo no ten\xeda la pr\xf3rroga, DAY344).\nraiz=$(cd "$(dirname "$0")/../.." && pwd)\nc=$(grep -cF "\'https://build.opensuse.org/projects/security:zeek/signing_keys/download?kind=gpg\'" "$raiz/scripts/vigilancia/zeek_instalar.sh")\nif [ "$c" = 1 ]; then echo "\u2705 zeek_instalar.sh baja la clave de la API de OBS (1 vez)"\nelse echo "\u274c zeek_instalar.sh baja la clave de la API de OBS $c veces (se espera 1)"; total=$((total + 1)); fi\nc=$(grep -c \'Debian_12/Release\\.key\' "$raiz/scripts/vigilancia/zeek_instalar.sh")\nif [ "$c" = 0 ]; then echo "\u2705 zeek_instalar.sh no usa la Release.key del espejo"\nelse echo "\u274c zeek_instalar.sh usa $c veces la Release.key del espejo (se espera 0)"; total=$((total + 1)); fi\n[ "$total" = 0 ]\n')])]

def sha(b): return hashlib.sha256(b).hexdigest()
nuevos = []
for ruta, esperado, cambios in EDICIONES:
    if not os.path.isfile(ruta): sys.exit("FALLA: no encuentro %s (hay que ejecutarlo desde la raiz del repo)" % ruta)
    b = open(ruta, "rb").read()
    if sha(b) != esperado: sys.exit("FALLA: %s tiene sha256 %s, se espera %s; no se escribe nada" % (ruta, sha(b), esperado))
    t = b.decode("utf-8")
    for viejo, nuevo in cambios:
        n = t.count(viejo)
        if n != 1: sys.exit("FALLA: en %s el ancla aparece %d veces (se espera 1); no se escribe nada:\n%s" % (ruta, n, viejo))
        t = t.replace(viejo, nuevo)
    nuevos.append((ruta, t.encode("utf-8")))
for ruta, b in nuevos:
    modo = os.stat(ruta).st_mode & 0o7777
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(ruta) or ".")
    with os.fdopen(fd, "wb") as f: f.write(b)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
for ruta, b in nuevos:
    print("%s  %s" % (sha(open(ruta, "rb").read()), ruta))
print("OK: %d ficheros" % len(nuevos))
