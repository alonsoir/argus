#!/usr/bin/env python3
# d373_aviso_destino.py - DAY373 (AVISO-DESTINO-D373). En la raiz del repo, rama fix/d373-aviso-destino, sobre main (bd76461e):
#   python3 scripts/etcd_ha/d373_aviso_destino.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'provisioning/vigilancia/argus-aviso.service': (
            '702bf7e2ccf6e1c0a028cb4386ea695daed5eb97119c644634b1d5db66e067e1',
            '0826b5e7301507985a7d479f42ee3708d6d9fefd69db8ddb0b9506493814946f', [
            (21, 21, [
                '# [AVISO-DESTINO-D373] solo lleva \xabdiscord\xbb o el motivo: lo lee el cartel de entrada\n',
                'RuntimeDirectory=argus-aviso\n',
                'RuntimeDirectoryMode=0755\n',
            ]),
        ]),
        'provisioning/vigilancia/aviso.json': (
            '423429e60dc1d4fbb41eda989770d6f16468878962aa355babd70313a8b8ec42',
            '9837e11507f62b440b01c2387bf2a3fb2ba8c52b126f3c8ca477d023b2741b17', [
            (10, 10, [
                '  "_sin_destino_cada_h": "Entero en [1, 168]. Horas entre dos avisos de que los avisos no le llegan a nadie. El primero sale al momento.",\n',
                '  "sin_destino_cada_h": 24,\n',
            ]),
            (77, 77, [
                '    },\n',
                '    "100581": {\n',
                '      "componente": "argus-aviso",\n',
                '      "que": "Los avisos urgentes de aRGus no le est\xe1n llegando a nadie: falta el webhook de Discord, ya no existe o no se puede llegar a \xe9l.",\n',
                '      "protegido": "aRGus sigue vigilando, pero si pasa algo grave no te vas a enterar por aqu\xed.",\n',
                '      "hacer": "En la m\xe1quina del wazuh-manager: sudo argus-aviso-webhook poner."\n',
                '    },\n',
                '    "100582": {\n',
                '      "componente": "argus-aviso",\n',
                '      "que": "Alguien ha borrado o cambiado el fichero que dice a d\xf3nde van los avisos urgentes.",\n',
                '      "protegido": "aRGus sigue vigilando, pero los avisos pueden no llegar o llegar a otro sitio.",\n',
                '      "hacer": "Si no has sido t\xfa, tr\xe1talo como una intrusi\xf3n. En la m\xe1quina del wazuh-manager: sudo journalctl _COMM=sudo dice qui\xe9n ha entrado."\n',
            ]),
        ]),
        'provisioning/wazuh/argus/decoders/argus_decoders.xml': (
            'e51aeeb183cc33dda28283e9190aa1de70be201e8a2cec43c6293437af7bf753',
            '4241dd0b4b80bb627cfd68c75c89e8d283cb3c38de4ec113f7edf9f019df1e74', [
            (10, 10, [
                '  - argus-aviso: los avisos urgentes no le llegan a nadie, o han tocado su webhook (el manager lee su propio journal) [AVISO-DESTINO-D373].\n',
            ]),
            (48, 48, [
                '\n',
                '<decoder name="argus-aviso">\n',
                '  <program_name>^argus-aviso$</program_name>\n',
                '</decoder>\n',
                '\n',
                '<decoder name="argus-aviso-campos">\n',
                '  <parent>argus-aviso</parent>\n',
                '  <regex>AVISO-DESTINO\\p estado=(\\S+) motivo=(\\S+)</regex>\n',
                '  <order>argus_estado,argus_motivo</order>\n',
                '</decoder>\n',
            ]),
        ]),
        'provisioning/wazuh/argus/rules/argus_rules.xml': (
            '50a2b7bd650fe48013a114140d667d7654e0c526e3a1b6a8901fc3572ca8ec29',
            '17b0dde03c61bbe1755092b12be32281dfe9e3787e33ddbd5955faef7f4cfc4a', [
            (176, 176, [
                '\n',
                '<group name="argus,aviso,">\n',
                '  <!-- [AVISO-DESTINO-D373] argus-aviso dice de s\xed mismo que no tiene a qui\xe9n avisar, o que le han tocado el webhook -->\n',
                '  <rule id="100580" level="0">\n',
                '    <decoded_as>argus-aviso</decoded_as>\n',
                '    <description>aRGus aviso: l\xednea sin alerta</description>\n',
                '  </rule>\n',
                '  <rule id="100581" level="12">\n',
                '    <if_sid>100580</if_sid>\n',
                '    <field name="argus_estado">^sin_destino$</field>\n',
                '    <description>aRGus aviso: los avisos urgentes no le llegan a nadie ($(argus_motivo))</description>\n',
                '  </rule>\n',
                '  <rule id="100582" level="14">\n',
                '    <if_sid>100580</if_sid>\n',
                '    <field name="argus_estado">^webhook_tocado$</field>\n',
                '    <description>aRGus aviso: han $(argus_motivo) el webhook de los avisos urgentes</description>\n',
                '  </rule>\n',
                '</group>\n',
            ]),
        ]),
        'provisioning/wazuh/argus/tests/casos_reglas.tsv': (
            '3bc51befcebd7e895522348da7df3f91e40b0885f838d0109f18a6949687ae80',
            '81fcb185ff8dafbfbd130f575f61bdb8a3f922d770e2d1b5229baba6a9c0b7db', [
            (45, 45, [
                'aviso_sin_destino\t100581\t12\tDec 31 12:00:00 wazuh argus-aviso[900]: [AVISO-DESTINO] estado=sin_destino motivo=ausente detalle=ninguno msg="los avisos urgentes no le llegan a nadie: sudo argus-aviso-webhook poner"\n',
                'aviso_rechazado\t100581\t12\tDec 31 12:00:00 wazuh argus-aviso[900]: [AVISO-DESTINO] estado=sin_destino motivo=rechazado detalle=http_404 msg="los avisos urgentes no le llegan a nadie: sudo argus-aviso-webhook poner"\n',
                'aviso_webhook_borrado\t100582\t14\tDec 31 12:00:00 wazuh argus-aviso[900]: [AVISO-DESTINO] estado=webhook_tocado motivo=borrado\n',
                'aviso_recuperado_sin_alerta\t100580\t0\tDec 31 12:00:00 wazuh argus-aviso[900]: [AVISO-DESTINO] estado=recuperado motivo=no_llega\n',
                'aviso_otra_linea_sin_alerta\t100580\t0\tDec 31 12:00:00 wazuh argus-aviso[900]: [AVISO-ESTADO] destino=ninguno pendientes=0 posicion=10\n',
            ]),
        ]),
        'scripts/vigilancia/argus_aviso.py': (
            '105e3ce3a3a718f0aecbfff6fddf255095d8dfd35e9331558e786adef86f112e',
            '80c5b7bbe04db49a4971e05a66fe1d0e3b8248e63af77ec5fea0f3e89f188d3e', [
            (25, 25, [
                'Sin destino [AVISO-DESTINO-D373]: que los avisos no le llegan a nadie se tiene que notar. Cada hora se pregunta a Discord si el\n',
                'webhook sigue vivo (un GET, sin mandar nada). Motivos: ausente, ilegible, formato, rechazado (borrado en Discord) y no_llega (una hora\n',
                'sin poder enviar). Se dice al momento y cada sin_destino_cada_h horas: una l\xednea que Wazuh convierte en alerta (regla 100581) y\n',
                '$RUNTIME_DIRECTORY/destino, que lee el cartel de entrada de la m\xe1quina (/etc/update-motd.d/90-argus-aviso).\n',
                'Si borran o cambian el fichero del webhook, sale un \xfaltimo mensaje por el que hab\xeda (decisi\xf3n de Alonso DAY373) y otra alerta (100582).\n',
                '\n',
            ]),
            (33, 33, [
                '  sin_destino_cada_h  entero en [1, 168]: horas entre dos avisos de que no hay destino  defecto 24\n',
            ]),
            (39, 39, [
                '  [AVISO-DESTINO] estado=sin_destino|webhook_tocado|recuperado motivo=..\n',
            ]),
            (62, 63, [
                'CAMPOS = {"nivel_min": (12, 1, 16), "ventana_s": (600, 60, 86400), "periodo_s": (5, 1, 60), "limite_s": (10, 1, 60),\n',
                '          "sin_destino_cada_h": (24, 1, 168)}\n',
            ]),
            (70, 70, [
                'FICHERO_WEBHOOK = "/etc/argus-vigilancia/discord.webhook"\n',
                'RECHAZOS = ("http_401", "http_403", "http_404")  # Discord contesta que ese webhook ya no existe\n',
            ]),
            (198, 198, [
                'def comprobar(camino, limite_s, conexion=conectar):\n',
                '    """(vivo, detalle): si el webhook existe, sin mandar nada."""\n',
                '    c = None\n',
                '    try:\n',
                '        c = conexion(limite_s)\n',
                '        c.request("GET", camino, headers={"User-Agent": "DiscordBot (https://github.com/alonsoir/argus, 1)"})\n',
                '        r = c.getresponse()\n',
                '        r.read(65536)\n',
                '        return 200 <= r.status < 300, f"http_{r.status}"\n',
                '    except (OSError, http.client.HTTPException) as e:\n',
                '        return False, type(e).__name__\n',
                '    finally:\n',
                '        if c is not None:\n',
                '            c.close()\n',
                '\n',
                '\n',
            ]),
            (395, 396, [
                '    def __init__(self, cfg, camino, directorio, alertas=ALERTAS, log=escribir, envio=enviar, reloj=time.time,\n',
                '                 motivo="ausente", comprueba=comprobar, fichero=FICHERO_WEBHOOK, publico=None):\n',
            ]),
            (401, 401, [
                '        self.motivo, self.comprueba, self.fichero, self.publico = motivo, comprueba, fichero, publico\n',
                '        self.visto = self._huella() if camino else None\n',
                '        self.escrito = None\n',
                '        d = self.e.get("destino")\n',
                '        if not isinstance(d, dict) or set(d) != {"falla", "detalle", "motivo", "dicho"}:\n',
                '            self.e["destino"] = {"falla": None, "detalle": "", "motivo": None, "dicho": 0}\n',
                '\n',
                '    # \u2500\u2500 sin destino [AVISO-DESTINO-D373] \u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\u2500\n',
                '    def _huella(self):\n',
                '        """Qu\xe9 fichero de webhook hay: "" si no est\xe1; None si no se puede saber."""\n',
                '        try:\n',
                '            s = os.stat(self.fichero)\n',
                '            return f"{s.st_ino} {s.st_mtime_ns}"\n',
                '        except FileNotFoundError:\n',
                '            return ""\n',
                '        except OSError:\n',
                '            return None\n',
                '\n',
                '    def vigilar_webhook(self):\n',
                '        """Tambi\xe9n al parar: quien lo borra suele reiniciar el servicio despu\xe9s. Se dice una vez, por el webhook que hab\xeda."""\n',
                '        ahora = self._huella() if self.visto else None\n',
                '        if ahora is None or ahora == self.visto:\n',
                '            return\n',
                '        que, self.visto = ("borrado" if ahora == "" else "cambiado"), None\n',
                '        self.log(linea("AVISO-DESTINO", estado="webhook_tocado", motivo=que))\n',
                '        texto = (f"\U0001f6a8 **aRGus: han {que} el webhook de este canal**\\n"\n',
                '                 f"**Qu\xe9 pasa:** alguien ha {que} el fichero que dice a d\xf3nde van los avisos urgentes. "\n',
                '                 + ("Este es el \xfaltimo mensaje que llega." if que == "borrado" else "Desde ahora van a otro sitio, no a este canal.") +\n',
                '                 "\\n**Si has sido t\xfa,** no hay nada que hacer.\\n**Si no,** alguien con permisos de administrador quiere que no te "\n',
                '                 "enteres de lo que venga despu\xe9s. En la m\xe1quina del wazuh-manager:\\n```\\nsudo journalctl _COMM=sudo --since -1h\\n```\\n"\n',
                '                 "dice qui\xe9n ha entrado y qu\xe9 ha ejecutado. Hora: "\n',
                '                 + time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(self.reloj())))\n',
                '        estado, _, detalle = self.envio(self.camino, texto, self.cfg["limite_s"])\n',
                '        self.log(linea("AVISO", regla="webhook_tocado", resultado=estado if estado == "enviado" else "no_enviado", detalle=detalle))\n',
                '\n',
                '    def _probado(self, bien, detalle):\n',
                '        d = self.e["destino"]\n',
                '        d["falla"], d["detalle"] = (None, "") if bien else (d["falla"] if d["falla"] is not None else self.reloj(), detalle)\n',
                '\n',
                '    def mirar_destino(self):\n',
                '        d, ahora = self.e["destino"], self.reloj()\n',
                '        if d["falla"] is not None and d["falla"] > ahora:  # el reloj ha ido hacia atr\xe1s\n',
                '            d["falla"] = ahora\n',
                '        if self.camino is None:\n',
                '            motivo = self.motivo or "ausente"\n',
                '        elif d["falla"] is None:\n',
                '            motivo = None\n',
                '        elif d["detalle"] in RECHAZOS:\n',
                '            motivo = "rechazado"\n',
                '        else:\n',
                '            motivo = "no_llega" if ahora - d["falla"] >= 3600 else None\n',
                '        if motivo and (motivo != d["motivo"] or not 0 <= ahora - d["dicho"] < 3600 * self.cfg["sin_destino_cada_h"]):\n',
                '            self.log(linea("AVISO-DESTINO", estado="sin_destino", motivo=motivo, detalle=d["detalle"] or "ninguno",\n',
                '                           msg="los avisos urgentes no le llegan a nadie: sudo argus-aviso-webhook poner"))\n',
                '            d["dicho"] = ahora\n',
                '        elif d["motivo"] and not motivo:\n',
                '            self.log(linea("AVISO-DESTINO", estado="recuperado", motivo=d["motivo"]))\n',
                '        d["motivo"] = motivo\n',
                '        if self.publico and self.escrito != (motivo or "discord"):\n',
                '            try:\n',
                '                with open(self.publico + ".nuevo", "w", encoding="ascii") as f:\n',
                '                    f.write((motivo or "discord") + "\\n")\n',
                '                os.chmod(self.publico + ".nuevo", 0o644)\n',
                '                os.replace(self.publico + ".nuevo", self.publico)\n',
                '                self.escrito = motivo or "discord"\n',
                '            except OSError as ex:\n',
                '                self.log(linea("AVISO-ERROR", motivo="destino", detalle=type(ex).__name__))\n',
            ]),
            (503, 503, [
                '            self._probado(estado != "reintento", detalle)  # un 400 tambi\xe9n viene de un webhook vivo\n',
            ]),
            (531, 531, [
                '        self.vigilar_webhook()\n',
            ]),
            (532, 532, [
                '        ahora = self.reloj()\n',
                '        toca = self.ultimo_estado is None or not 0 <= ahora - self.ultimo_estado < ESTADO_S\n',
                '        if toca and self.camino:\n',
                '            self._probado(*self.comprueba(self.camino, self.cfg["limite_s"]))\n',
                '        self.mirar_destino()\n',
            ]),
            (533, 535, [
                '        if toca:\n',
            ]),
            (563, 567, [
                '    publico = os.environ.get("RUNTIME_DIRECTORY")\n',
                '    s = Servicio(cfg, camino, os.environ.get("STATE_DIRECTORY", "/var/lib/argus-aviso"), motivo=motivo,\n',
                '                 publico=os.path.join(publico, "destino") if publico else None)\n',
                '    try:\n',
                '        while True:\n',
                '            s.vuelta()\n',
                '            time.sleep(cfg["periodo_s"])\n',
                '    finally:\n',
                '        s.vigilar_webhook()\n',
            ]),
        ]),
        'scripts/vigilancia/argus_aviso_instalar.sh': (
            '446260a4b82a67493511b77713c7e78474c03c19e0b6edb213c7db8d84b088bb',
            '12a71ed3127266d1372ee2e2128a9037f40cfb37ebaa5666b82263e75e3522a9', [
            (7, 7, [
                '#   scripts/vigilancia/argus_aviso_webhook.sh    -> /usr/local/sbin/argus-aviso-webhook   (poner | prueba | quitar)\n',
                '#   provisioning/vigilancia/90-argus-aviso       -> /etc/update-motd.d/90-argus-aviso     (cartel si no hay a qui\xe9n avisar)\n',
            ]),
            (18, 18, [
                'ORDEN=/usr/local/sbin/argus-aviso-webhook\n',
                'CARTEL=/etc/update-motd.d/90-argus-aviso\n',
            ]),
            (24, 25, [
                'for f in scripts/vigilancia/argus_aviso.py provisioning/vigilancia/aviso.json provisioning/vigilancia/argus-aviso.service \\\n',
                '         scripts/vigilancia/argus_aviso_webhook.sh provisioning/vigilancia/90-argus-aviso; do\n',
            ]),
            (53, 53, [
                'poner "$RAIZ/scripts/vigilancia/argus_aviso_webhook.sh" "$ORDEN" 0755\n',
                'poner "$RAIZ/provisioning/vigilancia/90-argus-aviso" "$CARTEL" 0755\n',
            ]),
            (55, 56, [
                '  rm -rf "$BK"; log "OK: sin cambios y en marcha"; sh "$CARTEL"; exit 0\n',
            ]),
            (76, 76, [
                'sh "$CARTEL"  # [AVISO-DESTINO-D373] lo \xfaltimo que se lee al instalar\n',
                'exit 0\n',
            ]),
        ]),
        'scripts/vigilancia/argus_aviso_webhook.sh': (
            '30a5fbdeef1b8e28d976717f42cf85a91218bc184043b6b9878b24f45faf88f1',
            'd5429657dcd41dc498b694c8d80e7bde3b4c181bdfdfab0ed1992d983233168c', [
            (2, 3, [
                '# Instalado como /usr/local/sbin/argus-aviso-webhook. Se ejecuta EN la VM wazuh como root (make aviso-webhook | aviso-prueba | aviso-webhook-quitar desde el Mac):\n',
            ]),
            (7, 7, [
                '# Al cambiarlo o quitarlo sale un \xfaltimo mensaje por el que hab\xeda [AVISO-DESTINO-D373].\n',
            ]),
            (26, 27, [
                '  echo "[AVISO-WEBHOOK] puesto. Compru\xe9balo con: sudo argus-aviso-webhook prueba   (en el lab, make aviso-prueba)";;\n',
            ]),
        ]),
        'scripts/vigilancia/test_argus_aviso.py': (
            'ac27f5375f716a536c9e595511f30c9cacb2c02a47472af633a438e4032ba907',
            'f9b7b63106caca05bf6b6164a2fd0caaa39320d534fb282de3291739710e2d92', [
            (47, 48, [
                '        self.recibido, self.respuestas, self.preguntas, self.vivo = [], [], [], 200\n',
            ]),
            (50, 50, [
                '            def do_GET(self):\n',
                '                yo.preguntas.append(self.path)\n',
                '                self.send_response(yo.vivo)\n',
                '                self.send_header("Content-Length", "2")\n',
                '                self.end_headers()\n',
                '                self.wfile.write(b"{}")\n',
                '\n',
            ]),
            (72, 72, [
                '\n',
                '    def comprueba(self, camino, limite_s):\n',
                '        return v.comprobar(camino, limite_s, self.conexion)\n',
            ]),
            (93, 94, [
                '        s = v.Servicio(self.cfg, camino, self.estado, self.alertas, self.log.append, self.rx.envio, lambda: self.t,\n',
                '                       comprueba=self.rx.comprueba, fichero=os.path.join(self.dir, "webhook"), publico=os.path.join(self.dir, "destino"))\n',
            ]),
            (289, 289, [
                '\n',
                '\n',
                'class Destino(Base):\n',
                '    """[AVISO-DESTINO-D373] que los avisos no le lleguen a nadie se nota."""\n',
                '    def dichos(self, estado="sin_destino"):\n',
                '        return [re.search(r"motivo=(\\w+)", l)[1] for l in self.log if l.startswith(f"[AVISO-DESTINO] estado={estado} ")]\n',
                '\n',
                '    def publico(self):\n',
                '        with open(os.path.join(self.dir, "destino"), encoding="ascii") as f:\n',
                '            return f.read()\n',
                '\n',
                '    def pon(self, texto="x"):\n',
                '        r = os.path.join(self.dir, "webhook")\n',
                '        with open(r + ".n", "w", encoding="ascii") as f:\n',
                '            f.write(texto)\n',
                '        os.replace(r + ".n", r)\n',
                '\n',
                '    def test_sin_webhook_al_momento_y_cada_24_horas_tambien_tras_reiniciar(self):\n',
                '        s, n = self.servicio(None), []\n',
                '        for h in (0, 1, 23.9, 24, 47, 48):\n',
                '            self.t = 1000000.0 + 3600 * h\n',
                '            (self.servicio(None) if h == 1 else s).vuelta()\n',
                '            n.append(len(self.dichos()))\n',
                '        self.assertEqual(n, [1, 1, 1, 2, 2, 3])\n',
                '        self.assertEqual(self.publico(), "ausente\\n")\n',
                '        self.assertEqual(self.rx.preguntas, [])\n',
                '\n',
                '    def test_borrado_en_discord_se_nota_sin_que_haya_ninguna_alerta(self):\n',
                '        s = self.servicio(); s.vuelta()\n',
                '        self.assertEqual((self.dichos(), self.publico()), ([], "discord\\n"))\n',
                '        self.rx.vivo = 404\n',
                '        self.t += 3599; s.vuelta()\n',
                '        self.assertEqual(self.dichos(), [])\n',
                '        self.t += 1; s.vuelta()\n',
                '        self.assertEqual((self.dichos(), self.publico()), (["rechazado"], "rechazado\\n"))\n',
                '        self.assertEqual((self.rx.recibido, self.rx.preguntas), ([], [CAMINO, CAMINO]))\n',
                '        self.rx.vivo = 200; self.t += 3600; s.vuelta()\n',
                '        self.assertEqual((self.dichos("recuperado"), self.publico()), (["rechazado"], "discord\\n"))\n',
                '\n',
                '    def test_rechazado_al_enviar(self):\n',
                '        s = self.servicio(); s.vuelta()\n',
                '        self.rx.respuestas = [(404, {})]\n',
                '        self.escribe(alerta()); s.vuelta()\n',
                '        self.assertEqual(self.dichos(), ["rechazado"])\n',
                '\n',
                '    def test_sin_red_se_dice_a_la_hora_no_antes(self):\n',
                '        s = self.servicio(); s.vuelta()\n',
                '        s.envio = lambda *_: ("reintento", 0, "TimeoutError"); s.comprueba = lambda *_: (False, "TimeoutError")\n',
                '        self.escribe(alerta())\n',
                '        for _ in range(12):\n',
                '            s.vuelta(); self.t += 299\n',
                '        self.assertEqual(self.dichos(), [])\n',
                '        self.t += 60; s.vuelta()\n',
                '        self.assertEqual(self.dichos(), ["no_llega"])\n',
                '\n',
                '    def test_si_lo_borran_sale_un_ultimo_mensaje_y_solo_uno(self):\n',
                '        self.pon(); s = self.servicio(); s.vuelta()\n',
                '        os.unlink(os.path.join(self.dir, "webhook"))\n',
                '        s.vuelta(); s.vuelta(); s.vigilar_webhook()\n',
                '        t, = self.textos()\n',
                '        for x in ("han borrado el webhook", "\xfaltimo mensaje", "Si has sido t\xfa", "sudo journalctl _COMM=sudo", "UTC"):\n',
                '            self.assertIn(x, t)\n',
                '        self.assertEqual(self.dichos("webhook_tocado"), ["borrado"])\n',
                '        self.assertNotIn(FICHA, "\\n".join(self.log) + t)\n',
                '\n',
                '    def test_si_lo_cambian_se_entera_el_canal_de_antes(self):\n',
                '        self.pon(); s = self.servicio(); s.vuelta()\n',
                '        self.pon("otro")\n',
                '        s.vigilar_webhook()  # como al parar el servicio\n',
                '        self.assertIn("van a otro sitio", self.textos()[0])\n',
                '        self.assertEqual([c for c, _ in self.rx.recibido], [CAMINO + "?wait=true"])\n',
                '        self.assertEqual(self.dichos("webhook_tocado"), ["cambiado"])\n',
                '\n',
                '    def test_sin_tocarlo_no_dice_nada_al_parar(self):\n',
                '        self.pon(); s = self.servicio(); s.vuelta(); s.vigilar_webhook()\n',
                '        self.servicio(None).vigilar_webhook()\n',
                '        self.assertEqual(self.textos(), [])\n',
                '\n',
                '    def test_estado_de_la_version_anterior(self):\n',
                '        self.servicio().vuelta()\n',
                '        r = os.path.join(self.estado, "estado.json")\n',
                '        with open(r, encoding="utf-8") as f:\n',
                '            e = json.load(f)\n',
                '        del e["destino"]\n',
                '        with open(r, "w", encoding="utf-8") as f:\n',
                '            json.dump(e, f)\n',
                '        self.servicio(None).vuelta()\n',
                '        self.assertEqual(self.dichos(), ["ausente"])\n',
                '        self.assertFalse(any("AVISO-ERROR" in l for l in self.log))\n',
                '\n',
                '    def test_el_cartel(self):\n',
                '        import subprocess\n',
                '        c = os.path.join(REPO, "provisioning", "vigilancia", "90-argus-aviso")\n',
                '        for escrito, texto in (("discord", None), ("ausente", "no hay webhook"), ("rechazado", "ya no existe"), ("no_llega", "m\xe1s de una hora"),\n',
                '                               ("formato", "no vale"), (None, "no est\xe1 en marcha")):\n',
                '            r = os.path.join(self.dir, "d")\n',
                '            if escrito is None:\n',
                '                os.unlink(r)\n',
                '            else:\n',
                '                with open(r, "w", encoding="ascii") as f:\n',
                '                    f.write(escrito + "\\n")\n',
                '            p = subprocess.run(["sh", c], env={"PATH": "/usr/bin:/bin", "ARGUS_AVISO_DESTINO": r}, capture_output=True, check=True)\n',
                '            s = p.stdout.decode()\n',
                '            self.assertEqual("NO LE LLEGAN A NADIE" in s, texto is not None, escrito)\n',
                '            self.assertIn(texto or "", s)\n',
            ]),
        ]),
        'scripts/vigilancia/test_aviso_vm.sh': (
            '75a0d809af3e32f5e367c8b638463cea76dac766e886827a3d40f7a753493003',
            '9765ad65865a8b5a602430c40ad9f854589fd16e88742fcb9acfd971aeb3ab1f', [
            (5, 5, [
                '#   V6 sin webhook: el cartel de entrada lo dice, la alerta 100581 est\xe1 en alerts.json y argus-aviso-webhook es la del repo\n',
            ]),
            (36, 36, [
                '# [AVISO-DESTINO-D373] parado a la fuerza antes de apartarlo: si no, mandar\xeda a Discord que lo han borrado\n',
                'systemctl kill -s KILL "$U"\n',
            ]),
            (38, 38, [
                'RAIZ=${VIGILANCIA_RAIZ:-/vagrant}\n',
                'MARCA_T=$(stat -c %s "$A"); MARCA_I=$(stat -c %i "$A")\n',
                'python3 -I - "$E" <<\'PY\'\n',
                '# que vuelva a decirlo en esta corrida, aunque lo haya dicho hace menos de 24 h\n',
                'import json, os, sys\n',
                'try:\n',
                '    e = json.load(open(sys.argv[1]))\n',
                'except (OSError, ValueError):\n',
                '    sys.exit(0)\n',
                'e.pop("destino", None)\n',
                'st = os.stat(sys.argv[1])\n',
                'with open(sys.argv[1] + ".t", "w") as f:\n',
                '    json.dump(e, f)\n',
                'os.chown(sys.argv[1] + ".t", st.st_uid, st.st_gid)\n',
                'os.chmod(sys.argv[1] + ".t", st.st_mode & 0o777)\n',
                'os.replace(sys.argv[1] + ".t", sys.argv[1])\n',
                'PY\n',
            ]),
            (47, 47, [
                '\n',
                'C=$(run-parts /etc/update-motd.d 2>/dev/null)\n',
                'if grep -q \'NO LE LLEGAN A NADIE\' <<< "$C" && grep -q \'no hay webhook de Discord\' <<< "$C"; then pasa "V6 el cartel de entrada lo dice"\n',
                'else mal "V6 el cartel: $C"; fi\n',
                'if cmp -s "$RAIZ/scripts/vigilancia/argus_aviso_webhook.sh" /usr/local/sbin/argus-aviso-webhook && [ "$(stat -c \'%U %a\' /usr/local/sbin/argus-aviso-webhook)" = "root 755" ]; then\n',
                '  pasa "V6 argus-aviso-webhook es la del repo, de root"\n',
                'else mal "V6 /usr/local/sbin/argus-aviso-webhook no es la del repo"; fi\n',
                'L=""\n',
                'for _ in $(seq 1 30); do\n',
                '  [ "$(stat -c %i "$A")" = "$MARCA_I" ] || MARCA_T=0  # medianoche: alerts.json es otro\n',
                '  L=$(tail -c +$((MARCA_T + 1)) "$A" | grep -m 1 \'"id":"100581"\') && break\n',
                '  sleep 1\n',
                'done\n',
                'if [ -n "$L" ]; then pasa "V6 la alerta 100581 est\xe1 en el manager"; else mal "V6 la alerta 100581 no llega a alerts.json en 30 s"; fi\n',
            ]),
        ]),
        'provisioning/vigilancia/90-argus-aviso': (
            None,
            '956952338ad008bd555078fe492e915e56b133196daf5d7b9fc1d456beef605a', [
            (0, 0, [
                '#!/bin/sh\n',
                '# provisioning/vigilancia/90-argus-aviso \u2014 [AVISO-DESTINO-D373] cartel al entrar en la m\xe1quina del wazuh-manager si los avisos\n',
                '# urgentes de aRGus no le llegan a nadie. Va a /etc/update-motd.d/ (argus_aviso_instalar.sh). Con todo bien, no dice nada.\n',
                'D=${ARGUS_AVISO_DESTINO:-/run/argus-aviso/destino}\n',
                'M=$(head -c 32 "$D" 2>/dev/null)\n',
                'case "$M" in\n',
                '  discord) exit 0;;\n',
                '  ausente) M="no hay webhook de Discord";;\n',
                '  formato|ilegible) M="el fichero del webhook no vale";;\n',
                '  rechazado) M="Discord dice que el webhook ya no existe";;\n',
                '  no_llega) M="hace m\xe1s de una hora que no se llega a Discord";;\n',
                '  *) M="argus-aviso no est\xe1 en marcha";;\n',
                'esac\n',
                "printf '\\n  \\033[1;41;97m  LOS AVISOS URGENTES DE aRGus NO LE LLEGAN A NADIE  \\033[0m\\n'\n",
                'printf \'  Motivo: %s.\\n  Si pasa algo grave, nadie se va a enterar. Para arreglarlo:\\n\\n\' "$M"\n',
                "printf '    sudo argus-aviso-webhook poner\\n    sudo argus-aviso-webhook prueba\\n\\n'\n",
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_aviso_destino.py 1')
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
