#!/usr/bin/python3 -I
"""scripts/despliegue/argus_etcd_nodo.py — [ARGUS-DEPLOY-LIMITADO-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 3: lo que
ansible/playbooks/etcd_cluster.yml hace como root en un nodo del plano de control, y nada más. En cada nodo, como
/usr/local/sbin/argus-etcd-nodo; argus-deploy solo puede llamarla con uno de estos verbos, sin más argumentos:

    estado      JSON: ficheros que faltan (binario, certificados) y si el miembro tiene datos
    aplicar     lee por la entrada estándar {"nombre", "nodos": {nombre: ip, …}, "token", "heartbeat_ms", "election_ms"} y
                escribe etcd.conf.yml y la unidad si cambian (con las diferencias por la salida)
    arrancar    habilita etcd y lo arranca, si no lo estaba
    reiniciar   lo reinicia
    miembros    JSON de `etcdctl member list`     (estos cuatro, en el nodo con el certificado del etcd-server)
    salud       lectura con quórum en todos los miembros: rc 0 si todos están sanos
    rbac        activa el RBAC, una vez por clúster
    comprobar   los miembros son los de la configuración, todos responden y hay un líder

Los que pueden cambiar algo acaban con «[ETCD-NODO] <verbo> cambio=si|no». El texto de etcd.conf.yml está aquí y no llega de
fuera: quien despliega elige nodos y tiempos, no rutas ni si se piden certificados. Si aplicar cambia algo y nadie reinicia
etcd después (el despliegue se cortó), queda una marca y el siguiente aplicar vuelve a decir cambio=si.

etcdctl se llama con sudo aunque esto ya sea root: Falco reconoce la lectura administrativa de etcd-server.key por su padre,
sudo (argus_lab_lectura_admin, [FALCO-SILENCIO-D325]); con otro padre es una alerta CRITICAL.
Código de salida: 0 bien; 1 no se pudo o no está bien; 2 mal llamado.
"""
import contextlib
import difflib
import fcntl
import grp
import ipaddress
import json
import os
import re
import subprocess
import sys

CONF = "/etc/etcd/etcd.conf.yml"
UNIDAD = "/etc/systemd/system/etcd.service"
DATOS = "/var/lib/etcd/member"
MARCA = "/var/lib/argus-etcd-nodo.pendiente"
CANDADO = "/run/argus-etcd-nodo.lock"
NECESARIOS = ("/usr/local/bin/etcd", "/etc/etcd/tls/ca.crt", "/etc/etcd/tls/etcd.crt", "/etc/etcd/tls/etcd.key")
ETCDCTL = ("/usr/bin/sudo", "-n", "/usr/local/bin/etcdctl", "--cacert=/etc/etcd/tls/ca.crt",
           "--cert=/etc/argus-pki/etcd-server.crt", "--key=/etc/argus-pki/etcd-server.key", "--command-timeout=5s")
NOMBRE = re.compile(r"[a-z0-9-]{1,32}")
TOKEN = re.compile(r"argus-[a-z0-9-]{1,64}")
MAX_BYTES = 65536  # la entrada de aplicar: unas decenas de nodos caben de sobra
ESPERA_S = 120  # ninguna orden externa se queda colgada

