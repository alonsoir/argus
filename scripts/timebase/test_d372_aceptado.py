#!/usr/bin/env python3
"""scripts/timebase/test_d372_aceptado.py — [ACEPTADO-E2E-D372] el examinador de lab-e2e-aceptado, sin lab: la orden argus-ddos es
la del repo, y un hilo hace de sniffer, ml-detector y firewall, obedeciendo o no a lo aceptado. Comprueba que aprueba al que
obedece y suspende a cada uno que no, y que lo guardado vuelve a quedar igual. Uso: python3 -I scripts/timebase/test_d372_aceptado.py"""
import contextlib
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import threading
import time
import unittest

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))


def modulo(nombre, *ruta):
    s = importlib.util.spec_from_file_location(nombre, os.path.join(RAIZ, *ruta))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


e = modulo("aceptado", "scripts", "timebase", "d372_aceptado_defender.py")
ad = modulo("argus_ddos", "tools", "argus-ddos", "argus_ddos.py")
N = 192 * 2**24 + 168 * 2**16 + 100 * 2**8 + 1


class Mundo(threading.Thread):
    """El pipeline, 100 veces más rápido: un tic de 10 ms es un segundo."""

    def __init__(self, r, d, defecto):
        super().__init__(daemon=True)
        self.r, self.d, self.defecto, self.fin, self.ventanas, self.t = r, d, defecto, threading.Event(), 0, 0

    def pon(self, ruta, texto):
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(texto + "\n")

    def run(self):
        abierto, ultimo, n = None, 0, 1000
        while not self.fin.wait(0.01):
            self.t += 1
            aceptada = bool(ad.leer_niveles(self.d + "/niveles.csv")) and self.defecto != "no_obedece"
            if self.defecto == "no_vuelve" and ultimo and (aceptada or self.t > ultimo + 50):
                aceptada = True
            if aceptada:
                if abierto and self.t - ultimo > 30 and self.defecto != "no_cierra":
                    self.pon(self.r.firewall, f"x [SOMBRA-DDOS] FIN victima=192.168.100.1 proto=17 inicio_s={abierto} eventos_drop=9")
                    abierto = None
                if self.t % 10 == 0:
                    ve = 0 if self.defecto == "sin_ataque" else 600
                    self.pon(self.r.ml, f"x [DDOS-V2-ACEPTADA] eventos=700 el_modelo_ve_ataque={ve} en los últimos 10 s: x")
                    if self.defecto == "reabre" and not abierto:
                        self.pon(self.r.firewall, "x [SOMBRA-DDOS] INICIO victima=192.168.100.1 proto=17 inicio_s=7 eventos_drop=5")
                continue
            ultimo = self.t
            if not abierto and self.defecto != "sin_episodio":
                n += 1
                abierto = n
                otra = "192.168.100.12 proto=6" if self.defecto == "otra_victima" else "192.168.100.1 proto=17"
                self.pon(self.r.firewall, f"x [SOMBRA-DDOS] INICIO victima={otra} inicio_s={abierto} eventos_drop=5")
            self.ventanas += 1
            if self.ventanas % 20 == 0:
                with open(self.d + "/presion.tmp", "w", encoding="ascii") as f:
                    f.write(f"{ad.CAB_PRESION}\nfilas=1\n{ad.COL_PRESION}\n{N},17,{time.localtime().tm_hour},{self.ventanas},"
                            f"{self.ventanas * 70.0},73,1,{ad.hoy()}\nusos=0\n{ad.COL_USOS}\n")
                os.replace(self.d + "/presion.tmp", self.d + "/presion.csv")


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        d = self.d = t.name
        os.environ["SUDO_USER"] = "alonso"

        class R(e.Rutas):
            orden = [d + "/argus-ddos"]
            config = d + "/config.json"
            ficheros = [d + "/niveles.csv", d + "/presion.csv", d + "/estado/decisiones.jsonl", d + "/estado/avisos.json"]
            copia, ml, firewall = d + "/copia", d + "/ml.log", d + "/fw.log"
            temporizador, avisar, pausa = ["true", "{}"], [d + "/argus-ddos", "avisar"], 0.01
        self.r = R
        os.mkdir(d + "/estado")
        os.mkdir(d + "/bronce")
        for f in (R.ml, R.firewall):
            open(f, "w").close()
        with open(d + "/sniffer.json", "w", encoding="utf-8") as f:
            json.dump({"kernel_space": {"ddos_victim_niveles_margen": 1.5, "ddos_victim_niveles_caducidad_dias": 35, "ddos_victim_estado_volcado_ventanas":
                       60, "ddos_victim_niveles_ruta": d + "/niveles.csv", "ddos_victim_presion_ruta": d + "/presion.csv"}}, f)
        with open(d + "/ml.json", "w", encoding="utf-8") as f:
            json.dump({"correlation_writer": {"base_dir": d + "/bronce"}}, f)
        with open(R.config, "w", encoding="utf-8") as f:
            json.dump({**ad.RUTAS, **{k: v[0] for k, v in ad.NUMEROS.items()}, "sniffer_json": d + "/sniffer.json", "ml_detector_json": d + "/ml.json"}, f)
        with open(R.orden[0], "w", encoding="utf-8") as f:
            f.write(f"#!{sys.executable} -I\nimport importlib.util, os, sys\nsys.dont_write_bytecode = True\n"
                    f"s = importlib.util.spec_from_file_location('ad', {os.path.join(RAIZ, 'tools', 'argus-ddos', 'argus_ddos.py')!r})\n"
                    f"m = importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
                    f"sys.exit(m.main(sys.argv[1:], {R.config!r}, {d + '/estado'!r}, {d + '/candado'!r}, os.geteuid(), registro=lambda n, t: None))\n")
        os.chmod(R.orden[0], 0o755)

    def manda(self, orden):
        with contextlib.redirect_stdout(io.StringIO()) as s:
            rc = e.main([orden], self.r)
        self.out = s.getvalue()
        return rc


