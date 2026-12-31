#!/usr/bin/env python3
"""scripts/despliegue/test_argus_aplicar_config.py — [APLICAR-CONFIG-D366] tests de argus-aplicar-config.

unittest y biblioteca estándar. Componentes y systemctl de mentira, en un directorio temporal: el de mentira da por bueno
un JSON sin "defecto", y la unidad «arranca» si su JSON no trae "no_arranca" (o se cae y vuelve con otro PID si trae
"se_cae"). El caso con systemd de verdad está en test_aplicar_config_vm.sh.
Uso: python3 -I scripts/despliegue/test_argus_aplicar_config.py
"""
import hashlib
import importlib.util
import io
import json
import os
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
_s = importlib.util.spec_from_file_location("aplicar", os.path.join(AQUI, "argus_aplicar_config.py"))
ap = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ap)

BINARIO = """#!/bin/sh
# argv: --check-config -c RUTA
[ "$1" = --check-config ] && [ "$2" = -c ] || exit 9
echo "llamada $3" >> "{d}/llamadas"
iso=$(sed -n 's/.*"isolate_json": *"\\([^"]*\\)".*/\\1/p' "$3")
if [ -n "$iso" ] && {{ [ ! -r "$iso" ] || grep -q defecto "$iso"; }}; then echo "[CONFIG-AVISO] campo=isolate.x"; exit 1; fi
if grep -q cuelga "$3"; then exec sleep 20; fi
if grep -q muere "$3"; then kill -SEGV $$; fi
if grep -q '"defecto"' "$3"; then echo "[CONFIG-DEFAULT] campo=x"; exit 1; fi
echo "[CONFIG-CHECK] resultado=ok"
"""
SYSTEMCTL = """#!/bin/sh
d={d}
u=$(eval echo \\${{$#}}); u=${{u%.service}}
echo "$*" >> "$d/systemctl.log"
case "$1" in
  is-enabled) cat "$d/$u.habilitada" 2> /dev/null || exit 1 ;;
  reset-failed) ;;
  restart)
    j=$(cat "$d/$u.json_ruta")
    if [ -e "$d/$u.roto" ] || grep -q no_arranca "$j"; then echo failed > "$d/$u.estado"; echo 0 > "$d/$u.pid"; exit 0; fi
    echo active > "$d/$u.estado"; echo $(( $(cat "$d/$u.pid") + 1 )) > "$d/$u.pid" ;;
  show)
    j=$(cat "$d/$u.json_ruta")
    if [ -e "$j" ] && grep -q se_cae "$j"; then echo $(( $(cat "$d/$u.pid") + 1 )) > "$d/$u.pid"; fi
    echo "ActiveState=$(cat "$d/$u.estado")"; echo "MainPID=$(cat "$d/$u.pid")" ;;
esac
"""


class Reloj:
    """El tiempo solo pasa cuando la orden duerme: las esperas se prueban enteras y sin esperar."""
    def __init__(self):
        self.t = 0.0

    def monotonic(self):
        return self.t

    def sleep(self, s):
        self.t += s


