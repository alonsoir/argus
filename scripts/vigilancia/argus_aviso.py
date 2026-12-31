#!/usr/bin/env python3
"""scripts/vigilancia/argus_aviso.py — [AVISO-ADMIN-D367] DEBT-AVISO-URGENTE-ADMIN-001: las alertas urgentes de Wazuh, a Discord.

Corre EN la máquina del wazuh-manager (argus-aviso.service, sin root). Cada periodo_s lee lo nuevo de alerts.json y, de
cada alerta de nivel >= nivel_min, manda un aviso: hora, máquina, componente, qué ha pasado, si sigue protegido y qué
hacer. NUNCA una IP (salvo argus-ddos, abajo) ni la configuración: ni la descripción de la regla (la 100530 lleva $(srcip)) ni full_log salen de
aquí; el texto es el de `textos` por id de regla, o uno genérico si la regla no tiene.

argus-ddos [AVISO-DDOS-D372], excepción de Alonso (DAY371): el administrador trabaja siempre con la IP, así que las reglas 100571
(pide una decisión) y 100572 (confirma la tomada) llevan la IP, quién decide y la orden exacta. Solo salen datos con la forma
esperada; si uno no la tiene, sale el texto de `textos`, sin IP. Se agrupan por IP, y cada decisión sale siempre en su mensaje.

Por qué no el integrador de Wazuh (leído en 4.14.10, src/os_integrator/integrator.c): empieza por el final del fichero
(pierde lo escrito mientras estaba parado), lanza el script una vez por alerta y no reintenta.

Repeticiones: el 1.er aviso de cada regla y máquina sale ya; los demás de los siguientes ventana_s se cuentan y salen en
un resumen al cerrarse. Mientras uno no se ha podido enviar, los siguientes de su regla y máquina se suman a él: la cola
nunca tiene más de un aviso por regla y máquina (en argus-ddos, por IP o decisión). Sale antes el de nivel más alto.
Envío: solo vale un 2xx de Discord (con wait=true, que confirma el mensaje). Si no, se reintenta con esperas de 5 s que se
doblan hasta 300 s (o lo que pida Discord en un 429) y queda en el registro. Solo se descarta un aviso si Discord lo
rechaza con 400. Tras un corte justo después de enviar puede salir repetido: antes repetido que perdido.
Sin webhook, cada aviso se registra con resultado=sin_destino y no se guarda en la cola: ponerlo no manda los antiguos.

Webhook: la credencial `discord-webhook` de systemd (/etc/argus-vigilancia/discord.webhook, 0600 root); no va a Vault
porque uno de los avisos es que Vault falla (decisión de Alonso DAY367). Nunca se escribe en el log.
Sin destino [AVISO-DESTINO-D373]: que los avisos no le llegan a nadie se tiene que notar. Cada hora se pregunta a Discord si el
webhook sigue vivo (un GET, sin mandar nada). Motivos: ausente, ilegible, formato, rechazado (borrado en Discord) y no_llega (una hora
sin poder enviar). Se dice al momento y cada sin_destino_cada_h horas: una línea que Wazuh convierte en alerta (regla 100581) y
$RUNTIME_DIRECTORY/destino, que lee el cartel de entrada de la máquina (/etc/update-motd.d/90-argus-aviso).
Si borran o cambian el fichero del webhook, sale un último mensaje por el que había (decisión de Alonso DAY373) y otra alerta (100582).

Estado (posición, ventanas y cola): $STATE_DIRECTORY/estado.json. Avisos, para la futura admin-gui: avisos.jsonl, ahí mismo
(al llegar a 5 MB pasa a avisos.jsonl.1).

Configuración: /etc/argus-vigilancia/aviso.json (provisioning/vigilancia/aviso.json en el repo), leída al arrancar:
  nivel_min   entero en [1, 16]: nivel de Wazuh desde el que se avisa         defecto 12
  ventana_s   entero en [60, 86400]: segundos en que se agrupan repeticiones  defecto 600
  periodo_s   entero en [1, 60]: segundos entre lecturas de alerts.json       defecto 5
  limite_s    entero en [1, 60]: segundos de espera de cada envío             defecto 10
  sin_destino_cada_h  entero en [1, 168]: horas entre dos avisos de que no hay destino  defecto 24
  textos      {"<id de regla>": {"componente", "que", "protegido", "hacer"}}  defecto: ninguno (texto genérico)
Lo que falta o no vale toma su defecto, se dice en el log y el servicio arranca igual.

Líneas (al journal como argus-aviso):
  [CONFIG|CONFIG-DEFAULT|CONFIG-AVISO] comp=argus-aviso campo=.. valor=.. origen=json|defecto [motivo=..] id=CFG_..
  [AVISO] regla=.. nivel=.. maquina=.. resultado=en_cola|agrupado|sin_destino|enviado|reintento|descartado ...
  [AVISO-DESTINO] estado=sin_destino|webhook_tocado|recuperado motivo=..
  [AVISO-ERROR] motivo=..      [AVISO-ESTADO] destino=discord|ninguno pendientes=..   (al arrancar y cada hora)
Coste: lineal en las alertas nuevas.

Uso: argus_aviso.py [CONFIG]                   el servicio
     argus_aviso.py --prueba FICHERO_WEBHOOK   manda un mensaje de prueba y sale (0 enviado, 1 no)
     argus_aviso.py --valida FICHERO_WEBHOOK   mira la forma del webhook, sin red (0 bien, 1 mal)
"""
import datetime
import gzip
import http.client
import ipaddress
import json
import os
import re
import signal
import ssl
import sys
import time

