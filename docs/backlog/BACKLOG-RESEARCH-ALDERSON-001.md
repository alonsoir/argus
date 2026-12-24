# BACKLOG-RESEARCH-ALDERSON-001 — Alderson y el ciclo de evolución de las cabezas con ataques etiquetados

**Estado:** investigación, no deuda (Alonso, DAY366). Prioridad baja. No toca el núcleo ni el EMECAS.
**Disparo:** con BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001, no antes.
**Relacionadas:** BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001 (de dónde salen los ataques etiquetados),
BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 (variantes para generalizar), BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001.

- Guardado: 24-dic-2026 (DAY366).
- Fuente: https://www.tryelliot.app/blog/introducing-alderson/ (Elliot / Divergent Laboratories, 23-dic-2026). Leído solo el
  artículo; **sin leer** su GitHub (`divergentlabsxyz/alderson`) ni sus pesos en Hugging Face (`divergentlabs/alderson`).

## 1. Qué es, según sus autores
- Modelo abierto, en vista previa de investigación, que detecta ataques en tiempo real junto a un proxy (Envoy). Lee HTTP y
  eventos de AWS CloudTrail; el artículo no menciona flujos de red ni pcap: **es otra capa que la de aRGus**.
- Corre en CPU, sin GPU. Guarda un resumen compacto de la actividad de cada cliente y lo usa con cada petición.
- Entrenado con miles de ataques recogidos en sus honeypots; probado con tráfico de ARTEX.
- Cifras suyas, no medidas por nosotros: SOCBench, 99,2 % de detección y 0 falsos positivos; HTTP reservado fuera del
  entrenamiento, 84 % de los clientes maliciosos y ningún cliente legítimo marcado.
- No constan en el artículo: cuántos casos se probaron, la arquitectura, la latencia ni la licencia concreta.

## 2. En qué coincide con lo que ya habíamos pensado
- ARTEX como fuente de ataques en un entorno controlado (DAY363) y señuelos como fuente de ataques reales.
- Memoria por actor: ellos por cliente; aRGus, por víctima (agregador DDoS del kernel).
- Modelo pequeño y local; primero observar, después decidir (nuestra sombra).

## 3. El ciclo (idea de Alonso, DAY366)
Etiquetar los ataques y hacer evolucionar los modelos: si ARTEX evoluciona y trae técnicas nuevas, el pipeline aprende a
reconocerlas. Propuesta de cómo hacerlo, sin decidir:
1. **Subir la versión de ARTEX a propósito** (versión fijada con su hash), nunca sola: así se sabe qué cambió.
2. **Medir antes de entrenar**: la cabeza actual contra la campaña nueva. Ese número, sobre ataques que no ha visto, es el
   que dice si generaliza; después de entrenar ya no se puede obtener.
3. **Entrenar** un candidato con lo nuevo más el corpus anterior.
4. **Comparar** candidato y actual en: técnicas nuevas apartadas, todas las antiguas (que no olvide) y tráfico benigno
   (falsos positivos).
5. **Buscar evasiones con los pesos propios**: variantes que se le escapan al candidato y que **siguen siendo ataques que
   funcionan**; se entrena con ellas y se vuelve al paso 4.
6. **Sombra** (`dry_run`) antes de sustituir a la actual.

Herramienta que hace falta desde el paso 2: una orden de línea de comandos que pase una campaña del bronce por una cabeza
dada, con **el mismo código de inferencia que producción** (si no, se mide otra cosa), y compare dos cabezas. Sin red.

## 4. Riesgos
- **Aprender ARTEX en vez del ataque**: sus herramientas, tiempos y cabeceras son un atajo, como el de CICDDoS2019 con una
  sola característica. Apartar **técnicas enteras**, no filas al azar, y probar también con ataques de otra fuente (CTU,
  `mitre-start`, señuelos). Alderson entrena con una fuente (honeypots) y prueba con otra (ARTEX): eso merece copiarse.
- **Una versión nueva de ARTEX no es por fuerza una técnica nueva**: se comprueba qué ataques trae.
- **El ciclo solo enseña lo que ARTEX sabe hacer**: no cubre lo que no intenta.
- **Los pesos públicos se pueden estudiar sin que nadie lo vea** (los de Alderson en Hugging Face y los de aRGus en este
  repo, con sus umbrales). No es motivo para cerrarlos: la defensa no puede depender de que nadie los vea. Lo que protege:
  varias lentes distintas, características caras de falsificar, umbrales propios de cada instalación y el paso 5.
- **Un 0 de falsos positivos sin el número de casos no dice nada**: nosotros damos siempre los dos.

## 5. Descartado por ahora: ofrecer los modelos por una API REST
- En el pipeline no aporta: el `ml-detector` ya recibe los eventos por ZeroMQ.
- Hacia fuera: quien llame tendría que calcular las características igual que el sniffer (si no, el veredicto no vale),
  sirve para probar evasiones y saca datos de la red del hospital.
- Otra cosa, y sí posible: una API local de solo lectura para la admin-gui, con el estado y los veredictos ya emitidos.

## 6. Primer paso, cuando toque
- Leer su repo: licencia, arquitectura, entrada y número de casos de sus pruebas. Solo leer; no instalar nada en el lab.
- Decidir si interesa como lente HTTP opcional (hospital con proxy delante) o solo como referencia de método.
