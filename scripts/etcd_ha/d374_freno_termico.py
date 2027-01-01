#!/usr/bin/env python3
# d374_freno_termico.py - DAY374 (EMECAS-TERMICO-D374). En la raiz del repo, rama feat/d374-freno-termico, sobre fix/d374-gtest-debian:
#   python3 scripts/etcd_ha/d374_freno_termico.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            '577fa96420a9ffafa6aff70ba1152ed75a7109aa52a30f3b119ed7803421aa23',
            '3846d405736a5cd0b03dca2b3a046314aa1cba532e9cdca10c2030f1f4438c3c', [
            (1498, 1498, [
                '\t@$(EMECAS_PASO) test-emecas-paso -- $(MAKE) test-emecas-paso\n',
            ]),
        ]),
        'scripts/emecas/emecas_paso.py': (
            'b24126bc1acdc7e807be690386d70c04abd74cb60666f69019b4f154752b50f4',
            'cba798bfc1854689aed3ce2c43f096ce7a1097bc37de757a2f9558e17843ef5e', [
            (12, 12, [
                '#       termico.tsv              [EMECAS-TERMICO-D374] (solo macOS) el freno del procesador: cada minuto de cada paso, a qu\xe9\n',
                '#                                velocidad m\xe1xima le deja ir el sistema (CPU_Speed_Limit de `pmset -g therm`: 100 = sin\n',
                '#                                freno). Solo informa: va en una columna del resumen, y los pasos m\xe1s lentos que la \xfaltima\n',
                '#                                vez se dicen aparte, con si el Mac se frenaba m\xe1s o no. Sin dato, \xab-\xbb; nunca falla un paso\n',
                '#   emecas_termico_<meta>.tsv    la velocidad media de cada paso en la \xfaltima corrida buena\n',
            ]),
            (23, 23, [
                'import threading\n',
            ]),
            (31, 31, [
                'MUESTRA_S = 60      # [EMECAS-TERMICO-D374] segundos entre dos lecturas del freno\n',
                'PMSET = os.environ.get("EMECAS_PMSET") or ("/usr/bin/pmset" if sys.platform == "darwin" else None)\n',
            ]),
            (47, 47, [
                '\n',
                '\n',
                'def velocidad():\n',
                '    """CPU_Speed_Limit (%), o None si no se sabe."""\n',
                '    if not PMSET:\n',
                '        return None\n',
                '    try:\n',
                '        r = subprocess.run([PMSET, "-g", "therm"], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=5)\n',
                '    except (OSError, ValueError, subprocess.SubprocessError):\n',
                '        return None\n',
                '    m = re.search(r"CPU_Speed_Limit\\s*=\\s*(\\d{1,3})\\s*$", r.stdout, re.M)\n',
                '    return int(m.group(1)) if m else None\n',
                '\n',
                '\n',
                'def vigilar_freno(c, nombre, fin):\n',
                '    """Hasta que acabe el paso (fin): una l\xednea por lectura en termico.tsv. Va en su hilo."""\n',
                '    while True:\n',
                '        v = velocidad()\n',
                '        if v is None:\n',
                '            return\n',
                '        try:\n',
                '            with open(os.path.join(c, "termico.tsv"), "a", encoding="utf-8") as f:\n',
                '                f.write("%d\\t%s\\t%d\\n" % (time.time(), nombre, v))\n',
                '        except OSError:\n',
                '            return\n',
                '        if fin.wait(MUESTRA_S):\n',
                '            return\n',
                '\n',
                '\n',
                'def frenos(c):\n',
                '    """{paso: [velocidades]} de termico.tsv; {} si no hay."""\n',
                '    r = {}\n',
                '    try:\n',
                '        with open(os.path.join(c, "termico.tsv"), encoding="utf-8") as f:\n',
                '            for ln in f:\n',
                '                p = ln.rstrip("\\n").split("\\t")\n',
                '                if len(p) == 3 and p[2].isdigit():\n',
                '                    r.setdefault(p[1], []).append(int(p[2]))\n',
                '    except OSError:\n',
                '        pass\n',
                '    return r\n',
                '\n',
                '\n',
                'def media(v):\n',
                '    return int(round(sum(v) / len(v)))\n',
                '\n',
                '\n',
                'def frenos_de(meta):\n',
                '    """{paso: velocidad media} de la \xfaltima corrida buena de meta; {} si no hay."""\n',
                '    r = {}\n',
                '    try:\n',
                '        with open(os.path.join(DIR, "emecas_termico_%s.tsv" % meta), encoding="utf-8") as f:\n',
                '            for ln in f:\n',
                '                p = ln.rstrip("\\n").split("\\t")\n',
                '                if len(p) == 2 and p[1].isdigit():\n',
                '                    r[p[0]] = int(p[1])\n',
                '    except OSError:\n',
                '        pass\n',
                '    return r\n',
            ]),
            (167, 167, [
                'def resumen_freno(freno):\n',
                '    todas = [v for vs in freno.values() for v in vs]\n',
                '    if not todas:\n',
                '        return "freno del procesador: sin medir"\n',
                '    peor = min(freno, key=lambda p: min(freno[p]))\n',
                '    return "freno del procesador (100 %% = sin freno): velocidad media %d %%, m\xednima %d %% en %s" % (\n',
                '        media(todas), min(todas), peor)\n',
                '\n',
                '\n',
                'def causa(v, antes):\n',
                '    """Qu\xe9 dice el freno de un paso que ha ido m\xe1s lento."""\n',
                '    if not v:\n',
                '        return "Freno del procesador sin medir"\n',
                '    if antes is None:\n',
                '        return "El procesador ha ido al %d %% de media; sin dato de la \xfaltima vez" % media(v)\n',
                '    return "El procesador ha ido al %d %% de media y la \xfaltima vez al %d %%: %s" % (\n',
                '        media(v), antes, "m\xe1s frenado, puede ser el calor" if media(v) < antes else "el freno no lo explica")\n',
                '\n',
                '\n',
            ]),
            (175, 175, [
                '    freno, freno_ant = frenos(c), frenos_de(meta)\n',
            ]),
            (183, 185, [
                '         "- %s" % resumen_freno(freno),\n',
                '         "", "| # | paso | duraci\xf3n | resultado | frente a la \xfaltima buena | velocidad del procesador |", "|---|---|---|---|---|---|"]\n',
                '    malo, lentos = None, []\n',
            ]),
            (198, 199, [
                '            if x >= 60 and x * 10 >= ant:\n',
                '                lentos.append("- %s: %s. %s" % (p[0], dif, causa(freno.get(p[0]), freno_ant.get(p[0]))))\n',
                '        v = freno.get(p[0])\n',
                '        L.append("| %d | %s | %s | %s | %s | %s |" % (i, p[0], d, res, dif,\n',
                '                 "-" if not v else "media %d %%, m\xednima %d %%" % (media(v), min(v))))\n',
                '    if lentos:\n',
                '        L += ["", "## Pasos m\xe1s lentos que la \xfaltima vez (un minuto y un 10 % o m\xe1s)", ""] + lentos\n',
            ]),
            (253, 253, [
                '        fin, hilo = threading.Event(), None\n',
                '        if PMSET and c and os.path.isdir(c):\n',
                '            hilo = threading.Thread(target=vigilar_freno, args=(c, nombre, fin), daemon=True)\n',
                '            hilo.start()\n',
            ]),
            (261, 261, [
                '        fin.set()\n',
                '        if hilo:\n',
                '            hilo.join(6)\n',
            ]),
            (285, 285, [
                '        fr = frenos(carpeta() or "")\n',
                '        if fr:\n',
                '            rt = os.path.join(DIR, "emecas_termico_%s.tsv" % meta)\n',
                '            with open(rt + ".tmp", "w", encoding="utf-8") as f:\n',
                '                f.writelines("%s\\t%d\\n" % (p, media(v)) for p, v in fr.items())\n',
                '            os.replace(rt + ".tmp", rt)\n',
            ]),
        ]),
        'scripts/emecas/test_emecas_paso.py': (
            'cbce8fb49443f53c1d2ec12134e44a79e945d288a99683a4e14114e65870512e',
            'af40a000058e392572811fcdf550d691dbd911bcd60d218e3266a12ada691ed4', [
            (8, 8, [
                'import time\n',
            ]),
            (18, 19, [
                '        self.env = dict(os.environ, EMECAS_PROGRESO_DIR=self.d, EMECAS_PMSET="/no/existe")\n',
            ]),
            (149, 149, [
                '    def pmset(self, texto, rc=0):\n',
                '        """Un pmset falso que contesta texto."""\n',
                '        r = os.path.join(self.d, "pmset")\n',
                '        with open(r, "w", encoding="utf-8") as f:\n',
                '            f.write("#!/bin/sh\\n[ \\"$*\\" = \'-g therm\' ] || exit 9\\ncat <<\'X\'\\n%s\\nX\\nexit %d\\n" % (texto, rc))\n',
                '        os.chmod(r, 0o755)\n',
                '        self.env["EMECAS_PMSET"] = r\n',
                '\n',
                '    def resumen(self):\n',
                '        with open(os.path.join(self.corrida(), "resumen.md"), encoding="utf-8") as f:\n',
                '            return f.read()\n',
                '\n',
                '    # lo que contest\xf3 el Mac de Alonso el 1-ene-2027\n',
                '    MAC = ("Note: No thermal warning level has been recorded\\nNote: No performance warning level has been recorded\\n"\n',
                '           "2027-01-01 08:39:22 +0100 CPU Power notify\\n\\tCPU_Scheduler_Limit \\t= 100\\n\\tCPU_Available_CPUs \\t= 16\\n"\n',
                '           "\\tCPU_Speed_Limit \\t= %d")\n',
                '\n',
                '    def test_freno_del_procesador_en_el_resumen_y_guardado(self):\n',
                '        self.pmset(self.MAC % 90)\n',
                '        self.h("inicio", "emecas")\n',
                '        self.assertEqual(self.h("paso", "emecas", "compilar", "--", "sh", "-c", "exit 0")[0], 0)\n',
                '        self.h("fin", "emecas", "emecas")\n',
                '        r = self.resumen()\n',
                '        self.assertIn("velocidad media 90 %, m\xednima 90 % en compilar", r)\n',
                '        self.assertIn("| media 90 %, m\xednima 90 % |", r)\n',
                '        with open(os.path.join(self.d, "emecas_termico_emecas.tsv"), encoding="utf-8") as f:\n',
                '            self.assertEqual(f.read(), "compilar\\t90\\n")\n',
                '\n',
                '    def test_sin_dato_del_freno_no_falla_nada(self):\n',
                '        for texto, rc in (("Note: No thermal warning level has been recorded", 0), ("", 1)):\n',
                '            self.setUp()\n',
                '            self.pmset(texto, rc)\n',
                '            self.h("inicio", "emecas")\n',
                '            self.assertEqual(self.h("paso", "emecas", "x", "--", "sh", "-c", "exit 3")[0], 3)\n',
                '            self.assertIn("freno del procesador: sin medir", self.resumen())\n',
                '            self.assertFalse(os.path.exists(os.path.join(self.corrida(), "termico.tsv")))\n',
                '\n',
                '    def test_un_pmset_colgado_no_retrasa_el_paso(self):\n',
                '        r = os.path.join(self.d, "pmset")\n',
                '        with open(r, "w", encoding="utf-8") as f:\n',
                '            f.write("#!/bin/sh\\nexec sleep 30\\n")\n',
                '        os.chmod(r, 0o755)\n',
                '        self.env["EMECAS_PMSET"] = r\n',
                '        self.h("inicio", "emecas")\n',
                '        t = time.time()\n',
                '        self.assertEqual(self.h("paso", "emecas", "x", "--", "true")[0], 0)\n',
                '        self.assertLess(time.time() - t, 8)\n',
                '\n',
                '    def test_lecturas_cada_muestra_hasta_que_acaba_el_paso(self):\n',
                '        self.pmset(self.MAC % 72)\n',
                '        os.environ["EMECAS_PMSET"] = self.env["EMECAS_PMSET"]\n',
                '        self.addCleanup(os.environ.pop, "EMECAS_PMSET", None)\n',
                '        m = self.modulo()\n',
                '        m.MUESTRA_S = 0.2\n',
                '        m.main(["inicio", "emecas"])\n',
                '        m.main(["paso", "emecas", "largo", "--", "sleep", "1"])\n',
                '        v = m.frenos(self.corrida())["largo"]\n',
                '        self.assertTrue(3 <= len(v) <= 6, v)\n',
                '        self.assertEqual(set(v), {72})\n',
                '\n',
                '    def test_un_paso_mas_lento_dice_si_lo_explica_el_freno(self):\n',
                '        m = self.modulo()\n',
                '        m.main(["inicio", "emecas"])\n',
                '        c = self.corrida()\n',
                '        with open(os.path.join(self.d, "emecas_progreso.txt"), "a", encoding="utf-8") as f:\n',
                '            f.write("INICIO a 0\\nFIN a 400 0\\nINICIO b 400\\nFIN b 800 0\\nINICIO c 800\\nFIN c 905 0\\nINICIO d 905\\nFIN d 1305 0\\nINICIO e 1305\\nFIN e 2375 0\\n")\n',
                '        with open(os.path.join(self.d, "emecas_tiempos_emecas.tsv"), "w", encoding="utf-8") as f:\n',
                '            f.write("a\\t200\\nb\\t200\\nc\\t100\\nd\\t200\\ne\\t1000\\n")\n',
                '        with open(os.path.join(self.d, "emecas_termico_emecas.tsv"), "w", encoding="utf-8") as f:\n',
                '            f.write("a\\t95\\nb\\t60\\nc\\t95\\n")\n',
                '        with open(os.path.join(c, "termico.tsv"), "w", encoding="utf-8") as f:\n',
                '            f.write("1\\ta\\t80\\n2\\ta\\t50\\n3\\tb\\t60\\n4\\tc\\t50\\n5\\td\\t70\\nrota\\n")\n',
                '        m.escribir_resumen("PASA")\n',
                '        r = self.resumen()\n',
                '        self.assertIn("- a: +3m20s (antes 3m20s). El procesador ha ido al 65 % de media y la \xfaltima vez al 95 %: m\xe1s frenado", r)\n',
                '        self.assertIn("- b: +3m20s (antes 3m20s). El procesador ha ido al 60 % de media y la \xfaltima vez al 60 %: el freno no lo explica", r)\n',
                '        self.assertNotIn("- c:", r)  # un 5 % y 5 s\n',
                '        self.assertNotIn("- e:", r)  # m\xe1s de un minuto, pero un 7 %\n',
                '        self.assertIn("- d: +3m20s (antes 3m20s). El procesador ha ido al 70 % de media; sin dato", r)\n',
                '        self.assertIn("m\xednima 50 % en a", r)\n',
                '\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d374_freno_termico.py 1')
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