CONFIG_DEFECTO = "/etc/argus-vigilancia/aviso.json"
ALERTAS = "/var/ossec/logs/alerts/alerts.json"
COMP = "argus-aviso"
# campo: (defecto, mínimo, máximo); los mismos valores que el JSON del repo
CAMPOS = {"nivel_min": (12, 1, 16), "ventana_s": (600, 60, 86400), "periodo_s": (5, 1, 60), "limite_s": (10, 1, 60),
          "sin_destino_cada_h": (24, 1, 168)}
CLAVES_TEXTO = ("componente", "que", "protegido", "hacer")
MAX_TEXTO = 400  # 4 textos y las cabeceras caben en los 2000 caracteres de un mensaje de Discord
GENERICO = {"componente": "sin identificar", "que": "ha saltado una regla de Wazuh sin texto propio en aRGus.",
            "protegido": "No se sabe: hay que comprobarlo.",
            "hacer": "Busca esta regla y esta hora en las alertas del manager de Wazuh."}
ESPERA_MIN_S, ESPERA_MAX_S = 5, 300
ESTADO_S = 3600
FICHERO_WEBHOOK = "/etc/argus-vigilancia/discord.webhook"
RECHAZOS = ("http_401", "http_403", "http_404")  # Discord contesta que ese webhook ya no existe
MAX_REGISTRO = 5 * 1024 * 1024
WEBHOOK = re.compile(r"https://discord\.com(/api/webhooks/[0-9]{17,20}/[A-Za-z0-9_-]{60,100})")
IP = re.compile(r"(?<!\d)\d{1,3}(?:\.\d{1,3}){3}(?!\d)|(?<![\w:])(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}(?![\w:])")


DDOS_PENDIENTE, DDOS_DECIDIDO = "100571", "100572"  # argus-ddos: provisioning/wazuh/argus/rules/argus_rules.xml
DDOS_ACCIONES = {DDOS_PENDIENTE: ("pendiente",), DDOS_DECIDIDO: ("aceptar", "rechazar", "retirar")}
PROTOS = {1: "ICMP", 6: "TCP", 17: "UDP", 47: "GRE", 50: "ESP", 51: "AH", 58: "ICMPv6"}


def valor(v):
    """Un valor en formato clave=valor, como common/include/argus/config_log.hpp."""
    s = str(v)
    if s and not re.search(r'[\x00-\x20\x7f"=\\]', s):
        return s
    s = s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return '"' + re.sub(r"[\x00-\x1f\x7f]", lambda m: "\\x%02x" % ord(m.group()), s) + '"'


def linea(etiqueta, **campos):
    return f"[{etiqueta}] " + " ".join(f"{k}={valor(v)}" for k, v in campos.items())


def escribir(texto):
    sys.stdout.write(texto + "\n")
    sys.stdout.flush()


