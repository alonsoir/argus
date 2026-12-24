#!/usr/bin/env python3
"""scripts/despliegue/test_argus_etcd_nodo.py — [ARGUS-DEPLOY-LIMITADO-D366] tests de argus-etcd-nodo: unittest y biblioteca
estándar, con systemctl y etcdctl de mentira. Con un clúster de verdad lo prueban test-etcd-cluster y test-etcd-reinicio.
Uso: python3 -I scripts/despliegue/test_argus_etcd_nodo.py
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import stat
import tempfile
import unittest

AQUI = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("nodo", os.path.join(AQUI, "argus_etcd_nodo.py"))
en = importlib.util.module_from_spec(_s)
_s.loader.exec_module(en)

BUENO = {"nombre": "control-2", "nodos": {"control-1": "192.0.2.1", "control-2": "192.0.2.2"}, "token": "argus-hospital-lab",
         "heartbeat_ms": 100, "election_ms": 1000}
FALSO = """#!/bin/sh
echo "$(basename $0) $*" >> {d}/llamadas
for p in {d}/r/*; do
  [ -e "$p" ] || continue
  if printf '%s' "$*" | grep -q -- "$(head -n 1 "$p")"; then tail -n +3 "$p"; exit "$(sed -n 2p "$p")"; fi
done
exit 0
"""


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name
        os.mkdir(self.d + "/r")
        for n in ("systemctl", "etcdctl"):
            with open(f"{self.d}/{n}", "w", encoding="utf-8") as f:
                f.write(FALSO.format(d=self.d))
            os.chmod(f"{self.d}/{n}", 0o755)
        self.lineas = []
        self.n = en.Nodo(self.lineas.append, self.d + "/etcd.conf.yml", self.d + "/etcd.service", self.d + "/member",
                         self.d + "/marca", (self.d + "/etcd", self.d + "/tls"), (self.d + "/etcdctl",), self.d + "/systemctl",
                         (os.geteuid(), os.getegid()))

    def responde(self, patron, texto="", rc=0):
        with open(f"{self.d}/r/{len(os.listdir(self.d + '/r')):02d}", "w", encoding="utf-8") as f:
            f.write(f"{patron}\n{rc}\n{texto}\n")

    def orden(self, verbo, entrada=b""):
        self.lineas.clear()
        with contextlib.suppress(FileNotFoundError):
            os.unlink(self.d + "/llamadas")
        self.err = io.StringIO()
        with contextlib.redirect_stderr(self.err):
            return en.main([verbo], io.BytesIO(entrada), self.n, self.d + "/candado", os.geteuid())

    def aplicar(self, **cambios):
        return self.orden("aplicar", json.dumps({**BUENO, **cambios}).encode())

    def llamadas(self):
        try:
            with open(self.d + "/llamadas", encoding="utf-8") as f:
                return f.read().splitlines()
        except FileNotFoundError:
            return []

    def leer(self, n):
        with open(f"{self.d}/{n}", encoding="utf-8") as f:
            return f.read()


class Aplicar(Base):
    def test_escribe_la_configuracion_y_la_unidad(self):
        self.assertEqual(self.aplicar(), 0, self.err.getvalue())
        self.assertEqual(self.lineas[-1], "[ETCD-NODO] aplicar cambio=si")
        c = self.leer("etcd.conf.yml")
        for l in ("name: control-2", "advertise-client-urls: https://192.0.2.2:2381", "heartbeat-interval: 100",
                  "initial-cluster: control-1=https://192.0.2.1:2382,control-2=https://192.0.2.2:2382",
                  "initial-cluster-token: argus-hospital-lab"):
            self.assertIn(l + "\n", c)
        self.assertEqual(c.count("  client-cert-auth: true\n"), 2)
        self.assertEqual(stat.S_IMODE(os.stat(self.d + "/etcd.conf.yml").st_mode), 0o640)
        self.assertEqual(stat.S_IMODE(os.stat(self.d + "/etcd.service").st_mode), 0o644)
        self.assertEqual(self.llamadas(), ["systemctl daemon-reload"])

    def test_repetir_no_cambia_nada_una_vez_reiniciado(self):
        self.aplicar()
        self.assertEqual(self.orden("reiniciar"), 0)
        self.assertEqual(self.aplicar(), 0)
        self.assertEqual((self.lineas, self.llamadas()), (["[ETCD-NODO] aplicar cambio=no"], []))

    def test_si_nadie_lo_reinicio_lo_vuelve_a_decir(self):
        self.aplicar()
        self.assertEqual(self.aplicar(), 0)
        self.assertEqual(self.lineas, ["[ETCD-NODO] aplicar cambio=si"])

    def test_un_cambio_se_ve(self):
        self.aplicar()
        self.orden("reiniciar")
        self.aplicar(heartbeat_ms=150, election_ms=1500)
        self.assertIn("-heartbeat-interval: 100", self.lineas)
        self.assertIn("+heartbeat-interval: 150", self.lineas)

    def test_lo_que_no_vale_no_escribe_nada(self):
        nodos = BUENO["nodos"]
        malos = [{"nombre": "control-9"}, {"heartbeat_ms": 49}, {"heartbeat_ms": 1001}, {"heartbeat_ms": "100"},
                 {"heartbeat_ms": True}, {"election_ms": 499}, {"election_ms": 10001}, {"heartbeat_ms": 300}, {"token": "x"},
                 {"token": "argus-a\nclient-cert-auth: false"}, {"nodos": {}}, {"nodos": [1]}, {"otro": 1},
                 {"nodos": {**nodos, "x": "192.0.2.2"}}, {"nodos": {**nodos, "x": "192.0.2.300"}},
                 {"nodos": {**nodos, "x": "192.0.2.3:1,y=https://203.0.113.1"}}, {"nodos": {**nodos, "x y": "192.0.2.3"}},
                 {"nodos": {**nodos, "x": 3}}, {"nodos": {**nodos, "x\n": "192.0.2.3"}}]
        for m in malos:
            with self.subTest(malo=m):
                self.assertEqual(self.aplicar(**m), 1)
                self.assertIn("[ETCD-NODO] FALLA aplicar", self.err.getvalue())
        for b in (b"", b"{", b"[]", b"\xff", b" " * (en.MAX_BYTES + 1), b"[" * 60000):
            with self.subTest(malo=b[:9]):
                self.assertEqual(self.orden("aplicar", b), 1)
        self.assertEqual(sorted(os.listdir(self.d)), ["candado", "etcdctl", "r", "systemctl"])


class Servicio(Base):
    def test_arrancar(self):
        self.assertEqual(self.orden("arrancar"), 0)
        self.assertEqual(self.lineas, ["[ETCD-NODO] arrancar cambio=si"])
        self.assertIn("systemctl enable etcd.service", self.llamadas())
        self.assertIn("systemctl start etcd.service", self.llamadas())
        self.responde("is-enabled", "enabled")
        self.responde("is-active", "active")
        self.assertEqual(self.orden("arrancar"), 0)
        self.assertEqual(self.lineas, ["[ETCD-NODO] arrancar cambio=no"])
        self.assertEqual(len(self.llamadas()), 2)

    def test_arrancar_lo_que_ya_corre_no_borra_la_marca(self):
        self.aplicar()
        self.responde("is-enabled", "enabled")
        self.responde("is-active", "active")
        self.orden("arrancar")
        self.assertTrue(os.path.exists(self.d + "/marca"))

    def test_un_reinicio_que_falla(self):
        self.aplicar()
        self.responde("restart", rc=1)
        self.assertEqual(self.orden("reiniciar"), 1)
        self.assertTrue(os.path.exists(self.d + "/marca"))

    def test_estado(self):
        self.assertEqual(self.orden("estado"), 0)
        self.assertEqual(json.loads(self.lineas[0]), {"faltan": [self.d + "/etcd", self.d + "/tls"], "datos": False})
        for n in ("etcd", "tls", "member"):
            os.mkdir(f"{self.d}/{n}")
        self.orden("estado")
        self.assertEqual(json.loads(self.lineas[0]), {"faltan": [], "datos": True})


class Cluster(Base):
    def setUp(self):
        super().setUp()
        self.aplicar()

    def test_salud(self):
        self.responde("endpoint health", "https://192.0.2.1:2381 is healthy")
        self.assertEqual(self.orden("salud"), 0)
        self.assertEqual(self.llamadas(), ["etcdctl --endpoints=https://192.0.2.1:2381,https://192.0.2.2:2381 endpoint health"])
        os.unlink(self.d + "/r/00")
        self.responde("endpoint health", "unhealthy", 1)
        self.assertEqual(self.orden("salud"), 1)

    def test_rbac(self):
        self.responde("auth status", "Authentication Status: false")
        self.responde("user get root", rc=1)
        self.assertEqual(self.orden("rbac"), 0, self.err.getvalue())
        l = [re.sub(r"^etcdctl --endpoints=\S+ ", "", x) for x in self.llamadas()]
        self.assertIn("user add root --no-password", l)
        self.assertNotIn("user add etcd-server --no-password", l)
        self.assertIn("role grant-permission argus-rw readwrite /argus/ --prefix=true", l)
        self.assertEqual(l[-1], "auth enable")
        self.assertEqual(self.lineas[-1], "[ETCD-NODO] rbac cambio=si")

    def test_rbac_ya_activado_o_sin_saberlo(self):
        self.responde("auth status", "Authentication Status: true")
        self.assertEqual(self.orden("rbac"), 0)
        self.assertEqual((self.lineas[-1], len(self.llamadas())), ("[ETCD-NODO] rbac cambio=no", 1))
        os.unlink(self.d + "/r/00")
        self.responde("auth status", "context deadline exceeded", 1)
        self.assertEqual(self.orden("rbac"), 1)
        self.assertEqual(len(self.llamadas()), 1)

    def test_comprobar(self):
        ml = [{"ID": i, "name": f"control-{i}", "peerURLs": [f"https://192.0.2.{i}:2382"]} for i in (1, 2)]
        st = [{"Status": {"leader": 2, "raftTerm": 4, "raftIndex": 9 + i, "raftAppliedIndex": 7 + i}} for i in (1, 2)]

        def caso(ml, st):
            for f in os.listdir(self.d + "/r"):
                os.unlink(f"{self.d}/r/{f}")
            self.responde("member list", json.dumps({"members": ml}))
            self.responde("endpoint status", json.dumps(st))
            return self.orden("comprobar")
        self.assertEqual(caso(ml, st), 0, self.err.getvalue())
        self.assertEqual(self.lineas[-1], "[ETCD-CLUSTER] 2/2 miembros (control-1, control-2), líder control-2, term 4, índice aplicado 8..9")
        self.assertEqual(caso(ml[:1], st), 1)
        self.assertEqual(caso(ml, st[:1]), 1)
        self.assertEqual(caso(ml, []), 1)
        self.assertEqual(caso(ml, [st[0], {"Status": {**st[1]["Status"], "leader": 1}}]), 1)


class Llamada(unittest.TestCase):
    def test_solo_un_verbo(self):
        for a in ([], ["otro"], ["salud", "x"], ["--help"], ["_ctl"], ["__init__"]):
            with self.subTest(argv=a), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(en.main(a), 2)


if __name__ == "__main__":
    unittest.main()
