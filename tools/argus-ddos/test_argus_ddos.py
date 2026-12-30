#!/usr/bin/env python3
"""tools/argus-ddos/test_argus_ddos.py — [ARGUS-DDOS-D372] argus-ddos en una carpeta temporal, sin root, sin red y sin sniffer.
El formato de los ficheros y los rangos se comprueban contra el código del sniffer, no contra una copia (lección DAY371)."""
import importlib.util
import io
import json
import os
import re
import stat
import sys
import tempfile
import time
import unittest

sys.dont_write_bytecode = True  # se ejecuta desde /vagrant: sin __pycache__ en el repo
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
_spec = importlib.util.spec_from_file_location("argus_ddos", os.path.join(AQUI, "argus_ddos.py"))
ad = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ad)

IP, OTRA = "10.0.0.5", "10.0.0.6"
N = 10 * 2**24 + 5


def leer(*ruta):
    with open(os.path.join(RAIZ, *ruta), encoding="utf-8") as f:
        return f.read()


class Terminal(io.StringIO):
    def isatty(self):
        return True


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = self.d = self.tmp.name
        self.presion, self.niveles, self.bronce = d + "/presion.csv", d + "/niveles.csv", d + "/bronce"
        os.mkdir(self.bronce)
        self.json("sniffer.json", {"kernel_space": {"ddos_victim_niveles_margen": 1.5, "ddos_victim_niveles_caducidad_dias": 35,
                                                    "ddos_victim_estado_volcado_ventanas": 60, "ddos_victim_niveles_ruta": self.niveles,
                                                    "ddos_victim_presion_ruta": self.presion}})
        self.json("ml.json", {"correlation_writer": {"base_dir": self.bronce}})
        self.json("config.json", {"sniffer_json": d + "/sniffer.json", "ml_detector_json": d + "/ml.json", "min_ventanas_dia": 300,
                                  "horas_origen": 1, "max_mb_origen": 512})
        self.hoy, self.syslog, self.t = ad.hoy(), [], time.time()
        os.environ["SUDO_USER"] = "alonso"

    def json(self, nombre, datos):
        with open(os.path.join(self.d, nombre), "w", encoding="utf-8") as f:
            json.dump(datos, f)

    def apuntar(self, *filas, usos=()):
        with open(self.presion, "w", encoding="ascii") as f:
            f.write("\n".join([ad.CAB_PRESION, f"filas={len(filas)}", ad.COL_PRESION, *(",".join(map(str, x)) for x in filas),
                               f"usos={len(usos)}", ad.COL_USOS, *(",".join(map(str, x)) for x in usos)]) + "\n")

    def orden(self, *argv, teclea="", terminal=True, dueno=None):
        out = Terminal() if terminal else io.StringIO()
        ent = Terminal(teclea) if terminal else io.StringIO(teclea)
        err, sys.stderr = sys.stderr, io.StringIO()
        try:
            rc = ad.main(list(argv), self.d + "/config.json", self.d + "/estado", self.d + "/candado",
                         os.geteuid() if dueno is None else dueno, out, ent, lambda n, t: self.syslog.append(t))
            self.err = sys.stderr.getvalue()
        finally:
            sys.stderr = err
        self.out = out.getvalue()
        return rc

    def pendiente(self):
        self.assertEqual(self.orden("estado", "--json", terminal=False), 0)
        return [(p["ip"], p["proto"], [h["hora"] for h in p["horas"]]) for p in json.loads(self.out)["pendiente"]]

    def lineas(self):
        with open(self.niveles, encoding="ascii") as f:
            return f.read().split("\n")

    def registro(self):
        with open(self.d + "/estado/decisiones.jsonl", encoding="utf-8") as f:
            return [json.loads(l) for l in f]

    def una(self, ventanas=600, dia=0):
        self.apuntar((N, 6, 22, ventanas, ventanas * 400.0, 560.0, 1, self.hoy + dia))


