#!/usr/bin/env python3
# scripts/etcd_ha/d342_cache_apt_archivos.py — [CACHE-DESCARGAS-D342] segundo parcheador de DAY342: ao_instalar_deb_fijado
# deja el .deb comprobado en la caché de apt para que apt no lo vuelva a bajar (Falco y el agente de Wazuh en el
# defender). Desde la raíz del repo, sobre la rama fix/d342-cache-wazuh-agente en 680000173:
#   python3 -I scripts/etcd_ha/d342_cache_apt_archivos.py
# Comprueba el sha256 de partida de cada fichero, cada ancla exactamente una vez y el sha256 de llegada; si algo falla
# no escribe NADA. Conserva el modo de los ficheros que modifica; no crea ficheros. No ejecuta git.
import hashlib, json, os, sys

PLAN = json.loads(r'''{
 "modificados": [
  {
   "f": "scripts/vigilancia/lib_apt_oficial.sh",
   "sha_partida": "074b0e2855929a683d2edfb64f53b106522cf5de8bceac0b8253d90c56aeaacd",
   "sha_llegada": "e203d5cd44ed3027c07d7b5347f41d8db1b8a4ce6ca4938e42aeed6d25f2a629",
   "anclas": [
    [
     "# ao_instalar_deb_fijado PAQUETE VERSION DEB — instala DEB (ruta absoluta, ya comprobado) y deja PAQUETE en hold.\n# Antes comprueba que DEB es PAQUETE VERSION (dpkg-deb -f); después, que está instalada esa versión. Las variables de\n# entorno del paquete las pone quien llama.\nao_instalar_deb_fijado() {\n  local paquete=$1 version=$2 deb=$3 p v got\n  case \"$deb\" in /*) ;; *) echo \"[APT-OFICIAL] FALLA: '$deb' no es una ruta absoluta\"; return 1 ;; esac\n  p=$(dpkg-deb -f \"$deb\" Package 2>/dev/null); v=$(dpkg-deb -f \"$deb\" Version 2>/dev/null)\n  if [ \"$p\" != \"$paquete\" ] || [ \"$v\" != \"$version\" ]; then\n    echo \"[APT-OFICIAL] FALLA: $deb es '$p' '$v'; se exige $paquete $version\"; return 1\n  fi\n  apt-mark unhold \"$paquete\" >/dev/null 2>&1 || true\n  DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades \"$deb\" \\\n    || { echo \"[APT-OFICIAL] FALLA: apt-get install $deb\"; return 1; }\n  apt-mark hold \"$paquete\" >/dev/null\n  got=$(dpkg-query -W -f='${Version}' \"$paquete\" 2>/dev/null)\n  [ \"$got\" = \"$version\" ] || { echo \"[APT-OFICIAL] FALLA: instalado $paquete '$got', se exige '$version'\"; return 1; }\n  echo \"[APT-OFICIAL] $paquete $got instalado desde $deb y fijado (apt-mark hold)\"\n}\n",
     "# ao_instalar_deb_fijado PAQUETE VERSION DEB — instala DEB (ruta absoluta, ya comprobado) y deja PAQUETE en hold.\n# Antes comprueba que DEB es PAQUETE VERSION (dpkg-deb -f); después, que está instalada esa versión. Las variables de\n# entorno del paquete las pone quien llama.\n# [CACHE-DESCARGAS-D342] Antes del apt-get install, una copia de DEB en la caché de apt (AO_APT_ARCHIVOS, por defecto\n# /var/cache/apt/archives) con el nombre que apt espera (PAQUETE_VERSION_ARQUITECTURA.deb, el epoch como %3a), comprobada\n# con cmp; se borra al acabar, salga bien o mal. Medido DAY342: con el repositorio del mantenedor en las fuentes (el\n# defender, que es quien descarga), apt-get install DEB volvía a bajar el paquete del repositorio en vez de usar DEB\n# (Falco, 52,2 MB, desde DAY341; el agente de Wazuh, 13,6 MB); con la copia, «0 B/13,6 MB». Sin ese repositorio (las\n# demás VMs) apt ya usaba DEB.\nao_instalar_deb_fijado() {\n  local paquete=$1 version=$2 deb=$3 p v a got dir copia rc\n  case \"$deb\" in /*) ;; *) echo \"[APT-OFICIAL] FALLA: '$deb' no es una ruta absoluta\"; return 1 ;; esac\n  p=$(dpkg-deb -f \"$deb\" Package 2>/dev/null); v=$(dpkg-deb -f \"$deb\" Version 2>/dev/null)\n  a=$(dpkg-deb -f \"$deb\" Architecture 2>/dev/null)\n  if [ \"$p\" != \"$paquete\" ] || [ \"$v\" != \"$version\" ]; then\n    echo \"[APT-OFICIAL] FALLA: $deb es '$p' '$v'; se exige $paquete $version\"; return 1\n  fi\n  [[ \"$a\" =~ ^[a-z0-9-]+$ ]] || { echo \"[APT-OFICIAL] FALLA: $deb con arquitectura '$a' mal formada\"; return 1; }\n  dir=${AO_APT_ARCHIVOS:-/var/cache/apt/archives}\n  copia=\"$dir/${paquete}_${version//:/%3a}_${a}.deb\"\n  if [ \"$copia\" != \"$deb\" ]; then\n    cp \"$deb\" \"$copia\" 2>/dev/null && cmp -s \"$deb\" \"$copia\" \\\n      || { rm -f \"$copia\"; echo \"[APT-OFICIAL] FALLA: no se pudo dejar la copia de $deb en $copia\"; return 1; }\n  fi\n  apt-mark unhold \"$paquete\" >/dev/null 2>&1 || true\n  DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades \"$deb\"; rc=$?\n  [ \"$copia\" = \"$deb\" ] || rm -f \"$copia\"\n  [ \"$rc\" = 0 ] || { echo \"[APT-OFICIAL] FALLA: apt-get install $deb\"; return 1; }\n  apt-mark hold \"$paquete\" >/dev/null\n  got=$(dpkg-query -W -f='${Version}' \"$paquete\" 2>/dev/null)\n  [ \"$got\" = \"$version\" ] || { echo \"[APT-OFICIAL] FALLA: instalado $paquete '$got', se exige '$version'\"; return 1; }\n  echo \"[APT-OFICIAL] $paquete $got instalado desde $deb (copia en $dir: apt no lo vuelve a bajar) y fijado (apt-mark hold)\"\n}\n"
    ]
   ]
  },
  {
   "f": "scripts/vigilancia/test_apt_deb_fijado.sh",
   "sha_partida": "e22e6acca87afea10a9e29f416e03da600ce5fcf94ec16c4507c63f2574a2941",
   "sha_llegada": "15766c212d814066399aef40d09a913d769448a7cd4459fdb4eeffe5b7099ee3",
   "anclas": [
    [
     "export AO_TEST_DIR=\"$tmp/estado\"\n",
     "export AO_TEST_DIR=\"$tmp/estado\"\nexport AO_APT_ARCHIVOS=\"$tmp/archivos\"  # [CACHE-DESCARGAS-D342] la caché de apt de juguete\n"
    ],
    [
     "  install)\n    eval \"deb=\\${$#}\"\n",
     "  install)\n    eval \"deb=\\${$#}\"\n    ls \"$AO_APT_ARCHIVOS\" > \"$d/archivos_al_instalar\" 2>/dev/null\n"
    ],
    [
     "cat > \"$tmp/bin/dpkg-deb\" <<'DPKGDEB'\n#!/usr/bin/env bash\n[ \"$1\" = -f ] || exit 2\nsed -n \"s/^$3: //p\" \"$2\"\nDPKGDEB\n",
     "cat > \"$tmp/bin/dpkg-deb\" <<'DPKGDEB'\n#!/usr/bin/env bash\n[ \"$1\" = -f ] || exit 2\nif [ \"$3\" = Architecture ] && ! grep -q '^Architecture: ' \"$2\"; then echo amd64; exit 0; fi\nsed -n \"s/^$3: //p\" \"$2\"\nDPKGDEB\n"
    ],
    [
     "limpio() { rm -rf \"$AO_TEST_DIR\" \"$tmp/cache\"; mkdir -p \"$AO_TEST_DIR\" \"$tmp/cache\"; AO_DEB=\"\"; AO_DEB_TMP=\"\"; }\n",
     "limpio() { rm -rf \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"; mkdir -p \"$AO_TEST_DIR\" \"$tmp/cache\" \"$AO_APT_ARCHIVOS\"\n  AO_DEB=\"\"; AO_DEB_TMP=\"\"; }\n"
    ],
    [
     "    && ! grep -q 'falco=' \"$AO_TEST_DIR/args\" && grep -qx 'hold falco' \"$AO_TEST_DIR/marcas\"; }\n",
     "    && ! grep -q 'falco=' \"$AO_TEST_DIR/args\" && grep -qx 'hold falco' \"$AO_TEST_DIR/marcas\"; }\n# [CACHE-DESCARGAS-D342] la copia en la caché de apt: está al instalar, con los mismos bytes, y no queda después.\ninstalar_deja_copia() { limpio; en_cache carga-buena\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\" > \"$tmp/salida\" 2>&1 \\\n    && grep -qx 'falco_0.43.1_amd64.deb' \"$AO_TEST_DIR/archivos_al_instalar\" && [ -z \"$(ls -A \"$AO_APT_ARCHIVOS\")\" ] \\\n    && grep -q \"copia en $AO_APT_ARCHIVOS\" \"$tmp/salida\"; }\ninstalar_epoch() { limpio; printf 'Package: falco\\nVersion: 1:0.43.1\\ncarga-buena\\n' > \"$tmp/cache/f.deb\"\n  AO_TEST_INSTALA=1:0.43.1 ao_instalar_deb_fijado falco 1:0.43.1 \"$tmp/cache/f.deb\" > \"$tmp/salida\" 2>&1 \\\n    && grep -qx 'falco_1%3a0.43.1_amd64.deb' \"$AO_TEST_DIR/archivos_al_instalar\"; }\ninstalar_falla_borra_copia() { limpio; en_cache carga-buena\n  AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\" > /dev/null 2>&1\n  [ -z \"$(ls -A \"$AO_APT_ARCHIVOS\")\" ]; }\n"
    ],
    [
     "r_instalar_apt_falla() { limpio; en_cache carga-buena; AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\n",
     "r_instalar_apt_falla() { limpio; en_cache carga-buena; AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\nr_instalar_sin_archivos() { limpio; en_cache carga-buena; rm -rf \"$AO_APT_ARCHIVOS\"\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\ninstalar_sin_archivos_no_llama() { limpio; en_cache carga-buena; rm -rf \"$AO_APT_ARCHIVOS\"\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\" > /dev/null 2>&1; ! grep -q '^install' \"$AO_TEST_DIR/args\" 2>/dev/null; }\nr_instalar_arquitectura() { limpio; printf 'Package: falco\\nVersion: 0.43.1\\nArchitecture: x86 64\\ncarga-buena\\n' > \"$tmp/cache/f.deb\"\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/f.deb\"; }\n"
    ],
    [
     "  rechaza \"instalar con apt-get install fallando: falla\" r_instalar_apt_falla\n",
     "  rechaza \"instalar con apt-get install fallando: falla\" r_instalar_apt_falla\n  acepta \"instalar: copia del .deb en la caché de apt durante el install, borrada después\" instalar_deja_copia\n  acepta \"instalar: el nombre de la copia lleva el epoch como %3a\" instalar_epoch\n  acepta \"instalar con apt-get install fallando: no deja la copia\" instalar_falla_borra_copia\n  rechaza \"instalar sin poder dejar la copia en la caché de apt: falla\" r_instalar_sin_archivos\n  acepta \"instalar sin poder dejar la copia: ni llama a apt-get install\" instalar_sin_archivos_no_llama\n  rechaza \"instalar un .deb con la arquitectura mal formada: falla\" r_instalar_arquitectura\n"
    ]
   ]
  }
 ],
 "nuevos": []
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
        tmp = f + ".d342b-nuevo"
        with open(tmp, "wb") as h:
            h.write(nb)
        os.chmod(tmp, modo)
        os.replace(tmp, f)
        que = f"{anclas} anclas" if anclas is not None else "nuevo"
        print(f"✅ {f}: {que}, modo {oct(modo)}, sha256 {sha(nb)}")
    print(f"✅ {len(escribir)} ficheros")


if __name__ == "__main__":
    main()
