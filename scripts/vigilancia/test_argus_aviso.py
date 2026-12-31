#!/usr/bin/env python3
"""scripts/vigilancia/test_argus_aviso.py — [AVISO-ADMIN-D367] tests de argus_aviso.py (unittest, biblioteca estándar).

El «Discord» es un receptor HTTP falso en 127.0.0.1: nada sale de la máquina. Configuración, forma del webhook, qué sale y
qué no sale en un mensaje (ni IP, ni descripción, ni full_log, ni el webhook en el log), respuestas de Discord, reintentos,
agrupación, reinicio sin pérdida y cambio de fichero de Wazuh a medianoche.
Uso: python3 -I scripts/vigilancia/test_argus_aviso.py   (make test-vigilancia-aviso, en la VM wazuh)
"""
import contextlib
import datetime
import gzip
import http.client
import http.server
import io
import json
import os
import re
import sys
import tempfile
import threading
import unittest
import xml.etree.ElementTree as ET

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(AQUI, "..", "..")
sys.path.insert(0, AQUI)
sys.dont_write_bytecode = True
import argus_aviso as v  # noqa: E402

JSON_REPO = os.path.join(REPO, "provisioning", "vigilancia", "aviso.json")
FICHA = "tokenFalso_" + "x" * 57
CAMINO = "/api/webhooks/123456789012345678/" + FICHA


def alerta(regla="100551", nivel=12, maquina="defender", seg=0, **mas):
    a = {"timestamp": f"2026-12-24T11:06:{seg:02d}.123+0100", "rule": {"id": regla, "level": nivel,
         "description": "origen protegido 192.168.100.20 falsificado hacia 192.168.100.1"},
         "agent": {"id": "001", "name": maquina, "ip": "192.168.100.1"}, "full_log": "SRC=192.168.100.20 secreto-del-log"}
    a.update(mas)
    return a


class Receptor:
    """Discord falso: responde lo que diga `respuestas` (codigo, cabeceras) y guarda lo recibido."""

    def __init__(self):
        yo = self
        self.recibido, self.respuestas, self.preguntas, self.vivo = [], [], [], 200

        class M(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                yo.preguntas.append(self.path)
                self.send_response(yo.vivo)
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"{}")

            def do_POST(self):
                cuerpo = self.rfile.read(int(self.headers["Content-Length"]))
                yo.recibido.append((self.path, json.loads(cuerpo)))
                codigo, cab = yo.respuestas.pop(0) if yo.respuestas else (200, {})
                self.send_response(codigo)
                for k, x in cab.items():
                    self.send_header(k, x)
                self.send_header("Content-Length", "2")
                self.end_headers()
                self.wfile.write(b"{}")

            def log_message(self, *_):
                pass
        self.s = http.server.HTTPServer(("127.0.0.1", 0), M)
        self.puerto = self.s.server_address[1]
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def conexion(self, limite_s):
        return http.client.HTTPConnection("127.0.0.1", self.puerto, timeout=limite_s)

    def envio(self, camino, texto, limite_s):
        return v.enviar(camino, texto, limite_s, self.conexion)

    def comprueba(self, camino, limite_s):
        return v.comprobar(camino, limite_s, self.conexion)

    def cerrar(self):
        self.s.shutdown()
        self.s.server_close()


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.dir = t.name
        self.estado = os.path.join(t.name, "estado")
        os.mkdir(self.estado)
        self.alertas = os.path.join(t.name, "alerts.json")
        open(self.alertas, "w").close()
        self.rx = Receptor()
        self.addCleanup(self.rx.cerrar)
        self.log, self.t = [], 1000000.0
        self.cfg, _ = v.leer_config(JSON_REPO)

    def servicio(self, camino=CAMINO):
        s = v.Servicio(self.cfg, camino, self.estado, self.alertas, self.log.append, self.rx.envio, lambda: self.t,
                       comprueba=self.rx.comprueba, fichero=os.path.join(self.dir, "webhook"), publico=os.path.join(self.dir, "destino"))
        self.addCleanup(lambda: s.lector.fh and s.lector.fh.close())
        return s

    def escribe(self, *alertas, ruta=None):
        with open(ruta or self.alertas, "a", encoding="utf-8") as f:
            for a in alertas:
                f.write((a if isinstance(a, str) else json.dumps(a)) + "\n")

    def textos(self):
        return [c["content"] for _, c in self.rx.recibido]

    def resultados(self):
        return [m.group(1) for l in self.log if l.startswith("[AVISO] ") for m in [re.search(r"resultado=(\w+)", l)]]


