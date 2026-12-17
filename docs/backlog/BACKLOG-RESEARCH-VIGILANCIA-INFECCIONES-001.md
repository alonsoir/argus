# BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001 — Reconocer y cruzar infecciones entre instalaciones

**Estado:** APARCADO, prioridad MÍNIMA (Alonso, DAY358). No toca el núcleo ni EMECAS.
**Disparo:** núcleo de aRGus estable y, en todo caso, después de julio de 2027.

- Guardado: 16-dic-2026 (DAY358), de una conversación de Alonso con Claude.
- De esta línea depende BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001.

## 1. La idea (Alonso)

- Reconocer **cómo ocurre una infección**, como en la gripe: síntomas conocidos, síntomas desconocidos y evolución.
- Interesa la infección que tiene éxito, **parcial o total**.
- Ante síntomas desconocidos, lo primero es **verlo**: unir grafos ocurridos a lo largo del tiempo cuando llega un
  evento nuevo con una sintomatología parecida a otra anterior, y reconocer así una variante nueva. «Como ver por
  primera vez la gripe A».
- Es un trabajo **asíncrono, en segundo plano, en los servidores de la nube de aRGus**. No ocurre en los agentes.
- Los agentes dan los primeros datos de la infección; en la empresa se cruzan esos grafos para explicar lo ocurrido.
- Con el núcleo estable, aRGus sirve además como **herramienta científica de pura medición**.

## 2. Ciclo

1. El agente detecta un caso sospechoso y envía su grafo seudonimizado.
2. La nube lo compara con los casos anteriores. Tres salidas: **conocido**, **candidato a variante**, **no se parece a
   nada**. La tercera va a una persona: buscando parecidos no se encuentra una enfermedad nueva de verdad.
3. El laboratorio lo reproduce. Parecerse no demuestra que sea una variante; reproducirlo, sí.
4. Del caso confirmado salen las variantes (ADVERSARIAL-CORPUS), el modelo candidato y, si se aprueba, la vacuna.

Mientras tanto, el agente protege con lo que ya sabe y no depende de la nube.

## 3. Qué hay ya en el repo y qué falta

| Pieza | Hay | Falta |
|---|---|---|
| Memoria distribuida | ADR-043: instalación → servidor central, seudónimos, cola local | Deja `Campaign` fuera y la remite a investigación de la siguiente fase: es esta línea |
| Unidad | `Episode` (ADR-043) es la foto **mensual** de un nodo | El **caso**: una o varias máquinas a lo largo del tiempo. Con otro nombre, para no chocar con `Episode` |
| Plazo de envío | Paquete mensual por nodo (ADR-043, D4) | Un canal propio para casos: un mes es tarde |
| Red ↔ host | ADR-052 §3.2 define la arista host↔flujo | No está en `correlation-engine/schema/schema.cypher`, que solo une flujos por `community_id`; Wazuh tiene su esquema aparte |
| Pasos en el tiempo | ADR-043 ordena por periodo | Enlaces entre pasos distintos de una misma infección |
| Técnicas | `MitreTechnique` en `host-engine/schema/host_domain_v1.cypher` | El equivalente en el grafo de red |

El grafo de ADR-043 está escrito para Neo4j; el motor actual es Kuzu.

## 4. Problemas que hay que resolver

1. **Los seudónimos no casan entre instalaciones.** `K_pseudo` es distinta en cada una (ADR-043, D3) y el destino
   externo se guarda como `"external"`. Entre hospitales solo se puede comparar la **forma** del caso; el servidor de
   mando compartido, que sería la pista más directa, se pierde. Decidir si los indicadores externos del atacante viajan
   aparte. Es también una pregunta legal.
2. **La nube solo ve lo que el agente envía.** Hace falta un historial local para preguntar hacia atrás («¿habéis tenido
   esto antes?»). ABIERTO: cuánto guarda cada agente, en días, semanas o meses. Decide si se puede seguir una
   infección lenta.
3. **Coste.** No comparar grafos enteros todos contra todos: primero una huella de cada caso con búsqueda por índice, y
   la comparación completa solo con los pocos más parecidos.
4. **Los síntomas no son exclusivos.** Una copia de seguridad se parece a una exfiltración. Cuenta la combinación y el
   orden, y hace falta la línea base sana de cada máquina.
5. **El atacante se adapta**: oculta síntomas y espera entre pasos.
6. **Un host comprometido miente** (ADR-052 §3.4.1): su Wazuh no basta para confirmar hasta dónde llegó.
7. **Envenenamiento.** Un caso falso acabaría en la vacuna de todos. No se salta la reproducción en laboratorio.

## 5. aRGus como instrumento de medida

- Versión congelada por experimento: commit, configuración y modelo. Cambiar una cabeza es cambiar de instrumento.
- Error conocido: pérdidas, ritmo máximo y lo que no puede ver. «No se detectó» solo vale si el dato llegó.
- Observación y veredicto guardados por separado, para reanalizar casos antiguos con modelos nuevos.
- El instrumento no es su propio juez: otra fuente confirma que la infección ocurrió y hasta qué paso.

## 6. Primer experimento

Varias instalaciones simuladas, cada una con su tráfico benigno y su `K_pseudo`. La misma infección, con variaciones, en
algunas; en otras, infecciones distintas o ninguna.

| Pregunta | Resultado que refuta la idea |
|---|---|
| ¿Agrupa los casos de la misma infección? | No mejora a agrupar por técnica MITRE a secas |
| ¿Evita juntar casos sin relación? | Junta benigno o infecciones distintas por encima del límite fijado antes de medir |
| ¿Reconoce «no se parece a nada»? | Asigna la infección nueva a un grupo conocido |
| ¿En qué paso se reconoce? | Solo después del daño |

Métrica principal propuesta: **paso de la infección en el que se reconoce**, con un límite fijo de agrupaciones falsas.
Caso natural: ransomware con movimiento lateral. DDoS no sirve aquí: es un golpe, no una infección.

## 7. Literatura: primera pasada, solo extractos del buscador

| Trabajo | Qué hace |
|---|---|
| HOLMES, arXiv:1810.01594 | Une flujos de información sospechosos según la kill chain y resume la campaña en un grafo |
| Ostinato, arXiv:2312.09321 | Correlaciona hosts por similitud aproximada de grafos |
| Kill Chain State Machines, arXiv:2103.14628 | Ataques en varias etapas a partir de alertas y topología de red |
| Preuveneers y Joosen, KU Leuven | Cruce de grafos entre organizaciones con intersección privada |
| arXiv:2609.04815 | Recupera campañas entre clientes federados sin intercambiar indicadores |

Las piezas existen por separado. Candidato a aportación: casos de red y host, cruzados entre instalaciones seudonimizadas,
confirmados en laboratorio y con la salida «no se parece a nada». Leer los originales antes de citarlos o de afirmar que
es nuevo.
