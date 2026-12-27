# BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001 — Ataques etiquetados en el lab con ARTEX

**Estado:** investigación, no deuda (Alonso, DAY363). **ARTEX como herramienta: DESCARTADO (Alonso, DAY368)**; la idea
(tráfico de ataque etiquetado en el lab) sigue viva, cambia la herramienta. No toca el núcleo ni el EMECAS.
**Disparo:** después del inventario por cabeza que precede a la v2 de ransomware (decisión de Alonso DAY337), como fuente de
datos; no antes.
**Relacionada:** BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 (variantes de ataques para que las cabezas generalicen).

## 0. ARTEX, descartado (decisión de Alonso DAY368)
- **Qué pasó**: el autor original (handle `Autumn-27`) cerró el repo `github.com/Autumn-27/ARTEX` el 8-oct-2026 y lo pasó a
  código cerrado, un día después de que CrowdStrike informara (7-oct) de su uso en los ataques a la banca surcoreana (siete
  o más entidades, unos 68 000 afectados). El FBI publicó una alerta FLASH sobre ARTEX el 13-nov-2026. El repo original da
  404; lo que queda en GitHub son ramas de terceros, no del fabricante.
- **Por qué se descarta** (no la idea, la herramienta):
  1. **No cumple la regla de terceros**: no hay mantenedor oficial ni fuente que firme nada. Cada espejo es de un
     desconocido, sin hash ni firma del autor contra los que contrastar; una rama así puede venir con bicho.
  2. **Es la herramienta nombrada en una alerta del FBI** y usada en intrusiones reales. Tenerla en el repo o el lab, aun
     en jaula y con uso defensivo, hundiría la auditoría de seguridad de cualquier hospital. «Via Appia Quality» y eso no
     caben juntas.
  3. El agente LLM no determinista daba campañas **no reproducibles**: lo contrario de «medir, no votar».
- **Qué se conserva del diseño** (puntos 3 y 4): la jaula (VM atacante aparte de las víctimas, víctimas sin salida a
  Internet), los dos modos (firewall `dry_run` / activo) y el etiquetado casando IP e intervalo de cada orden con el bronce.
- **Sustituto a evaluar** (herramienta de autor reconocido y verificable, sin tokens de API):
  - **Caldera** (MITRE): orquestador de campañas de TTPs automatizadas y etiquetadas, de fuente oficial.
  - **Atomic Red Team** (ya fichado para ransomware, con su commit fijado).
  - Herramientas de la propia **Kali** lanzadas por un guion propio que ya sabe la IP atacante y el instante de cada orden.
  - Base atacante: **Kali oficial** (imagen Docker semanal o caja Vagrant `kalilinux/rolling`), con su SHA256 verificado
    contra el valor oficial de Kali. Kali ocuparía ~62 GB (apuntado en el BACKLOG): medir con el disco del Mac y las 8 VMs.
- **CAI (Alonso DAY368)**: segundo caso del mismo patrón (herramienta de pentesting con IA desviada a uso delictivo); el
  problema es general y se repetirá. Un orquestador con gobernanza seria (MITRE) reduce el riesgo, no lo elimina.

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