class Config(Base):
    def lee(self, texto):
        r = os.path.join(self.dir, "c.json")
        with open(r, "w", encoding="utf-8") as f:
            f.write(texto)
        return v.leer_config(r)

    def test_json_del_repo_entero_y_sin_avisos(self):
        cfg, lineas = v.leer_config(JSON_REPO)
        self.assertEqual([l for l in lineas if not l.startswith("[CONFIG] ")], [])
        self.assertEqual({k: cfg[k] for k in v.CAMPOS}, {k: d[0] for k, d in v.CAMPOS.items()})  # DAY308: mismo defecto

    def test_toda_regla_urgente_de_argus_tiene_su_texto(self):
        with open(os.path.join(REPO, "provisioning", "wazuh", "argus", "rules", "argus_rules.xml"), encoding="utf-8") as f:
            raiz = ET.fromstring("<r>" + f.read() + "</r>")
        urgentes = {r.get("id") for r in raiz.iter("rule") if int(r.get("level")) >= self.cfg["nivel_min"]}
        self.assertGreaterEqual(len(urgentes), 8)
        self.assertEqual(urgentes, set(self.cfg["textos"]))

    def test_valores_malos_toman_su_defecto_y_se_dicen(self):
        for malo, motivo in (("0", "rango"), ("17", "rango"), ('"12"', "tipo"), ("true", "tipo"), ("12.0", "tipo"), ("null", "tipo")):
            cfg, lineas = self.lee('{"nivel_min": %s}' % malo)
            self.assertEqual(cfg["nivel_min"], 12, malo)
            self.assertTrue(any("CONFIG-DEFAULT" in l and "campo=nivel_min" in l and "motivo=" + motivo in l for l in lineas), malo)

    def test_fichero_ausente_ilegible_o_que_no_es_un_objeto(self):
        self.assertTrue(any("motivo=ausente" in l for l in v.leer_config("/no/existe.json")[1]))
        for texto, motivo in (("{", "ilegible"), ("[1]", "formato")):
            cfg, lineas = self.lee(texto)
            self.assertEqual(cfg["ventana_s"], 600)
            self.assertIn("motivo=" + motivo, lineas[0])

    def test_texto_malo_o_con_ip_se_cambia_por_el_generico(self):
        bueno = {k: "x" for k in v.CLAVES_TEXTO}
        for malo in ({**bueno, "que": "mira 10.0.0.1"}, {**bueno, "que": "mira fe80::1"}, {**bueno, "que": ""},
                     {**bueno, "que": "x" * 401}, {"que": "x"}, 5):
            cfg, lineas = self.lee(json.dumps({"textos": {"100551": malo, "100520": bueno}}))
            self.assertEqual(list(cfg["textos"]), ["100520"], malo)
            self.assertTrue(any("campo=textos.100551" in l for l in lineas))

    def test_campo_desconocido_se_dice(self):
        self.assertTrue(any("campo=ventana" in l and "sin_uso" in l for l in self.lee('{"ventana": 5, "_doc": "x"}')[1]))


class Webhook(Base):
    def lee(self, texto):
        r = os.path.join(self.dir, "w")
        with open(r, "w", encoding="utf-8") as f:
            f.write(texto)
        return v.leer_webhook(r)

    def test_formas(self):
        self.assertEqual(self.lee("https://discord.com" + CAMINO + "\n"), (CAMINO, None))
        self.assertEqual(self.lee("ninguno"), (None, "ausente"))
        self.assertEqual(self.lee(""), (None, "ausente"))
        self.assertEqual(v.leer_webhook("/no/existe"), (None, "ausente"))
        for malo in ("http://discord.com" + CAMINO, "https://discord.com.malo.es" + CAMINO, "https://malo.es/discord.com" + CAMINO,
                     "https://u@discord.com" + CAMINO, "https://discord.com" + CAMINO + "/../x", "https://discord.com" + CAMINO + "?x=1",
                     "https://discord.com/api/webhooks/1/x", "ñ"):
            self.assertIn(self.lee(malo), ((None, "formato"), (None, "ilegible")), malo)

    def test_orden_valida_no_ensena_el_webhook(self):
        r = os.path.join(self.dir, "w")
        for texto, rc in (("https://discord.com" + CAMINO, 0), ("https://malo.es" + CAMINO, 1)):
            with open(r, "w", encoding="ascii") as f:
                f.write(texto)
            s = io.StringIO()
            with contextlib.redirect_stdout(s):
                self.assertEqual(v.main(["--valida", r]), rc)
            self.assertNotIn(FICHA, s.getvalue())


