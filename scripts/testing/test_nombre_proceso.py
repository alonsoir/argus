#!/usr/bin/env python3
"""[PROCESO-NOMBRE-D359] test-nombre-proceso (Mac, sin VMs ni red): cómo se busca un proceso por su nombre.

  (1) pgrep/pkill/killall sin -f comparan con el nombre que guarda Linux, cortado a 15 caracteres: ningún nombre más largo;
  (2) pgrep -f <patrón> seguido de «&& echo» (un estado) tiene que anclarse con ^: si no, encuentra el propio bash que lo lanza;
  (3) el patrón de en_marcha (Makefile) acierta con líneas de órdenes de verdad y no con las que solo nombran al binario.
Mira los ficheros trackeados (Makefile, Vagrantfile y los .sh, sin los parcheadores dNNN_*). Cada regla se prueba además
contra una copia rota a propósito. Coste lineal en las líneas leídas.
"""
import re
import subprocess
import sys

MAX = 15  # TASK_COMM_LEN - 1
BUSCA = re.compile(r"\b(pgrep|pkill|killall)\b((?:\s+-{1,2}[A-Za-z0-9-]+)*)\s+([^\s;&|)]+)")


def ficheros():
    r = subprocess.run(["git", "ls-files", "-z", "--", "Makefile", "Vagrantfile", "*.sh"], check=True, capture_output=True)
    nombres = [n for n in r.stdout.decode("utf-8").split("\0") if n]
    for n in nombres:
        if re.search(r"(^|/)d\d{3}[_a-z]", n) or n.startswith(("site/", "docs/")):
            continue
        with open(n, encoding="utf-8", errors="replace") as f:
            yield n, f.read()


def con_f(opciones):
    return any(re.fullmatch(r"-[A-Za-z0-9]*f[A-Za-z0-9]*|--full", o) for o in opciones.split())


def revisar(nombre, texto):
    malos = []
    for i, linea in enumerate(texto.split("\n"), 1):
        if re.match(r"\s*(@?#|//)", linea):
            continue
        for m in BUSCA.finditer(linea):
            objetivo = m.group(3).strip("'\"")
            if not con_f(m.group(2)):
                if re.fullmatch(r"[A-Za-z0-9_.-]+", objetivo) and len(objetivo) > MAX:
                    malos.append("%s:%d: (1) «%s» tiene %d caracteres; Linux guarda %d" %
                                 (nombre, i, objetivo, len(objetivo), MAX))
            elif m.group(1) == "pgrep" and not objetivo.startswith("^") and re.search(r"&&\s*echo", linea[m.end():]):
                malos.append("%s:%d: (2) pgrep -f %s se encuentra a sí mismo" % (nombre, i, objetivo))
    return malos


def patron(makefile, binario):
    m = re.search(r"^en_marcha = pgrep -a -f '([^']+)'$", makefile, re.M)
    if not m:
        return None
    return m.group(1).replace("$(1)", binario).replace(r"\$$", "$")


def casos(makefile):
    malos = []
    for binario in ("firewall-acl-agent", "ml-detector", "sniffer(-libpcap)?", "etcd-server"):
        p = patron(makefile, binario)
        if p is None:
            return ["Makefile: (3) no encuentro en_marcha"]
        b = binario.replace("(-libpcap)?", "")
        for linea, esperado in (
                ("./%s -c /etc/ml-defender/x.json" % b, True),
                ("/opt/argus/bin/%s -c /etc/ml-defender/x.json" % b, True),
                ("./%s" % b, True),
                ("bash -c pgrep -a -f '%s' && echo RUNNING || echo STOPPED" % p, False),
                ("sudo env LD_LIBRARY_PATH=/usr/local/lib ./%s -c /etc/ml-defender/x.json" % b, False),
                ("tail -f /vagrant/logs/lab/%s.log" % b, False),
                ("./%s-otro -c x" % b, False)):
            if bool(re.search(p, linea)) != esperado:
                malos.append("Makefile: (3) en_marcha %s: «%s» debía dar %s" % (binario, linea, esperado))
    return malos


def main():
    total = 0
    todo = dict(ficheros())
    malos = [x for n, t in todo.items() for x in revisar(n, t)] + casos(todo["Makefile"])
    usos = len(re.findall(r"\$\(call en_marcha,", todo["Makefile"]))
    if usos < 6:
        malos.append("Makefile: en_marcha se usa %d veces; se esperaban al menos 6" % usos)
    for x in malos:
        print("❌ " + x)
    total += len(malos)
    if not malos:
        print("✅ el repo: %d ficheros, en_marcha en %d sitios" % (len(todo), usos))

    mk = todo["Makefile"]
    rotas = (
        ("pgrep_x_largo", mk.replace("$(call en_marcha,firewall-acl-agent) >/dev/null", "pgrep -x firewall-acl-agent >/dev/null", 1)),
        ("pkill_largo", mk + "\n\tsudo pkill -9 firewall-acl-agent\n"),
        ("pgrep_f_suelto", mk.replace("$(call en_marcha,ml-detector) && echo", "pgrep -a -f ml-detector && echo", 1)),
        ("sin_ancla", mk.replace("pgrep -a -f '^[^ ]*$(1)", "pgrep -a -f '$(1)", 1)),
        ("sin_final", mk.replace("$(1)( |\\$$)'", "$(1)'", 1)),
    )
    for nombre, t in rotas:
        if t == mk:
            print("❌ variante %s: no cambió nada" % nombre)
            total += 1
            continue
        m = revisar("Makefile", t) + casos(t)
        print("✅ variante %s: %s" % (nombre, m[0][:110]) if m else "❌ variante %s (la dio por buena)" % nombre)
        total += not m
    print("\n[PROCESO-NOMBRE] " + ("PASA" if total == 0 else "FALLA: %d" % total))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
