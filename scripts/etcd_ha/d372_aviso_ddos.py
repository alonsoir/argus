#!/usr/bin/env python3
# d372_aviso_ddos.py - DAY372 (AVISO-DDOS-D372). En la raiz del repo, rama fix/d372-aviso-ddos, sobre fix/d372-veredicto-r3:
#   python3 scripts/etcd_ha/d372_aviso_ddos.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'tools/argus-ddos/argus_ddos.py': (
            'cebb6baf1661d95f70a7445afcb13c78f5162bba4aade3b7a75f0f507b1445c9',
            '57d888efb4aebb2cc8cbb6558ce3660317c6e4d8a9d250fd1aca83613228c96b', [
            (8, 8, [
                '    argus-ddos avisar                   lo lanza argus-ddos-avisar.timer: avisa de lo pendiente; no cambia nada\n',
            ]),
            (19, 20, [
                '    [ARGUS-DDOS] accion=aceptar|rechazar|retirar ip=\u2026 proto=\u2026 quien=\u2026 horas=\u2026 pps=\u2026 otras=0 resultado=hecho|error\n',
                '[AVISO-DDOS-D372] avisar escribe, por cada IP pendiente, la misma l\xednea con accion=pendiente, quien=argus-ddos, pps=el m\xe1ximo,\n',
                'otras=cu\xe1ntas m\xe1s esperan y resultado=espera. La primera vez, al momento; despu\xe9s, cada avisar_cada_h horas hasta que alguien\n',
                'decida, y como mucho max_avisos_hora por hora, empezando por las que m\xe1s tr\xe1fico reciben (AVISOS guarda cu\xe1ndo se avis\xf3 de cada\n',
                'una). De ah\xed, Wazuh (reglas 100571-100573) y argus-aviso las llevan a Discord. Si algo impide mirar, accion=avisar y resultado=error.\n',
            ]),
            (25, 25, [
                'import calendar\n',
            ]),
            (45, 46, [
                'NUMEROS = {"min_ventanas_dia": (300, 1, 3600), "horas_origen": (1, 1, 24), "max_mb_origen": (512, 1, 4096), "ataque_pct": (10, 1, 100),\n',
                '           "avisar_cada_h": (24, 1, 168), "max_avisos_hora": (10, 1, 100)}\n',
            ]),
            (209, 209, [
                '                                "t": calendar.timegm(time.strptime(d["ts"][:19], "%Y-%m-%dT%H:%M:%S")),\n',
            ]),
            (371, 371, [
                '\n',
                '\n',
                'def evento(accion, ip, proto, quien, horas, pps, otras=0):\n',
                '    """La l\xednea de syslog, sin el resultado: el decodificador argus-ddos de Wazuh lee estos campos en este orden."""\n',
                '    return (f"[ARGUS-DDOS] accion={accion} ip={ip} proto={proto} quien={quien} "\n',
                '            f"horas={\'|\'.join(map(str, sorted(horas))) or \'ninguna\'} pps={pps} otras={otras} resultado=")\n',
            ]),
            (472, 474, [
                '        linea = evento(accion, limpio(clave[0]), clave[1], self.quien, horas, round(max(pps.values()), 1) if pps else 0)\n',
            ]),
            (483, 483, [
                '\n',
                '    def avisar(self, ahora=None):\n',
                '        """Una pasada del temporizador. Se anota despu\xe9s de avisar: tras un corte puede repetirse un aviso, no perderse."""\n',
                '        ahora = time.time() if ahora is None else ahora\n',
                '        ruta = os.path.join(self.dir, "avisos.json")\n',
                '        try:\n',
                '            avisos = {k: float(v) for k, v in leer_objeto(ruta).items()}\n',
                '        except (OSError, ValueError, TypeError, RecursionError):\n',
                '            avisos = {}  # sin fichero, o da\xf1ado: se avisa otra vez\n',
                '        cada = 3600 * self.a.avisar_cada_h\n',
                '        avisos = {k: t for k, t in avisos.items() if 0 <= ahora - t < cada}\n',
                '        error = None\n',
                '        try:\n',
                '            self.cargar()\n',
                '            lista = sorted(self.pend.items(), key=lambda x: (-max(d[2] for d in x[1].values()), x[0]))\n',
                '            for (ip, proto), hs in lista:\n',
                '                k, u = f"{limpio(ip)}|{proto}", self.decisiones.ultimas.get((ip, proto))\n',
                '                if k in avisos and not (u and u["t"] >= avisos[k]):  # avisado, y nadie ha decidido despu\xe9s\n',
                '                    continue\n',
                '                if sum(ahora - t < 3600 for t in avisos.values()) >= self.a.max_avisos_hora:\n',
                '                    break\n',
                '                self.registro(syslog.LOG_WARNING, evento("pendiente", limpio(ip), proto, "argus-ddos", hs,\n',
                '                                                         round(max(d[2] for d in hs.values()), 1), len(lista) - 1) + "espera")\n',
                '                avisos[k] = ahora\n',
                '        except Fallo as e:\n',
                '            error = e\n',
                '            if "error" not in avisos:\n',
                '                self.registro(syslog.LOG_ERR, evento("avisar", "ninguna", 0, "argus-ddos", (), 0) + "error")\n',
                '                avisos["error"] = ahora\n',
                '        os.makedirs(self.dir, mode=0o700, exist_ok=True)\n',
                '        with open(ruta + ".nuevo", "w", encoding="utf-8") as f:\n',
                '            json.dump(avisos, f)\n',
                '            f.flush()\n',
                '            os.fsync(f.fileno())\n',
                '        os.replace(ruta + ".nuevo", ruta)\n',
                '        if error:\n',
                '            raise error\n',
                '        return 0\n',
            ]),
            (646, 647, [
                '    elif argv not in (["estado"], ["estado", "--json"], ["avisar"]):\n',
            ]),
            (661, 661, [
                '        if argv == ["avisar"]:\n',
                '            return o.avisar()\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos.py': (
            '4b3cccfa2c8101c9643a97e2434b8f973f3b0af9b7eef368f7a937745f142aa6',
            '3e2e6f0fe8722dfccae964ecb342abec44cd3f1acf26f9796f9a3942b101940d', [
            (172, 173, [
                '        self.assertEqual(self.syslog, [f"[ARGUS-DDOS] accion=aceptar ip={IP} proto=6 quien=alonso horas=22 pps=400.0 otras=0 resultado=hecho"])\n',
            ]),
            (345, 345, [
                'class Avisar(Base):\n',
                '    def pasa(self, h=0.0):\n',
                '        """Una pasada h horas despu\xe9s del principio. Devuelve lo que sale por syslog."""\n',
                '        self.syslog.clear()\n',
                '        o = ad.Orden(ad.Ajustes(self.d + "/config.json"), self.d + "/estado", registro=lambda n, t: self.syslog.append(t))\n',
                '        self.assertEqual(o.avisar(self.t0 + 3600 * h), 0)\n',
                '        return list(self.syslog)\n',
                '\n',
                '    def setUp(self):\n',
                '        super().setUp()\n',
                '        self.t0 = time.time()\n',
                '\n',
                '    def test_la_linea(self):\n',
                '        self.una()\n',
                '        self.assertEqual(self.orden("avisar", terminal=False), 0)\n',
                '        self.assertEqual(self.syslog, [f"[ARGUS-DDOS] accion=pendiente ip={IP} proto=6 quien=argus-ddos horas=22 pps=560.0 otras=0 resultado=espera"])\n',
                '        self.assertEqual(self.out, "")\n',
                '        self.assertFalse(os.path.exists(self.niveles) or os.path.exists(self.d + "/estado/decisiones.jsonl"))\n',
                '\n',
                '    def test_sin_nada_calla(self):\n',
                '        self.assertEqual(self.pasa(), [])\n',
                '\n',
                '    def test_al_momento_y_cada_24_horas_hasta_decidir(self):\n',
                '        self.una()\n',
                '        self.assertEqual([len(self.pasa(h)) for h in (0, 0.1, 12, 23.9, 24, 24.1, 47.9, 48)], [1, 0, 0, 0, 1, 0, 0, 1])\n',
                '\n',
                '    def test_decidido_calla(self):\n',
                '        self.una()\n',
                '        self.pasa()\n',
                '        self.orden("revisar", IP, teclea=f"RECHAZAR\\n{IP}\\n")\n',
                '        self.assertEqual(self.pasa(24.1), [])\n',
                '\n',
                '    def test_vuelve_tras_decidir_sin_esperar_24_horas(self):\n',
                '        self.una()\n',
                '        self.pasa(-0.1)\n',
                '        self.orden("revisar", IP, teclea=f"ACEPTAR\\n{IP}\\n")\n',
                '        self.assertEqual(self.pasa(0.1), [])\n',
                '        self.orden("retirar", IP, teclea=f"{IP}\\n")\n',
                '        self.assertEqual(len(self.pasa(0.2)), 1)\n',
                '        self.assertEqual(self.pasa(0.3), [])\n',
                '\n',
                '    def test_muchas_a_la_vez(self):\n',
                '        """10 por hora, primero las que m\xe1s reciben, y cada aviso dice cu\xe1ntas m\xe1s esperan."""\n',
                '        self.apuntar(*((N + k, 6, 22, 600, 9e4, 500.0 + k, 1, self.hoy) for k in range(25)))\n',
                '        s = self.pasa()\n',
                '        self.assertEqual([re.search(r"ip=(\\S+)", l)[1] for l in s], [f"10.0.0.{5 + k}" for k in range(24, 14, -1)])\n',
                '        self.assertTrue(all(" otras=24 " in l for l in s))\n',
                '        self.assertEqual([len(self.pasa(h)) for h in (0.5, 1, 2, 3)], [0, 10, 5, 0])\n',
                '\n',
                '    def test_reloj_hacia_atras_no_calla(self):\n',
                '        self.una()\n',
                '        self.pasa(100)\n',
                '        self.assertEqual(len(self.pasa(0)), 1)\n',
                '\n',
                '    def test_registro_de_avisos_danado(self):\n',
                '        self.una()\n',
                '        self.pasa()\n',
                '        for malo in ("{", "[]", \'{"a": "x"}\', \'{"a": null}\'):\n',
                '            with open(self.d + "/estado/avisos.json", "w", encoding="utf-8") as f:\n',
                '                f.write(malo)\n',
                '            self.assertEqual(len(self.pasa(0.1)), 1, malo)\n',
                '\n',
                '    def test_si_no_puede_mirar_lo_dice_una_vez(self):\n',
                '        with open(self.presion, "w", encoding="ascii") as f:\n',
                '            f.write("otra cosa\\n")\n',
                '        self.assertEqual(self.orden("avisar"), 3)\n',
                '        self.assertEqual(self.syslog, ["[ARGUS-DDOS] accion=avisar ip=ninguna proto=0 quien=argus-ddos horas=ninguna pps=0 otras=0 resultado=error"])\n',
                '        self.assertEqual(self.orden("avisar"), 3)\n',
                '        self.assertEqual(len(self.syslog), 1)\n',
                '\n',
                '    def test_las_lineas_casan_con_el_decodificador(self):\n',
                '        """La expresi\xf3n sale del fichero de Wazuh; la prueba de verdad, con wazuh-logtest, es test-vigilancia-reglas."""\n',
                '        x = leer("provisioning", "wazuh", "argus", "decoders", "argus_decoders.xml")\n',
                '        b = x[x.index(\'<decoder name="argus-ddos-campos">\'):]\n',
                '        rx, orden = re.search(r"<regex>(.*?)</regex>", b)[1], re.search(r"<order>(.*?)</order>", b)[1].split(",")\n',
                '        self.una()\n',
                '        self.orden("avisar")\n',
                '        self.orden("revisar", IP, teclea=f"ACEPTAR\\n{IP}\\n")\n',
                '        d = [dict(zip(orden, re.search(rx, l).groups(), strict=True)) for l in self.syslog]\n',
                '        self.assertEqual([(x["argus_accion"], x["argus_ip"], x["argus_proto"], x["argus_quien"], x["argus_horas"], x["argus_pps"],\n',
                '                           x["argus_otras"], x["argus_resultado"]) for x in d],\n',
                '                         [("pendiente", IP, "6", "argus-ddos", "22", "560.0", "0", "espera"),\n',
                '                          ("aceptar", IP, "6", "alonso", "22", "400.0", "0", "hecho")])\n',
                '\n',
                '\n',
            ]),
        ]),
        'tools/argus-ddos/instalar.sh': (
            '22243fcb344c4ee721d4db40696ade0a6165a62a202a6c039ac72d165209fd53',
            'ecf44e015cf8210de769436708adeeb1f59ec46d39bec70a2bf49491b2c26b5d', [
            (5, 5, [
                '#   provisioning/argus-ddos/argus-ddos-avisar.{service,timer} -> /etc/systemd/system/   0644 root, en marcha [AVISO-DDOS-D372]\n',
            ]),
            (13, 13, [
                'for u in service timer; do [ -s "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.$u" ] || fallo "falta argus-ddos-avisar.$u"; done\n',
            ]),
            (21, 21, [
                'for u in service timer; do\n',
                '  install -m 0644 -o root -g root "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.$u" "/etc/systemd/system/argus-ddos-avisar.$u"\n',
                'done\n',
                'systemctl daemon-reload\n',
                'systemctl enable --quiet argus-ddos-avisar.timer\n',
                'systemctl restart argus-ddos-avisar.timer\n',
                'systemctl is-active --quiet argus-ddos-avisar.timer || fallo "argus-ddos-avisar.timer no est\xe1 en marcha"\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos_vm.sh': (
            'cda0278a42f588197652665324cb84a4067e6b3b3bd7c9b20d7c654635a2d692',
            '5ace8a5dbc71791053fec34a48ceee3470518cafdadb381a6c612980c0ba4f20', [
            (20, 20, [
                'for u in service timer; do cmp -s "/etc/systemd/system/argus-ddos-avisar.$u" "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.$u" || break; done \\\n',
                '  && cmp -s /etc/systemd/system/argus-ddos-avisar.timer "$RAIZ/provisioning/argus-ddos/argus-ddos-avisar.timer" \\\n',
                '  && systemctl is-active --quiet argus-ddos-avisar.timer; dar $? "el temporizador de los avisos est\xe1 en marcha"\n',
                'timeout 60 systemctl start argus-ddos-avisar.service; dar $? "una pasada de los avisos, con la unidad de verdad"\n',
            ]),
        ]),
        'provisioning/argus-ddos/config.json': (
            '23bda195f62331dfa11e911979ee2913d92f38e7eb12c52163135aadff986fa7',
            'e436250757e2c3fe237016ece9349d951cf38b817d290044256e295f2c32c89d', [
            (13, 14, [
                '  "ataque_pct": 10,\n',
                '  "_doc_avisar_cada_h": "entero, rango [1, 168], defecto 24. Horas entre dos avisos de la misma IP mientras nadie decida. El primero sale al momento.",\n',
                '  "avisar_cada_h": 24,\n',
                '  "_doc_max_avisos_hora": "entero, rango [1, 100], defecto 10. Avisos por hora como mucho, empezando por las IP que mas trafico reciben. Todas salen en argus-ddos estado.",\n',
                '  "max_avisos_hora": 10\n',
            ]),
        ]),
        'provisioning/argus-ddos/argus-ddos-avisar.service': (
            None,
            'ad3889549bf8c8c2e3eb9eba2ff95f62249b414a05f7adcf3f176543500a4031', [
            (0, 0, [
                '# provisioning/argus-ddos/argus-ddos-avisar.service \u2014 [AVISO-DDOS-D372] una pasada de \xabargus-ddos avisar\xbb: lo que espera una\n',
                '# decisi\xf3n, a syslog como argus-ddos; el agente de Wazuh lo env\xeda (grupo argus-defender) y argus-aviso lo lleva a Discord.\n',
                '# Lo lanza argus-ddos-avisar.timer. De root porque lo apuntado por el sniffer es 0600 de root; solo escribe en su carpeta.\n',
                '[Unit]\n',
                'Description=aRGus: avisa del tr\xe1fico que espera una decisi\xf3n (argus-ddos)\n',
                '\n',
                '[Service]\n',
                'Type=oneshot\n',
                'ExecStart=/usr/local/sbin/argus-ddos avisar\n',
                'SyslogIdentifier=argus-ddos-avisar\n',
                'TimeoutStartSec=60s\n',
                'StateDirectory=argus/ddos\n',
                'StateDirectoryMode=0700\n',
                'UMask=0077\n',
                'NoNewPrivileges=yes\n',
                'ProtectSystem=strict\n',
                'ProtectHome=yes\n',
                'PrivateTmp=yes\n',
                'PrivateDevices=yes\n',
                'PrivateNetwork=yes\n',
                'ProtectKernelTunables=yes\n',
                'ProtectKernelModules=yes\n',
                'ProtectControlGroups=yes\n',
                'RestrictAddressFamilies=AF_UNIX\n',
                'CapabilityBoundingSet=CAP_DAC_READ_SEARCH\n',
                'SystemCallFilter=@system-service\n',
                'MemoryMax=256M\n',
            ]),
        ]),
        'provisioning/argus-ddos/argus-ddos-avisar.timer': (
            None,
            'a735ec532ca3bb42dc02ca9b907fa285bee36e30d3a084b84e917752522c6a7e', [
            (0, 0, [
                '# provisioning/argus-ddos/argus-ddos-avisar.timer \u2014 [AVISO-DDOS-D372] cada cu\xe1nto se mira si hay algo que decidir. Cada cu\xe1nto se\n',
                '# repite el aviso de una misma IP lo dice avisar_cada_h (/etc/argus-ddos/config.json).\n',
                '[Unit]\n',
                'Description=aRGus: cada 5 minutos, argus-ddos-avisar.service\n',
                '\n',
                '[Timer]\n',
                'OnActiveSec=1min\n',
                'OnUnitActiveSec=5min\n',
                'AccuracySec=10s\n',
                '\n',
                '[Install]\n',
                'WantedBy=timers.target\n',
            ]),
        ]),
        'docs/operaciones/GUIA_OPERACIONES.md': (
            '217678102460aae7d922bd5395d10665832d876b2b0dedeca0a1795c48334240',
            '6d34d83667dbea10a94d641e336c261c438717c67ee0c7afb4626a2217ca669e', [
            (120, 120, [
                'No hace falta mirarlo cada d\xeda: `argus-ddos-avisar.timer` lo comprueba cada 5 minutos y, si algo espera, llega un aviso por\n',
                'Discord con la IP y la orden exacta. Se repite cada `avisar_cada_h` horas (24) hasta que alguien decida, con un m\xe1ximo de\n',
                '`max_avisos_hora` avisos por hora (10): el resto est\xe1 en `argus-ddos estado`. Cada decisi\xf3n tambi\xe9n llega por Discord, con qui\xe9n\n',
                'la ha tomado: **si no has sido t\xfa, averigua qui\xe9n ha entrado en esa m\xe1quina** y, si se ha aceptado algo, ret\xedralo.\n',
                '\n',
            ]),
        ]),
        'provisioning/vigilancia/aviso.json': (
            '66bb7e0ce4637d9d4c5b614721c7a0efb8a895fa5fcb791647544a6ce2bfe114',
            '423429e60dc1d4fbb41eda989770d6f16468878962aa355babd70313a8b8ec42', [
            (59, 59, [
                '    },\n',
                '    "100571": {\n',
                '      "componente": "argus-ddos",\n',
                '      "que": "Una m\xe1quina lleva un rato recibiendo m\xe1s tr\xe1fico de lo normal y hace falta que alguien decida.",\n',
                '      "protegido": "aRGus la vigila como un posible ataque hasta que decidas.",\n',
                '      "hacer": "En la m\xe1quina del sniffer: sudo argus-ddos estado. Dice qu\xe9 IP espera y la orden exacta."\n',
                '    },\n',
                '    "100572": {\n',
                '      "componente": "argus-ddos",\n',
                '      "que": "Alguien ha decidido sobre un tr\xe1fico que esperaba respuesta.",\n',
                '      "protegido": "Depende de lo decidido: si se ha aceptado, a esas horas se vigila pero no se bloquea.",\n',
                '      "hacer": "Si no has sido t\xfa, averigua qui\xe9n. En la m\xe1quina del sniffer: sudo argus-ddos estado."\n',
                '    },\n',
                '    "100573": {\n',
                '      "componente": "argus-ddos",\n',
                '      "que": "argus-ddos no ha podido mirar o guardar las decisiones sobre el tr\xe1fico que se sale de lo normal.",\n',
                '      "protegido": "S\xed: sin una decisi\xf3n, ese tr\xe1fico se sigue vigilando. Pero puede haber avisos que no te lleguen.",\n',
                '      "hacer": "En la m\xe1quina del sniffer: sudo argus-ddos estado. Dice qu\xe9 fichero falla."\n',
            ]),
        ]),
        'provisioning/wazuh/argus/decoders/argus_decoders.xml': (
            '5655116f2c98e637eb7ff5d260a44a7163ce619dc8d7012bccb84b1168ca23a7',
            'e51aeeb183cc33dda28283e9190aa1de70be201e8a2cec43c6293437af7bf753', [
            (9, 9, [
                '  - argus-ddos: lo que espera una decisi\xf3n y lo decidido con argus-ddos (tools/argus-ddos/argus_ddos.py) [AVISO-DDOS-D372].\n',
            ]),
            (37, 37, [
                '\n',
                '<decoder name="argus-ddos">\n',
                '  <program_name>^argus-ddos$</program_name>\n',
                '</decoder>\n',
                '\n',
                '<decoder name="argus-ddos-campos">\n',
                '  <parent>argus-ddos</parent>\n',
                '  <regex>accion=(\\S+) ip=(\\S+) proto=(\\d+) quien=(\\S+) horas=(\\S+) pps=(\\S+) otras=(\\d+) resultado=(\\S+)</regex>\n',
                '  <order>argus_accion,argus_ip,argus_proto,argus_quien,argus_horas,argus_pps,argus_otras,argus_resultado</order>\n',
                '</decoder>\n',
            ]),
        ]),
        'provisioning/wazuh/argus/rules/argus_rules.xml': (
            '4fe4117ee1003f28612f0e5ea358c3eacaaab7472605078193e406628fdaba85',
            '50a2b7bd650fe48013a114140d667d7654e0c526e3a1b6a8901fc3572ca8ec29', [
            (4, 5, [
                '  de una garant\xeda (spoofing, manifiesto rechazado, audit de Vault roto, Falco CRITICAL), o una decisi\xf3n que solo puede tomar\n',
                '  el administrador ([AVISO-DDOS-D372]); 10 = algo que el agente arregla\n',
            ]),
            (151, 151, [
                '\n',
                '<group name="argus,ddos,">\n',
                '  <!-- [AVISO-DDOS-D372] argus-ddos. Son de nivel 12 para que lleguen al administrador: 100571 le pide una decisi\xf3n, 100572 le\n',
                '       confirma la que se ha tomado (si no ha sido \xe9l, tiene que saberlo) y 100573 dice que algo impide avisar o decidir -->\n',
                '  <rule id="100570" level="0">\n',
                '    <decoded_as>argus-ddos</decoded_as>\n',
                '    <description>aRGus DDoS: l\xednea sin alerta</description>\n',
                '  </rule>\n',
                '  <rule id="100571" level="12">\n',
                '    <if_sid>100570</if_sid>\n',
                '    <field name="argus_accion">^pendiente$</field>\n',
                '    <description>aRGus DDoS: $(argus_ip) recibe m\xe1s tr\xe1fico de lo normal y espera una decisi\xf3n</description>\n',
                '  </rule>\n',
                '  <rule id="100572" level="12">\n',
                '    <if_sid>100570</if_sid>\n',
                '    <field name="argus_resultado">^hecho$</field>\n',
                '    <description>aRGus DDoS: $(argus_quien) ha decidido $(argus_accion) para $(argus_ip)</description>\n',
                '  </rule>\n',
                '  <rule id="100573" level="12">\n',
                '    <if_sid>100570</if_sid>\n',
                '    <field name="argus_resultado">^error$</field>\n',
                '    <description>aRGus DDoS: argus-ddos no ha podido hacer $(argus_accion)</description>\n',
                '  </rule>\n',
                '</group>\n',
            ]),
        ]),
        'provisioning/wazuh/argus/shared/argus-defender/agent.conf': (
            '988ce6269fba68a84215984fb234512756de3c394d60e47db5e4a78883d9b1e2',
            '24339b0ec7c35d32a1b36009b722c409fe78c3431a3d5eba7eeb7c56706819bc', [
            (40, 40, [
                '  <!-- [AVISO-DDOS-D372] lo que espera una decisi\xf3n del administrador y lo que se decide (argus-ddos) -->\n',
                '  <localfile>\n',
                '    <location>journald</location>\n',
                '    <log_format>journald</log_format>\n',
                '    <only-future-events>no</only-future-events>\n',
                '    <filter field="SYSLOG_IDENTIFIER">^argus-ddos$</filter>\n',
                '  </localfile>\n',
                '\n',
            ]),
        ]),
        'provisioning/wazuh/argus/tests/casos_reglas.tsv': (
            'd474b273b9b9df2924834a3f7ee5c7b2da9eac8ea8b5c1484d751c1dcca3b0fa',
            '3bc51befcebd7e895522348da7df3f91e40b0885f838d0109f18a6949687ae80', [
            (39, 39, [
                'ddos_pendiente\t100571\t12\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=pendiente ip=192.168.100.1 proto=17 quien=argus-ddos horas=11|12 pps=73.0 otras=3 resultado=espera\n',
                'ddos_aceptado\t100572\t12\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=aceptar ip=192.168.100.1 proto=17 quien=vagrant horas=11 pps=70.0 otras=0 resultado=hecho\n',
                'ddos_rechazado\t100572\t12\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=rechazar ip=192.168.100.1 proto=6 quien=vagrant horas=11 pps=0 otras=0 resultado=hecho\n',
                'ddos_retirado\t100572\t12\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=retirar ip=192.168.100.1 proto=17 quien=vagrant horas=11 pps=0 otras=0 resultado=hecho\n',
                'ddos_error\t100573\t12\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=avisar ip=ninguna proto=0 quien=argus-ddos horas=ninguna pps=0 otras=0 resultado=error\n',
                'ddos_otra_linea_sin_alerta\t100570\t0\tDec 30 12:00:00 argus-defender argus-ddos[900]: [ARGUS-DDOS] accion=otra ip=ninguna proto=0 quien=argus-ddos horas=ninguna pps=0 otras=0 resultado=nada\n',
            ]),
        ]),
        'scripts/vigilancia/argus_aviso.py': (
            '45b8502a8ac49ea0d4e45e636530f9590b1943edfb8357fb70af8d28a3873859',
            '105e3ce3a3a718f0aecbfff6fddf255095d8dfd35e9331558e786adef86f112e', [
            (5, 6, [
                'hacer. NUNCA una IP (salvo argus-ddos, abajo) ni la configuraci\xf3n: ni la descripci\xf3n de la regla (la 100530 lleva $(srcip)) ni full_log salen de\n',
            ]),
            (7, 7, [
                '\n',
                'argus-ddos [AVISO-DDOS-D372], excepci\xf3n de Alonso (DAY371): el administrador trabaja siempre con la IP, as\xed que las reglas 100571\n',
                '(pide una decisi\xf3n) y 100572 (confirma la tomada) llevan la IP, qui\xe9n decide y la orden exacta. Solo salen datos con la forma\n',
                'esperada; si uno no la tiene, sale el texto de `textos`, sin IP. Se agrupan por IP, y cada decisi\xf3n sale siempre en su mensaje.\n',
            ]),
            (13, 14, [
                'nunca tiene m\xe1s de un aviso por regla y m\xe1quina (en argus-ddos, por IP o decisi\xf3n). Sale antes el de nivel m\xe1s alto.\n',
            ]),
            (45, 45, [
                'import ipaddress\n',
            ]),
            (68, 68, [
                '\n',
                '\n',
                'DDOS_PENDIENTE, DDOS_DECIDIDO = "100571", "100572"  # argus-ddos: provisioning/wazuh/argus/rules/argus_rules.xml\n',
                'DDOS_ACCIONES = {DDOS_PENDIENTE: ("pendiente",), DDOS_DECIDIDO: ("aceptar", "rechazar", "retirar")}\n',
                'PROTOS = {1: "ICMP", 6: "TCP", 17: "UDP", 47: "GRE", 50: "ESP", 51: "AH", 58: "ICMPv6"}\n',
            ]),
            (213, 214, [
                '    a = {"regla": regla, "nivel": nivel, "maquina": limpio(agente.get("name"), r"[A-Za-z0-9._-]{1,64}", "sin_identificar"),\n',
            ]),
            (215, 215, [
                '    ddos = extraer_ddos(regla, datos)\n',
                '    return {**a, "ddos": ddos} if ddos else a\n',
                '\n',
                '\n',
                'def extraer_ddos(regla, datos):\n',
                '    """Los campos de argus-ddos, cada uno con su forma, o None. Es lo \xfanico de una alerta que puede llevar una IP a Discord."""\n',
                '    try:\n',
                '        accion, quien, horas = datos["argus_accion"], datos["argus_quien"], [int(h) for h in datos["argus_horas"].split("|")]\n',
                '        pps = float(datos["argus_pps"])\n',
                '        if (accion not in DDOS_ACCIONES[regla] or not re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}|\\?", quien) or\n',
                '                not 0 <= pps < 1e12 or not horas or not all(0 <= h <= 23 for h in horas)):\n',
                '            return None\n',
                '        return {"accion": accion, "ip": str(ipaddress.IPv4Address("" + datos["argus_ip"])), "proto": int(datos["argus_proto"]) & 255,\n',
                '                "quien": quien, "horas": sorted(set(horas)), "pps": pps, "otras": int(datos["argus_otras"])}\n',
                '    except (KeyError, TypeError, ValueError, AttributeError):\n',
                '        return None\n',
                '\n',
                '\n',
                'def tramos(horas):\n',
                '    """[21, 22, 0] como \xabde 21:00 a 22:59, de 0:00 a 0:59\xbb; de 23 a 0 es seguido. Como en argus-ddos."""\n',
                '    s = set(horas)\n',
                '    if len(s) == 24:\n',
                '        return "todo el d\xeda"\n',
                '    trozos = []\n',
                '    for h in sorted(x for x in s if (x - 1) % 24 not in s):\n',
                '        f = h\n',
                '        while (f + 1) % 24 in s:\n',
                '            f = (f + 1) % 24\n',
                '        trozos.append(f"de {h}:00 a {f}:59")\n',
                '    return ", ".join(trozos)\n',
                '\n',
                '\n',
                'def mensaje_ddos(a):\n',
                '    d = a["ddos"]\n',
                '    ip, que = d["ip"], f"`{d[\'ip\']}` ({PROTOS.get(d[\'proto\'], \'protocolo \' + str(d[\'proto\']))})"\n',
                '    if d["accion"] == "pendiente":\n',
                '        lineas = ["\U0001f7e0 **aRGus: hace falta que decidas**",\n',
                '                  f"**Qu\xe9 pasa:** {que} recibe m\xe1s tr\xe1fico de lo normal, {tramos(d[\'horas\'])}: hasta {d[\'pps\']:.0f} paquetes/s.",\n',
                '                  "**\xbfSigue protegido?** aRGus la vigila como un posible ataque hasta que decidas.",\n',
                '                  f"**Qu\xe9 hacer:** en `{a[\'maquina\']}`, esta orden te ense\xf1a qui\xe9n lo env\xeda y te pregunta:",\n',
                '                  f"```\\nsudo argus-ddos revisar {ip}\\n```"]\n',
                '        if d["otras"] > 0:\n',
                '            lineas.append(f"**Adem\xe1s:** {\'espera otra\' if d[\'otras\'] == 1 else \'esperan otras \' + str(d[\'otras\'])}. Todas: `sudo argus-ddos estado`")\n',
                '        lineas.append("Este aviso se repite hasta que alguien decida.")\n',
                '    else:\n',
                '        hecho, cambia = {\n',
                '            "aceptar": ("ACEPTADO", f"{tramos({(h + i) % 24 for h in d[\'horas\'] for i in (-1, 0, 1)})} se vigila, pero no se bloquea."),\n',
                '            "rechazar": ("RECHAZADO", "nada: sigue vigilada. Si contin\xfaa, volver\xe1 a preguntar ma\xf1ana."),\n',
                '            "retirar": ("RETIRADO lo aceptado", "vuelve a contar como posible ataque.")}[d["accion"]]\n',
                '        lineas = [f"\u2705 **aRGus: decisi\xf3n anotada.** {que}: {hecho}", f"**Qui\xe9n:** `{d[\'quien\']}`", f"**Qu\xe9 cambia:** {cambia}"]\n',
                '        lineas.append("**\xbfNo has sido t\xfa?** Averigua qui\xe9n ha entrado" +\n',
                '                      (f", y deshazlo en `{a[\'maquina\']}`:\\n```\\nsudo argus-ddos retirar {ip}\\n```" if d["accion"] == "aceptar"\n',
                '                       else f" en `{a[\'maquina\']}`."))\n',
                '    lineas.append(f"**Aviso:** {a[\'ultima\']}, `{a[\'maquina\']}`, regla {a[\'regla\']}. Las horas de arriba son las de esa m\xe1quina.")\n',
                '    return "\\n".join(lineas)\n',
            ]),
            (218, 218, [
                '    if a.get("ddos"):\n',
                '        return mensaje_ddos(a)\n',
            ]),
            (378, 379, [
                '                                                         "resumen")}, **({"ddos": a["ddos"]} if a.get("ddos") else {}), "resultado": resultado, **mas}, ensure_ascii=False) + "\\n")\n',
            ]),
            (395, 395, [
                '        d = a.get("ddos")\n',
                '        if d:\n',
                '            clave += f"|{d[\'ip\']}|{d[\'proto\']}"\n',
                '            if a["regla"] == DDOS_DECIDIDO:  # una decisi\xf3n no se agrupa con otra: cada una se confirma\n',
                '                self._encolar(f"{clave}|{d[\'accion\']}|{a[\'primera\']}", a)\n',
                '                return\n',
            ]),
        ]),
        'scripts/vigilancia/test_argus_aviso.py': (
            'fc2fdb29bc0233703564096523a010ea3d6f21a43a07b86e2996905931ae7bac',
            'ac27f5375f716a536c9e595511f30c9cacb2c02a47472af633a438e4032ba907', [
            (225, 225, [
                'class Ddos(Base):\n',
                '    """[AVISO-DDOS-D372] argus-ddos: la \xfanica alerta con IP."""\n',
                '    IP = "192.168.100.7"\n',
                '\n',
                '    def de(self, accion="pendiente", seg=0, maquina="argus-defender", **mas):\n',
                '        d = {"argus_accion": accion, "argus_ip": self.IP, "argus_proto": "17", "argus_quien": "alonso", "argus_horas": "22|23",\n',
                '             "argus_pps": "73.0", "argus_otras": "0", "argus_resultado": "x"}\n',
                '        d.update({"argus_" + k: x for k, x in mas.items()})\n',
                '        return alerta("100571" if accion == "pendiente" else "100572", 12, maquina, seg, data=d)\n',
                '\n',
                '    def manda(self, *alertas):\n',
                '        s = self.servicio(); s.vuelta(); self.escribe(*alertas); s.vuelta()\n',
                '        return self.textos()\n',
                '\n',
                '    def test_pide_la_decision_con_la_orden_exacta(self):\n',
                '        t, = self.manda(self.de(otras="2"))\n',
                '        for x in ("hace falta que decidas", f"\\n```\\nsudo argus-ddos revisar {self.IP}\\n```\\n", "(UDP)", "de 22:00 a 23:59", "hasta 73 paquetes/s",\n',
                '                  "`argus-defender`", "esperan otras 2", "se repite hasta que alguien decida"):\n',
                '            self.assertIn(x, t)\n',
                '        self.assertEqual(set(re.findall(r"\\d+\\.\\d+\\.\\d+\\.\\d+", t)), {self.IP})\n',
                '        self.assertNotIn("secreto-del-log", t)\n',
                '        self.assertNotIn(self.IP, "\\n".join(self.log))\n',
                '\n',
                '    def test_confirma_cada_decision(self):\n',
                '        a, b, c = self.manda(self.de("aceptar", 1), self.de("retirar", 2), self.de("aceptar", 3))\n',
                '        for x in ("ACEPTADO", "`alonso`", "de 21:00 a 0:59 se vigila, pero no se bloquea", "\xbfNo has sido t\xfa?", f"sudo argus-ddos retirar {self.IP}", "10:06:01"):\n',
                '            self.assertIn(x, a)\n',
                '        self.assertIn("RETIRADO", b); self.assertIn("vuelve a contar", b); self.assertNotIn("```", b)\n',
                '        self.assertIn("10:06:03", c)\n',
                '\n',
                '    def test_rechazar(self):\n',
                '        t, = self.manda(self.de("rechazar"))\n',
                '        self.assertIn("RECHAZADO", t); self.assertIn("ma\xf1ana", t)\n',
                '\n',
                '    def test_cada_ip_y_protocolo_en_su_mensaje(self):\n',
                '        self.assertEqual(len(self.manda(self.de(), self.de(ip="192.168.100.8"), self.de(proto="6"), self.de(seg=9))), 3)\n',
                '\n',
                '    def test_un_dato_raro_no_sale(self):\n',
                '        for mas in ({"ip": "192.168.100.7`"}, {"ip": "ninguna"}, {"ip": 5}, {"quien": "@everyone"}, {"horas": "24"}, {"horas": ""},\n',
                '                    {"horas": "1|x"}, {"pps": "nan"}, {"pps": "-1"}, {"proto": "x"}, {"otras": "x"}, {"accion": "aceptar"}, {"quien": None}):\n',
                '            a = v.extraer(self.de(**{**{"accion": "pendiente"}, **mas}) if "accion" not in mas else\n',
                '                          alerta("100571", data={**self.de()["data"], "argus_accion": "aceptar"}), 12)\n',
                '            self.assertNotIn("ddos", a, mas)\n',
                '            t = v.mensaje(a, self.cfg["textos"], 600)\n',
                '            self.assertIsNone(v.IP.search(t.replace(a["primera"], "")), mas)\n',
                '            self.assertNotIn("@everyone", t)\n',
                '\n',
                '    def test_otra_regla_no_lleva_ip_aunque_traiga_los_campos(self):\n',
                '        a = v.extraer(alerta("100513", data=self.de()["data"]), 12)\n',
                '        self.assertNotIn("ddos", a)\n',
                '\n',
                '    def test_cabe_y_sobrevive_a_un_reinicio(self):\n',
                '        self.rx.respuestas = [(503, {})]\n',
                '        s = self.servicio(); s.vuelta()\n',
                '        self.escribe(self.de(ip="255.255.255.255", horas="|".join(str(h) for h in range(0, 24, 2)), pps="99999999999", otras="99999", maquina="m" * 64))\n',
                '        s.vuelta(); self.t += 5; self.servicio().vuelta()\n',
                '        self.assertEqual(len(self.rx.recibido), 2)\n',
                '        self.assertLess(len(self.textos()[1]), 2000)\n',
                '        self.assertIn("revisar 255.255.255.255", self.textos()[1])\n',
                '\n',
                '    def test_los_campos_son_los_del_decodificador(self):\n',
                '        with open(os.path.join(REPO, "provisioning", "wazuh", "argus", "decoders", "argus_decoders.xml"), encoding="utf-8") as f:\n',
                '            orden = re.search(r\'"argus-ddos-campos">.*?<order>(.*?)</order>\', f.read(), re.S)[1]\n',
                '        self.assertEqual(set(orden.split(",")), set(self.de()["data"]))\n',
                '\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_aviso_ddos.py 1')
    if not os.path.exists('.git') or not os.path.exists('Vagrantfile'):
        sys.exit('NO: esto no es la raiz del repo')
    listos = []
    for ruta, (partida, llegada, trozos) in PASOS[sys.argv[1]].items():
        if partida is None:
            if os.path.exists(ruta):
                sys.exit('NO: ya existe %s (nada escrito)' % ruta)
            lineas = []
        else:
            with open(ruta, 'rb') as f:
                datos = f.read()
            if sha(datos) != partida:
                sys.exit('NO: %s no es el de partida: %s (nada escrito)' % (ruta, sha(datos)))
            lineas = datos.decode('utf-8').splitlines(True)
        if llegada is None:
            listos.append((ruta, None))
            continue
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        if salida is None:
            os.remove(ruta)
            print('BORRADO %s' % ruta)
            continue
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