def leer_config(ruta):
    """(valores, líneas de log). Nunca lanza: lo que no vale toma su defecto y se dice."""
    valores = {k: v[0] for k, v in CAMPOS.items()}
    valores["textos"] = {}
    lineas, motivo_fichero = [], None
    try:
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        if not isinstance(datos, dict):
            datos, motivo_fichero = {}, "formato"
    except FileNotFoundError:
        datos, motivo_fichero = {}, "ausente"
    except (OSError, ValueError, RecursionError):
        datos, motivo_fichero = {}, "ilegible"
    if motivo_fichero:
        lineas.append(linea("CONFIG-AVISO", comp=COMP, campo="fichero", valor=ruta, origen="ninguno", motivo=motivo_fichero,
                            id="CFG_AVISO_FICHERO", msg="no se puede usar el JSON: todos los campos toman su defecto"))
    for k, (defecto, minimo, maximo) in CAMPOS.items():
        v = datos.get(k)
        if k not in datos:
            motivo = "ausente"
        elif isinstance(v, bool) or not isinstance(v, int):
            motivo = "tipo"
        elif not minimo <= v <= maximo:
            motivo = "rango"
        else:
            valores[k] = v
            lineas.append(linea("CONFIG", comp=COMP, campo=k, valor=v, origen="json", id="CFG_JSON"))
            continue
        lineas.append(linea("CONFIG-DEFAULT", comp=COMP, campo=k, valor=defecto, origen="defecto", motivo=motivo,
                            id="CFG_DEFECTO_" + motivo.upper(), msg=f"entero en [{minimo}, {maximo}]"))
    textos = datos.get("textos", {})
    malos = []
    if not isinstance(textos, dict):
        textos, malos = {}, ["textos"]
    for rid, t in textos.items():
        if (re.fullmatch(r"[0-9]{1,6}", rid) and isinstance(t, dict) and set(t) == set(CLAVES_TEXTO) and
                all(isinstance(x, str) and 0 < len(x) <= MAX_TEXTO and not IP.search(x) for x in t.values())):
            valores["textos"][rid] = t
        else:
            malos.append("textos." + rid)
    lineas.append(linea("CONFIG", comp=COMP, campo="textos", valor=",".join(sorted(valores["textos"])) or "ninguno",
                        origen="json" if valores["textos"] else "defecto", id="CFG_JSON" if valores["textos"] else "CFG_DEFECTO"))
    for m in malos:
        lineas.append(linea("CONFIG-AVISO", comp=COMP, campo=m, valor="generico", origen="defecto", motivo="formato",
                            id="CFG_AVISO_TEXTO", msg=f"hacen falta {', '.join(CLAVES_TEXTO)}: de 1 a {MAX_TEXTO} caracteres y sin IP"))
    for k in sorted(set(datos) - set(CAMPOS) - {"textos"}):
        if not k.startswith("_"):
            lineas.append(linea("CONFIG-AVISO", comp=COMP, campo=k, valor="ignorado", origen="json", motivo="sin_uso",
                                id="CFG_AVISO_DESCONOCIDO"))
    return valores, lineas


def leer_webhook(ruta):
    """(camino de la URL, motivo). El camino es secreto: no se escribe nunca."""
    try:
        with open(ruta, encoding="ascii") as f:
            texto = f.read(4096).strip()
    except FileNotFoundError:
        return None, "ausente"
    except (OSError, ValueError):
        return None, "ilegible"
    if texto in ("", "ninguno"):  # "ninguno": el SetCredential de la unidad cuando no hay fichero
        return None, "ausente"
    m = WEBHOOK.fullmatch(texto)
    return (m.group(1), None) if m else (None, "formato")


def conectar(limite_s):
    return http.client.HTTPSConnection("discord.com", 443, timeout=limite_s, context=ssl.create_default_context())


def enviar(camino, texto, limite_s, conexion=conectar):
    """(estado, segundos que pide Discord, detalle). estado: enviado | reintento | descartado. No sigue redirecciones."""
    cuerpo = json.dumps({"content": texto[:2000], "allowed_mentions": {"parse": []}}).encode()
    c = None
    try:
        c = conexion(limite_s)
        c.request("POST", camino + "?wait=true", cuerpo,
                  {"Content-Type": "application/json", "User-Agent": "DiscordBot (https://github.com/alonsoir/argus, 1)"})
        r = c.getresponse()
        r.read(65536)
        if 200 <= r.status < 300:
            return "enviado", 0, f"http_{r.status}"
        espera = 0
        if r.status == 429:
            try:
                espera = min(max(float(r.getheader("Retry-After") or 0), 0), 3600)
            except ValueError:
                espera = 0
            if espera != espera:  # nan
                espera = 0
        return ("descartado" if r.status == 400 else "reintento"), espera, f"http_{r.status}"
    except (OSError, http.client.HTTPException) as e:
        return "reintento", 0, type(e).__name__  # solo el tipo: el texto podría llevar la URL
    finally:
        if c is not None:
            c.close()


def comprobar(camino, limite_s, conexion=conectar):
    """(vivo, detalle): si el webhook existe, sin mandar nada."""
    c = None
    try:
        c = conexion(limite_s)
        c.request("GET", camino, headers={"User-Agent": "DiscordBot (https://github.com/alonsoir/argus, 1)"})
        r = c.getresponse()
        r.read(65536)
        return 200 <= r.status < 300, f"http_{r.status}"
    except (OSError, http.client.HTTPException) as e:
        return False, type(e).__name__
    finally:
        if c is not None:
            c.close()


def limpio(v, patron, si_no):
    """Un dato de la alerta solo pasa si tiene la forma esperada y no parece una IP."""
    return v if isinstance(v, str) and re.fullmatch(patron, v) and not IP.search(v) else si_no