class Base(unittest.TestCase):
    def setUp(self):
        real = ap.time
        ap.time = Reloj()
        self.addCleanup(setattr, ap, "time", real)
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = os.path.realpath(t.name)
        os.chmod(self.d, 0o755)
        self.conf = os.path.join(self.d, "config.json")
        self.lineas, self.syslog = [], []
        self.ejecutable("bin", BINARIO)
        self.ejecutable("systemctl", SYSTEMCTL)
        self.c = {"max_bytes": 4096, "espera_validacion_s": 1, "espera_arranque_s": 5, "estable_s": 1, "espera_turno_s": 1,
                  "componentes": {}}
        for n in ("etcd-server", "sniffer", "isolate", "firewall-acl-agent"):
            u = "firewall-acl-agent" if n == "isolate" else n
            os.makedirs(os.path.join(self.d, "etc", u), 0o755, exist_ok=True)
            j = os.path.join(self.d, "etc", u, n + ".json")
            self.c["componentes"][n] = {"binario": os.path.join(self.d, "bin"), "bibliotecas": self.d, "destino": j, "modo": "0440",
                                        "arranque": "systemd", "unidad": u + ".service"}
            self.poner(u + ".habilitada", "enabled")
            self.poner(u + ".estado", "active")
            self.poner(u + ".pid", "100")
            self.poner(u + ".json_ruta", j)
        self.guardar_config()

    def ejecutable(self, nombre, texto):
        self.poner(nombre, texto.format(d=self.d))
        os.chmod(os.path.join(self.d, nombre), 0o755)

    def poner(self, nombre, texto):
        with open(os.path.join(self.d, nombre), "w", encoding="utf-8") as f:
            f.write(texto)

    def guardar_config(self):
        self.poner("config.json", json.dumps(self.c))
        os.chmod(self.conf, 0o644)

    def manual(self, comp, habilitada="disabled", estado="inactive"):
        self.c["componentes"][comp]["arranque"] = "manual"
        self.poner(comp + ".habilitada", habilitada)
        self.poner(comp + ".estado", estado)
        self.guardar_config()

    def destino(self, comp):
        return self.c["componentes"][comp]["destino"]

    def desplegar(self, comp, datos):
        with open(self.destino(comp), "wb") as f:
            f.write(datos)

    def leer(self, comp):
        with open(self.destino(comp), "rb") as f:
            return f.read()

    def orden(self, comp, datos):
        self.lineas, self.syslog = [], []
        return ap.main([comp], io.BytesIO(datos), self.conf, os.path.join(self.d, "estado"), os.path.join(self.d, "candado"),
                       os.path.join(self.d, "systemctl"), self.d + "/etc/", os.geteuid(), self.lineas.append,
                       lambda r, t: self.syslog.append((r, t)))

    def reinicios(self):
        try:
            with open(os.path.join(self.d, "systemctl.log"), encoding="utf-8") as f:
                return sum(l.startswith("restart") for l in f)
        except FileNotFoundError:
            return 0

    def restos(self, comp="etcd-server"):
        return [n for n in os.listdir(os.path.dirname(self.destino(comp))) if n.startswith(".")]

    def intacto(self, comp, antes, rc, rc_esperado, texto):
        self.assertEqual(rc, rc_esperado, self.lineas)
        self.assertEqual(self.leer(comp), antes)
        self.assertEqual(self.reinicios(), 0)
        self.assertEqual(self.restos(comp), [])
        self.assertIn(texto, self.lineas[-1])


class Aplicar(Base):
    def test_aplica_reinicia_y_guarda_el_anterior(self):
        self.desplegar("etcd-server", b'{"a": 1}\n')
        nuevo = '{"a": 2, "ñ": "€"}\n'.encode()
        self.assertEqual(self.orden("etcd-server", nuevo), 0, self.lineas)
        self.assertEqual(self.leer("etcd-server"), nuevo)
        self.assertEqual(stat.S_IMODE(os.stat(self.destino("etcd-server")).st_mode), 0o440)
        self.assertEqual(self.reinicios(), 1)
        self.assertEqual(self.restos(), [])
        with open(os.path.join(self.d, "estado", "etcd-server.anterior.json"), "rb") as f:
            self.assertEqual(f.read(), b'{"a": 1}\n')
        self.assertFalse(os.path.exists(os.path.join(self.d, "estado", "etcd-server.pendiente")))
        l = self.lineas[-1]
        self.assertIn("resultado=aplicado reinicio=hecho", l)
        self.assertIn("antes=" + hashlib.sha256(b'{"a": 1}\n').hexdigest(), l)
        self.assertIn("despues=" + hashlib.sha256(nuevo).hexdigest(), l)
        self.assertEqual(self.syslog, [("aplicado", l)])

    def test_primer_despliegue(self):
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0, self.lineas)
        self.assertIn("antes=ninguno", self.lineas[-1])

    def test_el_mismo_json_no_reinicia(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0)
        self.assertIn("resultado=sin_cambios", self.lineas[-1])
        self.assertEqual(self.reinicios(), 0)

    def test_el_mismo_json_con_el_componente_caido_lo_arranca(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.poner("etcd-server.estado", "failed")
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0, self.lineas)
        self.assertEqual(self.reinicios(), 1)

    def test_tras_un_corte_entre_el_cambio_y_el_reinicio_se_reinicia(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        os.makedirs(os.path.join(self.d, "estado"), 0o700)
        self.poner("estado/etcd-server.pendiente", "x")
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0, self.lineas)
        self.assertEqual(self.reinicios(), 1)
        self.assertFalse(os.path.exists(os.path.join(self.d, "estado", "etcd-server.pendiente")))

    def test_borra_los_restos_de_una_ejecucion_muerta(self):
        os.makedirs(os.path.join(os.path.dirname(self.destino("etcd-server")), ".argus-aplicar-viejo"))
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0, self.lineas)
        self.assertEqual(self.restos(), [])