class Formato(unittest.TestCase):
    def test_cabeceras_del_sniffer(self):
        h = leer("sniffer", "include", "ddos_niveles.hpp")
        c = dict(re.findall(r'constexpr const char\* (k\w+) = "([^"]*)";', h))
        self.assertEqual((c["kCabecera"], c["kColumnas"], c["kCabeceraPresion"], c["kColumnasPresion"], c["kColumnasUsos"]),
                         (ad.CAB_NIVELES, ad.COL_NIVELES, ad.CAB_PRESION, ad.COL_PRESION, ad.COL_USOS))

    def test_rangos_y_defectos_del_sniffer(self):
        h, k = leer("sniffer", "include", "ddos_contract_v2.hpp"), json.loads(leer("sniffer", "config", "sniffer.json"))["kernel_space"]
        for campo, c in (("ddos_victim_niveles_margen", "NivelesMargen"), ("ddos_victim_niveles_caducidad_dias", "NivelesCaducidad"),
                         ("ddos_victim_estado_volcado_ventanas", "EstadoVolcado")):
            m = re.search(rf"kVictim{c}Min = ([\d.e]+), kVictim{c}Max = ([\d.e]+);", h)
            self.assertEqual((k[campo], float(m[1]), float(m[2])), ad.SNIFFER[campo])
        for campo, defecto in ad.SNIFFER_RUTAS.items():
            self.assertEqual(k[campo], defecto)

    def test_configuracion_del_repo(self):
        d = json.loads(leer("provisioning", "argus-ddos", "config.json"))
        self.assertEqual({k: v for k, v in d.items() if not k.startswith("_doc")},
                         {**ad.RUTAS, **{k: v[0] for k, v in ad.NUMEROS.items()}})
        for k, (defecto, minimo, maximo) in ad.NUMEROS.items():
            self.assertIn(f"entero, rango [{minimo}, {maximo}], defecto {defecto}.", d["_doc_" + k])

    def test_columnas_del_bronce(self):
        h = leer("ml-detector", "include", "correlation_writer.hpp")
        self.assertRegex(h, r"7 src_ip\s+8 dst_ip")
        self.assertRegex(h, r"11 protocol\s+// *12|11 protocol\n")
        self.assertIn("16 overall_threat_score", h)

    def test_el_protocolo_llega_por_su_nombre(self):
        """DAY372: aquí se buscaba el número, la prueba fabricaba el número, y con el bronce de verdad no salía nadie."""
        self.assertRegex(leer("ml-detector", "src", "correlation_writer.cpp"), r"r\.protocol\s+= nf\.protocol_name\(\);")
        c = leer("sniffer", "src", "userspace", "ring_consumer.cpp")
        self.assertIn("features->set_protocol_name(protocol_to_string(event.protocol));", c)
        self.assertEqual({int(n): t for n, t in re.findall(r'case (\d+): return "(\w+)";', c)}, ad.PROTOS)
        self.assertIn('default: return "UNKNOWN";', c)


class Estado(Base):
    def test_sin_nada(self):
        self.assertEqual(self.orden("estado"), 0)
        self.assertIn("Nada pendiente", self.out)

    def test_picos_sueltos_no_molestan(self):
        self.apuntar((N, 6, 22, 299, 9e4, 560.0, 1, self.hoy), (N + 1, 6, 3, 900, 9e4, 560.0, 4, self.hoy))
        self.assertEqual(self.pendiente(), [])
        self.apuntar((N, 6, 22, 300, 9e4, 560.0, 1, self.hoy))
        self.assertEqual(self.pendiente(), [(IP, 6, [22])])

    def test_dice_la_orden_exacta(self):
        self.una()
        self.orden("estado")
        self.assertIn(f"sudo argus-ddos revisar {IP}\n", self.out)
        self.assertIn(f"{IP} (TCP), de 22:00 a 22:59", self.out)

    def test_no_cambia_nada(self):
        self.una()
        antes = sorted(os.listdir(self.d))
        self.orden("estado")
        self.assertEqual(sorted(os.listdir(self.d)), antes)

    def test_presion_danada(self):
        for malo in ("otra cosa\n", f"{ad.CAB_PRESION}\nfilas=2\n{ad.COL_PRESION}\n{N},6,22,600,1,1,1,1\nusos=0\n{ad.COL_USOS}\n",
                     f"{ad.CAB_PRESION}\nfilas=1\n{ad.COL_PRESION}\n{N},6,24,600,1,1,1,1\nusos=0\n{ad.COL_USOS}\n",
                     f"{ad.CAB_PRESION}\nfilas=1\n{ad.COL_PRESION}\n{N},6,22,600,nan,1,1,1\nusos=0\n{ad.COL_USOS}\n",
                     f"{ad.CAB_PRESION}\nfilas=0\n{ad.COL_PRESION}\n"):
            with open(self.presion, "w", encoding="ascii") as f:
                f.write(malo)
            self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n"), 3)
            self.assertFalse(os.path.exists(self.niveles))


