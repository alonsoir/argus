#!/usr/bin/env python3
"""d368_bronce_sintetico.py — rama fix/d368-bronce-sintetico [BRONCE-SINTETICO-D368] (DEBT-BRONCE-SINTETICO-EN-LAB-001)

Uso (Mac, raíz del repo, apilada sobre fix/d368-reload-estado):  python3 scripts/etcd_ha/d368_bronce_sintetico.py
El inyector de test-e2e-synthetic-full no pone community_id (ARGUS_CID_MODE=none) y el test comprueba que el bronce queda sin
filas suyas. Si un sha256 o un ancla no cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

# (fichero, sha256 de partida, sha256 de llegada, [(viejo, nuevo)])
CAMBIOS = [('tools/synthetic_sniffer_injector.cpp',
  '10317d81bdba2fa8ad04155d053aecc4cd854078f93cdba6a23c27e65c4d49c4',
  '8b1c1f1a558daf5d9ad6e94a12c229056052195c3c006ab13f3cd1e5308bbe71',
  [('    // ARGUS_CID_MODE=mock -> formato auto-identificable "synth:test:<id>".\n    enum class CidMode { Isomorphic, Mock };\n',
    '    // ARGUS_CID_MODE=mock -> formato auto-identificable "synth:test:<id>".\n'
    '    // [BRONCE-SINTETICO-D368] ARGUS_CID_MODE=none -> sin community_id, como un protocolo no soportado: el ml-detector '
    'procesa el\n'
    '    // evento y lo manda al firewall, pero no lo escribe en el bronce. Es el que usa make test-e2e-synthetic-full.\n'
    '    enum class CidMode { Isomorphic, Mock, None };\n'),
   ('        if (v == "mock")       return CidMode::Mock;\n'
    '        std::cerr << "[FATAL] ARGUS_CID_MODE invalido: \'" << v\n'
    '                  << "\' (esperado: isomorphic|mock)\\n";\n',
    '        if (v == "mock")       return CidMode::Mock;\n'
    '        if (v == "none")       return CidMode::None;\n'
    '        std::cerr << "[FATAL] ARGUS_CID_MODE invalido: \'" << v\n'
    '                  << "\' (esperado: isomorphic|mock|none)\\n";\n'),
   ('            nf->set_community_id("synth:test:" + std::to_string(event_id));\n        } else {\n',
    '            nf->set_community_id("synth:test:" + std::to_string(event_id));\n'
    '        } else if (cid_mode == CidMode::Isomorphic) {\n'),
   ('public:\n    // [ETCD-CLIENTE-D316] E1=c',
    'public:\n'
    '    // valida ARGUS_CID_MODE: con un valor desconocido termina con 2 (la regla, solo en parse_cid_mode)\n'
    '    static void comprobar_modo() { (void)parse_cid_mode(); }\n'
    '\n'
    '    // [ETCD-CLIENTE-D316] E1=c'),
   ('    // fail-closed ANTES de tocar etcd/crypto/ZMQ (DAY 176): valida ARGUS_CID_MODE.\n'
    '    {\n'
    '        const char* e = std::getenv("ARGUS_CID_MODE");\n'
    '        std::string v = e ? std::string(e) : std::string("isomorphic");\n'
    '        if (v != "isomorphic" && v != "mock") {\n'
    '            std::cerr << "[FATAL] ARGUS_CID_MODE invalido: \'" << v\n'
    '                      << "\' (esperado: isomorphic|mock)\\n";\n'
    '            return 2;  // fail-closed antes de construir el injector\n'
    '        }\n'
    '    }\n',
    '    // fail-closed ANTES de tocar etcd/crypto/ZMQ (DAY 176)\n    SyntheticSnifferInjector::comprobar_modo();\n')]),
 ('Makefile',
  'ec6bab581ebc8c469ff0237a1094dc0886376121b6a20ef07be2dfb5d31bcea2',
  'b06b1219a8593cafc0e8c8088021ac16f6b45e4e88a5f8fd59965c343b7c6103',
  [('\t@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py snapshot"\n'
    '\t@echo "── Inyectando 100 eventos vía synthetic_sniffer_injector ──"\n',
    '\t@vagrant ssh -c "python3 /vagrant/scripts/check_e2e_pipeline.py snapshot"\n'
    '\t@echo "── Inyectando 100 eventos vía synthetic_sniffer_injector ──"\n'
    '\t@mkdir -p $(dir $(E2E_BRONCE_MARCA)) && touch $(E2E_BRONCE_MARCA)\n'),
   ("'sudo env LD_LIBRARY_PATH=/usr/local/lib $(TOOLS_BUILD_DIR)/synthetic_sniffer_injector 100 10 >",
    "'sudo env LD_LIBRARY_PATH=/usr/local/lib ARGUS_CID_MODE=none $(TOOLS_BUILD_DIR)/synthetic_sniffer_injector 100 10 >"),
   ('\t  (echo "❌ TEST-E2E-SYNTHETIC-FULL FAILED" && exit 1)\n',
    '\t  (echo "❌ TEST-E2E-SYNTHETIC-FULL FAILED" && exit 1)\n'
    '\t@echo "── El bronce, sin filas del inyector ──"\n'
    '\t@bash scripts/testing/bronce_sin_sinteticos.sh ml-detector/config/ml_detector_config.json $(E2E_BRONCE_MARCA) || \\\n'
    '\t  (echo "❌ TEST-E2E-SYNTHETIC-FULL FAILED" && exit 1)\n'),
   ('test-e2e-synthetic-full:\n',
    '# [BRONCE-SINTETICO-D368] (Mac o Linux) DEBT-BRONCE-SINTETICO-EN-LAB-001: el inyector no deja filas en el bronce real del '
    'lab.\n'
    '# test-bronce-sin-sinteticos (Mac o Linux, sin VMs): la comprobación, con un bronce de mentira.\n'
    '.PHONY: test-bronce-sin-sinteticos\n'
    'E2E_BRONCE_MARCA = logs/lab/e2e_bronce.marca\n'
    'test-bronce-sin-sinteticos:\n'
    '\t@bash scripts/testing/test_bronce_sin_sinteticos.sh\n'
    '\n'
    'test-e2e-synthetic-full:\n'),
   ('\t@$(EMECAS_PASO) test-e2e-synthetic -- $(MAKE) test-e2e-synthetic\n',
    '\t@$(EMECAS_PASO) test-bronce-sin-sinteticos -- $(MAKE) test-bronce-sin-sinteticos\n'
    '\t@$(EMECAS_PASO) test-e2e-synthetic -- $(MAKE) test-e2e-synthetic\n')])]
# fichero nuevo: (sha256, contenido)
NUEVOS = {'scripts/testing/bronce_sin_sinteticos.sh': ('1dffadb0e0c13ebdd561ceebbed01f29925e46c9e1371319b2596cbebad65d4d',
                                              '#!/bin/bash\n'
                                              '# [BRONCE-SINTETICO-D368] (anfitrión, raíz del repo) '
                                              'DEBT-BRONCE-SINTETICO-EN-LAB-001: ningún fichero del bronce escrito\n'
                                              '# después de la marca tiene filas del inyector (event_id synthetic-N). El bronce '
                                              'del lab entrena las cabezas: hasta DAY368 cada\n'
                                              '# EMECAS dejaba dos ficheros con filas inventadas. La carpeta, de '
                                              'correlation_writer.base_dir (el JSON del ml-detector).\n'
                                              '# Uso: bronce_sin_sinteticos.sh <ml_detector_config.json> <marca>\n'
                                              '#   rc 0 = limpio; 1 = hay filas sintéticas, y dice en qué ficheros; 2 = no se '
                                              'puede comprobar\n'
                                              '# Coste lineal en el número de ficheros (un find) y en los bytes de los '
                                              'posteriores a la marca.\n'
                                              'set -u\n'
                                              '[ "$#" = 2 ] || { echo "uso: $0 <ml_detector_config.json> <marca>"; exit 2; }\n'
                                              'nada() { echo "❌ bronce-sin-sinteticos: $1"; exit 2; }\n'
                                              '[ -f "$2" ] || nada "no está la marca $2"\n'
                                              "base=$(python3 -I -c '\n"
                                              'import json, sys\n'
                                              'd = json.load(open(sys.argv[1], '
                                              'encoding="utf-8"))["correlation_writer"]["base_dir"]\n'
                                              'if not (isinstance(d, str) and d.startswith("/vagrant/") and len(d) > 9): '
                                              'sys.exit(1)\n'
                                              'print(d[9:])\' "$1" 2>/dev/null) || nada "$1 no da un correlation_writer.base_dir '
                                              'bajo /vagrant/"\n'
                                              '[ -d "$base" ] || nada "no está la carpeta $base"\n'
                                              'E=$(mktemp) || nada "mktemp"\n'
                                              'trap \'rm -f "$E"\' EXIT\n'
                                              '# un segmento puede pasar de .csv.tmp a .csv entre el find y el grep: si algo no '
                                              'se pudo leer, se repite entero\n'
                                              'for intento in 1 2 3; do\n'
                                              '  malos=$(find "$base" -type f -name \'*.csv*\' -newer "$2" -exec grep -lF -e '
                                              '\'synthetic-\' {} + 2> "$E")\n'
                                              '  [ -s "$E" ] || break\n'
                                              '  [ "$intento" = 3 ] && { cat "$E"; nada "no se pudo leer todo en 3 intentos"; }\n'
                                              '  sleep 1\n'
                                              'done\n'
                                              'if [ -n "$malos" ]; then\n'
                                              '  printf \'%s\\n\' "$malos" | sed \'s/^/  /\'\n'
                                              '  echo "❌ bronce-sin-sinteticos: $(printf \'%s\\n\' "$malos" | grep -c .) '
                                              'ficheros de $base con filas sintéticas"\n'
                                              '  exit 1\n'
                                              'fi\n'
                                              'echo "✅ bronce-sin-sinteticos: nada del inyector en $base desde la marca"\n'),
 'scripts/testing/test_bronce_sin_sinteticos.sh': ('1a4eeda4056c573e6ed3dc5243907cf6875d99fe0a65b1a9f789da8a9e522ed2',
                                                   '#!/bin/bash\n'
                                                   '# [BRONCE-SINTETICO-D368] (anfitrión, raíz del repo, sin VMs) '
                                                   'bronce_sin_sinteticos.sh con un bronce de mentira, y que\n'
                                                   '# test-e2e-synthetic-full inyecta sin community_id, pone la marca antes de '
                                                   'inyectar y comprueba el bronce después.\n'
                                                   'set -u\n'
                                                   '[ -f Makefile ] || { echo "❌ ejecutar desde la raíz del repo"; exit 1; }\n'
                                                   'S=$(pwd)/scripts/testing/bronce_sin_sinteticos.sh\n'
                                                   'R=$(pwd)\n'
                                                   'T=$(mktemp -d)\n'
                                                   'trap \'rm -rf "$T"\' EXIT\n'
                                                   'casos=0; fallos=0\n'
                                                   'dar() { casos=$((casos + 1)); if [ "$1" = 0 ]; then echo "✅ $2"; else echo '
                                                   '"❌ $2"; fallos=$((fallos + 1)); fi; }\n'
                                                   '\n'
                                                   'receta() {  # 0 si en la receta van, en este orden: marca, inyector con '
                                                   'none, comprobación\n'
                                                   "  awk '/^test-e2e-synthetic-full:/ { d = 1; next } /^[^\\t#]/ { d = 0 }\n"
                                                   '       d && /touch \\$\\(E2E_BRONCE_MARCA\\)$/ { if (p == 0) p = 1 }\n'
                                                   '       d && /ARGUS_CID_MODE=none .*synthetic_sniffer_injector 100 10 / { if '
                                                   '(p == 1) p = 2 }\n'
                                                   '       d && /bronce_sin_sinteticos\\.sh .* \\$\\(E2E_BRONCE_MARCA\\)/ { if '
                                                   '(p == 2) p = 3 }\n'
                                                   '       END { exit p != 3 }\' "$1"\n'
                                                   '}\n'
                                                   'receta Makefile; dar $? "test-e2e-synthetic-full: marca, inyector con none y '
                                                   'comprobación, en ese orden"\n'
                                                   'sed \'s/ARGUS_CID_MODE=none //\' Makefile > "$T/mk"; ! receta "$T/mk"; dar '
                                                   '$? "sin ARGUS_CID_MODE=none, cae"\n'
                                                   'grep -v \'bronce_sin_sinteticos\\.sh ml-detector\' Makefile > "$T/mk"; ! '
                                                   'receta "$T/mk"; dar $? "sin la comprobación, cae"\n'
                                                   '\n'
                                                   'cd "$T" || exit 1\n'
                                                   'B=logs/correlation; mkdir -p "$B/argus"\n'
                                                   'printf \'{"correlation_writer":{"base_dir":"/vagrant/logs/correlation"}}\' > '
                                                   'c.json\n'
                                                   "REAL='1,argus,1766700000-1,nodo,1:abc=,1,2,10.0.0.1,10.0.0.2,1,2,TCP'\n"
                                                   "SINT='1,argus,synthetic-97,synth-node-00,1:abc=,1,2,10.0.0.1,10.0.0.2,1,2,TCP'\n"
                                                   'viejo() { printf \'%s\\n\' "$2" > "$1"; touch -t 202601010000 "$1"; }\n'
                                                   'nuevo() { printf \'%s\\n\' "$REAL" "$2" > "$1"; touch -t 202601030000 "$1"; '
                                                   '}\n'
                                                   'touch -t 202601020000 marca\n'
                                                   'comprobar() {  # nombre rc_esperado patrón json marca\n'
                                                   '  local s rc\n'
                                                   '  s=$(bash "$S" "$4" "$5" 2>&1); rc=$?\n'
                                                   '  [ "$rc" -eq "$2" ] && printf \'%s\\n\' "$s" | grep -qF -- "$3"; dar $? "$1 '
                                                   '(rc=$rc)"\n'
                                                   '}\n'
                                                   'comprobar "bronce vacío" 0 "✅ bronce-sin-sinteticos" c.json marca\n'
                                                   'viejo $B/argus-1.csv "$SINT"; comprobar "sintéticas de antes de la marca" 0 '
                                                   '"✅ bronce-sin-sinteticos" c.json marca\n'
                                                   'nuevo $B/argus-2.csv "$REAL"; comprobar "filas reales nuevas" 0 "✅ '
                                                   'bronce-sin-sinteticos" c.json marca\n'
                                                   'nuevo $B/argus-3.csv "$SINT"; comprobar "una sintética nueva entre reales" 1 '
                                                   '"$B/argus-3.csv" c.json marca\n'
                                                   'rm $B/argus-3.csv; nuevo $B/argus-4.csv.tmp "$SINT"; comprobar "en un '
                                                   'segmento abierto (.csv.tmp)" 1 "$B/argus-4.csv.tmp" c.json marca\n'
                                                   'rm $B/argus-4.csv.tmp; nuevo $B/argus/5.csv "$SINT"; comprobar "en una '
                                                   'subcarpeta" 1 "1 ficheros de $B" c.json marca\n'
                                                   'rm $B/argus/5.csv\n'
                                                   'comprobar "sin marca" 2 "no está la marca" c.json no_hay\n'
                                                   'printf \'{"correlation_writer":{}}\' > sin.json; comprobar "JSON sin '
                                                   'base_dir" 2 "no da un correlation_writer.base_dir" sin.json marca\n'
                                                   'printf \'{"correlation_writer":{"base_dir":"/otra/parte"}}\' > fuera.json; '
                                                   'comprobar "base_dir fuera de /vagrant" 2 "no da un '
                                                   'correlation_writer.base_dir" fuera.json marca\n'
                                                   'printf \'{"correlation_writer":{"base_dir":"/vagrant/no_hay"}}\' > '
                                                   'nohay.json; comprobar "carpeta que no está" 2 "no está la carpeta" '
                                                   'nohay.json marca\n'
                                                   'printf roto > roto.json; comprobar "JSON roto" 2 "no da un '
                                                   'correlation_writer.base_dir" roto.json marca\n'
                                                   'cp "$R/ml-detector/config/ml_detector_config.json" real.json; comprobar "con '
                                                   'el JSON del repo" 0 "nada del inyector en $B" real.json marca\n'
                                                   '\n'
                                                   'echo "$((casos - fallos))/$casos casos"\n'
                                                   '[ "$fallos" -eq 0 ]\n')}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def escribe(ruta, datos, modo):
    tmp = ruta + ".d368tmp"
    with open(tmp, "wb") as f:
        f.write(datos)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    listos = []
    for ruta, partida, llegada, pares in CAMBIOS:
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != partida:
            fin("%s: sha256 %s, esperaba %s%s" % (ruta, sha(datos), partida,
                " (ya está aplicado)" if sha(datos) == llegada else ""))
        texto = datos.decode("utf-8")
        for viejo, nuevo in pares:
            if texto.count(viejo) != 1:
                fin("%s: ancla %d veces: %r" % (ruta, texto.count(viejo), viejo[:70]))
            texto = texto.replace(viejo, nuevo)
        if sha(texto.encode("utf-8")) != llegada:
            fin(ruta + ": el resultado no da el sha256 de llegada")
        listos.append((ruta, texto.encode("utf-8"), stat.S_IMODE(os.stat(ruta).st_mode)))
    for ruta, (esperado, contenido) in NUEVOS.items():
        if os.path.exists(ruta):
            fin(ruta + " ya existe")
        if sha(contenido.encode("utf-8")) != esperado:
            fin(ruta + ": contenido dañado")
        listos.append((ruta, contenido.encode("utf-8"), 0o644))
    for ruta, datos, modo in listos:
        escribe(ruta, datos, modo)
    for ruta, _, _ in listos:
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] aplicado")


main()