class VueltaAtras(Base):
    def test_si_no_arranca_vuelve_el_anterior(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.assertEqual(self.orden("etcd-server", b'{"no_arranca": 1}'), 4, self.lineas)
        self.assertEqual(self.leer("etcd-server"), b'{"a": 1}')
        self.assertEqual(self.reinicios(), 2)
        self.assertEqual(self.syslog[0][0], "vuelta_atras")
        self.assertIn("URGENTE", self.lineas[-1])

    def test_un_componente_que_se_cae_y_vuelve_no_ha_arrancado(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.assertEqual(self.orden("etcd-server", b'{"se_cae": 1}'), 4, self.lineas)
        self.assertEqual(self.leer("etcd-server"), b'{"a": 1}')

    def test_ni_con_el_nuevo_ni_con_el_anterior(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.poner("etcd-server.roto", "")
        self.assertEqual(self.orden("etcd-server", b'{"a": 2}'), 5, self.lineas)
        self.assertEqual(self.leer("etcd-server"), b'{"a": 1}')
        self.assertEqual(self.syslog[0][0], "sin_servicio")
        os.unlink(os.path.join(self.d, "etcd-server.roto"))  # arreglada la máquina, el mismo despliegue la recupera
        self.assertEqual(self.orden("etcd-server", b'{"a": 1}'), 0, self.lineas)

    def test_el_disco_falla_antes_o_despues_del_cambio(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        real = ap.sincronizar
        self.addCleanup(setattr, ap, "sincronizar", real)

        def rota(d):
            if (d == os.path.join(self.d, "estado")) == antes_del_cambio:
                raise OSError(5, "Input/output error")
            real(d)
        ap.sincronizar = rota
        antes_del_cambio = True
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "resultado=error")
        antes_del_cambio = False
        self.assertEqual(self.orden("etcd-server", b'{"a": 2}'), 5, self.lineas)
        self.assertIn("a mitad del cambio", self.lineas[-1])

    def test_primer_despliegue_que_no_arranca(self):
        self.assertEqual(self.orden("etcd-server", b'{"no_arranca": 1}'), 5, self.lineas)
        self.assertIn("no hay un JSON anterior", self.lineas[-1])


class Rechazar(Base):
    def setUp(self):
        super().setUp()
        self.desplegar("etcd-server", b'{"a": 1}')

    def test_lo_que_no_es_json_estricto_no_llega_al_componente(self):
        for malo in (b"", b"  \n", b"{", b'{"a": 1} x', b'{"a": 1}{"a": 1}', b'{"a": 1, "a": 2}', b'{"b": {"a": 1, "a": 1}}',
                     b'{"a": 1,}', b'{"a": NaN}', b"[1]", b'{"a": "\xff"}', b"\xef\xbb\xbf{}", b'{"a": 1} // x',
                     b"[" * 4000):
            with self.subTest(malo=malo[:30]):
                self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", malo), 1, "resultado=rechazado")
        self.assertFalse(os.path.exists(os.path.join(self.d, "llamadas")))

    def test_demasiado_grande(self):
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": "' + b"x" * 4096 + b'"}'), 1, "max_bytes=4096")

    def test_check_config_lo_rechaza_y_se_ve_por_que(self):
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"defecto": 1}'), 1, "--check-config lo rechaza")
        self.assertIn("[CONFIG-DEFAULT] campo=x", self.lineas)

    def test_check_config_se_cuelga_o_muere(self):
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"cuelga": 1}'), 3, "no acaba en")
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"muere": 1}'), 3, "señal 11")

    def test_sin_binario(self):
        os.unlink(os.path.join(self.d, "bin"))
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "no se puede ejecutar")

    def test_un_enlace_en_el_destino_no_se_toca(self):
        otro = os.path.join(self.d, "repo.json")
        self.poner("repo.json", '{"a": 1}')
        os.unlink(self.destino("etcd-server"))
        os.symlink(otro, self.destino("etcd-server"))
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "es un enlace")
        self.assertTrue(os.path.islink(self.destino("etcd-server")))

    def test_directorio_en_el_que_escribe_otro(self):
        os.chmod(os.path.dirname(self.destino("etcd-server")), 0o775)
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "sin escritura para nadie más")

    def test_otro_despliegue_en_marcha(self):
        dentro, fuera = threading.Event(), threading.Event()

        def ocupa():
            with ap.turno(os.path.join(self.d, "candado"), 1):
                dentro.set()
                fuera.wait(10)
        h = threading.Thread(target=ocupa)
        h.start()
        dentro.wait(5)
        try:
            self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "otro despliegue")
        finally:
            fuera.set()
            h.join()


