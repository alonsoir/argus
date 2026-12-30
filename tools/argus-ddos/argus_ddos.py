#!/usr/bin/python3 -I
"""tools/argus-ddos/argus_ddos.py — [ARGUS-DDOS-D372] El administrador decide sobre una máquina que lleva tiempo recibiendo
más tráfico de lo normal (docs/operaciones/GUIA_OPERACIONES.md, sección DDOS-NIVELES). En la máquina del sniffer, de root:

    sudo argus-ddos estado [--json]     lo que espera una decisión y lo que está aceptado; no cambia nada
    sudo argus-ddos mirar IP [--json]   todo lo que aRGus sabe de una IP pendiente, y su consejo; no cambia nada
    sudo argus-ddos revisar IP          enseña lo mismo y pregunta: ACEPTAR o RECHAZAR
    sudo argus-ddos retirar IP          deja de aceptar lo aceptado para esa IP
    argus-ddos avisar                   lo lanza argus-ddos-avisar.timer: avisa de lo pendiente; no cambia nada

Decisiones de Alonso (DAY371-372): el administrador trabaja siempre con la IP, nunca con un número de orden, y la teclea dos
veces; solo se decide sobre una IP con algo pendiente; se acepta la media de cada hora (el sniffer da un margen encima); al
rechazar, vuelve a estar pendiente al día siguiente si sigue pasando; lo aceptado caduca (lo aplica el sniffer).
El consejo nunca es aceptar: aRGus puede ver que algo parece un ataque, pero no que sea legítimo.
«--json» es para que lo lea un programa o un modelo. revisar y retirar exigen un terminal: la decisión es de una
persona y ninguna opción la da por hecha.

Ficheros: lo apuntado lo escribe el sniffer (ddos_victim_presion_ruta) y aquí solo se lee; los niveles aceptados los escribe
esta orden (ddos_victim_niveles_ruta), al lado y renombrando, y el sniffer los relee en la ventana siguiente. Cada decisión se
añade antes a DECISIONES (JSON por línea, hora UTC) y sale por syslog como argus-ddos:
    [ARGUS-DDOS] accion=aceptar|rechazar|retirar ip=… proto=… quien=… horas=… pps=… otras=0 resultado=hecho|error
[AVISO-DDOS-D372] avisar escribe, por cada IP pendiente, la misma línea con accion=pendiente, quien=argus-ddos, pps=el máximo,
otras=cuántas más esperan y resultado=espera. La primera vez, al momento; después, cada avisar_cada_h horas hasta que alguien
decida, y como mucho max_avisos_hora por hora, empezando por las que más tráfico reciben (AVISOS guarda cuándo se avisó de cada
una). De ahí, Wazuh (reglas 100571-100573) y argus-aviso las llevan a Discord. Si algo impide mirar, accion=avisar y resultado=error.
Los orígenes salen del bronce correlation_v1 (decisión de Alonso DAY372): son eventos, no paquetes, y no se comprueba su firma.

Código de salida: 0 hecho (o enseñado), 1 no se ha decidido nada, 2 mal llamado, 3 error (se dice qué).
Coste lineal en lo apuntado y en los MB de bronce leídos (max_mb_origen, y como mucho max_s_origen segundos). mirar y revisar bajan su
prioridad (nice 19): se usan en mitad de un ataque, y el sniffer y los detectores van antes.
"""
import calendar
import contextlib
import datetime
import fcntl
import ipaddress
import json
import math
import os
import re
import socket
import stat
import sys
import syslog
import time

CONFIG = "/etc/argus-ddos/config.json"
ESTADO = "/var/lib/argus/ddos"
CANDADO = "/run/argus-ddos.lock"
# campo: (defecto, mínimo, máximo); los mismos valores que el JSON del repo
RUTAS = {"sniffer_json": "/etc/ml-defender/sniffer/sniffer.json",
         "ml_detector_json": "/etc/ml-defender/ml-detector/ml_detector_config.json"}
NUMEROS = {"min_ventanas_dia": (300, 1, 3600), "horas_origen": (1, 1, 24), "max_mb_origen": (512, 1, 4096), "max_s_origen": (10, 1, 120),
           "ataque_pct": (10, 1, 100),
           "avisar_cada_h": (24, 1, 168), "max_avisos_hora": (10, 1, 100)}
# Como sniffer/include/ddos_niveles.hpp; test_argus_ddos.py comprueba que coinciden
CAB_NIVELES, COL_NIVELES = "argus-ddos-niveles v1", "dst_ip,proto,hora,pps,dia"
CAB_PRESION = "argus-ddos-presion v1"
COL_PRESION = "dst_ip,proto,hora,ventanas,suma_pps,max_pps,dias,ultimo_dia"
COL_USOS = "dst_ip,proto,hora,dia"
# Como ddos_contract_v2.hpp: (defecto, mínimo, máximo)
SNIFFER = {"ddos_victim_niveles_margen": (1.5, 1.1, 10.0), "ddos_victim_niveles_caducidad_dias": (35, 1, 365),
           "ddos_victim_estado_volcado_ventanas": (60, 5, 3600)}
