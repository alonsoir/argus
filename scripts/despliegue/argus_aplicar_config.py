#!/usr/bin/python3 -I
"""scripts/despliegue/argus_aplicar_config.py — [APLICAR-CONFIG-D366] DEBT-DESPLIEGUE-SIN-ROOT-001, PR 2 (opción A,
decisión de Alonso DAY364): la única orden con sudo del despliegue. Valida el JSON de un componente con el propio
componente, lo aplica y lo reinicia. En cada máquina, como /usr/local/sbin/argus-aplicar-config:

    sudo -n /usr/local/sbin/argus-aplicar-config COMPONENTE < fichero.json

COMPONENTE es uno de COMPONENTES y tiene que estar en la configuración de esta máquina. El JSON entra por la entrada
estándar: quien llama no elige rutas, ni binarios, ni opciones. Todo eso está en /etc/argus-aplicar-config/config.json
(de root; en el repo, provisioning/aplicar-config/). Sin configuración sana no se hace nada: aquí un defecto en el código
sería adivinar qué fichero se escribe y qué servicio se reinicia.

Pasos: 1 JSON estricto (UTF-8, un objeto, sin claves repetidas ni texto detrás). 2 --check-config del componente con el
fichero nuevo, al lado del destino. 3 cambio atómico. 4 si lo arranca systemd, reinicio y comprobación: el mismo proceso
en marcha durante estable_s. 5 si no arranca, vuelve el JSON anterior y se reinicia con él: la máquina no se queda sin
protección por un despliegue (decisión de Alonso DAY366), y sale una línea crítica que Wazuh convierte en alerta.

«arranque» dice quién arranca el componente: "systemd", o "manual" (el lab: el Makefile, en tmux; decisión de Alonso
DAY356). Con "manual" el fichero se aplica y se dice reinicio=pendiente. Si no coincide con lo que hay en la máquina (se
espera systemd y la unidad no está habilitada, o al revés), es un error y no se toca nada.

isolate (isolate.json) no tiene --check-config propio: lo valida el firewall, con una copia de su firewall.json desplegado
que apunta al isolate.json nuevo. Si todavía no hay firewall.json, solo se comprueba que es JSON estricto: lo validará el
firewall.json cuando llegue, que se valida con el isolate.json que esté puesto.

Con sniffer.json, además, las tarjetas que aRGus vigila (deployment) dejan de aceptar anuncios de router IPv6, ahora y tras un
reinicio (PERSISTENTE) [CAPTURA-IPV6-D373]. Si una ya usa una ruta o una dirección aprendidas así, no se toca: se avisa al
administrador y decide él (opción A de Alonso, DAY373; regla 100566 de Wazuh, que llega a Discord). Una línea por tarjeta, antes de
la final; no cambia el resultado del despliegue:
    [CAPTURA-IPV6] comp=sniffer tarjeta=… captura=puesto|ya_estaba|en_uso|sin_ipv6|error msg="…"

Una línea final por salida estándar y por syslog (identificador argus-aplicar-config; reglas 100560-100565 de Wazuh):
    [APLICAR-CONFIG] comp=… resultado=… reinicio=… antes=<sha256> despues=<sha256> usuario=… id=… msg="…"
Código de salida y resultado:
    0 aplicado | sin_cambios      1 rechazado (no se ha tocado nada)     2 mal llamado
    3 error (no se ha tocado nada)   4 vuelta_atras (sigue el JSON anterior)   5 sin_servicio (el componente no arranca)
"""
import contextlib
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import syslog
import tempfile
import time

COMPONENTES = ("etcd-server", "sniffer", "ml-detector", "isolate", "firewall-acl-agent")
CONFIG = "/etc/argus-aplicar-config/config.json"
ESTADO = "/var/lib/argus-aplicar-config"
CANDADO = "/run/argus-aplicar-config.lock"
SYSTEMCTL = "/usr/bin/systemctl"
IP = "/usr/bin/ip"
CONF_IPV6 = "/proc/sys/net/ipv6/conf"
PERSISTENTE = "/etc/sysctl.d/99-z-argus-captura.conf"  # detrás de 99-sysctl.conf (/etc/sysctl.conf): manda el último
PREFIJO = "/etc/ml-defender/"
# campo: (mínimo, máximo), enteros y obligatorios
NUMEROS = {"max_bytes": (1024, 16777216), "espera_validacion_s": (1, 300), "espera_arranque_s": (5, 600),
           "estable_s": (1, 120), "espera_turno_s": (1, 600)}