class Mensajes(Base):
    def test_lleva_lo_pedido_y_nada_mas(self):
        s = self.servicio(); s.vuelta()
        self.escribe(alerta("100564", 12, "control-1", data={"argus_comp": "etcd-server", "srcip": "192.168.100.9"}))
        s.vuelta()
        (camino, cuerpo), = self.rx.recibido
        self.assertEqual(camino, CAMINO + "?wait=true")
        self.assertEqual(cuerpo["allowed_mentions"], {"parse": []})
        t = cuerpo["content"]
        for x in ("2026-12-24 10:06:00 UTC", "control-1", "etcd-server", "Qué ha pasado", "¿Sigue protegido?", "Qué hacer"):
            self.assertIn(x, t)
        for x in ("192.168", "secreto-del-log", "falsificado hacia"):
            self.assertNotIn(x, t)
            self.assertNotIn(x, "\n".join(self.log))

    def test_datos_con_ip_o_raros_no_pasan(self):
        for maquina in ("192.168.100.1", "srv-10.0.0.1", "srv_10.0.0.1", "@everyone", "a b", "x" * 65, None, 5):
            a = v.extraer(alerta(maquina=maquina, data={"argus_comp": "10.0.0.1", "rule": "argus_x`@here"}), 12)
            self.assertEqual(a["maquina"], "sin_identificar", maquina)
            self.assertEqual((a["comp"], a["detalle"]), ("", ""))

    def test_todos_los_textos_caben_y_no_llevan_ip(self):
        for rid in list(self.cfg["textos"]) + ["999"]:
            for resumen in (False, True):
                a = {**v.extraer(alerta(rid, 15, "m" * 64, data={"rule": "argus_" + "r" * 60}), 12), "n": 99999, "resumen": resumen}
                t = v.mensaje(a, self.cfg["textos"], 86400)
                self.assertLess(len(t), 2000)
                self.assertIsNone(v.IP.search(t.replace(a["primera"], "")), t)

    def test_regla_sin_texto_sale_con_el_generico(self):
        s = self.servicio(); s.vuelta(); self.escribe(alerta("5720", 13)); s.vuelta()
        self.assertIn("regla 5720, nivel 13", self.textos()[0])
        self.assertIn("No se sabe", self.textos()[0])

    def test_por_debajo_del_nivel_no_sale(self):
        s = self.servicio(); s.vuelta(); self.escribe(alerta(nivel=11), alerta(nivel="x"), {"rule": 5}, "[]"); s.vuelta()
        self.assertEqual(self.rx.recibido, [])

    def test_linea_rota_no_para_a_las_siguientes(self):
        s = self.servicio(); s.vuelta(); self.escribe("{rota", alerta()); s.vuelta()
        self.assertEqual(len(self.rx.recibido), 1)
        self.assertTrue(any("linea_ilegible" in l for l in self.log))


