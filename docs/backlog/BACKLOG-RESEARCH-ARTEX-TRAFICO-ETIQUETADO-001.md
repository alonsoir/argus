# BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001 — Ataques etiquetados en el lab con ARTEX

**Estado:** investigación, no deuda (Alonso, DAY363). No toca el núcleo ni el EMECAS.
**Disparo:** después del inventario por cabeza que precede a la v2 de ransomware (decisión de Alonso DAY337), como fuente de
datos; no antes.
**Relacionada:** BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 (variantes de ataques para que las cabezas generalicen).

- Guardado: 22-dic-2026 (DAY363).
- ARTEX: consola de pentesting autónomo que coordina agentes con un LLM y ejecuta cada herramienta como un binario aparte;
  guarda el tráfico y las órdenes de cada campaña. Pide PostgreSQL y una clave de API (Anthropic u OpenAI, o un proveedor
  configurable con `ARTEX_LLM_PROVIDER` y `ARTEX_LLM_BASE_URL`).

## 1. Lo que quiere Alonso
- Acelerar la evolución del pipeline con ataques variados en el lab, **etiquetados**: saber qué ataque produjo cada flujo.
- Que los ataques **entren de verdad** («no hay otra»): un intento que no llega a nada solo enseña cómo es un intento.
- Que no sea muy caro.

## 2. Para qué sirve
- Hoy la única verdad etiquetada es ajena: el binetflow del CTU (DAY250) y CICDDoS2019. Con etiquetas propias, aciertos,
  falsos positivos y no vistos de cada lente (aRGus, Suricata, Zeek) sobre tráfico propio y en la topología propia.
- Datos para la v2 de ransomware y para el corpus adversarial.

## 3. Condiciones
- **Terceros**: versión fijada con su hash o commit (su `docker compose` baja la última si no se fija `ARTEX_TAG`). La
  clave de API, nunca en el repo ni por `/vagrant`.
- **No determinista**: fuera del EMECAS, un target aparte no bloqueante, como `mitre-start` (DAY247).
- **Jaula**: VM propia del lab; ARTEX limitado por configuración al rango del lab; las víctimas, sin salida a Internet; la
  única salida de la red de ataque, la de la consola hacia la API del LLM.
- **Víctimas que se dejen**: VMs vulnerables a propósito (hoy no hay, ni Windows), cada una con su hash; medir cuántas caben
  en la RAM del Mac junto a las 8 VMs.
- **Dos modos**: firewall en `dry_run` para aprender (el ataque llega hasta el final y aRGus lo ve entero) y activo para
  medir la protección.

## 4. La etiqueta, sin mentir
- ARTEX registra órdenes, no flujos: casar la IP atacante y el intervalo de cada orden con los flujos del bronce.
- La máquina que ataca genera también tráfico que no es ataque (la API del LLM, apt, NTP): la consola en una máquina y los
  binarios que atacan en otra, cuyo único tráfico sea el ataque.
- Etiquetar si el ataque **se intentó** o **tuvo éxito** (DAY358: las variantes tienen que ser exitosas).

## 5. Primer paso
- Una campaña pequeña, contra una víctima y con un objetivo concreto, midiendo en la consola del proveedor los tokens
  gastados, con un tope de gasto en la cuenta. Con ese número se decide el alcance. Un modelo local queda como alternativa
  a medir (cuesta RAM y CPU en un Mac ya cargado).