class Arranque(Base):
    def test_manual_aplica_y_dice_que_falta_reiniciar(self):
        self.manual("sniffer")
        self.desplegar("sniffer", b'{"a": 1}')
        self.assertEqual(self.orden("sniffer", b'{"a": 2}'), 0, self.lineas)
        self.assertIn("resultado=aplicado reinicio=pendiente", self.lineas[-1])
        self.assertEqual((self.leer("sniffer"), self.reinicios()), (b'{"a": 2}', 0))
        self.assertEqual(self.orden("sniffer", b'{"a": 2}'), 0, self.lineas)
        self.assertIn("resultado=sin_cambios", self.lineas[-1])

    def test_manual_pero_la_lleva_systemd(self):
        self.desplegar("sniffer", b'{"a": 1}')
        self.manual("sniffer", habilitada="enabled")
        self.intacto("sniffer", b'{"a": 1}', self.orden("sniffer", b'{"a": 2}'), 3, "arranque=manual")
        self.manual("sniffer", estado="active")
        self.intacto("sniffer", b'{"a": 1}', self.orden("sniffer", b'{"a": 2}'), 3, "arranque=manual")

    def test_systemd_pero_la_unidad_no_esta_habilitada_o_no_existe(self):
        self.desplegar("etcd-server", b'{"a": 1}')
        self.poner("etcd-server.habilitada", "disabled")
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "no está habilitada (disabled)")
        os.unlink(os.path.join(self.d, "etcd-server.habilitada"))
        self.intacto("etcd-server", b'{"a": 1}', self.orden("etcd-server", b'{"a": 2}'), 3, "no existe")


IP_FALSA = """#!/bin/sh
# argv: -6 -o route|addr ... dev TARJETA ...
while [ $# -gt 0 ]; do case "$1" in route|addr) q=$1 ;; dev) t=$2 ;; esac; shift; done
[ ! -e "{d}/ip_falla" ] || exit 2
if [ -e "{d}/$t.$q" ]; then echo aprendida; fi
"""


