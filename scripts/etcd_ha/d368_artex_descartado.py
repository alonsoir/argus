#!/usr/bin/env python3
"""d368_artex_descartado.py — rama docs/d368-artex [DOCS-D368]: ARTEX descartado como herramienta en
docs/backlog/BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001.md (decisión de Alonso DAY368; autor original cerró el repo,
alerta FLASH del FBI, ramas de terceros sin firma; sustituto a evaluar: Caldera/Atomic Red Team sobre Kali oficial).

Uso (Mac, raíz del repo, desde main):  python3 scripts/etcd_ha/d368_artex_descartado.py
Si un sha256 o un ancla no cuadran, no escribe nada.
"""
import hashlib, os, stat, sys

# (fichero, sha256 de partida, sha256 de llegada, [(viejo, nuevo)])
CAMBIOS = [('docs/backlog/BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001.md',
  '5e7b23b5ef0d104868c7cec0781142118eea9182c1d7081606e4880c0d94263f',
  '9ed14b3cb9d4de5712ece230922b9f66448520c48b12300daa2eaaf7fd1ec113',
  [('**Estado:** investigación, no deuda (Alonso, DAY363). No toca el núcleo ni el EMECAS.',
    '**Estado:** investigación, no deuda (Alonso, DAY363). **ARTEX como herramienta: DESCARTADO (Alonso, DAY368)**; la idea\n'
    '(tráfico de ataque etiquetado en el lab) sigue viva, cambia la herramienta. No toca el núcleo ni el EMECAS.'),
   ('**Relacionada:** BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 (variantes de ataques para que las cabezas generalicen).\n',
    '**Relacionada:** BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 (variantes de ataques para que las cabezas generalicen).\n'
    '\n'
    '## 0. ARTEX, descartado (decisión de Alonso DAY368)\n'
    '- **Qué pasó**: el autor original (handle `Autumn-27`) cerró el repo `github.com/Autumn-27/ARTEX` el 8-oct-2026 y lo pasó '
    'a\n'
    '  código cerrado, un día después de que CrowdStrike informara (7-oct) de su uso en los ataques a la banca surcoreana '
    '(siete\n'
    '  o más entidades, unos 68 000 afectados). El FBI publicó una alerta FLASH sobre ARTEX el 13-nov-2026. El repo original da\n'
    '  404; lo que queda en GitHub son ramas de terceros, no del fabricante.\n'
    '- **Por qué se descarta** (no la idea, la herramienta):\n'
    '  1. **No cumple la regla de terceros**: no hay mantenedor oficial ni fuente que firme nada. Cada espejo es de un\n'
    '     desconocido, sin hash ni firma del autor contra los que contrastar; una rama así puede venir con bicho.\n'
    '  2. **Es la herramienta nombrada en una alerta del FBI** y usada en intrusiones reales. Tenerla en el repo o el lab, aun\n'
    '     en jaula y con uso defensivo, hundiría la auditoría de seguridad de cualquier hospital. «Via Appia Quality» y eso no\n'
    '     caben juntas.\n'
    '  3. El agente LLM no determinista daba campañas **no reproducibles**: lo contrario de «medir, no votar».\n'
    '- **Qué se conserva del diseño** (puntos 3 y 4): la jaula (VM atacante aparte de las víctimas, víctimas sin salida a\n'
    '  Internet), los dos modos (firewall `dry_run` / activo) y el etiquetado casando IP e intervalo de cada orden con el '
    'bronce.\n'
    '- **Sustituto a evaluar** (herramienta de autor reconocido y verificable, sin tokens de API):\n'
    '  - **Caldera** (MITRE): orquestador de campañas de TTPs automatizadas y etiquetadas, de fuente oficial.\n'
    '  - **Atomic Red Team** (ya fichado para ransomware, con su commit fijado).\n'
    '  - Herramientas de la propia **Kali** lanzadas por un guion propio que ya sabe la IP atacante y el instante de cada '
    'orden.\n'
    '  - Base atacante: **Kali oficial** (imagen Docker semanal o caja Vagrant `kalilinux/rolling`), con su SHA256 verificado\n'
    '    contra el valor oficial de Kali. Kali ocuparía ~62 GB (apuntado en el BACKLOG): medir con el disco del Mac y las 8 '
    'VMs.\n'
    '- **CAI (Alonso DAY368)**: segundo caso del mismo patrón (herramienta de pentesting con IA desviada a uso delictivo); el\n'
    '  problema es general y se repetirá. Un orquestador con gobernanza seria (MITRE) reduce el riesgo, no lo elimina.\n')])]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def fin(msg):
    sys.exit("[D368] NO SE ESCRIBE NADA: " + msg)


def main():
    if not (os.path.exists(".git") and os.path.isfile("Makefile")):
        fin("esto no es la raíz del repo")
    listos = []
    for ruta, partida, llegada, pares in CAMBIOS:
        with open(ruta, "rb") as f:
            datos = f.read()
        if sha(datos) != partida:
            fin("%s: sha256 %s, esperaba %s%s" % (ruta, sha(datos), partida,
                " (ya está aplicado)" if sha(datos) == llegada else ""))
        texto = datos.decode("utf-8")
        for viejo, nuevo in pares:
            if texto.count(viejo) != 1:
                fin("%s: ancla %d veces: %r" % (ruta, texto.count(viejo), viejo[:70]))
            texto = texto.replace(viejo, nuevo)
        salida = texto.encode("utf-8")
        if sha(salida) != llegada:
            fin(ruta + ": el resultado no da el sha256 de llegada")
        listos.append((ruta, salida))
    for ruta, salida in listos:
        tmp = ruta + ".d368tmp"
        with open(tmp, "wb") as f:
            f.write(salida)
        os.chmod(tmp, stat.S_IMODE(os.stat(ruta).st_mode))
        os.replace(tmp, ruta)
        with open(ruta, "rb") as f:
            print("%s  %s" % (sha(f.read()), ruta))
    print("[D368] ARTEX descartado, documentado")


main()