PLANTILLA_CONF = """\
# [ETCD-CLUSTER-D324] generado por argus-etcd-nodo (scripts/despliegue/argus_etcd_nodo.py); no editar a mano
# Miembro {nombre} del clúster de {n} (argus_control_nodos del group_vars).
# initial-cluster* solo cuenta en el primer arranque (directorio de datos vacío); luego manda el clúster.
name: {nombre}
data-dir: /var/lib/etcd
listen-client-urls: https://{ip}:2381,https://127.0.0.1:2381
advertise-client-urls: https://{ip}:2381
listen-peer-urls: https://{ip}:2382
initial-advertise-peer-urls: https://{ip}:2382
initial-cluster: {cluster}
initial-cluster-state: new
initial-cluster-token: {token}
# Tiempos de Raft en ms (etcd_heartbeat_interval_ms y etcd_election_timeout_ms del group_vars)
heartbeat-interval: {hb}
election-timeout: {el}
client-transport-security:
  cert-file: /etc/etcd/tls/etcd.crt
  key-file: /etc/etcd/tls/etcd.key
  trusted-ca-file: /etc/etcd/tls/ca.crt
  client-cert-auth: true
peer-transport-security:
  cert-file: /etc/etcd/tls/etcd.crt
  key-file: /etc/etcd/tls/etcd.key
  trusted-ca-file: /etc/etcd/tls/ca.crt
  client-cert-auth: true
"""
PLANTILLA_UNIDAD = """\
# [ETCD-CLUSTER-D324] generado por argus-etcd-nodo (scripts/despliegue/argus_etcd_nodo.py); no editar a mano
[Unit]
Description=etcd del plano de control de aRGus (miembro {nombre}) [ETCD-CLUSTER-D324]
After=network-online.target
Wants=network-online.target
[Service]
User=etcd
Group=etcd
ExecStart=/usr/local/bin/etcd --config-file {conf}
Restart=on-failure
RestartSec=2
LimitNOFILE=65536
[Install]
WantedBy=multi-user.target
"""


class Fallo(Exception):
    pass


def orden(args):
    """(rc, stdout, stderr); no lanza si la orden falla, solo si no se puede ejecutar o no acaba."""
    try:
        r = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=ESPERA_S, check=False,
                           env={"PATH": "/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"})
    except subprocess.TimeoutExpired:
        raise Fallo(f"{args[0]} no acaba en {ESPERA_S} s") from None
    except OSError as e:
        raise Fallo(f"{args[0]}: {e.strerror}") from None
    return r.returncode, r.stdout, r.stderr


def exigir(args):
    rc, out, err = orden(args)
    if rc != 0:
        raise Fallo(f"{' '.join(args)}: rc {rc}: {(err.strip() or out.strip())[-400:]}")
    return out


def pedido(datos):
    """Comprueba lo que llega a aplicar. Lanza Fallo con el campo y lo que se espera."""
    if len(datos) > MAX_BYTES:
        raise Fallo(f"la entrada pasa de {MAX_BYTES} bytes")
    try:
        p = json.loads(datos.decode("utf-8"))
    except (ValueError, RecursionError) as e:
        raise Fallo(f"la entrada no es JSON: {e}") from None
    campos = {"nombre", "nodos", "token", "heartbeat_ms", "election_ms"}
    if not isinstance(p, dict) or set(p) != campos:
        raise Fallo("se esperan justo los campos " + ", ".join(sorted(campos)))

    def entero(k, mi, ma):
        if type(p[k]) is not int or not mi <= p[k] <= ma:
            raise Fallo(f"{k}={p[k]!r} no vale (entero en [{mi}, {ma}])")
    entero("heartbeat_ms", 50, 1000)
    entero("election_ms", 500, 10000)
    if p["election_ms"] < 5 * p["heartbeat_ms"]:
        raise Fallo(f"election_ms={p['election_ms']} tiene que ser al menos 5 x heartbeat_ms={p['heartbeat_ms']}")
    if not isinstance(p["token"], str) or not TOKEN.fullmatch(p["token"]):
        raise Fallo(f"token={p['token']!r} no vale (argus-<hospital>)")
    n = p["nodos"]
    if not isinstance(n, dict) or not n:
        raise Fallo("nodos: se espera un objeto {nombre: ip} con al menos un nodo")
    for nombre, ip in n.items():
        if not NOMBRE.fullmatch(nombre):
            raise Fallo(f"nodos: el nombre {nombre!r} no vale ([a-z0-9-], de 1 a 32)")
        try:
            if not isinstance(ip, str) or str(ipaddress.IPv4Address(ip)) != ip:
                raise ValueError
        except ValueError:
            raise Fallo(f"nodos.{nombre}={ip!r} no es una IPv4") from None
    if len(set(n.values())) != len(n):
        raise Fallo("nodos: hay una IP repetida")
    if p["nombre"] not in n:
        raise Fallo(f"nombre={p['nombre']!r} no está en nodos")
    return p