class CapturaIPv6(Base):
    """[CAPTURA-IPV6-D373] con el núcleo de verdad, en test_captura_ipv6_vm.sh."""
    def setUp(self):
        super().setUp()
        self.ejecutable("ip", IP_FALSA)
        for t, v in (("eth1", "1"), ("eth2", "2"), ("eth0", "1")):
            os.makedirs(os.path.join(self.d, "conf", t))
            self.poner(f"conf/{t}/accept_ra", v)
        self.per = os.path.join(self.d, "99-z.conf")
        self.captura = ap.Captura(os.path.join(self.d, "conf"), os.path.join(self.d, "ip"), self.per)

    def json(self, modo="dual", **mas):
        d = {"mode": modo, "host_interface": {"name": "eth1"}, "gateway_interface": {"name": "eth2"}}
        return json.dumps({"deployment": {**d, **mas}}).encode()

    def desplegar_sniffer(self, datos, comp="sniffer"):
        self.lineas, self.syslog = [], []
        rc = ap.main([comp], io.BytesIO(datos), self.conf, os.path.join(self.d, "estado"), os.path.join(self.d, "candado"),
                     os.path.join(self.d, "systemctl"), self.d + "/etc/", os.geteuid(), self.lineas.append,
                     lambda r, t: self.syslog.append((r, t)), self.captura)
        self.assertEqual(rc, 0, self.lineas)
        self.assertIn("[APLICAR-CONFIG]", self.lineas[-1])
        return [r for r, t in self.syslog if "[CAPTURA-IPV6]" in t]

    def valores(self):
        r = {}
        for t in ("eth0", "eth1", "eth2"):
            with open(os.path.join(self.d, "conf", t, "accept_ra"), encoding="ascii") as f:
                r[t] = f.read().strip()
        return r

    def guardado(self):
        with open(self.per, encoding="utf-8") as f:
            return [l.strip() for l in f if not l.startswith("#")]

    def test_solo_las_de_captura_y_tambien_al_reiniciar(self):
        self.assertEqual(self.desplegar_sniffer(self.json()), ["puesto", "puesto"])
        self.assertEqual(self.valores(), {"eth0": "1", "eth1": "0", "eth2": "0"})
        self.assertEqual(self.guardado(), ["net/ipv6/conf/eth1/accept_ra = 0", "net/ipv6/conf/eth2/accept_ra = 0"])
        self.assertEqual(stat.S_IMODE(os.stat(self.per).st_mode), 0o644)
        self.assertEqual(self.desplegar_sniffer(self.json()), ["ya_estaba", "ya_estaba"])

    def test_en_uso_no_se_toca_y_se_dice_que_hacer(self):
        for que in ("route", "addr"):
            self.poner("eth1." + que, "")
            self.assertEqual(self.desplegar_sniffer(self.json()), ["en_uso", "puesto" if que == "route" else "ya_estaba"])
            self.assertEqual(self.valores()["eth1"], "1")
            self.assertEqual(self.guardado(), ["net/ipv6/conf/eth2/accept_ra = 0"])
            t = self.syslog[0][1]
            for x in ("tarjeta=eth1 ", "sudo sysctl -w net/ipv6/conf/eth1/accept_ra=0", "flush dev eth1 proto ra", "decide tú"):
                self.assertIn(x, t)
            self.assertNotIn("{", t)
            os.unlink(os.path.join(self.d, "eth1." + que))
        self.assertEqual(self.desplegar_sniffer(self.json()), ["puesto", "ya_estaba"])  # ya decidido

    def test_en_uso_por_otro_programa(self):
        self.poner("conf/eth1/accept_ra", "0")
        self.poner("eth1.route", "")
        self.assertEqual(self.desplegar_sniffer(self.json())[0], "en_uso")
        self.assertIn("NetworkManager", self.syslog[0][1])

    def test_los_modos(self):
        for modo, sale in (("host-only", ["eth1"]), ("gateway-only", ["eth2", "eth1"]), ("dual", ["eth1", "eth2"])):
            self.assertEqual(ap.Captura.tarjetas(self.json(modo)), sale)

    def test_un_fallo_se_dice_y_no_cambia_el_despliegue(self):
        self.assertEqual(self.desplegar_sniffer(b'{"a": 1}'), ["error"])
        self.assertEqual(self.desplegar_sniffer(self.json(host_interface={"name": "../eth0"})), ["error"])
        self.assertEqual(self.desplegar_sniffer(self.json(host_interface={"name": "noesta"})), ["error", "puesto"])
        self.poner("ip_falla", "")
        self.poner("conf/eth1/accept_ra", "1")
        self.assertEqual(self.desplegar_sniffer(self.json()), ["error", "error"])
        self.assertEqual(self.valores()["eth1"], "1")
        os.unlink(os.path.join(self.d, "ip_falla"))
        self.captura.persistente = os.path.join(self.d, "no", "esta")
        self.assertEqual(self.desplegar_sniffer(self.json()), ["error", "error"])
        self.assertIn("al reiniciar", self.syslog[0][1])

    def test_sin_ipv6_y_otros_componentes(self):
        self.assertEqual(self.desplegar_sniffer(self.json(), "etcd-server"), [])
        self.captura.conf = os.path.join(self.d, "nada")
        self.assertEqual(self.desplegar_sniffer(self.json()), ["sin_ipv6", "sin_ipv6"])

    def test_el_json_del_repo(self):
        with open(os.path.join(RAIZ, "sniffer", "config", "sniffer.json"), "rb") as f:
            self.assertEqual(ap.Captura.tarjetas(f.read()), ["eth1", "eth2"])