class Examen(Base):
    def corre(self, defecto=None):
        self.assertEqual(self.manda("preparar"), 0)
        m = Mundo(self.r, self.d, defecto)
        m.start()
        try:
            # los límites de espera, cortos: con la pausa de 10 ms sobran
            espera = e.Prueba.espera
            e.Prueba.espera = lambda yo, s, f: espera(yo, min(s, 6), f)
            return self.manda("correr")
        finally:
            e.Prueba.espera = espera
            m.fin.set()
            m.join()

    def test_aprueba_al_que_obedece(self):
        self.assertEqual(self.corre(), 0, self.out)
        self.assertIn("RESULTADO PASA", self.out)
        self.assertEqual(len(re.findall(r"PASA  A\d", self.out)), 11, self.out)
        with open(self.d + "/estado/decisiones.jsonl", encoding="utf-8") as f:
            self.assertEqual([(x["accion"], x["resultado"]) for x in map(json.loads, f)],
                             [("aceptar", "empieza"), ("aceptar", "hecho"), ("retirar", "empieza"), ("retirar", "hecho")])

    def test_suspende_a_cada_uno_que_no(self):
        for defecto, texto in (("sin_episodio", "FALLA A1"), ("otra_victima", "FALLA A1"), ("no_obedece", "FALLA A4 el modelo"), ("no_cierra", "FALLA A4 el episodio"),
                               ("sin_ataque", "FALLA A4 el modelo"), ("reabre", "episodios nuevos=1,|episodios nuevos=[2-9]"), ("no_vuelve", "FALLA A6")):
            with self.subTest(defecto=defecto):
                self.setUp()
                self.assertEqual(self.corre(defecto), 1, self.out)
                self.assertRegex(self.out, texto)
                self.assertIn("RESULTADO FALLA", self.out)


class Reponer(Base):
    def foto(self):
        f = {}
        for r in [*self.r.ficheros, self.r.config]:
            if os.path.exists(r):
                with open(r, "rb") as h:
                    f[r] = (h.read(), os.stat(r).st_mode, os.stat(r).st_mtime_ns)
        return f

    def test_todo_vuelve_a_quedar_igual(self):
        for r, t in ((self.r.ficheros[0], "niveles de antes"), (self.r.ficheros[2], "decisiones de antes")):
            with open(r, "w", encoding="utf-8") as f:
                f.write(t)
            os.chmod(r, 0o600)
        antes = self.foto()
        self.assertEqual(self.manda("preparar"), 0)
        self.assertEqual([os.path.exists(f) for f in self.r.ficheros], [False] * 4)
        with open(self.r.config, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["min_ventanas_dia"], 60)
        for f in self.r.ficheros:  # lo que deja la prueba
            open(f, "w").close()
        self.assertEqual(self.manda("restaurar"), 0)
        self.assertEqual(self.foto(), antes)
        self.assertFalse(os.path.exists(self.r.copia))
        self.assertEqual(self.manda("restaurar"), 0)
        self.assertEqual(self.foto(), antes)

    def test_una_corrida_cortada_no_pierde_lo_de_antes(self):
        with open(self.r.ficheros[0], "w", encoding="utf-8") as f:
            f.write("niveles de antes")
        antes = self.foto()
        self.manda("preparar")
        self.assertEqual(self.manda("preparar"), 0)  # la anterior no llegó a reponer
        self.assertEqual(self.manda("restaurar"), 0)
        self.assertEqual(self.foto(), antes)


if __name__ == "__main__":
    unittest.main()
