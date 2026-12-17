#!/usr/bin/env python3
"""d359_semgrep_1189.py - [SEMGREP-1189-D359] DEBT-AUDIT-SEMGREP-DEPENDABOT-001: semgrep 1.189.0 (corrige 2 de las 8 alertas).

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_semgrep_1189.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import sys

FICHEROS = [{'f': 'provisioning/semgrep/requirements.txt',
  'antes': '10e1740a54a22de3d925cae93979a3bf51f79eae2ce7fae85697dc192bf4d4ed',
  'despues': '2bc43b4e31787b5524cedc223567a72e83cecd904b02011df8518822b3e5aedb',
  'trozos': [(1,
    ['# semgrep (solo lo usa make audit, contrib/audit/audit.mk) en un venv aparte del defender (make audit-semgrep, opcional,',
     '# fuera del EMECAS). El cierre entero, extras incluidos (mcp pide pyjwt[crypto], que trae cryptography): cada paquete con',
     '# su versi\xf3n y el sha256 de su wheel para CPython 3.11 manylinux x86_64 (el del defender, Debian bookworm), comprobados',
     '# DAY340 por tres caminos: pip download en el defender, pip download fuera del lab y la API JSON de PyPI (67 de 67',
     '# iguales; para cryptography vale el fichero manylinux_2_34, el que elige el pip del defender). Se instala con',
     '# --require-hashes --no-deps --only-binary=:all:, as\xed que no entra nada que no est\xe9 aqu\xed. Formato: una l\xednea por paquete,',
     '# <nombre>==<versi\xf3n> --hash=sha256:<64 hex>; lo valida scripts/terceros/semgrep_instalar.sh.',
     '# Versi\xf3n: semgrep 1.187.0, la que ten\xeda el lab el 28-nov-2026 (la provisi\xf3n de antes instalaba la \xfaltima de PyPI).'],
    ['# semgrep (solo lo usa make audit, contrib/audit/audit.mk) en un venv aparte del defender. Lo instala make audit-semgrep:',
     '# fuera de la provisi\xf3n base, y paso del EMECAS desde DAY352. El cierre entero, extras incluidos (mcp pide pyjwt[crypto],',
     '# que trae cryptography): cada paquete con su versi\xf3n y el sha256 de su wheel para CPython 3.11 manylinux x86_64 (el del',
     '# defender, Debian bookworm). Se instala con --require-hashes --no-deps --only-binary=:all:, as\xed que no entra nada que no',
     '# est\xe9 aqu\xed. Formato: una l\xednea por paquete, <nombre>==<versi\xf3n> --hash=sha256:<64 hex>; lo valida',
     '# scripts/terceros/semgrep_instalar.sh.',
     '# Versi\xf3n: semgrep 1.189.0 [SEMGREP-1189-D359]; antes, 1.187.0 (DAY340). Cambian semgrep y opentelemetry-*; los dem\xe1s',
     '# siguen en la versi\xf3n medida DAY340, y salen importlib-metadata, zipp y ruamel-yaml-clib, que ya nadie pide. Los hashes,',
     '# comprobados DAY359 con pip download fuera del lab y la API JSON de PyPI (67 de 67 iguales); en el defender los comprueba',
     '# la propia instalaci\xf3n (--require-hashes).']),
   (31,
    ['importlib-metadata==8.7.1 --hash=sha256:5a1f80bf1daa489495071efbb095d75a634cf28a8bc299581244063b53176151'],
    []),
   (37,
    ['opentelemetry-api==1.37.0 --hash=sha256:accf2024d3e89faec14302213bc39550ec0f4095d1cf5ca688e1bfb1c8612f47',
     'opentelemetry-exporter-otlp-proto-common==1.37.0 --hash=sha256:53038428449c559b0c564b8d718df3314da387109c4d36bd1b94c9a641b0292e',
     'opentelemetry-exporter-otlp-proto-http==1.37.0 --hash=sha256:54c42b39945a6cc9d9a2a33decb876eabb9547e0dcb49df090122773447f1aef',
     'opentelemetry-instrumentation-requests==0.58b0 --hash=sha256:672a0be0bb5b52bea0c11820b35e27edcf4cd22d34abe4afc59a92a80519f8a8',
     'opentelemetry-instrumentation-threading==0.58b0 --hash=sha256:eacc072881006aceb5b9b6831bcdce718c67ef6f31ac0b32bd6a23a94d979b4a',
     'opentelemetry-instrumentation==0.58b0 --hash=sha256:50f97ac03100676c9f7fc28197f8240c7290ca1baa12da8bfbb9a1de4f34cc45',
     'opentelemetry-proto==1.37.0 --hash=sha256:8ed8c066ae8828bbf0c39229979bdf583a126981142378a9cbe9d6fd5701c6e2',
     'opentelemetry-sdk==1.37.0 --hash=sha256:8f3c3c22063e52475c5dbced7209495c2c16723d016d39287dfc215d1771257c',
     'opentelemetry-semantic-conventions==0.58b0 --hash=sha256:5564905ab1458b96684db1340232729fce3b5375a06e140e8904c78e4f815b28',
     'opentelemetry-util-http==0.58b0 --hash=sha256:6c6b86762ed43025fbd593dc5f700ba0aa3e09711aedc36fd48a13b23d8cb1e7'],
    ['opentelemetry-api==1.45.3 --hash=sha256:7b9fcabfdfda5167446caa86641f085915fc1eb7ea9cbd23038c861f6a3c02bf',
     'opentelemetry-exporter-http-transport==0.66b3 --hash=sha256:6816f65f30d5ea6e3d89ead9d17a5e3f7553cb45af2e820c42d16a19f6ec59ed',
     'opentelemetry-exporter-otlp-common==0.66b3 --hash=sha256:3e0e1880e48b709352b0f902034d8c557ffb3258540f2337fb00e37281fbcac0',
     'opentelemetry-exporter-otlp-proto-common==1.45.3 --hash=sha256:6e063da136fe9a1df233eebcb528146c09c887d7e3a17df3c60c68d7d3dca3d3',
     'opentelemetry-exporter-otlp-proto-http==1.45.3 --hash=sha256:47ab5cfa0957f9fb606c02700d32fb7d76c93a95ed2a4ed3acacb477ff5743d6',
     'opentelemetry-instrumentation-logging==0.66b3 --hash=sha256:be774857e9cca1cfa07afbd8310fbf80746b410c4c298e0774d3722cc016b363',
     'opentelemetry-instrumentation-requests==0.66b3 --hash=sha256:746e127859cd9ed72289cf195c3ee5400d490f7e9f03062ee52605d09e1b5651',
     'opentelemetry-instrumentation-threading==0.66b3 --hash=sha256:09fa1112d55752c3f79d6a1d1c770bdb09ec40c32f400f3c08726609802d8457',
     'opentelemetry-instrumentation==0.66b3 --hash=sha256:fed05fca3f372e28ef6d66e0ae128c33cdd822b6926fd9d6ca2a24948b0d3447',
     'opentelemetry-proto==1.45.3 --hash=sha256:2d73eba02afff4d353d07b6c185762cdbf7af8376dd9a6674296e32a9992e6d2',
     'opentelemetry-sdk==1.45.3 --hash=sha256:0d6b4bbcdbc9ef2c1bda5dfcbdd7a57e9a7d2ed36318e31ac7df48bfb46f235d',
     'opentelemetry-semantic-conventions==0.66b3 --hash=sha256:49efda5c92de23ea4e4b52307ec920eebbcab5b77a1b036321371f5a6f75f005',
     'opentelemetry-util-http==0.66b3 --hash=sha256:cc8ac5b422e1f4d999b97818f5c3a7818735a6bc1010c53279cdc2bfd835a62c']),
   (62,
    ['ruamel-yaml-clib==0.2.15 --hash=sha256:617d35dc765715fa86f8c3ccdae1e4229055832c452d4ec20856136acc75053f'],
    []),
   (65,
    ['semgrep==1.187.0 --hash=sha256:ad160ed527bd153b96616814366a6d17f451d37babf75df6705327aede0cc8bd'],
    ['semgrep==1.189.0 --hash=sha256:9e811f0c93b0ca03a3c7400aa9ba9626ff665ca077172070a0d0f97c45f88739']),
   (76,
    ['zipp==4.1.2 --hash=sha256:b30cb6cd253122169c47de245ca24a86bac2a5d3802ba15bf7ba6414eb9e144d'],
    [])]},
 {'f': 'scripts/terceros/test_semgrep_instalar.sh',
  'antes': 'cd5f74a41110f51de5d975e9a701cfe3d05bd16b6ee319c15778ac0099bd94b2',
  'despues': '2162287f8c26ee83a1791aa2b908ff725d9285dcf86a1053feff90dce55036c3',
  'trozos': [(84,
    ['  acepta "la versi\xf3n de semgrep del lock del repo es 1.187.0 (medida DAY340)" test "$(sg_version_lock "$lock")" = 1.187.0'],
    ['  acepta "la versi\xf3n de semgrep del lock del repo es 1.189.0 (medida DAY359)" test "$(sg_version_lock "$lock")" = 1.189.0']),
   (107,
    ['  acepta "el lock tiene 67 paquetes (medido DAY340)" lock_paquetes 67'],
    ['  acepta "el lock tiene 67 paquetes (medido DAY359)" lock_paquetes 67']),
   (110,
    [],
    ['  acepta "opentelemetry-api con las dos alertas de DAY340 corregidas (1.45.2 o posterior de la 1.45)" lock_tiene \'opentelemetry-api==1\\.45\\.([2-9]|[1-9][0-9]+)\''])]},
 {'f': 'scripts/terceros/semgrep_instalar.sh',
  'antes': 'f11dce4df4a625cef52d60d70de90bc0fc25d66488deefd4e4a9b7f5663b83ed',
  'despues': 'e2f278cbc16fa3d69b50d3f8c2b810c1549c4dc5980f719e1df93515d57afa22',
  'trozos': [(8,
    ['# apt. Solo lo usa make audit (contrib/audit/audit.mk). Lo llama make audit-semgrep (opcional).'],
    ['# apt. Solo lo usa make audit (contrib/audit/audit.mk). Lo llama make audit-semgrep (paso del EMECAS).'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_semgrep_1189.py")
    escribir = []
    for x in FICHEROS:
        try:
            with open(x["f"], "rb") as g:
                b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        h = hashlib.sha256(b).hexdigest()
        if h == x["despues"]:
            sys.exit("PARADA: %s ya tiene el cambio (nada escrito)" % x["f"])
        if h != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s: el resultado no es el esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n))
    for f, n in escribir:
        with open(f, "wb") as g:  # sobre el mismo fichero: conserva el modo
            g.write(n)
        print("OK %s  %s" % (hashlib.sha256(n).hexdigest(), f))


main()
