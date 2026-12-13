#!/usr/bin/env python3
# d355_irp_lista.py — DAY355: en common/include/argus/irp_config.hpp, los tres «(i ? "," : "") + x» (const char* +
# string) pasan a dos «+=». Con -O3 -flto -Werror, el GCC 12.2 del defender daba stringop-overflow en lista() y no
# enlazaban firewall-acl-agent, firewall_tests ni test_irp_config_firewall (make pipeline-build, DAY355).
# Uso, desde la raíz: python3 scripts/etcd_ha/d355_irp_lista.py. Si algo no cuadra, no escribe nada; conserva el modo.
import hashlib, os, sys
RUTA = "common/include/argus/irp_config.hpp"
PARTIDA = '72dbc7fc05fc5fc86e0205af986926ca92474c7ad6ccfdaec979e12d424b7da2'
LLEGADA = 'ab5592b21e92b53a529b6d5c5615118edb12f83341b6ccba49f6f90031bf33ad'
PARES = [('    for (size_t i = 0; i < v.size(); ++i) s += (i ? "," : "") + v[i];\n', "    for (size_t i = 0; i < v.size(); ++i) {  // sin const char* + string: GCC 12 -O3 -flto daba stringop-overflow\n        if (i) s += ',';\n        s += v[i];\n    }\n"), ('    for (size_t i = 0; i < v.size(); ++i) s += (i ? "," : "") + std::to_string(v[i]);\n', "    for (size_t i = 0; i < v.size(); ++i) {  // ídem\n        if (i) s += ',';\n        s += std::to_string(v[i]);\n    }\n"), ('        for (size_t i = 0; i < cfg.por_defecto.size(); ++i) c += (i ? ", " : "") + cfg.por_defecto[i];\n', '        for (size_t i = 0; i < cfg.por_defecto.size(); ++i) {  // ídem\n            if (i) c += ", ";\n            c += cfg.por_defecto[i];\n        }\n')]
with open(RUTA, "rb") as f:
    datos = f.read()
if hashlib.sha256(datos).hexdigest() != PARTIDA:
    sys.exit(f"FALLA: sha256 de partida de {RUTA}: {hashlib.sha256(datos).hexdigest()} (esperado {PARTIDA}); nada escrito")
t = datos.decode("utf-8")
for a, b in PARES:
    if t.count(a) != 1:
        sys.exit(f"FALLA: el ancla sale {t.count(a)} veces: {a[:60]!r}; nada escrito")
    t = t.replace(a, b)
out = t.encode("utf-8")
if hashlib.sha256(out).hexdigest() != LLEGADA:
    sys.exit("FALLA: el resultado no da el sha256 de llegada; nada escrito")
modo = os.stat(RUTA).st_mode & 0o7777
with open(RUTA + ".d355tmp", "wb") as f:
    f.write(out)
os.chmod(RUTA + ".d355tmp", modo)
os.replace(RUTA + ".d355tmp", RUTA)
print(f"{RUTA}: escrito, modo {oct(modo)}, sha256 de llegada {LLEGADA}")