CAMPOS = {"binario", "bibliotecas", "destino", "modo", "arranque", "unidad"}
SALIDA = {"aplicado": 0, "sin_cambios": 0, "rechazado": 1, "error": 3, "vuelta_atras": 4, "sin_servicio": 5}
PRIORIDAD = {"aplicado": syslog.LOG_NOTICE, "sin_cambios": syslog.LOG_INFO, "rechazado": syslog.LOG_WARNING,
             "error": syslog.LOG_ERR, "vuelta_atras": syslog.LOG_CRIT, "sin_servicio": syslog.LOG_ALERT,
             "puesto": syslog.LOG_NOTICE, "ya_estaba": syslog.LOG_INFO, "sin_ipv6": syslog.LOG_INFO, "en_uso": syslog.LOG_CRIT}


class Rechazado(Exception):
    """El JSON no vale: no se ha tocado nada."""


class Fallo(Exception):
    """La máquina o la configuración de la orden no están como deben: no se ha tocado nada."""


def sha(datos):
    return hashlib.sha256(datos).hexdigest() if datos is not None else "ninguno"


def _sin_repetidas(pares):
    d = dict(pares)
    if len(d) != len(pares):
        vistas = set()
        rep = sorted({k for k, _ in pares if k in vistas or vistas.add(k)})
        raise ValueError("clave repetida: " + ", ".join(rep))
    return d


def _constante(c):
    raise ValueError(f"{c} no es JSON")


def leer_json(datos):
    """JSON estricto, y un objeto. jsoncpp acepta más (DEBT-CONFIG-JSON-ESTRICTO-001): aquí no pasa. Lanza ValueError."""
    try:
        d = json.loads(datos.decode("utf-8"), object_pairs_hook=_sin_repetidas, parse_constant=_constante)
    except RecursionError:
        raise ValueError("demasiados niveles") from None
    if not isinstance(d, dict):
        raise ValueError("no es un objeto JSON")
    return d


def _solo_de_root(ruta, dueno):
    """El fichero o directorio es del dueño (root), no es un enlace y nadie más escribe en él."""
    try:
        s = os.lstat(ruta)
    except OSError as e:
        raise Fallo(f"{ruta}: {e.strerror}") from None
    if stat.S_ISLNK(s.st_mode):
        raise Fallo(f"{ruta} es un enlace")
    if s.st_uid != dueno or s.st_mode & 0o022:
        raise Fallo(f"{ruta} tiene que ser de root y sin escritura para nadie más (es {s.st_uid}, {stat.S_IMODE(s.st_mode):04o})")