def extraer(alerta, nivel_min):
    """Lo que hace falta de una alerta, o None si no llega al nivel."""
    if not isinstance(alerta, dict) or not isinstance(alerta.get("rule"), dict):
        return None
    try:
        nivel = int(alerta["rule"].get("level"))
    except (TypeError, ValueError):
        return None
    if nivel < nivel_min:
        return None
    datos = alerta.get("data") if isinstance(alerta.get("data"), dict) else {}
    agente = alerta.get("agent") if isinstance(alerta.get("agent"), dict) else {}
    try:
        hora = datetime.datetime.strptime(alerta["timestamp"], "%Y-%m-%dT%H:%M:%S.%f%z") \
            .astimezone(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    except (KeyError, TypeError, ValueError, OverflowError):
        hora = "desconocida"
    regla = limpio(str(alerta["rule"].get("id")), r"[0-9]{1,6}", "0")
    comp = limpio(datos.get("argus_comp"), r"[a-z0-9-]{1,40}", "")
    falco = limpio(datos.get("rule"), r"argus_[a-z0-9_]{1,60}", "")
    a = {"regla": regla, "nivel": nivel, "maquina": limpio(agente.get("name"), r"[A-Za-z0-9._-]{1,64}", "sin_identificar"),
            "comp": comp, "detalle": falco, "primera": hora, "ultima": hora, "n": 1, "resumen": False}
    ddos = extraer_ddos(regla, datos)
    return {**a, "ddos": ddos} if ddos else a


def extraer_ddos(regla, datos):
    """Los campos de argus-ddos, cada uno con su forma, o None. Es lo único de una alerta que puede llevar una IP a Discord."""
    try:
        accion, quien, horas = datos["argus_accion"], datos["argus_quien"], [int(h) for h in datos["argus_horas"].split("|")]
        pps = float(datos["argus_pps"])
        if (accion not in DDOS_ACCIONES[regla] or not re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}|\?", quien) or
                not 0 <= pps < 1e12 or not horas or not all(0 <= h <= 23 for h in horas)):
            return None
        return {"accion": accion, "ip": str(ipaddress.IPv4Address("" + datos["argus_ip"])), "proto": int(datos["argus_proto"]) & 255,
                "quien": quien, "horas": sorted(set(horas)), "pps": pps, "otras": int(datos["argus_otras"])}
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


def tramos(horas):
    """[21, 22, 0] como «de 21:00 a 22:59, de 0:00 a 0:59»; de 23 a 0 es seguido. Como en argus-ddos."""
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


def mensaje_ddos(a):
    d = a["ddos"]
    ip, que = d["ip"], f"`{d['ip']}` ({PROTOS.get(d['proto'], 'protocolo ' + str(d['proto']))})"
    if d["accion"] == "pendiente":
        lineas = ["🟠 **aRGus: hace falta que decidas**",
                  f"**Qué pasa:** {que} recibe más tráfico de lo normal, {tramos(d['horas'])}: hasta {d['pps']:.0f} paquetes/s.",
                  "**¿Sigue protegido?** aRGus la vigila como un posible ataque hasta que decidas.",
                  f"**Qué hacer:** en `{a['maquina']}`, esta orden te enseña quién lo envía y te pregunta:",
                  f"```\nsudo argus-ddos revisar {ip}\n```"]
        if d["otras"] > 0:
            lineas.append(f"**Además:** {'espera otra' if d['otras'] == 1 else 'esperan otras ' + str(d['otras'])}. Todas: `sudo argus-ddos estado`")
        lineas.append("Este aviso se repite hasta que alguien decida.")
    else:
        hecho, cambia = {
            "aceptar": ("ACEPTADO", f"{tramos({(h + i) % 24 for h in d['horas'] for i in (-1, 0, 1)})} se vigila, pero no se bloquea."),
            "rechazar": ("RECHAZADO", "nada: sigue vigilada. Si continúa, volverá a preguntar mañana."),
            "retirar": ("RETIRADO lo aceptado", "vuelve a contar como posible ataque.")}[d["accion"]]
        lineas = [f"✅ **aRGus: decisión anotada.** {que}: {hecho}", f"**Quién:** `{d['quien']}`", f"**Qué cambia:** {cambia}"]
        lineas.append("**¿No has sido tú?** Averigua quién ha entrado" +
                      (f", y deshazlo en `{a['maquina']}`:\n```\nsudo argus-ddos retirar {ip}\n```" if d["accion"] == "aceptar"
                       else f" en `{a['maquina']}`."))
    lineas.append(f"**Aviso:** {a['ultima']}, `{a['maquina']}`, regla {a['regla']}. Las horas de arriba son las de esa máquina.")
    return "\n".join(lineas)