class Ddos(Base):
    """[AVISO-DDOS-D372] argus-ddos: la única alerta con IP."""
    IP = "192.168.100.7"

    def de(self, accion="pendiente", seg=0, maquina="argus-defender", **mas):
        d = {"argus_accion": accion, "argus_ip": self.IP, "argus_proto": "17", "argus_quien": "alonso", "argus_horas": "22|23",
             "argus_pps": "73.0", "argus_otras": "0", "argus_resultado": "x"}
        d.update({"argus_" + k: x for k, x in mas.items()})
        return alerta("100571" if accion == "pendiente" else "100572", 12, maquina, seg, data=d)

    def manda(self, *alertas):
        s = self.servicio(); s.vuelta(); self.escribe(*alertas); s.vuelta()
        return self.textos()

    def test_pide_la_decision_con_la_orden_exacta(self):
        t, = self.manda(self.de(otras="2"))
        for x in ("hace falta que decidas", f"\n```\nsudo argus-ddos revisar {self.IP}\n```\n", "(UDP)", "de 22:00 a 23:59", "hasta 73 paquetes/s",
                  "`argus-defender`", "esperan otras 2", "se repite hasta que alguien decida"):
            self.assertIn(x, t)
        self.assertEqual(set(re.findall(r"\d+\.\d+\.\d+\.\d+", t)), {self.IP})
        self.assertNotIn("secreto-del-log", t)
        self.assertNotIn(self.IP, "\n".join(self.log))

    def test_confirma_cada_decision(self):
        a, b, c = self.manda(self.de("aceptar", 1), self.de("retirar", 2), self.de("aceptar", 3))
        for x in ("ACEPTADO", "`alonso`", "de 21:00 a 0:59 se vigila, pero no se bloquea", "¿No has sido tú?", f"sudo argus-ddos retirar {self.IP}", "10:06:01"):
            self.assertIn(x, a)
        self.assertIn("RETIRADO", b); self.assertIn("vuelve a contar", b); self.assertNotIn("```", b)
        self.assertIn("10:06:03", c)

    def test_rechazar(self):
        t, = self.manda(self.de("rechazar"))
        self.assertIn("RECHAZADO", t); self.assertIn("mañana", t)

    def test_cada_ip_y_protocolo_en_su_mensaje(self):
        self.assertEqual(len(self.manda(self.de(), self.de(ip="192.168.100.8"), self.de(proto="6"), self.de(seg=9))), 3)

    def test_un_dato_raro_no_sale(self):
        for mas in ({"ip": "192.168.100.7`"}, {"ip": "ninguna"}, {"ip": 5}, {"quien": "@everyone"}, {"horas": "24"}, {"horas": ""},
                    {"horas": "1|x"}, {"pps": "nan"}, {"pps": "-1"}, {"proto": "x"}, {"otras": "x"}, {"accion": "aceptar"}, {"quien": None}):
            a = v.extraer(self.de(**{**{"accion": "pendiente"}, **mas}) if "accion" not in mas else
                          alerta("100571", data={**self.de()["data"], "argus_accion": "aceptar"}), 12)
            self.assertNotIn("ddos", a, mas)
            t = v.mensaje(a, self.cfg["textos"], 600)
            self.assertIsNone(v.IP.search(t.replace(a["primera"], "")), mas)
            self.assertNotIn("@everyone", t)

    def test_otra_regla_no_lleva_ip_aunque_traiga_los_campos(self):
        a = v.extraer(alerta("100513", data=self.de()["data"]), 12)
        self.assertNotIn("ddos", a)

    def test_cabe_y_sobrevive_a_un_reinicio(self):
        self.rx.respuestas = [(503, {})]
        s = self.servicio(); s.vuelta()
        self.escribe(self.de(ip="255.255.255.255", horas="|".join(str(h) for h in range(0, 24, 2)), pps="99999999999", otras="99999", maquina="m" * 64))
        s.vuelta(); self.t += 5; self.servicio().vuelta()
        self.assertEqual(len(self.rx.recibido), 2)
        self.assertLess(len(self.textos()[1]), 2000)
        self.assertIn("revisar 255.255.255.255", self.textos()[1])

    def test_los_campos_son_los_del_decodificador(self):
        with open(os.path.join(REPO, "provisioning", "wazuh", "argus", "decoders", "argus_decoders.xml"), encoding="utf-8") as f:
            orden = re.search(r'"argus-ddos-campos">.*?<order>(.*?)</order>', f.read(), re.S)[1]
        self.assertEqual(set(orden.split(",")), set(self.de()["data"]))