def leer_config(ruta, prefijo=PREFIJO, dueno=0):
    """La configuración de esta máquina, comprobada entera. Lanza Fallo con el campo, lo que hay y lo que se espera."""
    _solo_de_root(ruta, dueno)
    try:
        with open(ruta, "rb") as f:
            c = leer_json(f.read())
    except (OSError, ValueError) as e:
        raise Fallo(f"{ruta}: {e}") from None

    def mal(campo, valor, formato):
        raise Fallo(f"{ruta}: {campo}={valor!r} no vale ({formato})")

    esperados = set(NUMEROS) | {"componentes"}
    if set(c) != esperados:
        raise Fallo(f"{ruta}: campos que faltan o sobran: {', '.join(sorted(set(c) ^ esperados))}")
    for k, (mi, ma) in NUMEROS.items():
        if type(c[k]) is not int or not mi <= c[k] <= ma:
            mal(k, c[k], f"entero en [{mi}, {ma}]")
    if c["estable_s"] >= c["espera_arranque_s"]:
        mal("estable_s", c["estable_s"], "menor que espera_arranque_s")
    if not isinstance(c["componentes"], dict) or not c["componentes"]:
        mal("componentes", c["componentes"], "un objeto con al menos un componente")
    for nombre, p in c["componentes"].items():
        if nombre not in COMPONENTES:
            mal("componentes", nombre, "uno de " + ", ".join(COMPONENTES))
        if not isinstance(p, dict) or set(p) != CAMPOS:
            mal(f"componentes.{nombre}", sorted(p) if isinstance(p, dict) else p, "los campos " + ", ".join(sorted(CAMPOS)))
        for k in ("binario", "bibliotecas", "destino"):
            v = p[k]
            if not isinstance(v, str) or not v.startswith("/") or os.path.normpath(v) != v:
                mal(f"componentes.{nombre}.{k}", v, "ruta absoluta y normalizada")
        if not p["destino"].startswith(prefijo) or not p["destino"].endswith(".json"):
            mal(f"componentes.{nombre}.destino", p["destino"], f"un .json bajo {prefijo}")
        if not isinstance(p["modo"], str) or not re.fullmatch(r"0[46][04]0", p["modo"]):
            mal(f"componentes.{nombre}.modo", p["modo"], '"0400", "0440", "0600" o "0640"')
        if p["arranque"] not in ("systemd", "manual"):
            mal(f"componentes.{nombre}.arranque", p["arranque"], '"systemd" o "manual"')
        if not isinstance(p["unidad"], str) or not re.fullmatch(r"[a-z][a-z0-9-]*\.service", p["unidad"]):
            mal(f"componentes.{nombre}.unidad", p["unidad"], "nombre.service")
    if "isolate" in c["componentes"] and "firewall-acl-agent" not in c["componentes"]:
        mal("componentes", sorted(c["componentes"]), "isolate necesita firewall-acl-agent, que es quien lo valida")
    return c


def leer_entrada(f, maximo):
    datos = f.read(maximo + 1)
    if len(datos) > maximo:
        raise Rechazado(f"el JSON pasa de max_bytes={maximo}")
    if not datos.strip():
        raise Rechazado("no ha llegado ningún JSON por la entrada estándar")
    return datos


def escribir(ruta, datos, modo):
    """Fichero nuevo (falla si existe), en el disco al volver."""
    fd = os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(datos)
        f.flush()
        os.fchmod(f.fileno(), modo)
        os.fsync(f.fileno())


