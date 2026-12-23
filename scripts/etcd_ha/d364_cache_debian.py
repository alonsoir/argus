#!/usr/bin/env python3
# d364_cache_debian.py - cache de los .deb de Debian entre corridas del EMECAS [D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "a8c9641b57456973456b6bc989d94114de5e4717ef985cf3b0dc3940fe0baf2b",
"llegada": "0ac11c7a207c6c9c353fd1308e963a23a6efee705b0ab214fc8ce8caff97605e",
"anclas": [
[
"\t@$(EMECAS_PASO) test-apt-oficial-reintento -- $(MAKE) test-apt-oficial-reintento\n\t@$(EMECAS_PASO) test-apt-deb-fijado -- $(MAKE) test-apt-deb-fijado\n\t@$(EMECAS_PASO) test-ml-entreno -- $(MAKE) test-ml-entreno\n\t@$(EMECAS_PASO) test-pyarrow-instalar -- $(MAKE) test-pyarrow-instalar\n",
"\t@$(EMECAS_PASO) test-apt-oficial-reintento -- $(MAKE) test-apt-oficial-reintento\n\t@$(EMECAS_PASO) test-apt-deb-fijado -- $(MAKE) test-apt-deb-fijado\n\t@$(EMECAS_PASO) test-cache-debian -- $(MAKE) test-cache-debian\n\t@$(EMECAS_PASO) test-ml-entreno -- $(MAKE) test-ml-entreno\n\t@$(EMECAS_PASO) test-pyarrow-instalar -- $(MAKE) test-pyarrow-instalar\n"
],
[
"test-apt-deb-fijado:\n\t@bash scripts/vigilancia/test_apt_deb_fijado.sh\n\n# [ML-ENTRENO-D337] ml-entreno (opcional, fuera del EMECAS): el entorno de entrenamiento de las cabezas ML en el\n",
"test-apt-deb-fijado:\n\t@bash scripts/vigilancia/test_apt_deb_fijado.sh\n\n# [CACHE-DEBIAN-D364] DEBT-LAB-CACHE-DEBIAN-001 (decisi\u00f3n de Alonso DAY364): los .deb de Debian se conservan entre corridas en\n# dist/cache-debian/ (unos 620 MB) para no bajarlos 8 veces de snapshot.debian.org en cada EMECAS; los comprueba\n# scripts/emecas/cache_debian.sh. El EMECAS no la vac\u00eda.\n#   cache-debian-vaciar   la vac\u00eda: al subir argus_debian_snapshot (los de la fecha vieja sobran) o para probar sin cach\u00e9\n#   cache-debian-sembrar  la llena con lo que ya tienen las VMs encendidas, sin bajar nada\n#   test-cache-debian     (defender) la comprobaci\u00f3n, con ficheros de juguete: tambi\u00e9n que rechaza un paquete manipulado\n.PHONY: cache-debian-vaciar cache-debian-sembrar test-cache-debian\nCACHE_DEBIAN_VMS := defender client suricata zeek wazuh control-1 control-2 control-3\ncache-debian-vaciar:\n\t@mkdir -p dist/cache-debian\n\t@find dist/cache-debian -mindepth 1 -maxdepth 1 -name '*.deb' -delete\n\t@echo \"[CACHE-DEBIAN-D364] dist/cache-debian/ vac\u00edo\"\n\ncache-debian-sembrar:\n\t@for v in $(CACHE_DEBIAN_VMS); do echo \"\u2500\u2500 $$v\"; \\\n\t  vagrant ssh $$v -c \"sudo bash /vagrant/scripts/emecas/cache_debian.sh instalar /vagrant/dist/cache-debian && sudo apt-get update -qq && sudo bash /vagrant/scripts/emecas/cache_debian.sh recoger /vagrant/dist/cache-debian\" < /dev/null || exit 1; \\\n\tdone\n\t@echo \"[CACHE-DEBIAN-D364] $$(find dist/cache-debian -name '*.deb' | wc -l | tr -d ' ') paquetes, $$(du -sh dist/cache-debian | cut -f1)\"\n\ntest-cache-debian:\n\t@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \\\n\t  vagrant ssh defender -c \"bash /vagrant/scripts/emecas/test_cache_debian.sh\" < /dev/null\n\n# [ML-ENTRENO-D337] ml-entreno (opcional, fuera del EMECAS): el entorno de entrenamiento de las cabezas ML en el\n"
]
]
},
{
"ruta": "Vagrantfile",
"partida": "4a0f982c166a644c1515db9be8eced7b1260ad2243719f38ca0f5c377f33825b",
"llegada": "499b9a2c7d15eb2c35957a7e80df93c7030ea3d5ce39b7f094386f0716ef712b",
"anclas": [
[
"        ;;\n    esac\n    apt-get update -o Acquire::Retries=3\n    DEBIAN_FRONTEND=noninteractive apt-get -y -o Acquire::Retries=3 \\\n",
"        ;;\n    esac\n    # [CACHE-DEBIAN-D364] los .deb de Debian, una sola vez de snapshot.debian.org: se conservan entre corridas en\n    # dist/cache-debian/ y cada uno se comprueba con su SHA256 antes de instalarlo. Sin cach\u00e9, se bajan como siempre\n    bash /vagrant/scripts/emecas/cache_debian.sh instalar /vagrant/dist/cache-debian \\\n      || { rm -f /etc/apt/apt.conf.d/81argus-cache-debian; echo \"\u26a0\ufe0f  debian-fecha: sin cach\u00e9 de Debian; se baja todo de snapshot.debian.org\"; }\n    apt-get update -o Acquire::Retries=3\n    DEBIAN_FRONTEND=noninteractive apt-get -y -o Acquire::Retries=3 \\\n"
]
]
},
{
"ruta": "scripts/emecas/cache_debian.sh",
"partida": null,
"llegada": "76cc205cfb71a89f5b5fe93317de371c124f722ec0cb50b640a957fd4869b842",
"contenido": "#!/bin/bash\n# scripts/emecas/cache_debian.sh \u2014 [CACHE-DEBIAN-D364] DEBT-LAB-CACHE-DEBIAN-001 (decisi\u00f3n de Alonso DAY364): los .deb de\n# Debian se bajan una vez de snapshot.debian.org y se conservan ENTRE corridas en dist/cache-debian/ (Mac), para todas las\n# VMs. Medido DAY364: cada EMECAS bajaba 1952 paquetes (2013 MB) y solo 744 eran distintos (621 MB); entre dos corridas con\n# la misma argus_debian_snapshot, ninguno nuevo. Al subir la fecha, apt baja solo los que cambian.\n#\n# La autoridad es el SHA256 de los \u00edndices firmados de Debian, que apt ha comprobado en cada VM; la cach\u00e9 solo transporta.\n# apt NO vuelve a comprobar un .deb que ya est\u00e1 en /var/cache/apt/archives, solo su tama\u00f1o (medido DAY364 con un byte\n# cambiado): lo hace 'comprobar', en el gancho DPkg::Pre-Install-Pkgs, justo antes de que dpkg abra nada. Si un paquete no\n# es el del \u00edndice, la instalaci\u00f3n se para, y el malo se borra de la cach\u00e9: al repetir, se baja otra vez.\n#\n#   instalar DIR   escribe los ganchos de apt en /etc/apt/apt.conf.d/81argus-cache-debian (DIR, la cach\u00e9; ruta absoluta)\n#   indice         tras cada apt-get update (gancho): nombre, tama\u00f1o y SHA256 de lo que hay en los \u00edndices de Debian, y un\n#                  enlace en la cach\u00e9 de apt por cada .deb de DIR que est\u00e9 en ellos con su tama\u00f1o: apt ya no lo baja\n#   comprobar      antes de instalar (gancho): rutas de los .deb por la entrada est\u00e1ndar. Cada uno de Debian, contra su\n#                  SHA256; los que se acaban de bajar se copian a DIR. Los de otros repositorios no se tocan\n#   recoger DIR    comprueba y copia a DIR los .deb que ya tiene la cach\u00e9 de apt de esta VM (make cache-debian-sembrar)\n# Solo awk, sha256sum y coreutils: la caja no trae python3. Coste lineal en paquetes del \u00edndice y en ficheros. CD_* : tests.\nset -u\nLC_ALL=C; export LC_ALL\nTAG=\"[CACHE-DEBIAN-D364]\"\nCONF=${CD_CONF:-/etc/apt/apt.conf.d/81argus-cache-debian}\nLISTAS=${CD_LISTAS:-/var/lib/apt/lists}\nARCHIVOS=${CD_ARCHIVOS:-/var/cache/apt/archives}\nINDICE=${CD_INDICE:-/var/lib/argus/cache-debian/indice}\nORIGEN=${CD_ORIGEN:-snapshot.debian.org_}\n\nleer() { if [ -x /usr/lib/apt/apt-helper ]; then /usr/lib/apt/apt-helper cat-file \"$1\"; else cat \"$1\"; fi; }\n\ninstalar() {\n  case \"$1\" in /*) ;; *) echo \"$TAG FALLA: '$1' no es una ruta absoluta\"; return 1 ;; esac\n  local yo=/usr/local/lib/argus-cache-debian.sh\n  install -d -m 0755 \"$1\" \"$(dirname \"$INDICE\")\" 2> /dev/null || mkdir -p \"$1\" \"$(dirname \"$INDICE\")\" || return 1\n  # una copia de root: el gancho lo ejecuta root y /vagrant lo puede escribir cualquiera del lab\n  install -m 0755 -o root -g root \"$0\" \"$yo\" || return 1\n  printf '%s\\n' \"// $TAG generado por el Vagrantfile; no editar a mano\" \\\n    \"APT::Update::Post-Invoke-Success { \\\"$yo indice '$1'\\\"; };\" \\\n    \"DPkg::Pre-Install-Pkgs { \\\"$yo comprobar '$1'\\\"; };\" > \"$CONF\" || return 1\n  echo \"$TAG cach\u00e9 de Debian en $1 ($(find \"$1\" -maxdepth 1 -name '*.deb' | wc -l) paquetes)\"\n}\n\nindice() {\n  local f nuevo n\n  nuevo=\"$INDICE.$$\"\n  mkdir -p \"$(dirname \"$INDICE\")\" || return 0\n  for f in \"$LISTAS/$ORIGEN\"*_Packages*; do [ -f \"$f\" ] && leer \"$f\"; echo; done | awk '\n    function fin() { if (p != \"\" && s != \"\" && z != \"\") { gsub(/%/, \"%25\", v); gsub(/_/, \"%5f\", v); gsub(/:/, \"%3a\", v); print p \"_\" v \"_\" a \".deb\\t\" z \"\\t\" s }; p = v = a = s = z = \"\" }\n    /^$/ { fin(); next }\n    /^Package: / { p = $2 } /^Version: / { v = $2 } /^Architecture: / { a = $2 } /^Size: / { z = $2 } /^SHA256: / { s = $2 }\n    END { fin() }' > \"$nuevo\" && mv \"$nuevo\" \"$INDICE\" || { rm -f \"$nuevo\"; return 0; }\n  # nombre y tama\u00f1o de lo que hay en la cach\u00e9, contra el \u00edndice\n  n=0\n  while IFS= read -r f; do\n    if [ ! -e \"$ARCHIVOS/$f\" ]; then rm -f \"$ARCHIVOS/$f\"; ln -s \"$1/$f\" \"$ARCHIVOS/$f\" && n=$((n + 1)); fi\n  done < <(find \"$1\" -maxdepth 1 -type f -name '*.deb' -printf '%f\\t%s\\n' 2> /dev/null | awk -F'\\t' '\n    NR == FNR { hay[$1 FS $2] = 1; next } ($1 FS $2) in hay { print $1; delete hay[$1 FS $2] }' - \"$INDICE\")\n  echo \"$TAG $n paquetes de la cach\u00e9 listos para apt\"\n}\n\ncomprobar() {\n  local ruta base sha real malos=0 bien=0 nuevos=0 tmp\n  [ -s \"$INDICE\" ] || { cat > /dev/null; echo \"$TAG FALLA: no hay \u00edndice ($INDICE): apt-get update antes de instalar\"; return 1; }\n  while IFS=$'\\t' read -r sha ruta; do\n    base=${ruta##*/}\n    real=$(sha256sum < \"$ruta\" | cut -d' ' -f1)\n    if [ \"$real\" != \"$sha\" ]; then\n      echo \"$TAG FALLA: $base no es el de Debian (sha256 $real, el \u00edndice firmado dice $sha); borrado de la cach\u00e9, repetir la baja otra vez\"\n      rm -f \"$ruta\" \"$1/$base\"; malos=$((malos + 1)); continue\n    fi\n    bien=$((bien + 1))\n    if [ ! -L \"$ruta\" ] && ! cmp -s \"$ruta\" \"$1/$base\"; then\n      tmp=\"$1/.$base.$(uname -n).$$\"\n      if cp \"$ruta\" \"$tmp\" 2> /dev/null && mv \"$tmp\" \"$1/$base\" 2> /dev/null; then nuevos=$((nuevos + 1)); else rm -f \"$tmp\"; fi\n    fi\n  done < <(awk -F'\\t' -v dir=\"$ARCHIVOS/\" '\n    NR == FNR { sha[$1] = $3; next }\n    index($0, dir) == 1 { b = substr($0, length(dir) + 1); if (b in sha) print sha[b] FS $0 }' \"$INDICE\" -)\n  echo \"$TAG $bien paquetes de Debian comprobados con su SHA256, $nuevos nuevos en la cach\u00e9, $malos rechazados\"\n  [ \"$malos\" = 0 ]\n}\n\nrecoger() { find \"$ARCHIVOS\" -maxdepth 1 -type f -name '*.deb' | comprobar \"$1\"; }\n\ncase \"${1:-}\" in\n  instalar|indice|comprobar|recoger) [ $# = 2 ] || { echo \"uso: $0 $1 DIR\"; exit 2; }; \"$1\" \"$2\" ;;\n  *) echo \"uso: $0 instalar|indice|comprobar|recoger DIR\"; exit 2 ;;\nesac\n"
},
{
"ruta": "scripts/emecas/test_cache_debian.sh",
"partida": null,
"llegada": "dce47a4abc22573a4df175090b78aa358b526c32b5dfd0d166e5a941e73f8e00",
"contenido": "#!/bin/bash\n# scripts/emecas/test_cache_debian.sh \u2014 [CACHE-DEBIAN-D364] cache_debian.sh con \u00edndices y paquetes de juguete, sin root, sin\n# red y sin tocar apt (defender: make test-cache-debian). Lo que tiene que fallar, falla: un paquete con el mismo tama\u00f1o y\n# un byte cambiado, que apt dar\u00eda por bueno, se rechaza y sale de la cach\u00e9.\nset -u\nLC_ALL=C; export LC_ALL\nS=$(cd \"$(dirname \"$0\")\" && pwd)/cache_debian.sh\nT=$(mktemp -d) || exit 1\ntrap 'rm -rf \"${T:?}\"' EXIT\nexport CD_LISTAS=$T/listas CD_ARCHIVOS=$T/apt CD_INDICE=$T/indice\nC=$T/cache; mkdir -p \"$CD_LISTAS\" \"$CD_ARCHIVOS\" \"$C\"\nfallos=0; casos=0\nver() { casos=$((casos + 1)); if [ \"$1\" = 0 ]; then echo \"PASA  $2\"; else echo \"FALLA $2\"; fallos=$((fallos + 1)); fi; }\nno() { ! \"$@\"; }\nentrada() { printf 'Package: %s\\nVersion: %s\\nArchitecture: amd64\\nSize: %s\\nSHA256: %s\\n\\n' \"$1\" \"$2\" \"$(stat -c %s \"$3\")\" \"$(sha256sum < \"$3\" | cut -d' ' -f1)\"; }\nprintf 'paquete uno' > \"$T/uno\"; printf 'paquete dos' > \"$T/dos\"; printf 'paquete tres' > \"$T/tres\"\n{ entrada uno 1.0-1 \"$T/uno\"; entrada dos 1:2.0-1 \"$T/dos\"; } > \"$CD_LISTAS/snapshot.debian.org_archive_main_binary-amd64_Packages\"\nentrada tres 3 \"$T/tres\" > \"$CD_LISTAS/otro.example.org_main_binary-amd64_Packages\"\nUNO=uno_1.0-1_amd64.deb; DOS=dos_1%3a2.0-1_amd64.deb; TRES=tres_3_amd64.deb\n\nbash \"$S\" indice \"$C\" > /dev/null\n[ \"$(cut -f1 \"$CD_INDICE\" | sort | xargs)\" = \"$DOS $UNO\" ]; ver $? \"el \u00edndice trae los de Debian, con el epoch como %3a, y no los de otro repositorio\"\ncp \"$T/uno\" \"$CD_ARCHIVOS/$UNO\"; cp \"$T/dos\" \"$CD_ARCHIVOS/$DOS\"; cp \"$T/tres\" \"$CD_ARCHIVOS/$TRES\"\nprintf '%s\\n' \"$CD_ARCHIVOS/$UNO\" \"$CD_ARCHIVOS/$DOS\" \"$CD_ARCHIVOS/$TRES\" | bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"reci\u00e9n bajados y buenos: se instala\"\ncmp -s \"$T/uno\" \"$C/$UNO\" && cmp -s \"$T/dos\" \"$C/$DOS\"; ver $? \"y los de Debian quedan en la cach\u00e9\"\n[ ! -e \"$C/$TRES\" ]; ver $? \"el de otro repositorio no\"\nrm -f \"${CD_ARCHIVOS:?}\"/*.deb; bash \"$S\" indice \"$C\" > /dev/null\n[ -L \"$CD_ARCHIVOS/$UNO\" ] && [ -L \"$CD_ARCHIVOS/$DOS\" ]; ver $? \"otra VM: enlazados para que apt no los baje\"\nprintf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"y buenos: se instala\"\nprintf 'paquete unO' > \"$C/$UNO\"\nprintf '%s\\n' \"$CD_ARCHIVOS/$UNO\" \"$CD_ARCHIVOS/$DOS\" | no bash \"$S\" comprobar \"$C\" > \"$T/log\"; ver $? \"un byte cambiado, mismo tama\u00f1o: no se instala\"\ngrep -q \"FALLA: $UNO no es el de Debian\" \"$T/log\" && no grep -q \"FALLA: $DOS\" \"$T/log\"; ver $? \"dice cu\u00e1l, y solo ese\"\n[ ! -e \"$C/$UNO\" ] && [ ! -L \"$CD_ARCHIVOS/$UNO\" ] && [ -e \"$C/$DOS\" ]; ver $? \"el malo sale de la cach\u00e9; el bueno se queda\"\nprintf 'corto' > \"$C/$UNO\"; bash \"$S\" indice \"$C\" > /dev/null\n[ ! -e \"$CD_ARCHIVOS/$UNO\" ]; ver $? \"uno de otro tama\u00f1o no se enlaza\"\ncp \"$T/uno\" \"$CD_ARCHIVOS/$UNO\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | bash \"$S\" comprobar \"$C\" > /dev/null; cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"y al bajar el bueno, lo sustituye\"\nrm -f \"$C/$UNO\"; bash \"$S\" recoger \"$C\" > /dev/null; cmp -s \"$T/uno\" \"$C/$UNO\"; ver $? \"recoger: lo que la VM ya ten\u00eda, a la cach\u00e9\"\nrm -f \"$CD_INDICE\"; printf '%s\\n' \"$CD_ARCHIVOS/$UNO\" | no bash \"$S\" comprobar \"$C\" > /dev/null; ver $? \"sin \u00edndice no se da nada por bueno\"\nno bash \"$S\" instalar relativa > /dev/null; ver $? \"instalar rechaza una ruta relativa\"\nif [ \"$fallos\" = 0 ]; then echo \"[CACHE-DEBIAN] RESULTADO PASA ($casos casos)\"; exit 0; fi\necho \"[CACHE-DEBIAN] RESULTADO FALLA ($fallos de $casos)\"; exit 1\n"
}
]
""")
REQUIERE = {
    "etcd-client/tests/test_etcd_cliente_tls.cpp": "3aca7d4eb4e59227caecd48eb01e2e5800d9bf80bd4ae84b039b2a26f24d8c5a"
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
for ruta, esperado in REQUIERE.items():
    if not os.path.isfile(ruta) or sha(open(ruta, "rb").read()) != esperado:
        fuera("antes va el parcheador anterior (" + ruta + " no tiene su sha256 de llegada)")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo = c["contenido"]
        modo = 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + ": sha256 " + sha(datos) + (" (ya aplicado)" if sha(datos) == c["llegada"] else ", esperado " + c["partida"]))
        nuevo = datos.decode("utf-8")
        for viejo, pone in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces: " + ascii(viejo[:60]))
            nuevo = nuevo.replace(viejo, pone)
        modo = stat.S_IMODE(os.stat(ruta).st_mode)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + ": el resultado no da el sha256 de llegada")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    tmp = ruta + ".d364.tmp"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print(sha(nuevo) + "  " + ruta)
print("OK: " + str(len(salida)) + " ficheros")