class Revisar(Base):
    def test_aceptar(self):
        self.una()
        self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n"), 0)
        self.assertIn("media 400 paquetes/s, máximo 560", self.out)
        self.assertIn("ACEPTAR    de 21:00 a 23:59, hasta 600 paquetes/s", self.out)
        self.assertIn(f"sudo argus-ddos retirar {IP}", self.out)
        self.assertEqual(self.lineas(), [ad.CAB_NIVELES, "filas=1", ad.COL_NIVELES, f"{N},6,22,400,{self.hoy}", ""])
        self.assertEqual(stat.S_IMODE(os.stat(self.niveles).st_mode), 0o600)
        self.assertEqual([(r["accion"], r["resultado"], r["ip"], r["quien"]) for r in self.registro()],
                         [("aceptar", "empieza", IP, "alonso"), ("aceptar", "hecho", IP, "alonso")])
        self.assertEqual(self.syslog, [f"[ARGUS-DDOS] accion=aceptar ip={IP} proto=6 quien=alonso horas=22 pps=400.0 otras=0 resultado=hecho"])
        self.assertEqual(self.pendiente(), [])

    def test_en_minusculas_tambien_vale(self):
        """DAY372: a Alonso le pasó en la primera prueba. Protege la IP tecleada, no las mayúsculas."""
        self.una()
        self.assertEqual(self.orden("revisar", IP, teclea="acepto\n"), 1)
        self.assertIn(f"Para volver a intentarlo: sudo argus-ddos revisar {IP}", self.out)
        self.assertEqual(self.orden("revisar", IP, teclea=f"aceptar\n{IP}\n"), 0)
        self.assertEqual([r["accion"] for r in self.registro()], ["aceptar", "aceptar"])

    def test_otra_ip_no_cambia_nada(self):
        self.una()
        for teclea in (f"ACEPTAR\n{OTRA}\n", "ACEPTAR\n\n", "ACEPTAR\n", f"aceptar\n{OTRA}\n", f"acepto\n{IP}\n", f"si\n{IP}\n", "", f"RECHAZAR\n{OTRA}\n"):
            self.assertEqual(self.orden("revisar", IP, teclea=teclea), 1, teclea)
            self.assertFalse(os.path.exists(self.niveles))
            self.assertFalse(os.path.exists(self.d + "/estado"))
        self.assertEqual(self.pendiente(), [(IP, 6, [22])])

    def test_sin_pendiente_no_pregunta(self):
        self.una()
        self.assertEqual(self.orden("revisar", OTRA, teclea=f"ACEPTAR\n{OTRA}\n"), 1)
        self.assertNotIn("Escribe", self.out)
        self.assertFalse(os.path.exists(self.niveles))

    def test_solo_una_persona(self):
        self.una()
        self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n", terminal=False), 2)
        self.assertEqual(self.orden("retirar", IP, teclea=f"{IP}\n", terminal=False), 2)
        self.assertEqual(self.orden("revisar", IP, dueno=os.geteuid() + 1), 3)
        for mal in ((), ("revisar",), ("revisar", IP, "--si"), ("revisar", "1"), ("aceptar", IP), ("revisar", "10.0.0.0/24")):
            self.assertEqual(self.orden(*mal), 2, mal)
        self.assertFalse(os.path.exists(self.niveles))

    def test_rechazar_hasta_manana(self):
        self.una()
        self.assertEqual(self.orden("revisar", IP, teclea=f"RECHAZAR\n{IP}\n"), 0)
        self.assertFalse(os.path.exists(self.niveles))
        self.una(1200)
        self.assertEqual(self.pendiente(), [], "el mismo día no se insiste")
        self.una(1500, dia=1)
        self.assertEqual(self.pendiente(), [(IP, 6, [22])], "al día siguiente, si sigue")

    def test_aceptado_y_algo_nuevo(self):
        self.una()
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        self.una(720)
        self.assertEqual(self.pendiente(), [], "lo apuntado mientras el sniffer releía")
        self.apuntar((N, 6, 22, 600, 240000.0, 560.0, 1, self.hoy), (N, 6, 10, 400, 80000.0, 220.0, 1, self.hoy))
        self.assertEqual(self.pendiente(), [(IP, 6, [10])], "otra hora")
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        self.assertEqual(self.lineas()[3:5], [f"{N},6,10,200,{self.hoy}", f"{N},6,22,400,{self.hoy}"])
        self.una(500)
        self.assertEqual(self.pendiente(), [(IP, 6, [22])], "el sniffer empezó de cero")

    def test_cada_protocolo_se_pregunta(self):
        self.apuntar((N, 6, 22, 600, 240000.0, 560.0, 1, self.hoy), (N, 17, 22, 600, 60000.0, 120.0, 1, self.hoy))
        self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\nRECHAZAR\n{IP}\n"), 0)
        self.assertEqual(self.lineas()[1:4], ["filas=1", ad.COL_NIVELES, f"{N},6,22,400,{self.hoy}"])

    def test_avisa_de_los_picos(self):
        self.apuntar((N, 6, 22, 600, 240000.0, 5000.0, 1, self.hoy))
        self.orden("revisar", IP)
        self.assertIn("picos por encima", self.out)

    def test_medianoche(self):
        self.apuntar((N, 6, 23, 600, 240000.0, 560.0, 1, self.hoy), (N, 6, 0, 600, 240000.0, 560.0, 1, self.hoy))
        self.orden("revisar", IP)
        self.assertIn("ACEPTAR    de 22:00 a 1:59, hasta", self.out)

    def bronce_de(self, *grupos, nombre=None):
        """grupos: (veces, origen, puntuación, puerto de origen, puerto de destino, destino, protocolo)"""
        nombre = nombre or time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t))
        with open(os.path.join(self.bronce, nombre), "w", encoding="ascii") as f:
            for veces, src, punt, po, pd, dst, proto in grupos:
                f.write((",".join(["1", "argus", "e", "n", "c", "0", "0", src, dst, str(po), str(pd), ad.PROTOS[proto], "BENIGN", "", "0", "0",
                                   str(punt), "x", "h"]) + "\n") * veces)
            f.write("media,linea")

    def test_quien_lo_envia(self):
        self.bronce_de((92, "10.0.0.9", 0, 40000, 445, IP, 6), (8, "10.0.0.31", 0, 40000, 22, IP, 6), (50, "10.0.0.77", 1, 1, 2, OTRA, 6),
                       (50, "10.0.0.78", 1, 1, 2, IP, 17), (40, "\x1b[2Jmalo", 0, 1, 2, IP, 6))
        self.bronce_de((500, "10.0.0.99", 1, 1, 2, IP, 6), nombre="argus-0.csv")
        os.utime(self.bronce + "/argus-0.csv", (time.time() - 7200,) * 2)
        self.una()
        self.orden("revisar", IP)
        self.assertRegex(self.out, r"10\.0\.0\.9 +92 % +a [\w-]* ?\(?puerto 445\)?   de tu red\n +10\.0\.0\.31 +8 %")
        self.assertIn("Compruébalo antes de aceptar", self.out)
        for no in ("10.0.0.77", "10.0.0.78", "10.0.0.99", "\x1b"):
            self.assertNotIn(no, self.out)

    def test_consejo(self):
        self.una()
        for grupos, dice in (
                (((95, "10.0.0.9", 0, 5, 9, IP, 6), (5, "10.0.0.8", 0.9, 5, 9, IP, 6)), "Compruébalo antes"),
                (((80, "10.0.0.9", 0, 5, 9, IP, 6), (20, "10.0.0.8", 0.9, 5, 9, IP, 6)), "RECHAZAR: aRGus cree que es un ATAQUE: da por ataque el 20 %"),
                (((80, "10.0.0.9", 0.5, 5, 9, IP, 6), (20, "8.8.8.8", 0, 5, 9, IP, 6)), "RECHAZAR: el 20 % viene de fuera de tu red")):
            self.bronce_de(*grupos)
            self.orden("mirar", IP)
            self.assertIn(dice, self.out)
            self.assertNotIn("CONSEJO   ACEPTAR", self.out)

    def test_demasiados_origenes(self):
        self.una()
        antes, ad.MAX_ORIGENES = ad.MAX_ORIGENES, 3
        try:
            self.bronce_de(*((1, f"10.1.0.{k}", 0, 5, 9, IP, 6) for k in range(9)))
            self.orden("mirar", IP)
        finally:
            ad.MAX_ORIGENES = antes
        self.assertIn("RECHAZAR: lo envían demasiados equipos distintos", self.out)

    def test_solo_pregunta_por_los_ficheros_de_esas_horas(self):
        """DAY372: revisar tardaba más de medio minuto en el lab, con semanas de ficheros en la carpeta."""
        self.una()
        self.bronce_de((9, "10.0.0.9", 0.9, 5, 9, IP, 6))
        for d in range(1, 40):
            self.bronce_de((9, "10.0.0.7", 0.9, 5, 9, IP, 6), nombre=time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t - 86400 * d)))
        vistos, stat_ = [], os.stat
        ad.os.stat = lambda x, **k: (vistos.append(str(x)), stat_(x, **k))[1]
        try:
            self.orden("mirar", IP, "--json")
        finally:
            ad.os.stat = stat_
        self.assertEqual(len([x for x in vistos if x.startswith(self.bronce + "/")]), 1)
        self.assertEqual([o["ip"] for o in json.loads(self.out)["pendiente"][0]["origenes"]], ["10.0.0.9"])

    def test_nombres_del_bronce(self):
        """El filtro por nombre depende de cómo los llama el ml-detector, y los repetidos llevan -1, -2..."""
        c = leer("ml-detector", "src", "correlation_writer.cpp")
        self.assertIn('std::string(CORRELATION_SOURCE_SENSOR) + "-" + get_date_string() + "-" + get_time_string();', c)
        for x in ('std::put_time(&tm, "%Y-%m-%d")', 'std::put_time(&tm, "%H%M%S")', 'base + "-" + std::to_string(n)'):
            self.assertIn(x, c)
        self.assertRegex(leer("ml-detector", "include", "correlation_writer.hpp"), r'CORRELATION_SOURCE_SENSOR\s*=\s*"argus"')
        casos = ((0, "", True), (3500, "", True), (7000, "", False), (86400, "", False), (0, "-2", True))
        for k, (atras, sufijo, dentro) in enumerate(casos):
            for f in os.listdir(self.bronce):
                os.unlink(os.path.join(self.bronce, f))
            n = os.path.join(self.bronce, time.strftime("argus-%Y-%m-%d-%H%M%S", time.localtime(self.t - atras)) + sufijo + ".csv")
            open(n, "w").close()
            os.utime(n, (self.t - atras, self.t - atras))
            self.assertEqual(len(ad.segmentos(self.bronce, self.t - 3600, self.t)), dentro, casos[k])

    def test_si_no_da_tiempo_lo_dice(self):
        self.una()
        for k in range(3):
            n = time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t - 600 * k))
            self.bronce_de((9, f"10.0.0.{7 + k}", 0.9, 5, 9, IP, 6), nombre=n)
            os.utime(os.path.join(self.bronce, n), (self.t - 600 * k, self.t - 600 * k))
        t, reloj = [0.0], ad.time.monotonic
        ad.time.monotonic = lambda: t.__setitem__(0, t[0] + 4) or t[0]  # cada consulta, 4 s: caben dos ficheros
        try:
            self.orden("mirar", IP)
        finally:
            ad.time.monotonic = reloj
        self.assertIn("2 equipos en los últimos 10 minutos (hay demasiado tráfico para leerlo todo)", self.out)
        self.assertIn("10.0.0.7", self.out)
        self.assertNotIn("10.0.0.9", self.out)

    def test_respuestas_que_nadie_ha_pedido(self):
        self.apuntar((N, 17, 22, 600, 240000.0, 560.0, 1, self.hoy))
        self.bronce_de((9, "10.0.0.9", 0.9, 123, 5357, IP, 17))
        self.orden("mirar", IP)
        self.assertRegex(self.out, r"respuestas de (ntp \()?puerto 123")

    def test_mirar_no_decide(self):
        self.una()
        self.bronce_de((9, "10.0.0.9", 0.9, 40000, 445, IP, 6))
        self.assertEqual(self.orden("mirar", IP, "--json", terminal=False), 0)
        p = json.loads(self.out)["pendiente"][0]
        self.assertEqual((p["ip"], p["consejo"], p["ataque"], p["origenes"][0]["ip"]), (IP, "RECHAZAR", 100.0, "10.0.0.9"))
        self.assertEqual(self.orden("mirar", IP, terminal=False), 0)
        self.assertNotIn("Escribe", self.out)
        self.assertEqual(self.orden("mirar", OTRA), 1)
        self.assertEqual(self.orden("mirar"), 2)
        self.assertFalse(os.path.exists(self.niveles) or os.path.exists(self.d + "/estado"))

    def test_se_ven_todos(self):
        """Decisión de Alonso DAY372: todas las IP. revisar enseña 50 y dice cómo ver el resto."""
        self.una()
        self.bronce_de((1000, "10.2.0.0", 0, 5, 9, IP, 6), *((1, f"10.1.0.{k}", 0, 5, 9, IP, 6) for k in range(60)))
        self.orden("mirar", IP)
        self.assertEqual(len(re.findall(r"^    10\.[12]\.0\.\d+ +(?:94|<1) %", self.out, re.M)), 61)
        self.orden("revisar", IP)
        self.assertEqual(len(re.findall(r"^    10\.[12]\.0\.\d+ ", self.out, re.M)), 50)
        self.assertIn(f"y 11 más. La lista entera: sudo argus-ddos mirar {IP} | less", self.out)
        self.orden("mirar", IP, "--json")
        self.assertEqual(len(json.loads(self.out)["pendiente"][0]["origenes"]), 61)

    def test_dice_en_que_hora_habla(self):
        self.una()
        self.orden("mirar", IP)
        self.assertIn(f"horas de esta máquina: {ad.zona()}", self.out)

    def test_sin_bronce_se_dice(self):
        self.una()
        self.orden("revisar", IP)
        self.assertIn("CONSEJO   RECHAZAR: no hay tráfico reciente", self.out)
        self.assertIn("no hay datos de la última hora", self.out)

    def test_niveles_que_escribe_otro(self):
        self.una()
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        os.chmod(self.niveles, 0o620)
        self.assertEqual(self.orden("estado"), 3)
        self.assertIn("alguien más que su propietario", self.err)

    def test_si_no_se_puede_registrar_no_se_acepta(self):
        self.una()
        with open(self.d + "/estado", "w", encoding="ascii"):  # un fichero donde debía ir la carpeta
            pass
        self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n"), 3)
        self.assertFalse(os.path.exists(self.niveles))

    def test_dos_a_la_vez(self):
        self.una()
        with ad.turno(self.d + "/candado"):
            self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n"), 3)
        self.assertFalse(os.path.exists(self.niveles))


