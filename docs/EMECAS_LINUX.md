# El EMECAS en una máquina Linux propia

[EMECAS-LINUX-D366] DEBT-EMECAS-MAQUINA-PROPIA-001. La máquina todavía no existe: lo que aquí dice «medido» se midió el DAY366 en un
Linux sin VirtualBox; lo demás se mide con ella delante.

## La máquina
x86-64 (las VMs son amd64: ni ARM ni Apple Silicon), 8 núcleos o más, 64 GB de RAM (mínimo 32: las 8 VMs suman 20 GB), NVMe de
1 TB con buen TBW. Debian o similar, con: `git`, `make`, `perl`, `ruby`, `python3`, `openssl`, `ssh`, VirtualBox y Vagrant de sus
mantenedores, en las versiones del Mac (VirtualBox 7.2.10; `vagrant --version` allí).

## Lo que no viaja en el clon
| Qué | Hace falta | Cómo |
|---|---|---|
| PKI del lab, `~/argus-pki` (o `ARGUS_PKI_DIR`) | Sí | Una propia de esta máquina; las claves del Mac no se copian: `bash scripts/etcd_ha/d312_pki.sh init ~/argus-pki` y, desde la raíz del repo, `bash scripts/etcd_ha/d312_pki.sh nodos ~/argus-pki` |
| `dist/cache-debian/` (unos 620 MB) | No, pero evita volver a pedírselos a Debian | `rsync` desde el Mac; cada VM comprueba cada paquete con el SHA256 del índice firmado |
| `ml-detector/models/production/level1/level1_attack_detector.onnx` | Hoy no: `ml.level1.enabled` es `false` | `*.onnx` está en `.gitignore`: al encender esa cabeza hay que decidir de dónde sale |
| `logs/`, `datasets/` | No para el EMECAS | |
| El arreglo de puertos de Vagrant (hashicorp/vagrant#13845) | No: es un fallo de macOS | |

## Lanzarlo y vigilarlo por SSH
Sobre su propio clon y en un commit fijo, para que el Mac siga libre:
```
git fetch && git switch --detach COMMIT && git status --short
nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null 2>&1 &
sleep 5; bash scripts/emecas/emecas_watch.sh 60
```
Cerrar la sesión SSH no lo para. `emecas_run.sh` pide a systemd que la máquina no se duerma; por SSH puede no dejarle, y entonces lo
dice al principio del log.

## Qué cambia respecto a macOS
- `anfitrion-recursos` mide el swap y la memoria en `/proc/meminfo`. La presión de memoria es solo de macOS: «no aplica». Los umbrales
  son los del Mac; los de `lab_e2e` suelto pueden no valer con 32 GB, porque las VMs dejan libre menos del 60 %.
- Los tests del anfitrión que no usan VMs pasan en Linux (medido DAY366).
- Ningún fichero ni `#include` depende de que el disco no distinga mayúsculas (medido DAY366: 3259 `#include`).

## Por medir con la máquina
1. VirtualBox con KVM cargado: si las VMs no arrancan, `lsmod | grep kvm`.
2. La red solo-anfitrión `192.168.56.0/24` y los permisos de `/vagrant` (`make test-montaje-vagrant`, `make montaje-vagrant`).
3. Un EMECAS+++ completo, como referencia de tiempos, y con él los umbrales de `recursos_anfitrion.json`.
4. Lo que escribe en el disco: `smartctl -A` antes y después.
