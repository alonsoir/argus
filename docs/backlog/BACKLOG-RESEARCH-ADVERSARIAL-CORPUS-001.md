# BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 — Evolución adversarial del corpus y generalización de los detectores

**Estado:** APARCADO, prioridad MÍNIMA (Alonso, DAY358). No toca el núcleo ni EMECAS.
**Disparo:** núcleo de aRGus terminado y, en todo caso, después de julio de 2027.
**Depende de:** BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001, que da los casos confirmados de los que parten las variantes.

- Guardado: 16-dic-2026 (DAY358).
- Origen: conversación privada de Alonso con ChatGPT («Gepeto»), desde «que es WormGPT» hasta el final.
- Esto es un resumen con autoría separada, no la transcripción literal. El literal lo conserva Alonso.

## 1. Lo que dice Alonso

- Muchos de los ataques que recibirá aRGus podrían venir de alguien que usa modelos tipo WormGPT.
- Quiere actualizar el script basado en técnicas MITRE para generar escenarios, una vez terminado el núcleo y más allá de julio de 2027.
- Objetivo: acelerar la evolución de aRGus introduciendo variabilidad en los ataques, para que esté más prevenido ante lo que haya fuera. Podría servir para generar modelos ML nuevos.
- Cree que aRGus tal como está, con Suricata, Zeek, Wazuh y las cabezas ML, debería bastar para capturar los tres niveles de conocimiento (datagrama, comportamiento, contexto).
- Visión: aprender de ataques reales y distribuir la «vacuna» a todas las instalaciones; la variabilidad acelera eso mientras crece la adopción.
- Los modelos que salgan son candidatos, no sustitutos automáticos.
- Hace suyas dos frases: «que aprenda invariantes del comportamiento malicioso que sobrevivan a las variaciones de su manifestación» y «evolución adversarial del corpus y generalización de los detectores».
- Cree que da para otra publicación en arXiv.
- Precisión posterior (DAY358): las variantes tienen que ser **exitosas**, con éxito parcial o total. Lo que hay que aprender es cómo ocurre la infección, con sus síntomas y su evolución.

## 2. Lo que propone ChatGPT

**Pregunta central.** ¿Cuánto baja la detección de aRGus al pasar de técnicas conocidas a variantes que conservan el objetivo de la técnica pero cambian su manifestación observable?

**WormGPT.** No meterlo en aRGus. Basta un modelo local convencional y un generador determinista.

**Cadena.** MITRE → LLM que diseña variantes → generador determinista → laboratorio aislado → sensores → EMECAS. El LLM propone escenarios y parámetros; no ejecuta nada ni decide qué es un ataque.

**Dimensiones que variar.** Tiempos, volumen, protocolo, destinos, orden de acciones, variantes de una misma técnica.

**Registro por muestra.** Modelo y versión, prompt y parámetros, semilla, versión de ATT&CK, PCAP, ground truth independiente del generador, resultado de cada sensor.

**Conjuntos.** Conocidos, variantes generadas e inéditos. Familias, generadores y escenarios enteros reservados para la evaluación.

**Bucle.** Los fallos (no detectado, detectado tarde, falso positivo) orientan qué variantes generar después.

**Experimento.** Modelo A (corpus original) contra modelo B (original + variantes validadas), evaluados sobre los mismos escenarios reservados.

**Métricas.** Recall por familia, TPR a FPR fijo, rendimiento fuera de distribución, PR-AUC, MCC, calibración (Brier/ECE), latencia p50/p95/p99, throughput, pérdida de paquetes, alertas por millón de flujos benignos, tiempo hasta detección. Métricas de flujo separadas de las de incidente. Degradación: G = R_conocidos − R_OOD, siempre junto a los dos recall.

**Promoción de un modelo.** Evaluación independiente, comparación con el anterior, regresión, latencia y memoria, falsos positivos y aprobación explícita.

**Preguntas de investigación.**

1. ¿Las variantes mejoran la detección de escenarios no vistos?
2. ¿Qué diversidad produce mejores modelos?
3. ¿Combinar sensores mejora la generalización?
4. ¿Se puede saber cuándo el modelo está fuera de su dominio de confianza?

**Título propuesto.** *Adversarial Corpus Evolution and Behavioral Invariance for Robust Network Intrusion Detection*

**Condición.** No publicar como resultado hasta tener experimentos, ablaciones y revisión de literatura.

## 3. Revisión de Claude: lo que falta en el diseño