class Nodo:
    def __init__(self, salida=print, conf=CONF, unidad=UNIDAD, datos=DATOS, marca=MARCA, necesarios=NECESARIOS, etcdctl=ETCDCTL,
                 systemctl="/usr/bin/systemctl", dueno=(0, None)):
        self.salida, self.conf, self.unidad, self.datos, self.marca = salida, conf, unidad, datos, marca
        self.necesarios, self.etcdctl, self.systemctl, self.dueno = necesarios, etcdctl, systemctl, dueno

    def _fin(self, verbo, cambio):
        self.salida(f"[ETCD-NODO] {verbo} cambio={'si' if cambio else 'no'}")

    # ── este nodo ────────────────────────────────────────────────────────────────────────────────────────────────────
    def estado(self):
        # lexists no abre el fichero: abrir etcd.key es una CRITICAL de Falco
        self.salida(json.dumps({"faltan": [f for f in self.necesarios if not os.path.lexists(f)],
                                "datos": os.path.lexists(self.datos)}))

    def _poner(self, ruta, texto, modo, gid):
        try:
            with open(ruta, encoding="utf-8") as f:
                antes = f.read()
        except FileNotFoundError:
            antes = ""
        if antes == texto and not os.path.islink(ruta):
            return False
        for l in difflib.unified_diff(antes.splitlines(), texto.splitlines(), ruta + " (antes)", ruta, lineterm="", n=0):
            self.salida(l)
        tmp = ruta + ".nuevo"
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()
            os.fchown(f.fileno(), self.dueno[0], gid)
            os.fchmod(f.fileno(), modo)
            os.fsync(f.fileno())
        with open(self.marca, "w", encoding="utf-8"):
            pass
        os.replace(tmp, ruta)
        return True

    def aplicar(self, datos):
        p = pedido(datos)
        gid = self.dueno[1] if self.dueno[1] is not None else grp.getgrnam("etcd").gr_gid
        conf = PLANTILLA_CONF.format(
            nombre=p["nombre"], n=len(p["nodos"]), ip=p["nodos"][p["nombre"]], token=p["token"], hb=p["heartbeat_ms"],
            el=p["election_ms"], cluster=",".join(f"{n}=https://{ip}:2382" for n, ip in p["nodos"].items()))
        c = self._poner(self.conf, conf, 0o640, gid)
        u = self._poner(self.unidad, PLANTILLA_UNIDAD.format(nombre=p["nombre"], conf=self.conf), 0o644, self.dueno[1] or 0)
        cambio = c or u or os.path.exists(self.marca)
        if cambio:
            exigir([self.systemctl, "daemon-reload"])
        self._fin("aplicar", cambio)

    def _usada(self):
        with contextlib.suppress(FileNotFoundError):
            os.unlink(self.marca)

    def arrancar(self):
        habilitada = orden([self.systemctl, "is-enabled", "etcd.service"])[1].strip() == "enabled"
        activa = orden([self.systemctl, "is-active", "etcd.service"])[1].strip() == "active"
        if not habilitada:
            exigir([self.systemctl, "enable", "etcd.service"])
        if not activa:
            exigir([self.systemctl, "start", "etcd.service"])
            self._usada()
        self._fin("arrancar", not (habilitada and activa))

    def reiniciar(self):
        exigir([self.systemctl, "restart", "etcd.service"])
        self._usada()
        self._fin("reiniciar", True)

    # ── el clúster ───────────────────────────────────────────────────────────────────────────────────────────────────
    def _nodos(self):
        """{nombre: URL de peer} de la configuración puesta en este nodo."""
        try:
            with open(self.conf, encoding="utf-8") as f:
                m = re.search(r"^initial-cluster: (\S+)$", f.read(), re.M)
        except OSError as e:
            raise Fallo(f"{self.conf}: {e.strerror}") from None
        if not m:
            raise Fallo(f"{self.conf} no tiene initial-cluster")
        return dict(x.split("=", 1) for x in m.group(1).split(","))

    def _ctl(self, *args):
        puntos = ",".join(re.sub(r":2382$", ":2381", u) for u in self._nodos().values())
        return [*self.etcdctl, "--endpoints=" + puntos, *args]

    def miembros(self):
        self.salida(exigir(self._ctl("member", "list", "-w", "json")).strip())

    def salud(self):
        rc, out, err = orden(self._ctl("endpoint", "health"))
        self.salida((out + err).strip())
        if rc != 0:
            raise Fallo("no todos los miembros están sanos")

    def rbac(self):
        """El de siempre [ETCD-LOCAL-D312]: el CN del certificado es el usuario; etcd-server solo lee y escribe bajo /argus/;
        root, sin contraseña y sin certificado CN=root emitido. Con quórum."""
        _, out, err = orden(self._ctl("auth", "status"))
        if "Authentication Status: true" in out or "permission denied" in out + err:
            self.salida("RBAC ya activado")
            return self._fin("rbac", False)
        if "Authentication Status: false" not in out:
            raise Fallo(f"auth status inesperado: {(out + err).strip()[-400:]}")

        def falta(*args):
            return orden(self._ctl(*args))[0] != 0
        if falta("user", "get", "root"):
            exigir(self._ctl("user", "add", "root", "--no-password"))
        exigir(self._ctl("user", "grant-role", "root", "root"))
        if falta("role", "get", "argus-rw"):
            exigir(self._ctl("role", "add", "argus-rw"))
        exigir(self._ctl("role", "grant-permission", "argus-rw", "readwrite", "/argus/", "--prefix=true"))
        if falta("user", "get", "etcd-server"):
            exigir(self._ctl("user", "add", "etcd-server", "--no-password"))
        exigir(self._ctl("user", "grant-role", "etcd-server", "argus-rw"))
        exigir(self._ctl("auth", "enable"))
        self.salida("RBAC activado (etcd-server: readwrite /argus/; root sin certificado emitido)")
        return self._fin("rbac", True)

    def comprobar(self):
        esperados = self._nodos()
        ml = json.loads(exigir(self._ctl("member", "list", "-w", "json")))["members"]
        st = [s["Status"] for s in json.loads(exigir(self._ctl("endpoint", "status", "-w", "json")))]
        reales = {m.get("name", "?"): (m.get("peerURLs") or ["?"])[0] for m in ml}
        lideres = {s["leader"] for s in st}
        nombres = {m["ID"]: m.get("name", "?") for m in ml}
        aplicados = sorted(s.get("raftAppliedIndex", s["raftIndex"]) for s in st)
        mal = []
        if reales != esperados:
            mal.append(f"miembros {reales}, esperados {esperados}")
        if len(st) != len(esperados):
            mal.append(f"responden {len(st)} de {len(esperados)}")
        if len(lideres) != 1:
            mal.append(f"líderes {sorted(lideres)}")
        lider = nombres.get(next(iter(lideres)), "?") if len(lideres) == 1 else "?"
        term, rango = (st[0]["raftTerm"], f"{aplicados[0]}..{aplicados[-1]}") if st else ("?", "?")
        self.salida(f"[ETCD-CLUSTER] {len(st)}/{len(esperados)} miembros ({', '.join(sorted(reales))}), líder {lider}, "
                    f"term {term}, índice aplicado {rango}")
        if mal:
            raise Fallo("; ".join(mal))


VERBOS = ("estado", "aplicar", "arrancar", "reiniciar", "miembros", "salud", "rbac", "comprobar")


def main(argv, entrada=None, nodo=None, candado=CANDADO, dueno=0):
    if len(argv) != 1 or argv[0] not in VERBOS:
        print("uso: argus-etcd-nodo " + "|".join(VERBOS), file=sys.stderr)
        return 2
    if os.geteuid() != dueno:
        print("argus-etcd-nodo: hace falta root (sudo)", file=sys.stderr)
        return 2
    verbo = argv[0]
    nodo = nodo or Nodo()
    try:
        if verbo in ("aplicar", "arrancar", "reiniciar"):
            datos = ((entrada or sys.stdin.buffer).read(MAX_BYTES + 1),) if verbo == "aplicar" else ()
            fd = os.open(candado, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                getattr(nodo, verbo)(*datos)
            except BlockingIOError:
                raise Fallo("otro despliegue está en marcha en este nodo") from None
            finally:
                os.close(fd)
        else:
            getattr(nodo, verbo)()
    except (Fallo, OSError, ValueError, KeyError) as e:
        print(f"[ETCD-NODO] FALLA {verbo}: {e}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