def mensaje(a, textos, ventana_s):
    if a.get("ddos"):
        return mensaje_ddos(a)
    t = textos.get(a["regla"], GENERICO)
    lineas = [f"🚨 **aRGus: aviso urgente** (regla {a['regla']}, nivel {a['nivel']})"]
    if a["resumen"]:
        lineas = [f"🔁 **aRGus: el aviso se repite** (regla {a['regla']}, nivel {a['nivel']})",
                  f"**Veces:** {a['n']} más tras el primer aviso (se agrupan cada {ventana_s} s)"]
    elif a["n"] > 1:
        lineas.append(f"**Veces:** {a['n']}")
    lineas.append(f"**Hora:** {a['primera']}" + (f" a {a['ultima']}" if a["ultima"] != a["primera"] else ""))
    lineas.append(f"**Máquina:** {a['maquina']}")
    lineas.append(f"**Componente:** {a['comp'] or t['componente']}")
    lineas.append(f"**Qué ha pasado:** {t['que']}" + (f" Regla de Falco: `{a['detalle']}`." if a["detalle"] else ""))
    lineas.append(f"**¿Sigue protegido?** {t['protegido']}")
    lineas.append(f"**Qué hacer:** {t['hacer']}")
    return "\n".join(lineas)


class Lector:
    """Lee alerts.json desde donde se quedó. Wazuh cambia de fichero a medianoche: alerts.json es un enlace duro al diario
    (AAAA/Mes/ossec-alerts-DD.json), que después puede comprimir."""

    def __init__(self, ruta, estado, log):
        self.ruta, self.e, self.log, self.fh = ruta, estado, log, None

    def _diario(self, inodo):
        """El diario de hoy o de ayer que es este mismo fichero: sirve para encontrarlo tras el cambio de día."""
        for atras in (0, 1):
            r = os.path.join(os.path.dirname(self.ruta), self._nombre(datetime.date.today() - datetime.timedelta(days=atras)))
            try:
                if os.stat(r).st_ino == inodo:
                    return r
            except OSError:
                pass
        return ""

    @staticmethod
    def _nombre(d):
        """AAAA/Mes/ossec-alerts-DD.json, con el mes en inglés sea cual sea el idioma de la máquina."""
        return os.path.join(d.strftime("%Y"), "JanFebMarAprMayJunJulAugSepOctNovDec"[3 * d.month - 3:3 * d.month],
                            f"ossec-alerts-{d.day:02d}.json")

    def _es_de(self, diario, d):
        return diario == os.path.join(os.path.dirname(self.ruta), self._nombre(d))

    def _hueco(self):
        self.log(linea("AVISO-ERROR", motivo="hueco", msg="faltan diarios de Wazuh por leer: puede haber alertas sin avisar"))

    def _abrir(self, ruta, posicion):
        self.fh = (gzip.open if ruta.endswith(".gz") else open)(ruta, "rb")
        self.fh.seek(posicion)

    def _abrir_actual(self, posicion):
        self._abrir(self.ruta, posicion)
        inodo = os.fstat(self.fh.fileno()).st_ino
        self.e.update(inodo=inodo, posicion=posicion, diario=self._diario(inodo))

    def _empezar(self):
        st = os.stat(self.ruta)
        if "inodo" not in self.e:  # primera vez (o estado perdido): solo lo que llegue desde ahora
            self._abrir_actual(st.st_size)
            self.log(linea("AVISO", resultado="inicio", msg="sin estado anterior: se avisa de lo que llegue desde ahora"))
        elif self.e["inodo"] == st.st_ino:
            self._abrir(self.ruta, self.e["posicion"])
        else:  # cambió de día con el servicio parado: primero, lo que quedaba del diario anterior
            d = self.e.get("diario") or ""
            for r in (d, d + ".gz"):
                try:
                    if d and (r.endswith(".gz") or os.stat(r).st_ino == self.e["inodo"]):
                        self._abrir(r, self.e["posicion"])
                        ayer = datetime.date.today() - datetime.timedelta(days=1)
                        if not self._es_de(d, ayer):
                            self._hueco()  # parado más de un día: los diarios de en medio no se leen
                        return
                except OSError:
                    pass
            self._hueco()
            self._abrir_actual(0)

    def lineas(self, maximo=20000):
        """Líneas completas nuevas, como mucho `maximo`; avanza la posición con cada una."""
        if self.fh is None:
            self._empezar()
        n = 0
        while n < maximo:
            l = self.fh.readline()
            if l.endswith(b"\n"):
                self.e["posicion"] += len(l)
                n += 1
                yield l
                continue
            self.fh.seek(self.e["posicion"])  # media línea: se relee entera en la siguiente vuelta
            st = os.stat(self.ruta)
            if st.st_ino != self.e["inodo"]:
                if not self._cambio_visto:
                    self._cambio_visto = True  # una vuelta más: Wazuh pudo escribir entre la lectura y el stat
                    return
                self.fh.close()
                self._abrir_actual(0)
                self._cambio_visto = False
                continue
            if st.st_size < self.e["posicion"]:
                self.log(linea("AVISO-ERROR", motivo="recortado", msg="alerts.json ha encogido: se lee desde el principio"))
                self.fh.seek(0)
                self.e["posicion"] = 0
                continue
            return

    _cambio_visto = False