class Destino(Base):
    """[AVISO-DESTINO-D373] que los avisos no le lleguen a nadie se nota."""
    def dichos(self, estado="sin_destino"):
        return [re.search(r"motivo=(\w+)", l)[1] for l in self.log if l.startswith(f"[AVISO-DESTINO] estado={estado} ")]

    def publico(self):
        with open(os.path.join(self.dir, "destino"), encoding="ascii") as f:
            return f.read()

    def pon(self, texto="x"):
        r = os.path.join(self.dir, "webhook")
        with open(r + ".n", "w", encoding="ascii") as f:
            f.write(texto)
        os.replace(r + ".n", r)

    def test_sin_webhook_al_momento_y_cada_24_horas_tambien_tras_reiniciar(self):
        s, n = self.servicio(None), []
        for h in (0, 1, 23.9, 24, 47, 48):
            self.t = 1000000.0 + 3600 * h
            (self.servicio(None) if h == 1 else s).vuelta()
            n.append(len(self.dichos()))
        self.assertEqual(n, [1, 1, 1, 2, 2, 3])
        self.assertEqual(self.publico(), "ausente\n")
        self.assertEqual(self.rx.preguntas, [])

    def test_borrado_en_discord_se_nota_sin_que_haya_ninguna_alerta(self):
        s = self.servicio(); s.vuelta()
        self.assertEqual((self.dichos(), self.publico()), ([], "discord\n"))
        self.rx.vivo = 404
        self.t += 3599; s.vuelta()
        self.assertEqual(self.dichos(), [])
        self.t += 1; s.vuelta()
        self.assertEqual((self.dichos(), self.publico()), (["rechazado"], "rechazado\n"))
        self.assertEqual((self.rx.recibido, self.rx.preguntas), ([], [CAMINO, CAMINO]))
        self.rx.vivo = 200; self.t += 3600; s.vuelta()
        self.assertEqual((self.dichos("recuperado"), self.publico()), (["rechazado"], "discord\n"))

    def test_rechazado_al_enviar(self):
        s = self.servicio(); s.vuelta()
        self.rx.respuestas = [(404, {})]
        self.escribe(alerta()); s.vuelta()
        self.assertEqual(self.dichos(), ["rechazado"])

    def test_sin_red_se_dice_a_la_hora_no_antes(self):
        s = self.servicio(); s.vuelta()
        s.envio = lambda *_: ("reintento", 0, "TimeoutError"); s.comprueba = lambda *_: (False, "TimeoutError")
        self.escribe(alerta())
        for _ in range(12):
            s.vuelta(); self.t += 299
        self.assertEqual(self.dichos(), [])
        self.t += 60; s.vuelta()
        self.assertEqual(self.dichos(), ["no_llega"])

    def test_si_lo_borran_sale_un_ultimo_mensaje_y_solo_uno(self):
        self.pon(); s = self.servicio(); s.vuelta()
        os.unlink(os.path.join(self.dir, "webhook"))
        s.vuelta(); s.vuelta(); s.vigilar_webhook()
        t, = self.textos()
        for x in ("han borrado el webhook", "puede ser el último mensaje", "Si has sido tú", "sudo journalctl _COMM=sudo", "UTC"):
            self.assertIn(x, t)
        self.assertEqual(self.dichos("webhook_tocado"), ["borrado"])
        self.assertEqual(self.publico(), "borrado\n")  # y el cartel de entrada, mientras no se reinicie
        self.escribe(alerta()); s.vuelta()
        self.assertEqual(len(self.textos()), 2)  # el servicio aún recuerda el webhook: por eso «puede ser»
        self.assertNotIn(FICHA, "\n".join(self.log) + t)

    def test_si_lo_cambian_se_entera_el_canal_de_antes(self):
        self.pon(); s = self.servicio(); s.vuelta()
        self.pon("otro")
        s.vigilar_webhook()  # como al parar el servicio
        self.assertIn("irán a otro sitio", self.textos()[0])
        self.assertEqual([c for c, _ in self.rx.recibido], [CAMINO + "?wait=true"])
        self.assertEqual(self.dichos("webhook_tocado"), ["cambiado"])

    def test_sin_tocarlo_no_dice_nada_al_parar(self):
        self.pon(); s = self.servicio(); s.vuelta(); s.vigilar_webhook()
        self.servicio(None).vigilar_webhook()
        self.assertEqual(self.textos(), [])

    def test_estado_de_la_version_anterior(self):
        self.servicio().vuelta()
        r = os.path.join(self.estado, "estado.json")
        with open(r, encoding="utf-8") as f:
            e = json.load(f)
        del e["destino"]
        with open(r, "w", encoding="utf-8") as f:
            json.dump(e, f)
        self.servicio(None).vuelta()
        self.assertEqual(self.dichos(), ["ausente"])
        self.assertFalse(any("AVISO-ERROR" in l for l in self.log))

    def test_el_cartel(self):
        import subprocess
        c = os.path.join(REPO, "provisioning", "vigilancia", "90-argus-aviso")
        for escrito, texto in (("discord", None), ("ausente", "no hay webhook"), ("rechazado", "ya no existe"), ("no_llega", "más de una hora"),
                               ("formato", "no vale"), ("borrado", "han borrado el fichero"), ("cambiado", "han cambiado el fichero"), (None, "no está en marcha")):
            r = os.path.join(self.dir, "d")
            if escrito is None:
                os.unlink(r)
            else:
                with open(r, "w", encoding="ascii") as f:
                    f.write(escrito + "\n")
            p = subprocess.run(["sh", c], env={"PATH": "/usr/bin:/bin", "ARGUS_AVISO_DESTINO": r}, capture_output=True, check=True)
            s = p.stdout.decode()
            self.assertEqual("NO LE LLEGAN A NADIE" in s, texto is not None and escrito not in ("borrado", "cambiado"), escrito)
            self.assertEqual("HAN TOCADO EL WEBHOOK" in s, escrito in ("borrado", "cambiado"), escrito)
            self.assertIn(texto or "", s)
            self.assertEqual(f"en esta máquina ({os.uname().nodename}, " in s, texto is not None)  # la orden solo existe aquí


