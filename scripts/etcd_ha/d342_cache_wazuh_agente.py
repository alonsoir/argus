#!/usr/bin/env python3
# scripts/etcd_ha/d342_cache_wazuh_agente.py — [CACHE-DESCARGAS-D342] parcheador de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001,
# segundo producto: el agente de Wazuh (decisión de Alonso DAY342). Desde la raíz del repo, sobre main 604eaca4:
#   python3 -I scripts/etcd_ha/d342_cache_wazuh_agente.py
# Comprueba el sha256 de partida de cada fichero, cada ancla exactamente una vez y el sha256 de llegada; si algo falla
# no escribe NADA. Conserva el modo de los ficheros que modifica; el nuevo, 0644. No ejecuta git.
import hashlib, json, os, sys

PLAN = json.loads(r'''{
 "modificados": [
  {
   "f": "scripts/vigilancia/wazuh_agente_instalar.sh",
   "sha_partida": "48fac7e859da3ab5719b032987052bc56e58d8a18c0f0aa56b3529cd3083119c",
   "sha_llegada": "ac5115793404c9fbd0f0b41eac685186de6494de48fdf9074aa0c52b1ca957b1",
   "anclas": [
    [
     "# Se ejecuta EN cada VM con agente, como root: aprovisionador \"wazuh-agent\" del Vagrantfile (run: always), con\n# AGENT_NAME (nombre con el que se registra; su grupo sale de provisioning/wazuh/argus/grupos.tsv en el manager).\n# Lee de provisioning/wazuh/ (nada en el código):\n#   VERSION   versión exacta (X.Y.Z-N)\n#   MANAGER   IPv4 del manager\n#   CLAVE     huella de la clave de firma de Wazuh (lib_apt_oficial.sh)\n# Pasos: 1 si ya está esa versión, fijada, apuntando a MANAGER y en marcha, nada que hacer (rc 0); 2 repo oficial con la\n# clave comprobada; 3 instala (o actualiza/baja) a VERSION y hold; 4 el agente apunta a MANAGER y está en marcha; 5 espera\n",
     "# Se ejecuta EN cada VM con agente, como root: aprovisionador \"wazuh-agent\" del Vagrantfile (run: always), con\n# AGENT_NAME (nombre con el que se registra; su grupo sale de provisioning/wazuh/argus/grupos.tsv en el manager).\n# Uso: wazuh_agente_instalar.sh ORIGEN [NOTA]\n#   ORIGEN  de dónde sale el .deb ([CACHE-DESCARGAS-D342] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, ao_deb_obtener de\n#           lib_apt_oficial.sh, como en falco_instalar.sh): descarga en el defender (lo baja una vez por corrida a la\n#           caché dist/vendor/, que el EMECAS vacía al empezar); en las demás VMs, cache con argus_lab_cache_descargas\n#           encendido (all.yml; sin el .deb en la caché, FALLA) y directo apagado (cada VM lo baja del repositorio de\n#           Wazuh). Medido DAY342: el EMECAS verde de DAY341 lo bajaba 7 veces, una por VM.\n#   NOTA    línea para el log: el valor aplicado de argus_lab_cache_descargas y de dónde sale (la pone el Vagrantfile).\n# Lee de provisioning/wazuh/ (nada en el código):\n#   VERSION   versión exacta (X.Y.Z-N)\n#   SHA256    sha256 del .deb de esa versión: no se instala otro, venga de donde venga\n#   MANAGER   IPv4 del manager\n#   CLAVE     huella de la clave de firma de Wazuh (lib_apt_oficial.sh)\n# Pasos: 1 consigue el .deb de VERSION comprobado con SHA256 (en el defender, siempre: la caché sirve a las demás VMs; en\n# las demás, solo si hay que instalar); si ya está esa versión, fijada, apuntando a MANAGER y en marcha, nada más que\n# hacer (rc 0); 2 el repositorio oficial con la clave comprobada, solo si hay que bajar el .deb; 3 instala (o\n# actualiza/baja) a VERSION desde el .deb y hold; 4 el agente apunta a MANAGER y está en marcha; 5 espera\n"
    ],
    [
     "[ \"$(id -u)\" = 0 ] || fallo \"hay que ejecutarlo como root\"\nNOMBRE=${AGENT_NAME:-}\n",
     "[ \"$(id -u)\" = 0 ] || fallo \"hay que ejecutarlo como root\"\nORIGEN=${1:-}\nNOTA=${2:-}\ncase \"$ORIGEN\" in\n  descarga|cache|directo) ;;\n  *) fallo \"origen del .deb '$ORIGEN' (descarga en el defender; cache o directo en las demás VMs, según argus_lab_cache_descargas)\" ;;\nesac\nCACHE=${VIGILANCIA_WAZUH_CACHE:-/vagrant/dist/vendor}\nNOMBRE=${AGENT_NAME:-}\n"
    ],
    [
     "for f in VERSION MANAGER CLAVE; do",
     "for f in VERSION SHA256 MANAGER CLAVE; do"
    ],
    [
     "grupo ${GRUPO:-default (no está en $GT)}\"\n",
     "grupo ${GRUPO:-default (no está en $GT)}\"\nlog \"origen del .deb: $ORIGEN; caché $CACHE\"\n[ -z \"$NOTA\" ] || log \"$NOTA\"\n"
    ],
    [
     "# 1 nada que hacer\nTENGO=$(dpkg-query -W -f='${Version}' wazuh-agent 2>/dev/null || true)\nFIJADO=$(apt-mark showhold wazuh-agent 2>/dev/null)\nif [ \"$TENGO\" = \"$V\" ] && [ \"$FIJADO\" = wazuh-agent ] && apunta && en_marcha; then\n  log \"OK: wazuh-agent $V ya instalado, fijado, apuntando a $M y en marcha; nada que hacer\"\n",
     "# 2 (solo si hay que bajar el .deb) el repositorio de Wazuh con su clave comprobada y los índices al día.\npreparar_repo() {\n  repo_oficial wazuh https://packages.wazuh.com/key/GPG-KEY-WAZUH \"$SRC/CLAVE\" \\\n    https://packages.wazuh.com/4.x/apt/ \"stable main\" || { log \"FALLA: repositorio de Wazuh\"; return 1; }\n  actualizar_indices || { log \"FALLA: apt-get update\"; return 1; }\n}\nborrar_tmp() { [ -z \"$AO_DEB_TMP\" ] || rm -rf \"$AO_DEB_TMP\"; }\n\n# 1 el .deb comprobado y si queda algo que hacer\nTENGO=$(dpkg-query -W -f='${Version}' wazuh-agent 2>/dev/null || true)\nFIJADO=$(apt-mark showhold wazuh-agent 2>/dev/null)\nHECHO=0\nif [ \"$TENGO\" = \"$V\" ] && [ \"$FIJADO\" = wazuh-agent ] && apunta && en_marcha; then HECHO=1; fi\nAO_DEB_TMP=\"\"\nif [ \"$ORIGEN\" = descarga ] || [ \"$HECHO\" = 0 ]; then\n  ao_deb_obtener \"$ORIGEN\" wazuh-agent \"$V\" \"$SRC/SHA256\" \"$CACHE\" preparar_repo \\\n    || { borrar_tmp; fallo \"sin .deb de wazuh-agent $V comprobado con $SRC/SHA256 (origen $ORIGEN)\"; }\nfi\nif [ \"$HECHO\" = 1 ]; then\n  borrar_tmp\n  log \"OK: wazuh-agent $V ya instalado, fijado, apuntando a $M y en marcha; nada que hacer\"\n"
    ],
    [
     "# 2 y 3 repo oficial e instalación fijada\nrepo_oficial wazuh https://packages.wazuh.com/key/GPG-KEY-WAZUH \"$SRC/CLAVE\" \\\n  https://packages.wazuh.com/4.x/apt/ \"stable main\" || fallo \"repositorio de Wazuh\"\nactualizar_indices || fallo \"apt-get update\"\n",
     "# 3 instalación fijada desde el .deb comprobado (las dependencias, de los índices de Debian que dejó debian-fecha)\n"
    ],
    [
     "WAZUH_MANAGER=\"$M\" WAZUH_AGENT_NAME=\"$NOMBRE\" WAZUH_AGENT_GROUP=\"$GRUPO\" instalar_fijado wazuh-agent \"$V\" \\\n  || fallo \"instalación de wazuh-agent $V\"\n",
     "WAZUH_MANAGER=\"$M\" WAZUH_AGENT_NAME=\"$NOMBRE\" WAZUH_AGENT_GROUP=\"$GRUPO\" \\\n  ao_instalar_deb_fijado wazuh-agent \"$V\" \"$AO_DEB\" \\\n  || { borrar_tmp; fallo \"instalación de wazuh-agent $V desde $AO_DEB\"; }\nborrar_tmp\n"
    ]
   ]
  },
  {
   "f": "Vagrantfile",
   "sha_partida": "1d2ed749c0dab192f1e51ec146dcb372300214dbab5d48dc799de40dcdc2552a",
   "sha_llegada": "430993f1b1a216a593d916058ed8e0a99b60a5478bd1ec4eba77a699e01a1a82",
   "anclas": [
    [
     "# actualiza el agente en el siguiente vagrant provision. El nombre del agente llega por env AGENT_NAME.\nWAZUH_AGENT_INSTALL = \"bash /vagrant/scripts/vigilancia/wazuh_agente_instalar.sh\"\n",
     "# actualiza el agente en el siguiente vagrant provision. El nombre del agente llega por env AGENT_NAME.\n# [CACHE-DESCARGAS-D342] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001: el origen del .deb llega por args, como en el aprovisionador falco\n# (el defender, \"descarga\"; las demás VMs, ARGUS_LAB_CACHE_ORIGEN), con ARGUS_LAB_CACHE_NOTA para el log.\nWAZUH_AGENT_INSTALL = 'bash /vagrant/scripts/vigilancia/wazuh_agente_instalar.sh \"$@\"'\n"
    ],
    [
     "# aviso). Su valor, de dónde sale y su descripción van al log del aprovisionador falco de cada VM (ARGUS_LAB_CACHE_NOTA).\n",
     "# aviso). Su valor, de dónde sale y su descripción van al log de los aprovisionadores falco y wazuh-agent de cada VM\n# (ARGUS_LAB_CACHE_NOTA). [CACHE-DESCARGAS-D342] ARGUS_LAB_CACHE_ORIGEN: el origen del .deb en las VMs que no descargan\n# (todas menos el defender), en un único lugar: cache con la caché encendida, directo apagada.\n"
    ],
    [
     "  aplicados_comun.grep(/\\Aargus_lab_cache_descargas=/).join(\"; \") + \": \" + ARGUS_LAB_CACHE_DESCARGAS_DESCRIPCION\n",
     "  aplicados_comun.grep(/\\Aargus_lab_cache_descargas=/).join(\"; \") + \": \" + ARGUS_LAB_CACHE_DESCARGAS_DESCRIPCION\nARGUS_LAB_CACHE_ORIGEN = ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"\n"
    ],
    [
     "    defender.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"defender\"},\n      inline: WAZUH_AGENT_INSTALL\n",
     "    defender.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"defender\"},\n      args: [\"descarga\", ARGUS_LAB_CACHE_NOTA], inline: WAZUH_AGENT_INSTALL\n"
    ],
    [
     "    client.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"client\"},\n      inline: WAZUH_AGENT_INSTALL\n",
     "    client.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"client\"},\n      args: [ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA], inline: WAZUH_AGENT_INSTALL\n"
    ],
    [
     "    suricata.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"suricata\"},\n      inline: WAZUH_AGENT_INSTALL\n",
     "    suricata.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"suricata\"},\n      args: [ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA], inline: WAZUH_AGENT_INSTALL\n"
    ],
    [
     "    zeek.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"zeek\"},\n      inline: WAZUH_AGENT_INSTALL\n",
     "    zeek.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => \"zeek\"},\n      args: [ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA], inline: WAZUH_AGENT_INSTALL\n"
    ],
    [
     "      args: [(ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"), ARGUS_LAB_CACHE_NOTA],\n      inline: 'bash /vagrant/scripts/vigilancia/falco_instalar.sh \"$@\"'\n",
     "      args: [ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA],\n      inline: 'bash /vagrant/scripts/vigilancia/falco_instalar.sh \"$@\"'\n"
    ],
    [
     "    etcd.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => nodo[\"nombre\"]},\n      inline: WAZUH_AGENT_INSTALL\n",
     "    etcd.vm.provision \"shell\", name: \"wazuh-agent\", run: \"always\", env: {\"AGENT_NAME\" => nodo[\"nombre\"]},\n      args: [ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA], inline: WAZUH_AGENT_INSTALL\n"
    ]
   ]
  },
  {
   "f": "ansible/inventory/group_vars/all.yml",
   "sha_partida": "4194dc9919ef9d80fc3535465382260feb4343f76d660c121cffb4a436cafbbb",
   "sha_llegada": "d7dad6e05e16c7291a48212382c1d7057bcf25d5cd650c7ab59e78637e720868",
   "anclas": [
    [
     "antes de instalar. Hoy: Falco.\"\n",
     "antes de instalar. Hoy: Falco y el agente de Wazuh.\"\n"
    ]
   ]
  },
  {
   "f": "scripts/emecas/lab_comun.rb",
   "sha_partida": "61c0ec460e4884f80e48cf903c9912bda61b6a4a27353ad2be8baeb5d9636161",
   "sha_llegada": "aecbba55edcec9ff50d5a01700509e024e0908f1eaff21470f56a3e6d8329a70",
   "anclas": [
    [
     "                        \"antes de instalar. Hoy: Falco.\"\n",
     "                        \"antes de instalar. Hoy: Falco y el agente de Wazuh.\"\n"
    ]
   ]
  },
  {
   "f": "scripts/vigilancia/test_apt_deb_fijado.sh",
   "sha_partida": "e3f45cb64d4dfac08b9828d0d62cc08cc6fcfa80ba7fd61f46ec5f87c1faa582",
   "sha_llegada": "e22e6acca87afea10a9e29f416e03da600ce5fcf94ec16c4507c63f2574a2941",
   "anclas": [
    [
     "H=7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb\nlos_casos() {\n  acepta \"provisioning/falco/SHA256: falco de VERSION, 7b89e294…\" sha_del_repo\n",
     "# [CACHE-DESCARGAS-D342] el del agente de Wazuh.\nsha_del_repo_wazuh() {\n  local v; v=$(tr -d '[:space:]' < \"$raiz/provisioning/wazuh/VERSION\")\n  [ \"$(ao_sha256_esperado \"$raiz/provisioning/wazuh/SHA256\" \"wazuh-agent_${v}_amd64.deb\")\" = \\\n    873cfec3720a7d7a344afc2c646cf5895a04caa3e4dd7b5124987264f711db94 ]\n}\n\nH=7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb\nlos_casos() {\n  acepta \"provisioning/falco/SHA256: falco de VERSION, 7b89e294…\" sha_del_repo\n  acepta \"provisioning/wazuh/SHA256: wazuh-agent de VERSION, 873cfec3…\" sha_del_repo_wazuh\n"
    ],
    [
     "  c=$(grep -c 'args: \\[(ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"), ARGUS_LAB_CACHE_NOTA\\]' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: los nodos, cache o directo según argus_lab_cache_descargas\" test \"$c\" = 1\n",
     "  # [CACHE-DESCARGAS-D342] el origen de las VMs que no descargan, en un único lugar (ARGUS_LAB_CACHE_ORIGEN)\n  c=$(grep -c '^ARGUS_LAB_CACHE_ORIGEN = ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"$' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: ARGUS_LAB_CACHE_ORIGEN, cache o directo según argus_lab_cache_descargas\" test \"$c\" = 1\n  c=$(grep -c 'ARGUS_LAB_CACHE_DESCARGAS ?' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile elige cache o directo en un solo sitio\" test \"$c\" = 1\n  c=$(grep -c '^      args: \\[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA\\],$' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: falco en los nodos, con ARGUS_LAB_CACHE_ORIGEN\" test \"$c\" = 1\n"
    ],
    [
     "  c=$(grep -c \"provisioning/falco/SHA256 | awk\" \"$raiz/Makefile\")\n",
     "  # [CACHE-DESCARGAS-D342] el agente de Wazuh: del .deb comprobado con provisioning/wazuh/SHA256; el defender descarga, las demás VMs\n  # (client, suricata, zeek y los nodos de control), ARGUS_LAB_CACHE_ORIGEN.\n  w=$raiz/scripts/vigilancia/wazuh_agente_instalar.sh\n  c=$(grep -c '^  ao_deb_obtener \"\\$ORIGEN\" wazuh-agent \"\\$V\" \"\\$SRC/SHA256\" \"\\$CACHE\" preparar_repo' \"$w\")\n  acepta \"wazuh_agente_instalar.sh consigue el .deb con ao_deb_obtener y provisioning/wazuh/SHA256\" test \"$c\" = 1\n  c=$(grep -c '^  ao_instalar_deb_fijado wazuh-agent \"\\$V\" \"\\$AO_DEB\"' \"$w\")\n  acepta \"wazuh_agente_instalar.sh instala con ao_instalar_deb_fijado\" test \"$c\" = 1\n  c=$(grep -c '[^_]instalar_fijado wazuh-agent' \"$w\")\n  acepta \"wazuh_agente_instalar.sh ya no instala con instalar_fijado (del repositorio)\" test \"$c\" = 0\n  c=$(grep -c '^[[:space:]]*repo_oficial ' \"$w\"); d=$(grep -c '^  repo_oficial wazuh ' \"$w\")\n  acepta \"wazuh_agente_instalar.sh pone el repositorio solo dentro de preparar_repo\" test \"$c\" = 1 -a \"$d\" = 1\n  c=$(awk '/ao_deb_obtener \"\\$ORIGEN\" wazuh-agent/ {print NR; exit}' \"$w\"); d=$(awk '/^  exit 0$/ {print NR; exit}' \"$w\")\n  acepta \"wazuh_agente_instalar.sh: el defender consigue el .deb antes del «nada que hacer»\" test \"${c:-0}\" -gt 0 -a \"${d:-0}\" -gt \"${c:-0}\"\n  c=$(grep -c '^      args: \\[\"descarga\", ARGUS_LAB_CACHE_NOTA\\], inline: WAZUH_AGENT_INSTALL$' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: el defender descarga el agente de Wazuh\" test \"$c\" = 1\n  c=$(grep -c '^      args: \\[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA\\], inline: WAZUH_AGENT_INSTALL$' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: client, suricata, zeek y los nodos, con ARGUS_LAB_CACHE_ORIGEN\" test \"$c\" = 4\n  c=$(grep -c 'inline: WAZUH_AGENT_INSTALL$' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: los 5 aprovisionadores wazuh-agent, todos con su origen\" test \"$c\" = 5\n  c=$(grep -c \"^WAZUH_AGENT_INSTALL = 'bash /vagrant/scripts/vigilancia/wazuh_agente_instalar.sh \\\"\\$@\\\"'$\" \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile pasa los argumentos a wazuh_agente_instalar.sh\" test \"$c\" = 1\n  v=$(tr -d '[:space:]' < \"$raiz/provisioning/wazuh/VERSION\")\n  c=$(grep -c \"  wazuh-agent_${v}_amd64.deb\\$\" \"$raiz/provisioning/wazuh/SHA256\")\n  acepta \"provisioning/wazuh/SHA256 tiene la línea de la versión de VERSION\" test \"$c\" = 1\n  c=$(grep -c \"provisioning/falco/SHA256 | awk\" \"$raiz/Makefile\")\n"
    ],
    [
     "# Quién lo usa: falco_instalar.sh instala desde el .deb comprobado, el Vagrantfile le da su origen y nadie usa ya\n# dist/vendor/CHECKSUMS.\n",
     "# Quién lo usa: falco_instalar.sh y wazuh_agente_instalar.sh ([CACHE-DESCARGAS-D342]) instalan desde el .deb comprobado, el\n# Vagrantfile les da su origen y nadie usa ya dist/vendor/CHECKSUMS.\n"
    ]
   ]
  }
 ],
 "nuevos": [
  {
   "f": "provisioning/wazuh/SHA256",
   "modo": 420,
   "contenido": "# provisioning/wazuh/SHA256 — [CACHE-DESCARGAS-D342] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001: sha256 del .deb del agente de Wazuh\n# (wazuh-agent) de provisioning/wazuh/VERSION. Es la autoridad: scripts/vigilancia/wazuh_agente_instalar.sh no instala un\n# .deb cuyo sha256 no sea este, venga de la caché (dist/vendor/) o del repositorio de Wazuh. Formato: una línea por\n# fichero, \"<64 hexadecimales en minúscula>  <nombre del .deb>\"; las que empiezan por # son comentarios.\n# Origen: el campo SHA256 del índice Packages de packages.wazuh.com/4.x/apt (stable main amd64), firmado con la clave de\n# provisioning/wazuh/CLAVE (apt lo comprobó al actualizar los índices). Medido DAY342 en el defender\n# (/var/lib/apt/lists/*wazuh*Packages; Filename pool/main/w/wazuh-agent/wazuh-agent_4.14.10-1_amd64.deb, Size 13599160).\n# Al subir VERSION: el SHA256 de la versión nueva, de apt-cache show wazuh-agent=<V> en una VM con el repositorio de\n# Wazuh. El manager (wazuh-manager, solo en la VM wazuh) no pasa por aquí: lo baja una sola VM.\n873cfec3720a7d7a344afc2c646cf5895a04caa3e4dd7b5124987264f711db94  wazuh-agent_4.14.10-1_amd64.deb\n",
   "sha_llegada": "85911c4ce9b9a5ee0e6eaa29d81af4cbd36a167bdf162f551ce84bcbc016b123"
  }
 ]
}''')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if not (os.path.isfile("Makefile") and os.path.isfile("Vagrantfile")):
        sys.exit("❌ ejecutar desde la raíz del repo")
    escribir = []  # (ruta, bytes, modo, anclas)
    errores = []
    for m in PLAN["modificados"]:
        f = m["f"]
        try:
            b = open(f, "rb").read()
        except OSError as e:
            errores.append(f"{f}: no se puede leer ({e})")
            continue
        if sha(b) != m["sha_partida"]:
            errores.append(f"{f}: sha256 de partida {sha(b)}; se exige {m['sha_partida']}")
            continue
        t = b.decode("utf-8")
        ok = True
        for i, (vieja, nueva) in enumerate(m["anclas"], 1):
            n = t.count(vieja)
            if n != 1:
                errores.append(f"{f}: el ancla {i} aparece {n} veces (se exige 1)")
                ok = False
                break
            t = t.replace(vieja, nueva)
        if not ok:
            continue
        nb = t.encode("utf-8")
        if sha(nb) != m["sha_llegada"]:
            errores.append(f"{f}: sha256 de llegada {sha(nb)}; se exige {m['sha_llegada']}")
            continue
        escribir.append((f, nb, os.stat(f).st_mode & 0o7777, len(m["anclas"])))
    for n in PLAN["nuevos"]:
        f = n["f"]
        if os.path.exists(f):
            errores.append(f"{f}: ya existe (¿parcheador ya aplicado?)")
            continue
        nb = n["contenido"].encode("utf-8")
        if sha(nb) != n["sha_llegada"]:
            errores.append(f"{f}: sha256 {sha(nb)}; se exige {n['sha_llegada']}")
            continue
        escribir.append((f, nb, n["modo"], None))
    if errores:
        for e in errores:
            print(f"❌ {e}")
        sys.exit("❌ no se ha escrito nada")
    for f, nb, modo, anclas in escribir:
        tmp = f + ".d342-nuevo"
        with open(tmp, "wb") as h:
            h.write(nb)
        os.chmod(tmp, modo)
        os.replace(tmp, f)
        que = f"{anclas} anclas" if anclas is not None else "nuevo"
        print(f"✅ {f}: {que}, modo {oct(modo)}, sha256 {sha(nb)}")
    print(f"✅ {len(escribir)} ficheros")


if __name__ == "__main__":
    main()
