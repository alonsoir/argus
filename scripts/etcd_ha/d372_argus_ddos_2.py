#!/usr/bin/env python3
# d372_argus_ddos_2.py - DAY372 (ARGUS-DDOS-D372). En la raiz del repo, sobre fix/d372-argus-ddos con d372_argus_ddos.py aplicado:
#   python3 scripts/etcd_ha/d372_argus_ddos_2.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'docs/operaciones/GUIA_OPERACIONES.md': (
            '1caaa3c4c23bc249f9cc4221d2b735cb3a50c89930809db9926b88d683340f0e',
            '217678102460aae7d922bd5395d10665832d876b2b0dedeca0a1795c48334240', [
            (111, 113, [
                '2. `sudo argus-ddos mirar IP`: a qu\xe9 horas pasa, cu\xe1nto tr\xe1fico recibe, qui\xe9n se lo env\xeda y con qu\xe9 servicio, qu\xe9 parte da\n',
                '   aRGus por ataque, un consejo y lo que hay que comprobar. No cambia nada. El consejo nunca es aceptar: aRGus puede ver que\n',
                '   algo parece un ataque, no que sea leg\xedtimo. Las horas son las de esa m\xe1quina; la pantalla dice cu\xe1l es su zona horaria.\n',
                '3. `sudo argus-ddos revisar IP`: ense\xf1a lo mismo, pregunta ACEPTAR o RECHAZAR y pide teclear otra vez la IP. Hasta entonces\n',
                '   no cambia nada; con Intro se deja para m\xe1s tarde.\n',
            ]),
            (115, 116, [
                '4. `sudo argus-ddos retirar IP`: deshace lo aceptado.\n',
            ]),
            (119, 120, [
                '`estado` y `mirar` admiten `--json`, para un programa; decidir, solo una persona en un terminal.\n',
            ]),
        ]),
        'provisioning/argus-ddos/config.json': (
            'a3b8cabf2cf6fd5f046b6be225335bca96aae5fac562f393a8b25798263ac44f',
            '23bda195f62331dfa11e911979ee2913d92f38e7eb12c52163135aadff986fa7', [
            (11, 12, [
                '  "max_mb_origen": 512,\n',
                '  "_doc_ataque_pct": "entero, rango [1, 100], defecto 10. Porcentaje del trafico que la cabeza DDoS da por ataque, o que viene de fuera de la red, desde el que el consejo es rechazar.",\n',
                '  "ataque_pct": 10\n',
            ]),
        ]),
        'tools/argus-ddos/argus_ddos.py': (
            'b1dc44d1241a909584cc28c822d9f6bb667b88e98d77e8eb28c3f1390f82a96f',
            'ea3a286b422de1a42ae5f1dc4c0aa09b0249847de90e8bcb6a838831de6f0abd', [
            (5, 6, [
                '    sudo argus-ddos mirar IP [--json]   todo lo que aRGus sabe de una IP pendiente, y su consejo; no cambia nada\n',
                '    sudo argus-ddos revisar IP          ense\xf1a lo mismo y pregunta: ACEPTAR o RECHAZAR\n',
            ]),
            (11, 12, [
                'El consejo nunca es aceptar: aRGus puede ver que algo parece un ataque, pero no que sea leg\xedtimo.\n',
                '\xab--json\xbb es para que lo lea un programa o un modelo. revisar y retirar exigen un terminal: la decisi\xf3n es de una\n',
            ]),
            (20, 21, [
                'C\xf3digo de salida: 0 hecho (o ense\xf1ado), 1 no se ha decidido nada, 2 mal llamado, 3 error (se dice qu\xe9).\n',
            ]),
            (31, 31, [
                'import socket\n',
            ]),
            (42, 43, [
                'NUMEROS = {"min_ventanas_dia": (300, 1, 3600), "horas_origen": (1, 1, 24), "max_mb_origen": (512, 1, 4096), "ataque_pct": (10, 1, 100)}\n',
            ]),
            (53, 54, [
                '# protocol_to_string (sniffer/src/userspace/ring_consumer.cpp): as\xed llega el protocolo al bronce, por su nombre\n',
                'PROTOS = {1: "ICMP", 6: "TCP", 17: "UDP", 47: "GRE", 50: "ESP", 51: "AH", 58: "ICMPv6"}\n',
            ]),
            (258, 258, [
                'class Origen:\n',
                '    """Lo que el bronce dice de quien env\xeda: eventos, cu\xe1ntos da la cabeza DDoS por ataque y con qu\xe9 servicio."""\n',
                '\n',
                '    def __init__(self):\n',
                '        self.n, self.ataque, self.servicios = 0, 0, {}\n',
                '\n',
                '\n',
                'MAX_ORIGENES = 100000  # un ataque puede inventarse los or\xedgenes: los dem\xe1s se cuentan juntos\n',
                '\n',
                '\n',
            ]),
            (259, 260, [
                '    """({origen: Origen}, eventos de los que ya no caben). None si no hay bronce que leer."""\n',
            ]),
            (269, 270, [
                '    # La columna 11 es el nombre del protocolo (protocol_to_string, en el sniffer)\n',
                '    destino, prot, quedan, n, otros = limpio(ip).encode(), PROTOS.get(proto, "UNKNOWN").encode(), a.max_mb_origen * 2**20, {}, 0\n',
            ]),
            (277, 280, [
                '                    c = l.split(b",")\n',
                '                    if len(c) != 19 or c[8] != destino or c[11] != prot:\n',
                '                        continue\n',
                '                    o = n.get(c[7])\n',
                '                    if o is None:\n',
                '                        if len(n) >= MAX_ORIGENES:\n',
                '                            otros += 1\n',
                '                            continue\n',
                '                        o = n[c[7]] = Origen()\n',
                '                    o.n += 1\n',
                '                    with contextlib.suppress(ValueError):\n',
                '                        o.ataque += float(c[16]) > 0.5\n',
                '                    clave = (c[9], c[10])\n',
                '                    if clave in o.servicios or len(o.servicios) < 1000:\n',
                '                        o.servicios[clave] = o.servicios.get(clave, 0) + 1\n',
            ]),
            (282, 286, [
                '    fuera = {}\n',
                '    for k, o in n.items():\n',
                '        try:\n',
                '            fuera[str(ipaddress.ip_address(k.decode("ascii")))] = o\n',
            ]),
            (288, 289, [
                '    return fuera, otros\n',
                '\n',
                '\n',
                'def servicio(o, proto):\n',
                '    """El servicio m\xe1s usado, en palabras. Si el puerto conocido es el de quien env\xeda, son respuestas de ese servicio."""\n',
                '    n = {}\n',
                '    for (origen, destino), veces in o.servicios.items():\n',
                '        try:\n',
                '            po, pd = int(origen), int(destino)\n',
                '        except ValueError:\n',
                '            continue\n',
                '        t = f"respuestas de {_puerto(po, proto)}" if po < 1024 <= pd else f"a {_puerto(pd, proto)}"\n',
                '        n[t] = n.get(t, 0) + veces\n',
                '    return max(n.items(), key=lambda x: (x[1], x[0]))[0] if n else "servicio desconocido"\n',
                '\n',
                '\n',
                'def _puerto(p, proto):\n',
                '    try:\n',
                '        return f"{socket.getservbyport(p, PROTOS.get(proto, \'\').lower())} (puerto {p})"\n',
                '    except (OSError, OverflowError):\n',
                '        return f"puerto {p}"\n',
                '\n',
                '\n',
                'def vecinos(ruta="/proc/net/arp"):\n',
                '    """{ip: MAC} de lo que esta m\xe1quina ya tiene cerca. No pregunta a nadie: no manda ni un paquete."""\n',
                '    try:\n',
                '        with open(ruta, encoding="ascii") as f:\n',
                '            return {c[0]: c[3] for c in (l.split() for l in f.readlines()[1:]) if len(c) >= 6 and c[3] != "00:00:00:00:00:00"}\n',
                '    except (OSError, ValueError):\n',
                '        return {}\n',
                '\n',
                '\n',
                'def informe(a, clave, horas):\n',
                '    """Todo lo que aRGus sabe para decidir, y su consejo. Nunca aconseja aceptar: eso exige saber algo que aRGus no sabe."""\n',
                '    ip, proto = clave\n',
                '    quienes, otros = origenes(a, ip, proto)\n',
                '    total = sum(o.n for o in (quienes or {}).values()) + otros\n',
                '    macs, lista = vecinos(), []\n',
                '    for o, d in sorted((quienes or {}).items(), key=lambda x: (-x[1].n, x[0])):\n',
                '        lista.append({"ip": o, "parte": round(100 * d.n / total, 1), "ataque": round(100 * d.ataque / d.n, 1),\n',
                '                      "servicio": servicio(d, proto), "de_tu_red": ipaddress.ip_address(o).is_private, "mac": macs.get(o, "")})\n',
                '    ataque = 100 * sum(o.ataque for o in quienes.values()) / total if total else 0.0\n',
                '    fuera = sum(x["parte"] for x in lista if not x["de_tu_red"])\n',
                '    if not total:\n',
                '        consejo, motivo = "RECHAZAR", "no hay tr\xe1fico reciente guardado: no se sabe qui\xe9n lo env\xeda"\n',
                '    elif ataque >= a.ataque_pct:\n',
                '        consejo, motivo = "RECHAZAR", f"aRGus cree que es un ATAQUE: da por ataque el {ataque:.0f} % de este tr\xe1fico"\n',
                '    elif otros or fuera >= a.ataque_pct:\n',
                '        consejo, motivo = "RECHAZAR", (f"el {fuera:.0f} % viene de fuera de tu red" if fuera else "lo env\xedan demasiados equipos distintos")\n',
                '    else:\n',
                '        consejo, motivo = "COMPROBAR", "aRGus no ve se\xf1ales de ataque, pero eso no prueba que sea leg\xedtimo"\n',
                '    return {"ip": limpio(ip), "proto": proto, "equipos": len(lista), "origenes": lista[:20], "ataque": round(ataque, 1),\n',
                '            "fuera_de_tu_red": round(fuera, 1), "consejo": consejo, "motivo": motivo,\n',
                '            "horas": [{"hora": h, "media_pps": round(d[1] / d[0], 1), "max_pps": round(d[2], 1), "dias": d[3], "ultimo_dia": fecha(d[4])}\n',
                '                      for h, d in sorted(horas.items())]}\n',
            ]),
            (297, 297, [
                '\n',
                '\n',
                'def zona(t=None):\n',
                '    """La hora que usa esta m\xe1quina: el sniffer apunta por hora local, que puede no ser la del administrador."""\n',
                '    l = time.localtime(t)\n',
                '    m = l.tm_gmtoff // 60\n',
                '    return f"{l.tm_zone}, UTC{\'+\' if m >= 0 else \'-\'}{abs(m) // 60:02d}:{abs(m) % 60:02d}"\n',
            ]),
            (395, 396, [
                '    def _claves(self, ip):\n',
            ]),
            (401, 403, [
                '        return claves\n',
                '\n',
                '    def mirar(self, ip, en_json):\n',
                '        if en_json:\n',
                '            self.cargar()\n',
                '            self.di(json.dumps({"version": 1, "zona": zona(), "margen": self.a.margen, "notas": self.a.notas,\n',
                '                                "pendiente": [informe(self.a, k, self.pend[k]) for k in sorted(self.pend) if k[0] == ip]},\n',
                '                               ensure_ascii=False, indent=1))\n',
                '            return 0\n',
                '        claves = self._claves(ip)\n',
            ]),
            (404, 406, [
                '            self._ensenar(c)\n',
                '        if claves:\n',
                '            self.di()\n',
                '            self.di(f"  Para decidir: sudo argus-ddos revisar {limpio(ip)}")\n',
                '        return 0 if claves else 1\n',
                '\n',
                '    def revisar(self, ip):\n',
                '        claves = self._claves(ip)\n',
                '        return max((self._revisar_una(c) for c in claves), default=1)\n',
                '\n',
                '    def _ensenar(self, clave):\n',
                '        i = informe(self.a, clave, self.pend[clave])\n',
                '        self.di()\n',
                '        self.di(f"  QU\xc9 PASA   {i[\'ip\']} recibe m\xe1s tr\xe1fico {nombre(clave[1])} de lo normal.")\n',
                '        for h in i["horas"]:\n',
                '            self.di(f"    De {h[\'hora\']}:00 a {h[\'hora\']}:59   media {h[\'media_pps\']:.0f} paquetes/s, m\xe1ximo {h[\'max_pps\']:.0f}, en {h[\'dias\']} "\n',
                '                    f"{\'d\xeda\' if h[\'dias\'] == 1 else \'d\xedas\'}, el \xfaltimo {h[\'ultimo_dia\']}")\n',
                '        self.di(f"    (horas de esta m\xe1quina: {zona()}; ahora son las {time.strftime(\'%H:%M\')})")\n',
                '        self.di()\n',
                '        cuando = "la \xfaltima hora" if self.a.horas_origen == 1 else f"las \xfaltimas {self.a.horas_origen} horas"\n',
                '        if i["origenes"]:\n',
                '            self.di(f"  QUI\xc9N LO ENV\xcdA   {i[\'equipos\']} {\'equipo\' if i[\'equipos\'] == 1 else \'equipos\'} en {cuando}:")\n',
                '        else:\n',
                '            self.di(f"  QUI\xc9N LO ENV\xcdA   no hay datos de {cuando}. Rep\xedtelo cuando vuelva a pasar.")\n',
                '        for o in i["origenes"][:5]:\n',
                '            self.di(f"    {o[\'ip\']:<15} {o[\'parte\']:>4.0f} %   {o[\'servicio\']}   {\'de tu red\' if o[\'de_tu_red\'] else \'DE FUERA DE TU RED\'}"\n',
                '                    f"{\', MAC \' + o[\'mac\'] if o[\'mac\'] else \'\'}")\n',
                '            if o["ataque"] >= self.a.ataque_pct:\n',
                '                self.di(f"                    aRGus da por ataque el {o[\'ataque\']:.0f} % de lo que env\xeda")\n',
                '        if i["equipos"] > 5:\n',
                '            self.di(f"    y {i[\'equipos\'] - 5} m\xe1s")\n',
                '        self.di()\n',
                '        if i["consejo"] == "RECHAZAR":\n',
                '            self.di(f"  CONSEJO   RECHAZAR: {i[\'motivo\']}.")\n',
                '        else:\n',
                '            self.di(f"  CONSEJO   Compru\xe9balo antes de aceptar: {i[\'motivo\']}.")\n',
                '        self.di("    Acepta solo si puedes responder que s\xed a las tres:")\n',
                '        self.di("      1. \xbfSabes qu\xe9 equipo es cada uno de los que env\xedan, y qui\xe9n lo lleva?")\n',
                '        self.di("      2. \xbfTe confirma esa persona que a esas horas hay algo previsto? Una copia, una actualizaci\xf3n, un servicio nuevo.")\n',
                '        self.di(f"      3. \xbfTiene sentido que se lo env\xeden a {i[\'ip\']}?")\n',
                '        self.di("    Pregunta por tel\xe9fono o en persona, no respondiendo a un correo.")\n',
                '        self.di("    Si dudas, RECHAZAR: no empeora nada, y ma\xf1ana te volver\xe1 a preguntar si sigue.")\n',
            ]),
            (410, 424, [
                '        self._ensenar(clave)\n',
            ]),
            (427, 428, [
                '        self.di("  QU\xc9 PUEDES HACER")\n',
                '        self.di(f"    ACEPTAR    {tramos(vecinas(hs))}, hasta {techo:.0f} paquetes/s: se vigila, pero no se bloquea.")\n',
            ]),
            (429, 432, [
                '            self.di("               Ha habido picos por encima de eso: esos seguir\xe1n contando como presi\xf3n.")\n',
                '        self.di("    RECHAZAR   sigue vigilada como hasta ahora.")\n',
                '        self.di("    Intro      decidir m\xe1s tarde: no cambia nada.")\n',
            ]),
            (434, 434, [
                '        if not r:\n',
                '            self.di("  No se ha cambiado nada: sigue pendiente.")\n',
                '            return 1\n',
            ]),
            (499, 500, [
                'USO = "uso: sudo argus-ddos estado [--json] | sudo argus-ddos mirar IP [--json] | sudo argus-ddos revisar IP | sudo argus-ddos retirar IP"\n',
            ]),
            (505, 506, [
                '    en_json = argv[-1:] == ["--json"] and argv[0] in ("estado", "mirar")\n',
                '    decide = argv[:1] in (["revisar"], ["retirar"])\n',
                '    if (decide and len(argv) == 2) or (argv[:1] == ["mirar"] and len(argv) == 2 + en_json):\n',
            ]),
            (517, 518, [
                '    if decide and not (entrada.isatty() and salida.isatty()):\n',
            ]),
            (523, 524, [
                '            if not en_json:\n',
            ]),
            (527, 528, [
                '            return o.estado(en_json)\n',
                '        if not decide:\n',
                '            return o.mirar(ip, en_json)\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos.py': (
            '7b82c642544d78ad7d39d911e2ae249f382e59a435b97ec6ce694dfee745894b',
            'fdc47baa0935e238ff479a4d2cddda8617f1a2ff77db933468569b566ddc4495', [
            (115, 116, [
                '        self.assertRegex(h, r"11 protocol\\s+// *12|11 protocol\\n")\n',
                '        self.assertIn("16 overall_threat_score", h)\n',
                '\n',
                '    def test_el_protocolo_llega_por_su_nombre(self):\n',
                '        """DAY372: aqu\xed se buscaba el n\xfamero, la prueba fabricaba el n\xfamero, y con el bronce de verdad no sal\xeda nadie."""\n',
                '        self.assertRegex(leer("ml-detector", "src", "correlation_writer.cpp"), r"r\\.protocol\\s+= nf\\.protocol_name\\(\\);")\n',
                '        c = leer("sniffer", "src", "userspace", "ring_consumer.cpp")\n',
                '        self.assertIn("features->set_protocol_name(protocol_to_string(event.protocol));", c)\n',
                '        self.assertEqual({int(n): t for n, t in re.findall(r\'case (\\d+): return "(\\w+)";\', c)}, ad.PROTOS)\n',
                '        self.assertIn(\'default: return "UNKNOWN";\', c)\n',
            ]),
            (157, 158, [
                '        self.assertIn("ACEPTAR    de 21:00 a 23:59, hasta 600 paquetes/s", self.out)\n',
            ]),
            (223, 224, [
                '        self.assertIn("ACEPTAR    de 22:00 a 1:59, hasta", self.out)\n',
                '\n',
                '    def bronce_de(self, *grupos, nombre="argus-1.csv"):\n',
                '        """grupos: (veces, origen, puntuaci\xf3n, puerto de origen, puerto de destino, destino, protocolo)"""\n',
                '        with open(os.path.join(self.bronce, nombre), "w", encoding="ascii") as f:\n',
                '            for veces, src, punt, po, pd, dst, proto in grupos:\n',
                '                f.write((",".join(["1", "argus", "e", "n", "c", "0", "0", src, dst, str(po), str(pd), ad.PROTOS[proto], "BENIGN", "", "0", "0",\n',
                '                                   str(punt), "x", "h"]) + "\\n") * veces)\n',
                '            f.write("media,linea")\n',
            ]),
            (226, 233, [
                '        self.bronce_de((92, "10.0.0.9", 0, 40000, 445, IP, 6), (8, "10.0.0.31", 0, 40000, 22, IP, 6), (50, "10.0.0.77", 1, 1, 2, OTRA, 6),\n',
                '                       (50, "10.0.0.78", 1, 1, 2, IP, 17), (40, "\\x1b[2Jmalo", 0, 1, 2, IP, 6))\n',
                '        self.bronce_de((500, "10.0.0.99", 1, 1, 2, IP, 6), nombre="argus-0.csv")\n',
            ]),
            (236, 237, [
                '        self.assertRegex(self.out, r"10\\.0\\.0\\.9 +92 % +a [\\w-]* ?\\(?puerto 445\\)?   de tu red\\n +10\\.0\\.0\\.31 +8 %")\n',
                '        self.assertIn("Compru\xe9balo antes de aceptar", self.out)\n',
            ]),
            (240, 240, [
                '    def test_consejo(self):\n',
                '        self.una()\n',
                '        for grupos, dice in (\n',
                '                (((95, "10.0.0.9", 0, 5, 9, IP, 6), (5, "10.0.0.8", 0.9, 5, 9, IP, 6)), "Compru\xe9balo antes"),\n',
                '                (((80, "10.0.0.9", 0, 5, 9, IP, 6), (20, "10.0.0.8", 0.9, 5, 9, IP, 6)), "RECHAZAR: aRGus cree que es un ATAQUE: da por ataque el 20 %"),\n',
                '                (((80, "10.0.0.9", 0.5, 5, 9, IP, 6), (20, "8.8.8.8", 0, 5, 9, IP, 6)), "RECHAZAR: el 20 % viene de fuera de tu red")):\n',
                '            self.bronce_de(*grupos)\n',
                '            self.orden("mirar", IP)\n',
                '            self.assertIn(dice, self.out)\n',
                '            self.assertNotIn("CONSEJO   ACEPTAR", self.out)\n',
                '\n',
                '    def test_demasiados_origenes(self):\n',
                '        self.una()\n',
                '        antes, ad.MAX_ORIGENES = ad.MAX_ORIGENES, 3\n',
                '        try:\n',
                '            self.bronce_de(*((1, f"10.1.0.{k}", 0, 5, 9, IP, 6) for k in range(9)))\n',
                '            self.orden("mirar", IP)\n',
                '        finally:\n',
                '            ad.MAX_ORIGENES = antes\n',
                '        self.assertIn("RECHAZAR: lo env\xedan demasiados equipos distintos", self.out)\n',
                '\n',
                '    def test_respuestas_que_nadie_ha_pedido(self):\n',
                '        self.apuntar((N, 17, 22, 600, 240000.0, 560.0, 1, self.hoy))\n',
                '        self.bronce_de((9, "10.0.0.9", 0.9, 123, 5357, IP, 17))\n',
                '        self.orden("mirar", IP)\n',
                '        self.assertRegex(self.out, r"respuestas de (ntp \\()?puerto 123")\n',
                '\n',
                '    def test_mirar_no_decide(self):\n',
                '        self.una()\n',
                '        self.bronce_de((9, "10.0.0.9", 0.9, 40000, 445, IP, 6))\n',
                '        self.assertEqual(self.orden("mirar", IP, "--json", terminal=False), 0)\n',
                '        p = json.loads(self.out)["pendiente"][0]\n',
                '        self.assertEqual((p["ip"], p["consejo"], p["ataque"], p["origenes"][0]["ip"]), (IP, "RECHAZAR", 100.0, "10.0.0.9"))\n',
                '        self.assertEqual(self.orden("mirar", IP, terminal=False), 0)\n',
                '        self.assertNotIn("Escribe", self.out)\n',
                '        self.assertEqual(self.orden("mirar", OTRA), 1)\n',
                '        self.assertEqual(self.orden("mirar"), 2)\n',
                '        self.assertFalse(os.path.exists(self.niveles) or os.path.exists(self.d + "/estado"))\n',
                '\n',
                '    def test_dice_en_que_hora_habla(self):\n',
                '        self.una()\n',
                '        self.orden("mirar", IP)\n',
                '        self.assertIn(f"horas de esta m\xe1quina: {ad.zona()}", self.out)\n',
                '\n',
            ]),
            (243, 244, [
                '        self.assertIn("CONSEJO   RECHAZAR: no hay tr\xe1fico reciente", self.out)\n',
                '        self.assertIn("no hay datos de la \xfaltima hora", self.out)\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_argus_ddos_2.py 1')
    if not os.path.exists('.git') or not os.path.exists('Vagrantfile'):
        sys.exit('NO: esto no es la raiz del repo')
    listos = []
    for ruta, (partida, llegada, trozos) in PASOS[sys.argv[1]].items():
        if partida is None:
            if os.path.exists(ruta):
                sys.exit('NO: ya existe %s (nada escrito)' % ruta)
            lineas = []
        else:
            with open(ruta, 'rb') as f:
                datos = f.read()
            if sha(datos) != partida:
                sys.exit('NO: %s no es el de partida: %s (nada escrito)' % (ruta, sha(datos)))
            lineas = datos.decode('utf-8').splitlines(True)
        if llegada is None:
            listos.append((ruta, None))
            continue
        for desde, hasta, nuevas in reversed(trozos):
            lineas[desde:hasta] = nuevas
        salida = ''.join(lineas).encode('utf-8')
        if sha(salida) != llegada:
            sys.exit('NO: %s no llega a su sha256 (nada escrito)' % ruta)
        listos.append((ruta, salida))
    for ruta, salida in listos:
        if salida is None:
            os.remove(ruta)
            print('BORRADO %s' % ruta)
            continue
        os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(salida)
        print('OK %s  %s' % (sha(salida), ruta))


main()