class Envio(Base):
    def test_reintenta_hasta_que_discord_confirma(self):
        self.rx.respuestas = [(503, {}), (404, {})]
        s = self.servicio(); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.t += 4; s.vuelta(); self.assertEqual(len(self.rx.recibido), 1)  # antes de los 5 s, no
        self.t += 1; s.vuelta(); self.assertEqual(len(self.rx.recibido), 2)
        self.t += 9; s.vuelta(); self.assertEqual(len(self.rx.recibido), 2)  # la espera se dobla
        self.t += 1; s.vuelta(); self.assertEqual(len(self.rx.recibido), 3)
        self.assertEqual(self.resultados()[1:], ["en_cola", "reintento", "reintento", "enviado"])
        self.t += 10; s.vuelta(); self.assertEqual(len(self.rx.recibido), 3)

    def test_la_espera_no_pasa_de_300_s(self):
        self.rx.respuestas = [(500, {})] * 20
        s = self.servicio(); s.vuelta(); self.escribe(alerta())
        for _ in range(20):
            s.vuelta(); self.t += 300
        self.assertEqual(len(self.rx.recibido), 20)

    def test_429_espera_lo_que_pide_discord(self):
        self.rx.respuestas = [(429, {"Retry-After": "42.5"})]
        s = self.servicio(); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.t += 42; s.vuelta(); self.assertEqual(len(self.rx.recibido), 1)
        self.t += 1; s.vuelta(); self.assertEqual(len(self.rx.recibido), 2)

    def test_429_con_una_espera_absurda(self):
        for x in ("nan", "inf", "-1", "mañana".encode().decode("latin-1")):
            self.rx.respuestas = [(429, {"Retry-After": x})]
            estado, espera, _ = self.rx.envio(CAMINO, "x", 5)
            self.assertEqual(estado, "reintento"); self.assertTrue(0 <= espera <= 3600, x)

    def test_redireccion_no_se_sigue(self):
        self.rx.respuestas = [(302, {"Location": f"http://127.0.0.1:{self.rx.puerto}/otro"})]
        self.assertEqual(self.rx.envio(CAMINO, "x", 5)[0], "reintento")
        self.assertEqual(len(self.rx.recibido), 1)

    def test_400_se_descarta_y_se_registra(self):
        self.rx.respuestas = [(400, {})]
        s = self.servicio(); s.vuelta(); self.escribe(alerta()); s.vuelta(); self.t += 400; s.vuelta()
        self.assertEqual(len(self.rx.recibido), 1)
        self.assertIn("descartado", self.resultados())

    def test_sin_red_reintenta_y_el_log_no_lleva_el_webhook(self):
        def caido(limite_s):
            raise ConnectionRefusedError("https://discord.com" + CAMINO)
        s = self.servicio(); s.envio = lambda c, t, l: v.enviar(c, t, l, caido)
        s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.assertIn("reintento", self.resultados())
        s.envio = self.rx.envio; self.t += 5; s.vuelta()
        self.assertEqual(len(self.rx.recibido), 1)
        self.assertNotIn(FICHA, "\n".join(self.log))
        for f in os.listdir(self.estado):
            with open(os.path.join(self.estado, f), encoding="utf-8") as fh:
                self.assertNotIn(FICHA, fh.read())

    def test_sale_antes_el_mas_grave(self):
        s = self.servicio(); s.vuelta(); self.escribe(alerta("100551", 12), alerta("100565", 14)); s.vuelta()
        self.assertIn("100565", self.textos()[0]); self.assertIn("100551", self.textos()[1])

    def test_sin_webhook_se_registra_y_ponerlo_no_manda_los_antiguos(self):
        s = self.servicio(None); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.assertEqual(self.resultados(), ["inicio", "sin_destino"])
        with open(os.path.join(self.estado, "avisos.jsonl"), encoding="utf-8") as f:
            self.assertEqual([json.loads(l)["resultado"] for l in f], ["sin_destino"])
        s = self.servicio(); s.vuelta()
        self.assertEqual(self.rx.recibido, [])
        self.assertTrue(any("destino=ninguno" in l for l in self.log) and any("destino=discord" in l for l in self.log))


