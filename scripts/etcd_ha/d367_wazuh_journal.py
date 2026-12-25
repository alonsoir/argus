#!/usr/bin/env python3
# d367_wazuh_journal.py - el agente de Wazuh no pierde lineas del journal al rotar, y C9 lo exige [WAZUH-JOURNAL-D367]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "provisioning/wazuh/argus/shared/argus-control/agent.conf",
"partida": "78c3198c566136ac3eccc70f1a5f365297906d5ed5d046763926b2627fe7810e",
"llegada": "f0340270d6d1c9d10ba1cf9e9c3aac7cfefc64a8b183b81b982a2f1527ab91cc",
"anclas": [
[
"  Bloques journald: se combinan en OR y una l\u00ednea que encaja en dos se env\u00eda una vez (documentaci\u00f3n de Wazuh).\n-->\n<agent_config>\n  <!-- FIM: lo que da identidad y confianza al plano de control. Tiempo real en la configuraci\u00f3n y la PKI; los\n       binarios, en el escaneo peri\u00f3dico (cambian solo con un despliegue, que tambi\u00e9n sale como alerta) -->\n  <syscheck>\n",
"  Bloques journald: se combinan en OR y una l\u00ednea que encaja en dos se env\u00eda una vez (documentaci\u00f3n de Wazuh).\n-->\n<agent_config>\n  <!-- [WAZUH-JOURNAL-D367] only-future-events=no en todos los bloques journald (Wazuh los une y vale el del \u00faltimo). Con el\n       defecto (yes), cada vez que el journal gana o pierde un fichero (rotaci\u00f3n, primer mensaje de un usuario) el agente salta\n       al final y pierde lo que no hab\u00eda le\u00eddo (4.14.10, read_journald.c, seek_and_refresh_timestamp). Con no, sigue desde\n       lo \u00faltimo le\u00eddo, tambi\u00e9n tras reiniciarse. Lo exige C9 de lab-e2e-vigilancia. -->\n  <!-- FIM: lo que da identidad y confianza al plano de control. Tiempo real en la configuraci\u00f3n y la PKI; los\n       binarios, en el escaneo peri\u00f3dico (cambian solo con un despliegue, que tambi\u00e9n sale como alerta) -->\n  <syscheck>\n"
],
[
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"SYSLOG_IDENTIFIER\">^vault$</filter>\n    <filter field=\"MESSAGE\">\\[ERROR\\]</filter>\n  </localfile>\n",
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <only-future-events>no</only-future-events>\n    <filter field=\"SYSLOG_IDENTIFIER\">^vault$</filter>\n    <filter field=\"MESSAGE\">\\[ERROR\\]</filter>\n  </localfile>\n"
],
[
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-disco$</filter>\n  </localfile>\n\n",
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <only-future-events>no</only-future-events>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-disco$</filter>\n  </localfile>\n\n"
],
[
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-aplicar-config$</filter>\n  </localfile>\n\n",
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <only-future-events>no</only-future-events>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-aplicar-config$</filter>\n  </localfile>\n\n"
]
]
},
{
"ruta": "provisioning/wazuh/argus/shared/argus-defender/agent.conf",
"partida": "128aedcc5299fa4e7e85b195ec779d6b86c98bb94e3f8c40b4ae6e1797c4b845",
"llegada": "988ce6269fba68a84215984fb234512756de3c394d60e47db5e4a78883d9b1e2",
"anclas": [
[
"  /vagrant es vboxsf: sin inotify, as\u00ed que lo que vive ah\u00ed va en el escaneo peri\u00f3dico, no en tiempo real.\n-->\n<agent_config>\n  <syscheck>\n    <directories realtime=\"yes\" check_all=\"yes\">/etc/ml-defender</directories>\n    <directories realtime=\"yes\" check_all=\"yes\">/etc/argus-pki</directories>\n",
"  /vagrant es vboxsf: sin inotify, as\u00ed que lo que vive ah\u00ed va en el escaneo peri\u00f3dico, no en tiempo real.\n-->\n<agent_config>\n  <!-- [WAZUH-JOURNAL-D367] only-future-events=no en todos los bloques journald (Wazuh los une y vale el del \u00faltimo). Con el\n       defecto (yes), cada vez que el journal gana o pierde un fichero (rotaci\u00f3n, primer mensaje de un usuario) el agente salta\n       al final y pierde lo que no hab\u00eda le\u00eddo (4.14.10, read_journald.c, seek_and_refresh_timestamp). Con no, sigue desde\n       lo \u00faltimo le\u00eddo, tambi\u00e9n tras reiniciarse. Lo exige C9 de lab-e2e-vigilancia. -->\n  <syscheck>\n    <directories realtime=\"yes\" check_all=\"yes\">/etc/ml-defender</directories>\n    <directories realtime=\"yes\" check_all=\"yes\">/etc/argus-pki</directories>\n"
],
[
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"MESSAGE\">^ARGUS-SPOOF-(IF|MAC) </filter>\n  </localfile>\n\n",
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <only-future-events>no</only-future-events>\n    <filter field=\"MESSAGE\">^ARGUS-SPOOF-(IF|MAC) </filter>\n  </localfile>\n\n"
],
[
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-aplicar-config$</filter>\n  </localfile>\n\n",
"  <localfile>\n    <location>journald</location>\n    <log_format>journald</log_format>\n    <only-future-events>no</only-future-events>\n    <filter field=\"SYSLOG_IDENTIFIER\">^argus-aplicar-config$</filter>\n  </localfile>\n\n"
]
]
},
{
"ruta": "scripts/vigilancia/lab_e2e_vigilancia.sh",
"partida": "ae1114ea481d4656a1f52986bf593910a72e7c332ae276838fd6dc86f603a4ef",
"llegada": "ef9db28c80e55ad06bcc3270ee6bf992113187466d93bb4e6ae469835db7f9e8",
"anclas": [
[
"#      VIG_C8_MAX_TRAZAS y todas llegan al manager (alertas 100553 = trazas).\n#   C7 d322_reinicio_vault.sh PASA (R1-R6).\n#   C4 vig\u00eda: una divergencia (E1 de d320_vigia_e2e.sh) da la 100511 y luego la 100512 del agente defender.\n# [AVISO-ADMIN-D367] C3 y C5 exigen adem\u00e1s que argus-aviso recoja la alerta (nivel 12), en < 30 s.\n# Trap: deshace todo lo de la VM etcd (lab_e2e_vigilancia_etcd.sh restaurar); C4 y C7 llevan su propio trap. El\n# pipeline queda PARADO, como los dem\u00e1s E2E con la mitigaci\u00f3n real (lab-e2e lo vuelve a arrancar al final).\n",
"#      VIG_C8_MAX_TRAZAS y todas llegan al manager (alertas 100553 = trazas).\n#   C7 d322_reinicio_vault.sh PASA (R1-R6).\n#   C4 vig\u00eda: una divergencia (E1 de d320_vigia_e2e.sh) da la 100511 y luego la 100512 del agente defender.\n#   C9 [WAZUH-JOURNAL-D367] un despliegue rechazado justo despu\u00e9s de rotar el journal da la 100562, en el defender y en\n#      control-1, en < 30 s (con only-future-events=yes, el agente de Wazuh se saltaba esa l\u00ednea).\n# [AVISO-ADMIN-D367] C3 y C5 exigen adem\u00e1s que argus-aviso recoja la alerta (nivel 12), en < 30 s.\n# Trap: deshace todo lo de la VM etcd (lab_e2e_vigilancia_etcd.sh restaurar); C4 y C7 llevan su propio trap. El\n# pipeline queda PARADO, como los dem\u00e1s E2E con la mitigaci\u00f3n real (lab-e2e lo vuelve a arrancar al final).\n"
],
[
"log \"C6 intento fallido de leer una clave (Falco WARNING)\"\nmarca; etcd clave-intento; alerta control-1 \"$ESPERA\" 100552 argus_lab_clave_intento_fallido\n\nlog \"C8 trazas de un etcd-vm-check con etcd parado (m\u00e1ximo $C8_MAX, y todas en el manager)\"\nmarca; D8=$DESDE; I8=$INODO\nV control-1 \"bash $HE falco-lineas\" > \"$T\"; pinta; L8=$(valor LINEAS)\n",
"log \"C6 intento fallido de leer una clave (Falco WARNING)\"\nmarca; etcd clave-intento; alerta control-1 \"$ESPERA\" 100552 argus_lab_clave_intento_fallido\n\nlog \"C9 despliegue rechazado justo tras rotar el journal (la orden sin JSON no toca nada)\"\nfor m in defender control-1; do\n  c=sniffer; [ \"$m\" = control-1 ] && c=etcd-server\n  marca\n  V \"$m\" \"sudo journalctl --rotate; sudo runuser -u argus-deploy -- sudo -n /usr/local/sbin/argus-aplicar-config $c < /dev/null\" > \"$T\"\n  cat \"$T\" >> \"$DM/salida.txt\"\n  if grep -q \"comp=$c resultado=rechazado \" \"$T\"; then echo \"  \u2705 $m: journal rotado y argus-aplicar-config $c sin JSON, rechazado\"\n  else echo \"  \u274c $m: argus-aplicar-config $c no respondi\u00f3 lo esperado: $(tail -n 1 \"$T\")\"; FALLOS=$((FALLOS + 1)); fi\n  alerta \"$m\" \"$ESPERA\" 100562 \"comp=$c resultado=rechazado\"\ndone\n\nlog \"C8 trazas de un etcd-vm-check con etcd parado (m\u00e1ximo $C8_MAX, y todas en el manager)\"\nmarca; D8=$DESDE; I8=$INODO\nV control-1 \"bash $HE falco-lineas\" > \"$T\"; pinta; L8=$(valor LINEAS)\n"
]
]
}
]
""")

def sha(b):
    return hashlib.sha256(b).hexdigest()


def fuera(msg):
    print("NADA ESCRITO: " + msg)
    sys.exit(1)


if not os.path.exists(".git") or not os.path.isdir("firewall-acl-agent"):
    fuera("esto no es la raiz del repo de aRGus")
salida = []
for c in CAMBIOS:
    ruta = c["ruta"]
    if c["partida"] is None:
        if os.path.lexists(ruta):
            fuera(ruta + " ya existe")
        nuevo, modo = c["contenido"], 0o644
    else:
        if os.path.islink(ruta) or not os.path.isfile(ruta):
            fuera(ruta + " no existe o es un enlace")
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != c["partida"]:
            fuera(ruta + " no tiene el sha256 de partida (" + sha(datos) + ")")
        nuevo, modo = datos.decode("utf-8"), stat.S_IMODE(os.stat(ruta).st_mode)
        for viejo, puesto in c["anclas"]:
            if nuevo.count(viejo) != 1:
                fuera(ruta + ": un ancla esta " + str(nuevo.count(viejo)) + " veces")
            nuevo = nuevo.replace(viejo, puesto)
    nuevo = nuevo.encode("utf-8")
    if sha(nuevo) != c["llegada"]:
        fuera(ruta + " no llega a su sha256")
    salida.append((ruta, nuevo, modo))
for ruta, nuevo, modo in salida:
    os.makedirs(os.path.dirname(ruta) or ".", exist_ok=True)
    tmp = ruta + ".d367"
    with open(tmp, "wb") as f:
        f.write(nuevo)
    os.chmod(tmp, modo)
    os.replace(tmp, ruta)
    print("escrito " + ruta + "  " + sha(nuevo))
print("HECHO: " + str(len(salida)) + " ficheros")
