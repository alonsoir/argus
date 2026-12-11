#!/usr/bin/env python3
# scripts/etcd_ha/d353_lente_e_parcheador.py — DAY353, lente E (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001):
#   Vagrantfile: en install-suricata, el bucle de `suricata-update` (DAY323) da paso a
#                scripts/terceros/suricata_reglas_instalar.sh (md5 del fabricante, --offline, suricata -T, log forense).
#   Makefile:    test-suricata-reglas-instalar (target y paso del EMECAS, detrás del de las reglas de semgrep).
# Se ejecuta desde la raíz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla sale exactamente una
# vez, y el sha256 de llegada; si algo falla no escribe nada. Conserva el modo de cada fichero.
import hashlib, os, sys

def sha(b): return hashlib.sha256(b).hexdigest()

CAMBIOS = {
  "Vagrantfile": {
    "antes":   "4b890d3697ec521656099478d5e645e20a9cf98d31de8f4e7a6c47b0ad7613b0",
    "anclas": [(
"""      # [SURICATA-ARRANQUE-D323] reglas ET Open: hasta 3 intentos; sin reglas la provisión FALLA. Antes era `|| true` y
      # un fallo de descarga habría pasado en silencio, con Suricata vivo y ciego (0 firmas, medido DAY323).
      REGLAS=/var/lib/suricata/rules/suricata.rules
      for intento in 1 2 3; do
        suricata-update --no-reload && [ -s "$REGLAS" ] && break
        echo "⚠️  [SURICATA-ARRANQUE] suricata-update, intento $intento: sin reglas; reintento en 10 s"; sleep 10
      done
      [ -s "$REGLAS" ] || { echo "❌ [SURICATA-ARRANQUE] sin reglas tras 3 intentos de suricata-update"; exit 1; }
      echo "Rules: $REGLAS ($(wc -l < "$REGLAS") líneas)"
""",
"""      # [SURICATA-REGLAS-D353] lente E de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001: las ET Open más recientes del
      # fabricante (decisión de Alonso DAY353), con su md5 publicado comprobado, aplicadas con --offline y probadas con
      # suricata -T antes de copiarlas; cada conjunto, en /var/log/suricata/argus-reglas.log. Antes se bajaban sin
      # comprobar nada (medido DAY353). Sin reglas comprobadas la provisión FALLA: Suricata vivo y ciego, con 0 firmas,
      # es lo que vio DAY323 ([SURICATA-ARRANQUE-D323]).
      bash /vagrant/scripts/terceros/suricata_reglas_instalar.sh || { echo "❌ reglas de Suricata"; exit 1; }
      REGLAS=/var/lib/suricata/rules/suricata.rules
      echo "Rules: $REGLAS ($(wc -l < "$REGLAS") líneas)"
""")],
  },
  "Makefile": {
    "antes":   "4ffa55c9177172feb80a23f575fde57b1f1dcebc3dd31328915f8e00034237da",
    "anclas": [(
"""\t@$(EMECAS_PASO) test-semgrep-reglas-instalar -- $(MAKE) test-semgrep-reglas-instalar
""",
"""\t@$(EMECAS_PASO) test-semgrep-reglas-instalar -- $(MAKE) test-semgrep-reglas-instalar
\t@$(EMECAS_PASO) test-suricata-reglas-instalar -- $(MAKE) test-suricata-reglas-instalar
"""), (
""".PHONY: test-semgrep-reglas-instalar
test-semgrep-reglas-instalar:
\t@bash scripts/terceros/test_semgrep_reglas_instalar.sh
""",
""".PHONY: test-semgrep-reglas-instalar
test-semgrep-reglas-instalar:
\t@bash scripts/terceros/test_semgrep_reglas_instalar.sh

# [SURICATA-REGLAS-D353] test-suricata-reglas-instalar (Mac, sin VMs ni red): las funciones de
# scripts/terceros/suricata_reglas_instalar.sh (provisioning/suricata-reglas/URL, versión de suricata -V, nombre en la
# caché de suricata-update medido DAY353, md5 publicado, descarga comprobada con un wget de juguete: md5 distinto, ET
# publicando entre tarball y .md5, sin .md5, tarball vacío, http://) y su cableado en el Vagrantfile; también contra
# funciones que lo aceptan todo.
.PHONY: test-suricata-reglas-instalar
test-suricata-reglas-instalar:
\t@bash scripts/terceros/test_suricata_reglas_instalar.sh
""")],
  },
}
LLEGADA = {
  "Vagrantfile": "cbb57778797abb21269bdcfc042f19a0b266ade1fb3e406469b292219d4687f2",
  "Makefile":    "ca87a9c3146d151dfb2e59c8d9aa74feed649991c9de789f3fda308be16bbc41",
}

nuevos = {}
for f, c in CAMBIOS.items():
  b = open(f, "rb").read()
  if sha(b) != c["antes"]:
    sys.exit(f"FALLA: {f}: sha256 de partida {sha(b)}; esperaba {c['antes']}. No escribo nada.")
  s = b.decode("utf-8")
  for viejo, nuevo in c["anclas"]:
    n = s.count(viejo)
    if n != 1:
      sys.exit(f"FALLA: {f}: un ancla sale {n} veces (esperaba 1). No escribo nada.")
    s = s.replace(viejo, nuevo)
  nb = s.encode("utf-8")
  if sha(nb) != LLEGADA[f]:
    sys.exit(f"FALLA: {f}: sha256 de llegada {sha(nb)}; esperaba {LLEGADA[f]}. No escribo nada.")
  nuevos[f] = nb

for f, nb in nuevos.items():
  modo = os.stat(f).st_mode & 0o7777
  tmp = f + ".d353.tmp"
  with open(tmp, "wb") as o: o.write(nb)
  os.chmod(tmp, modo)
  os.replace(tmp, f)
  print(f"OK {f}: sha256 {sha(nb)}, modo {oct(modo)}")
