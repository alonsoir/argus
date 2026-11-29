#!/usr/bin/env python3
# scripts/etcd_ha/d341_cache_falco.py — [CACHE-DESCARGAS-D341] parcheador de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, Falco
# (decisiones de Alonso DAY336 y DAY341). Desde la raíz del repo, sobre main 9be798a6:
#   python3 -I scripts/etcd_ha/d341_cache_falco.py
# Comprueba el sha256 de partida de cada fichero, cada ancla exactamente una vez y el sha256 de llegada; si algo falla
# no escribe NADA. Conserva el modo de los ficheros que modifica; los nuevos, 0644. No borra dist/vendor/CHECKSUMS
# (eso, con git rm) ni ejecuta git.
import hashlib, json, os, sys

PLAN = json.loads(r'''{
 "modificados": [
  {
   "f": ".gitignore",
   "sha_partida": "98129f9f688244b1be224ebda7052539cceca5ef0420d1511a9a9bc320ddc0a5",
   "sha_llegada": "0c86692a11943fdd16c583d4683a053035a3a6cb779dd7645b1d03ca3419eba5",
   "anclas": [
    [
     "dist/vendor/*\n!dist/vendor/CHECKSUMS\n*.deb\n",
     "dist/vendor/*\n*.deb\n"
    ]
   ]
  },
  {
   "f": "Makefile",
   "sha_partida": "2b8547eeb869557de8ab7f6434c21657ea1dd21db2b6de8146bc74ad786ad787",
   "sha_llegada": "287cd0a72d8786c48e9cb4159f656ce6cc0e01778751b39267d6cf5cf45ef5a2",
   "anclas": [
    [
     "\t@$(EMECAS_PASO) vagrant-destroy -- vagrant destroy -f\n\t@$(EMECAS_PASO) clean-host-builds -- $(MAKE) clean-host-builds\n",
     "\t@$(EMECAS_PASO) vagrant-destroy -- vagrant destroy -f\n\t@# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY341): con las VMs destruidas,\n\t@# dist/vendor/ vacío; en esta corrida el defender baja cada .deb de terceros una sola vez, de su mantenedor\n\t@$(EMECAS_PASO) cache-descargas-vaciar -- $(MAKE) cache-descargas-vaciar\n\t@$(EMECAS_PASO) clean-host-builds -- $(MAKE) clean-host-builds\n"
    ],
    [
     "\t@$(EMECAS_PASO) test-apt-oficial-reintento -- $(MAKE) test-apt-oficial-reintento\n\t@$(EMECAS_PASO) test-ml-entreno -- $(MAKE) test-ml-entreno\n",
     "\t@$(EMECAS_PASO) test-apt-oficial-reintento -- $(MAKE) test-apt-oficial-reintento\n\t@$(EMECAS_PASO) test-apt-deb-fijado -- $(MAKE) test-apt-deb-fijado\n\t@$(EMECAS_PASO) test-ml-entreno -- $(MAKE) test-ml-entreno\n"
    ],
    [
     "\t@bash scripts/vigilancia/test_apt_oficial_reintento.sh\n\n",
     "\t@bash scripts/vigilancia/test_apt_oficial_reintento.sh\n\n# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY336 y DAY341).\n# cache-descargas-vaciar (Mac, paso del EMECAS tras vagrant-destroy): escribe el valor aplicado de\n# argus_lab_cache_descargas (all.yml, validado por scripts/emecas/lab_comun.rb) y su descripción, y vacía dist/vendor/\n# (dice cada fichero que borra). Así, en cada corrida el defender baja cada .deb de terceros una sola vez, de su\n# mantenedor, y lo comprueba con provisioning/<producto>/SHA256; con la caché encendida, las demás VMs lo toman de ahí.\n# test-apt-deb-fijado (Mac, sin VMs ni red): ao_sha256_esperado, ao_deb_comprobado, ao_deb_obtener (descarga, cache y\n# directo) y ao_instalar_deb_fijado de scripts/vigilancia/lib_apt_oficial.sh con apt-get, apt-cache, apt-mark,\n# dpkg-deb y dpkg-query de juguete; provisioning/falco/SHA256 y quién usa todo esto; también contra funciones que lo\n# aceptan todo.\n.PHONY: cache-descargas-vaciar test-apt-deb-fijado\ncache-descargas-vaciar:\n\t@ruby scripts/emecas/lab_comun.rb cache ansible/inventory/group_vars/all.yml > /dev/null\n\t@mkdir -p dist/vendor\n\t@find dist/vendor -mindepth 1 -maxdepth 1 -print -delete\n\t@echo \"[CACHE-DESCARGAS-D341] dist/vendor/ vacío\"\n\ntest-apt-deb-fijado:\n\t@bash scripts/vigilancia/test_apt_deb_fijado.sh\n\n"
    ],
    [
     "# vendor-download — verifica Falco .deb en dist/vendor/ (producido por EMECAS dev)\n# El .deb lo descarga el Vagrantfile dev durante provisioning. Este target solo verifica.\n# ─────────────────────────────────────────────────────────────────────────────\n",
     "# vendor-download — verifica Falco .deb en dist/vendor/ (producido por EMECAS dev)\n# [CACHE-DESCARGAS-D341] el .deb lo baja el aprovisionador falco del defender (falco_instalar.sh descarga); este target\n# solo verifica, contra provisioning/falco/SHA256 (la autoridad; ya no hay un fichero de hashes en dist/vendor/).\n# ─────────────────────────────────────────────────────────────────────────────\n"
    ],
    [
     "vendor-download:\n\t@if ! ls dist/vendor/falco_*.deb 1>/dev/null 2>&1; then \\\n\t\techo \"FAIL: dist/vendor/falco_*.deb no encontrado.\"; \\\n\t\techo \"      Ejecuta EMECAS dev primero: vagrant destroy -f && vagrant up && make bootstrap && make test-all\"; \\\n\t\texit 1; \\\n",
     "vendor-download:\n\t@V=$$(tr -d '[:space:]' < provisioning/falco/VERSION); N=falco_$${V}_amd64.deb; D=dist/vendor/$$N; \\\n\tif [ ! -f \"$$D\" ]; then \\\n\t\techo \"FAIL: $$D no encontrado.\"; \\\n\t\techo \"      Lo baja el defender al aprovisionarse (aprovisionador falco): vagrant provision defender\"; \\\n\t\texit 1; \\\n"
    ],
    [
     "\t\texit 1; \\\n\tfi\n\t@EXPECTED=$$(grep falco dist/vendor/CHECKSUMS 2>/dev/null | cut -d' ' -f1); \\\n\tACTUAL=$$(sha256sum dist/vendor/falco_*.deb | cut -d' ' -f1); \\\n\tif [ \"$$ACTUAL\" != \"$$EXPECTED\" ]; then \\\n\t\techo \"FAIL: hash de dist/vendor/falco_*.deb no coincide con CHECKSUMS\"; \\\n\t\techo \"      Ejecuta EMECAS dev para regenerar\"; \\\n\t\texit 1; \\\n",
     "\t\texit 1; \\\n\tfi; \\\n\tEXPECTED=$$(grep -v '^[[:space:]]*#' provisioning/falco/SHA256 | awk -v n=\"$$N\" 'NF == 2 && $$2 == n {print $$1}'); \\\n\tACTUAL=$$(shasum -a 256 \"$$D\" | cut -d' ' -f1); \\\n\tif [ -z \"$$EXPECTED\" ] || [ \"$$ACTUAL\" != \"$$EXPECTED\" ]; then \\\n\t\techo \"FAIL: sha256 de $$D ($$ACTUAL) no es el de provisioning/falco/SHA256 ($${EXPECTED:-sin línea para $$N})\"; \\\n\t\texit 1; \\\n"
    ],
    [
     "\t\texit 1; \\\n\tfi\n\t@echo \"✅ dist/vendor/falco_*.deb verificado (SHA-256 OK)\"\n\n",
     "\t\texit 1; \\\n\tfi; \\\n\techo \"✅ $$D verificado contra provisioning/falco/SHA256\"\n\n"
    ]
   ]
  },
  {
   "f": "Vagrantfile",
   "sha_partida": "1f73fdadafdb5851aac81eca667d7ad5c58048af8e37f4b235a0e5a7c2907733",
   "sha_llegada": "1d2ed749c0dab192f1e51ec146dcb372300214dbab5d48dc799de40dcdc2552a",
   "anclas": [
    [
     "ARGUS_GROUP_VARS_TODOS = File.expand_path(File.join(\"ansible\", \"inventory\", \"group_vars\", \"all.yml\"), __dir__)\nARGUS_DEBIAN_SNAPSHOT, _limite_vm, errores_comun, avisos_comun, _aplicados_comun = ArgusLabComun.cargar(ARGUS_GROUP_VARS_TODOS)\navisos_comun.each { |a| warn \"[DEBIAN-FECHA-D329] AVISO #{a}\" }\n",
     "ARGUS_GROUP_VARS_TODOS = File.expand_path(File.join(\"ansible\", \"inventory\", \"group_vars\", \"all.yml\"), __dir__)\n# [CACHE-DESCARGAS-D341] y la caché de descargas (argus_lab_cache_descargas y su descripción; falta o mal: true, con\n# aviso). Su valor, de dónde sale y su descripción van al log del aprovisionador falco de cada VM (ARGUS_LAB_CACHE_NOTA).\nARGUS_DEBIAN_SNAPSHOT, _limite_vm, errores_comun, avisos_comun, aplicados_comun, ARGUS_LAB_CACHE_DESCARGAS,\n  ARGUS_LAB_CACHE_DESCARGAS_DESCRIPCION = ArgusLabComun.cargar(ARGUS_GROUP_VARS_TODOS)\nARGUS_LAB_CACHE_NOTA = \"[CACHE-DESCARGAS-D341] \" +\n  aplicados_comun.grep(/\\Aargus_lab_cache_descargas=/).join(\"; \") + \": \" + ARGUS_LAB_CACHE_DESCARGAS_DESCRIPCION\navisos_comun.each { |a| warn \"[DEBIAN-FECHA-D329] AVISO #{a}\" }\n"
    ],
    [
     "      echo \"✅ PROVISIONING COMPLETED SUCCESSFULLY!\"\n      # Falco .deb — descargado en dev VM → dist/vendor/ para instalar offline en hardened VM (ADR-030 BSR)\n      # dist/vendor/ es la fuente de verdad. CHECKSUMS generado aquí y committeado. .deb gitignored.\n      # [VIGILANCIA-D321] la versión de provisioning/falco/VERSION (la misma que instala falco_instalar.sh) y el repositorio\n      # con la clave comprobada por huella (provisioning/falco/CLAVE); un .deb de otra versión se borra.\n      mkdir -p /vagrant/dist/vendor\n      FV=$(tr -d '[:space:]' < /vagrant/provisioning/falco/VERSION)\n      find /vagrant/dist/vendor -maxdepth 1 -name 'falco_*.deb' ! -name \"falco_${FV}_amd64.deb\" -print -delete\n      if [ -f \"/vagrant/dist/vendor/falco_${FV}_amd64.deb\" ]; then\n        echo \"✅ Falco ${FV} .deb ya presente en /vagrant/dist/vendor/\"\n      else\n        echo \"📦 Descargando Falco ${FV} .deb → dist/vendor/...\"\n        . /vagrant/scripts/vigilancia/lib_apt_oficial.sh\n        repo_oficial falcosecurity https://falco.org/repo/falcosecurity-packages.asc /vagrant/provisioning/falco/CLAVE \\\n          https://download.falco.org/packages/deb \"stable main\" || { echo \"❌ repositorio de Falco\"; exit 1; }\n        actualizar_indices || { echo \"❌ apt-get update (repositorio de Falco)\"; exit 1; }\n        (cd /vagrant/dist/vendor && apt-get download \"falco=${FV}\") || { echo \"❌ apt-get download falco=${FV}\"; exit 1; }\n        echo \"✅ Falco ${FV} .deb descargado en /vagrant/dist/vendor/\"\n      fi\n      sha256sum /vagrant/dist/vendor/falco_*.deb > /vagrant/dist/vendor/CHECKSUMS\n      echo \"✅ dist/vendor/CHECKSUMS actualizado\"\n\n",
     "      echo \"✅ PROVISIONING COMPLETED SUCCESSFULLY!\"\n      # [CACHE-DESCARGAS-D341] el .deb de Falco para la VM hardened (ADR-030) ya no se baja aquí: lo deja en dist/vendor/\n      # el aprovisionador falco del defender (falco_instalar.sh descarga), comprobado con provisioning/falco/SHA256.\n\n"
    ],
    [
     "    # aRGus; todo o nada y run: always (con todo ya puesto no cambia nada). El agente de Wazuh es el primer aprovisionador.\n    defender.vm.provision \"shell\", name: \"falco\", run: \"always\", inline: \"bash /vagrant/scripts/vigilancia/falco_instalar.sh\"\n\n",
     "    # aRGus; todo o nada y run: always (con todo ya puesto no cambia nada). El agente de Wazuh es el primer aprovisionador.\n    # [CACHE-DESCARGAS-D341] el defender es la VM que descarga: baja el .deb una vez por corrida a dist/vendor/ (o lo\n    # usa si ya está con el sha256 de provisioning/falco/SHA256) e instala desde él.\n    defender.vm.provision \"shell\", name: \"falco\", run: \"always\", args: [\"descarga\", ARGUS_LAB_CACHE_NOTA],\n      inline: 'bash /vagrant/scripts/vigilancia/falco_instalar.sh \"$@\"'\n\n"
    ],
    [
     "    # En el PR2c (Vault en todos los nodos) se borran ese fichero y esta elección.\n    etcd.vm.provision \"shell\", name: \"falco\", run: \"always\", inline: \"bash /vagrant/scripts/vigilancia/falco_instalar.sh\"\n    etcd.vm.provision \"shell\", name: \"argus-disco\", run: \"always\",\n",
     "    # En el PR2c (Vault en todos los nodos) se borran ese fichero y esta elección.\n    # [CACHE-DESCARGAS-D341] con argus_lab_cache_descargas encendido, el .deb de dist/vendor/ que dejó el defender (sin\n    # él, FALLA: no se baja); apagado, del repositorio de Falco. En los dos casos, comprobado con provisioning/falco/SHA256.\n    etcd.vm.provision \"shell\", name: \"falco\", run: \"always\",\n      args: [(ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"), ARGUS_LAB_CACHE_NOTA],\n      inline: 'bash /vagrant/scripts/vigilancia/falco_instalar.sh \"$@\"'\n    etcd.vm.provision \"shell\", name: \"argus-disco\", run: \"always\",\n"
    ]
   ]
  },
  {
   "f": "ansible/inventory/group_vars/all.yml",
   "sha_partida": "c08a78f0e54a1a9db2e21e7a7fd374d8a94627894fc76b493a22387618ea2188",
   "sha_llegada": "4194dc9919ef9d80fc3535465382260feb4343f76d660c121cffb4a436cafbbb",
   "anclas": [
    [
     "argus_lab_llamada_vm_limite_s: 60\n",
     "argus_lab_llamada_vm_limite_s: 60\n\n# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY336 y DAY341): caché de descargas\n# de software de terceros. Una sola VM descarga, el defender, una vez por corrida (el EMECAS vacía dist/vendor/ al\n# empezar: make cache-descargas-vaciar). La autoridad es el sha256 del repo (provisioning/<producto>/SHA256), comprobado\n# en cada VM antes de instalar; la caché solo transporta. Lo valida scripts/emecas/lab_comun.rb.\n# argus_lab_cache_descargas: true o false (sin comillas). Falta o mal: true, avisando (decisión de Alonso DAY341: una\n# sola descarga por corrida, encendida en el fichero y en el código).\n# argus_lab_cache_descargas_descripcion: qué hace el interruptor; va al log con su valor. Texto de una línea, de 1 a 500\n# caracteres. Falta o mal: la del código (la misma que esta), avisando.\nargus_lab_cache_descargas: true\nargus_lab_cache_descargas_descripcion: \"true: el defender baja cada .deb de terceros una vez por corrida a dist/vendor/ (el EMECAS la vacía al empezar) y las demás VMs lo toman de ahí; si no está, FALLAN. false: cada VM lo baja de su mantenedor. En los dos casos cada VM comprueba el sha256 de provisioning/<producto>/SHA256 antes de instalar. Hoy: Falco.\"\n"
    ]
   ]
  },
  {
   "f": "scripts/emecas/lab_comun.rb",
   "sha_partida": "500a0a9467913947c793bbe87e4c19d06d70acc7a462d5b2f91e7e1e997ecbff",
   "sha_llegada": "61c0ec460e4884f80e48cf903c9912bda61b6a4a27353ad2be8baeb5d9636161",
   "anclas": [
    [
     "#   argus_lab_llamada_vm_limite_s  entero [10, 600]. Falta o mal -> 60, con aviso.\n#\n",
     "#   argus_lab_llamada_vm_limite_s  entero [10, 600]. Falta o mal -> 60, con aviso.\n#   argus_lab_cache_descargas      [CACHE-DESCARGAS-D341] true o false (booleano de YAML, sin comillas). Falta o mal ->\n#                                  true (una sola descarga, en el defender), con aviso.\n#   argus_lab_cache_descargas_descripcion  texto de una línea, de 1 a 500 caracteres: qué hace el interruptor encendido\n#                                  y apagado (va al log con su valor). Falta o mal -> el de DESCRIPCION_DEFECTO, con aviso.\n#\n"
    ],
    [
     "#                  ruby lab_comun.rb limite <all.yml>  -> imprime el límite; la línea de origen a stderr\nrequire \"yaml\"\n",
     "#                  ruby lab_comun.rb limite <all.yml>  -> imprime el límite; la línea de origen a stderr\n#                  ruby lab_comun.rb cache <all.yml>   -> imprime true o false; a stderr, el valor aplicado, de dónde\n#                                                         sale y la descripción\nrequire \"yaml\"\n"
    ],
    [
     "  LIMITE_MAX = 600\n  FABRICANTE = \"ERROR DE FABRICANTE: avisar a aRGus (el laboratorio debió verlo antes); no es un fallo del despliegue\"\n",
     "  LIMITE_MAX = 600\n  CACHE_DEFECTO = true  # el mismo valor que trae all.yml (decisión de Alonso DAY341)\n  DESCRIPCION_MAX = 500\n  # La misma que trae all.yml (DAY308: los defectos del código son los valores del fichero).\n  DESCRIPCION_DEFECTO = \"true: el defender baja cada .deb de terceros una vez por corrida a dist/vendor/ (el EMECAS la \" \\\n                        \"vacía al empezar) y las demás VMs lo toman de ahí; si no está, FALLAN. false: cada VM lo baja \" \\\n                        \"de su mantenedor. En los dos casos cada VM comprueba el sha256 de provisioning/<producto>/SHA256 \" \\\n                        \"antes de instalar. Hoy: Falco.\"\n  FABRICANTE = \"ERROR DE FABRICANTE: avisar a aRGus (el laboratorio debió verlo antes); no es un fallo del despliegue\"\n"
    ],
    [
     "\n  # -> [fecha_o_nil, limite, errores, avisos, aplicados]\n  def self.cargar(ruta, ahora = Time.now.utc)\n",
     "\n  # -> [fecha_o_nil, limite, errores, avisos, aplicados, cache, descripcion]\n  def self.cargar(ruta, ahora = Time.now.utc)\n"
    ],
    [
     "    rescue StandardError => e\n      return [nil, LIMITE_DEFECTO, [\"#{ruta}: no se puede leer (#{e.class}: #{e.message}). #{FABRICANTE}\"], [], []]\n    end\n",
     "    rescue StandardError => e\n      return [nil, LIMITE_DEFECTO, [\"#{ruta}: no se puede leer (#{e.class}: #{e.message}). #{FABRICANTE}\"], [], [],\n              CACHE_DEFECTO, DESCRIPCION_DEFECTO]\n    end\n"
    ],
    [
     "\n    [fecha, limite, errores, avisos, aplicados]\n  end\n",
     "\n    cache = CACHE_DEFECTO\n    c = datos[\"argus_lab_cache_descargas\"]\n    tipo = \"true o false, sin comillas\"\n    if c.nil?\n      avisos << \"argus_lab_cache_descargas: falta en #{ruta} (#{tipo}); se aplica #{CACHE_DEFECTO}\"\n      aplicados << \"argus_lab_cache_descargas=#{CACHE_DEFECTO} (defecto del código: falta en #{ruta})\"\n    elsif c != true && c != false\n      avisos << \"argus_lab_cache_descargas: #{c.inspect} mal en #{ruta} (#{tipo}); se aplica #{CACHE_DEFECTO}\"\n      aplicados << \"argus_lab_cache_descargas=#{CACHE_DEFECTO} (defecto del código: #{c.inspect} mal formado)\"\n    else\n      cache = c\n      aplicados << \"argus_lab_cache_descargas=#{c} (de #{ruta})\"\n    end\n\n    descripcion = DESCRIPCION_DEFECTO\n    d = datos[\"argus_lab_cache_descargas_descripcion\"]\n    texto = \"texto de una línea, de 1 a #{DESCRIPCION_MAX} caracteres\"\n    if d.nil?\n      avisos << \"argus_lab_cache_descargas_descripcion: falta en #{ruta} (#{texto}); se aplica la del código\"\n      aplicados << \"argus_lab_cache_descargas_descripcion (defecto del código: falta en #{ruta})\"\n    elsif !d.is_a?(String) || d.strip.empty? || d.length > DESCRIPCION_MAX || d.include?(\"\\n\")\n      avisos << \"argus_lab_cache_descargas_descripcion: mal en #{ruta} (#{texto}); se aplica la del código\"\n      aplicados << \"argus_lab_cache_descargas_descripcion (defecto del código: mal formada)\"\n    else\n      descripcion = d\n      aplicados << \"argus_lab_cache_descargas_descripcion (de #{ruta})\"\n    end\n\n    [fecha, limite, errores, avisos, aplicados, cache, descripcion]\n  end\n"
    ],
    [
     "  campo, ruta = ARGV\n  unless %w[fecha limite].include?(campo) && ruta\n    warn \"uso: ruby #{File.basename(__FILE__)} fecha|limite <all.yml>\"\n    exit 2\n",
     "  campo, ruta = ARGV\n  unless %w[fecha limite cache].include?(campo) && ruta\n    warn \"uso: ruby #{File.basename(__FILE__)} fecha|limite|cache <all.yml>\"\n    exit 2\n"
    ],
    [
     "  end\n  fecha, limite, errores, avisos, aplicados = ArgusLabComun.cargar(ruta)\n  avisos.each { |a| warn \"[DEBIAN-FECHA-D329] ⚠️  AVISO #{a}\" }\n",
     "  end\n  fecha, limite, errores, avisos, aplicados, cache, descripcion = ArgusLabComun.cargar(ruta)\n  avisos.each { |a| warn \"[DEBIAN-FECHA-D329] ⚠️  AVISO #{a}\" }\n"
    ],
    [
     "    puts fecha\n  else\n    aplicados.grep(/\\Aargus_lab_llamada_vm_limite_s=/).each { |a| warn \"[DEBIAN-FECHA-D329] aplicado #{a}\" }\n",
     "    puts fecha\n  elsif campo == \"limite\"\n    aplicados.grep(/\\Aargus_lab_llamada_vm_limite_s=/).each { |a| warn \"[DEBIAN-FECHA-D329] aplicado #{a}\" }\n"
    ],
    [
     "    puts limite\n  end\n",
     "    puts limite\n  else\n    aplicados.grep(/\\Aargus_lab_cache_descargas/).each { |a| warn \"[CACHE-DESCARGAS-D341] aplicado #{a}\" }\n    warn \"[CACHE-DESCARGAS-D341] #{descripcion}\"\n    puts cache\n  end\n"
    ]
   ]
  },
  {
   "f": "scripts/emecas/test_lab_comun.rb",
   "sha_partida": "94fbd244d0121e26b84f929c5a97bc6cb34de072530b254b6aff7120dde69580",
   "sha_llegada": "4d3ff7d1f9b78b4077175f5eef821682488382e41b8394aca7463005b4586b61",
   "anclas": [
    [
     "AHORA = Time.utc(2026, 11, 17, 6, 0, 0)\n$fallos = 0\n",
     "AHORA = Time.utc(2026, 11, 17, 6, 0, 0)\n# [CACHE-DESCARGAS-D341] los dos campos de la caché de descargas, válidos: los casos de fecha y límite los llevan para\n# que sus avisos no se cuenten.\nCACHE_OK = \"argus_lab_cache_descargas: false\\nargus_lab_cache_descargas_descripcion: \\\"una línea\\\"\\n\"\n$fallos = 0\n"
    ],
    [
     "\ncaso(\"fecha y límite válidos\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\n\") do |f, l, e, a, ap|\n  f == \"20261115T000000Z\" && l == 30 && e.empty? && a.empty? && ap.size == 2\nend\n",
     "\ncaso(\"fecha y límite válidos\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\n\" + CACHE_OK) do |f, l, e, a, ap|\n  f == \"20261115T000000Z\" && l == 30 && e.empty? && a.empty? && ap.size == 4\nend\n"
    ],
    [
     "end\ncaso(\"límite ausente -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\n\") do |f, l, e, a, ap|\n  f && l == 60 && e.empty? && a.size == 1 && a[0].include?(\"falta\") && ap.any? { |x| x.include?(\"defecto del código\") }\n",
     "end\ncaso(\"límite ausente -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\n\" + CACHE_OK) do |f, l, e, a, ap|\n  f && l == 60 && e.empty? && a.size == 1 && a[0].include?(\"falta\") && ap.any? { |x| x.include?(\"defecto del código\") }\n"
    ],
    [
     "end\ncaso(\"límite fuera de rango -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 5\\n\") do |_f, l, e, a, _ap|\n  l == 60 && e.empty? && a.size == 1 && a[0].include?(\"mal\")\n",
     "end\ncaso(\"límite fuera de rango -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 5\\n\" + CACHE_OK) do |_f, l, e, a, _ap|\n  l == 60 && e.empty? && a.size == 1 && a[0].include?(\"mal\")\n"
    ],
    [
     "end\ncaso(\"límite de tipo erróneo -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: \\\"30\\\"\\n\") do |_f, l, _e, a, _ap|\n  l == 60 && a.size == 1\n",
     "end\ncaso(\"límite de tipo erróneo -> 60 con aviso\", \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: \\\"30\\\"\\n\" + CACHE_OK) do |_f, l, _e, a, _ap|\n  l == 60 && a.size == 1\n"
    ],
    [
     "\nputs \"#{$casos - $fallos}/#{$casos} casos\"\n",
     "\n# [CACHE-DESCARGAS-D341] argus_lab_cache_descargas y su descripción\nBASE = \"argus_debian_snapshot: \\\"20261115T000000Z\\\"\\nargus_lab_llamada_vm_limite_s: 30\\n\"\nDESC = \"argus_lab_cache_descargas_descripcion: \\\"una línea\\\"\\n\"\ncaso(\"caché true\", BASE + \"argus_lab_cache_descargas: true\\n\" + DESC) do |_f, _l, e, a, ap, c, d|\n  c == true && d == \"una línea\" && e.empty? && a.empty? && ap.include?(\"argus_lab_cache_descargas=true (de #{ap[0][/\\(de (.*)\\)/, 1]})\")\nend\ncaso(\"caché false\", BASE + \"argus_lab_cache_descargas: false\\n\" + DESC) do |_f, _l, e, a, _ap, c, _d|\n  c == false && e.empty? && a.empty?\nend\n# El defecto es true (DAY341): los casos mal formados dicen «false» de otra manera, para que caer en el defecto se vea.\ncaso(\"caché ausente -> true con aviso\", BASE + DESC) do |_f, _l, e, a, ap, c, _d|\n  c == true && e.empty? && a.size == 1 && a[0].include?(\"argus_lab_cache_descargas: falta\") &&\n    ap.any? { |x| x.start_with?(\"argus_lab_cache_descargas=true (defecto del código\") }\nend\ncaso(\"caché entre comillas (\\\"false\\\") -> true con aviso\", BASE + \"argus_lab_cache_descargas: \\\"false\\\"\\n\" + DESC) do |_f, _l, e, a, _ap, c, _d|\n  c == true && e.empty? && a.size == 1 && a[0].include?(\"mal\")\nend\ncaso(\"caché 0 -> true con aviso\", BASE + \"argus_lab_cache_descargas: 0\\n\" + DESC) do |_f, _l, _e, a, _ap, c, _d|\n  c == true && a.size == 1 && a[0].include?(\"mal\")\nend\n# Medido DAY341: Psych (YAML 1.1) lee yes como el booleano true, no como texto.\ncaso(\"caché yes (booleano en el YAML de Ruby) -> true\", BASE + \"argus_lab_cache_descargas: yes\\n\" + DESC) do |_f, _l, _e, a, _ap, c, _d|\n  c == true && a.empty?\nend\ncaso(\"caché \\\"no\\\" entre comillas -> true con aviso\", BASE + \"argus_lab_cache_descargas: \\\"no\\\"\\n\" + DESC) do |_f, _l, _e, a, _ap, c, _d|\n  c == true && a.size == 1 && a[0].include?(\"mal\")\nend\ncaso(\"descripción ausente -> la del código con aviso\", BASE + \"argus_lab_cache_descargas: false\\n\") do |_f, _l, e, a, _ap, c, d|\n  c == false && d == ArgusLabComun::DESCRIPCION_DEFECTO && e.empty? && a.size == 1 && a[0].include?(\"descripcion: falta\")\nend\ncaso(\"descripción vacía -> la del código con aviso\", BASE + \"argus_lab_cache_descargas: true\\nargus_lab_cache_descargas_descripcion: \\\"  \\\"\\n\") do |_f, _l, _e, a, _ap, _c, d|\n  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1 && a[0].include?(\"mal\")\nend\ncaso(\"descripción de 501 caracteres -> la del código con aviso\",\n     BASE + \"argus_lab_cache_descargas: true\\nargus_lab_cache_descargas_descripcion: \\\"#{'x' * 501}\\\"\\n\") do |_f, _l, _e, a, _ap, _c, d|\n  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1\nend\ncaso(\"descripción de dos líneas -> la del código con aviso\",\n     BASE + \"argus_lab_cache_descargas: true\\nargus_lab_cache_descargas_descripcion: \\\"uno\\\\ndos\\\"\\n\") do |_f, _l, _e, a, _ap, _c, d|\n  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1\nend\ncaso(\"descripción numérica -> la del código con aviso\", BASE + \"argus_lab_cache_descargas: true\\nargus_lab_cache_descargas_descripcion: 5\\n\") do |_f, _l, _e, a, _ap, _c, d|\n  d == ArgusLabComun::DESCRIPCION_DEFECTO && a.size == 1\nend\n\n# El all.yml del repo: sin avisos ni errores, y su descripción es la del código.\nr = ArgusLabComun.cargar(File.expand_path(File.join(__dir__, \"..\", \"..\", \"ansible\", \"inventory\", \"group_vars\", \"all.yml\")), AHORA)\nok = r[2].empty? && r[3].empty? && r[6] == ArgusLabComun::DESCRIPCION_DEFECTO && r[5] == ArgusLabComun::CACHE_DEFECTO\n$casos += 1\n$fallos += 1 unless ok\nputs \"#{ok ? '✅' : '❌'} all.yml del repo: sin avisos, con la descripción y el valor que trae el código\"\n\nputs \"#{$casos - $fallos}/#{$casos} casos\"\n"
    ]
   ]
  },
  {
   "f": "scripts/vigilancia/falco_instalar.sh",
   "sha_partida": "98f17b32c3bf935df9d05b1e0d0cd25f2939e74b7dd9596ccc6beeb5a0cbb1a6",
   "sha_llegada": "8b4bc651c967ca12b997f97a3a63a91530165c679e0caff406c7e3aa4517041d",
   "anclas": [
    [
     "# Se ejecuta EN la VM etcd y en el defender, como root: aprovisionador \"falco\" del Vagrantfile (run: always).\n# Lee de provisioning/falco/ (nada en el código):\n",
     "# Se ejecuta EN la VM etcd y en el defender, como root: aprovisionador \"falco\" del Vagrantfile (run: always).\n# Uso: falco_instalar.sh ORIGEN [NOTA]\n#   ORIGEN  de dónde sale el .deb ([CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, ao_deb_obtener de\n#           lib_apt_oficial.sh): descarga en el defender (lo baja una vez por corrida a la caché dist/vendor/, que el\n#           EMECAS vacía al empezar); en los nodos, cache con argus_lab_cache_descargas encendido (all.yml; sin el .deb\n#           en la caché, FALLA) y directo apagado (cada nodo lo baja del repositorio de Falco).\n#   NOTA    línea para el log: el valor aplicado de argus_lab_cache_descargas y de dónde sale (la pone el Vagrantfile).\n# Lee de provisioning/falco/ (nada en el código):\n"
    ],
    [
     "#   VERSION            versión exacta del paquete falco\n#   CLAVE              huella de la clave de firma de Falco (lib_apt_oficial.sh)\n",
     "#   VERSION            versión exacta del paquete falco\n#   SHA256             sha256 del .deb de esa versión: no se instala otro, venga de donde venga\n#   CLAVE              huella de la clave de firma de Falco (lib_apt_oficial.sh)\n"
    ],
    [
     "# con un despliegue (el paquete lo enmascara con FALCOCTL_ENABLED=no; aquí se comprueba). Servicio: falco-modern-bpf.\n# Pasos: 1 instala (o actualiza/baja) a VERSION y hold, solo si hace falta; 2 pone los dos ficheros si cambian (con copia\n# de lo anterior) y valida con falco --dry-run: tiene que cargar argus_lab.yaml UNA vez y quedar activas exactamente sus\n",
     "# con un despliegue (el paquete lo enmascara con FALCOCTL_ENABLED=no; aquí se comprueba). Servicio: falco-modern-bpf.\n# Pasos: 1 consigue el .deb de VERSION comprobado con SHA256 (en el defender, siempre: la caché sirve a los nodos y a la\n# VM hardened; en los nodos, solo si hay que instalar) y lo instala con hold, solo si hace falta; 2 pone los dos ficheros si cambian (con copia\n# de lo anterior) y valida con falco --dry-run: tiene que cargar argus_lab.yaml UNA vez y quedar activas exactamente sus\n"
    ],
    [
     "[ \"$(id -u)\" = 0 ] || fallo \"hay que ejecutarlo como root\"\nfor f in VERSION CLAVE argus_lab.yaml argus_salida.yaml; do [ -r \"$SRC/$f\" ] || fallo \"no leo $SRC/$f\"; done\nV=$(tr -d '[:space:]' < \"$SRC/VERSION\")\n",
     "[ \"$(id -u)\" = 0 ] || fallo \"hay que ejecutarlo como root\"\nORIGEN=${1:-}\nNOTA=${2:-}\ncase \"$ORIGEN\" in\n  descarga|cache|directo) ;;\n  *) fallo \"origen del .deb '$ORIGEN' (descarga en el defender; cache o directo en los nodos, según argus_lab_cache_descargas)\" ;;\nesac\nCACHE=${VIGILANCIA_FALCO_CACHE:-/vagrant/dist/vendor}\nfor f in VERSION SHA256 CLAVE argus_lab.yaml argus_salida.yaml; do [ -r \"$SRC/$f\" ] || fallo \"no leo $SRC/$f\"; done\nV=$(tr -d '[:space:]' < \"$SRC/VERSION\")\n"
    ],
    [
     "# 1 paquete\nTENGO=$(dpkg-query -W -f='${Version}' falco 2>/dev/null || true)\n",
     "# 1 paquete\nlog \"origen del .deb: $ORIGEN; caché $CACHE\"\n[ -z \"$NOTA\" ] || log \"$NOTA\"\n# Solo si hay que bajar el .deb: el repositorio de Falco con su clave comprobada y los índices al día.\npreparar_repo() {\n  repo_oficial falcosecurity https://falco.org/repo/falcosecurity-packages.asc \"$SRC/CLAVE\" \\\n    https://download.falco.org/packages/deb \"stable main\" || { log \"FALLA: repositorio de Falco\"; return 1; }\n  actualizar_indices || { log \"FALLA: apt-get update\"; return 1; }\n}\nTENGO=$(dpkg-query -W -f='${Version}' falco 2>/dev/null || true)\n"
    ],
    [
     "if [ \"$TENGO\" = \"$V\" ] && [ \"$FIJADO\" = falco ]; then\n  log \"falco $V ya instalado y fijado\"\nelse\n",
     "if [ \"$TENGO\" = \"$V\" ] && [ \"$FIJADO\" = falco ]; then\n  INSTALAR=0; log \"falco $V ya instalado y fijado\"\nelse\n"
    ],
    [
     "else\n  log \"estado: instalado '${TENGO:-ninguno}', hold '${FIJADO:-no}'; se instala falco $V\"\n  repo_oficial falcosecurity https://falco.org/repo/falcosecurity-packages.asc \"$SRC/CLAVE\" \\\n    https://download.falco.org/packages/deb \"stable main\" || fallo \"repositorio de Falco\"\n  actualizar_indices || fallo \"apt-get update\"\n  # Sin diálogos: driver modern_ebpf y sin seguimiento automático de reglas (postinst del paquete 0.43.1).\n",
     "else\n  INSTALAR=1; log \"estado: instalado '${TENGO:-ninguno}', hold '${FIJADO:-no}'; se instala falco $V\"\nfi\nAO_DEB_TMP=\"\"\nif [ \"$ORIGEN\" = descarga ] || [ \"$INSTALAR\" = 1 ]; then\n  ao_deb_obtener \"$ORIGEN\" falco \"$V\" \"$SRC/SHA256\" \"$CACHE\" preparar_repo \\\n    || { [ -z \"$AO_DEB_TMP\" ] || rm -rf \"$AO_DEB_TMP\"; fallo \"sin .deb de falco $V comprobado con $SRC/SHA256 (origen $ORIGEN)\"; }\nfi\nif [ \"$INSTALAR\" = 1 ]; then\n  # Sin diálogos: driver modern_ebpf y sin seguimiento automático de reglas (postinst del paquete 0.43.1).\n"
    ],
    [
     "  FALCO_FRONTEND=noninteractive FALCO_DRIVER_CHOICE=modern_ebpf FALCOCTL_ENABLED=no \\\n    instalar_fijado falco \"$V\" || fallo \"instalación de falco $V\"\n  CAMBIOS=$((CAMBIOS + 1))\n",
     "  FALCO_FRONTEND=noninteractive FALCO_DRIVER_CHOICE=modern_ebpf FALCOCTL_ENABLED=no \\\n    ao_instalar_deb_fijado falco \"$V\" \"$AO_DEB\" \\\n    || { [ -z \"$AO_DEB_TMP\" ] || rm -rf \"$AO_DEB_TMP\"; fallo \"instalación de falco $V desde $AO_DEB\"; }\n  CAMBIOS=$((CAMBIOS + 1))\n"
    ],
    [
     "fi\n[ \"$(systemctl is-enabled falcoctl-artifact-follow.service 2>/dev/null)\" = masked ] \\\n",
     "fi\n[ -z \"$AO_DEB_TMP\" ] || rm -rf \"$AO_DEB_TMP\"\n[ \"$(systemctl is-enabled falcoctl-artifact-follow.service 2>/dev/null)\" = masked ] \\\n"
    ]
   ]
  },
  {
   "f": "scripts/vigilancia/lib_apt_oficial.sh",
   "sha_partida": "bf20c23e89aae4d7544277df9c682222a62111235890c1efa889e25583c6c575",
   "sha_llegada": "074b0e2855929a683d2edfb64f53b106522cf5de8bceac0b8253d90c56aeaacd",
   "anclas": [
    [
     "  apt-cache madison \"$1\" 2>/dev/null | awk -F'|' -v v=\"$2\" '{gsub(/[ \\t]/, \"\", $2)} $2 == v {f = 1} END {exit !f}'\n}\n",
     "  apt-cache madison \"$1\" 2>/dev/null | awk -F'|' -v v=\"$2\" '{gsub(/[ \\t]/, \"\", $2)} $2 == v {f = 1} END {exit !f}'\n}\n\n# [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY341): el .deb de un tercero se baja\n# UNA vez por corrida, en el defender, a la caché (dist/vendor/, por /vagrant), se comprueba con el sha256 del repo\n# (provisioning/<producto>/SHA256) y se instala desde el fichero. Con argus_lab_cache_descargas encendido (all.yml) las\n# demás VMs lo toman de la caché; apagado, cada una lo baja de su mantenedor. La caché solo transporta: la autoridad es\n# el hash del repo, comprobado en CADA VM antes de instalar. Versiones sin época y paquetes amd64 (el laboratorio).\n\n# ao_sha256_esperado FICHERO NOMBRE — escribe el sha256 de NOMBRE según FICHERO (líneas \"<64 hex>  <nombre>\"; # es\n# comentario). Devuelve 1 si no hay exactamente una línea para NOMBRE o si su hash no son 64 hexadecimales en minúscula.\nao_sha256_esperado() {\n  local f=$1 nombre=$2 h n\n  [ -r \"$f\" ] || { echo \"[APT-OFICIAL] FALLA: no leo $f\" >&2; return 1; }\n  h=$(grep -v '^[[:space:]]*#' \"$f\" | awk -v n=\"$nombre\" 'NF == 2 && $2 == n {print $1}')\n  n=$(printf '%s' \"$h\" | grep -c .)\n  [ \"$n\" = 1 ] || { echo \"[APT-OFICIAL] FALLA: $f tiene $n líneas para $nombre (se exige 1: \\\"<sha256>  $nombre\\\")\" >&2; return 1; }\n  [[ \"$h\" =~ ^[0-9a-f]{64}$ ]] || { echo \"[APT-OFICIAL] FALLA: $f: sha256 de $nombre mal formado ('$h'; 64 hexadecimales en minúscula)\" >&2; return 1; }\n  echo \"$h\"\n}\n\n# ao_deb_comprobado DEB ESPERADO — 0 si el sha256 de DEB es ESPERADO; 1 si no existe o es otro.\nao_deb_comprobado() {\n  local deb=$1 quiero=$2 tengo\n  [ -f \"$deb\" ] || { echo \"[APT-OFICIAL] FALLA: no existe $deb\"; return 1; }\n  tengo=$(sha256sum \"$deb\" | awk '{print $1}')\n  if [ \"$tengo\" = \"$quiero\" ]; then\n    echo \"[APT-OFICIAL] $(basename \"$deb\"): sha256 $tengo, el del repo\"; return 0\n  fi\n  echo \"[APT-OFICIAL] FALLA: $(basename \"$deb\"): sha256 ${tengo:-?}; el repo exige $quiero\"; return 1\n}\n\n# ao_descargar_fijado PAQUETE VERSION DIR — apt-get download de esa versión exacta a DIR (índices ya al día).\nao_descargar_fijado() {\n  local paquete=$1 version=$2 dir=$3\n  ao_version_visible \"$paquete\" \"$version\" \\\n    || { echo \"[APT-OFICIAL] FALLA: $paquete $version no está en los índices de apt (¿repositorio no disponible o versión retirada?)\"; return 1; }\n  (cd \"$dir\" && apt-get download \"$paquete=$version\") \\\n    || { echo \"[APT-OFICIAL] FALLA: apt-get download $paquete=$version en $dir\"; return 1; }\n}\n\n# ao_deb_obtener ORIGEN PAQUETE VERSION FICHERO_SHA256 CACHE PREPARAR — deja en AO_DEB la ruta absoluta de\n# <PAQUETE>_<VERSION>_amd64.deb ya comprobado con FICHERO_SHA256, o devuelve 1 con AO_DEB vacío. PREPARAR es una función\n# de quien llama que pone el repositorio oficial y actualiza los índices; solo se llama si hay que bajar el fichero.\n#   descarga  (el defender) CACHE es la caché: si ya tiene el .deb y su hash es el del repo, se usa sin bajar nada; si\n#             no, se baja ahí del mantenedor (el EMECAS vacía dist/vendor/ al empezar: una descarga por corrida). Un .deb\n#             con otro hash se borra; los del paquete de otra versión, también.\n#   cache     solo de CACHE, sin tocarla. Sin el .deb, o con otro hash, FALLA: no se baja (una sola VM descarga).\n#   directo   se baja a un directorio temporal, AO_DEB_TMP, que borra quien llama.\nao_deb_obtener() {\n  local origen=$1 paquete=$2 version=$3 fsha=$4 cache=$5 preparar=$6 nombre quiero\n  AO_DEB=\"\"; AO_DEB_TMP=\"\"\n  nombre=\"${paquete}_${version}_amd64.deb\"\n  quiero=$(ao_sha256_esperado \"$fsha\" \"$nombre\") || return 1\n  case \"$origen\" in\n    descarga)\n      mkdir -p \"$cache\" || { echo \"[APT-OFICIAL] FALLA: no puedo crear la caché $cache\"; return 1; }\n      find \"$cache\" -maxdepth 1 -name \"${paquete}_*.deb\" ! -name \"$nombre\" -print -delete\n      if [ -f \"$cache/$nombre\" ]; then\n        if ao_deb_comprobado \"$cache/$nombre\" \"$quiero\"; then\n          AO_DEB=$cache/$nombre; echo \"[APT-OFICIAL] $nombre: de la caché $cache (no se baja)\"; return 0\n        fi\n        rm -f \"$cache/$nombre\"; echo \"[APT-OFICIAL] $nombre de la caché con otro sha256: borrado; se baja del mantenedor\"\n      fi\n      \"$preparar\" || return 1\n      ao_descargar_fijado \"$paquete\" \"$version\" \"$cache\" || return 1\n      ao_deb_comprobado \"$cache/$nombre\" \"$quiero\" || { rm -f \"$cache/$nombre\"; return 1; }\n      AO_DEB=$cache/$nombre; echo \"[APT-OFICIAL] $nombre: bajado del mantenedor a la caché $cache\"\n      ;;\n    cache)\n      [ -f \"$cache/$nombre\" ] || {\n        echo \"[APT-OFICIAL] FALLA: caché de descargas encendida (argus_lab_cache_descargas) y sin $nombre en $cache: lo baja el defender (vagrant provision defender) o se apaga la caché en ansible/inventory/group_vars/all.yml\"\n        return 1; }\n      ao_deb_comprobado \"$cache/$nombre\" \"$quiero\" || return 1\n      AO_DEB=$cache/$nombre; echo \"[APT-OFICIAL] $nombre: de la caché $cache (no se baja)\"\n      ;;\n    directo)\n      AO_DEB_TMP=$(mktemp -d) || { echo \"[APT-OFICIAL] FALLA: mktemp\"; return 1; }\n      \"$preparar\" || return 1\n      ao_descargar_fijado \"$paquete\" \"$version\" \"$AO_DEB_TMP\" || return 1\n      ao_deb_comprobado \"$AO_DEB_TMP/$nombre\" \"$quiero\" || return 1\n      AO_DEB=$AO_DEB_TMP/$nombre; echo \"[APT-OFICIAL] $nombre: bajado del mantenedor (sin caché)\"\n      ;;\n    *) echo \"[APT-OFICIAL] FALLA: origen del .deb '$origen' (descarga, cache o directo)\"; return 1 ;;\n  esac\n}\n\n# ao_instalar_deb_fijado PAQUETE VERSION DEB — instala DEB (ruta absoluta, ya comprobado) y deja PAQUETE en hold.\n# Antes comprueba que DEB es PAQUETE VERSION (dpkg-deb -f); después, que está instalada esa versión. Las variables de\n# entorno del paquete las pone quien llama.\nao_instalar_deb_fijado() {\n  local paquete=$1 version=$2 deb=$3 p v got\n  case \"$deb\" in /*) ;; *) echo \"[APT-OFICIAL] FALLA: '$deb' no es una ruta absoluta\"; return 1 ;; esac\n  p=$(dpkg-deb -f \"$deb\" Package 2>/dev/null); v=$(dpkg-deb -f \"$deb\" Version 2>/dev/null)\n  if [ \"$p\" != \"$paquete\" ] || [ \"$v\" != \"$version\" ]; then\n    echo \"[APT-OFICIAL] FALLA: $deb es '$p' '$v'; se exige $paquete $version\"; return 1\n  fi\n  apt-mark unhold \"$paquete\" >/dev/null 2>&1 || true\n  DEBIAN_FRONTEND=noninteractive apt-get install -y --allow-downgrades \"$deb\" \\\n    || { echo \"[APT-OFICIAL] FALLA: apt-get install $deb\"; return 1; }\n  apt-mark hold \"$paquete\" >/dev/null\n  got=$(dpkg-query -W -f='${Version}' \"$paquete\" 2>/dev/null)\n  [ \"$got\" = \"$version\" ] || { echo \"[APT-OFICIAL] FALLA: instalado $paquete '$got', se exige '$version'\"; return 1; }\n  echo \"[APT-OFICIAL] $paquete $got instalado desde $deb y fijado (apt-mark hold)\"\n}\n"
    ]
   ]
  },
  {
   "f": "scripts/vigilancia/test_apt_oficial_reintento.sh",
   "sha_partida": "6fc9e785b3b63b46f77badbed38b87fc63d17200a152adcee2bf61f3507e7bff",
   "sha_llegada": "a045628c81e7306149c0949ea9206feda281dc71078660d346111e65a8e62aeb",
   "anclas": [
    [
     "  c=$(grep -c '^[[:space:]]*actualizar_indices || ' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile llama dos veces a actualizar_indices (dist/vendor de Falco y wazuh-manager)\" test \"$c\" = 2\n  c=$(grep -c -A2 'ao_version_visible \"\\$paquete\" \"\\$version\"' \"$raiz/scripts/vigilancia/lib_apt_oficial.sh\")\n",
     "  c=$(grep -c '^[[:space:]]*actualizar_indices || ' \"$raiz/Vagrantfile\")\n  # [CACHE-DESCARGAS-D341] el bloque de dist/vendor de Falco salió del Vagrantfile: lo hace falco_instalar.sh descarga\n  acepta \"el Vagrantfile llama una vez a actualizar_indices (wazuh-manager)\" test \"$c\" = 1\n  c=$(grep -c -A2 'ao_version_visible \"\\$paquete\" \"\\$version\"' \"$raiz/scripts/vigilancia/lib_apt_oficial.sh\")\n"
    ]
   ]
  }
 ],
 "nuevos": [
  {
   "f": "provisioning/falco/SHA256",
   "contenido": "# provisioning/falco/SHA256 — [CACHE-DESCARGAS-D341] DEBT-LAB-TERCEROS-CACHE-CORRIDA-001: sha256 del .deb de Falco de\n# provisioning/falco/VERSION. Es la autoridad: scripts/vigilancia/falco_instalar.sh no instala un .deb cuyo sha256 no\n# sea este, venga de la caché (dist/vendor/) o del repositorio de Falco. Formato: una línea por fichero,\n# \"<64 hexadecimales en minúscula>  <nombre del .deb>\"; las que empiezan por # son comentarios.\n# Origen: el campo SHA256 del índice Packages de download.falco.org (stable main amd64), firmado con la clave de\n# provisioning/falco/CLAVE; Falco no publica el hash por otro canal. Medido DAY341 (Filename stable/falco-0.43.1-x86_64.deb):\n# el índice, el .deb de dist/vendor/ y su CHECKSUMS de entonces dan el mismo valor.\n# Al subir VERSION: el SHA256 de la versión nueva, de apt-cache show falco=<V> en una VM con el repositorio de Falco.\n7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb  falco_0.43.1_amd64.deb\n",
   "sha_llegada": "290c9691e5e5b12b8020499a0b10615be9a02e4b5d019eed4583443282d357d6",
   "modo": 420
  },
  {
   "f": "scripts/vigilancia/test_apt_deb_fijado.sh",
   "contenido": "#!/usr/bin/env bash\n# scripts/vigilancia/test_apt_deb_fijado.sh — [CACHE-DESCARGAS-D341] tests de ao_sha256_esperado, ao_deb_comprobado,\n# ao_deb_obtener (descarga, cache, directo) y ao_instalar_deb_fijado (lib_apt_oficial.sh), y de quién los usa (Mac, sin\n# VMs ni red; bash 3.2). apt-get, apt-cache, apt-mark, dpkg-deb y dpkg-query son de juguete, en un PATH propio; el .deb\n# de juguete es texto (\"Package:\", \"Version:\" y una carga) y su sha256 es real. Cada caso de rechazo se vuelve a correr\n# contra funciones que lo aceptan todo, y tiene que fallar ahí.\nset -u\nLC_ALL=C; export LC_ALL\naqui=$(cd \"$(dirname \"$0\")\" && pwd)\nraiz=$aqui/../..\ntmp=$(mktemp -d); trap 'rm -rf \"$tmp\"' EXIT\nmkdir -p \"$tmp/bin\"\nexport AO_TEST_DIR=\"$tmp/estado\"\n\n# apt-get download PAQ=VER escribe <PAQ>_<VER>_amd64.deb en el directorio actual con el contenido de AO_TEST_CARGA;\n# apt-get install ... RUTA lo \"instala\": deja en el estado la versión que diga AO_TEST_INSTALA (o la del .deb).\ncat > \"$tmp/bin/apt-get\" <<'APTGET'\n#!/usr/bin/env bash\nd=$AO_TEST_DIR\necho \"$*\" >> \"$d/args\"\ncase \"$1\" in\n  download)\n    p=${2%%=*}; v=${2#*=}\n    echo x >> \"$d/descargas\"\n    printf 'Package: %s\\nVersion: %s\\n%s\\n' \"$p\" \"$v\" \"${AO_TEST_CARGA:-carga-buena}\" > \"${p}_${v}_amd64.deb\"\n    exit 0 ;;\n  install)\n    eval \"deb=\\${$#}\"\n    [ \"${AO_TEST_INSTALL_RC:-0}\" = 0 ] || exit 100\n    echo \"${AO_TEST_INSTALA:-$(sed -n 's/^Version: //p' \"$deb\")}\" > \"$d/instalado\"\n    exit 0 ;;\nesac\nexit 0\nAPTGET\ncat > \"$tmp/bin/apt-cache\" <<'APTCACHE'\n#!/usr/bin/env bash\n[ \"$1\" = madison ] && [ \"$2\" = falco ] || exit 0\nprintf '     falco |     0.45.2 | https://download.falco.org/packages/deb stable/main amd64 Packages\\n'\nprintf '     falco |     0.43.1 | https://download.falco.org/packages/deb stable/main amd64 Packages\\n'\nAPTCACHE\ncat > \"$tmp/bin/apt-mark\" <<'APTMARK'\n#!/usr/bin/env bash\necho \"$*\" >> \"$AO_TEST_DIR/marcas\"\nAPTMARK\ncat > \"$tmp/bin/dpkg-deb\" <<'DPKGDEB'\n#!/usr/bin/env bash\n[ \"$1\" = -f ] || exit 2\nsed -n \"s/^$3: //p\" \"$2\"\nDPKGDEB\ncat > \"$tmp/bin/dpkg-query\" <<'DPKGQUERY'\n#!/usr/bin/env bash\ncat \"$AO_TEST_DIR/instalado\" 2>/dev/null\nDPKGQUERY\nif ! command -v sha256sum > /dev/null; then\n  printf '#!/usr/bin/env bash\\nexec shasum -a 256 \"$@\"\\n' > \"$tmp/bin/sha256sum\"\nfi\nchmod +x \"$tmp/bin/\"*\nPATH=\"$tmp/bin:$PATH\"; export PATH\n. \"$aqui/lib_apt_oficial.sh\"\n\n# El sha256 del .deb de juguete \"bueno\", calculado aquí; y un SHA256 de prueba con él.\nmkdir -p \"$tmp/x\"; (cd \"$tmp/x\" && apt-get download falco=0.43.1 > /dev/null 2>&1)\nBUENO=$(sha256sum \"$tmp/x/falco_0.43.1_amd64.deb\" | awk '{print $1}')\nrm -rf \"$tmp/x\"\nFSHA=\"$tmp/SHA256\"\nprintf '# comentario\\n%s  falco_0.43.1_amd64.deb\\n%s  zeek_9.0.1-0_amd64.deb\\n' \"$BUENO\" \"$BUENO\" > \"$FSHA\"\n\ncasos=0; fallos=0; rechazos=0; rechazos_vistos=0\nacepta() { local n=$1; shift; casos=$((casos + 1)); if \"$@\" >/dev/null 2>&1; then echo \"✅ $n\"; else echo \"❌ $n\"; fallos=$((fallos + 1)); fi; }\nrechaza() { local n=$1; shift; casos=$((casos + 1)); rechazos=$((rechazos + 1)); if \"$@\" >/dev/null 2>&1; then echo \"❌ $n\"; fallos=$((fallos + 1)); rechazos_vistos=$((rechazos_vistos + 1)); else echo \"✅ $n\"; fi; }\n\nlimpio() { rm -rf \"$AO_TEST_DIR\" \"$tmp/cache\"; mkdir -p \"$AO_TEST_DIR\" \"$tmp/cache\"; AO_DEB=\"\"; AO_DEB_TMP=\"\"; }\ncuenta() { if [ -f \"$AO_TEST_DIR/$1\" ]; then grep -c . \"$AO_TEST_DIR/$1\"; else echo 0; fi; }\npreparar_ok() { echo x >> \"$AO_TEST_DIR/preparar\"; }\npreparar_falla() { echo x >> \"$AO_TEST_DIR/preparar\"; return 1; }\nen_cache() { printf 'Package: falco\\nVersion: 0.43.1\\n%s\\n' \"$1\" > \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\nobtener() { ao_deb_obtener \"$1\" falco \"${2:-0.43.1}\" \"$FSHA\" \"$tmp/cache\" \"${3:-preparar_ok}\" > \"$tmp/salida\" 2>&1; }\nsha_de() { printf '%b' \"$1\" > \"$tmp/sha_caso\"; ao_sha256_esperado \"$tmp/sha_caso\" falco_0.43.1_amd64.deb; }\n\n# Los casos que acaban bien comprueban también lo que pasó (descargas, repositorio, dónde queda el .deb).\nsha_del_repo() {\n  local v; v=$(tr -d '[:space:]' < \"$raiz/provisioning/falco/VERSION\")\n  [ \"$(ao_sha256_esperado \"$raiz/provisioning/falco/SHA256\" \"falco_${v}_amd64.deb\")\" = \\\n    7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb ]\n}\ndescarga_vacia() { limpio; obtener descarga && [ \"$(cuenta descargas)\" = 1 ] && [ \"$(cuenta preparar)\" = 1 ] \\\n  && [ \"$AO_DEB\" = \"$tmp/cache/falco_0.43.1_amd64.deb\" ] && [ \"$(sha256sum \"$AO_DEB\" | awk '{print $1}')\" = \"$BUENO\" ]; }\ndescarga_ya_esta() { limpio; en_cache carga-buena; obtener descarga && [ \"$(cuenta descargas)\" = 0 ] \\\n  && [ \"$(cuenta preparar)\" = 0 ] && [ \"$AO_DEB\" = \"$tmp/cache/falco_0.43.1_amd64.deb\" ]; }\ndescarga_mala_en_cache() { limpio; en_cache carga-mala; obtener descarga && [ \"$(cuenta descargas)\" = 1 ] \\\n  && [ \"$(sha256sum \"$AO_DEB\" | awk '{print $1}')\" = \"$BUENO\" ]; }\ndescarga_otra_version() { limpio; echo v > \"$tmp/cache/falco_0.42.0_amd64.deb\"; echo z > \"$tmp/cache/zeek_9.0.1-0_amd64.deb\"\n  obtener descarga && [ ! -e \"$tmp/cache/falco_0.42.0_amd64.deb\" ] && [ -e \"$tmp/cache/zeek_9.0.1-0_amd64.deb\" ]; }\ncache_buena() { limpio; en_cache carga-buena; obtener cache && [ \"$(cuenta descargas)\" = 0 ] && [ \"$(cuenta preparar)\" = 0 ] \\\n  && [ \"$AO_DEB\" = \"$tmp/cache/falco_0.43.1_amd64.deb\" ]; }\ndirecto_bien() { limpio; obtener directo && [ \"$(cuenta descargas)\" = 1 ] && [ -n \"$AO_DEB_TMP\" ] \\\n  && [ \"$AO_DEB\" = \"$AO_DEB_TMP/falco_0.43.1_amd64.deb\" ] && [ -z \"$(ls -A \"$tmp/cache\")\" ]; }\ncache_vacia_ni_baja() { limpio; obtener cache; [ \"$(cuenta descargas)\" = 0 ] && [ \"$(cuenta preparar)\" = 0 ] \\\n  && grep -q 'lo baja el defender' \"$tmp/salida\"; }\ndescarga_mala_la_borra() { limpio; AO_TEST_CARGA=carga-mala obtener descarga; [ ! -e \"$tmp/cache/falco_0.43.1_amd64.deb\" ] \\\n  && grep -q 'el repo exige' \"$tmp/salida\"; }\ninstalar_bien() { limpio; en_cache carga-buena\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\" > \"$tmp/salida\" 2>&1 \\\n    && grep -q -- \"install -y --allow-downgrades $tmp/cache/falco_0.43.1_amd64.deb\" \"$AO_TEST_DIR/args\" \\\n    && ! grep -q 'falco=' \"$AO_TEST_DIR/args\" && grep -qx 'hold falco' \"$AO_TEST_DIR/marcas\"; }\n\n# Rechazos: solo el código de salida (lo que pasó se comprueba arriba).\nr_cache_vacia() { limpio; obtener cache; }\nr_cache_mala() { limpio; en_cache carga-mala; obtener cache; }\nr_descarga_mala() { limpio; AO_TEST_CARGA=carga-mala obtener descarga; }\nr_directo_malo() { limpio; AO_TEST_CARGA=carga-mala obtener directo; }\nr_preparar_falla() { limpio; obtener descarga 0.43.1 preparar_falla; }\nr_no_visible() { limpio; printf '%s  falco_0.44.0_amd64.deb\\n' \"$BUENO\" >> \"$FSHA\"; obtener descarga 0.44.0; }\nr_origen() { limpio; obtener bajar; }\nr_instalar_otra_version() { limpio; printf 'Package: falco\\nVersion: 0.42.0\\ncarga-buena\\n' > \"$tmp/cache/f.deb\"\n  ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/f.deb\"; }\nr_instalar_relativa() { limpio; en_cache carga-buena; (cd \"$tmp\" && ao_instalar_deb_fijado falco 0.43.1 cache/falco_0.43.1_amd64.deb); }\nr_instalar_queda_otra() { limpio; en_cache carga-buena; AO_TEST_INSTALA=0.45.2 ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\nr_instalar_apt_falla() { limpio; en_cache carga-buena; AO_TEST_INSTALL_RC=100 ao_instalar_deb_fijado falco 0.43.1 \"$tmp/cache/falco_0.43.1_amd64.deb\"; }\n\nH=7b89e29493d95da681247a66e7d4e428a26a155e81bd4bf21bfe35323ea6e3cb\nlos_casos() {\n  acepta \"provisioning/falco/SHA256: falco de VERSION, 7b89e294…\" sha_del_repo\n  acepta \"SHA256 con comentarios y otros ficheros\" sha_de \"# x\\n$H  falco_0.43.1_amd64.deb\\n$H  otro.deb\\n\"\n  rechaza \"SHA256 sin línea para el .deb\" sha_de \"$H  falco_0.43.0_amd64.deb\\n\"\n  rechaza \"SHA256 con dos líneas para el .deb\" sha_de \"$H  falco_0.43.1_amd64.deb\\n$H  falco_0.43.1_amd64.deb\\n\"\n  rechaza \"SHA256 en mayúsculas\" sha_de \"$(echo \"$H\" | tr a-f A-F)  falco_0.43.1_amd64.deb\\n\"\n  rechaza \"SHA256 de 63 hexadecimales\" sha_de \"${H%?}  falco_0.43.1_amd64.deb\\n\"\n  rechaza \"SHA256 ausente\" ao_sha256_esperado \"$tmp/no-existe\" falco_0.43.1_amd64.deb\n  acepta \"descarga, caché vacía: baja una vez, a la caché, con el hash del repo\" descarga_vacia\n  acepta \"descarga, ya en la caché con su hash: no baja ni pone el repositorio\" descarga_ya_esta\n  acepta \"descarga, en la caché con otro hash: lo borra y lo baja\" descarga_mala_en_cache\n  acepta \"descarga borra el .deb de otra versión y deja los de otros paquetes\" descarga_otra_version\n  acepta \"cache con el .deb bueno: no baja ni pone el repositorio\" cache_buena\n  acepta \"directo: baja a un temporal y no toca la caché\" directo_bien\n  rechaza \"cache, caché vacía: falla\" r_cache_vacia\n  acepta \"cache, caché vacía: ni baja ni pone el repositorio, y dice quién lo baja\" cache_vacia_ni_baja\n  rechaza \"cache con otro hash: falla\" r_cache_mala\n  rechaza \"descarga, el mantenedor da otros bytes: falla\" r_descarga_mala\n  acepta \"descarga con otros bytes: los borra de la caché y lo dice\" descarga_mala_la_borra\n  rechaza \"directo, otros bytes: falla\" r_directo_malo\n  rechaza \"descarga sin repositorio (PREPARAR falla): falla\" r_preparar_falla\n  rechaza \"versión que no está en los índices: falla\" r_no_visible\n  rechaza \"origen desconocido: falla\" r_origen\n  acepta \"instalar: desde la ruta del .deb (no paquete=versión) y con hold\" instalar_bien\n  rechaza \"instalar un .deb de otra versión: falla\" r_instalar_otra_version\n  rechaza \"instalar con ruta relativa: falla\" r_instalar_relativa\n  rechaza \"instalar y queda otra versión: falla\" r_instalar_queda_otra\n  rechaza \"instalar con apt-get install fallando: falla\" r_instalar_apt_falla\n}\n\n# Quién lo usa: falco_instalar.sh instala desde el .deb comprobado, el Vagrantfile le da su origen y nadie usa ya\n# dist/vendor/CHECKSUMS.\nestaticos() {\n  local c v\n  c=$(grep -c '^[[:space:]]*ao_deb_obtener \"\\$ORIGEN\" falco \"\\$V\" \"\\$SRC/SHA256\"' \"$raiz/scripts/vigilancia/falco_instalar.sh\")\n  acepta \"falco_instalar.sh consigue el .deb con ao_deb_obtener y provisioning/falco/SHA256\" test \"$c\" = 1\n  c=$(grep -c 'ao_instalar_deb_fijado falco' \"$raiz/scripts/vigilancia/falco_instalar.sh\")\n  acepta \"falco_instalar.sh instala con ao_instalar_deb_fijado\" test \"$c\" = 1\n  c=$(grep -c 'instalar_fijado falco' \"$raiz/scripts/vigilancia/falco_instalar.sh\")\n  acepta \"falco_instalar.sh ya no instala con instalar_fijado (del repositorio)\" test \"$c\" = 0\n  c=$(grep -c 'name: \"falco\", run: \"always\", args: \\[\"descarga\", ARGUS_LAB_CACHE_NOTA\\]' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: el defender descarga\" test \"$c\" = 1\n  c=$(grep -c 'args: \\[(ARGUS_LAB_CACHE_DESCARGAS ? \"cache\" : \"directo\"), ARGUS_LAB_CACHE_NOTA\\]' \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile: los nodos, cache o directo según argus_lab_cache_descargas\" test \"$c\" = 1\n  c=$(grep -c \"falco_instalar.sh \\\"\\\\\\$@\\\"'\" \"$raiz/Vagrantfile\")\n  acepta \"el Vagrantfile pasa los argumentos a falco_instalar.sh en los dos aprovisionadores\" test \"$c\" = 2\n  for f in Vagrantfile Makefile .gitignore; do\n    c=$(grep -c 'CHECKSUMS' \"$raiz/$f\")\n    acepta \"$f sin dist/vendor/CHECKSUMS\" test \"$c\" = 0\n  done\n  c=$(grep -c \"provisioning/falco/SHA256 | awk\" \"$raiz/Makefile\")\n  acepta \"vendor-download compara con provisioning/falco/SHA256\" test \"$c\" = 1\n  c=$(grep -A3 'EMECAS_PASO) vagrant-destroy --' \"$raiz/Makefile\" | grep -c 'EMECAS_PASO) cache-descargas-vaciar --')\n  acepta \"el EMECAS vacía la caché justo tras vagrant-destroy\" test \"$c\" = 1\n  v=$(tr -d '[:space:]' < \"$raiz/provisioning/falco/VERSION\")\n  c=$(grep -c \"  falco_${v}_amd64.deb\\$\" \"$raiz/provisioning/falco/SHA256\")\n  acepta \"provisioning/falco/SHA256 tiene la línea de la versión de VERSION\" test \"$c\" = 1\n}\n\nlos_casos\nestaticos\necho \"$((casos - fallos))/$casos casos\"\ntotal=$fallos\nesperados=$rechazos\n\n# Contra funciones que lo aceptan todo: los rechazos tienen que dejar de serlo.\nao_sha256_esperado() { echo \"$H\"; }\nao_deb_comprobado() { return 0; }\nao_deb_obtener() { AO_DEB=$5/x.deb; return 0; }\nao_instalar_deb_fijado() { return 0; }\ncasos=0; fallos=0; rechazos=0; rechazos_vistos=0\nlos_casos > /dev/null\nif [ \"$rechazos_vistos\" = \"$esperados\" ]; then\n  echo \"✅ contra funciones que lo aceptan todo fallan los $esperados casos de rechazo\"\nelse\n  echo \"❌ contra funciones que lo aceptan todo fallan $rechazos_vistos de los $esperados casos de rechazo\"; total=$((total + 1))\nfi\n[ \"$total\" = 0 ] && echo \"✅ test-apt-deb-fijado\" || { echo \"❌ test-apt-deb-fijado: $total fallos\"; exit 1; }\n",
   "sha_llegada": "e3f45cb64d4dfac08b9828d0d62cc08cc6fcfa80ba7fd61f46ec5f87c1faa582",
   "modo": 420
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
        tmp = f + ".d341-nuevo"
        with open(tmp, "wb") as h:
            h.write(nb)
        os.chmod(tmp, modo)
        os.replace(tmp, f)
        que = f"{anclas} anclas" if anclas is not None else "nuevo"
        print(f"✅ {f}: {que}, modo {oct(modo)}, sha256 {sha(nb)}")
    print(f"✅ {len(escribir)} ficheros. Falta: git rm dist/vendor/CHECKSUMS")


if __name__ == "__main__":
    main()