def sincronizar(directorio):
    fd = os.open(directorio, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class Orden:
    def __init__(self, comp, config, estado=ESTADO, systemctl=SYSTEMCTL, prefijo=PREFIJO, dueno=0,
                 salida=print):
        self.prefijo = prefijo
        self.comp, self.c, self.systemctl, self.dueno, self.salida = comp, config, systemctl, dueno, salida
        self.p = config["componentes"][comp]
        self.destino = self.p["destino"]
        self.dir = os.path.dirname(self.destino)
        self.estado = estado
        self.tocado = False
        self.marca = os.path.join(estado, comp + ".pendiente")  # aplicado, pero sin saber si el componente ya lo usa
        self.copia = os.path.join(estado, comp + ".anterior.json")

    # ── lo que hay ───────────────────────────────────────────────────────────────────────────────────────────────────
    def _systemctl(self, *args, espera=30):
        try:
            return subprocess.run([self.systemctl, *args], stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  timeout=espera, env={"PATH": "/usr/sbin:/usr/bin", "LC_ALL": "C"}, check=False)
        except (OSError, subprocess.TimeoutExpired) as e:
            return subprocess.CompletedProcess(args, 124, "", str(e))

    def _unidad(self):
        r = self._systemctl("show", "-p", "ActiveState", "-p", "MainPID", self.p["unidad"])
        return dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)

    def comprobar_arranque(self):
        habilitada = self._systemctl("is-enabled", self.p["unidad"]).stdout.strip()
        activa = self._unidad().get("ActiveState") not in ("inactive", "failed", None)
        if self.p["arranque"] == "systemd" and habilitada != "enabled":
            raise Fallo(f"arranque=systemd, pero {self.p['unidad']} no está habilitada ({habilitada or 'no existe'})")
        if self.p["arranque"] == "manual" and (habilitada == "enabled" or activa):
            raise Fallo(f"arranque=manual, pero a {self.p['unidad']} la lleva systemd ({habilitada or 'no existe'}, "
                        f"{'activa' if activa else 'parada'})")

    def leer_actual(self):
        """Los bytes del JSON desplegado, o None si no hay."""
        d = self.dir + "/"
        while d.startswith(self.prefijo):  # quien pudiera escribir en ellos cambiaría el fichero sin esta orden
            _solo_de_root(d.rstrip("/"), self.dueno)
            d = os.path.dirname(d.rstrip("/")) + "/"
        try:
            s = os.lstat(self.destino)
        except FileNotFoundError:
            return None
        if stat.S_ISLNK(s.st_mode):
            raise Fallo(f"{self.destino} es un enlace a {os.readlink(self.destino)}: este fichero no lo lleva el despliegue")
        if not stat.S_ISREG(s.st_mode):
            raise Fallo(f"{self.destino} no es un fichero")
        with open(self.destino, "rb") as f:
            return f.read()

    # ── validar ──────────────────────────────────────────────────────────────────────────────────────────────────────
    def _check(self, comp, ruta):
        p = self.c["componentes"][comp]
        try:
            r = subprocess.run([p["binario"], "--check-config", "-c", ruta], stdin=subprocess.DEVNULL, cwd="/",
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=self.c["espera_validacion_s"],
                               env={"PATH": "/usr/sbin:/usr/bin", "LD_LIBRARY_PATH": p["bibliotecas"]}, check=False)
        except subprocess.TimeoutExpired:
            raise Fallo(f"{comp} --check-config no acaba en espera_validacion_s={self.c['espera_validacion_s']}") from None
        except OSError as e:
            raise Fallo(f"no se puede ejecutar {p['binario']}: {e.strerror}") from None
        self.salida(r.stdout.decode("utf-8", "replace").rstrip("\n"))
        if r.returncode < 0:
            raise Fallo(f"{comp} --check-config murió con la señal {-r.returncode}")
        if r.returncode != 0:
            raise Rechazado(f"{comp} --check-config lo rechaza (rc {r.returncode}; los campos, arriba)")

    def validar(self, nuevo, tmp):
        """nuevo: ruta del candidato, dentro del directorio temporal tmp."""
        if self.comp != "isolate":
            self._check(self.comp, nuevo)
            return ""
        base = self.c["componentes"]["firewall-acl-agent"]["destino"]
        try:
            with open(base, "rb") as f:
                fw = leer_json(f.read())
        except FileNotFoundError:
            return "; sin firewall.json desplegado, solo se ha comprobado que es JSON: lo validará el firewall.json"
        except (OSError, ValueError) as e:
            raise Fallo(f"{base}: {e}") from None
        if not isinstance(fw.get("irp"), dict):
            raise Fallo(f"{base} no tiene el bloque irp")
        fw["irp"]["isolate_json"] = nuevo
        pareja = os.path.join(tmp, "firewall-con-isolate-nuevo.json")
        escribir(pareja, json.dumps(fw, ensure_ascii=False).encode("utf-8"), 0o600)
        self._check("firewall-acl-agent", pareja)
        return ""

    # ── aplicar ──────────────────────────────────────────────────────────────────────────────────────────────────────
    def _poner(self, preparado):
        os.replace(preparado, self.destino)
        sincronizar(self.dir)

    def _limpiar_restos(self):
        """Los temporales de una ejecución que murió a la fuerza; con el turno cogido no hay ninguna otra."""
        for n in os.listdir(self.dir):
            if n.startswith(".argus-aplicar-"):
                shutil.rmtree(os.path.join(self.dir, n))

    def _guardar(self, ruta, datos):
        tmp = ruta + ".tmp"
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        escribir(tmp, datos, 0o600)
        os.replace(tmp, ruta)
        sincronizar(self.estado)

    def arranca(self):
        """Reinicia la unidad y espera a verla con el mismo proceso durante estable_s. Restart=always vuelve a levantar un
        componente que se cae: active en un instante no dice nada."""
        self._systemctl("reset-failed", self.p["unidad"])
        r = self._systemctl("restart", self.p["unidad"], espera=self.c["espera_arranque_s"])
        if r.returncode != 0:
            self.salida(f"systemctl restart {self.p['unidad']}: rc {r.returncode} {r.stderr.strip()}")
            return False
        fin = time.monotonic() + self.c["espera_arranque_s"]
        pid, desde = None, 0.0
        while time.monotonic() < fin:
            u = self._unidad()
            visto = u.get("MainPID", "0") if u.get("ActiveState") == "active" else "0"
            if visto == "0" or visto != pid:
                pid, desde = (visto if visto != "0" else None), time.monotonic()
            elif time.monotonic() - desde >= self.c["estable_s"]:
                return True
            time.sleep(0.25)
        self.salida(f"{self.p['unidad']} no se queda en marcha {self.c['estable_s']} s seguidos (journalctl -u {self.p['unidad']})")
        return False

    def ejecutar(self, datos):
        """Devuelve (resultado, reinicio, antes, despues, mensaje)."""
        try:
            leer_json(datos)
        except ValueError as e:
            raise Rechazado(f"no es JSON estricto: {e}") from None
        self.comprobar_arranque()
        antes = self.leer_actual()
        self._limpiar_restos()
        with tempfile.TemporaryDirectory(prefix=".argus-aplicar-", dir=self.dir) as tmp:
            nuevo = os.path.join(tmp, os.path.basename(self.destino))
            escribir(nuevo, datos, 0o600)
            nota = self.validar(nuevo, tmp)
            try:
                return self._aplicar(datos, antes, tmp, nota)
            except OSError as e:
                if not self.tocado:
                    raise
                return ("sin_servicio", "fallido", antes, datos,
                        f"URGENTE: fallo a mitad del cambio ({e}): no se sabe con qué JSON ha quedado {self.p['unidad']} ni si está en marcha")

    def _aplicar(self, datos, antes, tmp, nota):
        systemd, modo = self.p["arranque"] == "systemd", int(self.p["modo"], 8)
        if antes == datos and not os.path.exists(self.marca):
            os.chmod(self.destino, modo)
            if not systemd:
                return ("sin_cambios", "no", antes, datos,
                        "ya estaba aplicado; este componente no lo arranca systemd: lo usa si se ha reiniciado después" + nota)
            if self._unidad().get("ActiveState") == "active":
                return "sin_cambios", "no", antes, datos, "ya estaba aplicado y el componente está en marcha" + nota
            # el fichero ya era este, pero el componente está caído: se arranca
        # Todo lo que ocupa disco se escribe antes de tocar nada, también la vuelta atrás: con el disco lleno se falla aquí
        aplicar, volver = os.path.join(tmp, "aplicar"), os.path.join(tmp, "volver")
        escribir(aplicar, datos, modo)
        if antes is not None and antes != datos:
            escribir(volver, antes, modo)
            self._guardar(self.copia, antes)
        # Desde aquí nada lo deja a medias: ni el corte de la sesión SSH ni una señal. Tras un corte de corriente, la marca
        # hace que la siguiente vez se reinicie aunque el fichero ya sea el mismo
        for s in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGPIPE):
            signal.signal(s, signal.SIG_IGN)
        if systemd:
            self._guardar(self.marca, sha(datos).encode() + b"\n")
        self.tocado = True
        self._poner(aplicar)
        if not systemd:
            return ("aplicado", "pendiente", antes, datos,
                    "aplicado; este componente no lo arranca systemd: falta reiniciarlo para que lo use" + nota)
        if self.arranca():
            os.unlink(self.marca)
            return "aplicado", "hecho", antes, datos, "aplicado y en marcha" + nota
        if antes is None or antes == datos:
            return ("sin_servicio", "fallido", antes, datos,
                    f"URGENTE: el componente no arranca y no hay un JSON anterior al que volver: {self.p['unidad']} caída")
        self._poner(volver)
        if self.arranca():
            os.unlink(self.marca)
            return ("vuelta_atras", "hecho", antes, antes,
                    f"URGENTE: con el JSON nuevo ({sha(datos)}) el componente no arranca; sigue en marcha con el anterior")
        return ("sin_servicio", "fallido", antes, antes,
                f"URGENTE: el componente no arranca ni con el JSON nuevo ({sha(datos)}) ni con el anterior, que queda puesto: "
                f"{self.p['unidad']} caída")


