#!/usr/bin/env python3
"""d358_vault_vigia_json.py - [VAULT-VIGIA-D358] arreglo sobre la parte 2 de d358_vault_vigia.py.

test_etcd_server_authz exige que los dos etcd-server.json sean iguales salvo en lo que el test enumera; el del smoke lleva
otros tiempos en autonomy (5 y 10 s). El test los comprueba y los aparta, y el _doc del smoke lo dice.

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d358_vault_vigia_json.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import sys

FICHEROS = [{'antes': 'd9b072a4c781c1e295fe299315deae993de618557b5e63fbafe022cdffdc63fc',
  'despues': 'bc88de86b4f0270b9898f53231020575de14ccbcee3065c6cdc3bd458bef756d',
  'f': 'etcd-server/config/etcd-server.smoke-enterprise.json',
  'trozos': [(1,
              ['  "_doc": "[ETCD-SMOKE-D317] SOLO para los Actos I y III de emecas++ (test-e2e-vault, vault-fault-inject): etcd-server build-vault '
               'en el defender contra el Vault dev, HTTP solo en 127.0.0.1, registro y claves en memoria. No es la configuraci\\u00f3n de '
               'ning\\u00fan despliegue; desaparece con DEBT-VAULT-ENTERPRISE-SMOKE-VM-001. [ETCD-CONFIG-D312] El JSON es la ley: si un campo de '
               'server/secrets/heartbeat falta, tiene otro tipo o est\\u00e1 fuera de rango, el etcd-server avisa con [CONFIG-DEFAULT] y usa el '
               'defecto (el valor de este fichero). Comprobar sin arrancar: etcd-server -c RUTA --check-config. Bloques tls y authz '
               '[ETCD-AUTHZ-D313]: ver su _doc.",'],
              ['  "_doc": "[ETCD-SMOKE-D317] SOLO para los Actos I y III de emecas++ (test-e2e-vault, vault-fault-inject): etcd-server build-vault '
               'en el defender contra el Vault dev, HTTP solo en 127.0.0.1, registro y claves en memoria. No es la configuraci\\u00f3n de '
               'ning\\u00fan despliegue; desaparece con DEBT-VAULT-ENTERPRISE-SMOKE-VM-001. [ETCD-CONFIG-D312] El JSON es la ley: si un campo de '
               'server/secrets/heartbeat falta, tiene otro tipo o est\\u00e1 fuera de rango, el etcd-server avisa con [CONFIG-DEFAULT] y usa el '
               'defecto (el valor de este fichero, salvo en autonomy: ah\\u00ed van los m\\u00ednimos, para el Acto III). Comprobar sin arrancar: '
               'etcd-server -c RUTA --check-config. Bloques tls y authz [ETCD-AUTHZ-D313]: ver su _doc.",'])]},
 {'antes': 'e3e2cb5eff5bff84628b032be8667ea1cc991084d3d43dfb1dc7759f169c0226',
  'despues': '10c52d182cb27fb8f86a5bf7612cb4e81f66469b78e7aae2d10c569ee7009f7b',
  'f': 'etcd-server/tests/test_etcd_server_authz.cpp',
  'trozos': [(317,
              ['    // fuera de los tres modos y de server.host, los dos JSON son iguales'],
              ['    // fuera de los tres modos, de server.host y de los dos tiempos de autonomy, los dos JSON son iguales']),
             (325,
              [],
              ['    // [VAULT-VIGIA-D358] en el smoke, los mínimos del rango: el Acto III de emecas++ espera a que el etcd-server lo vea',
               '    for (auto [campo, valor] : {std::pair{"vault_check_seconds", 5}, std::pair{"notice_seconds", 10}}) {',
               '        EXPECT_EQ(a["autonomy"][campo], valor) << campo;',
               '        a["autonomy"].erase(campo); b["autonomy"].erase(campo);',
               '    }'])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d358_vault_vigia_json.py")
    escribir = []
    for x in FICHEROS:
        try:
            with open(x["f"], "rb") as g:
                b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        if hashlib.sha256(b).hexdigest() != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s no llega al sha256 esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n, x["despues"]))
    for f, n, d in escribir:
        with open(f, "r+b") as g:
            g.write(n)
            g.truncate()
        print(d, "", f)
    print("OK: %d ficheros" % len(escribir))


main()