class Avisar(Base):
    def pasa(self, h=0.0):
        """Una pasada h horas después del principio. Devuelve lo que sale por syslog."""
        self.syslog.clear()
        o = ad.Orden(ad.Ajustes(self.d + "/config.json"), self.d + "/estado", registro=lambda n, t: self.syslog.append(t))
        self.assertEqual(o.avisar(self.t0 + 3600 * h), 0)
        return list(self.syslog)

    def setUp(self):
        super().setUp()
        self.t0 = time.time()

    def test_la_linea(self):
        self.una()
        self.assertEqual(self.orden("avisar", terminal=False), 0)
        self.assertEqual(self.syslog, [f"[ARGUS-DDOS] accion=pendiente ip={IP} proto=6 quien=argus-ddos horas=22 pps=560.0 otras=0 resultado=espera"])
        self.assertEqual(self.out, "")
        self.assertFalse(os.path.exists(self.niveles) or os.path.exists(self.d + "/estado/decisiones.jsonl"))

    def test_sin_nada_calla(self):
        self.assertEqual(self.pasa(), [])

    def test_al_momento_y_cada_24_horas_hasta_decidir(self):
        self.una()
        self.assertEqual([len(self.pasa(h)) for h in (0, 0.1, 12, 23.9, 24, 24.1, 47.9, 48)], [1, 0, 0, 0, 1, 0, 0, 1])

    def test_decidido_calla(self):
        self.una()
        self.pasa()
        self.orden("revisar", IP, teclea=f"RECHAZAR\n{IP}\n")
        self.assertEqual(self.pasa(24.1), [])

    def test_vuelve_tras_decidir_sin_esperar_24_horas(self):
        self.una()
        self.pasa(-0.1)
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        self.assertEqual(self.pasa(0.1), [])
        self.orden("retirar", IP, teclea=f"{IP}\n")
        self.assertEqual(len(self.pasa(0.2)), 1)
        self.assertEqual(self.pasa(0.3), [])

    def test_muchas_a_la_vez(self):
        """10 por hora, primero las que más reciben, y cada aviso dice cuántas más esperan."""
        self.apuntar(*((N + k, 6, 22, 600, 9e4, 500.0 + k, 1, self.hoy) for k in range(25)))
        s = self.pasa()
        self.assertEqual([re.search(r"ip=(\S+)", l)[1] for l in s], [f"10.0.0.{5 + k}" for k in range(24, 14, -1)])
        self.assertTrue(all(" otras=24 " in l for l in s))
        self.assertEqual([len(self.pasa(h)) for h in (0.5, 1, 2, 3)], [0, 10, 5, 0])

    def test_reloj_hacia_atras_no_calla(self):
        self.una()
        self.pasa(100)
        self.assertEqual(len(self.pasa(0)), 1)

    def test_registro_de_avisos_danado(self):
        self.una()
        self.pasa()
        for malo in ("{", "[]", '{"a": "x"}', '{"a": null}'):
            with open(self.d + "/estado/avisos.json", "w", encoding="utf-8") as f:
                f.write(malo)
            self.assertEqual(len(self.pasa(0.1)), 1, malo)

    def test_si_no_puede_mirar_lo_dice_una_vez(self):
        with open(self.presion, "w", encoding="ascii") as f:
            f.write("otra cosa\n")
        self.assertEqual(self.orden("avisar"), 3)
        self.assertEqual(self.syslog, ["[ARGUS-DDOS] accion=avisar ip=ninguna proto=0 quien=argus-ddos horas=ninguna pps=0 otras=0 resultado=error"])
        self.assertEqual(self.orden("avisar"), 3)
        self.assertEqual(len(self.syslog), 1)

    def test_las_lineas_casan_con_el_decodificador(self):
        """La expresión sale del fichero de Wazuh; la prueba de verdad, con wazuh-logtest, es test-vigilancia-reglas."""
        x = leer("provisioning", "wazuh", "argus", "decoders", "argus_decoders.xml")
        b = x[x.index('<decoder name="argus-ddos-campos">'):]
        rx, orden = re.search(r"<regex>(.*?)</regex>", b)[1], re.search(r"<order>(.*?)</order>", b)[1].split(",")
        self.una()
        self.orden("avisar")
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        d = [dict(zip(orden, re.search(rx, l).groups(), strict=True)) for l in self.syslog]
        self.assertEqual([(x["argus_accion"], x["argus_ip"], x["argus_proto"], x["argus_quien"], x["argus_horas"], x["argus_pps"],
                           x["argus_otras"], x["argus_resultado"]) for x in d],
                         [("pendiente", IP, "6", "argus-ddos", "22", "560.0", "0", "espera"),
                          ("aceptar", IP, "6", "alonso", "22", "400.0", "0", "hecho")])


