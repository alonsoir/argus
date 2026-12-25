# DEBT-CONFIG-JINJA2-PIPELINE-001

## Estado
**CERRADA — DAY367.** Abierta en DAY161. El diseño de entonces (plantillas Jinja2 completas, con valores por perfil de
hardware) no se llegó a usar; el historial de git lo conserva.

## Cómo se resolvió
- Las plantillas de DAY161 se desfasaban de los JSON y los habrían sobrescrito; se borraron en DAY315.
- El patrón en vigor: **el JSON del repo es la ley** y Ansible sustituye solo los campos que dependen del despliegue, con
  valores del inventario y sin defecto. En DAY315, para el etcd-server; en DAY367, para sniffer, ml-detector, firewall e
  `isolate.json`.
- Dónde está: `ansible/playbooks/deploy_configs.yml` (qué se despliega) y `argus-aplicar-config` (lo valida con el
  `--check-config` del componente y lo aplica). Forma del inventario: `ansible/inventory/ejemplo-preprod/`.

## Lo que no cubre, y dónde sigue
- **Valores óptimos según el hardware de destino**, el motivo original de esta deuda: BACKLOG-DEPLOY-CALCULATOR-001 y el ADR
  que falta por escribir. Al final de la cola; se empezará con el hardware del laboratorio (decisión de Alonso DAY367).
- **Combinaciones entre campos** (primer caso: `bind` con `push_sockets` > 1): DEBT-DESPLIEGUE-COMBINACIONES-001,
  un proceso aparte que comprueba los JSON ya forjados y para el build de Jenkins si algo no vale.
- **`sniffer-libpcap.json`**: sigue enlazado al repo; va con DEBT-SNIFFER-LIBPCAP-CAMPOS-001.
- **La cabecera `_despliegue` del etcd-server**: DEBT-DESPLIEGUE-CABECERA-ETCD-001.
