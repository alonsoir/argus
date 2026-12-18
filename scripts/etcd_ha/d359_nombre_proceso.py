#!/usr/bin/env python3
"""d359_nombre_proceso.py - PROCESO-NOMBRE-D359: buscar los procesos por su linea de ordenes completa (pgrep -x no encuentra nombres de mas de 15 caracteres y pgrep -f suelto se encuentra a si mismo)

Uso, desde la raiz del repo:  python3 scripts/etcd_ha/d359_nombre_proceso.py
Comprueba el sha256 de partida, las lineas que sustituye y el sha256 de llegada. Si algo no cuadra, no escribe nada.
Conserva el modo de los ficheros. No ejecuta git.
"""
import hashlib
import os
import sys

FICHEROS = [{'f': 'Makefile',
  'antes': '6aec1bba3bd763f087c7206dbe3e0777b08e801801a35318f6bd4a582741973e',
  'despues': 'fd430374ec4b9c9fbc1cdc1980cbd0790bb21f97b194059420ec308540a83a00',
  'trozos': [(911,
    [],
    ['# [PROCESO-NOMBRE-D359] \xbfEst\xe1 en marcha <binario>? Por la l\xednea de \xf3rdenes completa, con el binario como primera palabra:',
     '#  - pgrep -x compara con el nombre que guarda Linux, cortado a 15 caracteres: \xabfirewall-acl-agent\xbb no sal\xeda nunca;',
     '#  - pgrep -f <nombre> a secas encuentra tambi\xe9n el bash que lo lanza, que lo lleva en su l\xednea: sal\xeda siempre RUNNING.',
     '# Imprime el PID y la l\xednea entera. Para usar dentro de vagrant ssh -c "\u2026". Lo comprueba test-nombre-proceso.',
     "en_marcha = pgrep -a -f '^[^ ]*$(1)( |\\$$)'",
     '']),
   (918,
    ['\t@vagrant ssh -c "( tmux has-session -t ml-detector 2>/dev/null || pgrep -x ml-detector >/dev/null 2>&1 ) && echo \'  \u2705 ml-detector:   RUNNING\' || echo \'  \u274c ml-detector:   STOPPED\'"'],
    ['\t@vagrant ssh -c "( tmux has-session -t ml-detector 2>/dev/null || $(call en_marcha,ml-detector) >/dev/null 2>&1 ) && echo \'  \u2705 ml-detector:   RUNNING\' || echo \'  \u274c ml-detector:   STOPPED\'"']),
   (934,
    ['\t@vagrant ssh -c "( tmux has-session -t firewall 2>/dev/null || pgrep -x firewall-acl-agent >/dev/null 2>&1 ) && echo \'  \u2705 firewall:      RUNNING\' || echo \'  \u274c firewall:      STOPPED\'"'],
    ['\t@vagrant ssh -c "( tmux has-session -t firewall 2>/dev/null || $(call en_marcha,firewall-acl-agent) >/dev/null 2>&1 ) && echo \'  \u2705 firewall:      RUNNING\' || echo \'  \u274c firewall:      STOPPED\'"']),
   (1057,
    [],
    ['',
     '# [PROCESO-NOMBRE-D359] test-nombre-proceso (Mac, sin VMs): nadie busca un proceso por un nombre de m\xe1s de 15 caracteres ni con',
     '# un patr\xf3n que se encuentra a s\xed mismo; y el de en_marcha acierta con l\xedneas de \xf3rdenes de verdad.',
     '.PHONY: test-nombre-proceso',
     'test-nombre-proceso:',
     '\t@python3 -I scripts/testing/test_nombre_proceso.py']),
   (1406,
    [],
    ['\t@$(EMECAS_PASO) test-nombre-proceso -- $(MAKE) test-nombre-proceso']),
   (2352,
    ['\t@vagrant ssh -c "pgrep -a -f firewall-acl-agent && echo \'\u2705 Firewall: RUNNING\' || echo \'\u274c Firewall: STOPPED\'"',
     '\t@vagrant ssh -c "pgrep -a -f ml-detector && echo \'\u2705 Detector: RUNNING\' || echo \'\u274c Detector: STOPPED\'"',
     '\t@vagrant ssh -c "pgrep -a -f \'sniffer.*-c\' && echo \'\u2705 Sniffer:  RUNNING\' || echo \'\u274c Sniffer:  STOPPED\'"'],
    ['\t@vagrant ssh -c "$(call en_marcha,firewall-acl-agent) && echo \'\u2705 Firewall: RUNNING\' || echo \'\u274c Firewall: STOPPED\'"',
     '\t@vagrant ssh -c "$(call en_marcha,ml-detector) && echo \'\u2705 Detector: RUNNING\' || echo \'\u274c Detector: STOPPED\'"',
     '\t@vagrant ssh -c "$(call en_marcha,sniffer(-libpcap)?) && echo \'\u2705 Sniffer:  RUNNING\' || echo \'\u274c Sniffer:  STOPPED\'"']),
   (2358,
    ['\t@vagrant ssh -c "pgrep -a -f etcd-server && echo \'\u2705 etcd-server: RUNNING\' || echo \'\u274c etcd-server: STOPPED\'"'],
    ['\t@vagrant ssh -c "$(call en_marcha,etcd-server) && echo \'\u2705 etcd-server: RUNNING\' || echo \'\u274c etcd-server: STOPPED\'"'])]},
 {'f': 'Vagrantfile',
  'antes': 'cd05341c86b0dfd796bdd944f80959aec404559424e9a5c6551aa07c76facf39',
  'despues': '1b1d4c949d457414a3da930ef0421ec8cac2975e23fcca9ca2ce371112a4d02b',
  'trozos': [(584,
    ["alias kill-lab='sudo pkill -9 firewall-acl-agent; sudo pkill -9 ml-detector; sudo pkill -9 sniffer'",
     "alias status-lab='pgrep -a firewall-acl-agent; pgrep -a ml-detector; pgrep -a sniffer'"],
    ['# firewall-acl-ag: Linux corta el nombre del proceso a 15 caracteres; con el nombre entero no lo encontraba [PROCESO-NOMBRE-D359]',
     "alias kill-lab='sudo pkill -9 firewall-acl-ag; sudo pkill -9 ml-detector; sudo pkill -9 sniffer'",
     "alias status-lab='pgrep -a firewall-acl-ag; pgrep -a ml-detector; pgrep -a sniffer'"])]},
 {'f': 'scripts/run_lab_dev.sh',
  'antes': 'c02a310bc57b433fa0c89d0df6aba0b4cc3b406bf6c7112c4dbe7de815e34dbf',
  'despues': '3e968fcc7f485f0b083b82527f7f5d6e0701f42cf12e452df82e7618708c1c88',
  'trozos': [(50,
    ['sudo pkill -9 firewall-acl-agent 2>/dev/null || true'],
    ['# firewall-acl-ag: Linux corta el nombre del proceso a 15 caracteres [PROCESO-NOMBRE-D359]',
     'sudo pkill -9 firewall-acl-ag 2>/dev/null || true'])]},
 {'f': 'scripts/testing/test_nombre_proceso.py',
  'antes': '',
  'despues': '08e088d756cff8ce4dba645d0725e015e4474e75d675b516ec245fa09e36dbe0',
  'trozos': [(0,
    [''],
    ['#!/usr/bin/env python3',
     '"""[PROCESO-NOMBRE-D359] test-nombre-proceso (Mac, sin VMs ni red): c\xf3mo se busca un proceso por su nombre.',
     '',
     '  (1) pgrep/pkill/killall sin -f comparan con el nombre que guarda Linux, cortado a 15 caracteres: ning\xfan nombre m\xe1s largo;',
     '  (2) pgrep -f <patr\xf3n> seguido de \xab&& echo\xbb (un estado) tiene que anclarse con ^: si no, encuentra el propio bash que lo lanza;',
     '  (3) el patr\xf3n de en_marcha (Makefile) acierta con l\xedneas de \xf3rdenes de verdad y no con las que solo nombran al binario.',
     'Mira los ficheros trackeados (Makefile, Vagrantfile y los .sh, sin los parcheadores dNNN_*). Cada regla se prueba adem\xe1s',
     'contra una copia rota a prop\xf3sito. Coste lineal en las l\xedneas le\xeddas.',
     '"""',
     'import re',
     'import subprocess',
     'import sys',
     '',
     'MAX = 15  # TASK_COMM_LEN - 1',
     'BUSCA = re.compile(r"\\b(pgrep|pkill|killall)\\b((?:\\s+-{1,2}[A-Za-z0-9-]+)*)\\s+([^\\s;&|)]+)")',
     '',
     '',
     'def ficheros():',
     '    r = subprocess.run(["git", "ls-files", "-z", "--", "Makefile", "Vagrantfile", "*.sh"], check=True, capture_output=True)',
     '    nombres = [n for n in r.stdout.decode("utf-8").split("\\0") if n]',
     '    for n in nombres:',
     '        if re.search(r"(^|/)d\\d{3}[_a-z]", n) or n.startswith(("site/", "docs/")):',
     '            continue',
     '        with open(n, encoding="utf-8", errors="replace") as f:',
     '            yield n, f.read()',
     '',
     '',
     'def con_f(opciones):',
     '    return any(re.fullmatch(r"-[A-Za-z0-9]*f[A-Za-z0-9]*|--full", o) for o in opciones.split())',
     '',
     '',
     'def revisar(nombre, texto):',
     '    malos = []',
     '    for i, linea in enumerate(texto.split("\\n"), 1):',
     '        if re.match(r"\\s*(@?#|//)", linea):',
     '            continue',
     '        for m in BUSCA.finditer(linea):',
     '            objetivo = m.group(3).strip("\'\\"")',
     '            if not con_f(m.group(2)):',
     '                if re.fullmatch(r"[A-Za-z0-9_.-]+", objetivo) and len(objetivo) > MAX:',
     '                    malos.append("%s:%d: (1) \xab%s\xbb tiene %d caracteres; Linux guarda %d" %',
     '                                 (nombre, i, objetivo, len(objetivo), MAX))',
     '            elif m.group(1) == "pgrep" and not objetivo.startswith("^") and re.search(r"&&\\s*echo", linea[m.end():]):',
     '                malos.append("%s:%d: (2) pgrep -f %s se encuentra a s\xed mismo" % (nombre, i, objetivo))',
     '    return malos',
     '',
     '',
     'def patron(makefile, binario):',
     '    m = re.search(r"^en_marcha = pgrep -a -f \'([^\']+)\'$", makefile, re.M)',
     '    if not m:',
     '        return None',
     '    return m.group(1).replace("$(1)", binario).replace(r"\\$$", "$")',
     '',
     '',
     'def casos(makefile):',
     '    malos = []',
     '    for binario in ("firewall-acl-agent", "ml-detector", "sniffer(-libpcap)?", "etcd-server"):',
     '        p = patron(makefile, binario)',
     '        if p is None:',
     '            return ["Makefile: (3) no encuentro en_marcha"]',
     '        b = binario.replace("(-libpcap)?", "")',
     '        for linea, esperado in (',
     '                ("./%s -c /etc/ml-defender/x.json" % b, True),',
     '                ("/opt/argus/bin/%s -c /etc/ml-defender/x.json" % b, True),',
     '                ("./%s" % b, True),',
     '                ("bash -c pgrep -a -f \'%s\' && echo RUNNING || echo STOPPED" % p, False),',
     '                ("sudo env LD_LIBRARY_PATH=/usr/local/lib ./%s -c /etc/ml-defender/x.json" % b, False),',
     '                ("tail -f /vagrant/logs/lab/%s.log" % b, False),',
     '                ("./%s-otro -c x" % b, False)):',
     '            if bool(re.search(p, linea)) != esperado:',
     '                malos.append("Makefile: (3) en_marcha %s: \xab%s\xbb deb\xeda dar %s" % (binario, linea, esperado))',
     '    return malos',
     '',
     '',
     'def main():',
     '    total = 0',
     '    todo = dict(ficheros())',
     '    malos = [x for n, t in todo.items() for x in revisar(n, t)] + casos(todo["Makefile"])',
     '    usos = len(re.findall(r"\\$\\(call en_marcha,", todo["Makefile"]))',
     '    if usos < 6:',
     '        malos.append("Makefile: en_marcha se usa %d veces; se esperaban al menos 6" % usos)',
     '    for x in malos:',
     '        print("\u274c " + x)',
     '    total += len(malos)',
     '    if not malos:',
     '        print("\u2705 el repo: %d ficheros, en_marcha en %d sitios" % (len(todo), usos))',
     '',
     '    mk = todo["Makefile"]',
     '    rotas = (',
     '        ("pgrep_x_largo", mk.replace("$(call en_marcha,firewall-acl-agent) >/dev/null", "pgrep -x firewall-acl-agent >/dev/null", 1)),',
     '        ("pkill_largo", mk + "\\n\\tsudo pkill -9 firewall-acl-agent\\n"),',
     '        ("pgrep_f_suelto", mk.replace("$(call en_marcha,ml-detector) && echo", "pgrep -a -f ml-detector && echo", 1)),',
     '        ("sin_ancla", mk.replace("pgrep -a -f \'^[^ ]*$(1)", "pgrep -a -f \'$(1)", 1)),',
     '        ("sin_final", mk.replace("$(1)( |\\\\$$)\'", "$(1)\'", 1)),',
     '    )',
     '    for nombre, t in rotas:',
     '        if t == mk:',
     '            print("\u274c variante %s: no cambi\xf3 nada" % nombre)',
     '            total += 1',
     '            continue',
     '        m = revisar("Makefile", t) + casos(t)',
     '        print("\u2705 variante %s: %s" % (nombre, m[0][:110]) if m else "\u274c variante %s (la dio por buena)" % nombre)',
     '        total += not m',
     '    print("\\n[PROCESO-NOMBRE] " + ("PASA" if total == 0 else "FALLA: %d" % total))',
     '    return 1 if total else 0',
     '',
     '',
     'if __name__ == "__main__":',
     '    sys.exit(main())',
     ''])]}]