class Servicio:
    def __init__(self, cfg, camino, directorio, alertas=ALERTAS, log=escribir, envio=enviar, reloj=time.time,
                 motivo="ausente", comprueba=comprobar, fichero=FICHERO_WEBHOOK, publico=None):
        self.cfg, self.camino, self.dir, self.log, self.envio, self.reloj = cfg, camino, directorio, log, envio, reloj
        self.e = self._cargar()
        self.lector = Lector(alertas, self.e["lectura"], log)
        self.guardado = None
        self.ultimo_estado = None
        self.motivo, self.comprueba, self.fichero, self.publico = motivo, comprueba, fichero, publico
        self.visto = self._huella() if camino else None
        self.escrito = self.tocado = None
        d = self.e.get("destino")
        if not isinstance(d, dict) or set(d) != {"falla", "detalle", "motivo", "dicho"}:
            self.e["destino"] = {"falla": None, "detalle": "", "motivo": None, "dicho": 0}

    # ── sin destino [AVISO-DESTINO-D373] ───────────────────────────────────────────────────────────────────────────────
    def _huella(self):
        """Qué fichero de webhook hay: "" si no está; None si no se puede saber."""
        try:
            s = os.stat(self.fichero)
            return f"{s.st_ino} {s.st_mtime_ns}"
        except FileNotFoundError:
            return ""
        except OSError:
            return None

    def vigilar_webhook(self):
        """También al parar: quien lo borra suele reiniciar el servicio después. Se dice una vez, por el webhook que había."""
        ahora = self._huella() if self.visto else None
        if ahora is None or ahora == self.visto:
            return
        que, self.visto = ("borrado" if ahora == "" else "cambiado"), None
        self.tocado = que  # el servicio sigue avisando por el de antes hasta que se reinicie: el cartel lo dice
        self.log(linea("AVISO-DESTINO", estado="webhook_tocado", motivo=que))
        texto = (f"🚨 **aRGus: han {que} el webhook de este canal**\n"
                 f"**Qué pasa:** alguien ha {que} el fichero que dice a dónde van los avisos urgentes. "
                 + ("Este puede ser el último mensaje que llega: en cuanto se reinicie el servicio, este canal deja de recibir avisos."
                    if que == "borrado" else "En cuanto se reinicie el servicio, irán a otro sitio y no a este canal.") +
                 "\n**Si has sido tú,** no hay nada que hacer.\n**Si no,** alguien con permisos de administrador quiere que no te "
                 "enteres de lo que venga después. En la máquina del wazuh-manager:\n```\nsudo journalctl _COMM=sudo --since -1h\n```\n"
                 "dice quién ha entrado y qué ha ejecutado. Hora: "
                 + time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(self.reloj())))
        estado, _, detalle = self.envio(self.camino, texto, self.cfg["limite_s"])
        self.log(linea("AVISO", regla="webhook_tocado", resultado=estado if estado == "enviado" else "no_enviado", detalle=detalle))

    def _probado(self, bien, detalle):
        d = self.e["destino"]
        d["falla"], d["detalle"] = (None, "") if bien else (d["falla"] if d["falla"] is not None else self.reloj(), detalle)

    def mirar_destino(self):
        d, ahora = self.e["destino"], self.reloj()
        if d["falla"] is not None and d["falla"] > ahora:  # el reloj ha ido hacia atrás
            d["falla"] = ahora
        if self.camino is None:
            motivo = self.motivo or "ausente"
        elif d["falla"] is None:
            motivo = None
        elif d["detalle"] in RECHAZOS:
            motivo = "rechazado"
        else:
            motivo = "no_llega" if ahora - d["falla"] >= 3600 else None
        if motivo and (motivo != d["motivo"] or not 0 <= ahora - d["dicho"] < 3600 * self.cfg["sin_destino_cada_h"]):
            self.log(linea("AVISO-DESTINO", estado="sin_destino", motivo=motivo, detalle=d["detalle"] or "ninguno",
                           msg="los avisos urgentes no le llegan a nadie: sudo argus-aviso-webhook poner"))
            d["dicho"] = ahora
        elif d["motivo"] and not motivo:
            self.log(linea("AVISO-DESTINO", estado="recuperado", motivo=d["motivo"]))
        d["motivo"] = motivo
        publico = motivo or self.tocado or "discord"
        if self.publico and self.escrito != publico:
            try:
                with open(self.publico + ".nuevo", "w", encoding="ascii") as f:
                    f.write(publico + "\n")
                os.chmod(self.publico + ".nuevo", 0o644)
                os.replace(self.publico + ".nuevo", self.publico)
                self.escrito = publico
            except OSError as ex:
                self.log(linea("AVISO-ERROR", motivo="destino", detalle=type(ex).__name__))

    def _cargar(self):
        vacio = {"lectura": {}, "ventanas": {}, "cola": {}}
        ruta = os.path.join(self.dir, "estado.json")
        try:
            with open(ruta, encoding="utf-8") as f:
                e = json.load(f)
            l = e["lectura"]
            if l and not (isinstance(l["inodo"], int) and isinstance(l["posicion"], int) and l["posicion"] >= 0):
                raise ValueError
            for v in e["ventanas"].values():
                v["abierta"] + 0, v["repes"] + 0
            for a in e["cola"].values():
                a["regla"], a["nivel"] + 0, a["n"] + 0, a["maquina"], a["comp"], a["detalle"], a["primera"], a["ultima"]
                a["resumen"], a["intentos"] + 0, a["no_antes"] + 0
            return e
        except FileNotFoundError:
            return vacio
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.log(linea("AVISO-ERROR", motivo="estado_ilegible", msg="se empieza de nuevo: puede haber alertas sin avisar"))
            return vacio

    def guardar(self):
        texto = json.dumps(self.e, ensure_ascii=False, sort_keys=True)
        if texto == self.guardado:
            return
        ruta = os.path.join(self.dir, "estado.json")
        with open(ruta + ".nuevo", "w", encoding="utf-8") as f:
            f.write(texto)
            f.flush()
            os.fsync(f.fileno())
        os.replace(ruta + ".nuevo", ruta)
        self.guardado = texto

    def registrar(self, a, resultado, **mas):
        self.log(linea("AVISO", regla=a["regla"], nivel=a["nivel"], maquina=a["maquina"], resultado=resultado, **mas))
        if resultado not in ("enviado", "sin_destino", "descartado"):
            return
        ruta = os.path.join(self.dir, "avisos.jsonl")
        try:
            if os.path.exists(ruta) and os.path.getsize(ruta) >= MAX_REGISTRO:
                os.replace(ruta, ruta + ".1")
            with open(ruta, "a", encoding="utf-8") as f:
                f.write(json.dumps({**{k: a[k] for k in ("regla", "nivel", "maquina", "comp", "detalle", "primera", "ultima", "n",
                                                         "resumen")}, **({"ddos": a["ddos"]} if a.get("ddos") else {}), "resultado": resultado, **mas}, ensure_ascii=False) + "\n")
        except OSError as ex:
            self.log(linea("AVISO-ERROR", motivo="registro", detalle=type(ex).__name__))

    def _encolar(self, clave, a):
        if self.camino is None:
            self.registrar(a, "sin_destino", n=a["n"])
            return
        p = self.e["cola"].get(clave)
        if p:
            p.update(n=p["n"] + a["n"], ultima=a["ultima"], nivel=max(p["nivel"], a["nivel"]))
        else:
            self.e["cola"][clave] = {**a, "intentos": 0, "no_antes": 0}
        self.registrar(a, "en_cola", n=a["n"])

    def recibir(self, a):
        clave, ahora = a["regla"] + "|" + a["maquina"], self.reloj()
        d = a.get("ddos")
        if d:
            clave += f"|{d['ip']}|{d['proto']}"
            if a["regla"] == DDOS_DECIDIDO:  # una decisión no se agrupa con otra: cada una se confirma
                self._encolar(f"{clave}|{d['accion']}|{a['primera']}", a)
                return
        v = self.e["ventanas"].get(clave)
        if v and 0 <= ahora - v["abierta"] < self.cfg["ventana_s"]:
            v["repes"] += 1
            v["alerta"] = {**a, "primera": v["alerta"]["primera"] if v["repes"] > 1 else a["primera"]}
            self.registrar(a, "agrupado", n=v["repes"])
            return
        if v:
            self._cerrar(clave)
        self.e["ventanas"][clave] = {"abierta": ahora, "repes": 0, "alerta": a}
        self._encolar(clave, a)

    def _cerrar(self, clave):
        v = self.e["ventanas"].pop(clave)
        if v["repes"]:
            self._encolar(clave, {**v["alerta"], "n": v["repes"], "resumen": True})

    def cerrar_ventanas(self):
        ahora = self.reloj()
        for clave in [k for k, v in self.e["ventanas"].items() if not 0 <= ahora - v["abierta"] < self.cfg["ventana_s"]]:
            self._cerrar(clave)

    def mandar(self):
        """Un intento por aviso pendiente al que le toque, primero el de nivel más alto. Si uno falla, los demás esperan."""
        if self.camino is None and self.e["cola"]:  # quitaron el webhook con avisos pendientes
            for a in self.e["cola"].values():
                self.registrar(a, "sin_destino", n=a["n"])
            self.e["cola"].clear()
        for clave, a in sorted(self.e["cola"].items(), key=lambda x: -x[1]["nivel"]):
            ahora = self.reloj()
            if a["no_antes"] - ahora > 3600:  # el reloj ha ido hacia atrás
                a["no_antes"] = 0
            if a["no_antes"] > ahora:
                continue
            a["intentos"] += 1
            estado, pide, detalle = self.envio(self.camino, mensaje(a, self.cfg["textos"], self.cfg["ventana_s"]), self.cfg["limite_s"])
            self._probado(estado != "reintento", detalle)  # un 400 también viene de un webhook vivo
            if estado == "reintento":
                espera = max(pide, min(ESPERA_MIN_S * 2 ** min(a["intentos"] - 1, 10), ESPERA_MAX_S))
                for p in self.e["cola"].values():
                    p["no_antes"] = max(p["no_antes"], self.reloj() + espera)
                self.registrar(a, "reintento", intento=a["intentos"], detalle=detalle, espera_s=round(espera))
                self.guardar()
                return
            del self.e["cola"][clave]
            self.registrar(a, estado, n=a["n"], intento=a["intentos"], detalle=detalle)
            self.guardar()

    def vuelta(self):
        try:
            for l in self.lector.lineas():
                try:
                    a = extraer(json.loads(l), self.cfg["nivel_min"])
                except (ValueError, RecursionError):
                    self.log(linea("AVISO-ERROR", motivo="linea_ilegible", bytes=len(l)))
                    continue
                if a:
                    self.recibir(a)
        except (OSError, EOFError) as ex:
            self.log(linea("AVISO-ERROR", motivo="alertas_ilegibles", detalle=type(ex).__name__))
            if self.lector.fh is not None:
                self.lector.fh.close()
                self.lector.fh = None
        self.cerrar_ventanas()
        self.guardar()  # antes de enviar: un corte aquí no pierde el aviso
        self.vigilar_webhook()
        self.mandar()
        ahora = self.reloj()
        toca = self.ultimo_estado is None or not 0 <= ahora - self.ultimo_estado < ESTADO_S
        if toca and self.camino:
            self._probado(*self.comprueba(self.camino, self.cfg["limite_s"]))
        self.mirar_destino()
        self.guardar()
        if toca:
            self.ultimo_estado = ahora
            self.log(linea("AVISO-ESTADO", destino="discord" if self.camino else "ninguno", pendientes=len(self.e["cola"]),
                           posicion=self.e["lectura"].get("posicion", "ninguna")))