class Captura:
    """[CAPTURA-IPV6-D373] las tarjetas de captura no aceptan anuncios de router. ejecutar() no lanza: el JSON ya está aplicado."""
    def __init__(self, conf=CONF_IPV6, ip=IP, persistente=PERSISTENTE):
        self.conf, self.ip, self.persistente = conf, ip, persistente

    @staticmethod
    def tarjetas(datos):
        """Las que usa el sniffer con este JSON, ya validado por --check-config (deployment._doc_mode en sniffer.json)."""
        d = leer_json(datos)["deployment"]
        claves = {"host-only": ["host_interface"], "gateway-only": ["gateway_interface"],
                  "dual": ["host_interface", "gateway_interface"]}[d["mode"]]
        if d["mode"] == "gateway-only" and "host_interface" in d:
            claves.append("host_interface")
        n = [d[k]["name"] for k in claves]
        for x in n:
            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", x) or x in (".", "..", "all", "default"):
                raise ValueError(f"nombre de tarjeta {x!r}")
        return list(dict.fromkeys(n))

    def _ip(self, *args):
        r = subprocess.run([self.ip, "-6", "-o", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10,
                           env={"PATH": "/usr/sbin:/usr/bin", "LC_ALL": "C"}, check=False)
        if r.returncode != 0:
            raise OSError(f"ip -6 {' '.join(args)}: rc {r.returncode} {r.stderr.strip()}")
        return bool(r.stdout.strip())

    def _guardadas(self):
        try:
            with open(self.persistente, encoding="utf-8") as f:
                return set(re.findall(r"^net/ipv6/conf/([^/\s]+)/accept_ra = 0$", f.read(), re.M))
        except FileNotFoundError:
            return set()

    def _guardar(self, nombres):
        texto = ("# Generado por argus-aplicar-config al desplegar sniffer.json; no editar a mano\n"
                 + "".join(f"net/ipv6/conf/{n}/accept_ra = 0\n" for n in sorted(nombres)))
        tmp = self.persistente + ".nuevo"
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        escribir(tmp, texto.encode(), 0o644)
        os.replace(tmp, self.persistente)
        sincronizar(os.path.dirname(self.persistente))

    def _una(self, t):
        """(captura, mensaje). Solo escribe en el núcleo; lo persistente, después."""
        ruta = os.path.join(self.conf, t, "accept_ra")
        with open(ruta, encoding="ascii") as f:
            antes = f.read().strip()
        usa = [que for que, hay in (("una ruta", self._ip("route", "show", "table", "all", "proto", "ra", "dev", t)),
                                    ("una dirección", self._ip("addr", "show", "dev", t, "scope", "global", "dynamic"))) if hay]
        if usa:
            quien = ("sudo sysctl -w net/ipv6/conf/{0}/accept_ra=0 ; " if antes != "0" else
                     "quítalo del programa que la configura (NetworkManager o systemd-networkd) ; ")
            return "en_uso", (f"{t} usa {' y '.join(usa)} IPv6 que ha aprendido de la red, y aRGus no se la quita: decide tú. Si {{0}} no "
                              f"la necesita, en esta máquina: {quien}sudo ip -6 route flush dev {{0}} proto ra ; sudo ip -6 addr flush "
                              "dev {0} scope global dynamic ; y despliega otra vez. Si la necesita, ponle antes una dirección y una "
                              "ruta fijas").replace("{0}", t)
        if antes == "0":
            return "ya_estaba", "no acepta anuncios de router"
        with open(ruta, "w", encoding="ascii") as f:
            f.write("0")
        with open(ruta, encoding="ascii") as f:
            if f.read().strip() != "0":
                raise OSError(f"{ruta} no se queda a 0")
        return "puesto", f"ya no acepta anuncios de router (antes, accept_ra={antes})"

    def ejecutar(self, datos):
        """[(tarjeta, captura, mensaje)]"""
        try:
            nombres = self.tarjetas(datos)
        except (ValueError, KeyError, TypeError) as e:
            return [("ninguna", "error", f"sniffer.json no dice qué tarjetas se vigilan: {type(e).__name__} {e}")]
        if not os.path.isdir(self.conf):
            return [(t, "sin_ipv6", "esta máquina no tiene IPv6") for t in nombres]
        res = {}
        for t in nombres:
            try:
                res[t] = self._una(t)
            except (OSError, ValueError, subprocess.TimeoutExpired) as e:
                res[t] = ("error", f"no se sabe si {t} acepta anuncios de router: {e}")
        try:
            guardadas = self._guardadas()
            quiere = {t for t in nombres if res[t][0] in ("puesto", "ya_estaba") or t in guardadas}
            if quiere != guardadas:
                self._guardar(quiere)
        except (OSError, ValueError) as e:
            for t in nombres:
                if res[t][0] in ("puesto", "ya_estaba"):
                    res[t] = ("error", f"{t} no los acepta ahora, pero los aceptaría al reiniciar: {e}")
        return [(t, *res[t]) for t in nombres]


def limpiar(msg):
    limpio = " ".join(msg.split()).replace('"', "'")
    return "".join(ch if ch.isprintable() else "?" for ch in limpio)


def linea(comp, resultado, reinicio, antes, despues, usuario, msg):
    return (f"[APLICAR-CONFIG] comp={comp} resultado={resultado} reinicio={reinicio} antes={antes} despues={despues} "
            f'usuario={usuario} id=CFG_APLICAR_{resultado.upper()} msg="{limpiar(msg)}"')


def escribir_salida(texto):
    """La sesión de quien llama puede haberse cortado: el resultado también va a syslog, así que no es un fallo."""
    try:
        print(texto, flush=True)
    except OSError:
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)