def main():
    if len(sys.argv) != 1:
        sys.exit("uso: python3 scripts/etcd_ha/d359_nombre_proceso.py")
    escribir = []
    for x in FICHEROS:
        if not x["antes"] and os.path.lexists(x["f"]):
            sys.exit("PARADA: %s ya existe (nada escrito)" % x["f"])
        try:
            b = b""
            if x["antes"]:
                with open(x["f"], "rb") as g:
                    b = g.read()
        except OSError as e:
            sys.exit("PARADA: %s (nada escrito; ejecutalo desde la raiz del repo)" % e)
        h = hashlib.sha256(b).hexdigest()
        if h == x["despues"]:
            sys.exit("PARADA: %s ya tiene el cambio (nada escrito)" % x["f"])
        if x["antes"] and h != x["antes"]:
            sys.exit("PARADA: %s no es el de partida (nada escrito)" % x["f"])
        lineas = b.decode("utf-8").split("\n")
        for i, viejas, nuevas in reversed(x["trozos"]):
            if lineas[i:i + len(viejas)] != viejas:
                sys.exit("PARADA: %s, linea %d: no cuadra (nada escrito)" % (x["f"], i + 1))
            lineas[i:i + len(viejas)] = nuevas
        n = "\n".join(lineas).encode("utf-8")
        if hashlib.sha256(n).hexdigest() != x["despues"]:
            sys.exit("PARADA: %s: el resultado no es el esperado (nada escrito)" % x["f"])
        escribir.append((x["f"], n))
    for f, n in escribir:
        os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
        with open(f, "wb") as g:  # sobre el mismo fichero: conserva el modo
            g.write(n)
        print("OK %s  %s" % (hashlib.sha256(n).hexdigest(), f))


main()