class Retirar(Base):
    def test_retirar(self):
        self.una()
        self.assertEqual(self.orden("retirar", IP, teclea=f"{IP}\n"), 1)
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        self.assertEqual(self.orden("retirar", IP, teclea=f"{OTRA}\n"), 1)
        self.assertEqual(self.lineas()[1], "filas=1")
        self.assertEqual(self.orden("retirar", IP, teclea=f"{IP}\n"), 0)
        self.assertEqual(self.lineas(), [ad.CAB_NIVELES, "filas=0", ad.COL_NIVELES, ""])
        self.assertEqual(self.pendiente(), [(IP, 6, [22])], "retirado, vuelve a estar pendiente")

    def test_caducidad(self):
        self.una()
        self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n")
        ad.escribir_niveles(self.niveles, {(N, 6, 22): (400.0, self.hoy - 36), (N + 1, 6, 22): (400.0, self.hoy - 36)})
        self.apuntar((N, 6, 22, 600, 240000.0, 560.0, 1, self.hoy), usos=((N + 1, 6, 22, self.hoy - 1),))
        self.orden("estado", "--json")
        a = {x["ip"]: x["horas"][0] for x in json.loads(self.out)["aceptado"]}
        self.assertEqual((a[IP]["caducado"], a[OTRA]["caducado"], a[OTRA]["vale_hasta"]), (True, False, ad.fecha(self.hoy + 34)))