class Agrupar(Base):
    def test_el_primero_ya_y_los_demas_en_un_resumen(self):
        s = self.servicio(); s.vuelta(); self.escribe(*[alerta("100530", seg=i) for i in range(20)]); s.vuelta()
        self.assertEqual(len(self.rx.recibido), 1)
        self.t += 599; s.vuelta(); self.assertEqual(len(self.rx.recibido), 1)
        self.t += 1; s.vuelta(); self.assertEqual(len(self.rx.recibido), 2)
        self.assertIn("19 más", self.textos()[1])
        self.assertIn("10:06:01 UTC a 2026-12-24 10:06:19 UTC", self.textos()[1])
        self.t += 600; s.vuelta(); self.assertEqual(len(self.rx.recibido), 2)

    def test_otra_maquina_u_otra_regla_no_se_agrupan(self):
        s = self.servicio(); s.vuelta()
        self.escribe(alerta(maquina="a"), alerta(maquina="b"), alerta("100520", maquina="a")); s.vuelta()
        self.assertEqual(len(self.rx.recibido), 3)

    def test_un_dia_sin_discord_deja_un_solo_mensaje_y_no_pierde_la_cuenta(self):
        self.rx.respuestas = [(503, {})] * 100000
        s = self.servicio(); s.vuelta(); total = 0
        for _ in range(288):
            self.escribe(alerta(), alerta()); total += 2; s.vuelta(); self.t += 300
        self.assertEqual(len(s.e["cola"]), 1)
        self.rx.respuestas = []; self.rx.recibido.clear()
        self.t += 700; s.vuelta(); self.t += 700; s.vuelta()
        self.assertEqual(sum(int(re.search(r"\*\*Veces:\*\* (\d+)", t).group(1)) for t in self.textos()), total)

    def test_reloj_hacia_atras_no_bloquea(self):
        s = self.servicio(); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.t -= 100000; self.escribe(alerta()); s.vuelta()
        self.assertEqual(["aviso urgente" in t for t in self.textos()], [True, True])  # uno nuevo, no un resumen