class Isolate(Base):
    def test_lo_valida_el_firewall_con_su_json_desplegado(self):
        fw = json.dumps({"irp": {"isolate_json": self.destino("isolate")}}).encode()
        self.desplegar("firewall-acl-agent", fw)
        self.desplegar("isolate", b'{"a": 1}')
        self.assertEqual(self.orden("isolate", b'{"defecto": 1}'), 1, self.lineas)
        self.assertEqual(self.leer("isolate"), b'{"a": 1}')
        self.assertEqual(self.orden("isolate", b'{"a": 2}'), 0, self.lineas)
        self.assertEqual((self.leer("isolate"), self.leer("firewall-acl-agent")), (b'{"a": 2}', fw))
        self.assertEqual(self.reinicios(), 1)
        self.assertEqual(self.restos("isolate"), [])

    def test_antes_que_el_primer_firewall_json(self):
        self.assertEqual(self.orden("isolate", b'{"a": 2}'), 0, self.lineas)
        self.assertIn("sin firewall.json desplegado", self.lineas[-1])

    def test_firewall_json_sin_irp(self):
        self.desplegar("firewall-acl-agent", b"{}")
        self.desplegar("isolate", b'{"a": 1}')
        self.intacto("isolate", b'{"a": 1}', self.orden("isolate", b'{"a": 2}'), 3, "bloque irp")


class Configuracion(Base):
    def test_llamadas_malas(self):
        for argv in ([], ["otro"], ["sniffer", "x"], ["--help"], ["../sniffer"], [""]):
            with self.subTest(argv=argv):
                r = subprocess.run([sys.executable, "-I", os.path.join(AQUI, "argus_aplicar_config.py"), *argv],
                                   stdin=subprocess.DEVNULL, capture_output=True, check=False)
                self.assertEqual(r.returncode, 2)

    def test_un_componente_de_otra_maquina(self):
        self.assertEqual(self.orden("ml-detector", b"{}"), 3)
        self.assertIn("no es de esta máquina", self.lineas[-1])

    def test_configuracion_mala(self):
        buena = json.dumps(self.c)
        e = "etcd-server"
        casos = {
            "número como texto": lambda c: c.update(max_bytes="4096"), "booleano": lambda c: c.update(estable_s=True),
            "fuera de rango": lambda c: c.update(espera_validacion_s=0), "campo de más": lambda c: c.update(otro=1),
            "campo de menos": lambda c: c.pop("estable_s"), "sin componentes": lambda c: c.update(componentes={}),
            "estable no cabe": lambda c: c.update(estable_s=5),
            "nombre desconocido": lambda c: c["componentes"].update(otro=c["componentes"][e]),
            "ruta con ..": lambda c: c["componentes"][e].update(destino=self.d + "/etc/../x.json"),
            "destino fuera": lambda c: c["componentes"][e].update(destino="/etc/passwd.json"),
            "destino no json": lambda c: c["componentes"][e].update(destino=self.d + "/etc/x"),
            "modo para todos": lambda c: c["componentes"][e].update(modo="0644"),
            "arranque": lambda c: c["componentes"][e].update(arranque="tmux"),
            "unidad": lambda c: c["componentes"][e].update(unidad="--now.service"),
            "isolate solo": lambda c: c["componentes"].pop("firewall-acl-agent"),
        }
        for nombre, cambia in casos.items():
            with self.subTest(caso=nombre):
                self.c = json.loads(buena)
                cambia(self.c)
                self.guardar_config()
                self.assertEqual(self.orden(e, b"{}"), 3, self.lineas)
                self.assertIn("config.json", self.lineas[-1])

    def test_configuracion_que_puede_escribir_otro(self):
        os.chmod(self.conf, 0o666)
        self.assertEqual(self.orden("etcd-server", b"{}"), 3)
        self.assertIn("sin escritura para nadie más", self.lineas[-1])

    def test_la_del_repo_vale(self):
        ruta = os.path.join(self.d, "control.json")
        with open(os.path.join(RAIZ, "provisioning/aplicar-config/control.json"), encoding="utf-8") as f:
            self.poner("control.json", f.read())
        os.chmod(ruta, 0o644)
        c = ap.leer_config(ruta, dueno=os.geteuid())
        self.assertEqual(list(c["componentes"]), ["etcd-server"])

    def test_la_linea_es_una_sola_y_sin_comillas_de_mas(self):
        l = ap.linea("sniffer", "error", "no", "a", "b", "u", 'uno "dos"\ntres\x1b[31m')
        self.assertEqual(l.count('"'), 2)
        self.assertTrue(l.isprintable())


if __name__ == "__main__":
    unittest.main()