def main(argv):
    if len(argv) == 2 and argv[0] in ("--prueba", "--valida"):
        camino, motivo = leer_webhook(argv[1])
        if not camino:
            escribir(linea("AVISO-ERROR", motivo="webhook_" + motivo, msg="hace falta https://discord.com/api/webhooks/ID/TOKEN"))
            return 1
        if argv[0] == "--valida":
            escribir(linea("AVISO", resultado="webhook_valido"))
            return 0
        estado, _, detalle = enviar(camino, "✅ **aRGus: mensaje de prueba.** No ha pasado nada: los avisos urgentes llegan a este canal.", 10)
        escribir(linea("AVISO", regla="prueba", resultado=estado if estado == "enviado" else "no_enviado", detalle=detalle))
        return 0 if estado == "enviado" else 1
    if len(argv) > 1 or any(a.startswith("-") for a in argv):
        print("uso: argus_aviso.py [CONFIG] | --prueba FICHERO_WEBHOOK | --valida FICHERO_WEBHOOK", file=sys.stderr)
        return 2
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    cfg, lineas = leer_config(argv[0] if argv else CONFIG_DEFECTO)
    for l in lineas:
        escribir(l)
    camino, motivo = leer_webhook(os.path.join(os.environ.get("CREDENTIALS_DIRECTORY", "/nonexistent"), "discord-webhook"))
    if motivo:
        escribir(linea("CONFIG-AVISO", comp=COMP, campo="discord-webhook", valor="ninguno", origen="ninguno", motivo=motivo,
                       id="CFG_AVISO_WEBHOOK", msg="sin webhook: los avisos solo se registran (make aviso-webhook)"))
    publico = os.environ.get("RUNTIME_DIRECTORY")
    s = Servicio(cfg, camino, os.environ.get("STATE_DIRECTORY", "/var/lib/argus-aviso"), motivo=motivo,
                 publico=os.path.join(publico, "destino") if publico else None)
    try:
        while True:
            s.vuelta()
            time.sleep(cfg["periodo_s"])
    finally:
        s.vigilar_webhook()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
