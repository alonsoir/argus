#!/usr/bin/env python3
# d373_captura_ipv6.py - DAY373 (CAPTURA-IPV6-D373). En la raiz del repo, rama fix/d373-captura-ipv6, sobre fix/d373-aviso-destino:
#   python3 scripts/etcd_ha/d373_captura_ipv6.py 1
# Comprueba el sha256 de partida de todos los ficheros y el de llegada antes de escribir nada; conserva el modo.
import hashlib
import os
import sys

# fichero: (sha256 de partida o None si es nuevo, sha256 de llegada, [(linea_desde, linea_hasta, lineas nuevas)])
PASOS = {
    '1': {
        'Makefile': (
            'cfcec0e409adf228436dbc67b007313d4e3a937e4d13180e5c5e2c8dd58c7f26',
            'a9f7fbea1efab97fcd397f01a6ba4091ddd4f2a51e8436ab4389df5933e132ba', [
            (1345, 1345, [
                '\t@perl scripts/emecas/con_limite.pl $$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml 2>/dev/null) \\\n',
                '\t  vagrant ssh defender -c "sudo bash /vagrant/scripts/despliegue/test_captura_ipv6_vm.sh" < /dev/null\n',
            ]),
        ]),
        'Vagrantfile': (
            '296d6663922a81e24a0e7260f9091e8d4638f7850902b28f426998a81f4eac6d',
            '9df3f656018b00b7129a24a7fc7d724cd2ab8975a6676ee60440df0241f75661', [
            (318, 324, [
                '      # [IPV6-REENVIO-D371] solo IPv4: aRGus no activa el reenv\xedo IPv6. Que las interfaces de captura no acepten anuncios de\n',
                '      # router lo hace argus-aplicar-config al desplegar sniffer.json, igual que en producci\xf3n [CAPTURA-IPV6-D373]\n',
            ]),
        ]),
        'ansible/playbooks/deploy_configs.yml': (
            '076c777d4db310b73340b2e50a12801a10c2fbb95258a925aa005fe0eec075c6',
            '9dbfaa3c53e93983a8ba578a16d4ce7c0ca157ea281dd5f860052d2c16a1eaec', [
            (150, 151, [
                '        msg: "{{ pl_aplicar.results | map(attribute=\'stdout_lines\') | flatten | select(\'search\', \'APLICAR-CONFIG|CAPTURA-IPV6\') | list }}"\n',
            ]),
        ]),
        'provisioning/vigilancia/aviso.json': (
            '9837e11507f62b440b01c2387bf2a3fb2ba8c52b126f3c8ca477d023b2741b17',
            'a215e63c9373d7c2ed140a99e141b26a9312beca6cbe3f418c85b09003271056', [
            (91, 91, [
                '    },\n',
                '    "100566": {\n',
                '      "componente": "tarjetas de captura",\n',
                '      "que": "Una tarjeta de red que aRGus vigila usa una configuraci\xf3n IPv6 que le ha dado un equipo de la red, y puede ser un equipo cualquiera.",\n',
                '      "protegido": "aRGus vigila igual, pero esa tarjeta queda sin esta protecci\xf3n hasta que decidas.",\n',
                '      "hacer": "En esa m\xe1quina: sudo journalctl -t argus-aplicar-config | grep CAPTURA-IPV6. Dice qu\xe9 tarjeta es y las \xf3rdenes exactas."\n',
                '    },\n',
                '    "100567": {\n',
                '      "componente": "tarjetas de captura",\n',
                '      "que": "No se ha podido comprobar o proteger el IPv6 de una tarjeta de red que aRGus vigila.",\n',
                '      "protegido": "aRGus vigila igual, pero esa tarjeta puede estar sin esta protecci\xf3n.",\n',
                '      "hacer": "En esa m\xe1quina: sudo journalctl -t argus-aplicar-config | grep CAPTURA-IPV6. Dice qu\xe9 ha fallado; arr\xe9glalo y despliega otra vez."\n',
            ]),
        ]),
        'provisioning/wazuh/argus/decoders/argus_decoders.xml': (
            '4241dd0b4b80bb627cfd68c75c89e8d283cb3c38de4ec113f7edf9f019df1e74',
            'f5a945ff5abe5e38a6b78fda48bb8a8e819e983c1e1836916aa5ffdc8573d388', [
            (40, 40, [
                '<decoder name="argus-aplicar-config-captura">\n',
                '  <parent>argus-aplicar-config</parent>\n',
                '  <regex>CAPTURA-IPV6\\p comp=(\\S+) tarjeta=(\\S+) captura=(\\S+) </regex>\n',
                '  <order>argus_comp,argus_tarjeta,argus_captura</order>\n',
                '</decoder>\n',
                '\n',
            ]),
        ]),
        'provisioning/wazuh/argus/rules/argus_rules.xml': (
            '17b0dde03c61bbe1755092b12be32281dfe9e3787e33ddbd5955faef7f4cfc4a',
            '8357a7b7691e79a66337b8a2fe5b917b3d2eafae70ee83cadc2c471cda59b8ab', [
            (151, 151, [
                '  <!-- [CAPTURA-IPV6-D373] las tarjetas que vigila aRGus; de nivel 12 lo que tiene que decidir el administrador -->\n',
                '  <rule id="100566" level="12">\n',
                '    <if_sid>100560</if_sid>\n',
                '    <field name="argus_captura">^en_uso$</field>\n',
                '    <description>aRGus despliegue: $(argus_tarjeta) usa IPv6 aprendido de la red; hace falta una decisi\xf3n</description>\n',
                '  </rule>\n',
                '  <rule id="100567" level="12">\n',
                '    <if_sid>100560</if_sid>\n',
                '    <field name="argus_captura">^error$</field>\n',
                '    <description>aRGus despliegue: no se ha podido proteger el IPv6 de $(argus_tarjeta)</description>\n',
                '  </rule>\n',
                '  <rule id="100568" level="3">\n',
                '    <if_sid>100560</if_sid>\n',
                '    <field name="argus_captura">^puesto$</field>\n',
                '    <description>aRGus despliegue: $(argus_tarjeta) ya no acepta anuncios de router IPv6</description>\n',
                '  </rule>\n',
            ]),
        ]),
        'provisioning/wazuh/argus/tests/casos_reglas.tsv': (
            '81fcb185ff8dafbfbd130f575f61bdb8a3f922d770e2d1b5229baba6a9c0b7db',
            '25993b0cdeef14a3ad0e86f34c4dc0bd3bd1a30eebc368b3822025db6defac41', [
            (50, 50, [
                'captura_en_uso\t100566\t12\tDec 31 12:00:00 bookworm argus-aplicar-config[900]: [CAPTURA-IPV6] comp=sniffer tarjeta=eth1 captura=en_uso msg="eth1 usa una ruta IPv6 que ha aprendido de la red, y aRGus no se la quita: decide t\xfa"\n',
                'captura_error\t100567\t12\tDec 31 12:00:00 bookworm argus-aplicar-config[900]: [CAPTURA-IPV6] comp=sniffer tarjeta=eth1 captura=error msg="no se sabe si eth1 acepta anuncios de router"\n',
                'captura_puesto\t100568\t3\tDec 31 12:00:00 bookworm argus-aplicar-config[900]: [CAPTURA-IPV6] comp=sniffer tarjeta=eth1 captura=puesto msg="ya no acepta anuncios de router (antes, accept_ra=1)"\n',
                'captura_ya_estaba_sin_alerta\t100560\t0\tDec 31 12:00:00 bookworm argus-aplicar-config[900]: [CAPTURA-IPV6] comp=sniffer tarjeta=eth1 captura=ya_estaba msg="no acepta anuncios de router"\n',
            ]),
        ]),
        'scripts/despliegue/argus_aplicar_config.py': (
            '6c2d61751dbd469291da22cd4c107eea6288118004eb70c99698e99c82639bb3',
            'a2a03df8d5fad115be940c9ed58f6ebd6332fdc9a4df6ed9c51bafe0cb5c91af', [
            (24, 24, [
                '\n',
                'Con sniffer.json, adem\xe1s, las tarjetas que aRGus vigila (deployment) dejan de aceptar anuncios de router IPv6, ahora y tras un\n',
                'reinicio (PERSISTENTE) [CAPTURA-IPV6-D373]. Si una ya usa una ruta o una direcci\xf3n aprendidas as\xed, no se toca: se avisa al\n',
                'administrador y decide \xe9l (opci\xf3n A de Alonso, DAY373; regla 100566 de Wazuh, que llega a Discord). Una l\xednea por tarjeta, antes de\n',
                'la final; no cambia el resultado del despliegue:\n',
                '    [CAPTURA-IPV6] comp=sniffer tarjeta=\u2026 captura=puesto|ya_estaba|en_uso|sin_ipv6|error msg="\u2026"\n',
            ]),
            (51, 51, [
                'IP = "/usr/bin/ip"\n',
                'CONF_IPV6 = "/proc/sys/net/ipv6/conf"\n',
                'PERSISTENTE = "/etc/sysctl.d/99-z-argus-captura.conf"  # detr\xe1s de 99-sysctl.conf (/etc/sysctl.conf): manda el \xfaltimo\n',
            ]),
            (58, 59, [
                '             "error": syslog.LOG_ERR, "vuelta_atras": syslog.LOG_CRIT, "sin_servicio": syslog.LOG_ALERT,\n',
                '             "puesto": syslog.LOG_NOTICE, "ya_estaba": syslog.LOG_INFO, "sin_ipv6": syslog.LOG_INFO, "en_uso": syslog.LOG_CRIT}\n',
            ]),
            (373, 373, [
                'class Captura:\n',
                '    """[CAPTURA-IPV6-D373] las tarjetas de captura no aceptan anuncios de router. ejecutar() no lanza: el JSON ya est\xe1 aplicado."""\n',
                '    def __init__(self, conf=CONF_IPV6, ip=IP, persistente=PERSISTENTE):\n',
                '        self.conf, self.ip, self.persistente = conf, ip, persistente\n',
                '\n',
                '    @staticmethod\n',
                '    def tarjetas(datos):\n',
                '        """Las que usa el sniffer con este JSON, ya validado por --check-config (deployment._doc_mode en sniffer.json)."""\n',
                '        d = leer_json(datos)["deployment"]\n',
                '        claves = {"host-only": ["host_interface"], "gateway-only": ["gateway_interface"],\n',
                '                  "dual": ["host_interface", "gateway_interface"]}[d["mode"]]\n',
                '        if d["mode"] == "gateway-only" and "host_interface" in d:\n',
                '            claves.append("host_interface")\n',
                '        n = [d[k]["name"] for k in claves]\n',
                '        for x in n:\n',
                '            if not re.fullmatch(r"[A-Za-z0-9_.-]{1,15}", x) or x in (".", "..", "all", "default"):\n',
                '                raise ValueError(f"nombre de tarjeta {x!r}")\n',
                '        return list(dict.fromkeys(n))\n',
                '\n',
                '    def _ip(self, *args):\n',
                '        r = subprocess.run([self.ip, "-6", "-o", *args], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10,\n',
                '                           env={"PATH": "/usr/sbin:/usr/bin", "LC_ALL": "C"}, check=False)\n',
                '        if r.returncode != 0:\n',
                '            raise OSError(f"ip -6 {\' \'.join(args)}: rc {r.returncode} {r.stderr.strip()}")\n',
                '        return bool(r.stdout.strip())\n',
                '\n',
                '    def _guardadas(self):\n',
                '        try:\n',
                '            with open(self.persistente, encoding="utf-8") as f:\n',
                '                return set(re.findall(r"^net/ipv6/conf/([^/\\s]+)/accept_ra = 0$", f.read(), re.M))\n',
                '        except FileNotFoundError:\n',
                '            return set()\n',
                '\n',
                '    def _guardar(self, nombres):\n',
                '        texto = ("# Generado por argus-aplicar-config al desplegar sniffer.json; no editar a mano\\n"\n',
                '                 + "".join(f"net/ipv6/conf/{n}/accept_ra = 0\\n" for n in sorted(nombres)))\n',
                '        tmp = self.persistente + ".nuevo"\n',
                '        with contextlib.suppress(FileNotFoundError):\n',
                '            os.unlink(tmp)\n',
                '        escribir(tmp, texto.encode(), 0o644)\n',
                '        os.replace(tmp, self.persistente)\n',
                '        sincronizar(os.path.dirname(self.persistente))\n',
                '\n',
                '    def _una(self, t):\n',
                '        """(captura, mensaje). Solo escribe en el n\xfacleo; lo persistente, despu\xe9s."""\n',
                '        ruta = os.path.join(self.conf, t, "accept_ra")\n',
                '        with open(ruta, encoding="ascii") as f:\n',
                '            antes = f.read().strip()\n',
                '        usa = [que for que, hay in (("una ruta", self._ip("route", "show", "table", "all", "proto", "ra", "dev", t)),\n',
                '                                    ("una direcci\xf3n", self._ip("addr", "show", "dev", t, "scope", "global", "dynamic"))) if hay]\n',
                '        if usa:\n',
                '            quien = ("sudo sysctl -w net/ipv6/conf/{0}/accept_ra=0 ; " if antes != "0" else\n',
                '                     "qu\xedtalo del programa que la configura (NetworkManager o systemd-networkd) ; ")\n',
                '            return "en_uso", (f"{t} usa {\' y \'.join(usa)} IPv6 que ha aprendido de la red, y aRGus no se la quita: decide t\xfa. Si {{0}} no "\n',
                '                              f"la necesita, en esta m\xe1quina: {quien}sudo ip -6 route flush dev {{0}} proto ra ; sudo ip -6 addr flush "\n',
                '                              "dev {0} scope global dynamic ; y despliega otra vez. Si la necesita, ponle antes una direcci\xf3n y una "\n',
                '                              "ruta fijas").replace("{0}", t)\n',
                '        if antes == "0":\n',
                '            return "ya_estaba", "no acepta anuncios de router"\n',
                '        with open(ruta, "w", encoding="ascii") as f:\n',
                '            f.write("0")\n',
                '        with open(ruta, encoding="ascii") as f:\n',
                '            if f.read().strip() != "0":\n',
                '                raise OSError(f"{ruta} no se queda a 0")\n',
                '        return "puesto", f"ya no acepta anuncios de router (antes, accept_ra={antes})"\n',
                '\n',
                '    def ejecutar(self, datos):\n',
                '        """[(tarjeta, captura, mensaje)]"""\n',
                '        try:\n',
                '            nombres = self.tarjetas(datos)\n',
                '        except (ValueError, KeyError, TypeError) as e:\n',
                '            return [("ninguna", "error", f"sniffer.json no dice qu\xe9 tarjetas se vigilan: {type(e).__name__} {e}")]\n',
                '        if not os.path.isdir(self.conf):\n',
                '            return [(t, "sin_ipv6", "esta m\xe1quina no tiene IPv6") for t in nombres]\n',
                '        res = {}\n',
                '        for t in nombres:\n',
                '            try:\n',
                '                res[t] = self._una(t)\n',
                '            except (OSError, ValueError, subprocess.TimeoutExpired) as e:\n',
                '                res[t] = ("error", f"no se sabe si {t} acepta anuncios de router: {e}")\n',
                '        try:\n',
                '            guardadas = self._guardadas()\n',
                '            quiere = {t for t in nombres if res[t][0] in ("puesto", "ya_estaba") or t in guardadas}\n',
                '            if quiere != guardadas:\n',
                '                self._guardar(quiere)\n',
                '        except (OSError, ValueError) as e:\n',
                '            for t in nombres:\n',
                '                if res[t][0] in ("puesto", "ya_estaba"):\n',
                '                    res[t] = ("error", f"{t} no los acepta ahora, pero los aceptar\xeda al reiniciar: {e}")\n',
                '        return [(t, *res[t]) for t in nombres]\n',
                '\n',
                '\n',
                'def limpiar(msg):\n',
                '    limpio = " ".join(msg.split()).replace(\'"\', "\'")\n',
                '    return "".join(ch if ch.isprintable() else "?" for ch in limpio)\n',
                '\n',
                '\n',
            ]),
            (374, 376, [
            ]),
            (377, 378, [
                '            f\'usuario={usuario} id=CFG_APLICAR_{resultado.upper()} msg="{limpiar(msg)}"\')\n',
            ]),
            (417, 418, [
                '         salida=escribir_salida, registro=a_syslog, captura=None):\n',
            ]),
            (436, 436, [
                '            if captura and comp == "sniffer":\n',
                '                for tarjeta, que, m in captura.ejecutar(despues):\n',
                '                    tc = f\'[CAPTURA-IPV6] comp=sniffer tarjeta={tarjeta} captura={que} msg="{limpiar(m)}"\'\n',
                '                    registro(que, tc)\n',
                '                    salida(tc)\n',
            ]),
            (446, 447, [
                '    sys.exit(main(sys.argv[1:], captura=Captura()))\n',
            ]),
        ]),
        'scripts/despliegue/test_argus_aplicar_config.py': (
            '7bac4a705a13882c60eb47c64e6a262e191648f2ebed9fe43fb720563043323e',
            'f27b3cb2f407ebaa614fb71aa4a92f810f2fcb26387c731769a8ffaf2e5575b2', [
            (322, 322, [
                'IP_FALSA = """#!/bin/sh\n',
                '# argv: -6 -o route|addr ... dev TARJETA ...\n',
                'while [ $# -gt 0 ]; do case "$1" in route|addr) q=$1 ;; dev) t=$2 ;; esac; shift; done\n',
                '[ ! -e "{d}/ip_falla" ] || exit 2\n',
                'if [ -e "{d}/$t.$q" ]; then echo aprendida; fi\n',
                '"""\n',
                '\n',
                '\n',
                'class CapturaIPv6(Base):\n',
                '    """[CAPTURA-IPV6-D373] con el n\xfacleo de verdad, en test_captura_ipv6_vm.sh."""\n',
                '    def setUp(self):\n',
                '        super().setUp()\n',
                '        self.ejecutable("ip", IP_FALSA)\n',
                '        for t, v in (("eth1", "1"), ("eth2", "2"), ("eth0", "1")):\n',
                '            os.makedirs(os.path.join(self.d, "conf", t))\n',
                '            self.poner(f"conf/{t}/accept_ra", v)\n',
                '        self.per = os.path.join(self.d, "99-z.conf")\n',
                '        self.captura = ap.Captura(os.path.join(self.d, "conf"), os.path.join(self.d, "ip"), self.per)\n',
                '\n',
                '    def json(self, modo="dual", **mas):\n',
                '        d = {"mode": modo, "host_interface": {"name": "eth1"}, "gateway_interface": {"name": "eth2"}}\n',
                '        return json.dumps({"deployment": {**d, **mas}}).encode()\n',
                '\n',
                '    def desplegar_sniffer(self, datos, comp="sniffer"):\n',
                '        self.lineas, self.syslog = [], []\n',
                '        rc = ap.main([comp], io.BytesIO(datos), self.conf, os.path.join(self.d, "estado"), os.path.join(self.d, "candado"),\n',
                '                     os.path.join(self.d, "systemctl"), self.d + "/etc/", os.geteuid(), self.lineas.append,\n',
                '                     lambda r, t: self.syslog.append((r, t)), self.captura)\n',
                '        self.assertEqual(rc, 0, self.lineas)\n',
                '        self.assertIn("[APLICAR-CONFIG]", self.lineas[-1])\n',
                '        return [r for r, t in self.syslog if "[CAPTURA-IPV6]" in t]\n',
                '\n',
                '    def valores(self):\n',
                '        r = {}\n',
                '        for t in ("eth0", "eth1", "eth2"):\n',
                '            with open(os.path.join(self.d, "conf", t, "accept_ra"), encoding="ascii") as f:\n',
                '                r[t] = f.read().strip()\n',
                '        return r\n',
                '\n',
                '    def guardado(self):\n',
                '        with open(self.per, encoding="utf-8") as f:\n',
                '            return [l.strip() for l in f if not l.startswith("#")]\n',
                '\n',
                '    def test_solo_las_de_captura_y_tambien_al_reiniciar(self):\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["puesto", "puesto"])\n',
                '        self.assertEqual(self.valores(), {"eth0": "1", "eth1": "0", "eth2": "0"})\n',
                '        self.assertEqual(self.guardado(), ["net/ipv6/conf/eth1/accept_ra = 0", "net/ipv6/conf/eth2/accept_ra = 0"])\n',
                '        self.assertEqual(stat.S_IMODE(os.stat(self.per).st_mode), 0o644)\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["ya_estaba", "ya_estaba"])\n',
                '\n',
                '    def test_en_uso_no_se_toca_y_se_dice_que_hacer(self):\n',
                '        for que in ("route", "addr"):\n',
                '            self.poner("eth1." + que, "")\n',
                '            self.assertEqual(self.desplegar_sniffer(self.json()), ["en_uso", "puesto" if que == "route" else "ya_estaba"])\n',
                '            self.assertEqual(self.valores()["eth1"], "1")\n',
                '            self.assertEqual(self.guardado(), ["net/ipv6/conf/eth2/accept_ra = 0"])\n',
                '            t = self.syslog[0][1]\n',
                '            for x in ("tarjeta=eth1 ", "sudo sysctl -w net/ipv6/conf/eth1/accept_ra=0", "flush dev eth1 proto ra", "decide t\xfa"):\n',
                '                self.assertIn(x, t)\n',
                '            self.assertNotIn("{", t)\n',
                '            os.unlink(os.path.join(self.d, "eth1." + que))\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["puesto", "ya_estaba"])  # ya decidido\n',
                '\n',
                '    def test_en_uso_por_otro_programa(self):\n',
                '        self.poner("conf/eth1/accept_ra", "0")\n',
                '        self.poner("eth1.route", "")\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json())[0], "en_uso")\n',
                '        self.assertIn("NetworkManager", self.syslog[0][1])\n',
                '\n',
                '    def test_los_modos(self):\n',
                '        for modo, sale in (("host-only", ["eth1"]), ("gateway-only", ["eth2", "eth1"]), ("dual", ["eth1", "eth2"])):\n',
                '            self.assertEqual(ap.Captura.tarjetas(self.json(modo)), sale)\n',
                '\n',
                '    def test_un_fallo_se_dice_y_no_cambia_el_despliegue(self):\n',
                '        self.assertEqual(self.desplegar_sniffer(b\'{"a": 1}\'), ["error"])\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json(host_interface={"name": "../eth0"})), ["error"])\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json(host_interface={"name": "noesta"})), ["error", "puesto"])\n',
                '        self.poner("ip_falla", "")\n',
                '        self.poner("conf/eth1/accept_ra", "1")\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["error", "error"])\n',
                '        self.assertEqual(self.valores()["eth1"], "1")\n',
                '        os.unlink(os.path.join(self.d, "ip_falla"))\n',
                '        self.captura.persistente = os.path.join(self.d, "no", "esta")\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["error", "error"])\n',
                '        self.assertIn("al reiniciar", self.syslog[0][1])\n',
                '\n',
                '    def test_sin_ipv6_y_otros_componentes(self):\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json(), "etcd-server"), [])\n',
                '        self.captura.conf = os.path.join(self.d, "nada")\n',
                '        self.assertEqual(self.desplegar_sniffer(self.json()), ["sin_ipv6", "sin_ipv6"])\n',
                '\n',
                '    def test_el_json_del_repo(self):\n',
                '        with open(os.path.join(RAIZ, "sniffer", "config", "sniffer.json"), "rb") as f:\n',
                '            self.assertEqual(ap.Captura.tarjetas(f.read()), ["eth1", "eth2"])\n',
                '\n',
                '\n',
            ]),
        ]),
        'scripts/testing/ipv6_sin_reenvio.sh': (
            '54cf435e89ff04d3db280c69442f9224f322d1e69ee7b09e77a9fd5f07b4640c',
            '91780e09036f5d7464b37e2d13f3d6f334ab4397411dc8363221d49a6cd8b38b', [
            (4, 5, [
                '#      interfaces de captura (deployment en sniffer.json) no aceptan anuncios de router, tampoco tras un reinicio (lo pone argus-aplicar-config, CAPTURA-IPV6-D373).\n',
            ]),
            (25, 26, [
                'salida=$(perl scripts/emecas/con_limite.pl "$LIM" "$VAGRANT" ssh defender -c \'echo sniffer=$(pgrep -x -c sniffer); echo persistente=$(grep -c "^net.ipv6.*forwarding *= *[1-9]" /etc/sysctl.conf); grep -H . /proc/sys/net/ipv6/conf/*/forwarding /proc/sys/net/ipv6/conf/*/accept_ra; grep "^net/ipv6/conf/.*accept_ra" /etc/sysctl.d/99-z-argus-captura.conf; echo fin\' < /dev/null 2>/dev/null | tr -d \'\\r\')\n',
            ]),
            (35, 36, [
                '  printf \'%s\\n\' "$salida" | grep -qxF "net/ipv6/conf/$i/accept_ra = 0" || { echo "\u274c ipv6-sin-reenvio: $i los aceptar\xeda al reiniciar (falta en 99-z-argus-captura.conf: lo pone argus-aplicar-config al desplegar sniffer.json)"; exit 1; }\n',
            ]),
        ]),
        'scripts/testing/test_ipv6_sin_reenvio.sh': (
            '576b292d45c5522f512a656651d92f6c992cd75c8791f37fc19c2f54e07c89d8',
            'c108efcc8cf59d4c473e36477805c427a4c967a6fcb3cb25e9e66cb2caa11f15', [
            (24, 25, [
                '  printf \'net/ipv6/conf/%s/accept_ra = %s\\r\\n\' eth1 0 eth2 "${6:-0}"\n',
            ]),
        ]),
        'scripts/despliegue/test_captura_ipv6_vm.sh': (
            None,
            '921d93d655fb105e3ef488add1523330e5021c8f07574bbb634dfd4652631d23', [
            (0, 0, [
                '#!/usr/bin/env bash\n',
                '# scripts/despliegue/test_captura_ipv6_vm.sh \u2014 [CAPTURA-IPV6-D373] argus-aplicar-config y el IPv6 de las tarjetas de captura, con\n',
                '# el n\xfacleo y el ip de verdad. Root, en el defender (make test-ipv6-sin-reenvio). Todo pasa en un espacio de red propio, con dos\n',
                '# tarjetas virtuales que desaparecen al acabar: ni la red de la m\xe1quina ni /etc/sysctl.d cambian, y nada va a syslog.\n',
                '#   C1 lo instalado es lo del repo;   C2 una tarjeta sin nada aprendido: puesto, y despu\xe9s ya_estaba;\n',
                '#   C3 con una ruta aprendida: en_uso y no se toca;   C4 tras las \xf3rdenes que da el aviso: ya_estaba.\n',
                'set -u\n',
                'LC_ALL=C; export LC_ALL\n',
                '[ "$(id -u)" = 0 ] || { echo "\u274c hace falta root"; exit 1; }\n',
                'RAIZ=$(cd "$(dirname "$0")/../.." && pwd)\n',
                'ORDEN=/usr/local/sbin/argus-aplicar-config\n',
                'if [ "${1:-}" != dentro ]; then\n',
                '  D=$(mktemp -d); trap \'rm -rf "$D"\' EXIT\n',
                '  D=$D timeout 60 unshare -n bash "$0" dentro\n',
                '  exit $?\n',
                'fi\n',
                'fallos=0\n',
                'ver() { if [ "$1" = 0 ]; then echo "PASA  $2"; else echo "FALLA $2"; fallos=$((fallos + 1)); fi; }\n',
                'A=/proc/sys/net/ipv6/conf/argusc0/accept_ra\n',
                'probar() {\n',
                "  python3 -I -c '\n",
                'import importlib.machinery, importlib.util, json, sys\n',
                'sys.dont_write_bytecode = True\n',
                'c = importlib.machinery.SourceFileLoader("orden", sys.argv[1])\n',
                'm = importlib.util.module_from_spec(importlib.util.spec_from_loader("orden", c))\n',
                'c.exec_module(m)\n',
                'j = json.dumps({"deployment": {"mode": "host-only", "host_interface": {"name": "argusc0"}}}).encode()\n',
                'for r in m.Captura(persistente=sys.argv[2]).ejecutar(j):\n',
                '    print(*r)\' "$ORDEN" "$D/c.conf"\n',
                '}\n',
                'caso() {  # nombre, resultado esperado, accept_ra que tiene que quedar\n',
                '  local s; s=$(probar 2>&1)\n',
                '  if grep -q "^argusc0 $2 " <<< "$s" && [ "$(cat $A)" = "$3" ]; then ver 0 "$1"; else ver 1 "$1 (accept_ra=$(cat $A)): $s"; fi\n',
                '}\n',
                'cmp -s "$RAIZ/scripts/despliegue/argus_aplicar_config.py" "$ORDEN"; ver $? "C1 la orden es la del repo"\n',
                'ip link add argusc0 type veth peer name argusc1 && ip link set argusc1 up && ip link set argusc0 up || { echo "\u274c sin tarjetas de prueba"; exit 1; }\n',
                'echo 1 > $A\n',
                'caso "C2 sin nada aprendido, se pone a 0" puesto 0\n',
                'grep -qxF "net/ipv6/conf/argusc0/accept_ra = 0" "$D/c.conf"; ver $? "C2 y queda para el reinicio"\n',
                'caso "C2 la segunda vez ya estaba" ya_estaba 0\n',
                'rm "$D/c.conf"; echo 1 > $A\n',
                'ip -6 route add default via fe80::1 dev argusc0 proto ra || { echo "\u274c sin ruta de prueba"; exit 1; }\n',
                'caso "C3 con una ruta aprendida no se toca" en_uso 1\n',
                '[ ! -e "$D/c.conf" ]; ver $? "C3 ni queda para el reinicio"\n',
                'M=$(probar)\n',
                'grep -q \'sudo sysctl -w net/ipv6/conf/argusc0/accept_ra=0 ; sudo ip -6 route flush dev argusc0 proto ra ; sudo ip -6 addr flush dev argusc0 scope global dynamic ;\' <<< "$M"\n',
                'ver $? "C4 el aviso da las \xf3rdenes"\n',
                'sysctl -q -w net/ipv6/conf/argusc0/accept_ra=0; ip -6 route flush dev argusc0 proto ra; ip -6 addr flush dev argusc0 scope global dynamic\n',
                'caso "C4 y despu\xe9s de ellas, protegida" ya_estaba 0\n',
                'if [ "$fallos" = 0 ]; then echo "PASA test_captura_ipv6_vm"; exit 0; fi\n',
                'echo "FALLA test_captura_ipv6_vm ($fallos)"; exit 1\n',
            ]),
        ]),
    },
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in PASOS:
        sys.exit('uso: d373_captura_ipv6.py 1')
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