SNIFFER_RUTAS = {"ddos_victim_niveles_ruta": "/var/lib/argus/sniffer/ddos_niveles.csv",
                 "ddos_victim_presion_ruta": "/var/lib/argus/sniffer/ddos_presion.csv"}
# protocol_to_string (sniffer/src/userspace/ring_consumer.cpp): así llega el protocolo al bronce, por su nombre
PROTOS = {1: "ICMP", 6: "TCP", 17: "UDP", 47: "GRE", 50: "ESP", 51: "AH", 58: "ICMPv6"}


class Fallo(Exception):
    """Algo no está como debe: no se cambia nada."""


def leer_objeto(ruta):
    with open(ruta, encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise ValueError("no es un objeto JSON")
    return d


def numero(v, defecto, minimo, maximo):
    vale = isinstance(v, (int, float) if isinstance(defecto, float) else int) and not isinstance(v, bool)
    return v if vale and minimo <= v <= maximo else None


def ruta_vale(v):
    return isinstance(v, str) and len(v) > 1 and v.startswith("/") and not v.endswith("/") and "\n" not in v


class Ajustes:
    """La configuración propia y lo que hace falta de los JSON desplegados. Lo que no vale toma su defecto y queda en notas."""

    def __init__(self, ruta=CONFIG):
        self.notas = []
        propia = self._objeto(ruta)
        for k, d in RUTAS.items():
            setattr(self, k, self._ruta(propia, k, d, ruta))
        for k, r in NUMEROS.items():
            setattr(self, k, self._numero(propia, k, r, ruta))
        kernel = self._objeto(self.sniffer_json).get("kernel_space")
        kernel = kernel if isinstance(kernel, dict) else {}
        self.margen = self._numero(kernel, "ddos_victim_niveles_margen", SNIFFER["ddos_victim_niveles_margen"], self.sniffer_json)
        self.caducidad = self._numero(kernel, "ddos_victim_niveles_caducidad_dias", SNIFFER["ddos_victim_niveles_caducidad_dias"],
                                      self.sniffer_json)
        self.volcado = self._numero(kernel, "ddos_victim_estado_volcado_ventanas", SNIFFER["ddos_victim_estado_volcado_ventanas"],
                                    self.sniffer_json)
        self.niveles = self._ruta(kernel, "ddos_victim_niveles_ruta", SNIFFER_RUTAS["ddos_victim_niveles_ruta"], self.sniffer_json)
        self.presion = self._ruta(kernel, "ddos_victim_presion_ruta", SNIFFER_RUTAS["ddos_victim_presion_ruta"], self.sniffer_json)
        escritor = self._objeto(self.ml_detector_json).get("correlation_writer")
        self.bronce = escritor.get("base_dir") if isinstance(escritor, dict) and ruta_vale(escritor.get("base_dir")) else None

    def _objeto(self, ruta):
        try:
            return leer_objeto(ruta)
        except (OSError, ValueError, RecursionError) as e:
            self.notas.append(f"no se puede usar {ruta} ({type(e).__name__}): se usan los valores por defecto")
            return {}

    def _numero(self, d, k, rango, ruta):
        v = numero(d.get(k), *rango)
        if v is None:
            self.notas.append(f"{ruta}: {k} no está o no vale (de {rango[1]} a {rango[2]}): se usa {rango[0]}")
        return rango[0] if v is None else v

    def _ruta(self, d, k, defecto, ruta):
        if ruta_vale(d.get(k)):
            return d[k]
        self.notas.append(f"{ruta}: {k} no está o no es una ruta absoluta: se usa {defecto}")
        return defecto


def _filas(lineas, i, clave, columnas, tipos, ruta):
    """(filas, siguiente línea) de un bloque «clave=N», columnas y N filas. Lanza Fallo si algo no cuadra."""
    try:
        n = int(re.fullmatch(clave + r"=(\d{1,9})", lineas[i]).group(1))
        if lineas[i + 1] != columnas or len(lineas) < i + 2 + n:
            raise ValueError
        filas = []
        for l in lineas[i + 2:i + 2 + n]:
            v = [t(x) for t, x in zip(tipos, l.split(","), strict=True)]
            if not (0 <= v[0] <= 0xffffffff and 0 <= v[1] <= 255 and 0 <= v[2] <= 23 and all(math.isfinite(x) and x >= 0 for x in v)):
                raise ValueError
            filas.append(v)
        return filas, i + 2 + n
    except (IndexError, ValueError, AttributeError):
        raise Fallo(f"{ruta} está dañado: no se decide nada con él. Guarda una copia para investigarlo") from None


def leer_presion(ruta):
    """({(ip, proto): {hora: (ventanas, suma, máximo, días, último día)}}, {(ip, proto, hora): último uso})"""
    try:
        with open(ruta, encoding="ascii") as f:
            l = f.read().split("\n")
    except FileNotFoundError:
        return {}, {}
    except (OSError, ValueError) as e:
        raise Fallo(f"no se puede leer {ruta}: {type(e).__name__}") from None
    if l[0] != CAB_PRESION:
        raise Fallo(f"{ruta} no es {CAB_PRESION}: ¿sniffer y argus-ddos de versiones distintas?")
    filas, i = _filas(l, 1, "filas", COL_PRESION, (int, int, int, int, float, float, int, int), ruta)
    usos, i = _filas(l, i, "usos", COL_USOS, (int, int, int, int), ruta)
    p = {}
    for ip, proto, hora, ventanas, suma, maximo, dias, ultimo in filas:
        if ventanas < 1 or dias < 1:
            raise Fallo(f"{ruta} está dañado: no se decide nada con él. Guarda una copia para investigarlo")
        p.setdefault((ip, proto), {})[hora] = (ventanas, suma, maximo, dias, ultimo)
    return p, {(a, b, c): d for a, b, c, d in usos}


def leer_niveles(ruta):
    """{(ip, proto, hora): (pps, día)}. Quien no sea el dueño no puede haberlo escrito, como exige el sniffer."""
    try:
        with open(ruta, encoding="ascii") as f:
            st = os.fstat(f.fileno())
            if st.st_uid != os.geteuid() or st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                raise Fallo(f"{ruta} lo puede escribir alguien más que su propietario: el sniffer lo rechaza. Investígalo")
            l = f.read().split("\n")
    except FileNotFoundError:
        return {}
    except (OSError, ValueError) as e:
        raise Fallo(f"no se puede leer {ruta}: {type(e).__name__}") from None
    if l[0] != CAB_NIVELES:
        raise Fallo(f"{ruta} no es {CAB_NIVELES}")
    return {(a, b, c): (d, e) for a, b, c, d, e in _filas(l, 1, "filas", COL_NIVELES, (int, int, int, float, int), ruta)[0]}


def escribir_niveles(ruta, niveles):
    texto = "\n".join([CAB_NIVELES, f"filas={len(niveles)}", COL_NIVELES] +
                      [f"{ip},{proto},{hora},{pps:.17g},{dia}" for (ip, proto, hora), (pps, dia) in sorted(niveles.items())]) + "\n"
    tmp = ruta + ".nuevo"
    with contextlib.suppress(FileNotFoundError):
        os.unlink(tmp)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write(texto)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, ruta)
    d = os.open(os.path.dirname(ruta), os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(d)
    finally:
        os.close(d)


class Decisiones:
    """La última decisión de cada (ip, proto), y el registro donde se añaden."""

    def __init__(self, directorio):
        self.ruta, self.ultimas = os.path.join(directorio, "decisiones.jsonl"), {}
        try:
            with open(self.ruta, encoding="utf-8") as f:
                for l in f:
                    try:
                        d = json.loads(l)
                        if d["resultado"] == "hecho":
                            self.ultimas[(int(ipaddress.IPv4Address(d["ip"])), int(d["proto"]))] = {
                                "t": calendar.timegm(time.strptime(d["ts"][:19], "%Y-%m-%dT%H:%M:%S")),
                                "accion": d["accion"], "dia": int(d["dia"]), "ventanas": {int(h): int(v) for h, v in d["ventanas"].items()}}
                    except (ValueError, KeyError, TypeError, AttributeError):
                        continue  # una línea a medias (corte de luz): las demás valen
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as e:
            raise Fallo(f"no se puede leer {self.ruta}: {type(e).__name__}") from None

    def anotar(self, **d):
        os.makedirs(os.path.dirname(self.ruta), mode=0o700, exist_ok=True)
        ns = time.time_ns()
        d = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(ns // 10**9)) + f".{ns % 10**9:09d}Z", **d}
        fd = os.open(self.ruta, os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "a", encoding="utf-8") as f:
            tam = os.fstat(fd).st_size
            if tam and os.pread(fd, 1, tam - 1) != b"\n":
                f.write("\n")  # una línea a medias (corte de luz) no se lleva por delante la siguiente
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())


def hoy(t=None):
    """Días desde 1970 en hora local, como el sniffer."""
    t = time.time() if t is None else t
    return int(t + time.localtime(t).tm_gmtoff) // 86400


def fecha(dia):
    return (datetime.date(1970, 1, 1) + datetime.timedelta(days=dia)).isoformat()


def pendientes(presion, decisiones, a):
    """{(ip, proto): {hora: datos}} con lo que espera una decisión: horas con al menos min_ventanas_dia ventanas al día y algo
    nuevo desde la última decisión. Tras aceptar se perdona lo que el sniffer apuntó antes de releer el fichero."""
    fuera = {}
    for clave, horas in presion.items():
        claras = {h: d for h, d in horas.items() if d[0] >= a.min_ventanas_dia * d[3]}
        u = decisiones.ultimas.get(clave)
        if u and u["accion"] == "aceptar":
            claras = {h: d for h, d in claras.items() if _nuevas(d, h, u) > 2 * a.volcado}
        elif u and u["accion"] == "rechazar":
            claras = {h: d for h, d in claras.items() if d[4] > u["dia"] and _nuevas(d, h, u) > 0}
        if claras:
            fuera[clave] = claras
    return fuera


def _nuevas(d, hora, u):
    antes = u["ventanas"].get(hora, 0)
    return d[0] - antes if d[0] >= antes else d[0]  # menos que antes: el sniffer empezó de cero


class Origen:
    """Lo que el bronce dice de quien envía: eventos, cuántos da la cabeza DDoS por ataque y con qué servicio."""

    def __init__(self):
        self.n, self.ataque, self.servicios = 0, 0, {}


EN_PANTALLA = 50  # en revisar, para que la pregunta no se pierda; mirar los enseña todos
MAX_ORIGENES = 100000  # un ataque puede inventarse los orígenes: los demás se cuentan juntos


def segmentos(carpeta, desde, ahora):
    """[(mtime, tamaño, ruta)] del bronce escrito desde `desde`, lo más nuevo primero. Solo pregunta por los que, según su nombre
    (argus-AAAA-MM-DD-HHMMSS, hora local de cuando se abrieron), pueden serlo: la carpeta guarda semanas de ficheros y preguntar por
    todos costaba más de medio minuto (medido DAY372). Dos horas de más, por la rotación (hasta 1 h) y el cambio de hora."""
    horas = {time.strftime("argus-%Y-%m-%d-%H", time.localtime(t)) for t in range(int(desde) - 7200, int(ahora) + 3601, 1800)}
    f = []
    for x in os.listdir(carpeta):
        if x[:19] in horas and x.endswith(".csv"):
            with contextlib.suppress(OSError):
                st = os.stat(os.path.join(carpeta, x), follow_symlinks=False)
                if stat.S_ISREG(st.st_mode) and st.st_mtime >= desde:
                    f.append((st.st_mtime, st.st_size, os.path.join(carpeta, x)))
    return sorted(f, reverse=True)


def origenes(a, ip, proto, ahora=None):
    """({origen: Origen}, eventos de los que ya no caben, minutos leídos si no ha cabido todo o None). (None, 0, None) si no hay
    bronce. Empieza por lo más nuevo y para a los max_s_origen segundos o max_mb_origen MB: quien decide está esperando."""
    if a.bronce is None:
        return None, 0, None
    fin = time.monotonic() + a.max_s_origen
    ahora = time.time() if ahora is None else ahora
    try:
        fs = segmentos(a.bronce, ahora - 3600 * a.horas_origen, ahora)
    except OSError:
        return None, 0, None
    # La columna 11 es el nombre del protocolo (protocol_to_string, en el sniffer)
    destino, prot, quedan, n, otros = limpio(ip).encode(), PROTOS.get(proto, "UNKNOWN").encode(), a.max_mb_origen * 2**20, {}, 0
    aguja, corto, leido = b"," + destino + b",", None, ahora
    for mtime, tam, ruta in fs:
        if tam > quedan or time.monotonic() > fin:
            corto = max(1, round((ahora - leido) / 60))
            break
        quedan -= tam
        leido = mtime
        try:
            with open(ruta, "rb") as f:
                for l in f:
                    if aguja not in l:
                        continue
                    c = l.split(b",")
                    if len(c) != 19 or c[8] != destino or c[11] != prot:
                        continue
                    o = n.get(c[7])
                    if o is None:
                        if len(n) >= MAX_ORIGENES:
                            otros += 1
                            continue
                        o = n[c[7]] = Origen()
                    o.n += 1
                    with contextlib.suppress(ValueError):
                        o.ataque += float(c[16]) > 0.5
                    clave = (c[9], c[10])
                    if clave in o.servicios or len(o.servicios) < 1000:
                        o.servicios[clave] = o.servicios.get(clave, 0) + 1
        except OSError:
            continue
    fuera = {}
    for k, o in n.items():
        try:
            fuera[str(ipaddress.ip_address(k.decode("ascii")))] = o
        except ValueError:
            continue
    return fuera, otros, corto


def servicio(o, proto):
    """El servicio más usado, en palabras. Si el puerto conocido es el de quien envía, son respuestas de ese servicio."""
    n = {}
    for (origen, destino), veces in o.servicios.items():
        try:
            po, pd = int(origen), int(destino)
        except ValueError:
            continue
        t = f"respuestas de {_puerto(po, proto)}" if po < 1024 <= pd else f"a {_puerto(pd, proto)}"
        n[t] = n.get(t, 0) + veces
    return max(n.items(), key=lambda x: (x[1], x[0]))[0] if n else "servicio desconocido"


def _puerto(p, proto):
    try:
        return f"{socket.getservbyport(p, PROTOS.get(proto, '').lower())} (puerto {p})"
    except (OSError, OverflowError):
        return f"puerto {p}"


def vecinos(ruta="/proc/net/arp"):
    """{ip: MAC} de lo que esta máquina ya tiene cerca. No pregunta a nadie: no manda ni un paquete."""
    try:
        with open(ruta, encoding="ascii") as f:
            return {c[0]: c[3] for c in (l.split() for l in f.readlines()[1:]) if len(c) >= 6 and c[3] != "00:00:00:00:00:00"}
    except (OSError, ValueError):
        return {}


def informe(a, clave, horas):
    """Todo lo que aRGus sabe para decidir, y su consejo. Nunca aconseja aceptar: eso exige saber algo que aRGus no sabe."""
    ip, proto = clave
    quienes, otros, corto = origenes(a, ip, proto)
    total = sum(o.n for o in (quienes or {}).values()) + otros
    macs, lista = vecinos(), []
    for o, d in sorted((quienes or {}).items(), key=lambda x: (-x[1].n, x[0])):
        lista.append({"ip": o, "parte": round(100 * d.n / total, 1), "ataque": round(100 * d.ataque / d.n, 1),
                      "servicio": servicio(d, proto), "de_tu_red": ipaddress.ip_address(o).is_private, "mac": macs.get(o, "")})
    ataque = 100 * sum(o.ataque for o in quienes.values()) / total if total else 0.0
    fuera = sum(x["parte"] for x in lista if not x["de_tu_red"])
    if not total:
        consejo, motivo = "RECHAZAR", "no hay tráfico reciente guardado: no se sabe quién lo envía"
    elif ataque >= a.ataque_pct:
        consejo, motivo = "RECHAZAR", f"aRGus cree que es un ATAQUE: da por ataque el {ataque:.0f} % de este tráfico"
    elif otros or fuera >= a.ataque_pct:
        consejo, motivo = "RECHAZAR", (f"el {fuera:.0f} % viene de fuera de tu red" if fuera else "lo envían demasiados equipos distintos")
    else:
        consejo, motivo = "COMPROBAR", "aRGus no ve señales de ataque, pero eso no prueba que sea legítimo"
    return {"ip": limpio(ip), "proto": proto, "equipos": len(lista), "origenes": lista, "eventos_de_otros": otros, "solo_minutos": corto,
            "ataque": round(ataque, 1),
            "fuera_de_tu_red": round(fuera, 1), "consejo": consejo, "motivo": motivo,
            "horas": [{"hora": h, "media_pps": round(d[1] / d[0], 1), "max_pps": round(d[2], 1), "dias": d[3], "ultimo_dia": fecha(d[4])}
                      for h, d in sorted(horas.items())]}


def evento(accion, ip, proto, quien, horas, pps, otras=0):
    """La línea de syslog, sin el resultado: el decodificador argus-ddos de Wazuh lee estos campos en este orden."""
    return (f"[ARGUS-DDOS] accion={accion} ip={ip} proto={proto} quien={quien} "
            f"horas={'|'.join(map(str, sorted(horas))) or 'ninguna'} pps={pps} otras={otras} resultado=")


def nombre(proto):
    return PROTOS.get(proto, f"protocolo {proto}")


def limpio(ip):
    return str(ipaddress.IPv4Address(ip))


def zona(t=None):
    """La hora que usa esta máquina: el sniffer apunta por hora local, que puede no ser la del administrador."""
    l = time.localtime(t)
    m = l.tm_gmtoff // 60
    return f"{l.tm_zone}, UTC{'+' if m >= 0 else '-'}{abs(m) // 60:02d}:{abs(m) % 60:02d}"


def tramos(horas):
    """[21, 22, 23, 0] como «de 21 h a 0 h»; las horas sueltas o separadas, cada una."""
    s = set(horas)
    if len(s) == 24:
        return "todo el día"
    trozos = []
    for h in sorted(x for x in s if (x - 1) % 24 not in s):
        f = h
        while (f + 1) % 24 in s:
            f = (f + 1) % 24
        trozos.append(f"de {h}:00 a {f}:59")
    return ", ".join(trozos)


def vecinas(horas):
    return {(h + d) % 24 for h in horas for d in (-1, 0, 1)}


def caduca(nivel, uso, dia_hoy, a):
    """Último día en que vale un nivel, como DdosNiveles::vigente."""
    desde = uso if uso and nivel[1] < uso <= dia_hoy + 1 else nivel[1]
    return desde + a.caducidad


class Orden:
    def __init__(self, a, directorio=ESTADO, salida=sys.stdout, entrada=sys.stdin, quien="?", registro=None):
        self.a, self.dir, self.out, self.inp, self.quien = a, directorio, salida, entrada, quien
        self.registro = registro or (lambda nivel, t: None)

    def di(self, t=""):
        self.out.write(t + "\n")
        self.out.flush()

    def pregunta(self, t):
        self.out.write(t)
        self.out.flush()
        r = self.inp.readline()
        return r.strip() if r else None

    def cargar(self):
        self.presion, self.usos = leer_presion(self.a.presion)
        self.niveles = leer_niveles(self.a.niveles)
        self.decisiones = Decisiones(self.dir)
        self.pend = pendientes(self.presion, self.decisiones, self.a)

    def aceptado(self):
        f = {}
        for (ip, proto, hora), v in self.niveles.items():
            f.setdefault((ip, proto), {})[hora] = (v[0], v[1], caduca(v, self.usos.get((ip, proto, hora), 0), hoy(), self.a))
        return f

    def estado(self, en_json):
        self.cargar()
        ac = self.aceptado()
        if en_json:
            self.di(json.dumps({
                "version": 1,
                "margen": self.a.margen,
                "pendiente": [{"ip": limpio(ip), "proto": proto, "orden": f"sudo argus-ddos revisar {limpio(ip)}",
                               "horas": [{"hora": h, "media_pps": round(d[1] / d[0], 1), "max_pps": round(d[2], 1), "dias": d[3],
                                          "ultimo_dia": fecha(d[4])} for h, d in sorted(hs.items())]}
                              for (ip, proto), hs in sorted(self.pend.items())],
                "aceptado": [{"ip": limpio(ip), "proto": proto, "orden_para_retirar": f"sudo argus-ddos retirar {limpio(ip)}",
                              "horas": [{"hora": h, "pps": round(v[0], 1), "vale_hasta": fecha(v[2]), "caducado": v[2] < hoy()}
                                        for h, v in sorted(hs.items())]} for (ip, proto), hs in sorted(ac.items())],
                "notas": self.a.notas}, ensure_ascii=False, indent=1))
            return 0
        self.di("Pendiente de decidir:" if self.pend else "Nada pendiente de decidir.")
        for (ip, proto), hs in sorted(self.pend.items()):
            self.di(f"  {limpio(ip)} ({nombre(proto)}), {tramos(hs)}: hasta {max(d[2] for d in hs.values()):.0f} paquetes/s")
            self.di(f"      sudo argus-ddos revisar {limpio(ip)}")
        if ac:
            self.di("Aceptado (se vigila, no se bloquea):")
        for (ip, proto), hs in sorted(ac.items()):
            fin = max(v[2] for v in hs.values())
            self.di(f"  {limpio(ip)} ({nombre(proto)}), {tramos(vecinas(hs))}: " +
                    ("CADUCADO, vuelve a contar como presión" if fin < hoy() else
                     f"hasta {self.a.margen * max(v[0] for v in hs.values()):.0f} paquetes/s; caduca el {fecha(fin)} si no se usa"))
        return 0

    def _hacer(self, accion, clave, niveles, horas, pps, ventanas):
        """Primero el registro y después el cambio: nunca hay un nivel aceptado del que no conste quién lo aceptó."""
        comun = {"accion": accion, "ip": limpio(clave[0]), "proto": clave[1], "quien": self.quien, "dia": hoy(),
                 "horas": sorted(horas), "pps": pps, "ventanas": ventanas}
        linea = evento(accion, limpio(clave[0]), clave[1], self.quien, horas, round(max(pps.values()), 1) if pps else 0)
        try:
            if niveles is not None:
                self.decisiones.anotar(**comun, resultado="empieza")
                escribir_niveles(self.a.niveles, niveles)
            self.decisiones.anotar(**comun, resultado="hecho")
        except OSError as e:
            self.registro(syslog.LOG_ERR, linea + "error")
            raise Fallo(f"no se ha podido guardar ({type(e).__name__}). Mira con «sudo argus-ddos estado» cómo ha quedado") from None
        self.registro(syslog.LOG_NOTICE, linea + "hecho")

    def avisar(self, ahora=None):
        """Una pasada del temporizador. Se anota después de avisar: tras un corte puede repetirse un aviso, no perderse."""
        ahora = time.time() if ahora is None else ahora
        ruta = os.path.join(self.dir, "avisos.json")
        try:
            avisos = {k: float(v) for k, v in leer_objeto(ruta).items()}
        except (OSError, ValueError, TypeError, RecursionError):
            avisos = {}  # sin fichero, o dañado: se avisa otra vez
        cada = 3600 * self.a.avisar_cada_h
        avisos = {k: t for k, t in avisos.items() if 0 <= ahora - t < cada}
        error = None
        try:
            self.cargar()
            lista = sorted(self.pend.items(), key=lambda x: (-max(d[2] for d in x[1].values()), x[0]))
            for (ip, proto), hs in lista:
                k, u = f"{limpio(ip)}|{proto}", self.decisiones.ultimas.get((ip, proto))
                if k in avisos and not (u and u["t"] >= avisos[k]):  # avisado, y nadie ha decidido después
                    continue
                if sum(ahora - t < 3600 for t in avisos.values()) >= self.a.max_avisos_hora:
                    break
                self.registro(syslog.LOG_WARNING, evento("pendiente", limpio(ip), proto, "argus-ddos", hs,
                                                         round(max(d[2] for d in hs.values()), 1), len(lista) - 1) + "espera")
                avisos[k] = ahora
        except Fallo as e:
            error = e
            if "error" not in avisos:
                self.registro(syslog.LOG_ERR, evento("avisar", "ninguna", 0, "argus-ddos", (), 0) + "error")
                avisos["error"] = ahora
        os.makedirs(self.dir, mode=0o700, exist_ok=True)
        with open(ruta + ".nuevo", "w", encoding="utf-8") as f:
            json.dump(avisos, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(ruta + ".nuevo", ruta)
        if error:
            raise error
        return 0

    def _claves(self, ip):
        self.cargar()
        claves = sorted(k for k in self.pend if k[0] == ip)
        if not claves:
            self.di(f"{limpio(ip)} no tiene nada pendiente de decidir. No se ha cambiado nada.")
            self.di("Para ver lo que hay: sudo argus-ddos estado")
        return claves

    def mirar(self, ip, en_json):
        if en_json:
            self.cargar()
            self.di(json.dumps({"version": 1, "zona": zona(), "margen": self.a.margen, "notas": self.a.notas,
                                "pendiente": [informe(self.a, k, self.pend[k]) for k in sorted(self.pend) if k[0] == ip]},
                               ensure_ascii=False, indent=1))
            return 0
        claves = self._claves(ip)
        for c in claves:
            self._ensenar(c, None)
        if claves:
            self.di()
            self.di(f"  Para decidir: sudo argus-ddos revisar {limpio(ip)}")
        return 0 if claves else 1

    def revisar(self, ip):
        claves = self._claves(ip)
        return max((self._revisar_una(c) for c in claves), default=1)

    def _ensenar(self, clave, tope=EN_PANTALLA):
        self.di(f"Buscando quién lo envía (unos segundos; {self.a.max_s_origen} como mucho)…")
        i = informe(self.a, clave, self.pend[clave])
        self.di()
        self.di(f"  QUÉ PASA   {i['ip']} recibe más tráfico {nombre(clave[1])} de lo normal.")
        for h in i["horas"]:
            self.di(f"    De {h['hora']}:00 a {h['hora']}:59   media {h['media_pps']:.0f} paquetes/s, máximo {h['max_pps']:.0f}, en {h['dias']} "
                    f"{'día' if h['dias'] == 1 else 'días'}, el último {h['ultimo_dia']}")
        self.di(f"    (horas de esta máquina: {zona()}; ahora son las {time.strftime('%H:%M')})")
        self.di()
        cuando = "la última hora" if self.a.horas_origen == 1 else f"las últimas {self.a.horas_origen} horas"
        if i["solo_minutos"]:
            cuando = f"los últimos {i['solo_minutos']} minutos (hay demasiado tráfico para leerlo todo)"
        if i["origenes"]:
            self.di(f"  QUIÉN LO ENVÍA   {i['equipos']} {'equipo' if i['equipos'] == 1 else 'equipos'} en {cuando}:")
        else:
            self.di(f"  QUIÉN LO ENVÍA   no hay datos de {cuando}. Repítelo cuando vuelva a pasar.")
        for o in i["origenes"][:tope]:
            parte = f"{o['parte']:.0f}" if o["parte"] >= 1 else "<1"
            self.di(f"    {o['ip']:<15} {parte:>4} %   {o['servicio']}   {'de tu red' if o['de_tu_red'] else 'DE FUERA DE TU RED'}"
                    f"{', MAC ' + o['mac'] if o['mac'] else ''}")
            if o["ataque"] >= self.a.ataque_pct:
                self.di(f"                    aRGus da por ataque el {o['ataque']:.0f} % de lo que envía")
        if tope and i["equipos"] > tope:
            self.di(f"    y {i['equipos'] - tope} más. La lista entera: sudo argus-ddos mirar {i['ip']} | less")
        if i["eventos_de_otros"]:
            self.di(f"    y más equipos que ya no caben: {i['eventos_de_otros']} eventos")
        self.di()
        if i["consejo"] == "RECHAZAR":
            self.di(f"  CONSEJO   RECHAZAR: {i['motivo']}.")
        else:
            self.di(f"  CONSEJO   Compruébalo antes de aceptar: {i['motivo']}.")
        self.di("    Acepta solo si puedes responder que sí a las tres:")
        self.di("      1. ¿Sabes qué equipo es cada uno de los que envían, y quién lo lleva?")
        self.di("      2. ¿Te confirma esa persona que a esas horas hay algo previsto? Una copia, una actualización, un servicio nuevo.")
        self.di(f"      3. ¿Tiene sentido que se lo envíen a {i['ip']}?")
        self.di("    Pregunta por teléfono o en persona, no respondiendo a un correo.")
        self.di("    Si dudas, RECHAZAR: no empeora nada, y mañana te volverá a preguntar si sigue.")

    def _revisar_una(self, clave):
        ip, proto = clave
        hs = self.pend[clave]
        self._ensenar(clave)
        pps = {h: d[1] / d[0] for h, d in hs.items()}
        techo = self.a.margen * max(pps.values())
        self.di()
        self.di("  QUÉ PUEDES HACER")
        self.di(f"    ACEPTAR    {tramos(vecinas(hs))}, hasta {techo:.0f} paquetes/s: se vigila, pero no se bloquea.")
        if any(d[2] >= self.a.margen * pps[h] for h, d in hs.items()):
            self.di("               Ha habido picos por encima de eso: esos seguirán contando como presión.")
        self.di("    RECHAZAR   sigue vigilada como hasta ahora.")
        self.di("    Intro      decidir más tarde: no cambia nada.")
        self.di()
        # en minúsculas también vale (Alonso, DAY372): lo que protege de un descuido es teclear la IP después
        r = (self.pregunta("  Escribe ACEPTAR o RECHAZAR: ") or "").upper()
        if not r:
            self.di("  No se ha cambiado nada: sigue pendiente.")
            return 1
        if r not in ("ACEPTAR", "RECHAZAR"):
            self.di("  No se ha cambiado nada: había que escribir ACEPTAR o RECHAZAR.")
            self.di(f"  Para volver a intentarlo: sudo argus-ddos revisar {limpio(ip)}")
            return 1
        if self.pregunta("  Escribe otra vez la IP para confirmar: ") != limpio(ip):
            self.di("  La IP no coincide. No se ha cambiado nada.")
            return 1
        ventanas = {h: d[0] for h, d in self.presion[clave].items()}
        cuando = time.strftime("%Y-%m-%d %H:%M")
        if r == "RECHAZAR":
            self._hacer("rechazar", clave, None, hs, {}, ventanas)
            self.di(f"  Hecho. {limpio(ip)} ({nombre(proto)}) rechazada por {self.quien}, {cuando}: sigue vigilada como hasta ahora.")
            return 0
        nuevos = dict(self.niveles)
        for h, v in pps.items():
            nuevos[(ip, proto, h)] = (v, hoy())
        self._hacer("aceptar", clave, nuevos, hs, pps, ventanas)
        self.niveles = nuevos
        self.di(f"  Hecho. {limpio(ip)} ({nombre(proto)}) aceptada por {self.quien}, {cuando}.")
        self.di(f"  Para deshacerlo: sudo argus-ddos retirar {limpio(ip)}")
        return 0

    def retirar(self, ip):
        self.cargar()
        ac = {k: v for k, v in self.aceptado().items() if k[0] == ip}
        if not ac:
            self.di(f"{limpio(ip)} no tiene nada aceptado. No se ha cambiado nada.")
            return 1
        for (_, proto), hs in sorted(ac.items()):
            self.di(f"  {limpio(ip)} ({nombre(proto)}), aceptado {tramos(vecinas(hs))}")
        self.di("  Al retirarlo, ese tráfico vuelve a contar como presión.")
        if self.pregunta("  Escribe otra vez la IP para confirmar: ") != limpio(ip):
            self.di("  La IP no coincide. No se ha cambiado nada.")
            return 1
        for clave, hs in sorted(ac.items()):
            nuevos = {k: v for k, v in self.niveles.items() if k[:2] != clave}
            self._hacer("retirar", clave, nuevos, hs, {}, {})
            self.niveles = nuevos
        self.di(f"  Hecho. Retirado por {self.quien}.")
        return 0


def quien_llama():
    u = os.environ.get("SUDO_USER", "root")
    return u if re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", u) else "?"


@contextlib.contextmanager
def turno(ruta):
    """Una decisión a la vez en la máquina."""
    fd = os.open(ruta, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise Fallo("otra persona está decidiendo ahora mismo con argus-ddos: espera a que termine") from None
        yield
    finally:
        os.close(fd)


def a_syslog(nivel, texto):
    syslog.openlog("argus-ddos", syslog.LOG_PID, syslog.LOG_DAEMON)
    syslog.syslog(nivel, texto)


USO = "uso: sudo argus-ddos estado [--json] | sudo argus-ddos mirar IP [--json] | sudo argus-ddos revisar IP | sudo argus-ddos retirar IP"


def main(argv, config=CONFIG, directorio=ESTADO, candado=CANDADO, dueno=0, salida=None, entrada=None, registro=a_syslog):
    salida, entrada = salida or sys.stdout, entrada or sys.stdin
    ip = None
    en_json = argv[-1:] == ["--json"] and argv[0] in ("estado", "mirar")
    decide = argv[:1] in (["revisar"], ["retirar"])
    if (decide and len(argv) == 2) or (argv[:1] == ["mirar"] and len(argv) == 2 + en_json):
        try:
            ip = int(ipaddress.IPv4Address(argv[1]))
        except ValueError:
            print("Eso no es una IP (por ejemplo, 10.0.0.5). No se ha cambiado nada.", file=sys.stderr)
            return 2
    elif argv not in (["estado"], ["estado", "--json"], ["avisar"]):
        print(USO, file=sys.stderr)
        return 2
    if os.geteuid() != dueno:
        print("Hace falta sudo. " + USO, file=sys.stderr)
        return 3
    if decide and not (entrada.isatty() and salida.isatty()):
        print("Esta decisión la toma una persona en un terminal: no se admite desde un programa.", file=sys.stderr)
        return 2
    try:
        a = Ajustes(config)
        for n in a.notas:
            if not en_json:
                print("AVISO " + n, file=sys.stderr)
        o = Orden(a, directorio, salida, entrada, quien_llama(), registro)
        if argv == ["avisar"]:
            return o.avisar()
        if ip is None:
            return o.estado(en_json)
        if argv[0] != "retirar":
            os.nice(19)
        if not decide:
            return o.mirar(ip, en_json)
        with turno(candado):
            return o.revisar(ip) if argv[0] == "revisar" else o.retirar(ip)
    except Fallo as e:
        print(f"ERROR: {e}.", file=sys.stderr)
        return 3
    except OSError as e:
        print(f"ERROR: {type(e).__name__}: {e.strerror}. No se ha decidido nada.", file=sys.stderr)
        return 3
    except KeyboardInterrupt:
        print("\nCancelado. Lo que no diga «Hecho» no se ha cambiado.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