def a_syslog(resultado, texto):
    syslog.openlog("argus-aplicar-config", syslog.LOG_PID, syslog.LOG_DAEMON)
    syslog.syslog(PRIORIDAD[resultado], texto)


def usuario_que_llama():
    u = os.environ.get("SUDO_USER", "root")
    return u if re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", u) else "?"


@contextlib.contextmanager
def turno(ruta, espera):
    fd = os.open(ruta, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        fin = time.monotonic() + espera
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= fin:
                    raise Fallo(f"otro despliegue sigue en marcha tras espera_turno_s={espera}") from None
                time.sleep(0.1)
        yield
    finally:
        os.close(fd)


def main(argv, entrada=None, config=CONFIG, estado=ESTADO, candado=CANDADO, systemctl=SYSTEMCTL, prefijo=PREFIJO, dueno=0,
         salida=escribir_salida, registro=a_syslog, captura=None):
    if len(argv) != 1 or argv[0] not in COMPONENTES:
        print("uso: argus-aplicar-config COMPONENTE < fichero.json    COMPONENTE: " + ", ".join(COMPONENTES), file=sys.stderr)
        return 2
    comp = argv[0]
    if os.geteuid() != dueno:
        print("argus-aplicar-config: hace falta root (sudo)", file=sys.stderr)
        return 2
    os.umask(0o077)
    try:
        c = leer_config(config, prefijo, dueno)
        if comp not in c["componentes"]:
            raise Fallo(f"{comp} no es de esta máquina ({config}: {', '.join(c['componentes'])})")
        datos = leer_entrada(entrada or sys.stdin.buffer, c["max_bytes"])
        os.makedirs(estado, 0o700, exist_ok=True)
        _solo_de_root(estado, dueno)
        with turno(candado, c["espera_turno_s"]):
            res, rei, antes, despues, msg = Orden(comp, c, estado, systemctl, prefijo, dueno, salida).ejecutar(datos)
            t = linea(comp, res, rei, sha(antes), sha(despues), usuario_que_llama(), msg)
            if captura and comp == "sniffer":
                for tarjeta, que, m in captura.ejecutar(despues):
                    tc = f'[CAPTURA-IPV6] comp=sniffer tarjeta={tarjeta} captura={que} msg="{limpiar(m)}"'
                    registro(que, tc)
                    salida(tc)
    except Rechazado as e:
        res, t = "rechazado", linea(comp, "rechazado", "no", "sin_tocar", "sin_tocar", usuario_que_llama(), str(e))
    except (Fallo, OSError) as e:
        res, t = "error", linea(comp, "error", "no", "sin_tocar", "sin_tocar", usuario_que_llama(), str(e))
    registro(res, t)
    salida(t)
    return SALIDA[res]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], captura=Captura()))
