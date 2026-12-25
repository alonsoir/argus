#!/usr/bin/env python3
"""scripts/despliegue/test_json_desplegados.py — [JSON-DESPLEGADOS-D367] los JSON del defender son los que despliega Ansible.

EN el defender, como root (make test-json-desplegados). Solo lectura. De cada fichero de provisioning/aplicar-config/
defender.json:
  - es un fichero normal (no un enlace al repo), de root, con el modo de la configuración y en un directorio que solo
    escribe root;
  - su contenido es el del repo, campo a campo; en el firewall, con protegidos.hospital_id del despliegue. Nada más;
  - la cabecera _despliegue dice de qué fichero sale, y su sha256 es el del repo de ahora.
Las mismas comprobaciones se pasan contra ficheros estropeados a propósito: si alguna los diera por buenos, FALLA.
"""
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import tempfile

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ORIGEN = {"sniffer": "sniffer/config/sniffer.json", "ml-detector": "ml-detector/config/ml_detector_config.json",
          "isolate": "tools/argus-network-isolate/config/isolate.json",
          "firewall-acl-agent": "firewall-acl-agent/config/firewall.json"}
CABECERA = {"_doc", "entorno", "hospital", "maquina", "origen", "origen_sha256"}


def leer(ruta):
    def sin_repetidas(pares):
        d = dict(pares)
        if len(d) != len(pares):
            raise ValueError("clave repetida")
        return d
    with open(ruta, "rb") as f:
        datos = f.read()
    return datos, json.loads(datos.decode("utf-8"), object_pairs_hook=sin_repetidas)


def defectos(comp, destino, modo, raiz=RAIZ, dueno=0):
    """Lista de lo que no cuadra; vacía si el fichero desplegado es el que tiene que ser."""
    try:
        s = os.lstat(destino)
    except OSError as e:
        return [f"no está ({e.strerror})"]
    if stat.S_ISLNK(s.st_mode):
        return [f"es un enlace a {os.readlink(destino)}"]
    mal = []
    if not stat.S_ISREG(s.st_mode) or s.st_uid != dueno or stat.S_IMODE(s.st_mode) != modo:
        mal.append(f"dueño {s.st_uid} y modo {stat.S_IMODE(s.st_mode):04o}; se espera {dueno} y {modo:04o}")
    d = os.lstat(os.path.dirname(destino))
    if d.st_uid != dueno or d.st_mode & 0o022:
        mal.append("otro que no es root puede escribir en su directorio")
    try:
        _, puesto = leer(destino)
        datos, repo = leer(os.path.join(raiz, ORIGEN[comp]))
    except (OSError, ValueError) as e:
        return mal + [f"ilegible: {e}"]
    cab = puesto.pop("_despliegue", None) if isinstance(puesto, dict) else None
    if not isinstance(cab, dict) or set(cab) != CABECERA:
        return mal + ["sin su cabecera _despliegue"]
    if cab["origen"] != ORIGEN[comp]:
        mal.append(f"_despliegue.origen={cab['origen']}")
    if cab["origen_sha256"] != hashlib.sha256(datos).hexdigest():
        mal.append("_despliegue.origen_sha256 no es el del repo de ahora: falta desplegar")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", str(cab["hospital"])):
        mal.append(f"_despliegue.hospital={cab['hospital']}")
    if comp == "firewall-acl-agent":
        repo["protegidos"]["hospital_id"] = cab["hospital"]
    if json.dumps(puesto, sort_keys=True) != json.dumps(repo, sort_keys=True):  # texto: distingue 1, 1.0 y true
        dif = sorted(k for k in set(puesto) | set(repo) if json.dumps(puesto.get(k), sort_keys=True) != json.dumps(repo.get(k), sort_keys=True))
        mal.append("no es el del repo en: " + ", ".join(dif))
    return mal


def main():
    if os.geteuid() != 0:
        print("❌ hace falta root")
        return 1
    fallos = 0

    def ver(ok, texto):
        nonlocal fallos
        print(("PASA  " if ok else "FALLA ") + texto)
        fallos += not ok

    _, conf = leer(os.path.join(RAIZ, "provisioning/aplicar-config/defender.json"))
    comps = conf["componentes"]
    ver(set(comps) == set(ORIGEN), "defender.json lleva los cuatro componentes")
    for comp, p in comps.items():
        mal = defectos(comp, p["destino"], int(p["modo"], 8))
        ver(not mal, f"{p['destino']}" + (": " + "; ".join(mal) if mal else " es lo del repo, de root y con su cabecera"))

    # contra ficheros malos
    p = comps["firewall-acl-agent"]
    if not defectos("firewall-acl-agent", p["destino"], int(p["modo"], 8)):
        with tempfile.TemporaryDirectory() as t:
            f, modo = os.path.join(t, "firewall.json"), int(p["modo"], 8)

            def caso(nombre, romper):
                if os.path.lexists(f):
                    os.unlink(f)
                shutil.copy(p["destino"], f)
                os.chmod(f, modo)
                romper()
                ver(bool(defectos("firewall-acl-agent", f, modo)), "rechaza " + nombre)

            def cambiar(cambio):
                _, d = leer(f)
                cambio(d)
                with open(f, "w", encoding="utf-8") as fh:
                    json.dump(d, fh)

            def enlazar():
                os.unlink(f)
                os.symlink(os.path.join(RAIZ, ORIGEN["firewall-acl-agent"]), f)
            shutil.copy(p["destino"], f)
            os.chmod(f, modo)
            ver(not defectos("firewall-acl-agent", f, modo), "acepta una copia igual (los rechazos de abajo no son por la copia)")
            caso("un enlace al repo", enlazar)
            caso("un fichero que escribe el grupo", lambda: os.chmod(f, 0o460))
            caso("un campo cambiado", lambda: cambiar(lambda d: d["operation"].update(dry_run=not d["operation"]["dry_run"])))
            caso("un campo de más", lambda: cambiar(lambda d: d.update(otro=1)))
            caso("un JSON sin cabecera", lambda: cambiar(lambda d: d.pop("_despliegue")))
            caso("uno desplegado con otro fichero del repo", lambda: cambiar(lambda d: d["_despliegue"].update(origen_sha256="0" * 64)))
    print("[JSON-DESPLEGADOS] RESULTADO " + ("PASA" if not fallos else f"FALLA ({fallos})"))
    return 1 if fallos else 0


if __name__ == "__main__":
    sys.exit(main())
