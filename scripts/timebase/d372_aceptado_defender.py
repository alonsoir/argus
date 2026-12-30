#!/usr/bin/env python3
"""scripts/timebase/d372_aceptado_defender.py — [ACEPTADO-E2E-D372] la parte del defender de lab-e2e-aceptado (root). La lanza
scripts/timebase/d372_aceptado_e2e.sh, con el tráfico de d300_reinicio_client.sh (ataque de 60 pps durante 360 s).

  preparar   (pipeline parado) guarda en COPIA lo aceptado, lo apuntado, las decisiones y la configuración de argus-ddos, lo deja
             como recién instalado y baja min_ventanas_dia a 60 (en el lab el ataque dura 6 minutos). Para el temporizador.
  correr     con el ataque en marcha, lo que haría una persona, y lo que tiene que pasar:
               A1 el firewall abre un episodio contra la víctima
               A2 argus-ddos la da por pendiente (y sale el aviso)
               A3 aceptar con la IP mal tecleada no cambia nada; con la IP bien, queda aceptada
               A4 el episodio se cierra y, durante OBSERVA_S, no se abre otro, aunque el modelo sigue viendo el ataque
               A5 retirar con la IP mal no cambia nada; con la IP bien, deja de estar aceptada
               A6 el firewall vuelve a abrir un episodio
  restaurar  (pipeline parado) deja todo como estaba, comparado byte a byte, y el temporizador en marcha

Teclea en un terminal de verdad (pty): argus-ddos no admite otra cosa. rc 0 solo si todo pasa. Coste lineal en los logs nuevos.
"""
import filecmp
import json
import os
import pty
import re
import select
import shutil
import subprocess
import sys
import time

VICTIMA, PROTO, OTRA = "192.168.100.1", 17, "192.168.100.99"
MIN_VENTANAS, OBSERVA_S = 60, 30


class Rutas:
    orden = ["/usr/local/sbin/argus-ddos"]
    config = "/etc/argus-ddos/config.json"
    ficheros = ["/var/lib/argus/sniffer/ddos_niveles.csv", "/var/lib/argus/sniffer/ddos_presion.csv",
                "/var/lib/argus/ddos/decisiones.jsonl", "/var/lib/argus/ddos/avisos.json"]
    copia = "/var/lib/argus/e2e-aceptado"
    ml, firewall = "/vagrant/logs/lab/ml-detector.log", "/vagrant/logs/lab/firewall-agent.log"
    temporizador = ["systemctl", "{}", "argus-ddos-avisar.timer"]
    avisar = ["systemctl", "start", "argus-ddos-avisar.service"]
    pausa = 1.0


def di(t):
    print(f"[ACEPTADO] {time.strftime('%H:%M:%S')} {t}", flush=True)


def llama(orden, **k):
    return subprocess.run(orden, capture_output=True, text=True, timeout=60, check=False, **k)


