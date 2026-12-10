#!/usr/bin/env python3
# d352_audit_limite_3600.py — [AUDIT-EMECAS-D352] DEBT-AUDIT-EN-EMECAS-001 (decisión de Alonso DAY352):
# argus_audit_llamada_limite_s de 1800 a 3600. Medido en el EMECAS de fix/d352-audit-emecas (pipeline arrancado):
# clang-tidy 1320 s (679 s con el pipeline parado); 1800 dejaba 1,36 veces de margen; 3600, 2,73. El defecto del código
# es el valor del fichero (DAY308): lab_comun.rb y sus tests, también.
#
# Uso, desde la raíz del repo, en la rama fix/d352-audit-emecas: python3 scripts/etcd_ha/d352_audit_limite_3600.py
# Comprueba el sha256 de partida de cada fichero, las veces exactas de cada ancla y el sha256 de llegada; si algo falla
# no escribe nada. Conserva el modo de los ficheros.
import hashlib
import os
import stat
import sys

ALL_YML = [(
    "# copia) usan argus_lab_llamada_vm_limite_s. Medido DAY352 (lab del EMECAS de c29c4d9dd, desde el Mac): audit-semgrep\n"
    "# desde cero 42,7 s, audit-clang-tidy-instalar 11,8 s, audit-static 48,0 s, audit-taint 43,8 s; la más larga,\n"
    "# audit-clang-tidy, 686 s (DAY351). Valor elegido: 1800 (2,62 veces 686). Entero [60, 7200]. Ausente o mal: 1800,\n"
    "# avisando. Lo valida scripts/emecas/lab_comun.rb.\n"
    "argus_audit_llamada_limite_s: 1800\n",
    "# copia) usan argus_lab_llamada_vm_limite_s. Medido DAY352 (lab del EMECAS de c29c4d9dd, desde el Mac, pipeline\n"
    "# parado): audit-semgrep desde cero 42,7 s, audit-clang-tidy-instalar 11,8 s, audit-static 48,0 s, audit-taint\n"
    "# 43,8 s; la más larga, audit-clang-tidy, 686 s (DAY351) y 679 s (DAY352). Dentro del EMECAS, con el pipeline\n"
    "# arrancado (DAY352): clang-tidy 1320 s, make audit 23m48s. Valor elegido: 3600 (2,73 veces 1320). Entero [60, 7200].\n"
    "# Ausente o mal: 3600, avisando. Lo valida scripts/emecas/lab_comun.rb.\n"
    "argus_audit_llamada_limite_s: 3600\n",
    1,
)]

LAB_COMUN = [
    ("#                                  (contrib/audit/audit.mk). Falta o mal -> 1800, con aviso.\n",
     "#                                  (contrib/audit/audit.mk). Falta o mal -> 3600, con aviso.\n", 1),
    ("  AUDIT_LIMITE_DEFECTO = 1800  # [AUDIT-EMECAS-D352] el mismo valor que trae all.yml (DAY308)\n",
     "  AUDIT_LIMITE_DEFECTO = 3600  # [AUDIT-EMECAS-D352] el mismo valor que trae all.yml (DAY308)\n", 1),
]

# en los tests, cada 1800 es el defecto: pasan a 3600 todos (12, contados)
TEST_LAB_COMUN = [("1800", "3600", 12)]

CAMBIOS = [
    ("ansible/inventory/group_vars/all.yml", ALL_YML),
    ("scripts/emecas/lab_comun.rb", LAB_COMUN),
    ("scripts/emecas/test_lab_comun.rb", TEST_LAB_COMUN),
]

SHA = {
    "ansible/inventory/group_vars/all.yml": ("074aa6c84051657534c721ea9dbe4be9d89ae5cb05cf65caa7259d5196243728", "94ad00521a626a5b016a31cb909d94284ef292488b36412851696d0163c4a4e9"),
    "scripts/emecas/lab_comun.rb": ("bcb0396b09ec1888185b794e539a01ea0d91e2b43252ba0e7b28b73a7f244610", "d63a4ccd0af7a8031d1aebf9bc0e1423bfa9489076da4b7938d99ab04299661e"),
    "scripts/emecas/test_lab_comun.rb": ("b420888f92cca64b3103853cbd19aa6885941880ae7de2a52f783e86184612ad", "72ef7bc47535815c9c0e5f7018e1bd94017e7667a2100ef308542a5ff8e1e670"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    calcular = os.environ.get("D352_CALCULAR") == "1"  # solo para calcular la tabla SHA; nunca al aplicar
    escribir, fallos = {}, []
    for ruta, anclas in CAMBIOS:
        with open(ruta, "rb") as f:
            antes = f.read()
        if not calcular and sha(antes) != SHA[ruta][0]:
            fallos.append(f"{ruta}: sha256 de partida {sha(antes)}, se esperaba {SHA[ruta][0]}")
            continue
        texto = antes.decode("utf-8")
        for i, (viejo, nuevo, veces) in enumerate(anclas):
            n = texto.count(viejo)
            if n != veces:
                fallos.append(f"{ruta}: ancla {i} aparece {n} veces (se esperaban {veces})")
                continue
            texto = texto.replace(viejo, nuevo)
        despues = texto.encode("utf-8")
        if not calcular and sha(despues) != SHA[ruta][1]:
            fallos.append(f"{ruta}: sha256 de llegada {sha(despues)}, se esperaba {SHA[ruta][1]}")
        escribir[ruta] = (antes, despues)
    if calcular:
        for ruta, (antes, despues) in escribir.items():
            print(f'    "{ruta}": ("{sha(antes)}", "{sha(despues)}"),')
        print("fallos:", fallos)
        return 0 if not fallos else 1
    if fallos:
        for x in fallos:
            print("❌", x)
        print("❌ nada escrito")
        return 1
    for ruta, (_, despues) in escribir.items():
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
        tmp = ruta + ".d352.tmp"
        with open(tmp, "wb") as f:
            f.write(despues)
        os.chmod(tmp, modo)
        os.replace(tmp, ruta)
        print(f"✅ {ruta} (modo {oct(modo)})")
    print("✅ d352_audit_limite_3600: hecho")
    return 0


if __name__ == "__main__":
    sys.exit(main())
