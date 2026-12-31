#!/usr/bin/env python3
# d372_argus_ddos_5.py - DAY372 (ARGUS-DDOS-D372 y ACEPTADO-E2E-D372). En la raiz del repo, rama fix/d372-aceptado-e2e (commit bac3e9f5d):
#   python3 scripts/etcd_ha/d372_argus_ddos_5.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'tools/argus-ddos/argus_ddos.py': (
            '57d888efb4aebb2cc8cbb6558ce3660317c6e4d8a9d250fd1aca83613228c96b',
            '4211e93dbe7e0655af9a96780c79336a86231efde5be9c3c0172ceae1b6f5119', [
            (28, 29, [
                'Coste lineal en lo apuntado y en los MB de bronce le\xeddos (max_mb_origen, y como mucho max_s_origen segundos). mirar y revisar bajan su\n',
                'prioridad (nice 19): se usan en mitad de un ataque, y el sniffer y los detectores van antes.\n',
            ]),
            (51, 52, [
                'NUMEROS = {"min_ventanas_dia": (300, 1, 3600), "horas_origen": (1, 1, 24), "max_mb_origen": (512, 1, 4096), "max_s_origen": (10, 1, 120),\n',
                '           "ataque_pct": (10, 1, 100),\n',
            ]),
            (281, 281, [
                'def segmentos(carpeta, desde, ahora):\n',
                '    """[(mtime, tama\xf1o, ruta)] del bronce escrito desde `desde`, lo m\xe1s nuevo primero. Solo pregunta por los que, seg\xfan su nombre\n',
                '    (argus-AAAA-MM-DD-HHMMSS, hora local de cuando se abrieron), pueden serlo: la carpeta guarda semanas de ficheros y preguntar por\n',
                '    todos costaba m\xe1s de medio minuto (medido DAY372). Dos horas de m\xe1s, por la rotaci\xf3n (hasta 1 h) y el cambio de hora."""\n',
                '    horas = {time.strftime("argus-%Y-%m-%d-%H", time.localtime(t)) for t in range(int(desde) - 7200, int(ahora) + 3601, 1800)}\n',
                '    f = []\n',
                '    for x in os.listdir(carpeta):\n',
                '        if x[:19] in horas and x.endswith(".csv"):\n',
                '            with contextlib.suppress(OSError):\n',
                '                st = os.stat(os.path.join(carpeta, x), follow_symlinks=False)\n',
                '                if stat.S_ISREG(st.st_mode) and st.st_mtime >= desde:\n',
                '                    f.append((st.st_mtime, st.st_size, os.path.join(carpeta, x)))\n',
                '    return sorted(f, reverse=True)\n',
                '\n',
                '\n',
            ]),
            (282, 283, [
                '    """({origen: Origen}, eventos de los que ya no caben, minutos le\xeddos si no ha cabido todo o None). (None, 0, None) si no hay\n',
                '    bronce. Empieza por lo m\xe1s nuevo y para a los max_s_origen segundos o max_mb_origen MB: quien decide est\xe1 esperando."""\n',
            ]),
            (284, 285, [
                '        return None, 0, None\n',
                '    fin = time.monotonic() + a.max_s_origen\n',
            ]),
            (287, 290, [
                '        fs = segmentos(a.bronce, ahora - 3600 * a.horas_origen, ahora)\n',
            ]),
            (291, 292, [
                '        return None, 0, None\n',
            ]),
            (294, 296, [
                '    aguja, corto, leido = b"," + destino + b",", None, ahora\n',
                '    for mtime, tam, ruta in fs:\n',
                '        if tam > quedan or time.monotonic() > fin:\n',
                '            corto = max(1, round((ahora - leido) / 60))\n',
            ]),
            (298, 298, [
                '        leido = mtime\n',
            ]),
            (301, 301, [
                '                    if aguja not in l:\n',
                '                        continue\n',
            ]),
            (324, 325, [
                '    return fuera, otros, corto\n',
            ]),
            (359, 360, [
                '    quienes, otros, corto = origenes(a, ip, proto)\n',
            ]),
            (375, 376, [
                '    return {"ip": limpio(ip), "proto": proto, "equipos": len(lista), "origenes": lista, "eventos_de_otros": otros, "solo_minutos": corto,\n',
                '            "ataque": round(ataque, 1),\n',
            ]),
            (563, 563, [
                '        self.di(f"Buscando qui\xe9n lo env\xeda (unos segundos; {self.a.max_s_origen} como mucho)\u2026")\n',
            ]),
            (572, 572, [
                '        if i["solo_minutos"]:\n',
                '            cuando = f"los \xfaltimos {i[\'solo_minutos\']} minutos (hay demasiado tr\xe1fico para leerlo todo)"\n',
            ]),
            (716, 716, [
                '        if argv[0] != "retirar":\n',
                '            os.nice(19)\n',
            ]),
        ]),
        'tools/argus-ddos/test_argus_ddos.py': (
            '3e2e6f0fe8722dfccae964ecb342abec44cd3f1acf26f9796f9a3942b101940d',
            'ff3cf46ab6820bde10b535b7c945c3bc30f29d4820ede1ccb68548df039303fd', [
            (48, 49, [
                '        self.hoy, self.syslog, self.t = ad.hoy(), [], time.time()\n',
            ]),
            (242, 243, [
                '    def bronce_de(self, *grupos, nombre=None):\n',
            ]),
            (244, 244, [
                '        nombre = nombre or time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t))\n',
            ]),
            (282, 282, [
                '\n',
                '    def test_solo_pregunta_por_los_ficheros_de_esas_horas(self):\n',
                '        """DAY372: revisar tardaba m\xe1s de medio minuto en el lab, con semanas de ficheros en la carpeta."""\n',
                '        self.una()\n',
                '        self.bronce_de((9, "10.0.0.9", 0.9, 5, 9, IP, 6))\n',
                '        for d in range(1, 40):\n',
                '            self.bronce_de((9, "10.0.0.7", 0.9, 5, 9, IP, 6), nombre=time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t - 86400 * d)))\n',
                '        vistos, stat_ = [], os.stat\n',
                '        ad.os.stat = lambda x, **k: (vistos.append(str(x)), stat_(x, **k))[1]\n',
                '        try:\n',
                '            self.orden("mirar", IP, "--json")\n',
                '        finally:\n',
                '            ad.os.stat = stat_\n',
                '        self.assertEqual(len([x for x in vistos if x.startswith(self.bronce + "/")]), 1)\n',
                '        self.assertEqual([o["ip"] for o in json.loads(self.out)["pendiente"][0]["origenes"]], ["10.0.0.9"])\n',
                '\n',
                '    def test_nombres_del_bronce(self):\n',
                '        """El filtro por nombre depende de c\xf3mo los llama el ml-detector, y los repetidos llevan -1, -2..."""\n',
                '        c = leer("ml-detector", "src", "correlation_writer.cpp")\n',
                '        self.assertIn(\'std::string(CORRELATION_SOURCE_SENSOR) + "-" + get_date_string() + "-" + get_time_string();\', c)\n',
                '        for x in (\'std::put_time(&tm, "%Y-%m-%d")\', \'std::put_time(&tm, "%H%M%S")\', \'base + "-" + std::to_string(n)\'):\n',
                '            self.assertIn(x, c)\n',
                '        self.assertRegex(leer("ml-detector", "include", "correlation_writer.hpp"), r\'CORRELATION_SOURCE_SENSOR\\s*=\\s*"argus"\')\n',
                '        casos = ((0, "", True), (3500, "", True), (7000, "", False), (86400, "", False), (0, "-2", True))\n',
                '        for k, (atras, sufijo, dentro) in enumerate(casos):\n',
                '            for f in os.listdir(self.bronce):\n',
                '                os.unlink(os.path.join(self.bronce, f))\n',
                '            n = os.path.join(self.bronce, time.strftime("argus-%Y-%m-%d-%H%M%S", time.localtime(self.t - atras)) + sufijo + ".csv")\n',
                '            open(n, "w").close()\n',
                '            os.utime(n, (self.t - atras, self.t - atras))\n',
                '            self.assertEqual(len(ad.segmentos(self.bronce, self.t - 3600, self.t)), dentro, casos[k])\n',
                '\n',
                '    def test_si_no_da_tiempo_lo_dice(self):\n',
                '        self.una()\n',
                '        for k in range(3):\n',
                '            n = time.strftime("argus-%Y-%m-%d-%H%M%S.csv", time.localtime(self.t - 600 * k))\n',
                '            self.bronce_de((9, f"10.0.0.{7 + k}", 0.9, 5, 9, IP, 6), nombre=n)\n',
                '            os.utime(os.path.join(self.bronce, n), (self.t - 600 * k, self.t - 600 * k))\n',
                '        t, reloj = [0.0], ad.time.monotonic\n',
                '        ad.time.monotonic = lambda: t.__setitem__(0, t[0] + 4) or t[0]  # cada consulta, 4 s: caben dos ficheros\n',
                '        try:\n',
                '            self.orden("mirar", IP)\n',
                '        finally:\n',
                '            ad.time.monotonic = reloj\n',
                '        self.assertIn("2 equipos en los \xfaltimos 10 minutos (hay demasiado tr\xe1fico para leerlo todo)", self.out)\n',
                '        self.assertIn("10.0.0.7", self.out)\n',
                '        self.assertNotIn("10.0.0.9", self.out)\n',
            ]),
        ]),
        'provisioning/argus-ddos/config.json': (
            'e436250757e2c3fe237016ece9349d951cf38b817d290044256e295f2c32c89d',
            '850960b5ee90f38527c591a17b4cef372746d22485070a01022a4970317a0cfa', [
            (12, 12, [
                '  "_doc_max_s_origen": "entero, rango [1, 120], defecto 10. Segundos que se pasa leyendo bronce como mucho: quien decide esta esperando. Si no da tiempo, la pantalla dice cuantos minutos ha leido.",\n',
                '  "max_s_origen": 10,\n',
            ]),
        ]),
        'scripts/timebase/d372_aceptado_defender.py': (
            'bebf6fe6e19ff75d097c2d8f18c10cde4fa3e1aaab03d528647f08100bd9bcaa',
            '124d1ca59e5e8528710a7348befa65ced35381143f479c0651e22696ccfcca1a', [
            (174, 175, [
                '        pantalla, desde, quedan, fin = b"", 0, list(respuestas), time.monotonic() + 150\n',
            ]),
            (194, 194, [
                '        t = time.monotonic()\n',
            ]),
            (195, 195, [
                '        s = time.monotonic() - t\n',
            ]),
            (196, 197, [
                '        self.dar(mal, f"{nombre} {accion} con otra IP: rc={rc}, no cambia nada ({s:.0f} s)")\n',
                '        self.dar(s < 30, f"{nombre} {accion} contesta en menos de 30 s")\n',
            ]),
        ]),
        'scripts/timebase/test_d372_aceptado.py': (
            '1fb8ee7b9be657e7d957a1e9d028b41a7f0ccfd0ba6c557af2cf66941fb22f0b',
            '9b5d866d73521c2bf1726604f6aaaa324a0b0c60a000ebbf71bb561ae7013a86', [
            (132, 133, [
                '        self.assertEqual(len(re.findall(r"PASA  A\\d", self.out)), 13, self.out)\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d372_argus_ddos_5.py 1')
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