# ---- guardar y reponer
def preparar(r):
    if os.path.exists(r.copia):
        di("AVISO quedaba una copia de una corrida cortada: primero se repone")
        if restaurar(r):
            return 1
    llama([x.format("stop") for x in r.temporizador])
    tmp = r.copia + ".nueva"
    shutil.rmtree(tmp, ignore_errors=True)
    os.mkdir(tmp, 0o700)
    habia = [os.path.exists(f) for f in r.ficheros]
    for i, f in enumerate([*r.ficheros, r.config]):
        if os.path.exists(f):
            shutil.copy2(f, f"{tmp}/{i}")
            if not filecmp.cmp(f, f"{tmp}/{i}", shallow=False):
                raise OSError(f"la copia de {f} no coincide")
    with open(tmp + "/habia.json", "w", encoding="ascii") as f:
        json.dump(habia, f)
    os.sync()
    os.rename(tmp, r.copia)  # desde aquí la copia está entera; antes, no se ha tocado nada
    for f in r.ficheros:
        if os.path.exists(f):
            os.unlink(f)
    with open(r.config, encoding="utf-8") as f:
        d = json.load(f)
    d["min_ventanas_dia"] = MIN_VENTANAS
    with open(r.config, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
    di(f"preparado: argus-ddos como recién instalado, min_ventanas_dia={MIN_VENTANAS} (solo durante la prueba)")
    return 0


def restaurar(r):
    if not os.path.exists(r.copia):
        di("nada que reponer")  # si se cortó antes de tener la copia entera, solo se había parado el temporizador
        return 1 if llama([x.format("start") for x in r.temporizador]).returncode else 0
    with open(r.copia + "/habia.json", encoding="ascii") as f:
        habia = json.load(f)
    mal = 0
    for i, (f, h) in enumerate(zip([*r.ficheros, r.config], [*habia, True], strict=True)):
        if not h:
            if os.path.exists(f):
                os.unlink(f)
            continue
        shutil.copy2(f"{r.copia}/{i}", f + ".repuesto")
        st = os.stat(f"{r.copia}/{i}")
        os.chown(f + ".repuesto", st.st_uid, st.st_gid)
        os.replace(f + ".repuesto", f)
        if not filecmp.cmp(f, f"{r.copia}/{i}", shallow=False):
            di(f"FALLA {f} no ha quedado como estaba (copia en {r.copia}/{i})")
            mal += 1
    if not mal:
        shutil.rmtree(r.copia)
    if llama([x.format("start") for x in r.temporizador]).returncode:
        di("FALLA el temporizador de los avisos no arranca")
        mal += 1
    di("repuesto lo que había" if not mal else "NO se ha podido reponer todo")
    return 1 if mal else 0


# ---- mirar los logs
class Log:
    def __init__(self, ruta):
        self.ruta, self.pos = ruta, 0

    def fin(self):
        """Desde aquí: lo escrito antes ya no cuenta."""
        self.pos = os.path.getsize(self.ruta)

    def nuevas(self):
        """Las líneas completas desde pos, sin moverlo."""
        with open(self.ruta, "rb") as f:
            f.seek(self.pos)
            return [l.decode("utf-8", "replace") for l in f.read().split(b"\n")[:-1]]


def episodios(lineas, tipo):
    """Los inicio_s de los INICIO o FIN contra la víctima."""
    f = []
    for l in lineas:
        m = re.search(r"\[SOMBRA-DDOS\] " + tipo + r" (.*)", l)
        c = dict(x.split("=", 1) for x in m[1].split() if "=" in x) if m else {}
        if c.get("victima") == VICTIMA and c.get("proto") == str(PROTO):
            f.append(c.get("inicio_s"))
    return f


def vistos(lineas):
    """Ataques que el modelo ve en tráfico aceptado, por línea de resumen."""
    return [int(m[1]) for l in lineas for m in [re.search(r"\[DDOS-V2-ACEPTADA\] eventos=\d+ el_modelo_ve_ataque=(\d+) ", l)] if m]


class Prueba:
    def __init__(self, r):
        self.r, self.ml, self.fw, self.fallos = r, Log(r.ml), Log(r.firewall), 0

    def dar(self, bien, t):
        di(("PASA  " if bien else "FALLA ") + t)
        self.fallos += not bien
        return bien

    def espera(self, s, f):
        """Lo que devuelva f en cuanto no sea falso, o None si pasan s segundos."""
        fin = time.monotonic() + s
        while True:
            v = f()
            if v or time.monotonic() >= fin:
                return v or None
            time.sleep(self.r.pausa)

    def estado(self):
        p = llama([*self.r.orden, "estado", "--json"])
        if p.returncode:
            raise RuntimeError(f"argus-ddos estado rc={p.returncode}: {p.stderr.strip()}")
        d = json.loads(p.stdout)
        return tuple(any(x["ip"] == VICTIMA and x["proto"] == PROTO for x in d[k]) for k in ("pendiente", "aceptado"))

    def teclea(self, accion, *respuestas):
        """Ejecuta argus-ddos en un terminal y contesta a cada pregunta. Devuelve (rc, pantalla)."""
        pid, fd = pty.fork()
        if pid == 0:
            os.execv(self.r.orden[0], [*self.r.orden, accion, VICTIMA])
        pantalla, desde, quedan, fin = b"", 0, list(respuestas), time.monotonic() + 150
        while time.monotonic() < fin:
            if select.select([fd], [], [], 0.5)[0]:
                try:
                    b = os.read(fd, 65536)
                except OSError:  # el terminal se cierra cuando la orden acaba
                    break
                if not b:
                    break
                pantalla += b
            if quedan and re.search(rb"Escribe [^\n]*: $", pantalla[desde:]):
                desde = len(pantalla)
                os.write(fd, quedan.pop(0).encode() + b"\n")
        else:
            os.kill(pid, 9)
        os.close(fd)
        return os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), pantalla.decode("utf-8", "replace").replace("\r\n", "\n")

    def decide(self, nombre, accion, antes, *palabra):
        """La misma orden con la IP mal y con la IP bien. `antes`: si está aceptada antes de decidir."""
        t = time.monotonic()
        rc, p = self.teclea(accion, *palabra, OTRA)
        s = time.monotonic() - t
        mal = rc == 1 and "La IP no coincide" in p and self.estado()[1] == antes
        self.dar(mal, f"{nombre} {accion} con otra IP: rc={rc}, no cambia nada ({s:.0f} s)")
        self.dar(s < 30, f"{nombre} {accion} contesta en menos de 30 s")
        rc, p = self.teclea(accion, *palabra, VICTIMA)
        bien = self.dar(rc == 0 and "Hecho." in p and self.estado()[1] != antes, f"{nombre} {accion} con la IP bien: rc={rc}")
        if not (mal and bien):
            print(p, flush=True)
        return bien

    def correr(self):
        i = self.espera(240, lambda: episodios(self.fw.nuevas(), "INICIO"))
        if not self.dar(bool(i), f"A1 el firewall abre un episodio contra {VICTIMA} proto {PROTO}: inicio_s={i and i[0]}"):
            return
        t = time.monotonic()
        if not self.dar(bool(self.espera(200, lambda: self.estado()[0])), f"A2 pendiente de decidir a los {time.monotonic() - t:.0f} s del episodio"):
            return
        self.dar(llama(self.r.avisar).returncode == 0, "A2 una pasada de los avisos")
        if not self.decide("A3", "revisar", False, "ACEPTAR"):
            return
        aceptada_ml, abiertos = Log(self.r.ml), len(episodios(self.fw.nuevas(), "INICIO"))
        aceptada_ml.fin()
        v = self.espera(45, lambda: [x for x in vistos(aceptada_ml.nuevas()) if x])
        self.dar(bool(v), f"A4 el modelo sigue viendo el ataque en el tráfico aceptado: {v and v[-1]} eventos en un resumen")
        cerrado = self.espera(90, lambda: len(episodios(self.fw.nuevas(), "FIN")) >= abiertos)
        self.dar(bool(cerrado), "A4 el episodio se cierra")
        aceptada_ml.fin()
        time.sleep(OBSERVA_S * self.r.pausa)
        v, n = [x for x in vistos(aceptada_ml.nuevas()) if x], len(episodios(self.fw.nuevas(), "INICIO")) - abiertos
        self.dar(bool(v) and n == 0, f"A4 {OBSERVA_S} s más de ataque aceptado: episodios nuevos={n}, resúmenes en que el modelo lo ve={len(v)}")
        if not self.decide("A5", "retirar", True):
            return
        t = time.monotonic()
        vuelve = self.espera(60, lambda: len(episodios(self.fw.nuevas(), "INICIO")) > abiertos)
        self.dar(bool(vuelve), f"A6 retirado, el firewall abre otro episodio: a los {time.monotonic() - t:.0f} s")


def main(argv, r=Rutas):
    if argv == ["preparar"]:
        return preparar(r)
    if argv == ["restaurar"]:
        return restaurar(r)
    if argv != ["correr"]:
        print("uso: d372_aceptado_defender.py preparar | correr | restaurar", file=sys.stderr)
        return 2
    p, acaba = Prueba(r), False
    try:
        p.correr()
        acaba = True
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as e:
        p.dar(False, f"no se ha podido seguir: {type(e).__name__}: {e}")
    bien = acaba and p.fallos == 0
    di("RESULTADO " + ("PASA" if bien else f"FALLA: {p.fallos} criterio(s)"))
    return 0 if bien else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