class Lectura(Base):
    def nombre(self, dias):
        return os.path.join(self.dir, v.Lector._nombre(datetime.date.today() - datetime.timedelta(days=dias)))

    def diario(self, dias):
        """Como Wazuh: alerts.json es un enlace duro al diario."""
        r = self.nombre(dias)
        os.makedirs(os.path.dirname(r), exist_ok=True)
        os.link(self.alertas, r)
        return r

    def cambia_de_dia(self):
        os.rename(self.alertas, self.alertas + ".viejo"); open(self.alertas, "w").close(); os.unlink(self.alertas + ".viejo")

    def test_la_primera_vez_no_manda_lo_antiguo(self):
        self.escribe(alerta()); s = self.servicio(); s.vuelta()
        self.assertEqual(self.rx.recibido, [])
        self.escribe(alerta()); s.vuelta(); self.assertEqual(len(self.rx.recibido), 1)

    def test_lo_escrito_con_el_servicio_parado_sale_al_volver_y_una_vez(self):
        self.servicio().vuelta(); self.escribe(alerta())
        self.servicio().vuelta(); self.assertEqual(len(self.rx.recibido), 1)
        self.servicio().vuelta(); self.assertEqual(len(self.rx.recibido), 1)

    def test_un_aviso_pendiente_sobrevive_a_un_reinicio(self):
        self.rx.respuestas = [(503, {})]
        s = self.servicio(); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.t += 5; self.servicio().vuelta()
        self.assertEqual(len(self.rx.recibido), 2)

    def test_media_linea_se_lee_cuando_esta_entera(self):
        s = self.servicio(); s.vuelta(); l = json.dumps(alerta())
        with open(self.alertas, "a", encoding="utf-8") as f:
            f.write(l[:50]); f.flush(); s.vuelta(); self.assertEqual(self.rx.recibido, [])
            f.write(l[50:] + "\n")
        s.vuelta(); self.assertEqual(len(self.rx.recibido), 1)

    def test_medianoche_en_marcha(self):
        self.diario(0); s = self.servicio(); s.vuelta()
        self.escribe(alerta(maquina="vieja")); self.cambia_de_dia(); self.escribe(alerta(maquina="nueva"))
        s.vuelta(); s.vuelta()
        self.assertEqual(["vieja" in t for t in self.textos()], [True, False])
        self.assertFalse(any("ERROR" in l for l in self.log))

    def test_medianoche_con_el_servicio_parado_tambien_comprimido(self):
        for comprimido in (False, True):
            with self.subTest(comprimido=comprimido):
                self.setUp(); r = self.diario(1); self.servicio().vuelta()
                self.escribe(alerta(maquina="vieja")); self.cambia_de_dia(); self.escribe(alerta(maquina="nueva"))
                if comprimido:
                    with open(r, "rb") as f, gzip.open(r + ".gz", "wb") as g:
                        g.write(f.read())
                    os.unlink(r)
                s = self.servicio(); s.vuelta(); s.vuelta()
                self.assertEqual(["vieja" in t for t in self.textos()], [True, False])
                self.assertFalse(any("hueco" in l for l in self.log))

    def test_si_falta_el_diario_se_dice(self):
        r = self.diario(1); self.servicio().vuelta(); self.cambia_de_dia(); os.unlink(r); self.escribe(alerta())
        self.servicio().vuelta()
        self.assertTrue(any("motivo=hueco" in l for l in self.log)); self.assertEqual(len(self.rx.recibido), 1)

    def test_fichero_ausente_o_recortado_no_para_el_servicio(self):
        s = self.servicio(); self.escribe(alerta()); s.vuelta()
        open(self.alertas, "w").close(); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.assertEqual(len(self.rx.recibido), 1)
        os.unlink(self.alertas); s.vuelta(); s.vuelta()
        self.assertTrue(any("alertas_ilegibles" in l for l in self.log))

    def test_estado_ilegible_se_dice_y_sigue(self):
        for malo in ("{", "[]", '{"lectura": {"inodo": "x", "posicion": 1}, "ventanas": {}, "cola": {}}', '{"lectura": {}}'):
            with open(os.path.join(self.estado, "estado.json"), "w", encoding="utf-8") as f:
                f.write(malo)
            self.log.clear(); self.servicio().vuelta()
            self.assertTrue(any("estado_ilegible" in l for l in self.log), malo)

    def test_el_registro_no_crece_sin_limite(self):
        with open(os.path.join(self.estado, "avisos.jsonl"), "w", encoding="utf-8") as f:
            f.write("x" * v.MAX_REGISTRO)
        s = self.servicio(None); s.vuelta(); self.escribe(alerta()); s.vuelta()
        self.assertLess(os.path.getsize(os.path.join(self.estado, "avisos.jsonl")), 1000)
        self.assertTrue(os.path.exists(os.path.join(self.estado, "avisos.jsonl.1")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