class Configuracion(Base):
    def test_lo_que_no_vale_toma_su_defecto_y_se_dice(self):
        self.json("config.json", {"sniffer_json": self.d + "/sniffer.json", "ml_detector_json": "rel", "min_ventanas_dia": 0,
                                  "horas_origen": True, "max_mb_origen": 512})
        a = ad.Ajustes(self.d + "/config.json")
        self.assertEqual((a.min_ventanas_dia, a.horas_origen, a.ml_detector_json), (300, 1, ad.RUTAS["ml_detector_json"]))
        for campo in ("ml_detector_json", "min_ventanas_dia", "horas_origen"):
            self.assertTrue(any(campo in n for n in a.notas), campo)

    def test_linea_a_medias_en_el_registro(self):
        self.una()
        self.orden("revisar", IP, teclea=f"RECHAZAR\n{IP}\n")
        with open(self.d + "/estado/decisiones.jsonl", "a", encoding="utf-8") as f:
            f.write('{"ts": "2026')
        self.assertEqual(self.pendiente(), [])
        self.una(1500, dia=1)
        self.assertEqual(self.orden("revisar", IP, teclea=f"ACEPTAR\n{IP}\n"), 0)
        self.una(1500)
        self.assertEqual(self.pendiente(), [], "la decisión escrita detrás de la línea a medias cuenta")


if __name__ == "__main__":
    unittest.main()
