#!/usr/bin/env python3
# d367_falco_config.py - regla de Falco: un JSON desplegado tocado fuera de argus-aplicar-config, y C10 [FALCO-CONFIG-D367]
# Se ejecuta en el Mac, desde la raiz del repo. Comprueba el sha256 de partida de cada fichero, que cada ancla este
# exactamente una vez y el sha256 de llegada; si algo no cuadra, no escribe nada. Conserva el modo de los ficheros.
import hashlib, json, os, stat, sys

CAMBIOS = json.loads(r"""
[
{
"ruta": "provisioning/falco/argus_lab.yaml",
"partida": "811d5f54e2f83fa4201c72b181e7292acd75f852b44b03efd29943d1b7163647",
"llegada": "5b8c549bf2907d1cdcbae2eebe87cbb5ce345d84d0b93169b6fdb4ec86c6cb5d",
"anclas": [
[
"    usuario=%user.name res=%evt.res cmd=%proc.cmdline)\n  priority: WARNING\n  tags: [argus, secretos, intento, adr-060]\n",
"    usuario=%user.name res=%evt.res cmd=%proc.cmdline)\n  priority: WARNING\n  tags: [argus, secretos, intento, adr-060]\n\n# \u2500\u2500 4. Configuraci\u00f3n desplegada tocada por otro \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n# [FALCO-CONFIG-D367] (decisi\u00f3n de Alonso DAY364) los JSON desplegados solo los cambia argus-aplicar-config, que los\n# valida antes. Quien los toque de otro modo puede apagar la protecci\u00f3n (dry_run, listas blancas) sin que nadie lo vea.\n# Cuenta lo que TUVO \u00c9XITO: abrirlos para escribir, renombrar algo encima (as\u00ed escriben sed -i y los editores) o\n# quitarlos de su sitio, borrarlos, enlazarlos y cambiarles el due\u00f1o o los permisos. La orden escribe en un fichero\n# aparte, en el mismo directorio, y lo pone con rename.\n# proc.args, no proc.cmdline ni el nombre, como argus_lab_es_desellado: con -I y la ruta de la orden, es la orden de\n# verdad (de root, 0755). Python de Debian 12: con Debian 13 vuelve a dar CRITICAL y se mide.\n# No lo ve todo: una escritura a trav\u00e9s de un enlace o de un montaje puestos antes sale con otra ruta. El FIM de Wazuh\n# vigila adem\u00e1s /etc/ml-defender en el defender.\n- list: argus_lab_config_desplegada\n  items: [/etc/ml-defender/sniffer/sniffer.json, /etc/ml-defender/ml-detector/ml_detector_config.json,\n          /etc/ml-defender/firewall-acl-agent/firewall.json, /etc/ml-defender/firewall-acl-agent/isolate.json,\n          /etc/ml-defender/etcd-server/etcd-server.json]\n\n- macro: argus_lab_es_aplicar_config\n  condition: >\n    (proc.exepath = /usr/bin/python3.11 and\n     proc.args in (\"-I /usr/local/sbin/argus-aplicar-config sniffer\",\n                   \"-I /usr/local/sbin/argus-aplicar-config ml-detector\",\n                   \"-I /usr/local/sbin/argus-aplicar-config isolate\",\n                   \"-I /usr/local/sbin/argus-aplicar-config firewall-acl-agent\",\n                   \"-I /usr/local/sbin/argus-aplicar-config etcd-server\"))\n\n- macro: argus_lab_toca_config\n  condition: >\n    (evt.type in (open, openat, openat2) and evt.is_open_write=true and fd.num>=0 and\n     fd.name in (argus_lab_config_desplegada)) or\n    (evt.type in (rename, renameat, renameat2, link, linkat, symlink, symlinkat) and\n     (fs.path.source in (argus_lab_config_desplegada) or fs.path.target in (argus_lab_config_desplegada))) or\n    (evt.type in (unlink, unlinkat, chmod, fchmod, fchmodat, chown, lchown, fchown, fchownat) and\n     fs.path.name in (argus_lab_config_desplegada))\n\n- rule: argus_lab_config_tocada_ajeno\n  desc: Un JSON de configuraci\u00f3n desplegado lo cambia, lo sustituye o lo borra algo que no es argus-aplicar-config\n  condition: argus_lab_toca_config and not argus_lab_es_aplicar_config\n  output: >\n    aRGus configuraci\u00f3n desplegada tocada fuera del despliegue (proc=%proc.exepath padre=%proc.pexepath op=%evt.type\n    fichero=%fd.name ruta=%fs.path.name origen=%fs.path.source destino=%fs.path.target usuario=%user.name\n    cmd=%proc.cmdline cmd_padre=%proc.pcmdline)\n  priority: CRITICAL\n  tags: [argus, config, despliegue]\n"
]
]
},
{
"ruta": "provisioning/vigilancia/aviso.json",
"partida": "f38c26fb6ed6937008fdd55d3aa5ff77c7824916cd71d34f958b6078ad9b63d4",
"llegada": "66bb7e0ce4637d9d4c5b614721c7a0efb8a895fa5fcb791647544a6ce2bfe114",
"anclas": [
[
"    },\n    \"100551\": {\n      \"componente\": \"Falco\",\n      \"que\": \"Falco ha visto algo que no deber\u00eda pasar en un proceso o en una clave de aRGus.\",\n      \"protegido\": \"aRGus sigue funcionando, pero puede haber alguien dentro de esa m\u00e1quina.\",\n      \"hacer\": \"Mira el evento en el log de Falco de esa m\u00e1quina: qu\u00e9 proceso fue y qui\u00e9n lo lanz\u00f3. Si no lo reconoces, a\u00edsla la m\u00e1quina. Falco puede dar falsos avisos: compru\u00e9balo antes.\"\n    },\n",
"    },\n    \"100551\": {\n      \"componente\": \"Falco\",\n      \"que\": \"Falco ha visto algo que no deber\u00eda pasar en un proceso, en una clave o en la configuraci\u00f3n de aRGus.\",\n      \"protegido\": \"aRGus sigue funcionando, pero puede haber alguien dentro de esa m\u00e1quina.\",\n      \"hacer\": \"Mira el evento en el log de Falco de esa m\u00e1quina: qu\u00e9 proceso fue y qui\u00e9n lo lanz\u00f3. Si no lo reconoces, a\u00edsla la m\u00e1quina. Falco puede dar falsos avisos: compru\u00e9balo antes.\"\n    },\n"
]
]
},
{
"ruta": "scripts/vigilancia/lab_e2e_vigilancia.sh",
"partida": "ef9db28c80e55ad06bcc3270ee6bf992113187466d93bb4e6ae469835db7f9e8",
"llegada": "098835b2d1f304c2e945a5acaa37854b6d154ee01d4f88f3170bedc668912de2",
"anclas": [
[
"#   C4 vig\u00eda: una divergencia (E1 de d320_vigia_e2e.sh) da la 100511 y luego la 100512 del agente defender.\n#   C9 [WAZUH-JOURNAL-D367] un despliegue rechazado justo despu\u00e9s de rotar el journal da la 100562, en el defender y en\n#      control-1, en < 30 s (con only-future-events=yes, el agente de Wazuh se saltaba esa l\u00ednea).\n# [AVISO-ADMIN-D367] C3 y C5 exigen adem\u00e1s que argus-aviso recoja la alerta (nivel 12), en < 30 s.\n# Trap: deshace todo lo de la VM etcd (lab_e2e_vigilancia_etcd.sh restaurar); C4 y C7 llevan su propio trap. El\n# pipeline queda PARADO, como los dem\u00e1s E2E con la mitigaci\u00f3n real (lab-e2e lo vuelve a arrancar al final).\n# Par\u00e1metros (entorno), enteros: VIG_ESPERA_S [10, 600] defecto 45 (espera de cada alerta); VIG_ESPERA_DISCO_S\n",
"#   C4 vig\u00eda: una divergencia (E1 de d320_vigia_e2e.sh) da la 100511 y luego la 100512 del agente defender.\n#   C9 [WAZUH-JOURNAL-D367] un despliegue rechazado justo despu\u00e9s de rotar el journal da la 100562, en el defender y en\n#      control-1, en < 30 s (con only-future-events=yes, el agente de Wazuh se saltaba esa l\u00ednea).\n#   C10 [FALCO-CONFIG-D367] tocar un JSON desplegado fuera de argus-aplicar-config da la 100551\n#      (argus_lab_config_tocada_ajeno) en < 30 s, tanto al abrirlo para escribir como al renombrar otro encima. Se le\n#      ponen los mismos bytes: la configuraci\u00f3n no cambia. Tras C4, que despliega con argus-aplicar-config un JSON\n#      distinto y despu\u00e9s el del repo, siguen siendo 2: el despliegue no da ninguna.\n# [AVISO-ADMIN-D367] C3, C5 y C10 exigen adem\u00e1s que argus-aviso recoja la alerta (nivel 12), en < 30 s.\n# Trap: deshace todo lo de la VM etcd (lab_e2e_vigilancia_etcd.sh restaurar); C4 y C7 llevan su propio trap. El\n# pipeline queda PARADO, como los dem\u00e1s E2E con la mitigaci\u00f3n real (lab-e2e lo vuelve a arrancar al final).\n# Par\u00e1metros (entorno), enteros: VIG_ESPERA_S [10, 600] defecto 45 (espera de cada alerta); VIG_ESPERA_DISCO_S\n"
],
[
"  alerta \"$m\" \"$ESPERA\" 100562 \"comp=$c resultado=rechazado\"\ndone\n\nlog \"C8 trazas de un etcd-vm-check con etcd parado (m\u00e1ximo $C8_MAX, y todas en el manager)\"\nmarca; D8=$DESDE; I8=$INODO\nV control-1 \"bash $HE falco-lineas\" > \"$T\"; pinta; L8=$(valor LINEAS)\n",
"  alerta \"$m\" \"$ESPERA\" 100562 \"comp=$c resultado=rechazado\"\ndone\n\nlog \"C10 un JSON desplegado, tocado fuera de argus-aplicar-config (Falco CRITICAL)\"\nJ10=/etc/ml-defender/sniffer/sniffer.json\nV defender \"sudo python3 -I /vagrant/scripts/despliegue/test_json_desplegados.py\" > \"$T\"\nif grep -qx '\\[JSON-DESPLEGADOS\\] RESULTADO PASA' \"$T\"; then echo \"  \u2705 los JSON del defender son los desplegados\"\nelse echo \"  \u274c los JSON del defender no son los desplegados (make deploy-configs-pipeline)\"; FALLOS=$((FALLOS + 1)); fi\nmarca; D10=$DESDE; I10=$INODO\nV defender \"sudo sh -c ': >> $J10'\"\nalerta defender \"$ESPERA\" 100551 'tocada fuera del despliegue (proc=/usr/bin/dash'; aviso defender 100551\nmarca\nV defender \"sudo cp -p $J10 /etc/ml-defender/sniffer/vigilancia-e2e.copia && sudo mv -f /etc/ml-defender/sniffer/vigilancia-e2e.copia $J10\"\nalerta defender \"$ESPERA\" 100551 'tocada fuera del despliegue (proc=/usr/bin/mv'\nV defender \"sudo python3 -I /vagrant/scripts/despliegue/test_json_desplegados.py\" > \"$T\"\nif grep -qx '\\[JSON-DESPLEGADOS\\] RESULTADO PASA' \"$T\"; then echo \"  \u2705 y siguen siendo los desplegados\"\nelse echo \"  \u274c C10 ha dejado otro JSON\"; grep FALLA \"$T\"; FALLOS=$((FALLOS + 1)); fi\n\nlog \"C8 trazas de un etcd-vm-check con etcd parado (m\u00e1ximo $C8_MAX, y todas en el manager)\"\nmarca; D8=$DESDE; I8=$INODO\nV control-1 \"bash $HE falco-lineas\" > \"$T\"; pinta; L8=$(valor LINEAS)\n"
],
[
"alerta defender \"$ESPERA\" 100511 PROTEGIDOS-DIVERGENCIA\nalerta defender \"$ESPERA\" 100512 PROTEGIDOS-RECONCILIADO\n\necho\nif [ \"$FALLOS\" = 0 ]; then log \"\u2705 PASA lab-e2e-vigilancia \u2014 $DM/\"; exit 0\nelse log \"\u274c NO PASA: $FALLOS fallo(s) \u2014 $DM/\"; exit 1; fi\n",
"alerta defender \"$ESPERA\" 100511 PROTEGIDOS-DIVERGENCIA\nalerta defender \"$ESPERA\" 100512 PROTEGIDOS-RECONCILIADO\n\nlog \"C10 (fin) los despliegues de C4 no cuentan como cambios ajenos\"\nA4=$(V defender \"sudo journalctl -t argus-aplicar-config --since @$EPOCA -o cat --no-pager\" | grep -c 'comp=firewall-acl-agent resultado=aplicado ')\nV wazuh \"bash $HW contar $D10 $I10 defender 100551 argus_lab_config_tocada_ajeno\" > \"$T\"; N10=$(valor CUENTA)\nif [ \"$A4\" -ge 2 ] && [ \"$N10\" = 2 ]; then echo \"  \u2705 $A4 firewall.json aplicados en C4 y solo las 2 alertas provocadas\"\nelse echo \"  \u274c $A4 firewall.json aplicados en C4 (m\u00ednimo 2) y ${N10:-?} alertas argus_lab_config_tocada_ajeno (tienen que ser 2)\"; FALLOS=$((FALLOS + 1)); fi\n\necho\nif [ \"$FALLOS\" = 0 ]; then log \"\u2705 PASA lab-e2e-vigilancia \u2014 $DM/\"; exit 0\nelse log \"\u274c NO PASA: $FALLOS fallo(s) \u2014 $DM/\"; exit 1; fi\n"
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