1. **Variar también el tráfico benigno.** Con variantes solo en los ataques, el modelo puede aprender «laboratorio» en vez de «malicioso». Antecedentes en aRGus: umbral de reflexión fijado por las tasas del lab (DAY289) y NTP legítimo dentro del episodio DDoS (DAY323).
2. **Un modelo C.** Mismas dimensiones, pero con variantes sorteadas al azar, sin LLM, y con B y C del mismo número de muestras. Sin C no se sabe si el LLM aporta algo; sin igualar tamaños no se sabe si la mejora es solo tener más datos.
3. **Unidad de decisión.** La diversidad no crea señal que los rasgos no recogen. DAY270: el flood son flujos de un paquete y la firma está en el agregado por víctima. Fijar la unidad (flujo, víctima, origen, episodio) antes de generar el corpus.
4. **Un test externo y sellado.** Las variantes del lab comparten pila de red, topología y benigno. Hace falta tráfico de otro origen, usado una sola vez. Neris ya se ha mirado muchas veces: mejor otros escenarios.
5. **Una métrica principal escrita antes de medir.** Propuesta: recall por familia con un presupuesto fijo de falsas alertas por día. El resto, secundarias.
6. **«Invariante» hay que demostrarlo.** Un buen recall fuera de distribución no lo prueba. Comprobar qué rasgos sostienen la decisión y si son los mismos entre familias, sensores y redes.
7. **Envenenamiento.** Si la vacuna aprende de instalaciones reales, quien controle una puede dirigir lo que se aprende. ChatGPT no lo trata.

8. **Solo cuentan variantes que funcionan.** Las del LLM y las del azar pasan el mismo filtro: algo independiente, mirando la víctima, anota hasta qué paso llegó el ataque. No lo deciden ni aRGus ni el LLM.
9. **Los intentos fallidos se guardan aparte**, como «intento». Nunca se etiquetan como benignos.
10. **No entrenar solo con lo que aRGus no ve.** Mezclar con variantes que sí detecta, para que no olvide.

### Criterio de refutación (a completar antes de medir)

| Predicción | Resultado que la refuta |
|---|---|
| B supera a A en el test sellado | B ≤ A dentro del intervalo entre semillas |
| B supera a C (el LLM aporta) | B ≈ C: basta el muestreo aleatorio |
| El LLM rinde más que el azar en ataques de varios pasos | No saca más variantes que funcionan por hora de laboratorio |
| B no empeora los falsos positivos | B supera el presupuesto de falsas alertas |

## 4. Literatura: primera pasada, no exhaustiva

| Trabajo | Qué hace | Diferencia con esta idea |
|---|---|---|
| arXiv:2601.05022, *Knowledge-to-Data* | LLM que generan registros tabulares Wi-Fi (AWID3); entrena en sintético y evalúa en real | Sin tráfico ejecutado; no compara original contra original + variantes |
| arXiv:2503.03022, *NetGuard* | Active learning y aumento generativo ante drift; evalúa CIC-IDS 2017↔2018 | Genera filas de rasgos, no tráfico |
| s41598-025-08905-3 (Scientific Reports) | Aumento de tráfico IoT con LLM ajustados | Trabaja sobre rasgos estadísticos |
| arXiv:2402.10974, arXiv:2205.04112, arXiv:2203.04686 | Generalización entre datasets en NIDS | Marco y línea base para la evaluación |
| arXiv:1911.02142 | Ataques en el espacio del problema | Vocabulario: espacio de rasgos frente a espacio del problema |

Los dos primeros se han consultado mediante un resumen automático del texto; el resto, solo por el extracto del buscador. Leer los originales antes de citar.

**Hueco candidato:** variantes ejecutadas como tráfico real, con el mismo extractor en entrenamiento y en servicio, vistas por varios sensores y con control sin LLM. No haberlo encontrado en esta pasada no demuestra que no exista.

## 5. Primer paso cuando toque

1. **Ensayo del método con DDoS**, la única cabeza reentrenada hoy: A, B y C, pocas dimensiones (tasa, tamaño, duración, número de orígenes), benigno variado y un test sellado. Apuesta, sin medir: aquí el azar basta.
2. **El caso que importa: ransomware con movimiento lateral.** La variante es la infección entera, con sus pasos etiquetados, y parte de un caso confirmado. Aquí el LLM puede ganar, porque casi todo lo aleatorio se rompe a mitad de camino.
