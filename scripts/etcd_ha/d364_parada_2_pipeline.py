#!/usr/bin/env python3
# d364_parada_2_pipeline.py - pipeline-stop para con SIGTERM y espera (scripts/parar_componente.sh) [PARADA-ORDENADA-D364]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "Makefile",
"partida": "a8c9641b57456973456b6bc989d94114de5e4717ef985cf3b0dc3940fe0baf2b",
"llegada": "5b7298a2432eb2d02b7ac4430a046bc78358d83520c5cee17276d4d698a1de47",
"anclas": [
[
"\t@$(MAKE) pipeline-status\n\npipeline-stop:\n\t@echo \"\ud83d\uded1 Stopping all pipeline components...\"\n\t@$(MAKE) --no-print-directory sniffer-stop  # [SNIFFER-STOP-D299] parada ordenada antes del resto\n\t@vagrant ssh -c \"for s in sniffer ml-detector firewall; do tmux kill-session -t $$s 2>/dev/null || true; done\"\n\t@echo \"\u2705 Pipeline stopped\"\n\n",
"\t@$(MAKE) pipeline-status\n\nPIPELINE_STOP_GRACE_S ?= 15\n.PHONY: test-parar-componente\ntest-parar-componente:\n\t@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \\\n\t  vagrant ssh defender -c \"bash /vagrant/scripts/test_parar_componente.sh\" < /dev/null\n\npipeline-stop:\n\t@echo \"\ud83d\uded1 Stopping all pipeline components...\"\n\t@$(MAKE) --no-print-directory sniffer-stop  # [SNIFFER-STOP-D299] parada ordenada antes del resto\n\t@# [PARADA-ORDENADA-D364] en el orden del flujo, y el firewall 1 s despu\u00e9s: que reciba lo \u00faltimo del ml-detector\n\t@vagrant ssh defender -c \"bash /vagrant/scripts/parar_componente.sh ml-detector $(PIPELINE_STOP_GRACE_S); sleep 1; bash /vagrant/scripts/parar_componente.sh firewall-acl-agent $(PIPELINE_STOP_GRACE_S)\"\n\t@vagrant ssh defender -c \"for s in sniffer ml-detector firewall; do tmux kill-session -t \\$$s 2>/dev/null || true; done\"\n\t@echo \"\u2705 Pipeline stopped\"\n\n"
],
[
"\t@$(EMECAS_PASO) test-vigilancia-disco -- $(MAKE) test-vigilancia-disco\n\t@$(EMECAS_PASO) test-veredicto-reinicio -- $(MAKE) test-veredicto-reinicio\n\t@$(EMECAS_PASO) test-vault-acto1 -- $(MAKE) test-vault-acto1\n\t@$(EMECAS_PASO) test-vault-acto3 -- $(MAKE) test-vault-acto3\n",
"\t@$(EMECAS_PASO) test-vigilancia-disco -- $(MAKE) test-vigilancia-disco\n\t@$(EMECAS_PASO) test-veredicto-reinicio -- $(MAKE) test-veredicto-reinicio\n\t@$(EMECAS_PASO) test-parar-componente -- $(MAKE) test-parar-componente\n\t@$(EMECAS_PASO) test-vault-acto1 -- $(MAKE) test-vault-acto1\n\t@$(EMECAS_PASO) test-vault-acto3 -- $(MAKE) test-vault-acto3\n"
]
]
},
{
"ruta": "scripts/parar_componente.sh",
"partida": null,
"llegada": "b1b026467443bf31cc48b9f9a2137fa913f8eeef87fbdb415c0f26cb82802857",
"contenido": "#!/usr/bin/env bash\n# scripts/parar_componente.sh \u2014 [PARADA-ORDENADA-D364] DEBT-PIPELINE-STOP-GRACEFUL-001 (decisi\u00f3n de Alonso DAY299): para\n# un componente del pipeline con SIGTERM y espera a que acabe, para que escriba su \u00faltimo resumen y se d\u00e9 de baja. Antes,\n# pipeline-stop cerraba su sesi\u00f3n de tmux y mor\u00eda sin hacerlo (DAY364: 6 DROP del firewall recibidos y sin contar).\n# SIGKILL solo si no acaba en GRACIA_S, y lo dice. Lo llama pipeline-stop en el defender.\n# Uso: parar_componente.sh NOMBRE GRACIA_S    rc 0 = parado (o no estaba); 1 = sigue vivo tras SIGKILL; 2 = mal llamado\nset -u\n[ $# = 2 ] && [[ \"$1\" =~ ^[a-z][a-z0-9-]*$ ]] && [[ \"$2\" =~ ^[1-9][0-9]*$ ]] || { echo \"uso: $0 NOMBRE GRACIA_S\"; exit 2; }\n# el binario como primera palabra de la l\u00ednea de \u00f3rdenes (como en_marcha, en el Makefile): ni el sudo ni el tmux que lo\n# lanzan, y sin el corte a 15 caracteres de pgrep -x\nP=\"^[^ ]*$1( |\\$)\"\nvivo() { pgrep -f -- \"$P\" > /dev/null; }\nsenal() { if [ \"$(id -u)\" = 0 ]; then pkill \"-$1\" -f -- \"$P\"; else sudo -n pkill \"-$1\" -f -- \"$P\"; fi; }\nespera() { local n=$(($1 * 10)); while [ \"$n\" -gt 0 ] && vivo; do sleep 0.1; n=$((n - 1)); done; ! vivo; }\n\nvivo || { echo \"\u2796 $1 no estaba en marcha\"; exit 0; }\nsenal TERM\nif espera \"$2\"; then echo \"\u2705 $1 parado de forma ordenada\"; exit 0; fi\necho \"\u26a0\ufe0f  $1 no par\u00f3 en $2 s: SIGKILL. Se pierde lo que llevara contado desde su \u00faltimo resumen\"\nsenal KILL\nespera 5 || { echo \"\u274c $1 sigue vivo tras SIGKILL\"; exit 1; }\n"
},
{
"ruta": "scripts/test_parar_componente.sh",
"partida": null,
"llegada": "bfe98361fd47cb4ead97ed548d300347902c2432f579826030e6c1b8e34edce3",
"contenido": "#!/usr/bin/env bash\n# scripts/test_parar_componente.sh \u2014 [PARADA-ORDENADA-D364] parar_componente.sh con procesos de mentira (defender: make\n# test-parar-componente). No toca el pipeline: los nombres llevan el PID de este test.\nset -u\nS=$(cd \"$(dirname \"$0\")\" && pwd)/parar_componente.sh\nT=$(mktemp -d) || exit 1\nN=\"prueba-componente-$$\"  # m\u00e1s de 15 caracteres, como firewall-acl-agent\ntrap 'pkill -KILL -f \"^$T/\" 2> /dev/null; rm -rf \"${T:?}\"' EXIT\nfallos=0; casos=0\nver() { casos=$((casos + 1)); if [ \"$1\" = 0 ]; then echo \"PASA  $2\"; else echo \"FALLA $2\"; fallos=$((fallos + 1)); fi; }\nno() { ! \"$@\"; }\nvive() { pgrep -f \"^$T/$1( |\\$)\" > /dev/null; }\nlanza() { (exec -a \"$T/$1\" sleep 300) > /dev/null 2>&1 & for _ in $(seq 50); do vive \"$1\" && return 0; sleep 0.1; done; return 1; }\n\nbash \"$S\" \"$N\" 5 > \"$T/log\"; ver $? \"no estaba en marcha: rc 0\"\ngrep -q \"\u2796 $N no estaba\" \"$T/log\"; ver $? \"y lo dice\"\nlanza \"$N\"; lanza \"$N-otro\"\nbash \"$S\" \"$N\" 5 > \"$T/log\"; ver $? \"atiende SIGTERM: rc 0\"\ngrep -q \"\u2705 $N parado de forma ordenada\" \"$T/log\" && no vive \"$N\"; ver $? \"parado, sin SIGKILL\"\nvive \"$N-otro\"; ver $? \"otro proceso con el nombre m\u00e1s largo no se toca\"\n(trap '' TERM; exec -a \"$T/$N\" sleep 300) > /dev/null 2>&1 &\nfor _ in $(seq 50); do vive \"$N\" && break; sleep 0.1; done\nbash \"$S\" \"$N\" 1 > \"$T/log\" 2>&1; ver $? \"no atiende SIGTERM: acaba con SIGKILL, rc 0\"\ngrep -q \"\u26a0\ufe0f  $N no par\u00f3 en 1 s: SIGKILL\" \"$T/log\" && no vive \"$N\"; ver $? \"y avisa de lo que se pierde\"\nno bash \"$S\" 'x; id' 5 > /dev/null; ver $? \"rechaza un nombre con otra orden dentro\"\nno bash \"$S\" \"$N\" 0 > /dev/null; ver $? \"rechaza un plazo de 0\"\nif [ \"$fallos\" = 0 ]; then echo \"[PARAR-COMPONENTE] RESULTADO PASA ($casos casos)\"; exit 0; fi\necho \"[PARAR-COMPONENTE] RESULTADO FALLA ($fallos de $casos)\"; exit 1\n"
}
]
""")
REQUIERE = {
    "firewall-acl-agent/CMakeLists.txt": "7cd0d965021e00159f082c1585073d71889fc742539c61d4a1a2a4bbdb05d243",
    "firewall-acl-agent/include/firewall/zmq_subscriber.hpp": "891a4995ea1672f6269be3f3fd0a62e24365ed6c2c0d1c99b9be8297c9ad54e0",
    "firewall-acl-agent/src/api/zmq_subscriber.cpp": "ba87c84093f96ea7c674ceef730f457facd6df35e4c0521497b7c20c79dcd4ce",
    "firewall-acl-agent/src/main.cpp": "590e02a2411cc303c184fb4cda13820c26814828d58668256017c3590a4cf14e",
    "firewall-acl-agent/tests/unit/test_parada_resumen.cpp": "1b56d78b5ee782a20cd7375e195b2d4f0a1e2410241369e2bb9eac09a4dd8c9b",
    "ml-detector/src/main.cpp": "56d28603baed37c93bd9d0b11e728394b2e01f73731e9d5e6c49d0a45fe51f43",
    "ml-detector/src/zmq_handler.cpp": "2a41071afdd12141475a06a8a03323976498568b21b6e301ffd2fc8028c66b29"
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
