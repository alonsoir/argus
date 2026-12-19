# aRGus NDR — BACKLOG
*Última actualización: DAY 307 — 2026-10-25*

---

## 📐 Criterio de compleción

| Estado | Criterio |
|---|---|
| ✅ 100% | Implementado + probado en condiciones reales + resultado documentado |
| 🟡 80% | Implementado + compilando + smoke test pasado, sin validación E2E completa |
| 🟡 60% | Implementado parcialmente o con valores placeholder conocidos |
| ⏳ 0% | No iniciado |

---

## 📋 POLÍTICA DE DEUDA TÉCNICA

- **Bloqueante:** se cierra dentro de la feature en que se detectó. No hay merge a main sin test verde.
- **No bloqueante con feature natural:** se asigna a la feature destino. Documentada con ID de feature.
- **No bloqueante sin feature natural:** se acumula hasta abrir `feature/tech-debt-cleanup` (3+ DEBTs sin destino claro).
- **Toda deuda tiene test de cierre.** Implementado sin test = no cerrado.
- **REGLA CRÍTICA:** El Vagrantfile y el Makefile son la única fuente de verdad.
- **REGLA DE SCRIPTS:** Lógica compleja → `tools/script.sh`, nunca inline en Makefile.
- **REGLA SEED:** La seed ChaCha20 es material criptográfico secreto. NUNCA en CMake ni logs. Solo runtime: mlock() + explicit_bzero().
- **REGLA PERMANENTE (DAY 124 — Consejo 7/7):** Ningún fix de seguridad en código de producción se mergea sin test de demostración RED→GREEN. Sin excepciones.
- **REGLA PERMANENTE (DAY 125 — Consejo 8/8):** Todo fix de seguridad incluye: (1) unit test sintético, (2) property test de invariante, (3) test de integración en el componente real. Sin excepciones.
- **REGLA PERMANENTE (DAY 127 — Consejo 8/8):** La taxonomía safe_path tiene tres primitivas activas y una futura. Toda nueva superficie de ficheros debe clasificarse con PathPolicy antes de implementar.
- **REGLA PERMANENTE (DAY 128 — Consejo 8/8):** IPTablesWrapper y cualquier ejecución de comandos del sistema usa execve() directo sin shell. Nunca system() ni popen() con strings concatenados.
- **REGLA PERMANENTE (DAY 129 — Consejo 8/8 RULE-SCP-VM-001):** Toda transferencia de ficheros entre VM y macOS usa `scp -F vagrant-ssh-config` o `vagrant scp`. PROHIBIDO pipe zsh — trunca a 0 bytes silenciosamente.
- **PROTOCOLO CANÓNICO (DAY 130 — REGLA EMECAS):** Toda sesión de desarrollo comienza con `vagrant destroy -f && vagrant up && make bootstrap && make test-all`. Sin excepciones.
- **REGLA PERMANENTE (DAY 133 — Consejo 8/8):** `cap_sys_admin` está prohibida en imágenes de producción si el kernel es ≥5.8. Usar `cap_bpf` para operaciones eBPF. Documentar fallback con DEBT-KERNEL-COMPAT-001 si necesario.
- **REGLA PERMANENTE (DAY 134 — Consejo 8/8):** `make hardened-full` es el EMECAS sagrado de la hardened VM — siempre incluye `vagrant destroy -f`. Para iteración de desarrollo usar `make hardened-redeploy` (sin destroy). Los gates `check-prod-all` se ejecutan siempre en ambos modos.
- **REGLA PERMANENTE (DAY 134 — Consejo 8/8):** Las semillas criptográficas NO se transfieren en el procedimiento EMECAS. La hardened VM arranca sin seeds. Target `prod-deploy-seeds` explícito para el momento del deploy real. Los WARNs de `seed.bin no existe` en `check-prod-permissions` son estado correcto por diseño.
- **REGLA PERMANENTE (DAY 134 — Consejo 8/8):** Falco .deb y artefactos binarios de terceros van en `dist/vendor/` (gitignored). El hash SHA-256 se committea en `dist/vendor/CHECKSUMS`. `make vendor-download` descarga y verifica. Si hash no coincide → abort.
- **REGLA PERMANENTE (DAY 134 — Consejo 8/8):** DEBT-ADR040-002 (`confidence_score` en ml-detector) es prerequisito bloqueante de DEBT-ADR040-006 (IPW). No implementar IPW sin verificar primero que el campo existe y varía en runtime.
- **REGLA PERMANENTE (DAY 138 — Consejo 8/8):** Variant B (libpcap) es monohilo por diseño de pcap_dispatch. Los campos de multihilo no aparecen en sniffer-libpcap.json — se hardcodean en el binario con comentario explícito. No configurable, no negociable.
- **REGLA PERMANENTE (DAY 138 — Consejo 8/8):** ODR violations en C++20 son Undefined Behaviour bloqueante. Sub-tarea P0 de DEBT-COMPILER-WARNINGS-CLEANUP-001. Ningún tag posterior sin resolver ODR primero.
- **REGLA PERMANENTE (DAY 140 — Consejo 8/8):** `-Werror` activo en todos los CMakeLists. 0 warnings es un invariante permanente — ningún merge sin `make all 2>&1 | grep -c 'warning:'` = 0.
- **REGLA PERMANENTE (DAY 140 — Consejo 8/8):** Código de terceros con API deprecated → suprimir por fichero en CMake + entrada en `docs/THIRDPARTY-MIGRATIONS.md`. Nunca suprimir warnings en código propio.
- **REGLA PERMANENTE (DAY 140 — Consejo 7/8):** En C++20, usar `[[maybe_unused]]` para parámetros no usados en interfaces virtuales y código nuevo. `/*param*/` solo en stubs temporales con DEBT asociada. Migrar progresivamente (DEBT-MAYBE-UNUSED-MIGRATION-001).
- **REGLA PERMANENTE (DAY 140 — Consejo 8/8):** Gate ODR pre-merge obligatorio: `make PROFILE=production all` antes de cualquier merge a main. Jenkinsfile documenta el gate CI cuando el servidor FEDER esté disponible (DEBT-ODR-CI-GATE-001).
- **REGLA PERMANENTE (DAY 141 — Consejo 8/8):** Variant A y Variant B nunca corren simultáneamente en el mismo hardware. Exclusión mutua via script de arranque (bash/python en Makefile), pre-FEDER. La lógica de detección NO entra en los binarios — separación de responsabilidades.
- **REGLA PERMANENTE (DAY 141 — Consejo 8/8):** `buffer_size_mb` es variable por diseño en sniffer-libpcap.json — permite trazar la curva de optimización de buffer en hardware real. Implementación pcap_create()+pcap_set_buffer_size() pre-FEDER obligatoria antes del benchmark ARM64.
- **REGLA PERMANENTE (DAY 141 — Consejo 8/8):** Clasificadores de warnings de build: script grep/awk determinista. Un LLM no determinista no hace trabajo determinista.
- **REGLA PERMANENTE (DAY 142 — Consejo 8/8 + founder):** El criterio de disparo del IRP nunca se basa en una señal única. Para FEDER: `threat_score >= 0.95 AND event_type IN (ransomware, lateral_movement, c2_beacon)`. En entornos hospitalarios, un falso positivo sobre un equipo médico crítico (ventilador, bomba de infusión) conectado a la intranet/DMZ es inaceptable. La señal debe ser explicable, auditable y multi-componente.
- **REGLA PERMANENTE (DAY 142 — Consejo 8/8 + founder):** `auto_isolate: true` por defecto en `isolate.json`. El sistema protege sin que el administrador toque nada. Desactivar el aislamiento automático es un acto explícito y consciente. Instalar y funcionar.
- **REGLA PERMANENTE (DAY 142 — Consejo 8/8):** Todo trigger de aislamiento automático usa `fork()+execv()`. El proceso padre (firewall-acl-agent) nunca muere. El agente debe sobrevivir al aislamiento para continuar registrando evidencia forense. Un agente muerto durante un ataque activo es exactamente lo que el atacante busca.
- **REGLA PERMANENTE (DAY 142 — Consejo 8/8):** AppArmor `enforce` desde el primer deploy de cualquier nuevo componente. La fase `complain` no es una característica de seguridad — es deuda de validación. Si el perfil bloquea algo legítimo, se descubre en dev, no en producción.
- **REGLA PERMANENTE (DAY 144 — Consejo 8/8):** `isolate.json` es la ÚNICA fuente de verdad para `auto_isolate`. Campo obligatorio — sin fallback silencioso. Si falta el fichero o el campo, el arranque falla ruidosamente con mensaje claro. Sin excepciones.
- **REGLA PERMANENTE (DAY 144 — Consejo 8/8):** `assert()` debe estar activo en todos los tests independientemente del PROFILE. Usar `target_compile_options(test_target PRIVATE -UNDEBUG)` en CMakeLists de tests. `-DNDEBUG` de producción no debe silenciar la cobertura de tests.
- **REGLA PERMANENTE (DAY 144 — gate ODR confirmado):** `make PROFILE=production all` detecta ODR violations reales bajo `-flto`. Confirmado en DAY 144: 3 categorías de violations encontradas y corregidas. El gate es obligatorio pre-merge sin excepciones.
- **REGLA PERMANENTE (DAY 159 — Consejo 8/8):** El wire protocol entre componentes tiene test de contrato binario en `common/tests/`. Serialización LE/BE del header LZ4 se verifica byte-a-byte. Un bug de endianness no puede permanecer invisible más de un ciclo CI. Ver DEBT-WIRE-PROTOCOL-TEST-001.
- **REGLA PERMANENTE (DAY 159 — Consejo 8/8):** `make test-e2e` es gate de release (nightly), no gate de PR. Los subtests E2E son siempre secuenciales — estado compartido en el pipeline hace la paralelización interna peligrosa.
- **REGLA PERMANENTE (DAY 159 — Founder):** El primer plugin enterprise (`vault_provider.so`) se firma con keypair vendor offline (air-gapped), distinto del keypair del nodo. La pubkey vendor está hardcodeada en el plugin-loader — nunca en Vault.
- **REGLA PERMANENTE (DAY 162 — Consejo 8/8):** "Rotación simultánea" de material criptográfico en sistemas distribuidos es un anti-patrón. Implementar siempre "rotación coordinada con solapamiento" (grace_period ≥ 2× max_clock_skew + deploy_time). Nunca asumir que todos los nodos pueden cambiar de clave en el mismo instante.
- **REGLA PERMANENTE (DAY 162 — Consejo 8/8):** ADR-045 "Crypto Epoch Coordination" debe ser aprobado por el Consejo antes de cualquier PR que implemente coordinación de rotación (Fase 2+). Sin ADR aprobado, el PR no se revisa.
- **REGLA PERMANENTE (DAY 163 — Consejo 8/8):** `ARGUS_ENTERPRISE_PUBKEY_HEX` nunca hardcodeado en CMakeLists. Fuente única: `vault kv get -field=hex secret/argus/enterprise/vendor-pubkey`. Inyectar via `-DARGUS_ENTERPRISE_PUBKEY_HEX=<hex>`. Build enterprise sin el flag → `FATAL_ERROR` explícito.
- **REGLA PERMANENTE (DAY 163 — Consejo 8/8):** Modelo B para keypair enterprise: cada `vagrant destroy && vagrant up` genera nuevo keypair Ed25519, nuevo token. El vendor.key nunca persiste en disco ni en la VM — solo en Vault dev (inmem). En producción FEDER, el Vagrantfile vault-enterprise-bootstrap es la única fuente de bootstrap enterprise.
- **REGLA PERMANENTE (DAY 163 — Consejo 8/8):** `CryptoProviderHandle` es el único punto de acceso a `ICryptoProvider` en componentes que requieren hot-reload. `get()` nunca devuelve null. `reload()` swap atómico sin downtime. Sin excepciones.
- **REGLA PERMANENTE (DAY 163 — Consejo 8/8):** ADR-045 v2 aprobado. Grace period de rotación de época: global configurable, default 10s. No por componente. Wire header epoch: `[uint32_t size][uint16_t epoch_id][2B reserved][LZ4]` — definido ahora, implementado en FASE 3.
- **REGLA PERMANENTE (DAY 162 — Consejo 8/8):** `enterprise_vendor.key` nunca vive en la VM ni en el repositorio. Debe residir en Vault desde el momento en que exista automatización. En dev manual: solo en memoria o tmpfs 0600. Un vagrant destroy que destruye la clave privada vendor hace inoperativo el sistema enterprise.
- **REGLA PERMANENTE (DAY 156 — Consejo 8/8):** En ZMQ PUB/SUB, el publisher debe hacer `bind()` ANTES de que cualquier subscriber haga `connect()`. En tests: crear el publisher en `SetUp()` del fixture antes de `start_subscriber()`. El slow joiner de ZMQ pierde mensajes silenciosamente si el orden se invierte. Ver `docs/technical-notes/ZMQ-PUB-SUB-SLOW-JOINER.md`.
- **REGLA PERMANENTE (DAY 156 — Consejo 6/8):** El estado de `CryptoAutonomyStateMachine` se persiste en `/var/lib/argus/crypto-autonomy-state.json` con fsync atómico y firma Ed25519. tmpfs es insuficiente para hospitalario (desaparece en reboot no planificado durante AUTONOMOUS). Un reboot durante AUTONOMOUS es el escenario de ataque exacto que hay que cubrir.
- **REGLA PERMANENTE (DAY 156 — Consejo 8/8):** En producción FEDER (CPD UEx), el keypair Ed25519 se genera UNA SOLA VEZ durante el bootstrap físico del nodo. `make bootstrap` con `ARGUS_ENV=prod` falla explícitamente si no existe keypair preexistente — nunca genera silenciosamente. Ver DEBT-KEYPAIR-LIFECYCLE-PROD-001.

- **REGLA PERMANENTE (DAY 155 — Consejo 6/8):** `etcd-server` es el proceso propietario de `CryptoAutonomyStateMachine` y `AutonomyPublisher` en despliegues FEDER. Un solo publisher por nodo garantiza coherencia de estado. Migración a `argus-crypto-daemon` documentada como deuda post-FEDER.
- **REGLA PERMANENTE (DAY 155 — Consejo 8/8):** El canal de autonomía (`argus.crypto.autonomy`) usa `ipc://` por defecto en edge nodes co-locados. El endpoint es configurable desde `firewall.json["autonomy"]["zmq_endpoint"]`. No introducir `tcp://` sin revisión del modelo de seguridad.
- **REGLA PERMANENTE (DAY 155 — Consejo 8/8):** El reconciliador de `AutonomySubscriber` re-aplica el último estado conocido. NUNCA consulta Vault/etcd en el ciclo de reconciliación. El intervalo es configurable desde `firewall.json["autonomy"]["reconcile_interval_sec"]` (default 90s).
- **REGLA PERMANENTE (DAY 155 — Consejo 6/8):** Código enterprise (`VaultClient`, `VaultProvider`) vive en `enterprise/` en la raíz del proyecto, paralelo a `common/`. El flag CMake `ARGUS_VAULT_ENABLED` controla `add_subdirectory(enterprise)`. La migración física es post-FEDER.

- **REGLA PERMANENTE (DAY 166 — Consejo 8/8):** EMECAS++ tiene tres actos obligatorios: (I) arranque nominal con Vault, (II) rotación controlada con live epoch bajo tráfico, (III) Vault falla en un componente con zero downtime. Los tres actos deben ser verdes y reproducibles antes de cualquier merge enterprise a main.
- **REGLA PERMANENTE (DAY 166 — Founder):** VaultProvider caché RCU es la implementación del Acto III. El caché inline en `get_material()` garantiza que el componente siga operativo aunque Vault esté caído. El comportamiento correcto ya existía — el gate lo validó por primera vez.
- **REGLA PERMANENTE (DAY 165 — Consejo 8/8):** `epoch_id` en wire header selecciona clave ANTES de descifrar. Nunca intentar descifrado y luego verificar epoch — es un oracle de padding. La selección de clave es el primer paso al recibir un mensaje enterprise.
- **REGLA PERMANENTE (DAY 165 — Consejo 8/8):** El protocolo EMECAS++ tiene tres actos obligatorios: (I) arranque nominal con Vault, (II) rotación controlada con live epoch bajo tráfico, (III) Vault falla en un componente con zero downtime. Los tres actos deben ser verdes y reproducibles antes de cualquier merge enterprise a main.
- **REGLA PERMANENTE (DAY 165 — Founder):** VaultProvider retry/cache es prerequisito arquitectónico del Acto III. Inspeccionar estado antes de planificar DAY 166.
- **REGLA PERMANENTE (DAY 163 — Consejo 8/8):** Todo target de CMake dentro de un bloque condicional (`ARGUS_VAULT_ENABLED`, `ARGUS_ENTERPRISE`, etc.) debe ir envuelto en `if(NOT TARGET <nombre>)` como guard obligatorio. Los bloques condicionales NO deben crear targets nuevos — solo añadir comportamiento (compile definitions, link libraries) a targets ya definidos fuera del bloque. Si el guard dispara, es señal de bug arquitectónico, no de diseño válido. Ver DEBT-CMAKE-GRAPH-INVARIANTS-001.

## 🆕 Entradas DAY 209-211 — Diagnóstico del veredicto (monocapa) + RAG attack_family

> Origen: sesión de auditoría DAY 209→211 sobre el cableado del veredicto en
> `zmq_handler.cpp::process_event`. Sin código ni merge — diagnóstico completo por greps
> sucesivos + microbench de coste (Fase 1). "Medir, no votar": trazado hacia atrás desde el
> binario, greps de la función ENTERA antes de afirmar ausencia.

### DEBT-SENSOR-VMS-IN-ROOT-VAGRANTFILE-001 — Las tres VMs de sensor viven en el Vagrantfile raíz

**Estado:** 🟡 ABIERTA · **Detectada:** DAY 230 · **Prioridad:** futuro (NO cierre)

**[MEDIDO]** `suricata` (Vagrantfile:1139), `zeek` y `wazuh` están definidas enteras
en el Vagrantfile raíz, con su provisioning, en la red interna compartida
`ml_defender_gateway_lan` (192.168.100.x) junto a `defender`.

**Por qué NO se separan ahora.** El crosscheck de paridad de community_id
(tools/community_id_crosscheck.py, evidencia de paper confirmada DAY 230) exige que
los tres sensores vean el MISMO tráfico replayado, lo que hoy garantiza esa red
interna compartida. Sacar cada VM a su Vagrantfile rompe la red compartida salvo
montar conectividad entre entornos Vagrant (no trivial). A días del cierre, el
riesgo sobre la evidencia supera el beneficio.

**Arreglo (futuro).** Separar por responsabilidad única cuando alguien retome el
mantenimiento, resolviendo primero la topología de red del crosscheck.

### DEBT-SURICATA-VM-DUPLICADA-001 — Dos VMs `suricata` con provisioning independiente

**Estado:** 🟡 ABIERTA · **Detectada:** DAY 230 · **Familia:** dos caminos que discrepan

**[MEDIDO]** Dos definiciones de VM `suricata`:
- Vagrantfile:1139 (raíz, autostart:false) — pipeline: toolchain ADAPTER_TOOLCHAIN,
  suricata-adapter, eve.json del Neris.
- experiments/suricata-comparative/Vagrantfile:13 (primary) — banco de comparativa,
  topología propia, apuntada por `make up-suricata`.

**Riesgo.** Provisionings independientes. Si la de experiments/ compila algo del
adapter o del community_id, tiene su propio toolchain (o le falta), ajeno al bloque
ADAPTER_TOOLCHAIN del raíz. Un cambio en uno no se propaga al otro.

**Pendiente medir.** Si experiments/suricata-comparative/ necesita el mismo toolchain
y lo tiene: `grep -n -iE 'cmake|toolchain|nlohmann' experiments/suricata-comparative/Vagrantfile`.

### DEBT-VERDICT-MONOCAPA-001 — El veredicto es monocapa, no tricapa (dos defectos apilados)
**Severidad:** 🔴 P1 — pre-FEDER (afecta arquitectura del veredicto Y narrativa del paper)
**Estado:** ABIERTO — DAY 209 · diagnóstico COMPLETO DAY 211 · rama `fix/verdict-multihead-honest` planificada
**Componente:** `ml-detector/src/zmq_handler.cpp::process_event`
El veredicto ejecuta una arquitectura **monocapa** que contradice el diagrama tricapa del paper
(arXiv:2604.04952). La vieja sobrescritura (bug DAY 11-12) ya NO existe: `fast_score` se lee (352)
y se preserva; `ml_score = confianza L1` (408); `final_score = max(fast, ml)` (410);
`set_overall_threat_score` (411). El propio código lo documenta como *"Dual-Score Architecture"* —
2 scores, no 3. Las 4 cabezas especializadas (DDoS 558, ransomware 626, traffic 697, interno 756)
predicen y rellenan `ml_analysis` pero NINGUNA vuelve a tocar `overall_threat_score`.
**Dos defectos apilados (medidos DAY 211):**
- **Defecto A (secuencia):** el veredicto se sella en 411, ANTES de que corran las 4 cabezas
  (558-802). Las especializadas son observadores que escriben un informe que el veredicto ya no lee.
- **Defecto B (GATE — CAUSA RAÍZ):** línea 552 `if (label_l1 == 1 && confidence_l1 >= level1_attack)`.
  Las 4 especializadas SOLO corren si L1 dijo ATTACK. **L1 es portero, no compañero de ensemble.**
  Un flujo que el interno vería como exfiltración/lateral pero que L1 (genérico, CICIDS2017) marca
  BENIGN, sale BENIGN y el interno NUNCA se ejecuta. Además cascada 749: el interno solo corre si
  traffic dice "interno" — doble anidamiento (gate L1 → cascada traffic → interno).
- **Consecuencia:** mover el veredicto (arregla A) NO arregla B. B condiciona A → decidir B primero.
**Auditoría de extractores (completa DAY 209-211):** interno 8/10 (`[5]` lateral y `[7]` exfil REALES;
`[1]`,`[2]` constantes — mejor candidato, verificado con los ojos), ddos 6/10, traffic 4/10
(`[6]`,`[7]`,`[8]` constantes — auditado DAY 211, era "?"), ransomware 1/10 (roto por diseño).
Traffic (4/10) gatea al interno (8/10): el portero del portero también está tuerto.
**Coste de des-gatear el interno (Fase 1, medido DAY 211):** `extract_level3_internal_features`
p50 ~85-117 ns, p99 ~420-440 ns, p999 ~514-523 ns sobre hardware x86 de producción (VM defender,
`-O3 -march=native -flto`, 3 perfiles sintéticos del injector). Contra el presupuesto de 10 ms
recepción→firewall es <0.005% — **el coste NO es razón para gatear el interno**. `predict` es pura
(<100μs, DI por shared_ptr); `nf` preexiste en el evento (566/634/705) → des-gatear es "subir la
llamada", no "desenredar estado".
**Decisión de alcance (DAY 211):** rama `fix/verdict-multihead-honest` reconecta el CABLEADO
pre-FEDER con honestidad de pesos (Opción 1): mover veredicto tras 802; sacar interno+traffic del
gate de L1; sustituir `max` por **noisy-OR** `P = 1 − ∏(1 − pᵢ)`, `pᵢ = fiabilidad_i · score_crudo_i`.
Ransomware/ddos entran con peso ≈0 (fiabilidad medida) — honesto, no envenenan. Su reentrenamiento
(features rotas → ground truth de red) se difiere a post-FEDER: reconectarlos = cambiar 1 peso de
config de ≈0 a su valor medido, una línea por cabeza (NO reabre arquitectura, NO es un segundo DEBT).
**Corrección del paper (Camino A):** narrativa tricapa→monocapa + limitación como HUECO DE COBERTURA
("aún no tenemos estas 2 cabezas funcionales"), NUNCA como divergencia predicha con Suricata/Zeek.
**Test de cierre:** las 4 cabezas reconectadas al veredicto vía noisy-OR; tests unitarios del
combinador (a: una cabeza dispara; b: dos corroboran; c: cabeza fiabilidad-0 NO envenena); interno
desacoplado del gate L1 corre en todos los flujos; paper corregido a monocapa + hueco de cobertura.
**Estimación:** rama multi-fase (pulso interno → reconexión cableado → integración/stress → pcap e2e
→ números al paper). Reentreno ransomware/ddos NO incluido (post-FEDER).

### DEBT-RAG-ATTACKFAMILY-HARDCODED-001 — attack_family del RAG log hardcodeado a "RANSOMWARE"
**Severidad:** 🟢 P2 — crítico si el RAG entra en el circuito de reentrenamiento
**Estado:** ABIERTO — DAY 211
**Componente:** `ml-detector/src/zmq_handler.cpp:505`
Línea 505: `ml_context.attack_family = "RANSOMWARE"; // TODO: Get from detector`. Todo lo que entra
al RAG log sale etiquetado "RANSOMWARE" sea lo que sea. Inocuo hoy (el RAG no cierra circuito de
reentrenamiento), veneno si algún día lo hace: envenenaría el ground truth con una etiqueta constante.
NO confundir con `threat_category` (campo distinto que sí viaja con valor real al bronce/firewall —
ver flanco abierto: ¿algún consumidor río abajo actúa sobre `threat_category`?).
**Test de cierre:** `attack_family` se puebla desde la cabeza que decidió (o desde el detector real),
no un literal; test que verifica que un flujo no-ransomware NO sale etiquetado "RANSOMWARE" en el RAG log.
**Estimación:** 0.5 sesión.

## 🏗️ Tres variantes del pipeline

| Variante | Estado | Descripción |
|----------|--------|-------------|
| **aRGus-dev** | ✅ Activa | x86-debug, imagen Vagrant completa. Para desarrollo diario. |
| **aRGus-production** | 🟡 En construcción | x86-apparmor + arm64-apparmor. Debian optimizado. Para hospitales, escuelas, municipios. |
| **aRGus-seL4** | ⏳ No iniciada | Apéndice científico. Kernel seL4, libpcap. Branch independiente. |

---
## VISION-FLEET-ARCHITECTURE-001 — Arquitectura de flota multi-instalación
**Estado:** POST-FEDER · BLOQUEADA
**Bloqueada por:** fase de anonimización (aún no existe; primera tarea post-FEDER)
**Origen:** conversación estratégica DAY 208 (disparada por mockup Three.js)

Mismo binario, dos perfiles de configuración — mismo patrón que
`ml_detector_config.json` ya usa con `lab/cloud/bare_metal`:
- **Perfil "central":** recibe grafos de N instalaciones; capacidad de
  promocionar datasets/plugins a la flota.
- **Perfil "campo":** un nodo, su propia instalación.

Sin la fase de anonimización no se puede mover grafo entre instalaciones,
así que esto NO arranca hasta post-FEDER. Registrar ahora para no perder la
visión, no para actuar.

## BACKLOG-GEOIP-SERVICE-001 — Servicio GeoIP propio
**Estado:** DISEÑO PRELIMINAR · sin decidir
**Origen:** conversación estratégica DAY 208

Componente C++ asíncrono y ligero:
- Formato **MMDB** (memory-mapped; actualización asíncrona por diseño del
  propio formato — no se inventa nada).
- **Detección de proxy/Tor:** base de datos distinta. Coste de licencia
  a decidir según qué signifique "enterprise" aquí: alta disponibilidad,
  cobertura/precisión comercial, o ambas.

**Pregunta abierta (sin decidir):** ¿se geolocaliza en el **borde**
(antes de anonimizar, la IP nunca sale cruda) o en el **servidor central**?
_Recomendación no vinculante: en el borde_ — encaja con el flujo de
anonimización de VISION-FLEET-ARCHITECTURE-001.

## RESEARCH-MITRE-ATTACK-RANSOMWARE-001 — Emulación adversaria vía Atomic Red Team
**Estado:** CANDIDATA A TRABAJO REAL PRE-POST-FEDER (si se prioriza)
**Ataca:** DEBT-RANSOMWARE-ML-HEAD-INERT-001,
DEBT-CIRCUIT-SCORE-NONTRIVIAL-REVAL-001
**Origen:** conversación estratégica DAY 208 — la más accionable de las tres

En vez de necesitar malware real o laboratorio de contención (que no hay ni
habrá pronto), **emular técnicas documentadas** de un ransomware real y
nombrado (p. ej. perfil de técnicas de LockBit, ya cartografiado por
terceros) con **Atomic Red Team** (Red Canary, activo, +1700 tests) sobre
una VM ya existente del Vagrantfile.

- Metodología estándar de industria, **publicable**, sin ambigüedad
  legal/ética.
- Genera la señal de tráfico de red que hoy le falta al detector de
  ransomware (cabeza ML inerte).
- Aunque el resultado sea una mejora porcentual pequeña y honesta, es el
  tipo de evidencia que podría inclinar a Andrés (UEx/INCIBE) a apoyar
  abiertamente la solicitud de fondos.

**Nota DAY335:** Atomic Red Team ya no se instala en el lab: se clonaba sin commit fijado en el client y nada lo usaba
(decisión de Alonso). Cuando empiece esta investigación, entra con su commit fijado, con
`scripts/terceros/lib_git_fijado.sh`, como cpp-httplib y etcd-cpp-apiv3. Ver DAY335.

## DEBT-KUZU-CONTINUITY-001 — [ACTUALIZACIÓN DAY 208]
**Sin cambio de decisión:** NO depreciar Kuzu hoy.

Info nueva (forks activos post-archivado, hallados en sesión DAY 208 —
re-verificar viabilidad antes de actuar sobre esta deuda):
- **Vela-Engineering/kuzu** — preserva 100% del API/Cypher original +
  añade multi-writer.
- **LadybugDB** — reposicionado como "graph lakehouse".
- **Kineviz/bighorn**.
- **predictable-labs/ryugraph**.

Efecto: reduce el riesgo percibido de "abandono total sin alternativa".
NO cambia la decisión; solo baja el riesgo.

**Descartado explícitamente:** motor de grafos propio sobre Boost Graph
Library. BGL es librería de algoritmos en memoria, NO una base de datos;
construirlo sería una BD entera desde cero, y como no se puede perder Cypher
(y ningún fork lo pierde), no hay razón para intentarlo.

### DEBT-RANSOMWARE-ML-HEAD-INERT-001 — Cabeza ML del detector de ransomware no funcional en red
**Severidad:** 🔴 P1 — pre-producción (NO pre-paper)
**Estado:** ABIERTO — DAY 195 · pendiente de re-test instrumentado
**Componente:** `ml-detector` (RandomForest embebido ransomware) + `forest_trees_inline.hpp`
La cabeza ML del detector de ransomware es, sobre tráfico de red, no funcional por
DEBT-RANSOMWARE-FEATURE-SEMANTICS-001: feature[1] "entropy" en producción = varianza
de longitud de paquete / 1e5, mientras el entrenamiento usó entropía Shannon de fichero
(espacio host, `files/processes_guaranteed.csv`). El importance 0.36 cae sobre el slot
equivocado. El sistema detecta vía el path `fast` heurístico; en relays observados la
nota `final` venía de `fast` por divergencia (`source=DETECTOR_SOURCE_DIVERGENCE`), con
`ml` deprimido (~0.14). **Respaldo actual: memoria del operador, no captura** — elevar a
dato con re-test instrumentado (LAB-RANSOMWARE-FIRETEST-SPEC).
**Bloquea:** fiarse de cualquier plugin ensemble del ml-detector — la base es endeble,
una mejora medida sobre ella no es fiable.
**Decisión Alonso DAY 195:** terminar el circuito completo asumiendo la inferencia ML
rota/incompleta; reentrenar los fundacionales DESPUÉS, contra ground truth de circuito
(ransomware real EN RED, no más sintético host), no contra eval host.
**Test de cierre:** detonación controlada (LAB-RANSOMWARE-FIRETEST-SPEC) → logs DUAL-SCORE
del canal ransomware → %`source=DIVERGENCE` y distribución de `ml` medidos. Confirma o
refuta la hipótesis de cabeza inerte con dato capturado.
**Estimación:** 0.5 sesión (diagnóstico, post-circuito) + reentreno aparte.

### DEBT-RANSOMWARE-MODEL-DESYNC-001 — Header compilado ≠ JSON del repo (DIRIMIDA DAY 195)
**Severidad:** 🟡 P1 — pre-FEDER
**Estado:** 🟢 DIRIMIDA por medición — DAY 195 · pendiente regenerar header
**Componente:** `ml-detector/src/forest_trees_inline.hpp` + `complete_forest_100_trees.json`
`forest_trees_inline.hpp` (header compilado) proviene del JSON sin normalizar de `830b0ec0`
(raíz tree_0 = 0.9150086343, byte a byte). El JSON del repo fue reescrito en `5bbddd11`
(normalización MinMaxScaler [0,1], raíz = 0.3815) sin regenerar el header.
**DIRIMIDO DAY 195:** `5bbddd11` reentrenó (`model.fit(X)`→`model.fit(X_normalized)`), pero
el reentreno fue estructuralmente equivalente a un reescalado — `MinMaxScaler` es afín
monótona por feature, conserva todos los órdenes de partición; con `random_state=42` intacto
reproduce el bosque exacto. Verificado: `feature[]` y `children_left[]` idénticos en los 100
árboles entre `830b0ec0` y `5bbddd11`; solo cambian los valores de threshold. **Un único
modelo, no dos.** Canónico = JSON normalizado de `5bbddd11`. `feature_importances` SON válidos
para el modelo desplegado (invariantes bajo reescalado monótono); el veto de citar `model_info`
en el paper se estrecha a *rendimiento* (por SEMANTICS-001), no a importancias.
**Acción pendiente:** regenerar el header desde el JSON de `5bbddd11` con pipeline determinista
y versionado; recuperar/reescribir y versionar `generate_cpp_forest.py` (vive solo dentro de
`830b0ec0`) como parte del cierre. **Pre-requisito de seguridad (2º acto):** medir en qué escala
llegan las features al nodo de ransomware en producción ANTES de regenerar — si el path no
normaliza, regenerar a normalizado sin tocarlo rompería un binario hoy internamente consistente.
**Test de cierre:** header regenerado byte-trazable desde JSON canónico + `generate_cpp_forest.py`
versionado + escala de features de producción verificada coherente con el header regenerado.
**Estimación:** 1 sesión (post-verificación de escala).

## 🆕 Entradas DAY 191 — H-2 NÚCLEO 2 CERRADA · H-2 COMPLETA (CWE-93 ipset comment injection)

> Origen: rama `feature/day191-h2-nucleo2-comment`. Cierra el último foco de H-2 (auditoría de
> seguridad del firewall abierta DAY 188). Con NÚCLEO 1 (`set_name`, DAY 189) + NÚCLEO 3 (retirada
> de shell, DAY 189) + NÚCLEO 2 (`comment`, hoy), **H-2 queda CERRADA al 100%**.

### ✅ HITO DAY 191 — H-2 NÚCLEO 2: comment de IPSetWrapper::add_batch CERRADO Y PROBADO

- **Vulnerabilidad (medida, no supuesta):** el campo `comment` de `IPSetWrapper::add_batch` se
  escribe en un stream `ipset restore` (mini-lenguaje por líneas). El código previo ESCAPABA `"`
  pero NO rechazaba `\n`. Inyección DEMOSTRADA sobre Debian 12 Bookworm, **ipset v7.17**: el payload
  `x"\nadd <set> 66.66.66.66 comment "y` (la `"` cierra el token, el `\n` abre línea nueva) inyectó
  la entrada `66.66.66.66` en el set. La línea inyectada puede ser `flush`/`destroy` → vaciar la
  blocklist entera del NDR con un comentario. **CWE-93** (no CWE-78: el shell ya se retiró en
  NÚCLEO 3 — no hay inyección de comando de SO, solo del mini-lenguaje de restore).
- **Lección transversal (justifica el diseño):** la indulgencia del parser de `ipset` DIFIERE entre
  versiones — v7.17 abortó la comilla suelta; v7.19 la aceptó. La defensa vive en la frontera C++,
  NUNCA delegada en `ipset`. Mismo principio que `is_valid_set_name` / `is_valid_ip_cidr`.
- **Mitigación (allowlist fail-fast):** nuevo `include/firewall/comment_validator.hpp` —
  `is_valid_comment()` rechaza control chars (`\n` `\r` `\t` `\0` …), `"` y `\`, longitud <= 255
  (IPSET_MAX_COMMENT_SIZE). Cableado en `add_batch` con el patrón `failed_*` existente →
  `IPSetErrorCode::INVALID_COMMENT`. El bloque de escape de comillas BORRADO: no funcionaba — `"` es
  delimitador del tokenizer de restore, no carácter embebible; escapar dejaba basura.
- **Tests (verdes):** 6 GTest puros `CommentValidator.*` (version-independientes, sin root) + canario
  e2e `IPSetWrapperTest.CommentInjectionRejected` (kernel real, sudo): verifica rechazo
  `INVALID_COMMENT`, IP inyectada AUSENTE, y atomicidad (`get_entry_count == 0` — el batch se rechaza
  entero, ni la entrada legítima se aplica). `make firewall && make test-firewall` → **79/79 sin
  root** (73 → 79). En el guest con `sudo`, tanda filtrada `CommentValidator.*` + canario → **7/7**.
- **Conteo separado (no leer Skipped como hueco de cobertura):** 79 en `make test-firewall` (sin
  root — el canario hace `GTEST_SKIP` limpio); 80 con el canario bajo `sudo`. El canario solo se
  ejerce con privilegios; CI sin root lo salta por diseño.

### Pregunta abierta (severidad del finding)
- El fix es idéntico en cualquier caso, pero la SEVERIDAD redactable depende del origen del `comment`
  en producción: si lleva algo derivado del tráfico observado (dominio, firma, hostname detectado) →
  vector remoto; si es texto fijo generado por el agente → defensa en profundidad. Pendiente confirmar.

### Flujo del día DAY 191 (lecciones, no repetir)
- Script de endurecimiento de un solo uso (`tools/harden_comment_h2_day191.py`) → `.gitignore` del
  REPO (no del componente; `tools/` cuelga de la raíz del repo, un nivel por encima del componente).
- El cableado CMake de tests se ancla sobre el fichero de referencia en TODO el `CMakeLists`: el
  `set(TEST_SOURCES ...)` con comentario de fin de línea despistó al detector que solo miraba el
  bloque `add_executable`. Anclar sobre la referencia en el fichero completo, no en un sub-bloque.

---

## 🆕 Entradas DAY 188-190 — Auditoría de deuda de seguridad (H-1/H-2/CWE-78)

> Origen: rama `feature/day188-security-debt-audit`. DAY 188 abrió el frente de deuda de
> seguridad del firewall. Cierres: H-1 (Cypher injection) ya mitigada por prepared statements
> (ADR-057) en el path EJECUTADO de Kuzu; H-2 NÚCLEO 1+3 (DAY 189, commit `0db706c8`) —
> `set_name` validado + shell eliminado de `ipset_wrapper`, `safe_exec`, 0 focos de shell;
> punto-1 CWE-78 (DAY 190, commit `68ab3eb9`) — inyección de comando vía
> `autonomy.whitelist_cidrs` MITIGADA en frontera. EMECAS++ 3 actos verde. PR #103 → main `395ee014`.

### ✅ HITO DAY 190 — CWE-78 autonomy.whitelist_cidrs CERRADO Y PROBADO (punto 1)

- **Vulnerabilidad:** `autonomy_reactor.cpp` interpola `cidr` (de
  `firewall.json["autonomy"]["whitelist_cidrs"]`, parseado por `parse_autonomy` SIN validar
  contenido) dentro de `std::system(cmd)` ejecutado como root. CIDR tipo
  `"1.2.3.0/24; iptables -F"` → shell injection.
- **Mitigación en frontera (fail-fast):** `parse_autonomy` (config_loader.cpp) valida cada CIDR
  ANTES de aceptarlo; CIDR inválido → `throw std::runtime_error`. Cierra el agujero vivo al 100%
  porque `cidr` es el único campo alcanzable por atacante en la línea de `system()` (censo de
  procedencia: `ch`/COMMENT_* son `static constexpr`).
- **`is_valid_ip_cidr` extraído** a header compartido `firewall/ip_cidr_validator.hpp` (lógica
  byte-idéntica al viejo `IPSetWrapper::is_valid_ip` — behavior-preserving; `is_valid_ip` ahora
  delega en una línea). `parse_autonomy` movido a `public` (patrón `parse_irp`, testabilidad directa).
- **Tests (verdes):** 4 GTest de inyección (`;`, `\n`, `$()` → throw; CIDRs legítimos → no throw)
  + 1 standalone `test_ip_cidr_validator` (29 asserts). `make firewall && make test-firewall` →
  **73/73**, nuevos #49-#52 (ParseAutonomyCidrInjection) y #72 (test_ip_cidr_validator) ejecutados,
  cero regresión (test_autonomy_subscriber #71 y test_autonomy_e2e #73 siguen verdes).
- **system() interino:** el `std::system` de `autonomy_reactor` sigue estructuralmente presente,
  silenciado con `// nosemgrep: argus-shell-from-constructed-string` PEGADO al `return` (no huérfano
  — semgrep solo honra misma línea o inmediatamente anterior). Verificado: semgrep acotado al fichero
  = limpio. → DEBT-AUTONOMY-REACTOR-SAFEEXEC-002 (refactor a safe_exec, post-FEDER).
- **H-2 CERRADA (DAY 191):** NÚCLEO 2 cerrado — campo `comment` de `IPSetWrapper::add_batch`.
  Inyección CWE-93 (newline/quote) demostrada sobre Bookworm ipset v7.17 y bloqueada en
  la frontera C++ (`is_valid_comment`, allowlist fail-fast). H-2 completa (NÚCLEOS 1+2+3).
  Ver Entradas DAY 191.

### Flujo del día (lecciones, no repetir)
- `make test-firewall` = SOLO ctest, NO compila. Para recoger tests nuevos: `make firewall &&
  make test-firewall` (el `&&` corta si el build falla → evita correr el binario viejo).
- `nosemgrep` debe tocar la línea del finding (misma o inmediatamente anterior, sin comentarios en medio).
- Tools de un solo uso (.py/.sh) → `.gitignore` explícito (los patrones genéricos `day*` no cazan todo).

## DEBT-AUTONOMY-REACTOR-SAFEEXEC-002 (P2, POST-FEDER)
**Origen:** DAY190, audit DEBT-AUTONOMY-REACTOR-CWE78-001.
**Estado:** CWE-78 MITIGADA en frontera (parse_autonomy valida CIDR, tests verdes).
El std::system de autonomy_reactor.cpp:11 sigue estructuralmente presente,
silenciado con nosemgrep INTERINO justificado.
**Acción pendiente (B):** eliminar el system() de raíz.
- IptablesExecutor: function<int(const string&)> → function<int(const vector<string>&)>.
- default_executor → safe_exec({...}) (execv sin shell, ruta absoluta /sbin/iptables).
- Reescribir los ~10 run("iptables...") de apply/lift_default_deny a tokens.
- Al tokenizar, las comillas \"...\" de --comment DESAPARECEN (execv no usa shell).
- Toca mock StubExecutor (test_firewall_stubs.hpp) + T1–T9 de test_autonomy_subscriber.
  → su propia rama, su propio EMECAS++.
  **Cierre:** retirar el nosemgrep cuando el system() desaparezca. semgrep dejará de
  disparar por ausencia de system(), no por silenciado.
  **Por qué post-FEDER:** mitigación actual cierra el riesgo real; el refactor es
  defensa en profundidad, no urgencia. Hay fondos para hacerlo bien, sin prisa.

## DEBT-AUDIT-VBOXSF-IO-001 (P2)
**Origen:** DAY190. make audit (semgrep árbol completo) se estrangula por I/O de
vboxsf sobre /vagrant. Proceso semgrep-core en estado 'D' (uninterruptible sleep,
espera de disco), CPU ~50% del wall-time. ~16 min sin terminar → cortado.
**NO es DEBT-SEMGREP-CPP-HANG-001** (ese es CPU-bound/backtracking; este es I/O-bound).
**Workaround validado:** semgrep acotado por fichero termina en segundos (misma
táctica DAY189 ipset_wrapper). Para findings puntuales, acotar.
**Mitigación candidata:** copiar árbol a fs NATIVO del guest (/tmp, /home/vagrant)
antes de semgrep — misma lección que kuzu_concurrency_smoke ("BD en fs NATIVO,
NUNCA /vagrant, vboxsf rompe mmap"). Mismo enemigo, otra herramienta.
**Impacto:** make audit completo no es gate fiable hasta resolver esto. Hoy el gate
se valida por (a) cppcheck completo verde + (b) semgrep acotado a ficheros tocados.

## 🆕 Entradas DAY 187 — B4: rewire write_record→serialize + árbitro build_row BORRADO (Camino A)

> Origen: sesión DAY 187 (branch `feature/day183-kuzu-sink-unwind-flush`). Cierre de B4:
> `write_record` reescrito de `build_row+compute_hmac` a `to_correlation_v1_row+serialize`,
> y el árbitro `build_row` (más `compute_hmac`, `fmt_double`, `csv_string` y el oracle test)
> BORRADO. `serialize` es ahora el notario único de los bytes (P3). Camino A: saber borrar
> código deprecado es parte del oficio. EMECAS++ verde (3 actos enterprise).

### ✅ HITO DAY 187 — DEBT-CORRELATION-V1-EXTRACT-B4-REWIRE-001 CERRADA (cierra DEBT-LIBCORRELATION-V1-EXTRACT-001)

- **Pre-B4 obligatorio cumplido (los tres del Consejo):**
  - **(1) Fuzz diferencial con el oráculo VIVO** (shadow mode de F1): `fuzz-correlation-equiv`
    comparó `serialize(to_row(event))` vs `write_record`/`build_row` sobre dominio aleatorio
    (7 símbolos `DetectorSource`, puertos/scores/strings sin `\n`/`\r`). **240.810 ejecuciones
    en 61s, CERO crashes, CERO divergencias.** El refactor es byte-idéntico no solo sobre los
    27 vectores del golden, sino sobre el dominio aleatorio. Esta es la red que justificó
    matar el árbitro con confianza.
  - **(2) Camino de fallo de clave HMAC decidido:** `serialize` valida la clave internamente
    (error tipado si `!= 32` bytes). `hex_decode` ya lanzaba si el hex no son 64 chars. El
    guard `throw` explícito del constructor (defensa en profundidad, invariante de
    `CsvEventWriter`) queda como commit opcional aparte — NO bloqueante.
  - **(3) `grep -rn build_row` antes de borrar:** ejecutado, dependencias confirmadas
    (`csv_string`/`fmt_double` exclusivas de `build_row`, sin uso externo).
- **B4 — rewire `write_record`** (verde): cuerpo reescrito a `to_correlation_v1_row(event)`
  + `serialize(tr.row, hmac_key_)`. SKIP si community_id vacío (D-F), Error tipado en fallo de
  mapeo, fallo ruidoso (log) si `serialize` rechaza. `validate` (Camino A, DAY 186) rechaza
  `\n`/`\r` en origen: `rincon_04`/`rincon_05` pasan de WRITTEN a REJECTED.
- **Golden recongelado** (27 vectores, contrato nuevo): `WRITTEN=24 SKIPPED=1 REJECTED=2
  mismatches=0`. `capture_golden` aprendió el tercer estado (REJECTED) y SOBREVIVE (captura
  vía `write_record`→`serialize`, infra reutilizable para futuros recongelados). Backup del
  golden pre-rewire en `correlation_v1_golden.tsv.pre-rewire-day187`.
- **Árbitro BORRADO (Camino A):** `build_row`, `compute_hmac`, `fmt_double`, `csv_string`
  retirados de `correlation_writer.{cpp,hpp}`. `test_correlation_v1_oracle` retirado (fuente +
  registro CMake). **Matiz de honestidad sobre el criterio de cierre original:** el test de
  cierre de DAY 185 pedía que el oracle test "siguiera verde" — en Camino A NO se mantuvo
  verde, se BORRÓ. Su comparación (`serialize` vs `write_record` en vivo) se volvió tautológica
  al desaparecer `build_row` (`serialize` contra sí mismo). El oracle test cumplió su misión
  (validar el refactor byte-idéntico mientras existían dos caminos); su sucesor más fuerte es
  el fuzz diferencial de hoy (dominio aleatorio vs 27 puntos fijos).
- **Sello del día (grep de cierre, criterio original):** `grep -rn "build_row|CorrelationWriter::compute_hmac"
  ml-detector/src ml-detector/include` (excluyendo `.bak` y comentarios) = **0 resultados**.
  El árbitro ha muerto.
- **Verificación E2E:** `test_correlation_roundtrip` verde (incluye los 2 tests de coma
  caracterizados hoy: `QuotedCommaFieldSurvivesRoundTrip` + `EscapedQuoteFieldSurvivesRoundTrip`).
  **EMECAS++ 3 actos verdes** — rama lista para merge.

### DEBT-FUZZ-EQUIV-HARNESS-ORPHANED-001 — fuzz-correlation-equiv referencia build_row borrado
**Severidad:** 🟢 P2 — andamio cumplido, ahora roto
**Estado:** ABIERTO — DAY 187
**Componente:** `ml-detector/tests/integration/fuzz_correlation_v1_equiv.cpp` + Makefile (`fuzz-correlation-equiv`, `fuzz-all`)
El fuzz diferencial de hoy comparaba `serialize` contra `build_row`/`write_record`. Al borrar
`build_row` (Camino A), el harness referencia código inexistente → el target `fuzz-correlation-equiv`
YA NO COMPILA. Cumplió su misión (blindar el rewire byte-idéntico, 240k casos). Dos caminos de
cierre, decisión de diseño: (a) RETIRARLO (target + harness + entrada en `fuzz-all`), coherente
con Camino A — el andamio se va con la viga que validaba; (b) CONVERTIRLO en fuzz de propiedad
standalone sobre `serialize` (determinismo, escape CSV, HMAC sobre cols 0-17) SIN oráculo de bytes
— esto es exactamente lo que pide `DEBT-CORRELATION-V1-FUZZ-PROPERTY-001` pata (b). Recomendación:
fusionar con FUZZ-PROPERTY-001 — el harness roto es el esqueleto del fuzz de propiedad permanente.
**Test de cierre:** o `fuzz-correlation-equiv` retirado de Makefile/`fuzz-all` + harness borrado;
o reescrito como fuzz de propiedad de `serialize` integrado en `make correlation-v1-test`.
**Estimación:** 0.5 sesión (retirar) o 1 sesión (reescribir como propiedad).

## 🆕 Entradas DAY 185 — Extracción libcorrelation_v1 (B1-B3) + locale verificado + Consejo

> Origen: sesión DAY 185 (branch `feature/day183-kuzu-sink-unwind-flush`). Extracción de la
> capa de serialización del contrato bronce `correlation_v1` a una librería compartida,
> siguiendo Via Appia "por adición" (B1→B4). Hoy: B1-B3 hechos y verdes (réplica construida y
> PROBADA byte-idéntica); B4 (rewire + borrar `build_row`) queda para DAY 186 con cabeza fresca.
> Síntesis del Consejo (8/8) incorporada. Todo esto es "suelo que protege la medición".

### ✅ HITO DAY 185 — libcorrelation_v1 extraída y probada byte-idéntica (B1-B3)

- **Corte en tres capas** (frontera = `struct CorrelationV1Row`): `to_row()` [protobuf→Row,
  exclusivo de ml-detector] · `serialize()` [Row→bytes, LIB COMPARTIDA = notario único de los
  bytes] · `CorrelationWriter` [bytes→disco]. El viejo `build_row` fundía mapeo protobuf
  (exclusivo, se queda) + serialización CSV (común, extraída).
- **B1 — `to_row` por adición** (verde): `ml_defender::to_correlation_v1_row(event)` añadido a
  `correlation_writer.{hpp,cpp}` SIN tocar `build_row`. Tri-estado `Ok/Skip/Error`. ml-detector
  compila limpio bajo `-Werror`.
- **B2 — golden congelado** (27 vectores): `capture_golden` escribe por el path del ORÁCULO
  (`write_record`/`build_row`, nunca `serialize`) a `tests/data/correlation_v1_golden.tsv`.
  3 realistas + 24 rincón (comas, comillas, `\n`/`\r`/`\t` embebidos, NaN, Inf, negativos, alta
  precisión, UTF-8, vacíos, puertos/ts extremos, los 7 enums de `DetectorSource`, enum desconocido,
  `community_id` vacío→SKIP). Capturado forzando locale classic (asunción de producción).
  Resultado: `WRITTEN=26 SKIPPED=1 mismatches=0`.
- **B3 — test de oráculo** (verde, 27/27): `test_correlation_v1_oracle` prueba que
  `serialize(to_row(e))` es byte-idéntico contra el golden congelado Y contra `write_record` en
  vivo; vectores SKIPPED → `to_row` devuelve `Skip` exacto (sella D-F). Diagnóstico por byte en
  divergencia. **Este es el primer verde que prueba la corrección del refactor, no solo su
  colocación.**
- **Validador estructural** `validate_correlation_v1_scaffold.py` (rev B2): 46 OK · 0 FALTA.
- **Decisión de proceso (Via Appia):** B1-B3 se commitean como hito ANTES de B4. Separar
  "construí y probé la réplica" de "borré el original" — dos afirmaciones distintas.

### 🔬 HALLAZGO DAY 185 — locale de producción verificado (a favor)

Verificado por inspección directa del bronce histórico en `/vagrant/logs/correlation/argus/`:
los scores se escribieron con **punto decimal** (`0.038306`, no `0,038306`), a pesar de que el
shell de login corre `es_ES.UTF-8`. Causa: no hay unit systemd; el pipeline arranca vía
`vagrant ssh -c` con entorno vacío → locale **C de facto**. Consecuencias:
- **D-E (`imbue(classic)` en `serialize`) es ENDURECIMIENTO, no corrección de bug.** El golden
  capturado en classic casa con el histórico real. NO hay breaking change.
- El escenario catastrófico que 3 modelos dieron por plausible (bronce histórico corrupto con
  comas) queda **descartado con evidencia**.
- Pero el classic actual es **por accidente** (entorno vacío), no por diseño: una unit systemd con
  `LANG=es_ES`, o un arranque desde sesión interactiva, habría producido comas. El refactor blinda
  ese futuro por construcción → ver `DEBT-CORRELATION-V1-LOCALE-MATRIX-001`.

### 🧭 Síntesis del Consejo (8/8) — DAY 185

Brief retrospectivo (B1-B3) + prospectivo (plan B4). Veredicto agregado: **nadie bloquea B4;
piden cinco endurecimientos baratos antes.** Señal de oro (hallazgos que el brief NO teleó):
(a) el HMAC rompe la promesa "mismos bytes" entre productores — lo común es cols 0-17, la 18 es
integridad por-productor (DeepSeek); (b) el golden bajo classic forzado solo es fiel si producción
era classic — VERIFICADO a favor hoy (Kimi/DeepSeek/Qwen); (c) shadow mode de B4 = el fuzzing
pre-B4 de F1 (Gemini/ChatGPT/DeepSeek convergen); (d) formateo numérico locale-agnóstico por
construcción (Kimi/Qwen). Ruido descartado: binario viejo en Docker, semana de doble escritura en
staging (production-readiness, fuera de alcance), matriz de 5+ locales (4 bastan).

### DEBT-CORRELATION-V1-EXTRACT-B4-REWIRE-001 — Rewire write_record→serialize + borrar build_row
**Severidad:** 🟡 P1 — cierra DEBT-LIBCORRELATION-V1-EXTRACT-001
**Estado:** ABIERTO — DAY 185 (B1-B3 hechos; B4 para DAY 186, cabeza fresca)
**Componente:** `ml-detector/src/correlation_writer.cpp` + `.hpp`
`write_record` pasa a llamar `to_correlation_v1_row(event)` → si `Ok`, `serialize(row, hmac_key)`
→ escribe la línea; si `Skip`, cuenta skip. Se BORRAN `build_row` y `compute_hmac` de
`CorrelationWriter` (su lógica ya vive en la lib). Tras B4 el guard "vs oráculo en vivo" se vuelve
tautológico (serialize vs sí mismo); solo sobrevive "vs golden" (por eso se congeló antes).
**Pre-B4 obligatorio (Consejo):** (1) fuzz `serialize` vs `write_record` en vivo, N millones de
eventos, mientras el oráculo aún existe = shadow mode de F1; (2) decidir camino de fallo de clave
HMAC mal formada — excepción en constructor (hoy) vs error tipado en `serialize` (dos caminos para
la misma condición); (3) `grep -r build_row` para dependencias ocultas antes de borrar.
**Test de cierre:** `test_correlation_v1_oracle` y `test_correlation_roundtrip` siguen verdes tras
el rewire; `grep -rn build_row ml-detector/` = 0 (o solo comentarios); fuzzer pre-B4 sin divergencias.
**Estimación:** 1 sesión (DAY 186).

### DEBT-CORRELATION-V1-FUZZ-PROPERTY-001 — Red permanente de byte-identidad (fuzzing)
**Severidad:** 🟡 P1 — el golden de 27 vectores no basta como única red permanente
**Estado:** ABIERTO — DAY 185 (Consejo 8/8 — F1)
**Componente:** `libs/correlation-v1/tests/` + `ml-detector/tests/integration/`
27 vectores enumerados son una instantánea, no una propiedad (D-B: acotado, no probado). Dos
patas que se reconcilian: (a) ANTES de B4, fuzz `serialize(to_row(e))` vs `write_record` en vivo
sobre N millones de eventos aleatorios — congela divergencias mientras el oráculo existe (parte de
B4-REWIRE); (b) DESPUÉS de B4, fuzzing de propiedad sobre `CorrelationV1Row` (determinismo, reglas
de escape CSV, HMAC correcto sobre cols 0-17) como red permanente sin oráculo de bytes.
**Test de cierre:** fuzzer (a) sin divergencias sobre N≥1M eventos pre-B4; fuzzer (b) de propiedad
integrado en `make correlation-v1-test`, dispara sobre structs aleatorios.
**Estimación:** 1-2 sesiones.

### DEBT-CORRELATION-V1-LOCALE-MATRIX-001 — Matriz de locales hostiles como gate de inmunidad
**Severidad:** 🟡 P1 — inmunidad de locale verificada en UN solo locale (es_ES)
**Estado:** ABIERTO — DAY 185 (Consejo 8/8 — F2; locale de producción ya verificado a favor)
**Componente:** `libs/correlation-v1/tests/test_correlation_v1.cpp`
El contrato bronce debe ser **locale-invariante por diseño** (mismo `0.910000` en Badajoz, Tokio o
São Paulo). `serialize` fuerza classic; el test P0b prueba inmunidad ante UN locale hostil
(es_ES). Falta MATRIZ como gate: parametrizar P0b sobre {es_ES (coma decimal), de_DE (millares),
ar_SA (dígitos no latinos), C}. No es "soportar" locales, es **comprobar inmunidad**. NOTA: el
locale de producción ya se verificó a favor en DAY 185 (bronce histórico en punto decimal, classic
de facto) — esta deuda es blindaje del futuro (una unit systemd con LANG podría reintroducir el
riesgo), no investigación de corrupción activa.
**Test de cierre:** P0b corre los 4 locales; bajo cada uno la salida de `serialize` es byte-idéntica.
Un solo byte distinto = fallo de aislamiento.
**Estimación:** 0.5 sesión (parametrizar el test existente).

### DEBT-BRONZE-EMBEDDED-NEWLINE-001 — Saltos de línea embebidos rompen reader getline
**Severidad:** 🟡 P1 (defensa barata YA) / arreglo de formato post-FEDER
**Estado:** ABIERTO — DAY 185 (Consejo 8/8 — F4; destapado por vector rincon_04)
**Componente:** `libs/correlation-v1/` (validate/to_row) + `correlation-engine` (parse_and_verify)
Un campo string con `\n`/`\r` embebido → `csv_string` lo entrecomilla pero mantiene el byte literal
→ la "fila" bronce ocupa varias líneas físicas → un reader basado en `getline` (probablemente
`parse_and_verify`) parte el registro y el HMAC no valida. Es debilidad del FORMATO, no del
refactor (el golden lo captura leyendo el fichero entero). Distinción del Consejo: diferir el
ARREGLO del reader es legítimo (post-FEDER); diferir la DETECCIÓN no. Defensa barata YA: `validate`
(o `to_row`) rechaza con error ruidoso cualquier campo con `\n`/`\r` embebido. NOTA: añadir esa
defensa hace que `rincon_04` deje de producir bytes → su entrada en el golden pasa de WRITTEN a
rechazada y hay que regenerarla.
**Investigación pre-cierre:** ¿`parse_and_verify` usa `getline` o un parser CSV RFC 4180? Si
`getline` y hay `\n` en bronce histórico → corrupción activa (poco probable: ningún productor
actual mete `\n`).
**Test de cierre:** `validate` rechaza campo con `\n`/`\r` embebido (error tipado, no silencioso);
golden regenerado; decisión de formato (escapar vs prohibir vs parser RFC 4180) documentada para v2.
**Estimación:** 0.5 sesión (defensa) + decisión de formato post-FEDER.

### DEBT-BRONZE-HMAC-KEY-POLICY-001 — La col 18 (HMAC) no es "mismos bytes" entre productores
**Severidad:** 🟢 P2 — precisión del claim del contrato, no bloqueante de B4
**Estado:** ABIERTO — DAY 185 (Consejo 8/8 — F6 no listado, DeepSeek)
**Componente:** contrato bronce `correlation_v1` (especificación) + adaptadores futuros
El contrato exige "mismos bytes para el mismo dato lógico", pero la col 18 es HMAC-SHA256 con clave
de fuera. Si cada adaptador firma con su clave, dos filas con cols 0-17 idénticas tienen col 18
distinta → NO son los mismos bytes en la 18. Reencuadre correcto: lo común entre productores son
las **columnas 0-17**; la 18 es integridad por-productor, no identidad. NO bloquea B4 (B4 no toca
la semántica HMAC; DeepSeek exageró ahí). Sí obliga a precisar el claim del contrato cuando entren
adaptadores reales y a decidir política de claves (clave de contrato compartida vs HMAC como
apéndice externo a las cols 0-17). Liga con DEBT-BRONZE-KEY-PROVISIONING-001 (ya existente).
**Test de cierre:** especificación del contrato declara explícitamente que la identidad cross-productor
cubre cols 0-17; política de clave HMAC para multi-productor decidida y documentada.
**Estimación:** 0.5 sesión (decisión + doc) cuando entre el primer adaptador no-aRGus.

### DEBT-CORRELATION-V1-NUMERIC-FORMAT-AGNOSTIC-001 — Formateo numérico locale-agnóstico por construcción
**Severidad:** 🟢 P2 — endurecimiento, no urgente
**Estado:** ABIERTO — DAY 185 (Consejo — Kimi/Qwen)
**Componente:** `libs/correlation-v1/src/correlation_v1.cpp` (`fmt_double`)
`serialize` fuerza `imbue(classic)`, correcto pero frágil: cualquier código futuro que use
`std::to_string`/`printf`/`fmt::format` sin locale explícito rompería la invariante. Encapsular el
formateo numérico en una función interna que NUNCA dependa de `operator<<`+`imbue` sino de
`std::to_chars` (C++17) o `snprintf("%.6f")` — inmunidad por construcción, no por disciplina.
**Test de cierre:** `fmt_double` usa formateo locale-agnóstico nativo; el test de matriz de locales
(DEBT-CORRELATION-V1-LOCALE-MATRIX-001) pasa sin depender de `imbue`.
**Estimación:** 0.5 sesión.

### DEBT-DD-ENUM-GUARD-COL17-001 — Guard de símbolo de enum desconocido en col 17 (diferido legítimo)
**Severidad:** 🟢 P2 — endurecimiento, sin regresión
**Estado:** ABIERTO — DAY 185 (Consejo 8/8 — F3; D-D diferido)
**Componente:** `libs/correlation-v1/` (validate) + `to_row`
El `write_record` actual emite `""` en col 17 para un enum desconocido (lleva así desde siempre);
el refactor lo preserva byte a byte (`rincon_16` en el golden). Diferir el guard NO introduce
regresión — es endurecimiento (rechazar en vez de aceptar silenciosamente), no corrección. Por eso
NO bloquea el merge. Criterio de cierre (convergencia Claude/DeepSeek/Gemini): **cerrar cuando el
primer adaptador no-aRGus (Suricata) entre al pipeline** — ahí un productor que no usa
`DetectorSource_Name` podría meter un símbolo arbitrario y el guard deja de ser cosmético. Atado a
evento real, no a fecha. Nota de breaking change (DeepSeek): productores que hoy emiten `""`
empezarían a ser rechazados → coordinar.
**Test de cierre:** `validate` rechaza (error tipado) un símbolo de col 17 fuera del conjunto legal;
test positivo (7 símbolos válidos) + negativo (símbolo inválido). Activar al integrar Suricata.
**Estimación:** 0.5 sesión (al integrar el primer adaptador).


## 🆕 Entradas DAY 184 — flush()→FlushResult + batch transaccional Kuzu + Consejo banco de tortura

> Origen: sesión DAY 184 (branch `feature/day183-kuzu-sink-unwind-flush`). Endurecimiento del
> sink de durabilidad que protege LA MEDICIÓN (no production-readiness) + síntesis del Consejo
> (8/8) sobre las 5 decisiones del banco de tortura del DAY 185. Todo lo de hoy es "suelo que
> protege la medición": que el camino bronce→Kuzu trague la tortura sin perder/corromper filas.

### ✅ CERRADO DAY 184 — contrato de durabilidad del sink

- **flush()→FlushResult (commit `4e221ede`).** `IGraphSink::flush()` deja de devolver `void`
  (ocultaba el fallo de durabilidad) y devuelve un POD `[[nodiscard]] FlushResult
  {bool ok; uint64_t rows_flushed; uint64_t rows_pending; explicit operator bool}`. El
  `[[nodiscard]]` está sobre el TIPO, no sobre cada método → ningún sink presente o futuro
  puede descartar el fallo bajo `-Werror` (cierre estructural, mismo espíritu que H-1: tipado,
  no `esc()`). `main.cpp:134` → flush fallido = `EXIT_FAILURE`. 8 touchpoints de `IGraphSink`
  revisados por grep, cero fuga a ml-detector/firewall/etc.
- **KuzuGraphSink batch (commit `112b9df1`).** `write()` acumula (copia `CorrelationRecord` +
  `flow_uid` materializado + `ingested_at` sellado a la entrada vía `ingest_now_ns()`).
  `flush()` ejecuta el batch en UNA transacción (`BEGIN`/loop `execute(prepared)`/`COMMIT`,
  `ROLLBACK`+buffer retenido en fallo — retry, nunca descarte). **Cierra H-1 en el path
  EJECUTADO de Kuzu** (el sink corre `execute(prepared, params)`, no `query(string)`).
  Orden de miembros `db_→conn_→prep_*→accumulator_` resuelve lifetimes por RAII; el destructor
  grita si el buffer no está vacío (durabilidad violada).
- **VERIFY-3 (test-only, commit separado).** Dos tests gemelos en `test_kuzu_graph_sink.cpp`:
  mismas N filas, solo cambia COMMIT vs ROLLBACK. COMMIT→2 nodos durables, ROLLBACK→0. Prueba
  que `BEGIN/COMMIT` por string envuelve los `execute(prepared)` en 1 transacción = 1 checkpoint
  por batch (la premisa que `flush()` amortiza, ahora medida). Baseline 0.48s→0.86s
  (contabilizado). 6/6 verde.
- **3 lecciones del header Kuzu 0.11.3** (verificadas contra `/usr/local/include/kuzu.hpp`, no de
  memoria): control transaccional por string (no método tipado); `execute(prepared, pair<string,
  Args>...)` variádico; `common::Value` sin ctor desde `string_view` → materializar texto a
  `std::string`; el header documenta el SIGSEGV de DAY 183
  (`preventTransactionRollbackOnDestruction`).

### DEBT-LIBCORRELATION-V1-EXTRACT-001 — Extraer CorrelationWriter → libcorrelation_v1 (Opción B)
**Severidad:** 🟡 P1 — prerrequisito del injector adversarial
**Estado:** ABIERTO — DAY 184 (decisión Alonso: Opción B sobre A; Consejo 8/8 con condiciones)
**Componente:** `ml-detector/src/correlation_writer.cpp` → `libs/correlation-v1/`
Extraer la serialización `correlation_v1` a una librería compartida con `struct CorrelationV1Row`
(18 campos planos = mismos que `CorrelationRecord` del consumidor) + `build_row(const
CorrelationV1Row&)`. ml-detector pasa a ser adaptador fino `NetworkSecurityEvent→CorrelationV1Row
→build_row`. La librería debe ser **PURA** (struct + serialización, CERO `LogReader`/`ZmqPublisher`/
`FileWatcher`) — se justifica por DOS consumidores reales (ml-detector + injector), NO por el
`argus-adapter-producer` hipotético (que es lectura+transporte, no serialización-desde-struct;
condición Kimi/Gemini/Qwen + dissenso Claude). Mitigación: test de equivalencia byte-idéntica
`event→row→build_row(row)` vs `build_row(event)`, **sobre un fuzzer de protobuf (1M iteraciones,
ejerce todos los optional/repeated)**, NO un caso único (chatgpt/Kimi/Mistral). Nota: validar
además el DOMINIO de los campos enum-derivados (col 17 `authoritative_source`) — el injector no
debe poder emitir un símbolo que el enum protobuf jamás produciría.
**Test de cierre:** equivalencia byte-idéntica verde sobre 1M de eventos fuzzed; la librería no
enlaza ninguna clase de I/O; ml-detector e injector la usan idéntica.
**Estimación:** 1-2 sesiones (DAY 185).

### DEBT-INJECTOR-ADVERSARIAL-BRONZE-001 — Injector adversarial del banco de tortura
**Severidad:** 🟡 P1 — sin él el injector es cómplice (prueba contenido, asume stream bien formado)
**Estado:** ABIERTO — DAY 184 (Consejo 8/8 + síntesis Claude)
**Componente:** `tools/` (tercer hermano de la familia de stress-testers) + bronce `correlation_v1`
Injector que emula el contrato AspectV1/correlation_v1 (append CSV+HMAC a fichero, consumidor lo
lee por `--follow` tail-poll). Batería adversarial = contenido + **forma del stream**:
- **Contenido:** H-1 strings (comillas/backslash/Cypher), `temporal_anomaly`, colisiones de
  `flow_uid`, ráfagas que fuerzan flush inline, volumen que desborda el acumulador.
- **Topología (Gemini/DeepSeek/Kimi):** **nodo-estrella / alta cardinalidad** — un `node_id` con
  10^6 aristas en una ráfaga (= un scan nmap real: un origen, miles de destinos) que satura las
  adjacency lists de Kuzu antes del flush. Colisión de hash 64-bit, no de string (Kimi).
- **Forma del stream (Claude, P3):** **línea truncada** (writer a media línea durante append
  no-atómico; el consumidor debe descartarla y aceptarla al completarse, sin contar dos veces ni
  perder); **HMAC válido sobre contenido en frontera** (firma correcta, 18 cols donde se esperan
  19, o campo vacío que no debería); **duplicado exacto con contador** (MERGE deduplica → si el
  contador del banco cuenta 2 y el grafo tiene 1, la métrica de pérdida va a negativo y envenena la
  medición); **out-of-order causal** (evento de cierre antes que el de apertura).
**Test de cierre:** cada vector documentado con la hipótesis que prueba; el consumidor descarta lo
inválido ANTES del grafo; la métrica de pérdida nunca da negativo (duplicado contemplado).
**Estimación:** 2-3 sesiones.

### DEBT-BRONZE-TORTURE-TMPFS-001 — CSV bronce de tortura en /dev/shm (tmpfs), no disco físico
**Severidad:** 🟡 P1 — condición de validez de la primera tortura (aísla la variable I/O)
**Estado:** ABIERTO — DAY 184 (Gemini/Qwen — mejor aportación del Consejo que Claude no vio)
**Componente:** banco de tortura (injector + correlation-engine `--follow`)
Escribir el CSV bronce de la tortura en disco físico **sustituye el cuello del NIC por el cuello
del VFS/page-cache** y, peor, mete contención de write-lock con los `COMMIT` de Kuzu sobre el mismo
disco — medirías contención de I/O, no tu pipeline. El CSV bronce debe vivir en `/dev/shm` (tmpfs,
RAM) para aislar la I/O física como variable. Misma lógica que "BD Kuzu en /tmp guest-nativo, no
vboxsf", una capa más arriba.
**Test de cierre:** la primera tortura corre con bronce en `/dev/shm`; medición documentada como
"pipeline de cómputo, sin I/O física ni red" (etiqueta honesta P4).
**Estimación:** 0.5 sesión (config del banco).

### DEBT-CONTRACT-DRIFT-PROTOBUF-001 — Un campo nuevo en el protobuf toca muchos tests, no uno
**Severidad:** 🟢 P2 — fragilidad de contrato (no un test, una clase)
**Estado:** ABIERTO — DAY 184 (observación Alonso, refina P2 de Claude)
**Componente:** `protobuf/network_security.proto` + reader + writer + roundtrip + fuzzer
Añadir un campo al contrato `correlation_v1`/protobuf no rompe *un* test: toca el reader, el
writer, el roundtrip, el fuzzer de equivalencia y `DEBT-TEST-COL17-CONTRACT-DRIFT-001`
simultáneamente. No es un parche puntual — es una **clase de drift** que necesita política: un gate
que liste explícitamente los puntos de contacto del contrato y falle si un campo nuevo no los
actualiza todos. Ref. cruzada: `DEBT-TEST-COL17-CONTRACT-DRIFT-001`.
**Test de cierre:** añadir un campo de prueba al .proto → el gate enumera y exige actualizar todos
los puntos de contacto; ninguno queda obsoleto en silencio.
**Estimación:** 1 sesión (cuando se toque el contrato).

### BACKLOG-THROUGHPUT-TARGET-001 — Estimar caudal objetivo de producción (BLOQUEADO POR HARDWARE)
**Estado:** ⏳ BLOQUEADO — DAY 184 · **Bloqueado por:** BACKLOG-HARDWARE-FEDER-001 (RPi5/N100)
**Prioridad:** P1 cuando llegue hardware físico
El criterio de "suelo suficiente" de Kimi ("si CSV-directo aguanta 10× el caudal de producción sin
pérdida, el suelo es válido") requiere un número: eventos/seg o Mb/s monitorizados por una Raspberry
en un hospital/municipio pequeño. **Ese número NO se estima desde la silla** — hasta tener tarjetas
físicas no hay forma honesta de fijarlo. Decisión Alonso: no se inventa. La primera tortura mide
**pérdida absoluta** (rows-in vs nodos-materializados = 0 o no), criterio binario válido sin el
target. El "suelo suficiente" relativo espera al hardware.
**Test de cierre:** con RPi5/N100 desplegados, medir caudal real (eventos/seg, Mb/s) bajo carga MITRE
→ fijar el target → declarar criterio de suelo suficiente operable.
**Estimación:** post-hardware.

### Regla del banco de tortura (DAY 184 — Consejo 8/8 + arbitraje Claude)
- **HMAC por env var compartida, nunca hardcode, nunca `--skip-hmac`.** El injector firma con la
  misma clave que el consumidor (`ARGUS_BRONZE_HMAC_KEY_HEX`); ambos la toman de fuera, ninguno la
  provisiona (cero acople nuevo con DEBT-BRONZE-KEY-PROVISIONING-001). RECHAZADO: `--skip-hmac` en el
  consumidor (puerta trasera que mata el invariante de integridad), clave hardcodeada (segunda fuente
  de verdad). Ausencia de clave = error ruidoso, no default silencioso (Kimi).

## 🆕 Entradas DAY 182 — Smoke B1 ejecutado (D1+D2 resueltas) + graph-engine como componente

> Origen: sesión DAY 182. El smoke `DEBT-KUZU-CONCURRENCY-SMOKE-001` (adelantado a Fase 0
> por arbitraje DAY 181) se EJECUTÓ y MIDIÓ. Resultado: **D1 (un grafo) y D2 (Kuzu stock,
> Vela NO) RESUELTAS POR MEDICIÓN** — ver ADR-057 v2 §3.0. 2ª vuelta del Consejo de Sabios
> (8/8) sobre los datos. La Fase 0 del grafo (`ingested_at` + `temporal_anomaly` + 3 guardas
> que protegen la MEDICIÓN) queda verde en EMECAS.
>
> **Encuadre arquitectónico (decisión Alonso DAY 182):** `correlation-engine` y `graph-engine`
> son DOS componentes distintos, separados por **Apache Iceberg** (que gobierna las LZ
> bronce/plata/oro). `correlation-engine` alimenta bronce; `graph-engine` lee la zona GOLD y
> es el dueño del `.kuzu` (crea/actualiza/sirve el grafo). Las clases de grafo viven hoy
> físicamente en `correlation-engine` pero su hogar es `graph-engine`
> (→ DEBT-GRAPH-ENGINE-EXTRACTION-001). Todas las deudas del smoke se registran contra
> `graph-engine` y se ENCUADRAN bajo el paraguas DEBT-KUZU-CONCURRENCY-SMOKE-001 (NO como
> deudas sueltas), para que el hilo resurja con la noticia — corroborada o seca — sobre la
> hipótesis de mejora del ensemble (§7 ADR-057).

### DEBT-KUZU-CONCURRENCY-SMOKE-001 — Smoke de concurrencia/upsert Kuzu (PARAGUAS · ACTUALIZADA DAY 182)
**Severidad:** 🟡 P1
**Estado:** 🟢 NÚCLEO RESUELTO — DAY 182 (D1+D2 cerradas por medición) · sub-ejes de endurecimiento DIFERIDOS
**Componente:** `graph-engine` (clases hoy en `correlation-engine`)
**Origen:** DAY 181 (arbitraje: adelantar el smoke a Fase 0, no eliminarlo) → ejecutado DAY 182.

**RESUELTO (medición, no votación):**
- **D1 — un grafo vs N grafos → UN GRAFO.** run3 (4 writers) midió 373.000 rechazos por la
  única write-tx del sistema, +37% throughput, lectura p99 ×11.37. Multi-writer NO escala.
  Sharding —si alguna vez— TEMPORAL, nunca semántico.
- **D2 — Kuzu stock vs fork Vela → KUZU STOCK, VELA NO.** El cuello era el overhead
  por-`query()`, no el escritor único. UNWIND batch (1 query = N upserts) da **×55–61** en
  Kuzu stock (run1 164–229 ups/s → run2 10.000–12.200 ups/s). Vela solo añade writers
  paralelos = lo que run3 probó que no escala. Reconsiderar Vela SOLO si UNWIND+1writer se
  mide corto en hardware real (x86 RAW / N100 / RPi5).
- **Lock (smoke [B]):** cross-proceso rechazado (exit=2, ✅). In-process: 2º `Database` sobre
  el mismo path ABRE (footgun → corrupción) → guarda obligatoria (DatabaseRegistry, hecha).
- **Fase 0 verde (EMECAS DAY 182):** `ingested_at` + `temporal_anomaly` unilateral +
  `build_cypher(ingested_at_ns)` + sink UNWIND-batch + flush-by-(size|time) + `DatabaseRegistry`
  + `bufferPoolSize` capado. Estas 3 guardas protegen LA MEDICIÓN (que el banco trague la
    tortura de datos a 33 Mb/s — y más en x86 RAW — sin perder/corromper), NO production-readiness.

**DIFERIDO bajo este paraguas (endurecimiento de PRODUCCIÓN, no camino crítico del experimento
— activable si/cuando la hipótesis se corrobore y se decida desplegar; ADR-057 §8):**
| Sub-eje | Qué falta | Experimento de cierre |
|---|---|---|
| Durabilidad WAL (Q7) | recuperación real tras crash sin validar (el smoke borra el WAL) | `restore_from_wal_smoke_test`: SIGKILL a media riada, AMBOS ficheros intactos → 0 commits ackeados perdidos. Liga DEBT-LABEL-WAL-001 |
| Atomicidad/poison (Q5) | UNWIND=1tx → 1 fila maligna tira el batch | validación tipada en borde (liga H-1) + bisección-retry + quarantine; confirmar rollback total |
| Backpressure sostenido (Q10) | cola productor→writer único sin política bajo sobrecarga | productor=2×writer 30 min → RSS acotada + degradar resolución antes que cegar |
| Reader real (Q3) | contención medida con `count(*)`, no traversal | traversal 2–3 hop por `community_id`; p99 lectura + degradación writer + RSS |
| Memoria a escala (Q4) | curva RSS vs nodos a pool fijo; tiering | 100k/500k/1M a pool 2 GB → RSS acotado por pool (no OOM lineal) + latencia thrashing; tiering Parquet/DuckDB |
| Batch sweep (Q6) | `batch=1000` sin barrido | sweep `{1,10,100,300,500,1000}`; codo Δthroughput<5% (predicción ~300–500) |
| Decomposición fsync (Q1) | P+S≈5.93ms sin separar fsync/parse; en VM | tmpfs vs disco + prepared-stmt, en x86 RAW (calibración ADR-041, no gate) |
| Shardability (Q8) | preservar sharding temporal futuro sin reescritura | routing key explícita (`community_id` ya existe) + `IGraphQuery` espejo de `IGraphSink` |

**Insight (no perder):** los cinco "bloqueantes de producción" del Consejo (flush, poison,
backpressure, guard, reader) son UN problema, no cinco: gestionar una cola hacia un único
consumidor de tasa fija (el writer único de Kuzu). En despliegue = subsistema `IngestQueue`
de `graph-engine`. En el experimento basta la versión mínima de Fase 0.

**Test de cierre del paraguas (núcleo):** ✅ B1 ejecutado, tabla run1/2/3 en ADR-057 §3.0,
D1+D2 marcadas RESUELTAS. **Sub-ejes:** cada uno cierra con su experimento cuando se active.
**Estimación restante:** 0 para el núcleo; los sub-ejes son post-corroboración / pre-despliegue.

### DEBT-GRAPH-ENGINE-EXTRACTION-001 — Extraer clases de grafo de correlation-engine a graph-engine
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 182
**Componente:** `correlation-engine` → `graph-engine` (componente nuevo)
`graph-engine` es un componente propio: lee la zona GOLD de Iceberg y es el único dueño
`READ_WRITE` del `.kuzu` (crea/actualiza/sirve el grafo). Hoy las clases de grafo
(`IGraphSink`, `KuzuGraphSink`, `LoggingGraphSink`, `cypher_builder`, `flow_uid`,
`ingest_clock`/`ingested_at`, el futuro `IGraphQuery` y `DatabaseRegistry`) viven físicamente
en `correlation-engine`. Extraerlas a `graph-engine` cuando la frontera Iceberg se materialice.
Refactor mecánico (no cambia algoritmos); el seam `IGraphSink` ya aísla el backend.
**Test de cierre:** `graph-engine` compila y testea de forma independiente con las clases de
grafo; `correlation-engine` ya no enlaza Kuzu; los 4/4 tests de grafo siguen verdes tras la
extracción. `grep -r kuzu correlation-engine/src/` = 0 (o solo el seam IPC hacia graph-engine).
**Estimación:** 1-2 sesiones (cuando se materialice Iceberg).

### DEBT-CE-TESTS-UNGATED-001 — correlation-engine-test no gateaba merges (CERRADA DAY 182)
**Severidad:** 🟢 P2
**Estado:** ✅ CERRADA — DAY 182
**Componente:** `Makefile` (`test-components`) + `correlation-engine/tests`
Desde DAY 180 los tests del backend Kuzu real (4/4) y de H-1 (escape Cypher) existían pero
NO entraban en `make test-components` → no gateaban merges. Un fallo de Kuzu o una regresión
de H-1 podían colarse a main sin que el gate lo viera. Fix DAY 182: `test-components` corre
`correlation-engine-test` PRIMERO. La Fase 0 (`ingested_at` + `temporal_anomaly` +
`build_cypher` parametrizado) queda cubierta por el mismo gate.
**Test de cierre:** ✅ `make test-components` ejecuta correlation-engine-test; regresión en
H-1 o en el backend Kuzu → gate rojo.

## 🆕 Entradas DAY 180-181 — Backend Kuzu real + auditoría de seguridad (Fable)

> Origen: DAY 180 (backend Kuzu embebido real detrás de `IGraphSink`, 4/4 tests verdes)
> y DAY 181 (aplicación de la auditoría de seguridad DAY 180 de Fable: H-1/H-2/H-3 +
> tests RED→GREEN + target `make audit`). EMECAS verde en clean-room valida los fixes.
> Deuda anotada en los prompts de continuidad, volcada aquí.
>
> **Recordatorio de proceso (no es DEBT de código):** el gate `make audit` queda
> ASPIRACIONAL, NO encadenado a `test-all`. Con H-1/H-2 mitigados defensivamente pero sin
> cura estructural (prepared statements ADR-057 + migración a safe_exec), las reglas semgrep
> disparan sobre el código actual. No convertir `audit` en gate duro hasta cerrar ADR-057.
> `audit-static` (cppcheck) pasa limpio; `audit-taint` (semgrep) en cuarentena por
> DEBT-SEMGREP-CPP-HANG-001.

### DEBT-KUZU-UPSTREAM-ARCHIVED-001 — Upstream Kuzu archivado (v0.11.3 release final)
**Severidad:** 🟡 P2
**Estado:** ABIERTO — DAY 180
**Componente:** Vagrantfile (provisión Kuzu) + `correlation-engine` (backend)
kuzudb archivó el repositorio upstream el 10-oct-2025; v0.11.3 es el release final
(pin SHA256 `e99f9671...c058ebd`). No hay `.deb` upstream — tarball de release de GitHub.
Mitigado por la abstracción `IGraphSink` (backend intercambiable sin tocar el engine).
Plan B = fork `Vela-Engineering/kuzu`. Vigilar CVEs sin parche del proyecto archivado.
Candidato a ADR corto que documente la vendorización y el criterio de salto a fork.
**Test de cierre:** ADR corto redactado + criterio documentado de cuándo migrar a fork /
otro backend + procedimiento de vigilancia de CVEs anotado.
**Estimación:** 0.5 sesión (ADR) + vigilancia continua.

### DEBT-KUZU-SCHEMA-EMBED-001 — schema.cypher leído de fichero en runtime
**Severidad:** ⚪ P3
**Estado:** ABIERTO — DAY 180
**Componente:** `correlation-engine` — `KuzuGraphSink` (carga de schema)
El sink lee `schema.cypher` de fichero en el arranque (idempotente, `IF NOT EXISTS`). Para
el binario de producción desplegado (Raspberry / N100), el DDL debería embeberse en el
ejecutable o instalarse junto a él, no depender de una ruta de `/vagrant`.
**Test de cierre:** binario de producción carga el schema sin depender de ruta de
desarrollo (`/vagrant/...`). DDL embebido o instalado junto al ejecutable.
**Estimación:** 0.5 sesión (junto al empaquetado de producción del engine).

### DEBT-KUZU-DB-LOCATION-PROD-001 — Ruta de la BD Kuzu en producción por decidir
**Severidad:** ⚪ P3
**Estado:** ABIERTO — DAY 180
**Componente:** deployment + `correlation-engine` (db_path)
`/opt/argus/graph` es la ruta de desarrollo (fs LOCAL del guest — `/vagrant`/vboxsf rompe el
`mmap` de Kuzu). La ruta de producción (Raspberry) está por decidir: ligada a quién corre el
engine (usuario/permisos) y a la migración a Iceberg (tier frío). Coordinar con
`storage_type: nvme` (DEBT-HARDWARE-STORAGE-001) y la calculadora de despliegue.
**Test de cierre:** ruta de BD de producción definida en `deployment.yaml`, con permisos y
propietario documentados, sobre almacenamiento que soporta `mmap` (no vboxsf, no SD bajo carga).
**Estimación:** 0.5 sesión (con la calculadora de despliegue / hardware físico).

### DEBT-FALCO-ARGUS-GRAPH-RULES-001 — argus_graph.yaml en la raíz (parking)
**Severidad:** 🟡 P2
**Estado:** ABIERTO — DAY 180
**Componente:** `argus_graph.yaml` (raíz del repo) + hardening Falco (ADR-030)
`argus_graph.yaml` (reglas Falco temporales de integridad del graph store) vive en la RAÍZ
del repo como parking. Su hogar definitivo es donde ADR-030 materialice las 10-11 reglas
`argus_` (que hoy no existen como `.yaml` versionado en el repo — verificar dónde las genera
el hardening). Nota: `proc.name` truncado a 15 chars → `correlation_eng` (no el nombre
completo). Sumar bajo DEBT-PROD-FALCO-RULES-EXTENDED-001.
**Test de cierre:** reglas Falco del graph store en su ubicación versionada definitiva (junto
al resto de reglas `argus_` del hardening). `argus_graph.yaml` ya no en la raíz. Truncado de
`proc.name` documentado o resuelto.
**Estimación:** 0.5 sesión (junto a la consolidación de reglas Falco de producción).

### DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001 — ld avisa libsodium.so.26 vs .so.23
**Severidad:** ⚪ P3
**Estado:** ABIERTO — DAY 180
**Componente:** link de `crypto-transport` + libkuzu (libsodium transitivo)
`ld` avisa de `libsodium.so.26` vs `.so.23` al linkar `crypto-transport` (Kuzu trae libsodium
transitivo/embebido). Ruido conocido; los tests pasan. Vigilar por si el conflicto de versión
deja de ser benigno (símbolo divergente, no solo soname).
**Test de cierre:** conflicto de soname resuelto o confirmado inocuo con evidencia (`ldd` +
verificación de que ambos resuelven al símbolo correcto). Sin warning de `ld`, o warning
documentado como esperado.
**Estimación:** 0.5 sesión (investigación).
**Medido DAY318 (8e.1a, el firewall enlaza libsodium):** en el defender conviven la 1.0.18 de Debian
(`libsodium23`) y la 1.0.19 compilada desde el código fuente en `/usr/local/lib`. La buena solo carga porque el FIX
DAY107 de `tools/provision.sh` enlaza `/usr/local/lib/libsodium.so.23 -> .so.26` y porque las unidades systemd,
`firewall-start`, `test-firewall` y el perfil del Vagrantfile ponen `LD_LIBRARY_PATH=/usr/local/lib`. Funciona,
pero es frágil: un binario lanzado sin esa variable carga la 1.0.18. Hay que hacerlo bien (rpath o una sola
versión instalada); lo ideal, que la 1.0.19 llegue con Debian (Alonso DAY318). El banco reproduce ya el enlace y la
variable.

### DEBT-SEMGREP-CPP-HANG-001 — semgrep-core se cuelga sobre el árbol C++ completo
**Severidad:** 🟡 P2
**Estado:** ABIERTO — DAY 181
**Componente:** `contrib/audit/audit.mk` (`audit-taint`) + provisión semgrep (Vagrantfile)
`semgrep-core` se CUELGA analizando el árbol C++ completo del firewall (`api/`, `core/`,
`rules/` — timeout 124), pero NO sobre ficheros individuales (`ipset_wrapper.cpp` OK en
segundos). El ruleset estándar `p/c` también cuelga sobre el directorio. Descartado: NO es
memoria (5.6 GB libres, 2.1 usados), NO es paralelismo (`-j 1 --timeout 30` también cuelga).
Las reglas custom (`argus-shell-from-constructed-string`, `argus-cypher-string-concat`) están
VALIDADAS funcionalmente sobre ficheros sueltos (4 hallazgos `system()`/`popen()` en
`ipset_wrapper.cpp`, líneas 97/199/450/529). `audit-taint` queda EN CUARENTENA — no apto como
gate CI hasta resolver. Pendiente investigar: exclusión `--exclude='*.pb.cc'` (protobuf
generado, sospechoso), `--max-memory`, o escanear con el pipeline parado.
Pendiente asociado (aplicar JUNTO con el fix del cuelgue): migrar la provisión de semgrep a
pipx en el Vagrantfile (`sudo -u vagrant pipx install semgrep`) + rutas absolutas
`/home/vagrant/.local/bin/semgrep` en las 3 invocaciones de `audit.mk` + `--metrics off`.
**Test de cierre:** semgrep recorre el árbol C++ del firewall sin colgarse, con las reglas
custom disparando los hallazgos conocidos. `audit-taint` sale de cuarentena. Provisión pipx
fijada en el Vagrantfile.
**Estimación:** 1 sesión (investigación + provisión).

### DEBT-SEMGREP-DEPS-001 — Conflicto urllib3 al instalar semgrep por pip (CERRADA DAY 181)
**Severidad:** 🟢 P2
**Estado:** ✅ CERRADA — DAY 181
**Componente:** provisión Python del guest (Vagrantfile)
`semgrep` instalado por `pip --break-system-packages` quedaba roto: conflicto IRRESOLUBLE de
`urllib3` (`requests 2.28.1` exige `<2`, `semgrep 1.165.0` exige `~=2.0` — mutuamente
excluyentes en el Python del guest). Solución: aislar `semgrep` con **pipx**
(`pipx install semgrep` → `/home/vagrant/.local/bin/semgrep` arranca limpio, sin warnings).
Refina la convención de provisión: librerías importadas (xgboost/pandas/jinja2) →
`--break-system-packages`; apps CLI aisladas (semgrep) → pipx. **Nota:** el cableado de la
provisión pipx en el Vagrantfile se aplica junto al fix de DEBT-SEMGREP-CPP-HANG-001 (probado
a mano en el guest, pendiente de fijar en el fichero).
**Test de cierre:** ✅ `pipx install semgrep` → `semgrep --version` limpio sin conflicto urllib3.

## 🆕 Entradas DAY 179 — Consumidor F1 del bronce → grafo (IGraphSink + loop)

> Origen: sesión DAY 179. Frente de CÓDIGO (no diseño — §10.1 cerrado DAY 178).
> El `correlation-engine` deja de ser scaffold: nace el consumidor F1 (aRGus únicamente)
> que lee bronce `correlation_v1`, valida HMAC, calcula `flow_uid` server-side y materializa
> `:NetworkFlow + :Alert` vía la interfaz `IGraphSink`. Backend de hoy: `LoggingGraphSink`
> (Cypher a log). Backend de mañana: Kuzu embebido (misma interfaz, sustitución de una clase).
> Suricata/Zeek/Wazuh = F2/F3, deliberadamente fuera de hoy (el contrato unificado no necesita
> reader por sensor: la diferencia vive en el productor, no en el consumidor).
>
> **Cerrado E2E (verde):** `IGraphSink` (interfaz Cypher) + `LoggingGraphSink` (Cypher completo
> por write + contador agregado en `flush()`) + loop `one-shot`/`--follow` en `main.cpp`
> (file_watch tail-poll → `parse_and_verify` → `compute_flow_uid` → `sink.write`) + binario
> `correlation_engine_bin` linkado contra `libntp_utils.a` vía `find_library`. NTP gate (ADR-046 P0)
> intacto delante del loop. Clave HMAC por env `ARGUS_BRONZE_HMAC_KEY_HEX` (lado lector de
> DEBT-BRONZE-KEY-PROVISIONING-001). Invariante de Mistral confirmada por test: fila corrupta/
> HMAC-malo descartada ANTES del sink (3 válidas pasan, corrupta + tampered no llegan).
>
> **Tests (3/3 verde):** `test_flow_uid` ✅ · `test_correlation_reader` ✅ · `test_graph_sink_loop` ✅
> (caso A: MockGraphSink valida descarte; caso B: LoggingGraphSink valida formación de Cypher).
>
> **Lección de build DAY 179:** `add_subdirectory(../common)` para traer el target `ntp_utils`
> contamina el `ctest` del engine — arrastra el `enable_testing()` del common y registra sus
> 13 tests como "Not Run". Solución correcta: `find_library(NTP_UTILS_LIB)` sobre la `.a` ya
> instalada por el build de common. No re-introducir `add_subdirectory` para libs externas.

### DEBT-FLOWUID-SEQ-COLLISION-001 — seq_in_window fijo a 0 en el loop del engine
**Severidad:** 🟢 P2 — no bloqueante
**Estado:** ABIERTO — DAY 179
**Componente:** `correlation-engine/src/main.cpp` (loop consumidor) + `flow_uid.hpp`
El loop F1 llama `compute_flow_uid(node_id, community_id, window)` dejando `seq_in_window=0`
(default). Dos flujos distintos con el mismo `(node_id, community_id, flow_start_window)` en
micros colisionarían el `flow_uid`. El parámetro `seq_in_window` existe en la firma justo para
esto (ADR-052 v3.2: transportado como INPUT del vector), pero quién lo asigna server-side
(¿contador por ventana en el engine? ¿transportado desde el sensor?) no está decidido. En F1
con un solo sensor y ventana en micros la probabilidad es baja, pero es deuda real de unicidad.
**Test de cierre:** dos flujos misma `(node_id, community_id, window)` con `seq` distinto →
`flow_uid` distinto. Mecanismo de asignación de `seq` server-side definido y testeado.
**Estimación:** 1 sesión (depende de decisión de diseño sobre origen del `seq`).

### DEBT-TEST-COL17-CONTRACT-DRIFT-001 — fixture del reader usa "4" donde producción escribe el símbolo
**Severidad:** 🟢 P2 — no bloqueante (test compila y pasa; valida un valor que producción no genera)
**Estado:** ABIERTO — DAY 179 (destapada al añadir el binario del engine al build)
**Componente:** `correlation-engine/tests/test_correlation_reader.cpp`
La col 17 (`authoritative_source`) del contrato `correlation_v1` es string simbólico
(`DetectorSource_Name()`: `DETECTOR_SOURCE_CONSENSUS`, etc. — decidido Consejo DAY 175 Q2,
escrito por el writer real). El fixture del test (`BODY`) pone `"4"` (entero-como-string) y la
aserción comparaba contra el int `4` → no compilaba bajo C++20 (`EXPECT_EQ(string, int)`).
Fix DAY 179: aserción alineada a string `"4"` para desbloquear compilación, SIN tocar el
contrato. Pero el fixture sigue divergente de producción: usa `"4"` donde el ml-detector escribe
el símbolo. El roundtrip de parseo pasa (string libre), pero el test no ejercita el valor real.
**Test de cierre:** `BODY` del fixture usa el símbolo `DETECTOR_SOURCE_*` que produce el writer;
aserción comparada contra ese símbolo. Alinear cuando se toque el enum `DetectorSource`.
**Estimación:** 0.5 sesión (junto a cualquier cambio del enum `DetectorSource`).

### DEBT-ENGINE-INOTIFY-001 — file_watch por tail-poll en vez de inotify
**Severidad:** ⚪ P3 — refinamiento, no bloqueante
**Estado:** ABIERTO — DAY 179
**Componente:** `correlation-engine/src/main.cpp` (modo `--follow`)
El modo daemon (`--follow`) usa tail-poll con `std::ifstream` + `sleep 1s` + `in.clear()` para
releer la cola (append no-atómico del writer). Suficiente y portable para cerrar E2E F1, pero a
volumen alto un `inotify` (IN_MODIFY) reduciría latencia y CPU ociosa. Refinamiento posterior si
el volumen lo justifica.
**Test de cierre:** modo `--follow` con inotify procesa filas nuevas con latencia < poll actual;
sin busy-wait. Regresión cero en one-shot.
**Estimación:** 1 sesión post-FEDER (si el volumen lo pide).

### DEBT-DOC-FLOWUID-NEO4J-KUZU-001 — comentarios de flow_uid.hpp dicen "Neo4j", el backend es Kuzu
**Severidad:** ⚪ P3 — higiene documental, sin impacto en código
**Estado:** ABIERTO — DAY 179
**Componente:** `correlation-engine/include/correlation_engine/flow_uid.hpp` (comentarios)
La cabecera de `flow_uid.hpp` dice "se calcula EN EL ENGINE al insertar nodos en Neo4j" y "los
Parquet de cada componente" — deriva de cuando Neo4j era el target (ADR-052), antes de adoptar
Kuzu embebido tras `IGraphSink`. `flow_uid` no toca ningún backend (solo computa el hash), así
que es deriva de documentación, no de código. Alinear los comentarios a Kuzu/`IGraphSink`.
**Test de cierre:** `grep -i neo4j flow_uid.hpp` = 0 (o nota explícita de equivalencia histórica).
**Estimación:** 5 minutos (junto a cualquier commit de docs del engine).

## 🆕 Entradas DAY 177 — Bronce en forma final + injectors sellados (ADR-055 v1)

> Origen: sesión DAY 177. Cierre del camino A/B de DAY 176 + reencuadre de ROWGAP.
> Orden B-vs-A resuelto MIDIENDO (`test_correlation_roundtrip` es injector-independiente):
> **B primero**. Decisiones alimentan **ADR-055 v1 → RATIFICADA con enmiendas de fidelidad (DAY 178)**.
> Confirmación 8/8 en lo sustantivo. Enmiendas: (a) DELIVERY-METRIC P2→P1; (b) objeción formal de
> Kimi a la anulación de Q1, aceptada bajo protesta con su condición (P1) satisfecha; (c) Q4 se
> mantiene 7/8 — Kimi sostiene que el voto de Claude fue 'no' desde el origen (→8/8), no verificable
> contra el acta original; la decisión (no abrir deuda) es idéntica en ambas lecturas.
>
> **Q1** (entrega) → sin mayoría 3/3/2; **arbitraje Alonso → solo instrumento** (el suplantador
> no debe ser más fiable que el sniffer que imita; ADR-055 §0). **Q2** (realismo) → dos perillas
> + semilla fija (8/8). **Q3** → ADR-055 absorbe todo (8/8). **Q4** → fix de proto NO es deuda,
> es "completar A" (7/8). **Q5** → preservar divergencia, "no aplanar" en gold (8/8).
>
> **Sellos E2E (tráfico real):** col 17 simbólica en bronce (150 ML_PRIORITY + 9 DIVERGENCE) ·
> node_id `synth-node-00` (102 filas) · community_id 0%→100% (159/159 `1:...=`).
>
> **Nota de numeración:** ADR-053 RESERVADO · ADR-054 PENDIENTE · ADR-055 = injectors/golden/entrega.

### DEBT-INJECTOR-DELIVERY-METRIC-001 — Instrumento diff de conjuntos {enviados}/{escritos}
**Severidad:** 🟡 P1 — aditivo, no toca comportamiento; sin él el modo `deterministic` no es determinista (100–102 filas)
**Estado:** ABIERTO — DAY 178 (ADR-055 §3.3, elevado de P2 a P1 por objeción de fidelidad de Kimi, avalada por Mistral) · reemplaza el "fix" de ROWGAP
El injector usa `send(dontwait)` igual que el sniffer real (fidelidad, ADR-055 §0). NO se
añade maquinaria de entrega (a/b/c rechazadas). En su lugar, instrumentar la medida honesta:
comparar el conjunto de `event_id` enviados (log del injector) con el conjunto escrito en
bronce. Separa pérdidas de reenvíos sin ambigüedad — mismo gesto con el que se detectaron los
gaps de features.
**Test de cierre:** corrida sintética → `{enviados} \ {escritos}` reportado; pérdida y reenvío
distinguibles. Aserto opcional de CI cuando el modo determinista lo exija.
**Estimación:** 1 sesión.

### DEBT-INJECTOR-PROTO-MIX-001 — Modo realistic con semilla fija (cobertura del discard path)
**Severidad:** 🟢 P2 — no bloqueante
**Estado:** ABIERTO — DAY 177 (ADR-055 §3.2, Consejo Q2 8/8)
Hoy el benigno fuerza 100% TCP/UDP (determinista, bueno para CI) pero deja sin ejercitar el
camino `compute_community_id() == nullopt → descarte`. Añadir modo `realistic` con semilla fija:
fracción fija (~5%, p.ej. 5 ICMP de 100) de protocolos sin puertos, mismos `event_id` en cada
corrida. Aserción: esos `event_id` NO aparecen en bronce. `{escritos} == {inyectados} \ {sin puertos}`.
Default `deterministic` para no romper CI.
**Test de cierre:** modo realistic → ICMP de semilla fija ausentes en bronce; conteo exacto verificable.
**Estimación:** 1 sesión.

### Fix proto benigno (DAY 177) — NO es deuda, es "completar A"
El injector benigno ponía `protocol_number = rand_uint(1,255)` (~99% no-TCP/UDP →
`compute_community_id() nullopt` → bronce a 0 filas), y además `protocol_number` y
`protocol_name` no concordaban. Fix: coin flip `use_tcp` gobierna ambos. Es un bug de
implementación corregido en el mismo ciclo, no deuda arquitectónica (Consejo Q4 7/8 + Alonso).
Trazabilidad: comentario `DAY 177 (A)` en `tools/synthetic_sniffer_injector.cpp` + cita en el MR.

## 🆕 Entradas DAY 176 — Deudas del cableado de injectors + ADR-055

> Origen: sesión DAY 176 (injectors sintéticos + community_id). Decisiones del Consejo
> de Sabios (8/8) destinadas a **ADR-055** (pendiente de redacción). Voto dividido en Q3
> (ChatGPT 1 vs 7) resuelto por "medir, no votar".
>
> **Q1** → node_id sintético `synth-node-00` (isomorfo). **Q2** → perseguir el gap con
> todos los métodos. **Q3** → medir el golden antes de decidir el orden B-vs-A. **Q4** →
> estrés no bloqueante. **Q5** → extraer la lib como prerrequisito de los adaptadores.
>
> **Nota de numeración:** ADR-053 RESERVADO (JA3/JA4 + TLS profunda + anomalía L3/BGP),
> ADR-054 PENDIENTE (modelo de confianza bronce multi-nodo Ed25519/HMAC). Estas decisiones
> toman **ADR-055**. Verificado contra el BACKLOG antes de asignar.

### DEBT-INJECTOR-NODEID-001 — node_id vacío en injector → flow_uid degenerado
**Severidad:** 🔴 P0 — Alta
**Estado:** ✅ CERRADO — DAY 177 (synth-node-00 verificado E2E: 102 filas en bronce). Diseño en ADR-055 §3.1.
**Componente:** `tools/synthetic_sniffer_injector.cpp` + resto de injectors
El injector deja `node_id` (col 3 del contrato `correlation_v1`) vacío. Como
`flow_uid = hash(node_id ‖ community_id ‖ flow_start_window)`, un `node_id` vacío
degenera el `flow_uid` (identidad no canónica / colisión). Fix: poblar `node_id`
sintético por eje de modo — isomorfo realista → `synth-node-00`; mock
auto-identificable → `synth:node:<id>`. Decisión Alonso/Consejo Q1: el isomorfo usa
`synth-node-00`.
**Test de cierre:** injector isomorfo → `node_id=synth-node-00`, `flow_uid` no
degenerado. Injector mock → `node_id` reconocible como sintético (`synth:node:<id>`),
descartado por el correlation-engine antes de Kuzu.
**Estimación:** 0.5–1 sesión.

### DEBT-INJECTOR-ROWGAP-001 — gap ~8 de 50 filas (no es community_id)
**Severidad:** 🟡 P1 — bloqueante para conteo exacto en CI
**Estado:** ✅ REENCUADRADA y CERRADA como característica — DAY 177. No es pérdida de filas: `send(dontwait)` reproduce la entrega no-garantizada de ZMQ PUSH (síntoma bidireccional: pierde Y reenvía). Se INSTRUMENTA (DEBT-INJECTOR-DELIVERY-METRIC-001), no se corrige. Arbitraje Q1 / ADR-055 §3.3.
**Componente:** `tools/synthetic_sniffer_injector.cpp` + `CorrelationWriter` (ml-detector)
Con `--attack` aparece un gap de ~8 filas de 50; descartado que sea por `community_id`.
Sospechosos: `dontwait` (no determinista — política NDR de no bloquear el loop de
captura) o el threshold del `CorrelationWriter` (determinista). Consejo Q2: perseguir el
gap con todos los métodos disponibles. Bloqueante para conteo exacto en CI (un bronce
determinista exige N inyectadas → N filas).
**Test de cierre:** inyectar N filas → exactamente N filas en bronce, reproducible en
repeticiones. Causa raíz del gap identificada y documentada.
**Estimación:** 1 sesión (investigación + fix).

### DEBT-LIB-001 — extraer flow/community_id a libs/flow-identity/
**Severidad:** 🟡 P1 — prerrequisito de adaptadores Suricata/Zeek
**Estado:** ABIERTO — DAY 176 (Consejo 8/8, Q5)
**Componente:** `sniffer/src/flow/community_id*` → `libs/flow-identity/`
Extraer el cálculo de `community_id` (hoy en el sniffer) a una librería reutilizable
`libs/flow-identity/`. Refactor mecánico (no cambia el algoritmo). Prerrequisito de los
adaptadores Suricata/Zeek/Wazuh, que necesitan `compute_community_id` sin arrastrar el
sniffer entero.
**Test de cierre:** sniffer y banco de adaptadores enlazan `libs/flow-identity/`;
`community_id` idéntico byte a byte al oráculo `pycommunityid` (sin regresión).
**Estimación:** 1 sesión (refactor mecánico).

### DEBT-STRESS-BRONZE-001 — prueba de estrés del CorrelationWriter
**Severidad:** 🟢 P2 — pre-merge, no bloqueante
**Estado:** ABIERTO — DAY 176 (Consejo 8/8, Q4)
**Componente:** `ml-detector/tests/` — `CorrelationWriter`
Prueba de estrés del `CorrelationWriter`: 10 threads × 10.000 escrituras con asserts de
(1) conteo exacto de filas, (2) 18 comas por fila (19 columnas del contrato
`correlation_v1`), (3) HMAC válido en cada fila. Pre-merge, no bloqueante (Consejo Q4).
**Test de cierre:** 10×10K filas → conteo exacto, cada fila con 18 comas, todas validan
HMAC en tiempo constante.
**Estimación:** 1 sesión.


## ✅ CERRADO DAY 175 — Zona bronce correlation_v1 cableada + verificada E2E

### Bronce correlation_v1 — writer CABLEADO en ml-detector (4 pasos verdes)
- **Status:** ✅ COMPLETADO DAY 175 — rama `feature/day175-bronze-wiring`
- **Hito del día:** el `CorrelationWriter` (productor, ml-detector) deja de estar
  suelto. Cadena completa demostrada con datos REALES:
  sniffer eBPF → community_id → ZMQ → ml-detector → bronce → reader valida.
- **Paso 1 — CMake:** `correlation_writer.cpp` dado de alta en SOURCES del
  ml-detector (lista explícita, no GLOB). OpenSSL ya linkado por `CsvEventWriter`.
- **Paso 2 — Hook punto único:** `correlation_writer_` construido en `zmq_handler`
  junto a `csv_writer_`, reutilizando el MISMO `hmac_key_hex_` (cero divergencia de
  clave por construcción). `write_record()` cableado ANTES de la bifurcación
  rag/no-rag — evita el "bug de los dos caminos". Filtro:
  `if (correlation_writer_ && !community_id().empty())`.
- **Paso 3 — Round-trip unitario (prueba de oro):** `test_correlation_roundtrip`
  en `ml-detector/tests/integration/`. Escribe un `NetworkSecurityEvent` con el
  `CorrelationWriter` REAL, relee la última línea y la pasa al `parse_and_verify`
  REAL del correlation-engine. Verifica 18 campos + HMAC. El test vive en
  ml-detector (que ya linka protobuf/OpenSSL) e incluye el reader del engine, NO al
  revés — el correlation-engine se mantiene limpio de protobuf. Gateado contra
  rebuild limpio (`make ml-detector && make test-components`). PASSED.
- **Paso 4 — Pipeline vivo:** replay de `smallFlows.pcap` (14.261 paquetes, 1.209
  flujos) por la interfaz del cliente. **3.712 filas reales** en
  `/vagrant/logs/correlation/argus/2026-06-05.csv`, todas con `community_id`
  poblado por el sniffer eBPF (formato `1:wKZ...=`). Sello final: una fila REAL
  validada por el `parse_and_verify` del engine con la clave de PRODUCCIÓN de etcd.

### Lección DAY 175 — la trampa del provisioning de clave
- El round-trip unitario (paso 3) era necesario pero NO suficiente: validaba
  writer↔reader con una clave de test compartida por construcción, lo que ocultaba
  el problema de *provisioning*. La clave HMAC del ml-detector NO es `seed.hex`
  sino la servida por etcd en `/secrets/ml-detector` (campo `key`). Validar una
  fila real con `seed.hex` fue RECHAZADO (bien rechazado); con la clave de etcd,
  VALIDÓ. Lección: el consumidor en producción debe pedir la clave a
  `/secrets/<componente>` de etcd, igual que el ml-detector. → DEBT-BRONZE-KEY-PROVISIONING-001.

### REGLA PERMANENTE nueva DAY 175
- **REGLA PERMANENTE (DAY 175):** Construir SIEMPRE vía target del Makefile raíz
  (`make ml-detector`, etc.), NUNCA `cmake -S . -B build` directo. El target corre
  la dependencia `proto` (regenera y distribuye `network_security.pb.h` fresco a
  `build-debug/proto/`) y aplica los flags `-Werror` desde el Makefile (fuente
  única de verdad). Un `cmake` directo puede compilar contra un `.pb.h` RANCIO y
  romper de forma confusa (incidente DAY 175: `NetworkFeatures has no member
  community_id` con proto stale).

### INVARIANTE confirmado DAY 175 — community_id en TODAS las variantes del sniffer
- `community_id` es el punto de unión con Suricata/Zeek (y futuro Wazuh). TODAS las
  variantes del sniffer (x86/ARM, eBPF/libpcap, special/plain) DEBEN poblarlo.
  Confirmado por grep: solo el sniffer real lo puebla hoy (`ring_consumer.cpp` para
  eBPF, `main_libpcap.cpp` para libpcap). Los injectors sintéticos NO lo rellenan
  todavía → los tests sintéticos no ejercitan el bronce. → tarea DAY 176.

### Council of Sages DAY 175 — decisiones (8/8 respondieron)
- **Q1 — Orden de batalla: injectors PRIMERO (unánime 8/8).** Sin injectors que
  pueblen community_id no hay bronce determinista en CI (pcap+eBPF es caro y no
  determinista). Decisión Alonso: implementar AMBOS modos de injector — isomorfo
  realista (reusa el algoritmo del sniffer real, `compute_community_id`) Y mock
  auto-identificable (estilo `synth:test:hash`, no se confunde con tráfico real).
- **Q2 — authoritative_source (col 17): cambiar a STRING simbólico.** El statu quo
  (int crudo con mapeo implícito en el reader) fue rechazado por consenso. Decisión
  Alonso: escribir el nombre simbólico (`ML_PRIORITY`, etc.) vía `DetectorSource_Name()`.
  Argumento clínico (Qwen): Parquet aplica dictionary-encoding nativo aguas arriba,
  así que el ahorro de tamaño del int es ~nulo tras compresión; gana la estabilidad
  de contrato frente a la evolución del enum en el .proto. Es el momento más barato
  de la historia del proyecto para el cambio (primer día con bronce real).
- **Q3 — Modelo de confianza a escala: abrir ADR.** HMAC simétrico vale intra-nodo,
  pero no escala a N sensores → Kuzu central (gestión de N claves + sin no-repudio).
  Todos apuntan a Ed25519 (ya en uso para plugins, ADR-025). Matiz de Kimi: Ed25519
  por-fila es lento a volumen → esquema jerárquico (Ed25519 firma una clave de sesión
  HMAC de corta vida; HMAC valida el volumen de filas). → ADR-054 (ver abajo).

### DEBT-BRONZE-KEY-PROVISIONING-001 — Clave HMAC del bronce desde etcd /secrets
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 175
**Componente:** `correlation-engine` (lado consumidor) + `ml-detector` (productor)
La clave HMAC del bronce NO es `seed.hex` — es la servida por etcd en
`/secrets/<componente>` (campo `key`). El writer (ml-detector) ya la obtiene así.
Cuando el correlation-engine consuma bronce en producción (file_watch → Avro), su
arranque DEBE pedir la clave a etcd `/secrets/<componente>` EXACTAMENTE igual,
no leerla de `seed.hex`. Descubierto DAY 175 al validar una fila real: `seed.hex`
fue rechazado, la clave de etcd validó. Si esto se descubre con el lado Kuzu y
miles de filas "que no validan", es un incidente de medianoche.
**Test de cierre:** el consumidor obtiene la clave del mecanismo real de
provisioning (etcd `/secrets/<componente>`) y valida una fila real escrita por el
ml-detector. Validar con `seed.hex` → RECHAZO esperado.
**Estimación:** 1 sesión (junto al file_watch del consumidor).

### DEBT-BRONZE-PROVISIONING-E2E-001 — Test de provisioning real (no clave hardcodeada)
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 175 (propuesta ChatGPT + refinamiento Qwen — Consejo 8/8)
**Componente:** `ml-detector/tests/integration/test_correlation_roundtrip.cpp`
El round-trip actual usa una clave de test compartida por construcción (`KEY_HEX`
hardcodeada en ambos lados), lo que VALIDA el contrato pero OCULTA fallos de
provisioning. Modificar el test para que la clave venga de una variable de entorno
o de un mock de etcd que AMBOS lados (writer y reader) consulten — validando así el
*mecanismo de obtención de la confianza*, no solo el contrato de datos. El fallo
real de DAY 175 pertenecía al provisioning, no al contrato de bronce; merece su
propio test.
**Test de cierre:** writer y reader obtienen la misma clave del mismo mecanismo
real (env-var o mock etcd). Divergencia de clave entre lados → fila rechazada.
**Estimación:** 1 sesión.

### Tarea DAY 176 — Injectors sintéticos pueblan community_id (ambos modos)
**Severidad:** 🟡 P1 — desbloquea bronce determinista en CI
**Estado:** ABIERTO — DAY 175 (Consejo 8/8, Q1)
**Componente:** `tools/synthetic_sniffer_injector.cpp` (primero) + resto de injectors
Hoy solo el sniffer real puebla `community_id`; los injectors sintéticos lo dejan
vacío y el hook del bronce los descarta → los E2E sintéticos NO ejercitan el bronce.
Implementar AMBOS modos (decisión Alonso): (1) **isomorfo realista** — calcula el
community_id con la MISMA función que el sniffer real (`compute_community_id`), no
reimplementación, para que el bronce de CI sea byte a byte como el de producción;
(2) **mock auto-identificable** — formato distinguible (estilo `synth:test:hash`)
para no contaminar análisis con tráfico falso. Empezar por `synthetic_sniffer_injector`
(alimenta el camino que hoy ejercita el bronce).
**Test de cierre:** injector isomorfo → bronce de CI con community_id idéntico al de
producción para la misma 5-tupla. Injector mock → community_id reconocible como
sintético, descartado por el correlation-engine antes de Kuzu.
**Estimación:** 1-2 sesiones.

### Cambio DAY 176 — authoritative_source (col 17) a string simbólico
**Severidad:** 🟡 P1 — contrato correlation_v1
**Estado:** ABIERTO — DAY 175 (Consejo, Q2; decisión Alonso)
**Componente:** `ml-detector/src/correlation_writer.cpp` + `correlation-engine` reader
La columna 17 del contrato `correlation_v1` pasa de int crudo (`static_cast<int>`
del enum `DetectorSource`) a nombre simbólico (`DetectorSource_Name()`:
`ML_PRIORITY`, `DIVERGENCE`, etc.). El reader (`correlation_record.hpp`) se adapta a
leer string. Motivo: bronce auto-descriptivo, estable frente a reordenación/inserción
de valores del enum en el .proto; coste de tamaño irrelevante (dictionary-encoding en
Parquet aguas arriba). Es el primer día con bronce real → el momento más barato para
cambiarlo.
**Test de cierre:** writer escribe `ML_PRIORITY` en col 17; reader parsea el string;
round-trip verde. Bronce histórico migrado o re-generado (3.712 filas de DAY 175 son
de prueba, no histórico de valor).
**Estimación:** 0.5-1 sesión.

### ADR-054 — Modelo de confianza de la zona bronce a escala multi-nodo (PENDIENTE redacción)
**Estado:** ⏳ BORRADOR PENDIENTE — DAY 175 (Consejo 8/8, Q3; decisión Alonso)
**Nota de numeración:** ADR-053 ya está RESERVADO (stub DAY 173: JA3/JA4 + cadena TLS
profunda + anomalía L3/BGP). Por tanto este ADR toma el **054**. Verificado contra el
BACKLOG antes de asignar.
**Contenido a redactar:** el HMAC simétrico por-componente vale para integridad
intra-nodo (detectar fila corrupta/truncada por append no-atómico), pero NO escala a
la arquitectura medallion multi-nodo (N sensores → Kuzu central): obliga a que el
central conozca N claves simétricas (superficie de ataque enorme; comprometer el
central permite FALSIFICAR bronce de cualquier sensor) o a un llavero de N claves
(pesadilla de rotación), y no da no-repudio. Explorar Ed25519 (ya en uso para plugins,
ADR-025) JUNTO CON o EN VEZ DE HMAC. **Eje de decisión central (preocupación Alonso):**
coste CPU/RAM del servidor central validando fila por fila con Ed25519 sobre
cientos/miles de ficheros bronce. Opción jerárquica de Kimi sobre la mesa desde el
día uno: Ed25519 firma una clave de sesión HMAC de corta vida (no-repudio +
rotación granular del asimétrico) y el HMAC valida el volumen de filas (velocidad del
simétrico). Flujo: borrador → Consejo → aprobación → implementación, ANTES de escribir
el lado consumidor cross-nodo.



## ✅ RATIFICADO DAY 173 — ADR-052 v3.2 (Consejo 8/8) + DEBTs de identidad de flujo

### ADR-052 v3.2 — Multi-node Flow Identity & Host↔Net Correlation — RATIFICADA Y CERRADA
- **Status:** ✅ RATIFICADA 8/8 DAY 173 — confirmación de fidelidad sin reservas, sin 3ª deliberación.
- **Evolución:** v1→v2 (misión §0, Q1–Q7, node_id) → v3 (bug N1 `node_id ≠ SHA256(pubkey)`, `seq_in_window` transportado, WAL externo, hash anclado a libsodium, event time, TCP/TLS dentro por anulación de árbitro) → v3.1 (4 auto-correcciones C1–C4) → **v3.2** (3 retoques de cierre R1–R3).
- **Principio ordenador (§0):** *"El grafo no es el producto. El producto es el corpus."* Neo4j fabrica el corpus de entrenamiento de modelos ensemble plugin firmados. Suricata/Zeek/Wazuh = testigos/oráculos/corroboradores (maestros del modelo), NUNCA activadores del firewall (3-paradigmas F1 Suricata=0.000/Zeek=0.042/aRGus=0.9985 + soberanía ENS/NIS2/GDPR). Invariante: retención + integridad de etiqueta ganan sobre correlación-online.
- **Decisión núcleo:** `flow_uid = base64(BLAKE2b(node_id ‖ 0x00 ‖ community_id ‖ 0x00 ‖ uint64_be(flow_start_window) [‖ 0x00 ‖ uint32_be(seq_in_window)]))`. `H = BLAKE2b` (`crypto_generichash`, libsodium 1.0.19, fijado documentalmente además del invariante "lo que dé la libsodium congelada"). `node_id` = string legible declarado en inventario firmado, NO derivado del keypair efímero. `community_id` = clave de correlación, nunca identidad (recicla 5-tupla, colisiona multi-nodo). `seq_in_window` transportado en el evento Protobuf (no recomputado offline). `sensor_native_flow_id` = propiedad de trazabilidad, nunca componente del hash.
- **Correlación host↔red:** doble arista (flujo↔flujo determinista por community_id; host↔flujo por `agent_id` canónico + ventana temporal asimétrica en EVENT TIME con watermark, Red→Host 5s / Host→Red 30s). NAT: menú de mecanismos con anotación obligatoria de método+confianza; conflicto → `CONFLICT_NAT`, peso de muestra penalizado en ADR-040.
- **Anulaciones de árbitro (Alonso):** (1) función de hash anclada a libsodium congelada §3.1.1; (2) señales TCP/TLS de host dentro de ADR-052 §3.11 — TCP ligero (RST/seqnum) entra; mismatch TLS acotado a destinos gestionados con cert-expectation store. Límite §3.4.1: con host comprometido toda la telemetría de host miente → vector A indetectable sin fuente out-of-band. Cobertura L7 asimétrica (R1): limitada al perímetro gestionado hasta cerrar `DEBT-CERT-EXPECTATION-STORE-001`.
- **Entregables:** `ADR-052_v3.2.md` (ratificada) + cadena v3.1/v3/v2 + síntesis de deliberación.
- **Desbloquea:** `DEBT-NEO4J-FLOW-KEY-001` (P0 esquema) y el diseño del correlation-engine.

### ADR-053 — JA3/JA4, cadena TLS profunda, anomalía de ruta L3/BGP (STUB)
- **Status:** ⏳ STUB NUEVO — DAY 173. Diferido conscientemente desde ADR-052 para evitar scope creep.
- **Contenido a redactar:** fingerprinting JA3/JA4, validación de cadena TLS profunda (más allá del cert-expectation store del perímetro gestionado), detección de anomalía de ruta L3/BGP (BGP hijack). Flujo: borrador → Consejo → aprobación.

### DEBT-NODEID-CRYPTO-IDENTITY-001 — node_id como string declarado (REESCRITA)
**Severidad:** 🔴 P0 — desbloquea Neo4j
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 C1)
**Componente:** inventario firmado (ADR-046 §3.9) + sniffer + correlation-engine
`node_id` NO puede derivarse del keypair Ed25519 (se regenera en cada `vagrant destroy+up` → rompería la identidad de corpus). `node_id` = string canónico legible declarado en inventario firmado (ej. `argus-sensor-gw-lan-01`), estable a años vista, auditable en forense. El keypair firma los eventos (autenticidad, ADR-027); el inventario firmado protege la integridad del `node_id`. Dos líneas de defensa distintas que no deben confundirse (R3).
**Test de cierre:** `flow_uid` idéntico antes/después de `vagrant destroy+up` con el mismo `node_id` declarado. `node_id` no presente en inventario → rechazo.
**Estimación:** 1 sesión.

### DEBT-FLOWUID-CANONICAL-ENCODING-001 — codificación canónica flow_uid + paridad
**Severidad:** 🔴 P0 — desbloquea Neo4j
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2)
**Componente:** sniffer (C++) + correlation-engine (Python) + common
Implementar `flow_uid = base64(BLAKE2b(node_id ‖ 0x00 ‖ community_id ‖ 0x00 ‖ uint64_be(flow_start_window) [‖ 0x00 ‖ uint32_be(seq_in_window)]))` con `crypto_generichash` (libsodium 1.0.19). `node_id` entra como string canónico no derivado; `seq_in_window` es INPUT del vector (transportado en el evento, no recomputado offline). Test de paridad cross-implementación C++/Python sobre la MISMA versión de libsodium (mismo patrón que `pycommunityid`).
**Test de cierre:** C++ y Python producen `flow_uid` idéntico sobre el vector + verifican misma versión de libsodium. Caso dos-sensores misma 5-tupla → `flow_uid` distinto por `node_id` distinto.
**Estimación:** 1-2 sesiones.

### DEBT-SENSOR-COVERAGE-MAP-001 — Mapa de cobertura sensor↔segmento
**Severidad:** 🟡 P1 — prerrequisito de orphan_rate / IPW
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §3.8)
**Componente:** orquestador (Vagrant/Ansible) + cache declarativa (Redis/etcd)
Tabla/cache declarativa sensor↔segmento, DECLARADA (no auto-descubierta), versionada y timestampeada, fuente = orquestador. Validación por beacons. Sin este mapa, `community_id.orphan_rate` e IPW son ruido (no se sabe cuántos testigos se ESPERABAN por flujo: `expected_witnesses`).
**Test de cierre:** `expected_witnesses` por flujo calculable desde el mapa. Beacon de validación detecta deriva mapa↔realidad.
**Estimación:** 1-2 sesiones.

### DEBT-LABEL-WAL-001 — WAL externo append-only con hash-chain
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §3.7, C4)
**Componente:** correlation-engine + etcd HA (ADR-048)
WAL externo append-only con hash-chain (`prev_hash = H(entrada_{i-1})`) como fuente de no-repudio del etiquetado; Neo4j = vista materializada. Verificación periódica de la cadena. Dos detecciones independientes: cadena rota (manipulación WAL) vs divergencia grafo↔WAL (manipulación Neo4j). Provenance en 2 campos ortogonales que nunca se colapsan: `provenance_suspected` (heurística runtime) vs `provenance_ground_truth` (manifiesto MITRE); su delta = métrica honesta precision/recall. Eje separado del enum congelado de `acceptance_criteria.md` (DROP/CONFIG/POLICY/BUG/UNKNOWN).
**Test de cierre:** manipular una entrada del WAL → cadena rota detectada. Divergir Neo4j del WAL → divergencia detectada. `provenance_suspected` y `provenance_ground_truth` nunca colapsados.
**Estimación:** 2 sesiones (depende de ADR-048 etcd HA).

### DEBT-ARGUSPP-ARP-MONITOR-001 — ARP/NDP como nodo de estado de primera clase
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §3.9)
**Componente:** sniffer / host plane
ARP/NDP modelado como nodo de estado (`:IpMacBinding` con `valid_from`/`valid_to`), re-binding = señal (vector A / MITM L2). NO volcado de paquetes. Línea de defensa L2 del vector A (no sujeta a la limitación L7 asimétrica de §3.4).
**Test de cierre:** re-binding IP↔MAC anómalo → `:IpMacBinding` con `valid_to` + señal. ARP gratuito legítimo no genera falso positivo.
**Estimación:** 1-2 sesiones.

### DEBT-ARGUSPP-HOST-TCP-001 — Señales TCP de host (RST/seqnum)
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §3.11a, anulación de árbitro)
**Componente:** host plane (osquery / Wazuh ligero)
Señales TCP ligeras de host (RST inesperados, saltos de seqnum del kernel) como ganchos del vector A ampliado. Límite documentado §3.4.1: con host comprometido toda la telemetría de host miente → vector A indetectable sin fuente out-of-band.
**Test de cierre:** RST/seqnum anómalo bajo supuesto de host sano → `:HostAnomaly` TCP. Host comprometido documentado como límite, no como cobertura.
**Estimación:** 1-2 sesiones.

### DEBT-CERT-EXPECTATION-STORE-001 — Cert-expectation store (mismatch TLS)
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 C2/R1)
**Componente:** host plane + store declarativo
Store de expectativa de certificado para destinos gestionados; habilita la señal de mismatch TLS del vector A en L7. Sin él, la cobertura L7 del vector A está limitada al perímetro gestionado (nota de cobertura asimétrica §3.4, R1): el tráfico saliente a destinos arbitrarios — donde más MITM real ocurre — no queda cubierto en L7. L2 (ARP/NDP) y L4 (RST/seqnum) no tienen esta limitación.
**Test de cierre:** mismatch TLS en destino gestionado con expectativa declarada → señal. Destino arbitrario → sin falso positivo (no cubierto, documentado).
**Estimación:** 2 sesiones.

### DEBT-SEQWINDOW-PERSIST-001 — Persistencia de seq_in_window en el sensor
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2)
**Componente:** sniffer
Persistencia local (fsync) del contador `seq_in_window` para sobrevivir a reinicios del sensor dentro del mismo bucket temporal. Un crash justo tras computar el contador pero antes de emitir es delicado (riesgo de colisión UDP en el mismo `flow_start_window`).
**Test de cierre:** crash del sensor + restart dentro del mismo window → `seq_in_window` no reutilizado.
**Estimación:** 1 sesión.

### DEBT-ARGUSPP-OOB-MITM-001 — Fuente out-of-band para vector A con host comprometido
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §3.4.1)
**Componente:** switch (port-security / DAI / DHCP snooping) / SPAN-TAP / Canary Host
Límite fundamental §3.4.1: con host comprometido toda la telemetría de host miente → vector A indetectable sin fuente out-of-band. La fuente OOB no elimina el problema, reubica la confianza al elemento menos comprometible ("escudo, nunca espada").
**Test de cierre:** vector A con host comprometido + fuente OOB → detectable. Sin fuente OOB → documentado como indetectable por diseño.
**Estimación:** post-hardware (switch gestionable).

### DEBT-CORPUS-QUALITY-METRICS-001 — KPIs de calidad del corpus
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2 §0.1)
**Componente:** correlation-engine + pipeline ML (ADR-040)
KPIs §0.1: % flujos con `provenance_ground_truth` validado, % flujos con `witness_count ≥ 2` en segmentos de cobertura solapada, tiempo de reconstrucción de `flow_uid` desde pcap, cobertura de técnicas MITRE, balance de clases benigno/malicioso. Confianza-por-corroboración (feature, sube con testigos) y peso-de-de-duplicación (sampler, baja con testigos) SEPARADAS; el IPW real lo posee ADR-040. `trust_tier` enum en grafo, score continuo en pipeline ML (no en Neo4j). Normalizado por `expected_witnesses` del mapa de cobertura.
**Test de cierre:** KPIs calculables por sesión. Confianza y peso de de-dup nunca colapsados en un solo número.
**Estimación:** 1-2 sesiones.

### DEBT-ARCH-FLOW-OBSERVATION-001 — Separar FlowObservation de FlowIdentity
**Severidad:** ⚪ P3
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-052 v3.2)
**Componente:** modelo de datos correlation-engine + Neo4j
Distinguir formalmente `FlowObservation` (lo que un sensor concreto observó) de `FlowIdentity` (la identidad de corpus, `flow_uid`). Refactorización de modelo de datos post-FEDER.
**Test de cierre:** el modelo separa observación de identidad. Múltiples `FlowObservation` → un `FlowIdentity` vía community_id.
**Estimación:** post-FEDER.




## ✅ RATIFICADO DAY 173 — ADR-051 v2.2 (Consejo 8/8) + DEBTs de paridad de community_id

### ADR-051 v2.2 — Community ID Parity Gate & Correlation Health — RATIFICADA Y CERRADA
- **Status:** ✅ RATIFICADA v2.2 (Consejo 8/8) DAY 173 — confirmación de fidelidad, sin 3ª deliberación.
- **Título anterior (v1):** "Seed Parity Gate & Correlation Health". El identificador `DEBT-CORRELATION-SEED-GATE-001` se CONSERVA por trazabilidad pese al renombrado.
- **Recoge:** P2 del Consejo DAY 170 (gate de arranque data-plane + health-check de huérfanos).
- **Evolución:** v1 (3 preguntas abiertas) → v2 (consenso 8/8 + N-version oracle divergence) → v2.1 (3 correcciones quirúrgicas) → v2.2 (correcciones de fidelidad: reintegración binaria simétrica, ausencia≠divergencia blindada, split-brain léxico).
- **Principio:** data-plane > control-plane. El gate mide el `community_id` que cada sensor EMITE en runtime, no lo que declara la config. El cross-check E2E DAY 171/172 es su implementación de referencia.
- **Decisiones núcleo:**
  - **Community ID Parity Gate (arranque):** BLOQUEANTE fail-closed. Diagnóstico verbose obligatorio (sensor / cid esperado / cid emitido / config-hash informativo).
  - **Oracle Divergence (N-version):** sensores coinciden entre sí pero no con `pycommunityid` → ARRANCA con WARNING crítico, NO fail-closed. Fail-closed solo por disparidad ENTRE sensores. Válido por heterogeneidad de implementaciones; consenso-de-error mitigado por batería de vectores + orphan_rate, no por el oráculo.
  - **Máquinas de estado:** gate (Correlation Safe / Oracle Divergence / Correlation Broken + split-brain) y confianza del sensor (TRUSTED / DEGRADED / QUARANTINED). DEGRADED por estadística (orphan_rate); QUARANTINED por divergencia binaria confirmada. Reintegración exige re-verificación binaria, no solo orphan_rate bajo.
  - **orphan_rate per-sensor** + distinción huérfano/pendiente por wall-clock (hallazgo timestamps DAY 172). Umbrales 5%/15% = placeholder provisional, recalibrar desde baseline.
  - **Inyección sintética** en segmento monitorizado, marca identificable, descarte en el correlation-engine antes de Neo4j (sensores SÍ procesan el flujo).
  - **Despliegue por fases:** Fase 1 gate completo + health-check Suricata↔Zeek; Fase 2 +aRGus cuando cierre COUNTER-DUMP-001.
- **Riesgo conocido documentado:** latencia de detección del orphan_rate en valles de tráfico (la sonda activa diferida lo mitigaría).
- **Entregable:** `ADR-051_v2.2.md` (ratificada) + cadena v2.1/v2/v1 + síntesis de deliberación.
- **ALCANCE (crítico para el plan del mes):** diseño ratificado PARA ARCHIVAR, no mandato de implementación. De todo el ADR, solo el gate de arranque mínimo (ya hecho como cross-check DAY 171/172) está en camino crítico. El resto duerme como backlog hasta que exista correlation-engine que proteger. Lo que desbloquea el engine es `DEBT-NEO4J-FLOW-KEY-001` (de ADR-052), no este ADR.

### DEBT-CID-TEST-VECTORS-001 — Batería de vectores de referencia (fixture compartido)
**Severidad:** 🟡 P1 (camino crítico del gate)
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §3.6)
**Componente:** `tools/` + sniffer + correlation-engine
Batería V1–V4: V1 TCP IPv4 (Neris, regresión `1:IN7uqVpMWxpmuhQTowSQB2XEe0E=`), V2 UDP IPv4 (mDNS), V3 TCP IPv6, V4 dirección invertida (canonicidad, verificar POR PROTOCOLO). Un único flujo TCP/IPv4 deja pasar bugs IPv6/canonicalización. **Fixture COMPARTIDO con `DEBT-FLOWUID-CANONICAL-ENCODING-001`** — no duplicar.
**Test de cierre:** los N sensores emiten el mismo cid para cada vector vs oráculo. V4 A→B == B→A por protocolo. V3 valida implementación IPv6 (no cobertura operacional).
**Estimación:** 1 sesión.

### DEBT-SEED-GATE-DIAGNOSTIC-001 — Diagnóstico verbose del fallo del gate + runbook
**Severidad:** 🟡 P1 (camino crítico del gate)
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §3.1)
**Componente:** correlation-engine / gate de arranque
Volcado por sensor: identidad, cid esperado (oráculo) + seed del oráculo, cid emitido, SHA-256 del config cargado (SOLO diagnóstico, nunca criterio del gate). Runbook de recuperación de fallo de paridad. Inferencia de seed = enhancement opcional acotado a set ENUMERADO (incluir seeds del mapa de provisión de cada sensor, no solo 0), nunca barrido ciego. Nota seguridad (Kimi): marca de inyección fija es vector DoS/insider → preferir token efímero HMAC de nonce.
**Test de cierre:** gate falla → mensaje accionable con los 4 campos + referencia al runbook. Operador realinea sin arqueología.
**Estimación:** 1 sesión.

### DEBT-CID-STATE-MACHINE-001 — Máquinas de estado del gate y de confianza del sensor
**Severidad:** 🟡 P1 (gate states = Fase 1; sensor states = con health-check)
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §3.3/§3.4, propuesta ChatGPT)
**Componente:** correlation-engine
Implementación + tests (unitarios + property-based) de: estados del gate (Correlation Safe / Oracle Divergence / Correlation Broken + split-brain) y confianza del sensor (TRUSTED / DEGRADED / QUARANTINED). Transiciones: gate_fail, orphan_rate_high (→DEGRADED), divergencia_confirmada (→QUARANTINED), recovery (re-verificación binaria), operator_override, split_brain (suspende correlación cross-sensor sin marcar QUARANTINED).
**Test de cierre:** cada transición cubierta. QUARANTINED no se alcanza solo por orphan_rate. Reintegración exige prueba binaria. Split-brain no marca QUARANTINED a nadie.
**Estimación:** 1-2 sesiones.

### DEBT-CID-CROSSCHECK-CI-001 — make crosscheck-up/run como gate de CI
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §3.5, propuesta Grok)
**Componente:** Jenkinsfile.dev + Makefile
`make crosscheck-up`/`crosscheck-run` obligatorio en CI para cualquier cambio que toque sensores o `community_id`. El gate de regresión empírico del community_id.
**Test de cierre:** PR que rompe la paridad cross-sensor → CI rojo.
**Estimación:** 1 sesión (requiere Jenkins en hardware FEDER para el gate completo).

### DEBT-CID-ORACLE-QUORUM-001 — Oráculo dos niveles + quórum + versionado
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §3.2, propuesta ChatGPT/Mistral)
**Componente:** correlation-engine / gate
Nivel 1 (paridad entre sensores) + Nivel 2 (paridad con oráculo). Lógica de quórum significativa solo con N≥3. Versionar el oráculo (hash/versión de `pycommunityid`) en el diagnóstico. El quórum NUNCA anula al oráculo como criterio; emite WARNING ("posible drift del oráculo o versión desincronizada").
**Test de cierre:** sensores coinciden + oráculo discrepa → WARNING, arranca. Sensores discrepan → fail-closed. N=2 → sin quórum, WARNING elevado.
**Estimación:** 1 sesión.

### DEBT-SEED-CHAOS-TEST-001 — Pruebas de caos de drift de seed
**Severidad:** 🟢 P2
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2, propuesta Mistral)
**Componente:** tests E2E / correlation-engine
Forzar drift de seed en un sensor y verificar: (a) el gate falla en arranque, (b) orphan_rate sube en runtime, (c) la degradación N-1 funciona y anota en el grafo.
**Test de cierre:** drift inyectado → gate-fail en arranque; en runtime → DEGRADED→ (tras confirmación binaria) QUARANTINED, correlación continúa N-1 anotada.
**Estimación:** 1-2 sesiones.

### DEBT-SEED-ACTIVE-PROBE-001 — Sonda activa periódica no bloqueante (DIFERIDA)
**Severidad:** ⚪ P3 — DIFERIDA / OPCIONAL
**Estado:** ABIERTO — DAY 173 (Consejo 8/8, ADR-051 v2.2 §2/§5.1)
**Componente:** correlation-engine (opcional, off por defecto)
Sonda activa configurable que re-inyecta la batería periódicamente para detectar drift en valles de tráfico (donde orphan_rate tarda en acumular evidencia). NO entra en el núcleo: orphan_rate es el mecanismo continuo primario. Si se implementa, puede actuar como disparador de re-verificación binaria para reintegración. Mitiga el riesgo conocido §5.1.
**Test de cierre:** sonda activa detecta drift en red sin tráfico orgánico, sin contaminar producción (off por defecto).
**Estimación:** post-engine.

### DEBT-ARGUSPP-CLOCK-INJECTION-PROD-001 — Verificar reloj inyectado en path de producción
**Severidad:** 🟡 P1 — corrección latente (NO de ADR-051; hallazgo DAY 172)
**Estado:** ABIERTO — DAY 173
**Componente:** `sniffer/src/flow/community_id_log.cpp`
El TSV de cross-check de aRGus estampa timestamp SINTÉTICO porque `community_id_log.cpp` corre bajo reloj inyectado en el build de cross-check. PENDIENTE VERIFICAR si el path de PRODUCCIÓN heredó ese reloj inyectado en vez de `system_clock` real. Si se filtró fuera del gate `ARGUS_CID_CROSSCHECK=1`, es un bug de corrección, no un artefacto del cross-check.
**Test de cierre:** confirmar que el binario de producción usa `system_clock` real, no el reloj inyectado del build de cross-check. Si está contaminado → corregir y test de regresión.
**Estimación:** 0.5 sesión (investigación) + fix si aplica.

## ✅ CERRADO DAY 171

### Cross-check E2E community_id — paridad OPERACIONAL demostrada (3 ventanas)
- **Status:** ✅ COMPLETADO DAY 171 — rama `feature/day170-community-id-protobuf`
- **Hito del día:** se cierra la paridad **operacional** del `community_id`. DAY 170 selló
  la paridad de *especificación* y *provisión* (3 sensores, seed 0, byte a byte vs oráculo).
  DAY 171 demuestra empíricamente que los tres sensores EMITEN el mismo string sobre el
  **mismo paquete real**, no que "deberían coincidir porque la canonicalización es idéntica".
- **Protocolo:** el cliente `.50` replaya el flujo Neris por `eth1` (tcpreplay) en
  `ml_defender_gateway_lan`. aRGus + Suricata + Zeek capturan en PARALELO de `eth1`
  (promiscuo) — el mismo paquete. Los tres convergen STRING A STRING al diana
  `1:IN7uqVpMWxpmuhQTowSQB2XEe0E=`. ✅ VERDE.
- **Validación P2 del Consejo (DAY 170):** se valida lo que el binario EMITE (data-plane),
  no lo que dice la config. El cross-check valida empíricamente el CIMIENTO sobre el que
  se apoya todo el AdapterSpec §10.
- **Nota algoritmo:** `community_id` usa **SHA1** (Corelight), no HMAC-SHA256. Receta:
  `"1:" + base64(sha1(seed ‖ saddr ‖ daddr ‖ proto ‖ 0x00 ‖ sport ‖ dport))`. Registrado
  aquí porque en el Consejo DAY 170 Qwen y Mistral lo escribieron como SHA256 — corregido.

### aRGus surfacea community_id de forma observable (helper + test TDH)
- **Status:** ✅ COMPLETADO DAY 171
- **`sniffer/src/flow/community_id_log.{hpp,cpp}`** — helper
  `sniffer::flow::log_community_id_emission(cid, saddr, daddr, sport, dport, proto)`.
- `compute_community_id` permanece **PURA** (5-tupla → `optional<string>`). No se tocó.
  El log NO está dentro de `compute_community_id` (que no ve timestamps ni 5-tupla completa);
  está en los call-sites, donde la 5-tupla ya está en scope.
- **Gateado por env var `ARGUS_CID_CROSSCHECK=1`:** OFF por defecto (coste nulo en hot path:
  lectura de atomic cacheado + branch no tomado), ON solo para el test. Apagado para el RSS.
- **Punto único de log invocado desde los 3 call-sites** de sellado
  (`ring_consumer.cpp` ×2: features y net_features; `main_libpcap.cpp` ×1). Cero duplicación.
- **Escribe a fichero dedicado** `/vagrant/logs/lab/cid-xcheck-argus.tsv` — TSV de 7 campos
  (`cid saddr daddr sport dport proto ts_emision_ns`), con mutex (ring_consumer es multihilo)
  y `fflush` (visible para el parser sin esperar cierre). NO a stdout (contaminado con
  `[DUAL-NIC]`/`[PKT #]`).
- Compila y linka en **Variant A (eBPF) y Variant B (libpcap)** — un solo `.cpp` para ambos.
- **Test TDH `test_community_id_log.cpp`:** verifica la diana DAY 170
  (`147.32.84.165:1027 → 74.125.232.195:80` TCP seed 0 → `1:IN7uqVpMWxpmuhQTowSQB2XEe0E=`)
  y las 7 columnas del TSV por contenido. Robusto a `NDEBUG` (checks explícitos con
  `return 1`, no `assert` que `-DNDEBUG` borraría). PASSED.

### Verificador de paridad cross-sensor
- **Status:** ✅ COMPLETADO DAY 171
- **`tools/community_id_crosscheck.py`** (HOST, no pipeline). Lee las salidas crudas de los
  tres motores vía `vagrant ssh`, normaliza a `(cid, 5-tupla)`, compara.
- **Decisión de diseño:** paridad por VALOR de `community_id` (el cid encapsula la 5-tupla
  canónica del hash Corelight). La 5-tupla se conserva como ETIQUETA forense, no como clave
  de comparación — evita el problema de que cada motor nombra el proto distinto
  (Suricata `"TCP"`, Zeek `"tcp"`, aRGus `6`).
- Tres categorías: **agree** (cids en la intersección de los tres — el solomillo) ·
  **disagree** · **solo** (un sensor emite un cid que los otros no).

### Criterio de aceptación congelado — docs/acceptance_criteria.md
- **Status:** ✅ CONGELADO DAY 171 — Consejo 8/8, sin tercera ronda
- **`docs/acceptance_criteria.md`** versionado. Incorpora el refinamiento de ChatGPT:
  categorías de presencia **DROP / CONFIG / POLICY / BUG / UNKNOWN** (no solo "drop o bug").
- Precondición `drop=0`. Nota de túneles/fragmentación/GRO/LRO de Gemini incorporada.
- **P2 del Consejo dirimida 8/8 (NO):** el gate de seed se basa en data-plane, no en config.
  No se relanzó — ya estaba cerrada en la segunda ronda.

## ✅ CERRADO DAY 168

### Vagrantfile multi-VM — Suricata 7.0.10 + Zeek 8.2.0 + Wazuh 4.x
- **Status:** ✅ COMPLETADO DAY 168 — merge a main `21642e87`
- Cuatro VMs en `ml_defender_gateway_lan` (192.168.100.0/24), `autostart: false`:
  - `defender` 192.168.100.1 — aRGus NDR completo (primary)
  - `suricata` 192.168.100.10 — Suricata 7.0.10, AF_PACKET, community-id:yes, PROMISC
  - `zeek` 192.168.100.11 — Zeek 8.2.0, community-id-v1, PROMISC
  - `wazuh` 192.168.100.12 — Wazuh 4.x manager running, NTP OK
  - `client` 192.168.100.50 — tcpreplay + nmap/hydra/sqlmap/atomic-red-team
- 50.248 reglas ET Open cargadas en Suricata.
- `WAZUH_MANAGER_PASSWORD` eliminado del Vagrantfile (fix de seguridad).

### DEBT-ARGUSPP-COMMUNITY-ID-001 — community_id en Suricata + Zeek (PARCIAL)
- **Status:** ✅ CERRADA (marcado DAY 224) — el 60% de DAY 168 quedó obsoleto: la parte de aRGus se cerró vía `DEBT-ARGUSPP-COMMUNITY-ID-ARGUS-001` (nativo, 8/8 contra oráculo pycommunityid v1.5.0, protobuf campo 18). El README ya lo daba por cerrado; esta entrada no se había actualizado.
- community-id habilitado en Suricata (`community-id: yes` + `community-id-seed: 0`) y Zeek (`@load policy/protocols/conn/community-id-logging` — NO `community-id-v1`, corregido DAY 170; ver Vagrantfile raíz:1247).
- **PENDIENTE (P0, DAY 169+):** campo `community_id` en el contrato protobuf y
  cálculo en el sniffer de aRGus. El ID NO viene por defecto en aRGus — Suricata,
  Zeek y Wazuh lo traen de fábrica, aRGus no.
- **Catch crítico (Kimi):** el `community_id` del sniffer debe ser idéntico byte a byte
  al de Zeek/Suricata para la misma 5-tupla. Canonicalización: `proto` numérico (6/17),
  no string (`"tcp"`); orden de endpoints normalizado. Si difiere, el join cross-tool
  falla en silencio — es el mismo bug de endianness que cazamos al principio.

### REGLAS PERMANENTES nuevas DAY 168
- **REGLA PERMANENTE (DAY 168):** Nunca `set -e` en provisions del Vagrantfile.
  Usar `|| true` (no bloqueante) o `|| { exit 1; }` (bloqueante explícito).
- **REGLA PERMANENTE (DAY 168):** El fix de DNS (`chattr +i /etc/resolv.conf`)
  SIEMPRE después de instalar chrony — chrony reescribe resolv.conf al arrancar.
- **REGLA PERMANENTE (DAY 168):** Nunca `cat << 'EOF'` anidado dentro de un
  heredoc `<<-SHELL` en el Vagrantfile — usar `printf`. El anidamiento rompe el parser.

## ✅ CERRADO DAY 167

### DEBT-ARGUSPP-NTP-001 — NTP+chrony en todos los nodos (P0)
- **Status:** ✅ COMPLETADO DAY 167 — merge a main `7b45feca`
- chrony instalado y configurado en todos los nodos del pipeline.
- Health-check rechaza el arranque si el offset NTP es >1s.
- Gate P0 del correlation-engine: `community_id` es inútil sin timestamps sincronizados
  entre las cinco fuentes (aRGus/Suricata/Zeek/Wazuh).

### correlation-engine scaffold (ADR-048 F2)
- **Status:** ✅ COMPLETADO DAY 167 — andamiaje inicial
- Esqueleto C++20 del correlation-engine con `source_wait_timeout` por fuente
  (argus 5s / suricata 10s / zeek 20s / wazuh 90s) y `crisis_idle_timeout` 120s.
- Esquema Arrow con columnas opcionales para las 4 fuentes desde v1.0.

### BACKLOG-CI-ENTERPRISE-001 — Jenkins gate make emecas++
- **Status:** ✅ COMPLETADO DAY 167 — 11 pasadas Jenkins hasta verde
- Stage `make emecas++` en `Jenkinsfile.dev`: tras Unit Tests, antes de Build .deb.
- Precondición: Vault dev activo (`make vault-dev-start`).
- Fallo del Acto I, II o III → pipeline rojo, no merge.
- `package-deb` y `deploy-vagrant-test` marcados como deferred (skip) en dev.
- Fix `pkill -x etcd-server` (self-match SIGTERM, Fase 5).
- Deudas registradas: DEBT-PACKAGE-DEB-001 (deferred), DEBT-DEPLOY-VAGRANT-001
  (deferred), KNOWN-FAIL-VM-PERF-001 (documentado), DEBT-XGBOOST-HEADERS-001
  (headers desde pip + fallback curl en Vagrantfile).

## ✅ CERRADO DAY 166

### BACKLOG-EMECAS-ENTERPRISE-001 — Protocolo EMECAS++ 3 actos (P0 bloqueante de merge)
- **Status:** ✅ COMPLETADO DAY 166 — merge a main realizado directamente
- **Acto I — Arranque nominal:** test-e2e-vault PASSED. Todos los componentes se autentican contra Vault dev, `ICryptoProvider` fingerprint estable (`485f90db2f324895...`), `CryptoEpochCoordinator` en watch `/v1/epoch`, `crypto_errors==0`.
- **Acto II — Rotación controlada:** test-e2e-synthetic-full PASSED bajo tráfico activo. Delta ml-detector=100, firewall=100, `crypto_errors==0`, `events_dropped==0`. Pipeline no para durante la rotación.
- **Acto III — Fallo Vault controlado (vault-fault-inject):** token hijo revocado → componente entra en caché RCU (AUTONOMOUS) → pipeline sigue operativo → token revocado confirmado → PASSED. Zero downtime demostrado.
- **EMECAS++ OSS también verde:** test-all ✅ · test-e2e-synthetic-full ✅ · test-e2e-synthetic-firewall ✅ (546 eventos, 0 crypto_errors)
- **Keypair efímero activo (DAY 166):** `c76e5e10e2a5a5ebcbf249a2d36a2a18d88b05aa75552bb7042353221484cf90`
- **Regla permanente (DAY 166):** EMECAS++ tiene tres actos obligatorios. Los tres deben ser verdes antes de cualquier merge enterprise a main. Enterprise ⊃ OSS — no puede haber EMECAS++ verde con EMECAS roto.

### BACKLOG-CRYPTO-E2E-ROTATION-001 — Live rotation con pipeline activo (Actos II+III)
- **Status:** ✅ COMPLETADO DAY 166 — Acto II (live rotation) + Acto III (Vault fault inject) verdes
- FakeEtcdServer 5/5 + test-e2e-vault PASSED (DAY 165) + live rotation bajo tráfico confirmada (DAY 166).
- vault-fault-inject: token hijo revocado → caché RCU activa → pipeline operativo → PASSED.
- Gate de merge satisfecho: los tres actos documentados y reproducibles.

### DEBT-VAULT-RECONNECT-001 — VaultProvider retry/cache (estado desconocido)
- **Status:** ✅ CERRADA DAY 165/166 — confirmada implementación preexistente
- `get_material()` tiene caché inline: si `cached_material_.has_value()` → no toca Vault.
- `ERROR_VAULT_DOWN` → `autonomy_.on_vault_unreachable()` → AUTONOMOUS. Pipeline no muere.
- `refresh()` maneja recuperación completa: RECONCILING → NORMAL.
- El Acto III no requirió implementación nueva — el comportamiento ya existía.

## ✅ CERRADO DAY 165

### BACKLOG-CRYPTO-DUAL-KEY-ZMQ-001 — FASE 3: Wire header epoch_id (13/13 tests)
- **Status:** ✅ COMPLETADO DAY 165 — rama `feature/day161-enterprise-crypto-integration`
- Wire header: `[uint32_t size][uint16_t epoch_id][2B reserved][LZ4+encrypted]`
  bytes 0-3: size · bytes 4-5: epoch_id · bytes 6-7: reserved · bytes 8+: payload
- epoch_id=0: community. epoch_id>0: enterprise. Selección de clave ANTES de descifrar.
- `crypto-transport/include/crypto_transport/transport.hpp` actualizado.
- `ml-detector` serializa epoch_id. `firewall-acl-agent/zmq_subscriber.cpp` deserializa.
- **13/13 tests RED→GREEN** incluyendo contrato binario epoch_id.
- **EMECAS++ OSS verde:** `test-all` ✅ · `test-e2e-synthetic-full` ✅ · `test-e2e-synthetic-firewall` ✅ (540 eventos, 0 crypto_errors)
- **Keypair efímero activo (DAY 165):** `a2abfe43e349e86ddeb4a22496b007919c87bdb0f5dc88c17b57cabf0d61331f`

### BACKLOG-CRYPTO-E2E-ROTATION-001 — FASE 4: test-e2e-rotation FakeEtcdServer (5/5)
- **Status:** 🟡 60% DAY 165 — FakeEtcdServer OK, live rotation pendiente
- `test_e2e_rotation`: 5/5 tests con FakeEtcdServer — lógica del coordinador validada.
- `test-e2e-vault` PASSED (smoke test Vault dev + etcd-server enterprise).
- **PENDIENTE:** live rotation con pipeline activo (Acto II del EMECAS++) — BACKLOG-EMECAS-ENTERPRISE-001.

### Consejo de Sabios DAY 165 — Deliberación EMECAS++ (8/8)
- **P1 Arquitectura:** (C) targets anidados. UNANIMIDAD.
- **P2 Vault dev:** suficiente con evidencia. DEBT-VAULT-RECONNECT-001 P0.
- **P3 Live rotation:** obligatoria (7/8). Alonso: mayoría gana.
- **P4 Test negativo epoch_id:** bloqueante (6/8). Alonso: de acuerdo. DEBT-CRYPTO-NEGATIVE-TEST-001 P0.
- **P5 Jenkins:** post-merge P1. UNANIMIDAD.
- **P6 Naming:** (B) EMECAS++ oficial. UNANIMIDAD.
- **Decisión Alonso:** no se mergea hasta EMECAS++ verde con los 3 actos.

### DEBT-FIREWALL-BUILD-LEGACY-001 — Descubierta DAY 165 (P3, no bloquea)
- **Status:** ⏳ OPEN — P3
- `firewall-acl-agent/build` (ruta antigua) falla build: falta `seed_client/seed_client.hpp`.
- Pipeline usa `build-debug` correctamente — no bloquea.

## ✅ CERRADO DAY 164

### DEBT-ETCD-REGISTRAR-REAL-001 — HttpEtcdRegistrar real (FASE 2a)
- **Status:** ✅ COMPLETADO DAY 164 — rama `feature/day161-enterprise-crypto-integration`
- **`common/http_etcd_registrar.h/.cpp`**: IEtcdRegistrar real con httplib.
  `register_status()` → POST /register · `start_keepalive()` → hilo heartbeat ·
  `watch_epoch()` → polling GET /v1/epoch 2s · `last_seen_revision` anti-replay.
  WatchState: CONNECTED → DEGRADED tras N fallos consecutivos.
- **5/5 tests RED→GREEN** con FakeEtcdServer httplib inline.
- Fix: test_autonomy_publisher ZMQ PUB/SUB invertido (bug DAY 155).
- **Commit:** `b48c86ec`

### BACKLOG-CRYPTO-EPOCH-001 — CryptoEpochCoordinator (FASE 2b)
- **Status:** ✅ COMPLETADO DAY 164 — rama `feature/day161-enterprise-crypto-integration`
- **`common/crypto_epoch_coordinator.h/.cpp`**: coordina rotación de época.
  watch `/v1/epoch` via HttpEtcdRegistrar · `on_epoch_change` callback →
  caller hace `handle.reload()` · ACK timestamp monotónico ns · `stop()` idempotente.
- **5/5 tests RED→GREEN**
- etcd-server: GET/PUT `/v1/epoch` + EpochInfo thread-safe (mutex)
- **Commits:** `36d05cef` (CryptoEpochCoordinator) · `475589fb` (integración etcd-server)

### Fix ODR httplib + vault-enterprise-bootstrap DAY 164
- `CPPHTTPLIB_OPENSSL_SUPPORT` via CMake `target_compile_definitions` en todos los targets (evita ODR).
- `alert_client.hpp` #ifndef guard añadido.
- vault-enterprise-bootstrap: token via @file (no shell expansion) — `426c0340`.
- fix: `db63c44f` (httplib ODR + heartbeat timestamp + etcd-server arranca limpio)
- **12/12 suite common verde.**

### BACKLOG-CRYPTO-VENDOR-KEY-001 — vendor.key → Vault (Modelo B efímero)
## ✅ CERRADO DAY 163

### Fix CMake — test_ntp_health_check triplicado (EMECAS++ bloqueado)
- **Status:** ✅ COMPLETADO DAY 163
- **Root cause:** `test_ntp_health_check` definido 3 veces en `common/CMakeLists.txt` (línea 68 canónica + líneas 291 y 387 dentro de `if(ARGUS_VAULT_ENABLED)`). CMake falla con "add_executable cannot create target" solo al activar `-DARGUS_VAULT_ENABLED=ON` — el build normal nunca detectaba el conflicto. Regresión introducida incrementalmente en una sesión reciente.
- **Fix:** `sed -i '291,302d;387,398d' /vagrant/common/CMakeLists.txt`. Un comando, dos minutos.
- **Consejo DAY 163 (8/8 convergencia):** Invariante `if(NOT TARGET)` obligatorio. Los bloques `if(ARGUS_VAULT_ENABLED)` no deben crear targets nuevos — solo añadir comportamiento. Nombres con sufijo `_vault` solo si el target es semánticamente distinto.
- **Nota:** El commit message referenciaba "DAY 167" — typo cronológico (señalado por Qwen). La regresión fue introducida en una sesión reciente sin ese número de día. Corregido en documentación.
- **Nuevas deudas:** `DEBT-CMAKE-GRAPH-INVARIANTS-001` (lint CI) + `BACKLOG-EMECAS-VAULT-E2E-001` (smoke test honesto Acto I).
- **Commit:** `fix(common): remove duplicate test_ntp_health_check targets`

### BACKLOG-CRYPTO-VENDOR-KEY-001 — vendor.key → Vault (Modelo B efímero)

### BACKLOG-CRYPTO-HOT-RELOAD-001 — CryptoProviderHandle RCU sin downtime
- **Status:** ✅ COMPLETADO DAY 163 — rama `feature/day161-enterprise-crypto-integration`
- **`common/crypto_provider_handle.hpp`** — header-only, `std::atomic<shared_ptr<ICryptoProvider>>`.
- **Garantías:** `get()` nunca devuelve null post-construcción. `reload()` swap atómico lock-free C++20. Provider anterior sobrevive hasta refcount=0 (RCU semántica real).
- **9/9 tests RED→GREEN:** null guard, delegaciones is_healthy/component_name, reload swap, concurrent reads (8 readers + 50 reloads), RCU survival test (`weak_ptr` verifica destrucción diferida).
- **12/12 suite common verde** tras añadir test target en CMakeLists.
- **Commit:** `d39be6a1` (CryptoProviderHandle RCU 9/9 tests)

### ADR-045 v2 — Decisiones Consejo DAY 163 (8/8)
- **P1 Coordinación:** `not_before` en etcd suficiente. Sin 2PC. ACKs solo para observabilidad post-hoc en `/argus/crypto/epoch/ack/<comp_id>`. Kimi cambió posición — jitter scheduling 0.02% del grace period de 5s no justifica complejidad de protocolo.
- **P2 Grace period:** global configurable, default **10s**. No por componente (asimetría = split-brain garantizado).
- **P3 Escritor único:** etcd-server escribe `/argus/crypto/epoch` en FASE 2. Lógica criptográfica en `CryptoEpochCoordinator` dentro de `vault_client`. etcd-server habla con él pero no contiene la lógica.
- **P4 Estado EPOCH_TRANSITION:** nuevo estado obligatorio + `EPOCH_FAILED`. `AUTONOMOUS_EPOCH_STALE` documentado para FASE 5.
- **P5 Wire header:** `[uint32_t size][uint16_t epoch_id][2B reserved][LZ4]`. Definido ahora, implementado en FASE 3.
- **Puntos nuevos del Consejo:** `last_seen_revision` para resume seguro, estados watch `WATCH_CONNECTED/DEGRADED/STALE`, ACK con timestamp monotónico en ns.

### DEBT-ETCD-REGISTRAR-REAL-001 — Descubierta DAY 163 (bloqueante FASE 2)
- **Status:** ✅ CERRADA DAY 164 — ver sección DAY 164
- **Descripción:** `StubEtcdRegistrar` es un stub puro (logs a stderr, sin conexión real a etcd). El watch de `/argus/crypto/epoch` que necesita `CryptoEpochCoordinator` no puede construirse sobre el stub. Prerequisito bloqueante de BACKLOG-CRYPTO-EPOCH-001.
- **Fix:** implementar `HttpEtcdRegistrar` real con `etcd-cpp-apiv3` (ya instalado en `provision.sh`): `register_status()` real, `start_keepalive()` real, `watch()` con gRPC watch nativo.
- **Decisiones Consejo DAY 163 (8/8):** etcd-cpp-apiv3 (8/8), gRPC watch (6/8), hilo dedicado encapsulado (5/8).
- **Extras Consejo:** `last_seen_revision` obligatorio para reconnect, estados `WATCH_CONNECTED/DEGRADED/STALE`, ACK con timestamp monotónico.
- **Test de cierre:** `register_status()` escribe en etcd real. `watch()` recibe evento en <100ms. Reconnect tras fallo recupera `last_seen_revision`.
- **Estimación:** 1.5 sesiones DAY 164.

## ✅ CERRADO DAY 162

### EMECAS++ DAY 162 — Todos los gates verdes
- **Status:** ✅ COMPLETADO DAY 162
- `make test-all` ✅ · `make test-e2e-synthetic-full` ✅ · `make test-e2e-synthetic-firewall` ✅
- `test-e2e-live` desacoplado (Consejo Opción 1+3) — gate independiente con precondición explícita

### DEBT-EMECAS-SYNTHETIC-INJECTOR-001 — ZMQ slow joiner CERRADA
- **Status:** ✅ COMPLETADO DAY 162 — rama `feature/day161-emecas-e2e-fix` → mergeado main
- **Causa raíz:** SUB (firewall) conectaba antes de que PUB (injector) hiciera bind → backoff exponencial hasta 30s → 100% pérdida de mensajes en ventana de inyección.
- **Fix:** `synthetic_ml_output_injector`: slow joiner guard 500ms→3000ms. `test-e2e-synthetic-firewall`: PUB arranca 3s antes que SUB, log truncado antes de restart, snapshot post-restart con contadores en 0. `check_e2e_pipeline.py`: modo `precondition` (gate explícito). `check-firewall-abs`: valor absoluto para firewall post-restart (log truncado). Desacoplamiento `test-e2e-synthetic` / `test-e2e-live`.
- **REGLA PERMANENTE (DAY 162 — Consejo 8/8):** En ZMQ PUB/SUB, el PUB debe hacer bind() y estar listo ANTES de que el SUB conecte. En tests E2E: PUB arranca con sleep mínimo 3s de antelación. Ver regla DAY 156 slow joiner.

### DEBT-EMECAS-DUAL-COMPILATION-001 CERRADA
- **Status:** ✅ COMPLETADO DAY 162 — `make test-dual-compilation`
- [1/4] plugin-loader community (OFF) ✅ · [2/4] plugin-loader enterprise (ON) ✅
- [3/4] common/ community ✅ · [4/4] common/ enterprise ✅

### PASO 1 — plugin-loader validate_or_abort() (DAY 162)
- **Status:** ✅ COMPLETADO DAY 162
- `extract_enabled_objects`: cambiado de `pair<string,string>` a `tuple<4>` con `is_enterprise` y `token_path`.
- Antes de `dlopen`: si `is_enterprise==true` → `argus::enterprise::TokenValidator::validate_or_abort(eff_token_path, ARGUS_ENTERPRISE_PUBKEY_HEX, {"vault_crypto"})` bajo `#ifdef ARGUS_VAULT_ENABLED`.
- `plugin-loader/CMakeLists.txt`: `ARGUS_ENTERPRISE_PUBKEY_HEX` hardcodeado (`01cd1509...`), propagado al compilador. `CMAKE_SOURCE_DIR/..` como PRIVATE include para localizar `enterprise/token/TokenValidator.hpp`.
- **Community build:** `#ifdef` inactivo → sin cambio de comportamiento.

### PASO 2-3 — CryptoProvider::create() + etcd-server (DAY 162)
- **Status:** ✅ YA IMPLEMENTADOS — `common/crypto_provider.cpp` y `etcd-server/src/main.cpp` correctos desde DAY 151.

### PASO 4 — test-e2e-vault (DAY 162)
- **Status:** ✅ COMPLETADO DAY 162
- Step 1: Vault dev activo con `secret/argus/crypto`. Step 2: `common/` enterprise build. Step 3: 6/6 vault_provider tests. Step 4: etcd-server enterprise build. Step 5: smoke test (puerto ocupado = binario correcto). ✅ PASSED

### PASO 5 — DEBT-EMECAS-DUAL-COMPILATION-001 (DAY 162)
- **Status:** ✅ COMPLETADO DAY 162 — ver sección anterior.

### Notas Consejo de Sabios DAY 162 (8/8) — Ciclo de vida criptográfico enterprise
- **Veredicto unánime:** "Rotación simultánea" en sistemas distribuidos es anti-patrón. Implementar siempre "rotación coordinada con solapamiento" (grace period ≥ 2× max_clock_skew).
- **Roadmap aprobado (8/8):** 8 fases obligatorias antes de production-ready (ver BACKLOG-CRYPTO-* abajo).
- **Veto (8/8):** No mergear enterprise a main ni habilitar rotación automática hasta Fases 0-4 verdes.
- **ADR obligatorio:** ADR-045 "Crypto Epoch Coordination" antes de cualquier PR de Fase 2.
- **Nuevo riesgo crítico:** vendor.key vive en la VM — P0 inmediato.
- **Pubkey hardcodeada en CMake:** aceptable para bootstrap, no como arquitectura permanente.

---

## ✅ CERRADO DAY 161

### DEBT-WIRE-PROTOCOL-TEST-001 — Test contrato binario LZ4 LE uint32_t
- **Status:** ✅ COMPLETADO DAY 161 — rama `feature/day161-cicd-pipeline`
- **common/tests/test_wire_protocol.cpp**: 6 tests del protocolo binario entre ml-detector (serializador) y firewall-acl-agent (deserializador).
- T1: payload mínimo (2B) · T2: JSON típico (84B) · T3: 8KB · T4: binario 256B · T5: decoded_size==original_size · T6: crypto_errors==0
- Integrado en `common/CMakeLists.txt` + target `make test-wire-protocol` en Makefile.
- El bug DAY 98 (DEBT-FIREWALL-CRYPTO-FORMAT-001) no puede repetirse sin que este test lo detecte.
- **Consejo DAY 161 (5/8):** test actual suficiente — DEBT-WIRE-CRYPTO-INTEGRATION-TEST-001 abierta P2 para integración completa post-Suricata.

### Jenkinsfile.dev + Jenkinsfile.prod — Separación pipelines CI/CD
- **Status:** ✅ COMPLETADO DAY 161
- `Jenkinsfile` renombrado a `Jenkinsfile.prod` (agent: argus-server, pipeline FEDER completo con ODR, Vault, Ansible).
- `Jenkinsfile.dev` nuevo: `agent any`, stages Wire Protocol → Unit Tests → Enterprise Plugin → Build .deb → Deploy Vagrant Test.
- Consejo 8/8 unánime: `agent any` correcto para fase actual. Migrar a `argus-server` cuando Jenkins esté en FEDER.

### DEBT-E2E-LIVE-DELTA-001 — Fix modo delta en test-e2e-live (parcial)
- **Status:** 🟡 60% — DAY 161 (fix Makefile correcto, falta inyector sintético)
- `test-e2e-live` cambiado de modo `check-abs` (valor absoluto desde cero) a `snapshot → 60s → check` (delta).
- Pendiente DAY 162 mini-fix: inyector sintético mínimo para evitar flakiness en Vagrant sin tráfico orgánico.
- **Consejo DAY 161 (6/8):** tráfico orgánico solo en Vagrant es flaky por diseño — inyectar sintético mínimo.

### DEBT-CONFIG-JINJA2-PIPELINE-001 — Documentada (diferida)
- **Status:** 📋 DOCUMENTADA — DAY 161 (`docs/debts/DEBT-CONFIG-JINJA2-PIPELINE-001.md`)
- JSONs originales SAGRADOS. Plantillas Jinja2 en `json-templates/`, valores en `json-values/`, generados en `json-generated/`.
- Prerequisito: hardware físico UEx + BACKLOG-ZMQ-TUNING-001. Varios días de trabajo.

### DEBT-PACKAGE-DEB-001 — Documentada (diferida)
- **Status:** 📋 DOCUMENTADA — DAY 161 (`docs/debts/DEBT-PACKAGE-DEB-001.md`)
- Artefacto .deb primario de release. Prerequisito: hardware físico + Jenkins real + Jinja2 pipeline. Post-FEDER.

### Notas Consejo de Sabios DAY 161 (8/8)
- Q1 Wire Protocol: NO ahora — abrir DEBT-WIRE-CRYPTO-INTEGRATION-TEST-001 P2 (5/8 No, 3/8 Sí complementario)
- Q2 agent any: CORRECTO para fase actual (8/8 unánime)
- Q3 Valores config: FIJOS por perfil, runtime solo selecciona (7/8)
- Q4 Tráfico E2E: INYECTAR sintético mínimo (6/8)
- Q5 DAY 162: A) SURICATA primero (6/8), luego B) NTP

## ✅ CERRADO DAY 158

### DEBT-ALERTING-EDGE-SOS-001 — Webhook SOS Discord/Telegram desde edge
- **Status:** ✅ COMPLETADO DAY 158 — rama `feature/day158-alerting-edge-sos` → tag `v0.9.3-day158`
- **common/include/alert_client.hpp** (header-only, fire-and-forget): Discord + Telegram. Sin dependencia de libhttplib en el binario de producción (ODR eliminado).
- **Tests:** 10/10 RED→GREEN — integración Discord + Telegram en EMECAS.
- **DEBT-ALERTING-VAULT-001 abierta P2:** migrar credenciales Discord/Telegram a Vault en producción.

## ✅ CERRADO DAY 159

### DEBT-FIREWALL-CRYPTO-FORMAT-001 — Dos bugs encadenados desde DAY 98 (100% drop rate invisible)
- **Status:** ✅ COMPLETADO DAY 159
- **Bug 1** — `firewall-acl-agent/src/api/zmq_subscriber.cpp`: usado `hex_to_bytes(config_.crypto_token)` (deprecated DAY 98, siempre vacío) en vez de `rx_->decrypt(data)`. CryptoTransport inicializado correctamente pero nunca llamado.
- **Bug 2** — mismo fichero: header LZ4 leído en big-endian (bit-shifts manuales) pero ml-detector escribe little-endian (`memcpy` de `uint32_t` x86). `0x000002BD` → leído como `0xBD020000` = 3,171,024,896 → fallo sanity check >100 MB → 100% drop rate.
- **Bug 3** — `firewall-acl-agent/src/main.cpp`: dead code eliminado (fetch `crypto_token` de etcd, nunca usado).
- **Resultado tras fix:** `events_processed=5, events_dropped=0, crypto_errors=0` inmediato.
- **Lección sistémica:** unit tests pasan, E2E gate no existía, wire protocol nunca validado. 61 días invisible.

### Migración synthetic injectors a ADR-013 PHASE 2
- **Status:** ✅ COMPLETADO DAY 159
- `tools/synthetic_sniffer_injector.cpp`: lee `sniffer.json → network.output_socket` → `bind tcp://*:5571`. Usa `SeedClient` + `CryptoTransport` + LZ4 LE header (mismo path que ml-detector).
- `tools/synthetic_ml_output_injector.cpp`: lee `ml_detector_config.json → network.output_socket` → `bind tcp://*:5572`. Mismo patrón.
- `tools/CMakeLists.txt`: añadidos `${LZ4_LIBRARIES}` + `seed_client` linkage.
- Código DAY 49 con `get_encryption_key()` + `hex_to_bytes()` + `crypto::CryptoManager` completamente eliminado.

### make test-e2e — Primera implementación gate E2E real
- **Status:** ✅ COMPLETADO DAY 159
- `scripts/check_e2e_pipeline.py` — modos: `snapshot`, `check`, `check-firewall`, `check-abs`.
- `make test-e2e-synthetic-full`: para sniffer → inyecta 100 events → espera 65s → verifica delta ml-detector+firewall.
- `make test-e2e-synthetic-firewall`: para sniffer+ml-detector → inyecta 100 threats → espera 35s → verifica delta firewall.
- `make test-e2e-live`: pipeline running → observa 60s tráfico real → verifica valores absolutos.
- `make test-e2e`: `test-e2e-synthetic` + `test-e2e-live` secuenciales.

### EMECAS++ — Primera ejecución completa desde VM limpia
- **Status:** ✅ COMPLETADO DAY 159
- `vagrant destroy -f && vagrant up && make bootstrap && make test-all && make test-e2e` — TODO VERDE.
- TEST-E2E-SYNTHETIC-FULL: delta ml-detector=100, firewall=100 ✅
- TEST-E2E-SYNTHETIC-FIREWALL: delta firewall=158 ✅
- TEST-E2E-LIVE: received=4, events_processed=329, events_dropped=0 ✅

## ✅ CERRADO DAY 157

### DEBT-AUTONOMY-STATE-PERSISTENCE-001 — Estado autonomía firmado en /var/lib/argus/
- **Status:** ✅ COMPLETADO DAY 157 — rama `feature/day157-autonomy-state-persistence`
- **common/autonomy_state_writer.h** (header-only, 280 líneas): escribe/lee estado `CryptoAutonomyStateMachine` firmado Ed25519 en `/var/lib/argus/crypto-autonomy-state.json`. Escritura atómica (write→fsync→rename). Lectura fail-safe: firma inválida/ausente/AUTONOMOUS expirado >24h → NORMAL.
- **Formato:** `{state, entered_at_utc, sequence, node_id, reason, signature_hex}`.
- **Integración etcd-server STEP 0c:** Leer estado persistido al arrancar; si AUTONOMOUS válido → `autonomy_sm.on_vault_unreachable()`. Escribir estado en cada transición del health-check loop.
- **Tests:** 9/9 RED→GREEN (write/read, pk errónea, fichero ausente, JSON corrupto, campo faltante, AUTONOMOUS expirado, secuencia, .tmp limpio).
- **Decisión Consejo (6/8):** `/var/lib/argus/` + fsync atómico. tmpfs descartado: hospitalario requiere supervivencia a reboot no planificado durante AUTONOMOUS.

### DEBT-BOOTSTRAP-STATUS-SIGNATURE-001 — bootstrap-status.json firmado Ed25519
- **Status:** ✅ COMPLETADO DAY 157
- **etcd-server/src/main.cpp STEP 0:** JSON canónico (claves ordenadas, sin `signature_hex`) → `crypto_sign_detached` → campo `signature_hex` añadido. Escritura atómica tmp→rename+fsync.
- **Cadena de confianza:** igual que ADR-025 plugins y autonomy_state_writer.
- **Consumidores:** ningún componente lee el fichero todavía — registrado como DEBT-BOOTSTRAP-STATUS-SIGNATURE-CONSUMERS-001 (P2). Corrección systemd: `ExecStartPre=` en dependientes, NO `ExecStartPost=` (fichero ya no existe en ese momento).

### DEBT-KEYPAIR-LIFECYCLE-PROD-001 — Ciclo de vida keypair en producción
- **Status:** ✅ COMPLETADO DAY 157
- **tools/provision.sh** `generate_keypair()`: política 3 niveles (Consejo 8/8):
  - `ARGUS_ENV=prod` + keypair ausente → `exit 1`, mensaje claro, NUNCA genera
  - `ARGUS_ENV=dev/staging` (default) → genera normalmente
  - Keypair existente en cualquier env → skip sin cambios
- **Test:** `ARGUS_ENV=prod` sin keypair → error + exit 1 verificado.

### DEBT-CRYPTO-RECONCILIATION-001 — Staleness guard + arquitectura final AutonomySubscriber
- **Status:** ✅ COMPLETADO DAY 157 (arquitectura MVP + B1 post-Consejo)
- **Arquitectura final (Consejo 8/8):**
  - `last_known_mode_` (`atomic<FirewallAutonomyMode>`) actualizado en `handle_message()` y reconciliador
  - `shared_ptr<atomic<FirewallAutonomyMode>>` compartido entre subscriber y `poll_callback`
  - `poll_callback` retorna `shared_mode->load()` sin segundo socket (MVP)
  - Feature flag `use_dedicated_health_channel=false`
- **STALENESS GUARD (B1 post-Consejo):** `shared_last_update_ns` (`atomic<int64_t>` steady_clock). `poll_callback`: si `elapsed > staleness_timeout_sec` → NORMAL + log. `staleness_timeout_sec = reconcile_interval_sec * 3` (default 270s). Previene firewall congelado si etcd-server muere silenciosamente.
- **Tests:** 9/9 PASSED (T7: `last_known_mode()` vía ZMQ, T8: `shared_mode` vía ZMQ, T9: staleness guard retorna NORMAL con publisher muerto).
- **EMECAS:** TODO VERDE — `vagrant destroy → up → make bootstrap → make test-all`.

### DEBT-BOOTSTRAP-STATUS-SIGNATURE-CONSUMERS-001 (P2 registrada)
- Verificación firma en `ExecStartPre=` de servicios dependientes + `tools/check-bootstrap-status.sh`.
- Corrección arquitectónica: verificar ANTES de `start()`, no después (fichero efímero).

## ✅ CERRADO DAY 156

### DEBT-AUTONOMY-CRYPTO-INTEGRATION-001 — Integración plano de autonomía E2E
- **Status:** ✅ COMPLETADO DAY 156 — rama `feature/day156-autonomy-integration` → EMECAS VERDE → PR pendiente merge
- **etcd-server/src/main.cpp:** instancia `CryptoAutonomyStateMachine` + `AutonomyPublisher` (ZMQ PUB). Health-check loop 5s via `crypto_provider->is_healthy()`. Transiciones automáticas NORMAL→AUTONOMOUS→RECONCILING→NORMAL. Publica eventos JSON al socket `ipc:///run/argus/autonomy.sock`.
- **firewall-acl-agent/src/main.cpp:** instancia `FirewallAutonomyReactor` (whitelist_cidrs de firewall.json) + `AutonomySubscriber` en hilo dedicado. Al recibir AUTONOMOUS → aplica cadena `argus-autonomy` (dry_run en tests). Al recibir RECONCILING/NORMAL → levanta la cadena.
- **Correcciones de infraestructura:** `autonomy_publisher.h` añadido al install target de `common/CMakeLists.txt`. `AutonomyConfig` extendida con `zmq_endpoint` en struct y parser. `poll_callback` usa presencia de `etcd_client` como proxy (DEBT-CRYPTO-RECONCILIATION-001 placeholder).
- **Fix ZMQ slow joiner (regla permanente DAY 156):** publisher debe hacer `bind()` ANTES de que cualquier subscriber conecte. En tests: publisher creado en `SetUp()` del fixture, antes de `start_subscriber()`.
- **Test B (unitario) — 7/7 PASSED:** T1 InitialStateNoEvent, T2 VaultKoPublishesAutonomous, T3 VaultRestoredPublishesReconciling, T4 ReconciliationOkPublishesNormal, T5 VaultKoFromAutonomousIsNoop, T6 RevocationPublishesDegraded, T7 HealthCheckLoopSimulation.
- **Test A (E2E) — 4/4 PASSED:** E2E-1 VaultKoTriggersAutonomousMode, E2E-2 VaultRestoredLiftsAutonomousMode, E2E-3 FullCycleNormalAutonomousReconcileNormal, E2E-4 SubscriberRunsStableWithoutEvents.
- **EMECAS DAY 156:** `vagrant destroy → up → make bootstrap → make test-all` — TODO VERDE. 50/50 firewall · 3/3 etcd-server · 9/9 sniffer · 10/10 ml-detector · 8/8 rag-ingester · 1/1 argus-network-isolate.
- **ADR-046 PENDING-REVISION:** Multi-Source Enriched Pipeline. Tres condiciones para cierre: §Label leakage policy, §Deployment matrix, §8 hipótesis o datos reales.
- **Nuevas deudas DAY 156:** `DEBT-KEYPAIR-LIFECYCLE-PROD-001` (P1 pre-FEDER, Consejo 8/8). Nota técnica ZMQ slow joiner (`docs/technical-notes/ZMQ-PUB-SUB-SLOW-JOINER.md`). Revisión poll_callback (DEBT-CRYPTO-RECONCILIATION-001: arquitectura final = `last_known_mode_.load()` del subscriber existente, no segundo socket).

## ✅ CERRADO DAY 151

### ICryptoProvider — Abstracción criptográfica (ADR-044 implementación completa) — DAY 151
- **Status:** ✅ COMPLETADO DAY 151 — main @ `9e692a4e`
- **ICryptoProvider** interfaz abstracta: `get_material()`, `refresh()`, `is_healthy()`, `component_name()`, `get_operational_mode()`
- **SeedFileProvider** (community): `SeedClient` → `crypto_sign_seed_keypair()` → `CryptoMaterial`. Misma derivación Kimi D12.
- **VaultProvider** (enterprise): wrapper delgado sobre `VaultClient` existente.
- **`CryptoProvider::create()`**: factoría, único punto con `#ifdef ARGUS_VAULT_ENABLED` (confinado en `crypto_provider.cpp`).
- **`libcrypto_provider.so`** instalada en `/usr/local/lib`. Headers en `/usr/local/include/vault_client/`.
- **test_crypto_provider_community 10/10 PASSED**: fixture propio con `mkdtemp` + `seed.bin` sintético `0400` — sin dependencia de root.
- **Decisión Opción B (SRP)**: `SeedClient`+`CryptoTransport` (canal ZeroMQ) ≠ `ICryptoProvider` (identidad Ed25519). `CryptoTransport` no tocado.
- **etcd-server STEP 0**: `CryptoProvider::create()` → fingerprint Ed25519 → `/run/argus/etcd-bootstrap-status.json` (0600) → eliminado tras `g_server->start()`. Verificado en log: `fingerprint: 0079087736d9d62a...`
- **ADR-045 aprobado (Consejo 8/8)**: VaultClient por composición — `IVaultTransport`, `ICacheManager`, `IEtcdRegistrar`, `ICryptoDeriver`, `IJitterStrategy`. Implementación DAY 153+.
- **Nuevas deudas DAY 151:**
  - `DEBT-BOOTSTRAP-STATUS-SIGNATURE-001` (P1 pre-FEDER): bootstrap status sin firma Ed25519
  - `DEBT-AUTONOMY-STATE-PERSISTENCE-001` (P1): escribir estado autonomía firmado al entrar en AUTONOMOUS
  - `DEBT-AUTONOMY-CLOCK-INJECTION-001` (P1): Clock inyectable en CryptoAutonomyStateMachine para tests
  - `DEBT-AUTONOMY-ZMQ-EVENTS-001` (P1): cada transición emite evento ZeroMQ `crypto.autonomy.transition`
- **make test-all**: ALL TESTS COMPLETE — 55+ tests, pipeline 6/6 RUNNING ✅

## ✅ CERRADO DAY 150

### EMECAS + ADR-044 implementación — DAY 150
- **Status:** ✅ COMPLETADO DAY 150 — main @ `93b4d39c` — 4 PRs mergeados
- **fix/parquet-convert-vagrant-ssh (PR #69):** `parquet-convert` y `test-parquet` ejecutaban en macOS host. Patrón `vagrant ssh -c` aplicado. `make test-all` verde completo — 207,190 filas Parquet. ROUNDTRIP PASSED.
- **feat(adr044): provision_crypto.sh (PR #70):** Script Bash. Vault KV v1 en `argus/`. Seeds 32 bytes por familia (A, B, C) + etcd bootstrap especial. Idempotente (SKIP si existe, `--force` para regenerar). Assert `seed_dev != seed_prod`. Artifact `crypto_audit.json` con fingerprints `sha256(seed)`. Targets Makefile: `provision-crypto`, `provision-crypto-force`.
- **feat(adr044): vault_client C++20 (PR #71):** `libvault_client.so`. `VaultClient::fetch_crypto_material()`. Derivación Kimi D12: `kdf_derive → component_seed → sign_seed_keypair`. Fingerprint = `sha256(pk)` (Kimi D13). Jitter anti-stampede: `component_index * 500ms + rand(0..1000ms)`. Cache tmpfs TTL (1h dev, 72h prod), 0700. Edge autonomy: Vault KO + cache válida → `OK_FROM_CACHE` + WARN; Vault KO + cache vacía → `exit(1)`. `mlock()` opcional. 5/5 tests PASS. Targets: `vault-client-build/clean/test`.
- **feat(adr044): Jenkinsfile stage Provision Crypto (PR #72):** Stage entre `Quick Check` y `Deploy Configs`. Condicional: main siempre, otras ramas si `PROVISION_CRYPTO=true`. `env=prod` en main, `env=dev` en ramas. Artifact `crypto_audit_${BUILD_NUMBER}.json`. `error()` bloquea pipeline si Vault KO.

### Decisión arquitectónica open-core — DAY 150 (Consejo 8/8 + Founder)
- **Un solo binario por arquitectura.** Plugin system como mecanismo de licencias. Community = seed-client. Enterprise = plugins firmados activados por licencia en Vault.
- **`ARGUS_VAULT_ENABLED`** es el único separador compile-time. Solo controla qué `.cpp` linkea — ningún componente ve `#ifdef` en lógica de negocio.
- **`ICryptoProvider` interfaz abstracta** con `SeedFileProvider` (community) y `VaultProvider` (enterprise). Factoría `CryptoProvider::create()` es el único punto de decisión.
- **Cache cifrada obligatoria en producción.** Seed maestra en texto plano: JAMÁS. Sin cifrado de disco → sin cache → Vault obligatorio.

### Decisión autonomía extendida Opción D — DAY 150 (Consejo 8/8)
- **TTL = ventana de renovación preferente, nunca fecha de muerte.** La clave expira solo por revocación explícita firmada desde Vault, EMECAS, o tamper detection. Nunca por el paso del tiempo.
- **Firewall default-deny para tráfico nuevo** en modo EXTENDED_AUTONOMY — más agresivo, no menos.
- **Reconciliación obligatoria** al recuperar Vault — no vuelve a NORMAL sin handshake.
- **Circuit breaker configurable** (default 30 días) con alerta progresiva.
- **Logs firmados locales** con flag `EXTENDED_AUTONOMY=1` durante autonomía.

### DEBT-CRYPTO-STAMPEDE-001 — implementada en vault_client.cpp
- **Status:** ✅ CERRADO DAY 150 — jitter `component_index * 500ms + rand(0..1000ms)` implementado.

## ✅ CERRADO DAY 149

### DEBT-PARQUET-SCHEMA-001 — Schema Arrow v1.0
- **Status:** ✅ CERRADO DAY 149 — **Tag:** `v0.7.2-parquet-schema-001` · PR #62
- **Fix:** Schema Arrow ml_detector_events (15 fields) y firewall_acl_events (7 fields). Tipos acordados Consejo 8/8: int64 timestamps ns, float32 scores, dict(utf8) IDs, int8 enums. Converter CSV→Parquet (Snappy), validación roundtrip. 207,122 filas / 53 días. Ratio 11-12x ml-detector, 1.5x firewall. `make parquet-convert` + `make test-parquet` como dependencia de `test-all`.
- **DEBT-PARQUET-TIMESTAMP-NS-001 registrada:** firewall-acl-agent produce ms, workaround ms×1_000_000 en writer. Fix real: modificar firewall-acl-agent para emitir ns en origen. P2.

### DEBT-CRYPTO-MATERIAL-STORAGE-001 — Vault dev mode + K_pseudo
- **Status:** ✅ CERRADO DAY 149 — **Tag:** mergeado en main · PR #64
- **Fix:** Vault v2.0.0 instalado en Vagrantfile (all-dependencies, idempotente). `scripts/vault/prototype_k_pseudo.sh` valida: KV v2 `argus/k_pseudo`, HMAC-SHA256 determinismo OK, aislamiento K OK, post-destroy irrecuperable. Evidencia técnica para DEBT-LEGAL-DATA-RETENTION-001.

### DEBT-VAULT-PROVISION-PROD-001 — Vault/Ansible/Jinja2/Jenkins en Vagrant
- **Status:** ✅ CERRADO DAY 149 — PR #65
- **Fix:** Vault runtime en `vagrant/hardened-x86/Vagrantfile` y `vagrant/hardened-arm64/Vagrantfile` (BSR axiom respetado, sin compiler). Ansible + Jinja2 + Jenkins en `Vagrantfile` dev (solo dev, ADR-039). Principio: Ansible/Jenkins orquestan DESDE dev HACIA prod.

### Ansible + Jinja2 pipeline CI/CD — DAY 149
- **Status:** ✅ COMPLETADO DAY 149 — PRs #66, #67
- `ansible/inventory/{dev,prod}.yml`, `ansible/group_vars/{argus_dev,argus_prod}.yml`
- `ansible/templates/{sniffer,ml_detector_config,rag_logger_config}.json.j2`
- `ansible/playbooks/deploy_configs.yml` — ejecutado en VM: 9 OK, 3 changed, 0 failed
- `make deploy-configs` (dev) + `make deploy-configs-prod` (prod)
- Jenkins stage "Deploy Configs" entre Quick Check y ODR

### ADR-044 — CI/CD Crypto Pipeline
- **Status:** ✅ DEFINIDO DAY 149 — Consejo 8/8 aprobado
- Jenkins como entropy orchestrator, Vault como única autoridad criptográfica
- common/vault_client módulo C++20 interno (no plugin), cache tmpfs TTL, etcd barrera pre-arranque
- Paths por familia (ADR-021): `argus/{env}/families/family_{A,B,C}/seed`
- etcd-server excepción bootstrap. TODO O NADA con cache como extensión razonable.
- Rotación manual para FEDER. FailureAction=poweroff ELIMINADO — pipeline offline + alerta CRITICAL.
- Edge nodes autónomos: siguen operando si servidor central cae. TTL cache 72h prod.

### Paper Abstract v24 — DAY 149
- **Status:** ✅ CERRADO DAY 149 — PR #63
- "are complementary" → "are architecturally complementary by design"
- Consejo DAY 148 P1 refinamiento 8/8. No subido a arXiv — acumular.

## ✅ CERRADO DAY 148

### DEBT-IRP-FLOAT-TYPES-001 — Unificar tipos score float/double
- **Status:** ✅ CERRADO DAY 148 — **Commits:** `21b52347` (fix) · `82e81c3f` (untrack symlinks)
- **Fix:** `IrpConfig::threat_score_threshold`: `double 0.95` → `float 0.95f`. Consistente con `Detection::confidence` (protobuf `float`). Parche IEEE 754 (`static_cast<double>(...) < threshold - 1e-6`) eliminado de `batch_processor.cpp` `should_auto_isolate()`. Comparación directa `float < float`.
- **Decisión técnica:** `float` correcto para scores de salida del clasificador ML (0.0-1.0). `double` se mantiene en features de entrada del proto (mediciones de paquetes). Contrato protobuf no modificado.
- **EMECAS:** `make PROFILE=production test-all` — ALL TESTS COMPLETE.
- **Rama:** `fix/debt-irp-float-types-001` → PR #58 → main.

### Paper Draft v23 — DAY 148
- **Status:** ✅ CERRADO DAY 148
- **Cambios:** §8.13 párrafo offline validation (suricata -r -k none, 0 ET signatures). §8.14 framing taxonómico (decision architecture taxonomies, measurement layer, telemetry, observability does not imply classification). §10 Future Work 5 subsecciones (baremetal, corpus, acrl, hardened, Zeek Phase 2 detect-botnets.zeek). Tabla §8.2 fila Zeek 8.1.2. Abstract v23 con complementariedad tres paradigmas.
- **arXiv replace:** v19→v23 submitted como v3 (submit/7576269).

### Experimento Suricata offline — DAY 148 (validación irrefutable)
- **Status:** ✅ COMPLETADO DAY 148
- **Protocolo:** `suricata -r botnet-capture-20110810-neris.pcap -S /var/lib/suricata/rules/suricata.rules -k none`. 323,154 paquetes procesados directamente desde pcap. Sin infraestructura live-capture.
- **Ruleset:** 50,010 reglas ET Open (suricata-update 11 Mayo 2026): 251 IRC, 475 botnet/C2, 853 trojan.
- **Resultado:** 0 firmas ET externas disparadas. 128 alertas internas de motor (stream anomalies, protocol detection) — ninguna constituye detección de amenaza. `eve.json` confirma 0 eventos `event_type: alert` de firma ET.
- **Significado:** Elimina throughput, packet loss y timing como explicaciones alternativas al resultado DAY 146. Conclusión irrefutable: el gap es de cobertura de ruleset, no de metodología.
- **Satisface criterio Kimi** (P1 bloqueante Consejo DAY 147): ✅

### fix(.gitignore) + untrack — DAY 148
- **Status:** ✅ CERRADO DAY 148 — **Commit:** `69cdf144`
- Excluir `protocol-EMECAS-output-*.md`, `docs/argus_ndr_v*.pdf`, `docs/latex/*.zip`.
- Untrack build symlinks: `etcd-server/build`, `rag-ingester/build`, `tools/build`.
- Vagrantfile suricata-comparative: `mkdir -p suricata-offline suricata-nochecksum` en provision.

---

## ✅ CERRADO DAY 147

### Bug fix pipeline-status — pgrep fallback para procesos huérfanos
- **Status:** ✅ CERRADO DAY 147 — **Commit:** `42c04b06`
- **Problema:** sniffer PID visible en `pipeline-health` pero STOPPED en `pipeline-status` (proceso huérfano fuera de tmux).
- **Fix:** OR lógico `tmux has-session || pgrep -x <binary>` para los 6 componentes. Script `fix_pipeline_status.py`.
- **Test de cierre:** `make pipeline-status` muestra 6/6 ✅ incluyendo procesos huérfanos.

### Paper v21 — §8.13 hallazgos reales DAY 147
- **Status:** ✅ CERRADO DAY 147 — **Commit:** `a7bfa0bb`
- **Contenido:** búsqueda infructuosa ruleset ET Open 2011 (Wayback Machine, GitHub ET, SecurityOnion/ossim). Hallazgo HTTP C2: Neris escenario 42 usa HTTP C2, no solo IRC — paradigma gap más profundo que signature aging solo. Añade @article{asad2023perspective} (Springer 2023, DOI 10.1007/s10207-023-00794-9).
- **Script:** `upgrade_to_v21.py` — 7/7 verificaciones verdes.

### Experimento comparativo Zeek 8.1.2 vs aRGus NDR — DAY 147 (tres paradigmas)
- **Status:** ✅ COMPLETADO DAY 147 — **Commit:** `[pending git commit tras branch merge]`
- **Infraestructura:** `experiments/zeek-comparative/` — Vagrantfile (debian/bookworm64, 8192MB, 6vCPU, VirtIO), `parse_results_zeek_v2.py`, `makefile_targets.mk`.
- **Protocolo:** Zeek 8.1.2 en modo offline (`zeek -r neris.pcap local`), scripts por defecto, sin tuning. Tres runs (10/50/100 Mbps) — resultado determinístico idéntico en los tres.

**Resultados (CTU-13 Neris, ground truth: 147.32.84.165, 646 flows maliciosos):**

| Sistema | Paradigma | TP | FP | F1 | Precision | Recall |
|---------|-----------|-----|-----|-----|-----------|--------|
| Suricata 6.0.10 | Signature (ET Open) | 0 | 0 | 0.000 | — | 0.000 |
| Zeek 8.1.2 (default) | Scripted behavioral | 14 | 0 | 0.042 | **1.000** | 0.022 |
| **aRGus NDR** | ML behavioral | **646** | 2 | **0.9985** | 0.997 | **1.000** |

**Hallazgos científicos clave:**
- Zeek Precision=1.000: cada alerta identifica correctamente el host malicioso. Los 6 "FP" originales son CaptureLoss (infraestructura, excluidos de métricas corregidas).
- `weird.log` (182 eventos en host malicioso): `irc_invalid_command:30`, `bad_HTTP_request:31`, `empty_http_request:31`, `unknown_dce_rpc_auth_type:33`, `premature_connection_reuse:28`. Zeek observa todo el perfil behavioral sin alertar.
- `irc_invalid_command:30` confirma IRC presente en la captura — refuta parcialmente el README que describe solo HTTP C2.
- Distinción central: Zeek es una plataforma de observabilidad de red (measurement layer). aRGus es un clasificador behavioral (classification layer). No son competidores — son capas distintas.

**Paper v22:** §8.14 "Three Paradigms" — dos tablas (detección + visibilidad Zeek), análisis espectro paradigmas, §13 reproducibilidad Zeek.
**Scripts creados:** `setup_zeek_experiment.py`, `fix_zeek_makefile.py`, `fix_zeek_offline.py`, `parse_results_zeek_v2.py`, `upgrade_to_v22.py`.

## ✅ CERRADO DAY 146

### DEBT-IRP-TMPFILES-001 — tmpfiles.d para /run/argus/irp/
- **Status:** ✅ CERRADO DAY 146
- **Fix:** `tools/provision.sh` línea 1250: instala `/etc/tmpfiles.d/argus.conf` con `d /run/argus/irp 0700 argus argus -`. `/run/argus/irp` se recrea automáticamente en cada reboot via `systemd-tmpfiles`. Sin intervención manual.
- **Test de cierre:** reboot VM → `/run/argus/irp/` existe con permisos 0700 → dry-run IRP PASSED.

### DEBT-IRP-IPSET-TMP-001 — ipset_wrapper.cpp usa /tmp
- **Status:** ✅ CERRADO DAY 146
- **Fix:** `firewall-acl-agent/src/core/ipset_wrapper.cpp` líneas 322, 391: `/tmp/ipset_restore.tmp` → `/run/argus/irp/ipset_restore.tmp` y `/tmp/ipset_delete.tmp` → `/run/argus/irp/ipset_delete.tmp`. Firewall recompilado OK (debug).
- **Test de cierre:** `grep -r '/tmp' firewall-acl-agent/src/` = 0 resultados (excluido código comentado).

### DEBT-BOOTSTRAP-SNIFFER-VERIFY-001 — sleep insuficiente en sniffer-start
- **Status:** ✅ CERRADO DAY 146
- **Fix:** `Makefile` líneas 610, 623: `sleep 2` → `sleep 4` en `sniffer-start` y `sniffer-libpcap-start`. Línea 267: verificación real del sniffer antes del banner — exit 1 si STOPPED, no falso positivo.
- **Test de cierre:** EMECAS completo — pipeline-status muestra sniffer RUNNING tras bootstrap.

### DEBT-EMECAS-VERIFICATION-001 — párrafo README para devs
- **Status:** ✅ CERRADO DAY 146
- **Fix:** `README.md` líneas 269-276: párrafo blockquote explicativo del protocolo EMECAS — qué hace, por qué existe, qué significa FAILED=0, comportamiento del sniffer (4s estabilización sesión tmux).
- **Test de cierre:** nuevo desarrollador puede seguir el protocolo sin ambigüedad.

### Experimento comparativo Suricata vs aRGus NDR — DAY 146
- **Status:** ✅ COMPLETADO DAY 146
- **Branch:** `main` → `v0.7.1-day146`
- **Commits:** `df19f1f8` (Vagrantfile) · `19295a7e` (run_experiment.sh) · `ff83b402` (up-argus/up-suricata) · `8e503815` (Makefile targets + parse_results.py) · `e1efbfbc` (resultado)

**Diseño experimental:**
- Suricata 6.0.10 + ET Open (50,010 reglas, Mayo 2026)
- VM idéntica a aRGus: `debian/bookworm64 12.20240905.1`, 8,192 MB, 6 vCPU, VirtIO NIC, VirtualBox 7.2
- Dataset: CTU-13 Neris (320,524 paquetes, 19,135 flows, ground truth: 147.32.84.165, 646 flows maliciosos)
- Topología: VM client → tcpreplay → VM suricata (eth2, promiscuo) — idéntica a aRGus DAY 145
- Velocidades: 10, 50, 100 Mbps

| Sistema | Reglas/Modelo | TP | FP | F1 | Recall |
|---------|--------------|-----|-----|-----|--------|
| **aRGus NDR** | ML behavioral (sintético) | 646 | 2 | **0.9985** | **1.0000** |
| Suricata 6.0.10 | 50,010 ET Open (Mayo 2026) | 0 | 0 | 0.0000 | 0.0000 |

| Target | Mbps real Suricata | Alertas | exit |
|--------|-------------------|---------|------|
| 10 Mbps | 9.99 | 0 | 0 |
| 50 Mbps | 19.43 | 0 | 0 |
| 100 Mbps | 18.82 | 0 | 0 |

**Interpretación científica:**
No es un fallo de Suricata. El motor procesó el tráfico correctamente (`decoder.pkts` confirmado en stats.log). Las reglas ET Open evolucionan — las firmas de 2011 (botnet Neris, IRC C2, SMB lateral movement) han sido retiradas del ruleset actual. aRGus detecta el patrón comportamental independientemente de la antigüedad de la amenaza porque fue entrenado con datos sintéticos que modelan comportamiento, no firmas específicas.

**Significado científico:**
Corrobora la tesis de Sommer & Paxson (2010): la detección basada en firmas requiere conocimiento previo del atacante; la detección comportamental no. Primera comparativa directa publicada entre un NDR ML embebido y un IDS de firmas en producción sobre el mismo dataset, hardware y topología.

**Pendiente:** repetir con ruleset ET Open histórico (~2011) para separar "firma nunca existió" de "firma retirada".

**Makefile targets nuevos:**
- `make up-argus` / `make up-suricata` / `make halt-argus` / `make halt-suricata`
- `make experiment-suricata-up/down/run/results/status`

**Paper:** Draft v20 — nueva §8.13 "Direct Experimental Comparison: aRGus NDR vs Suricata 6.0.10 on CTU-13 Neris". Tabla 6 (tab:comparison) actualizada con datos empíricos Suricata F1=0.000.

## ✅ CERRADO DAY 144
## ✅ COMPLETADO DAY 145

### ADR-029 Variant A vs B — Primer experimento comparativo x86 (DAY 145)
- **Status:** ✅ COMPLETADO DAY 145
- **Branch:** `feature/variant-b-libpcap @ e52870d5` → merge → `v0.7.0-variant-b`
- **Experimento:** CTU-13 Neris (320,524 paquetes, 19,135 flows) via `tcpreplay` a 10/50/100 Mbps. Pipeline completo 6/6. Solo el sniffer binario cambia entre runs.
- **Invariante:** mutex `CHECK_SNIFFER_MUTEX` — Variant A y B nunca simultáneas.

| Variante | Target | Mbps real | PPS | Duración (s) | exit |
|----------|--------|-----------|-----|--------------|------|
| A — eBPF | 10 Mbps | 8.86 | 8,040 | 39.86 | 0 |
| A — eBPF | 50 Mbps | 9.78 | 8,867 | 36.14 | 0 |
| A — eBPF | 100 Mbps | 10.12 | 9,178 | 34.92 | 0 |
| B — libpcap | 10 Mbps | 9.99 | 9,064 | 35.36 | 0 |
| B — libpcap | 50 Mbps | 19.43 | 17,614 | 18.19 | 0 |
| B — libpcap | 100 Mbps | 18.82 | 17,066 | 18.78 | 0 |

- **Hallazgo clave:** Variant B (libpcap) ~2× throughput de Variant A (eBPF) a 50/100 Mbps en VirtualBox virtio. Inversión del orden esperado — artefacto de emulación, no del pipeline. Causa: virtio no expone driver XDP nativo → eBPF cae a modo SKB genérico con overhead por paquete que libpcap no tiene. En hardware real con NIC XDP nativa (Intel ixgbe, Mellanox mlx5), se espera la inversión: eBPF > libpcap. **Este dato es la motivación empírica de la adquisición de hardware FEDER.**
- **Failed packets (2,630 en todos los runs):** Artefacto fijo del pcap CTU-13 Neris. Son frames jumbo del pcap original que superan el MTU 1500 de VirtualBox (`errno=90 EMSGSIZE`). Evidencias: (1) conteo idéntico en los 6 runs — si fuera saturación variaría; (2) los 320,524 successful son idénticos — propiedad del fichero, no de la red; (3) el rechazo ocurre en el cliente antes de llegar al defender — el sniffer nunca ve esos frames. **No son errores del pipeline.**
- **Equivalencia funcional A/B confirmada:** ambas variantes procesan el corpus Neris sin errores de pipeline.

### Bootstrap múltiple — DAY 145
- **Status:** ✅ COMPLETADO DAY 145
- `bootstrap` → alias de `bootstrap-x86-ebpf` (Variant A, referencia)
- `bootstrap-x86-ebpf` — pipeline completo con sniffer eBPF/XDP
- `bootstrap-x86-libpcap` — pipeline completo con sniffer libpcap (compila también `sniffer-libpcap`)
- `pipeline-start-x86-libpcap` — variante de pipeline-start que arranca Variant B

### Relay targets mejorados — DAY 145
- **Status:** ✅ COMPLETADO DAY 145
- `test-replay-neris-x86-ebpf` y `test-replay-neris-x86-libpcap` muestran resumen inline tras cada velocidad (grep de líneas relevantes del log). El banner final lista las 4 rutas de log generadas. Nota sobre MTU integrada en el output — no confunde al usuario.
- `pipeline-status` distingue: `RUNNING [Variant A — eBPF]`, `RUNNING [Variant B — libpcap]`, `INVARIANT VIOLATION` (ambos simultáneos), `STOPPED`.

### Paper Draft v19 — DAY 145
- **Status:** ✅ COMPLETADO DAY 145
- Nueva subsección §6 (ADR-029 Variant A vs B, tabla comparativa, interpretación virtio/SKB, valor científico).
- §10.9 actualizado con el artefacto virtio/XDP como limitación documentada.
- §11.17 extendido con el dato empírico como motivación FEDER hardware.
- §12 Reproducibility — comandos exactos para reproducir el experimento ADR-029.
- Abstract actualizado con párrafo nuevo sobre el hallazgo ADR-029.
- Acknowledgments: "132 days" → "145 days".



### DEBT-IRP-SIGCHLD-001 — Zombie reaper SA_NOCLDWAIT
- **Status:** ✅ CERRADO DAY 144 — **Commits:** `a44b7ab3`
- **Fix:** `sigaction(SIGCHLD, SA_NOCLDWAIT)` en `setup_signal_handlers()`. El kernel recoge hijos automáticamente sin handler ni polling. Una línea.
- **Test de cierre:** `SigchldTest.NoZombiesAfterNForks` — 20 forks con `/bin/true`, 500ms, cero `defunct` en `/proc`. PASSED.

### DEBT-IRP-AUTOISO-FALSE-001 — auto_isolate false por defecto
- **Status:** ✅ CERRADO DAY 144 — **Commits:** `a44b7ab3`
- **Fix:** `isolate.json` es la ÚNICA fuente de verdad. Campo `auto_isolate` obligatorio — si falta, `parse_irp()` lanza `runtime_error` con mensaje claro. Sin fallback silencioso. `provision.sh` falla con `exit 1` si el fichero fuente no existe. `parse_irp()` movida a `public` para testabilidad directa.
- **Consejo 8/8 unánime:** un FP sobre ventilador mecánico es un evento clínico, no un bug.
- **Tests de cierre:** `DefaultStructIsFalse`, `FileMissingThrows`, `MissingFieldThrows`, `ExplicitFalseIsRespected`, `ExplicitTrueIsRespected` — 5/5 PASSED.

### DEBT-IRP-BACKUP-DIR-001 — /tmp peligroso para artefactos IRP
- **Status:** ✅ CERRADO DAY 144 — **Commits:** `646713e7`
- **Fix:** artefactos nftables migrados a `/run/argus/irp/` (tmpfs, 0700 argus:argus). AppArmor actualizado: eliminadas reglas `/tmp/argus-*.nft`, añadidas `/run/argus/irp/**` y `/var/lib/argus/irp/**`. `provision.sh` crea ambos directorios. `isolate.hpp` default actualizado.
- **Deudas derivadas:** `DEBT-IRP-TMPFILES-001` (tmpfiles.d reboot) + `DEBT-IRP-IPSET-TMP-001` (ipset_wrapper.cpp).
- **Test de cierre:** dry-run → `backup=/run/argus/irp/argus-backup-*.nft`. `ls /tmp/argus-*` vacío. PASSED.

### DEBT-COMPILER-WARNINGS-CLEANUP-001 — ODR violations bajo LTO (parcial)
- **Status:** ✅ PARCIALMENTE CERRADO DAY 144 — **Commits:** `e52870d5`
- **Gate:** `make PROFILE=production all` detectó 4 categorías de ODR violations reales bajo `-flto -Werror`.
- **Fix 1:** anonymous namespace en `internal_trees_inline.hpp` + `traffic_trees_inline.hpp` — `tree_0[]`..`tree_99[]` con tipos distintos visibles cross-módulo.
- **Fix 2:** `contract_validator.h` incluía protobuf stale (`src/protobuf/`, noviembre 2025). Path corregido + `src/protobuf/` eliminado (40k líneas de código generado fuera del repo).
- **Fix 3:** `-UNDEBUG` en targets de test de rag-ingester, rag y etcd-server — `assert()` siempre activo en tests independientemente del PROFILE.
- **Nuevo invariante:** `make PROFILE=production all` — gate ODR pre-merge obligatorio. Confirmado: `ALL COMPONENTS BUILT [production]`.
- **Test de cierre:** `make PROFILE=production all` PASSED — 0 ODR violations.

### DEBT-EMECAS-VERIFICATION-001 — P2 post-merge
- **Status:** ✅ REGISTRADA — P2 post-merge
- **Descripción:** El protocolo EMECAS en sí es correcto. El checklist de verificación post-EMECAS debe documentar explícitamente que el banner `ALL TESTS COMPLETE` + `FAILED=0` son el veredicto autoritativo. Errores intermedios de bootstrap son transientes esperados por diseño. Añadir párrafo en README para desarrolladores.
- **Estimación:** 30 minutos post-merge.

## ✅ CERRADO DAY 143

### DEBT-IRP-NFTABLES-001 — sesión 3/3 (integración firewall-acl-agent + AppArmor)
- **Status:** ✅ CERRADO DAY 143 — **Commits:** `c6e3f4ab` `888bfcbd` `f1ab0c79` `e08f394d` `f00b1809` `7716423b`
- **Bloque 1:** `isolate.json` + `IsolateConfig` — campos `auto_isolate`, `threat_score_threshold`, `auto_isolate_event_types`, `isolate_interface`. Test `test_isolate_config` 9/9.
- **Bloque 2:** `firewall-acl-agent` — `IrpConfig`, `should_auto_isolate()` (función pura testeable), `check_auto_isolate()` con `fork()+execv()`. Mapeo `DetectionType→string`. Bug IEEE 754 detectado por tests y corregido con tolerancia `1e-6`.
- **Bloque 3:** AppArmor profile `argus.argus-network-isolate` — sintaxis validada, 7/7 perfiles enforce en hardened VM. `setup-apparmor.sh` actualizado.
- **Bloque 4:** `test_auto_isolate` 12/12 PASSED (10 unitarios + 2 integración fork/exec).
- **Regresiones EMECAS resueltas:** DEBT-BOOTSTRAP-ORDER-001 (check-build-artifacts separado) + firma `PcapBackend::open()` en 5 test files.
- **Invariante:** EMECAS verde. `make test-all` ALL TESTS COMPLETE.


---

## ✅ CERRADO DAY 142

### Regresión test_config_parser — safe_path path no compliant
- **Status:** ✅ CERRADO DAY 142 — **Commit:** `4bbc98ee`
- **Fix:** `test_config_parser` pasaba `/vagrant/rag-ingester/config/rag-ingester.json` a `ConfigParser::load()`. ADR-037 (safe_path) bloqueaba correctamente el path de dev. Fix: usar path de producción `/etc/ml-defender/rag-ingester/rag-ingester.json`. `test_config_parser_traversal` (ataques path traversal) ya pasaba — no tocado.
- **Invariante:** EMECAS verde — 8/8 tests rag-ingester PASSED.

### DEBT-IRP-NFTABLES-001 — sesiones 1/3 y 2/3
- **Status:** 🟡 60% — sesiones 1 y 2 cerradas — **Commits:** `6480e234` + `e8928612`
- **Sesión 1:** Binario `argus-network-isolate` C++20 creado en `tools/argus-network-isolate/`. Pasos 1-3: snapshot selectivo (solo tabla `argus_isolate`, excluye tablas iptables-managed con `xt match` incompatibles), generate_rules con whitelist IP/port configurable, validate_dry_run (`nft -c`). Config: `tools/argus-network-isolate/config/isolate.json`. Forense JSONL en `/var/log/argus/network-isolate-forensic.jsonl`.
- **Sesión 2:** Pasos 4-6: apply atómico (`nft -f`), timer `systemd-run --on-active=300s` idempotente (stop+reset-failed antes de crear), rollback robusto (elimina tabla `argus_isolate`, no toca tablas del sistema). Ciclo completo verificado en dev VM (eth2): NORMAL→ISOLATED→STATUS→ROLLBACK→NORMAL. SSH sobrevivió en todo momento (eth0 + whitelist).
- **Pendiente sesión 3:** integración `firewall-acl-agent` + AppArmor profile.
- **Makefile:** `argus-network-isolate-build`, `argus-network-isolate-install`, `argus-network-isolate-test`, `argus-network-isolate-clean`.

### EMECAS reproducibility — argus-network-isolate en pipeline-build + provision
- **Status:** ✅ CERRADO DAY 142 — **Commit:** `e3f5f9c4`
- **Fix:** Vagrantfile: `nftables` declarado explícitamente. `provision.sh`: instala `isolate.json` en `/etc/ml-defender/firewall-acl-agent/` + crea `/var/log/argus/`. Makefile: `argus-network-isolate-build` + `argus-network-isolate-install` en `pipeline-build`. `check-system-deps` verifica nftables + binario instalado.

### DEBT-VARIANT-B-BUFFER-SIZE-001 — pcap_create()+pcap_set_buffer_size()
- **Status:** ✅ CERRADO DAY 142 — **Commit:** `7c4dba58`
- **Fix:** `PcapBackend::open()` refactorizado de `pcap_open_live()` a `pcap_create()+pcap_set_buffer_size()+pcap_activate()`. `buffer_size_mb` del JSON ahora se aplica realmente. `CaptureBackend` interfaz actualizada con el parámetro. Crítico en ARM64/RPi donde el kernel default es 2MB vs 8MB configurado.
- **Test de cierre:** `[pcap] Variant B opened on eth1 buffer=8MB` verificado. `make test-all` sin regresión.

### DEBT-VARIANT-B-MUTEX-001 — exclusión mutua Variant A/B (Nivel 1)
- **Status:** ✅ CERRADO DAY 142 Nivel 1 — **Commit:** `9458a90d`
- **Fix:** `scripts/check-sniffer-mutex.sh` via sesiones tmux. Detecta si hay variant activa antes de arrancar otra. Variant A session: `sniffer`. Variant B session: `sniffer-libpcap`. Conflicto detectado → detiene variant activa + exit 1. Makefile: `sniffer-start` y `sniffer-libpcap-start` llaman al mutex. Nuevo target `sniffer-libpcap-start`.
- **NOTA:** Nivel 1 provisional. Ver `DEBT-MUTEX-ROBUST-001` post-FEDER.
- **Test de cierre:** Variant B activa + intento Variant A → violación detectada, Variant B detenida, exit 1. ✅

---

## ✅ CERRADO DAY 141

### Bug Makefile — dependencia seed-client-build implícita
- **Status:** ✅ CERRADO DAY 141 — **Commit:** `63a37d9d`

### DEBT-PCAP-CALLBACK-LIFETIME-DOC-001 — Contrato lifetime PcapCallbackData
- **Status:** ✅ CERRADO DAY 141 — **Commit:** `63a37d9d`

### DEBT-VARIANT-B-CONFIG-001 — JSON propio sniffer-libpcap + config-driven main
- **Status:** ✅ CERRADO DAY 141
- **Test de cierre:** `make sniffer-libpcap` — 0 warnings. `make test-all` — 9/9 PASSED. ✅

---

## ✅ CERRADO DAY 138

### DEBT-CAPTURE-BACKEND-ISP-001 — CaptureBackend interfaz mínima (ISP)
- **Status:** ✅ CERRADO DAY 138 — **Commit:** `1a7f723a`

### DEBT-VARIANT-B-PCAP-IMPL-001 — Pipeline completo libpcap
- **Status:** ✅ CERRADO DAY 138 — **Commits:** `22df0099` + `da1badf7`
- **Suite 8 tests — 8/8 PASSED en make test-all.**

---

## ✅ CERRADO DAY 134

### Pipeline E2E en hardened VM — check-prod-all PASSED
- **Status:** ✅ CERRADO DAY 134 — **Commits:** `f256e6f0` + `2e9a5b39`

### DEBT-KERNEL-COMPAT-001 · DEBT-PAPER-FUZZING-METRICS-001 · ADR-040 + ADR-041
- **Status:** ✅ CERRADO DAY 134

---

## ✅ CERRADO DAY 133

### Paper Draft v18 · DEBT-PROD-APPARMOR-COMPILER-BLOCK-001 · DEBT-PROD-FALCO-EXOTIC-PATHS-001 · Linux Capabilities
- **Status:** ✅ CERRADO DAY 133

---

## ✅ CERRADO DAY 130–132

DAY 132: DEBT-PROD-COMPAT-BASELINE-001 · README Prerequisites
DAY 130: DEBT-SYSTEMD-AUTOINSTALL-001 · DEBT-SAFE-EXEC-NULLBYTE-001 · DEBT-FUZZING-LIBFUZZER-001 · REGLA EMECAS
**Keypair activo:** `c76e5e10e2a5a5ebcbf249a2d36a2a18d88b05aa75552bb7042353221484cf90`

---

## ✅ CERRADO DAY 124–129

DAY 124: ADR-037 safe_path → v0.5.1-hardened
DAY 125-126: 8 deudas cerradas · lstat() pre-resolution · prefix fijo
DAY 127: resolve_config() · taxonomía safe_path
DAY 128: Snyk 18 findings · 5 property tests
DAY 129: CWE-78 CERRADO · EtcdClientHmac 9/9

---

## 🔴 DEUDAS ABIERTAS — Seguridad y arquitectura

### DEBT-GITIGNORE-VENDOR-PUB-001 — enterprise_vendor.pub huérfana en raíz (CERRADA DAY 173)
**Severidad:** 🟢 P3 (higiene, sin fuga)
**Estado:** ✅ CERRADA DAY 173 — commit `5c8dc37d`
`enterprise_vendor.pub` (clave pública huérfana de DAY 160, `b2ce9afc`) vivía trackeada en la raíz, distinta de la activa en `enterprise/` (correctamente ignorada por `.gitignore:268`). Verificado que NINGUNA clave privada estuvo nunca trackeada (`git log --all -- '*vendor.key'` vacío) — sin fuga. `git rm --cached` + borrado físico. La activa en `enterprise/` intacta.
**Test de cierre:** `git ls-files | grep enterprise_vendor.pub` solo devuelve la de `enterprise/` (ignorada). ✅


### DEBT-ARGUSPP-COUNTER-DUMP-001 — Volcado de contadores de aRGus a fichero parseable
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 171 (target DAY 172)
**Componente:** `sniffer` / `ml-detector` — stats periódicas

A diferencia de Suricata (`stats.log`) y Zeek (`conn.log`), aRGus NO expone sus contadores
de flujo/eventos en un fichero parseable que el verificador de paridad pueda leer como
fuente de verdad del data-plane. Es código nuevo (pequeño), no "leer un log que existe".
Necesario para que el health-check de huérfanos (`community_id.orphan_rate`,
DEBT-CORRELATION-SEED-GATE-001) tenga la cifra de aRGus con la que comparar.

**Test de cierre:** aRGus vuelca stats periódicas a fichero parseable (TSV/JSON). El
verificador de paridad lo lee sin `vagrant ssh` a stdout. Contadores coherentes con el TSV
de community_id.
**Estimación:** 1 sesión (DAY 172).


### DEBT-IRP-NFTABLES-001 — sesión 3/3 pendiente
**Severidad:** 🔴 Alta — P0 pre-FEDER
**Estado:** 🟡 60% — sesiones 1/3 y 2/3 CERRADAS — DAY 142
**Componente:** `firewall-acl-agent` + `tools/argus-network-isolate/` + AppArmor

Pasos 1-6 implementados y verificados en dev VM. Pendiente sesión 3:
1. Añadir a `isolate.json`: `auto_isolate` (default true), `threat_score_threshold` (0.95), `auto_isolate_event_types` (ransomware, lateral_movement, c2_beacon).
2. En `firewall-acl-agent`: detectar umbral + tipo superado → `fork()+execv()` a `argus-network-isolate isolate --interface <iface>`.
3. Test integración: evento sintético score >= 0.95 + tipo correcto → aislamiento automático.
4. AppArmor profile `enforce` para `argus-network-isolate` (combinar perfiles Gemini + Kimi DAY 142).
5. Instalar binario en `provision.sh` para hardened VM.

**Decisiones de diseño aprobadas (Consejo 8/8 + founder DAY 142):**
- `auto_isolate: true` por defecto — instalar y funcionar.
- Criterio disparo: `threat_score >= 0.95 AND event_type IN (ransomware, lateral_movement, c2_beacon)` — señal multi-componente, nunca umbral único.
- `fork()+execv()` — el firewall-acl-agent nunca muere.
- AppArmor `enforce` desde el primer deploy.
- Rollback actual (eliminar solo `argus_isolate`) suficiente para FEDER.

**ADR relacionado:** ADR-042 IRP
**Estimación:** 1 sesión (sesión 3/3)

---

### DEBT-IRP-SIGCHLD-001 — Zombie reaper SA_NOCLDWAIT
**Severidad:** ✅ CERRADA DAY 144
**Estado:** CERRADO — ver sección DAY 144
**Componente:** `firewall-acl-agent/src/main.cpp`

`fork()+execv()` sin `wait()` genera zombies acumulados en ataques persistentes.
Fix: `sigaction(SIGCHLD, SA_NOCLDWAIT)` al inicializar `firewall-acl-agent` —
el kernel recoge los hijos automáticamente sin handler ni polling.
Es el mecanismo más cercano al kernel. Una línea. Sin threads adicionales.

**Consejo 8/8 DAY 143:** SA_NOCLDWAIT (Qwen) es la solución más kernel-centric.
**Test de cierre:** N disparos IRP en loop → `ps aux | grep -c defunct` = 0.
**Estimación:** 30 minutos pre-merge.

---

### DEBT-IRP-AUTOISO-FALSE-001 — auto_isolate false por defecto
**Severidad:** ✅ CERRADA DAY 144
**Estado:** CERRADO — ver sección DAY 144
**Componente:** `tools/argus-network-isolate/config/isolate.json` + documentación

**Consejo 8/8 DAY 143 — UNÁNIME:** `auto_isolate: false` por defecto en producción
hospitalaria. Un ventilador mecánico o bomba de infusión no puede quedar aislado
por señal única sin confirmación humana explícita. "Instalar y funcionar" es válido
para entornos SOHO — inaceptable para hospitales sin onboarding explícito.

Cambio: `isolate.json` default → `false`. Añadir WARNING prominente al arrancar
`firewall-acl-agent` con IRP desactivado. Activar requiere acto explícito y consciente
del administrador tras configurar `whitelist_ips` con activos críticos.

La regla DAY 142 ("auto_isolate: true por defecto") queda **REEMPLAZADA** por esta.

**Test de cierre:** `vagrant destroy && vagrant up && make bootstrap` → IRP arranca
con `auto_isolate: false` y loguea WARNING visible.
**Estimación:** 1 hora pre-merge.

---

### DEBT-IRP-BACKUP-DIR-001 — /tmp peligroso para artefactos IRP
**Severidad:** ✅ CERRADA DAY 144
**Estado:** CERRADO — ver sección DAY 144
**Componente:** `tools/argus-network-isolate/isolate.cpp` + AppArmor profile

**Consejo 8/8 DAY 143 — UNÁNIME:** `/tmp/argus-*.nft` es un vector.
Glob en `/tmp` permite interferencia por race condition o symlink attack.

Fix:
- Artefactos transaccionales volátiles → `/run/argus/irp/` (tmpfs, desaparece en reboot)
- Estado persistente → `/var/lib/argus/irp/`
- Permisos: `0700 argus:argus`
- AppArmor: eliminar reglas `/tmp/**`, añadir `/run/argus/irp/**` y `/var/lib/argus/irp/**`
- Falco: vigilar ambas rutas — escritura por proceso no autorizado = alerta

**Test de cierre:** AppArmor en enforce + dry-run IRP → artefactos en `/run/argus/irp/`.
`ls /tmp/argus-*` vacío.
**Estimación:** 2 horas pre-merge.

---

### DEBT-IRP-TMPFILES-001 — tmpfiles.d para /run/argus/irp/
**Severidad:** 🟡 P1 post-merge
**Estado:** ABIERTO — DAY 144
**Componente:** `tools/provision.sh` + configuración systemd

`/run/argus/irp/` es tmpfs — desaparece en cada reboot. En producción, el directorio debe recrearse automáticamente al arrancar. Fix: fichero `tmpfiles.d` en `/etc/tmpfiles.d/argus-irp.conf`:d /run/argus/irp 0700 argus argus -O en `provision.sh`: `systemd-tmpfiles --create` tras instalación.

**Test de cierre:** reboot → `/run/argus/irp/` existe con permisos correctos → dry-run IRP PASSED.
**Estimación:** 30 minutos post-merge.

---

### DEBT-IRP-IPSET-TMP-001 — ipset_wrapper.cpp usa /tmp
**Severidad:** 🟡 P1 post-merge
**Estado:** ABIERTO — DAY 144
**Componente:** `firewall-acl-agent/src/core/ipset_wrapper.cpp`

`ipset_wrapper.cpp` usa `/tmp/ipset_restore.tmp` y `/tmp/ipset_delete.tmp`. Scope distinto al IRP (ipset, no nftables) pero mismo problema de seguridad. Migrar a `/run/argus/` con permisos apropiados.

**Test de cierre:** `grep -r '/tmp' firewall-acl-agent/src/` = 0 resultados (excluir .old/.backup).
**Estimación:** 1 hora post-merge.

---

### DEBT-IRP-FLOAT-TYPES-001 — Unificar tipos score float/double
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 143
**Componente:** `firewall-acl-agent/include/firewall/config_loader.hpp` + `batch_processor.cpp`

El bug IEEE 754 detectado por los tests DAY 143: `static_cast<double>(0.95f)` = `0.9499...`
Corregido con tolerancia `1e-6` — parche funcional pero no la solución de raíz.

El problema real: `IsolateConfig::threat_score_threshold` es `double` pero
`Detection::confidence` es `float`. Mezcla de tipos en lógica de decisión crítica.

Preguntas a responder antes del fix:
1. ¿Qué tipo produce exactamente el ml-detector? ¿float 32-bit o double 64-bit?
2. ¿Qué precisión tiene el score en el pipeline ZMQ → protobuf → BatchProcessor?
3. ¿Qué tipo es matemáticamente correcto para el score de un clasificador ML?

**Consejo DAY 143:** Dividido — Claude/Gemini/Grok/DeepSeek prefieren `float` consistente;
Mistral/Qwen prefieren `double` + tolerancia. ChatGPT propone enteros escalados (uint32_t)
para sistemas críticos. Resolver con análisis del pipeline completo antes de FEDER
porque los tests MITRE pueden revelar comportamientos en distribuciones fuera de CIC-IDS-2017.

**Test de cierre:** stress test con CTU-13 + pcap relay + MITRE → 0 disparos IRP
inesperados por error de precisión numérica.
**Estimación:** 1 sesión pre-FEDER.

---

### DEBT-IRP-PROB-CONJUNTA-001 — Función probabilidad conjunta multi-señal
**Severidad:** 🟡 P1 post-FEDER
**Estado:** ABIERTO — DAY 143
**Componente:** `firewall-acl-agent/src/core/` — nuevo módulo IrpDecisionEngine

**Consejo 8/8 DAY 143:** Dos señales AND no son suficientes para producción hospitalaria.
Arquitectura acordada: función de decisión que combina TODAS las señales disponibles
con sus pesos, produce una probabilidad conjunta, y la decisión queda completamente
auditada — se sabe exactamente qué señales contribuyeron y con qué peso.

Señales candidatas (no todas obligatorias):
- score >= threshold (necesaria)
- event_type IN lista (necesaria)
- src_ip NOT IN whitelist_assets_criticos (gate de seguridad)
- N eventos en ventana T segundos (correlación temporal — Qwen)
- confirmación segundo sensor ±5s (Falco, Suricata — Mistral)
- segmento de red del activo (Gemini — no escala globalmente)

La función de decisión debe ser: explicable, auditable, publicable en paper.
La probabilidad conjunta de todas las señales disponibles elimina el umbral binario.

**No implementar Gemini's topología por quirófano** — inviable mantener catálogo
de todos los hospitales del mundo.

**Registrado como:** IDEA-IRP-DECISION-MATRIX-001 (referencia cruzada DEBT-IRP-MULTI-SIGNAL-001)
**Test de cierre:** decisión IRP con ≥3 señales → log JSON con contribución de cada señal.
**Estimación:** 3 sesiones post-FEDER.

---

### DEBT-PROTO-DETECTION-TYPES-001 — Ampliar enum DetectionType
**Severidad:** 🟢 Baja — post-fase-MITRE/CTF
**Estado:** ABIERTO — DAY 143
**Componente:** `protobuf/network_security.proto`

`DetectionType` solo modela 4 tipos: DDOS, RANSOMWARE, SUSPICIOUS_TRAFFIC, INTERNAL_THREAT.
El mapeo actual en `should_auto_isolate()` usa aproximaciones:
`DETECTION_INTERNAL_THREAT → "lateral_movement"` y
`DETECTION_SUSPICIOUS_TRAFFIC → "c2_beacon"`.

Ampliar cuando el pipeline enfrente MITRE ATT&CK y CTFs reales y se observen
tipos de ataque no modelados. No antes — sin datos no hay diseño.

Opción B (ampliar proto) descartada conscientemente DAY 143 para no romper
compatibilidad con v0.6.0-hardened-variant-a.

**Test de cierre:** pipeline contra MITRE ATT&CK → 0 eventos "tipo no mapeado" en logs IRP.
**Estimación:** 1 sesión post-MITRE.


---

### DEBT-PARQUET-SCHEMA-001 — Schema Parquet ml-detector y firewall-acl-agent
**Severidad:** 🔴 P0 bloqueante
**Estado:** ABIERTO — DAY 147
**Componente:** `ml-detector` + `firewall-acl-agent` + pipeline de ingesta Neo4j

Schema candidato definido en ADR-0043 v4 D4b. Debe validarse contra los CSVs reales producidos por el pipeline en entorno Vagrant. Confirmar granularidad de eventos (por flow vs. por paquete) y política de registro (todos los eventos vs. solo alertas/denies). Sin schema validado no existe contrato de interfaz y el pipeline de ingesta Neo4j no puede implementarse.

**ADR relacionado:** ADR-0043 D4b
**Test de cierre:** schema Parquet candidato validado contra CSVs reales. Tipos Arrow confirmados. Volumen estimado por nodo por mes documentado.
**Estimación:** 1 sesión en Vagrant

---

### DEBT-VAULT-FEDERATION-001 — Offboarding de instalaciones GDPR
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 147
**Componente:** Vault local + Vault central + Neo4j

Procedimiento de offboarding cuando un cliente abandona la red aRGus: destrucción certificada del Vault local, política de retención de datos históricos pseudonimizados en Neo4j. La destrucción del Vault local convierte los datos en Neo4j en efectivamente irrecuperables (anonimización efectiva bajo GDPR). Requiere validación jurídica.

**ADR relacionado:** ADR-0043 D7, DEBT-LEGAL-DATA-RETENTION-001
**Test de cierre:** runbook de offboarding ejecutado en entorno de prueba. Confirmación de irrecuperabilidad de datos.
**Estimación:** 2 sesiones + validación jurídica

---

### DEBT-LEGAL-DATA-RETENTION-001 — Dictamen jurídico retención datos post-cliente
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 147
**Interlocutor:** Dr. Andrés Caro Lindo (UEx/INCIBE)

Pregunta específica para el jurista: ¿cuándo exactamente los datos pseudonimizados con HMAC-SHA256 dejan de ser datos personales bajo GDPR si la clave de reversión (K_pseudo) existe pero está técnicamente aislada en un Vault destruido certificadamente? La respuesta determina la política de retención histórica post-offboarding.

**ADR relacionado:** ADR-0043 D2, D7, D8
**Test de cierre:** dictamen jurídico documentado. Política de retención registrada en ADR-0043 o ADR complementario.
**Estimación:** gestión externa — no depende de implementación técnica

---

### DEBT-KPSEUDO-ROTATION-MIGRATION-001 — Migración Neo4j tras rotación K_pseudo
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 147
**Componente:** Vault local + Neo4j + pipeline de ingesta

La rotación de K_pseudo cambia todos los anon_id. El procedimiento de migración requiere: coordinación con drenado de batches en vuelo, actualización de relaciones :PREVIOUS_IDENTITY en Neo4j, atomicidad durante la migración, auditoría firmada del proceso. Las queries de evolución histórica a través de múltiples rotaciones requieren recursividad Cypher con límite de profundidad explícito.

**ADR relacionado:** ADR-0043 D3, ADR-004
**Test de cierre:** rotación K_pseudo en entorno de prueba con datos históricos. Continuidad de anon_id verificada via :PREVIOUS_IDENTITY. 0 entidades duplicadas.
**Estimación:** 2 sesiones

---

### DEBT-GDPR-ERASURE-001 — Flujo derecho al olvido GDPR Art. 17
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 147
**Componente:** instalación local + servidor central Neo4j + canal Ed25519

Implementar el flujo completo: (1) instalación local calcula anon_id = HMAC(K_pseudo, identidad_real), (2) borra registros en SQLite, (3) envía comando firmado Ed25519 al servidor central, (4) servidor ejecuta DELETE en Neo4j, (5) registra auditoría inmutable, (6) instalación recibe confirmación y certifica cumplimiento. Limitación conocida: si el mismo dispositivo generó múltiples anon_id por cambio de identidad primaria, el borrado de uno no alcanza automáticamente a los demás.

**ADR relacionado:** ADR-0043 D8
**Test de cierre:** solicitud de borrado E2E en entorno de prueba. Verificación de ausencia del anon_id en Neo4j. Auditoría firmada verificable.
**Estimación:** 2 sesiones + validación jurídica

---

### DEBT-KPSEUDO-HKDF-HIERARCHY-001 — Jerarquía HKDF para K_pseudo
**Severidad:** ⏳ P3 post-FEDER
**Estado:** ABIERTO — DAY 147
**Componente:** Vault local + función de pseudonimización en nodo

Derivar subclaves especializadas desde K_root usando HKDF (NIST SP 800-108): K_pseudo_host, K_pseudo_flow, K_pseudo_model. Reduce el radio de daño ante compromiso de subclave individual y permite rotación selectiva sin romper coherencia en otras dimensiones. Relevante especialmente para instalaciones de alto valor (hospitales universitarios, municipios grandes). Alineado con ADR-004 (cooldown y máximo 2 claves concurrentes).

**ADR relacionado:** ADR-0043 D3, ADR-004
**Test de cierre:** derivación HKDF en Vault local. Verificación de independencia entre subclaves. Rotación de K_pseudo_flow sin afectar K_pseudo_host.
**Estimación:** 1 sesión post-FEDER

---



### DEBT-PARQUET-TIMESTAMP-NS-001 — firewall-acl-agent produce ms
**Severidad:** 🟡 P2
**Estado:** ABIERTO — DAY 149
**Componente:** `firewall-acl-agent`
**Descripción:** firewall-acl-agent escribe timestamps en milisegundos. ml-detector escribe nanosegundos. Workaround: writer Parquet multiplica ×1_000_000. Fix correcto: modificar firewall-acl-agent para emitir ns directamente. Revisar rag-security si en algún momento consume Parquet directamente.
**Test de cierre:** `firewall_blocks.csv` timestamp en ns. Roundtrip sin conversión.
**Estimación:** 1h

### DEBT-VAULT-ENTROPY-MIXING-001 — Mezcla entropy externa post-FEDER
**Severidad:** 🟢 P2 post-FEDER
**Estado:** ABIERTO — DAY 149 (disidencia Grok/Gemini registrada)
**Descripción:** Para prod con hardware HSM/TPM: mezclar HKDF(Vault_output, getrandom()/RDRAND/TPM) antes de almacenar seed. Para FEDER: `vault write sys/tools/random` es suficiente (NIST SP 800-90A).
**Test de cierre:** provision_crypto.sh mezcla entropy en prod. Assert calidad entropy.
**Estimación:** 1 sesión post-FEDER

### DEBT-VAULT-HA-001 — Vault HA backend raft para producción
**Severidad:** 🟡 P1 post-FEDER
**Estado:** ABIERTO — DAY 149
**Descripción:** Backend `file` suficiente para dev/FEDER. Producción real requiere Vault HA con backend `raft` (3+ nodos). Dev y prod no deben ser idénticos — diferencial se mitiga con tests específicos.
**Test de cierre:** Vault HA 3 nodos. Kill del líder → failover < 5s → componentes siguen operativos.
**DAY318 (Alonso):** Vault puede caerse y aún no hemos hecho ni visto nada de Vault en HA. Hoy, con Vault caído, no
se pueden firmar manifiestos de protegidos nuevos (la verificación no depende de Vault: ADR-060, F-A). Va con PR2.
**Estimación:** 2 sesiones post-FEDER

### DEBT-CRYPTO-STAMPEDE-001 — Jitter startup en vault_client
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 149 (AQ2 ChatGPT)
**Componente:** `common/vault_client`
**Descripción:** Si N componentes arrancan simultáneamente, todos hacen GET a Vault en el mismo instante. Necesita jitter: `component_index * 500ms + rand(0-1000ms)`.
**Test de cierre:** 6 componentes arranque simultáneo → Vault no ve burst. Latencia P99 < 2s.
**Estimación:** 30min al implementar vault_client

### DEBT-CRYPTO-AUDIT-FINGERPRINT-001 — Fingerprint en etcd crypto_ready
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 149 (AQ3 ChatGPT + Kimi corrección)
**Componente:** `common/vault_client` + etcd
**Descripción:** Al registrar crypto_ready, incluir fingerprint = sha256(pk) [clave pública, no seed]. key_version, family, derivation_timestamp. NO material sensible en logs.
**Test de cierre:** etcd contiene {component, crypto_ready, key_version, family, fingerprint, timestamp} por componente.
**Estimación:** 1h al implementar vault_client

### DEBT-CRYPTO-HEARTBEAT-001 — Heartbeat periódico post-crypto_ready
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 149 (AQ4 ChatGPT + Kimi spec)
**Componente:** `common/vault_client` + etcd
**Descripción:** Lease etcd TTL=10s, keepalive cada 5s. Si componente no renueva en 10s → offline. Alerta si >2 componentes pierden lease simultáneamente.
**Test de cierre:** Kill componente → etcd detecta en ≤10s. Pipeline alerta.
**Estimación:** 1h al implementar vault_client

### DEBT-ALERTING-EDGE-SOS-001 — Webhook SOS desde edge cuando servidor central offline
**Severidad:** 🔴 P1 pre-FEDER
**Estado:** ABIERTO — DAY 149
**Componente:** `scripts/alerts/sos_vault_unreachable.sh` + Ansible group_vars
**Descripción:** Cuando Vault está caído y cache TTL se degrada, el nodo edge debe alertar via webhook configurable (Discord, Telegram, email, WhatsApp Business API) directamente desde el edge — sin depender del servidor central. Escalado por gravedad según TTL restante:
- TTL > 48h: INFO log local
- TTL < 48h: WARN → Discord/Telegram/email
- TTL < 24h: CRITICAL → todos los canales + retry cada hora
- TTL = 0h: último intento antes de exit(1)
Configurado via `ansible/group_vars/prod.yml` por cliente (discord_webhook, telegram_bot_token, email_to, etc.).
**Test de cierre:** Simular Vault caído → alerta llega a Discord/Telegram en < 1min.
**Estimación:** 1 sesión pre-FEDER

### DEBT-CRYPTO-AUTONOMY-001 — Máquina de estados autonomía extendida
**Severidad:** 🔴 P1 pre-FEDER
**Estado:** ABIERTO — DAY 150 (Opción D Consejo 8/8)
**Componente:** `common/vault_client.cpp` + todos los componentes

Implementar máquina de estados formal:
```
NORMAL → EXTENDED_AUTONOMY → RECONCILIATION → REVOKED
```
- `NORMAL`: Vault responde, clave vigente, renovación periódica.
- `EXTENDED_AUTONOMY`: Vault inaccesible > TTL. Continúa operando. Log CRITICAL cada 15 min. Webhook SOS. Intentos renovación cada 5 min en background.
- `RECONCILIATION`: Vault recuperado. Envía `key_version` actual. Valida antes de volver a NORMAL.
- `REVOKED`: Revocación explícita firmada recibida. Descarga nueva clave. EMECAS si necesario.

Invalidación de clave SOLO por: revocación explícita firmada desde Vault, EMECAS, tamper detection. NUNCA por TTL.
Circuit breaker configurable (default 30 días) con alerta progresiva.
Logs firmados locales con flag `EXTENDED_AUTONOMY=1` para cadena forense.

**Test de cierre:** Kill Vault → componente entra en EXTENDED_AUTONOMY + SOS webhook. Recuperar Vault → RECONCILIATION → NORMAL. Revocación explícita → REVOKED.
**Estimación:** 2 sesiones

---

### DEBT-FIREWALL-AUTONOMY-MODE-001 — Firewall default-deny en EXTENDED_AUTONOMY
**Severidad:** 🔴 P1 pre-FEDER
**Estado:** ABIERTO — DAY 150 (Consejo 8/8 + Founder)
**Componente:** `firewall-acl-agent`

Cuando `vault_client` entra en `EXTENDED_AUTONOMY`, `firewall-acl-agent` debe:
1. Cambiar política a default-deny para tráfico nuevo (solo flujos establecidos permitidos)
2. Umbral ML más sensible (más FP aceptables, cero FN)
3. Logging en nivel DEBUG — retención máxima local
4. Todos los eventos Parquet con `EXTENDED_AUTONOMY=1`
5. Al volver a NORMAL: restaurar política original + sincronizar logs

La pérdida de Vault es un indicador de ataque inminente, no una razón para relajar la defensa.

**Test de cierre:** Vault KO → firewall en default-deny → tráfico nuevo bloqueado → flujos establecidos pasan. Vault recuperado → política restaurada.
**Estimación:** 1 sesión

---

### DEBT-CRYPTO-REVOCATION-LOCAL-001 — Revocación offline sin Vault
**Severidad:** 🟡 P1 post-FEDER
**Estado:** ABIERTO — DAY 150 (Founder + Claude)
**Componente:** `common/vault_client` + herramienta administrador

Si Vault es inaccesible y el administrador del hospital necesita invalidar claves comprometidas, necesita mecanismo local: fichero firmado con clave offline del administrador (air-gapped) que el pipeline reconoce como orden de revocación. Complemento simétrico a la autonomía edge.

Formato: `/var/lib/argus/emergency-revocation.json` firmado con clave Ed25519 del administrador.
El pipeline verifica firma antes de procesar la revocación.

**Test de cierre:** Vault KO → fichero de revocación firmado → pipeline entra en REVOKED → descarga nueva clave cuando Vault vuelve.
**Estimación:** 1 sesión post-FEDER

---

### DEBT-CRYPTO-RECONCILIATION-001 — Handshake de validación al recuperar Vault
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** ABIERTO — DAY 150 (Kimi/Consejo 8/8)
**Componente:** `common/vault_client`

Al detectar que Vault vuelve a estar disponible:
1. El nodo envía su `key_version` actual a Vault
2. Vault responde: `VALID` → vuelve a NORMAL; `REVOKED` → descarga nueva clave y rota; `UNKNOWN` → EMECAS
3. No vuelve a NORMAL sin handshake completado
4. Logs del período de autonomía se sincronizan al central
5. Operador recibe resumen del período de autonomía extendida

Previene que un atacante que suplante Vault induzca fin prematuro del modo seguro.

**Test de cierre:** Vault KO → EXTENDED_AUTONOMY → Vault recuperado → RECONCILIATION → `key_version` validada → NORMAL. Vault suplantado → RECONCILIATION rechazada → sigue en EXTENDED_AUTONOMY.
**Estimación:** 1 sesión

---

### DEBT-CRYPTO-CACHE-PERSISTENT-PROD-001 — Cache persistente cifrada en producción edge
**Severidad:** 🔴 P1 pre-FEDER
**Estado:** ABIERTO — DAY 150 (Consejo 8/8)
**Componente:** `common/vault_client` + Ansible/Jinja2

- **Dev / EMECAS:** `/run/argus/crypto-cache/` — tmpfs, se pierde en destroy. Correcto por diseño.
- **Prod edge:** `/var/lib/argus/{component}/crypto-cache/` — persistente, permisos 0600, propietario `argus:argus`.

**Precondición obligatoria:** Ansible verifica que el filesystem está cifrado (LUKS/dm-crypt) antes de habilitar cache persistente. Si no hay cifrado → despliegue falla con error explícito. Seed maestra en texto plano es inaceptable bajo cualquier circunstancia.

**Advertencia en docs:** sin TPM/LUKS, cache persistente = seed en disco plano. La opción de Vault obligatorio en cada arranque es preferible en ese caso.

`VaultClientConfig.cache_dir` ya es configurable — solo requiere Ansible/Jinja2 que inyecte el path correcto según ambiente.

**Test de cierre:** deploy prod → Ansible verifica LUKS → cache en `/var/lib/argus/` → reboot → pipeline arranca sin Vault → cache válida usada → WARN en log.
**Estimación:** 1 sesión

---

### DEBT-EMECAS-DUAL-COMPILATION-001 — CI compila ARGUS_VAULT_ENABLED ON y OFF
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 150 (DeepSeek/Consejo 8/8)
**Componente:** Jenkinsfile + Makefile

El pipeline EMECAS debe compilar AMBAS variantes en cada build:
- `ARGUS_VAULT_ENABLED=OFF` (community, seed-client)
- `ARGUS_VAULT_ENABLED=ON` (enterprise, VaultClient)

Cualquier error de compilación o enlace en la rama enterprise aparecerá inmediatamente.
Elimina la divergencia silenciosa — si un PR rompe community, el build rojo lo detecta.

Jenkinsfile: dos stages paralelos `Test Community` y `Test Enterprise`.
Makefile: targets `vault-client-build-community` y `vault-client-build-enterprise`.

**Test de cierre:** PR que rompe community → CI rojo. PR que rompe enterprise → CI rojo. Ambas variantes compilan y tests pasan → CI verde.
**Estimación:** 1 sesión

---


### ADR-045 — VaultClient Decomposition by Composition
**Estado:** ✅ APROBADO DAY 151 — Consejo 8/8 + Founder | **Implementación:** DAY 153+
**Descripción:** VaultClient se descompone en interfaces inyectables para eliminar el monolito:
- `IVaultTransport` → HTTP a Vault API
- `ICacheManager` → tmpfs, TTL, mlock, permisos
- `IEtcdRegistrar` → registro + keepalive
- `ICryptoDeriver` → KDF + sign_seed_keypair
- `IJitterStrategy` → anti-stampede
- `CryptoAutonomyStateMachine` → estados operativos

`VaultProvider` las compone. Cada responsabilidad testeable en aislamiento sin Vault, sin red, sin etcd. Independencia de proveedor: hoy Vault, mañana lo que sea, pasado mañana el nuestro propio. Documentado en `docs/adr/ADR-045-vaultclient-decomposition.md`.

**Test de cierre:** cada interfaz testeada con mock independiente. `make test-all` verde.
**Estimación:** DAY 153 (IVaultTransport + ICacheManager) + DAY 154 (IEtcdRegistrar + ICryptoDeriver)

---

### DEBT-LICENSE-VAULT-001 — Servidor de licencias en Vault
**Severidad:** 🟡 P2 post-FEDER
**Estado:** ABIERTO — DAY 150 (Founder + DeepSeek)
**Componente:** Vault + plugin system

Junto con las seeds, Vault contiene `argus/{env}/features/license` — objeto firmado que habilita/deshabilita plugins enterprise. El binario es el mismo; lo que cambia es qué plugins se descargan y activan según la licencia.

```json
{
  "edition": "enterprise",
  "features": ["vault_crypto", "neo4j_graph", "opencanary", "falco_actuation"],
  "valid_until": "2027-12-31",
  "installation_id": "hospital-badajoz-001"
}
```

Licencia firmada con clave Ed25519 offline del vendor. El plugin-loader verifica firma antes de cargar cualquier plugin enterprise.

**Test de cierre:** licencia community → plugins enterprise no se cargan. Licencia enterprise → plugins enterprise disponibles. Licencia expirada → plugins enterprise deshabilitados + alerta SOS.
**Estimación:** 2 sesiones post-FEDER

---

### DEBT-PLUGIN-ENTERPRISE-001 — Definir plugins enterprise vs community
**Severidad:** 🟡 P2 post-FEDER
**Estado:** ABIERTO — DAY 150
**Componente:** plugin system + docs/OPEN_CORE.md

Definir formalmente qué módulos van detrás de licencia enterprise:
- **Community:** pipeline C++20 completo, seed-client, AppArmor básico, Falco reglas básicas, argus-network-isolate
- **Enterprise (plugins firmados):** VaultClient (governance criptográfico), Neo4j connector (graph analytics), OpenCanary (honeypot/deception), Falco actuation avanzado (JA3/JA4, forensic chain)

La detección ML (F1=0.9985) es idéntica en ambas ediciones. La separación es governance, operabilidad y escalabilidad — nunca capacidad de detección.

Crear `docs/OPEN_CORE.md` con la matriz de funcionalidades y la regla de diseño:
> "Todo lo que afecta a la precisión de detección debe ser idéntico en community y enterprise."

**Test de cierre:** docs/OPEN_CORE.md creado. Matrix de features documentada. ADR-045 Open-Core Feature Flags creado.
**Estimación:** 1 sesión




### DEBT-KEYPAIR-LIFECYCLE-PROD-001 — Ciclo de vida keypair en producción FEDER
**Severidad:** 🟡 P1 pre-FEDER
**Estado:** NUEVA — DAY 156 (Consejo 8/8 unánime)
**Componente:** `provision.sh` + Ansible + `make bootstrap`

El keypair Ed25519 actual se regenera en cada `vagrant destroy && up`.
Correcto para desarrollo (aislamiento de sesión), catastrófico en producción.

**Estrategia de 3 niveles acordada (Consejo 8/8):**

| Entorno | Keypair | Generación | Rotación |
|---------|---------|------------|----------|
| Desarrollo (EMECAS) | Efímero | provision.sh (actual) | Cada sesión |
| Staging | Estable por deployment | Ansible Vault | Trimestral |
| Producción CPD UEx | Estable por nodo, HSM/TPM | Bootstrap físico UNA VEZ | Semestral, manual |

**Regla de producción:**
- `make bootstrap` en prod: si existe `/etc/argus/keys/crypto_material.sk` → cargar; si no → FALLAR
  con mensaje claro (no generar silenciosamente)
- Backup cifrado offline obligatorio
- Rotación manual con procedimiento documentado (dual-key temporal)
- `auditd` habilitado sobre `/etc/argus/keys/` en producción

**Test de cierre:** variable `ARGUS_ENV=prod` en bootstrap → keypair preexistente cargado →
intento de regenerar falla con mensaje claro.
**Estimación:** 1 sesión pre-FEDER

### DEBT-BOOTSTRAP-STATUS-SIGNATURE-001 — Bootstrap status sin firma Ed25519
**Severidad:** 🔴 Alta — P1 pre-FEDER
**Estado:** ABIERTO — DAY 151 (Claude + Grok, Consejo)
**Componente:** `etcd-server/src/main.cpp`, `/run/argus/etcd-bootstrap-status.json`

El fichero de bootstrap status escrito en STEP 0 no lleva firma Ed25519. Un atacante con acceso local podría reemplazarlo con fingerprint falso antes del arranque. Firmar con `crypto_material.sk` (disponible en STEP 0) y verificar la firma antes de consumir el fichero en cualquier componente. Misma cadena de confianza que los plugins (ADR-025).

**Test de cierre:** bootstrap status firmado Ed25519. Verificación de firma falla con fichero manipulado.
**Estimación:** 1h pre-FEDER

---

### DEBT-AUTONOMY-STATE-PERSISTENCE-001 — Estado autonomía sin persistencia firmada
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 151 · Decisión Consejo DAY 156 (6/8)
**Componente:** `CryptoAutonomyStateMachine`

**Decisión Consejo (6/8 — ChatGPT, DeepSeek, Gemini, Kimi, Mistral, Qwen):**
Persistir en `/var/lib/argus/crypto-autonomy-state.json` con fsync atómico.
tmpfs descartado: en hospitalario, un reboot no planificado durante AUTONOMOUS es el
escenario exacto que hay que cubrir. Si el fichero desaparece con la memoria, el sistema
arranca en NORMAL con Vault caído — ventana de ataque.

Implementación acordada:
- Escritura: write temp → fsync → rename → fsync(parent_dir)
- Contenido: `{state, entered_at, sequence, node_id, reason, signature}`
- `sequence` anti-replay
- Al arrancar: si estado=AUTONOMOUS y firma válida y timestamp < 24h → arrancar en AUTONOMOUS
- Restart desde AUTONOMOUS → pasar por RECONCILING, verificar salud real de Vault → NORMAL o AUTONOMOUS

**Test de cierre:** entrar en AUTONOMOUS → fichero en /var/lib/argus/ escrito y firmado.
Reboot → pipeline arranca en AUTONOMOUS (no en NORMAL). Manipulación detectada.
**Estimación:** 1 sesión DAY 157

---

### DEBT-AUTONOMY-CLOCK-INJECTION-001 — Clock no inyectable en CryptoAutonomyStateMachine
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 151 (Kimi, Consejo)
**Componente:** `common/crypto_autonomy.h`

`CryptoAutonomyStateMachine` usa `std::chrono::steady_clock` directamente. Sin inyección de clock, los tests que verifican el TTL del circuit breaker deben esperar 30 días reales. Implementar `template<typename Clock = std::chrono::steady_clock>` o interfaz `IClock` inyectable.

**Test de cierre:** test avanza clock sintético 31 días → transición a DEGRADED sin esperar.
**Estimación:** 30min al implementar la clase

---


### DEBT-FIREWALL-DENY-SELECTIVE-001 — Regla default-deny selectiva
**Severidad:** ✅ CERRADA DAY 155 — Consejo 8/8 unánime
**Estado:** CERRADO — v0.9.0-day155
**Componente:** `firewall-acl-agent/src/core/autonomy_reactor.cpp`

La regla actual `iptables -I INPUT 1 -j DROP` en modo AUTONOMOUS bloquea:
- Loopback (127.0.0.1) → rompe IPC interno, health checks, métricas
- Conexiones establecidas (ESTABLISHED, RELATED) → rompe sesiones activas de médicos en el HIS
- Subredes internas del hospital (imaging, monitorización, HL7, DICOM) → puede parar un quirófano
- SSH de management → deja al sysadmin fuera en momento de crisis

**Regla correcta (Kimi — orden crítico):**
```bash
iptables -I INPUT 1 -i lo -j ACCEPT --comment "argus-autonomy-lo"
iptables -I INPUT 2 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT \
  --comment "argus-autonomy-established"
iptables -I INPUT 3 -s 10.0.0.0/8 -j ACCEPT --comment "argus-autonomy-rfc1918-a"
iptables -I INPUT 4 -s 172.16.0.0/12 -j ACCEPT --comment "argus-autonomy-rfc1918-b"
iptables -I INPUT 5 -s 192.168.0.0/16 -j ACCEPT --comment "argus-autonomy-rfc1918-c"
iptables -I INPUT 6 -j DROP --comment "argus-autonomy-deny"
```

Subnets whitelist configurables vía JSON — no hardcodeadas.
El DROP debe ser la ÚLTIMA regla de INPUT, no la primera.

**Test de cierre:** AUTONOMOUS activado → loopback responde, SSH interno funciona,
tráfico externo bloqueado → 6 tests actualizados PASSED.
**Estimación:** 1.5h DAY 155

### DEBT-AUTONOMY-ZMQ-EVENTS-001 — ZMQ pub/sub para transiciones de autonomía
**Severidad:** ✅ CERRADA DAY 155
**Estado:** CERRADO — v0.9.0-day155 · Integración main.cpp pendiente: DEBT-AUTONOMY-CRYPTO-INTEGRATION-001
**Componente:** `common/autonomy_publisher.h/.cpp` + `firewall-acl-agent/autonomy_subscriber.hpp/.cpp`

**Consenso Consejo DAY 154 (7/8):** ZMQ pub/sub directo, sin polling como mecanismo principal. Solo polling reconciliador lento (60-120s) como safety net. Topic: `argus.crypto.autonomy`. Transport: `inproc://argus.autonomy` (mismo proceso) o `ipc:///run/argus/autonomy.sock`. Founder (Alonso): acuerda ZMQ como mecanismo principal.

Cada transición de estado (`NORMAL→AUTONOMOUS`, `AUTONOMOUS→RECONCILING`, etc.) debe emitir un evento ZeroMQ interno en el topic `crypto.autonomy.transition`. Permite que firewall, alerting y RAG reaccionen sin polling.

**Test de cierre:** transición de estado → evento ZeroMQ recibido por suscriptor.
**Estimación:** 1h

---


### DEBT-AUTONOMY-CRYPTO-INTEGRATION-001 — Integración CryptoAutonomyStateMachine en producción
**Severidad:** 🔴 P0 — DAY 156
**Estado:** ABIERTO — DAY 155
**Componente:** `etcd-server/src/main.cpp` + `common/autonomy_publisher.h`

`CryptoAutonomyStateMachine` está definida en `common/` y testeada, pero no instanciada
en ningún componente de producción. `AutonomyPublisher` y `AutonomySubscriber` implementados
y verdes, pero sin cableado en `main.cpp`.

**Decisión Consejo DAY 155 (6/8):** `etcd-server` es el proceso propietario para FEDER.
Ya es el trust anchor operacional (STEP 0), ya conoce el estado de Vault, ya tiene
el health-check loop. Un solo publisher garantiza coherencia de estado (no split-brain).
Migración post-FEDER a `argus-crypto-daemon` documentada como deuda futura.

**Trabajo pendiente:**
1. Instanciar `CryptoAutonomyStateMachine` + `AutonomyPublisher` en `etcd-server/main.cpp`
2. Conectar health-check loop de Vault → eventos → SM → publisher
3. Integrar `AutonomySubscriber` en `firewall-acl-agent/src/main.cpp` con `reconcile_interval_sec` desde JSON
4. Pasar `firewall.json["autonomy"]["reconcile_interval_sec"]` al constructor del subscriber

**Transporte:** `ipc:///run/argus/autonomy.sock` (procesos co-locados en edge node, confirmado 8/8)
**Endpoint configurable:** añadir `firewall.json["autonomy"]["zmq_endpoint"]` como campo opcional

**Test de cierre:** Vault KO → etcd-server detecta → SM entra AUTONOMOUS → ZMQ pub →
firewall sub recibe → apply_default_deny() → hospital protegido. E2E en EMECAS.
**Estimación:** 1 sesión DAY 156

---
### DEBT-ETCD-HA-QUORUM-001 — etcd-server en HA con quorum
**Severidad:** 🔴 Alta — P0 post-FEDER (OBLIGATORIO, no opcional)
**Estado:** ABIERTO — DAY 142
**Componente:** `etcd-server/` — arquitectura multi-nodo

etcd-server actual es single-node. Si cae, ningún componente puede registrarse ni coordinarse — y ningún mecanismo de mutex entre componentes puede ser robusto. Diseño requerido:
- Múltiples instancias etcd-server con quorum (Raft o equivalente).
- Componentes se registran ante el primer etcd disponible al arrancar.
- Al recuperarse un nodo etcd caído, se une al quorum y sincroniza estado.
- Quorum garantiza que todos los componentes registrados y vivos compartan el mismo estado.
- Líder elegido — si cae, quorum inmediato para elegir nuevo líder.
- Nuevo etcd que llega se une al quorum y, cuando le toque, es el nuevo líder.

**Nota:** No es deuda "eterna" — es deuda crítica que hay que cerrar. Es prerequisito de `DEBT-MUTEX-ROBUST-001` y de cualquier coordinación fiable entre componentes en producción.

**Test de cierre:** `make hardened-full` con 3 instancias etcd. Kill del líder → quorum en < 5s → componentes siguen operativos → nuevo líder elegido.
**Estimación:** 3-4 sesiones post-FEDER

---

### DEBT-MUTEX-ROBUST-001 — Mutex robusto entre variantes sniffer
**Severidad:** 🟡 P1 post-FEDER
**Estado:** ABIERTO — DAY 142 (Nivel 1 via tmux cerrado)
**Componente:** `scripts/check-sniffer-mutex.sh` + coordinación etcd

La implementación actual via sesiones tmux (Nivel 1) es provisional. No es robusta en producción — depende de una herramienta de usuario, no de un mecanismo de coordinación del sistema. Alternativas a evaluar para Nivel 2: `flock` (lockfile), PID file en `/var/run/argus/`, o coordinación via etcd cuando esté en HA (`DEBT-ETCD-HA-QUORUM-001`). La solución definitiva no puede depender de una única fuente de verdad que pueda caer.

**Test de cierre:** exclusión mutua funciona incluso si tmux no está disponible o etcd está caído.
**Estimación:** 1 sesión post-FEDER (tras DEBT-ETCD-HA-QUORUM-001)

---

### DEBT-IRP-MULTI-SIGNAL-001 — Criterio de disparo multi-señal IRP
**Severidad:** 🟡 P1 post-FEDER
**Estado:** ABIERTO — DAY 142
**Componente:** `firewall-acl-agent` + `isolate.json`

Para FEDER: dos condiciones AND mínimas (score + event_type). Para producción hospitalaria real: señal más rica. Contexto: monitores de quirófano, bombas de infusión y ventiladores mecánicos pueden estar en la intranet/DMZ del hospital — `firewall-acl-agent` en esos nodos tiene sentido. Un falso positivo que aísle un equipo médico es inaceptable. El criterio de disparo debe ser explicable, auditable y resistente a falsos positivos transitorios.

**Diseño futuro (IDEA-IRP-DECISION-MATRIX-001):** matriz de decisión con score + tipo + ventana temporal + potencialmente whitelist de dispositivos críticos.

**Nota sobre Platt scaling:** Qwen (Consejo DAY 142) advierte que sin calibración del score (Platt scaling o isotonic regression), el valor 0.95 no tiene significado estadístico real. Registrar como sub-tarea de DEBT-ADR040-002.

**Estimación:** 2 sesiones post-FEDER

---

### DEBT-IRP-LAST-KNOWN-GOOD-001 — Rollback con estado persistente
**Severidad:** 🟢 Baja post-FEDER
**Estado:** ABIERTO — DAY 142
**Componente:** `tools/argus-network-isolate/isolate.cpp`

El rollback actual elimina solo la tabla `argus_isolate` — correcto y suficiente para FEDER. En entornos con rulesets nftables propios del cliente (hospitales con segmentación VLAN, QoS, reglas personalizadas), el rollback podría dejar el sistema en estado inconsistente. Solución: `/etc/ml-defender/firewall-acl-agent/last-known-good.nft` actualizado periódicamente, firmado Ed25519. Restauración selectiva en rollback.

**Estimación:** 1 sesión post-FEDER

---

### DEBT-IRP-QUEUE-PROCESSOR-001
**Severidad:** 🔴 Alta — post-merge
**Estado:** ABIERTO — DAY 136
**Componente:** ADR-042 IRP
**Descripción:** Cola irp-queue sin límites ni procesador systemd dedicado.
**Estimación:** 1 sesión (junto a IRP-NFTABLES sesión 3)

---

### DEBT-EMECAS-AUTOMATION-001
**Severidad:** 🟡 Media
**Estado:** ABIERTO — DAY 140
**Componente:** Makefile raíz + directorio logs/
Targets `make emecas-dev/prod-x86/prod-arm64` con log automático fechado.
**Estimación:** 1 sesión

---

### DEBT-CMAKE-GRAPH-INVARIANTS-001 — Lint CI para targets CMake duplicados
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 163 (ChatGPT, Kimi — Consejo 8/8)
**Componente:** `common/CMakeLists.txt` + CI pipeline

Añadir script de lint pre-merge que detecte automáticamente targets duplicados en el grafo CMake. La regresión DAY 163 (`test_ntp_health_check` triplicado) es síntoma de ausencia de este guard. Objetivo: prohibir redefiniciones de targets, exigir `if(NOT TARGET)` en bloques condicionales, verificar unicidad global del grafo de build.

**Propuesta Kimi:** nuevo ADR `docs/adr/adr-028-cmake-target-naming.md` con la convención formal.
**Propuesta ChatGPT:** check de CI: `cmake -DARGUS_VAULT_ENABLED=ON` + grep de warnings de target ya definido.

**Test de cierre:** PR con target duplicado en bloque condicional → CI falla con error explícito.
**Estimación:** 1 sesión.

---

### DEBT-LLAMA-API-UPGRADE-001
**Severidad:** 🟡 Media — API deprecated, no CVE activo
**Estado:** ABIERTO — DAY 140
**Componente:** `rag/src/llama_integration_real.cpp:29`
**Estimación:** 1 sesión post-FEDER (salvo CVE)

---

### DEBT-ODR-CI-GATE-001
**Severidad:** 🔴 Alta
**Estado:** ABIERTO — DAY 140
**Componente:** Jenkinsfile + `make check-odr`
**Estimación:** 1 sesión post-hardware FEDER

---

### DEBT-GENERATED-CODE-CI-001
**Severidad:** 🟡 Media
**Estado:** ABIERTO — DAY 140
**Estimación:** 1 sesión post-hardware

---

### DEBT-MAYBE-UNUSED-MIGRATION-001
**Severidad:** 🟢 Baja
**Estado:** ABIERTO — DAY 140
**Estimación:** 1 sesión

---

### DEBT-JENKINS-SEED-DISTRIBUTION-001
**Severidad:** 🔴 Alta | **Estado:** ABIERTO — DAY 136

### DEBT-CRYPTO-MATERIAL-STORAGE-001
**Severidad:** 🔴 Alta | **Estado:** ABIERTO — DAY 136

### DEBT-PROD-APT-SOURCES-INTEGRITY-001
**Severidad:** 🔴 Crítica | **Estado:** ABIERTO

### DEBT-SEEDS-SECURE-TRANSFER-001 · DEBT-SEEDS-LOCAL-GEN-001 · DEBT-SEEDS-BACKUP-001
**Severidad:** 🔴 Alta | **Corrección:** post-FEDER

### DEBT-KEY-SEPARATION-001 · DEBT-DEBIAN13-UPGRADE-001 · DEBT-PROD-APPARMOR-PORTS-001
**Severidad:** 🟡 Media | **Target:** post-FEDER

### DEBT-PROD-FALCO-RULES-EXTENDED-001 · DEBT-APT-TIMEOUT-CONFIG-001 · DEBT-FEDER-DEMO-SCRIPT-001 · DEBT-CHECK-PROD-SEED-CONDITIONAL-001
**Severidad:** 🟡 Media | **Target:** varios

---

## 🔵 BACKLOG — Deuda de seguridad crítica (pre-producción)

| ID | Tarea | Test de cierre | Feature destino |
|----|-------|---------------|----------------|
| **DEBT-SAFE-PATH-RESOLVE-MODEL-001** | `resolve_model()` para modelos firmados Ed25519 | test RED→GREEN | feature/adr038-acrl |
| **DEBT-CRYPTO-003a** | mlock() + explicit_bzero(seed) post-derivación HKDF | Valgrind/ASan | feature/crypto-hardening |
| **DEBT-SNIFFER-SEED** | Unificar sniffer bajo SeedClient | sniffer arranca con SeedClient | feature/crypto-hardening |
| **DEBT-NATIVE-LINUX-BOOTSTRAP-001** | README + make deps-native sin Vagrant | make deps-native verde en Ubuntu 22.04 | post-FEDER |

---

## 📋 BACKLOG — ADR-040 y ADR-041

### DEBT-ADR040-001 a 012 — ML Plugin Retraining Contract
**Target:** post-FEDER (implementación Año 1) | **Consejo 8/8 DAY 134**

| ID | Descripción | Target |
|----|-------------|--------|
| DEBT-ADR040-001 | Golden set v1 (≥50K flows, Parquet, SHA-256 embebido en plugin) | v1.0 |
| DEBT-ADR040-002 | confidence_score ∈ [0,1] en salida ZeroMQ + Platt scaling | v1.0 |
| DEBT-ADR040-003 | walk_forward_split.py — mín. 3 ventanas, KS drift | v1.1 |
| DEBT-ADR040-004 | check_guardrails.py — Recall −0.5pp / F1 −2pp → exit 1 | v1.1 |
| DEBT-ADR040-005 | Guardrail integrado en firma Ed25519 (ADR-025) | v1.1 |
| DEBT-ADR040-006 | IPW + uncertainty sampling (P≈0.5), ratio [3%-10%] | v1.2 |
| DEBT-ADR040-007 | Interfaz web revisión exploración en rag-security | v1.2 |
| DEBT-ADR040-008 | Informe diversidad por ciclo: Shannon entropy, ATT&CK coverage | v1.2 |
| DEBT-ADR040-009 | Competición algoritmos: XGBoost vs CatBoost vs LightGBM vs RF | pre-lock-in |
| DEBT-ADR040-010 | Dataset lineage en metadatos del plugin | v1.1 |
| DEBT-ADR040-011 | Canary deployment: 5-10% tráfico 24h antes de 100% | v1.2 |
| DEBT-ADR040-012 | docs/GOLDEN-SET-REGISTRY.md | v1.0 |

### DEBT-ADR041-001 a 006 — Hardware Acceptance Metrics FEDER
**Target:** pre-FEDER, deadline 22 sep 2026 | **Consejo 8/8 DAY 134**

| ID | Descripción | Estado |
|----|-------------|--------|
| DEBT-ADR041-001 | pcap CTU-13 benchmark versionado con SHA-256 | ⏳ |
| DEBT-ADR041-002 | make golden-set-eval ARCH=$(uname -m) | ⏳ |
| DEBT-ADR041-003 | make feder-demo — suite completa <30 min | ⏳ |
| DEBT-ADR041-004 | Compra hardware x86 (NUC, NIC XDP nativo) | ⏳ |
| DEBT-ADR041-005 | Compra Raspberry Pi 4/5 | ⏳ |
| DEBT-ADR041-006 | Ejecución protocolo completo en hardware físico | ⏳ |

---

## 📋 BACKLOG — Benchmarks Empíricos (FEDER Year 1)


### BACKLOG-PAPER-METHODOLOGY-001 — Paper arXiv: TDH + Consejo de Sabios
**Estado:** ⏳ BACKLOG — cuando aRGus pueda dejarse solo unos días
**Prioridad:** P2 post-FEDER
**Target:** arXiv cs.SE
**Co-autor natural:** Dr. Andrés Caro Lindo (UEx/INCIBE)
**Título tentativo:** "Test-Driven Hardening and Multi-Model Peer Review:
A Methodology for Human-AI Collaborative Engineering of Security-Critical Systems"

**Contribución:** La metodología — no el sistema técnico (ya en arXiv:2604.04952).
Cómo un investigador independiente, sin institución ni financiación, construyó
un sistema de seguridad para infraestructura crítica en 150+ días usando:
- Consejo de Sabios (8 modelos IA como peer review adversarial)
- Test-Driven Hardening (TDH) como disciplina de calidad
- EMECAS como invariante de reproducibilidad
- ADRs como separación intent/spec/implementation
- Prompts de continuidad como memoria externa estructurada

**Datos disponibles:** 150+ días de commits públicos, ADRs, decisiones rechazadas
por el Consejo, bugs encontrados por tests, momentos en que EMECAS salvó merges.

**Ángulo principal:** democratización del peer review experto via LLMs.
Históricamente, un investigador solo no tiene acceso a 8 expertos adversariales.

**Conexión con Kapil Viren Ahuja (Medium):** su "three-layer schematic" (intent/spec/
implementation) es exactamente lo que ADRs + tests + código implementan por
construcción en aRGus. El paper de metodología es el antídoto empírico a los
frameworks SDD que él critica.

**Nota:** Las notas se están tomando solas. Prompts de continuidad, notas del
Consejo, ADRs — todo es material primario. El paper casi se escribe solo.


### BACKLOG-DEPLOY-CALCULATOR-001 — Calculadora deployment.yml → configs óptimas
**Estado:** ⏳ BACKLOG — requiere hardware físico para calibrar
**Prioridad:** P1 cuando lleguen RPi + N100
**Descripción:** Lee `deployment.yml` (topología declarativa) + `hardware_profile.yml`
(RAM, CPU, NIC disponibles en cada nodo) y genera los JSONs de configuración
óptimos para cada componente.

Calcula automáticamente:
- `worker_threads` según CPU disponible
- `buffer_size_mb` según RAM
- `queue_depth` según latencia de red medida
- familias criptográficas según topología de canal

Es el "optimizador de hardware" que conecta con las templates Jinja2.
Jenkins llama al calculador antes de Ansible para inyectar valores óptimos.

**Conexión con ADR-021 (seed families) y ADR-034 (Declarative Deployment):**
deployment.yml ya esbozado en ADR-021. El calculador es la implementación.

**Prerequisito:** hardware físico real (RPi + N100) para calibrar los valores.
Sin datos reales, cualquier fórmula es especulativa.

**Tiers de despliegue que el calculador debe soportar:**
- Tier 1: RPi5 (~80€) — clínica rural, libpcap
- Tier 2: N100 (~300€) — hospital comarcal, eBPF nativo
- Tier 3: HW empresarial — hospital universitario, XDP offload
- Tier 4: Cloud soberana — red hospitales nacional (post-FEDER)


### BACKLOG-HARDWARE-FEDER-001 — Adquisición hardware lab distribuido
**Estado:** ⏳ PENDIENTE — coordinando con Andrés Caro Lindo (UEx/INCIBE)
**Prioridad:** P0 — desbloquea ADR-041, BACKLOG-BENCHMARK-CAPACITY-001,
  inversión eBPF/XDP bare-metal, datasets UEx, convocatoria FEDER

**Inventario mínimo propuesto (~460€):**
| Hardware | Cantidad | Precio/ud | Rol |
|---|---|---|---|
| Raspberry Pi 5 (8GB) | 2 | ~80€ | Edge ARM64, libpcap Variant B |
| Intel N100 miniPC | 2 | ~150€ | Edge x86-64, eBPF/XDP nativo |
| Switch 8 puertos gigabit | 1 | ~30€ | Intranet emulada |
| MacBook Pro (existente) | 1 | — | Servidor central (Vagrant VM) |

**Por qué el N100 es crítico:**
- NIC Intel i226-V tiene driver XDP nativo (igc) — sin SKB fallback
- VirtualBox virtio: eBPF ~10 Mbps (SKB mode) vs libpcap ~19 Mbps
- N100 bare-metal: eBPF/XDP puede dar Gbps — inversión total
- Sin N100, las cifras del paper son el SUELO, nunca el techo
- El delta VirtualBox vs bare-metal es el argumento más fuerte para FEDER

**Experimentos que desbloquea:**
1. ADR-029 Variant A vs B en bare-metal real — inversión predicha pero no medida
2. Los 2 FP VirtualBox (mDNS + broadcast) probablemente desaparecen en bare-metal
3. Reentrenamiento ML en el propio nodo con datos capturados reales
4. Hospital simulado completo con múltiples configuraciones
5. HA etcd con 3 nodos físicos (DEBT-ETCD-HA-QUORUM-001)
6. Datasets bajo paraguas UEx publicables

**Vagrantfile servidor central (pendiente):**
vagrant/central-server/Vagrantfile — debian minimal, provisionado
incrementalmente. MacBook como servidor mientras llegan fondos UEx.

### BACKLOG-ZMQ-TUNING-001
**Estado:** ⏳ BACKLOG | **Prioridad:** P1 — Prerequisito de BENCHMARK-CAPACITY
**Bloqueado por:** ADR-029 Variant A + Variant B estables

### BACKLOG-BENCHMARK-CAPACITY-001
**Estado:** ⏳ BACKLOG | **Prioridad:** P1 — FEDER Year 1 Deliverable
**Bloqueado por:** BACKLOG-ZMQ-TUNING-001 + hardware físico

### BACKLOG-BUILD-WARNING-CLASSIFIER-001
**Estado:** ⏳ BACKLOG | **Prioridad:** Post-FEDER
**Decisión Consejo DAY 141:** script grep/awk determinista. Workaround actual: `grep 'warning:' output.md | grep -v 'defender:'`

---

## 📋 BACKLOG — P3 Features futuras

### PHASE 5 — Loop Adversarial

| ID | Tarea | Gates mínimos |
|----|-------|--------------|
| **DEBT-PENTESTER-LOOP-001** | ACRL: Caldera → eBPF → XGBoost warm-start → Ed25519 → hot-swap | G1–G5 sandbox |
| **ADR-038** | ACRL ADR formal | Aprobado por Consejo |
| **ADR-025-EXT-001** | Emergency Patch Protocol — Plugin Unload vía mensaje firmado | TEST-INTEG-SIGN-8/9/10 RED→GREEN |

### Variantes de producción

| Variante | Tarea | Feature destino |
|----------|-------|----------------|
| **aRGus-production x86** | Pipeline E2E hardened · check-prod-all verde | feature/adr030-variant-a |
| **aRGus-production arm64** | Imagen Debian arm64 + AppArmor + Vagrantfile | feature/production-images |
| **aRGus-seL4** | Kernel seL4, libpcap, sniffer monohilo. Branch independiente. | feature/sel4-research |

---

---

## 🔴 BACKLOG — Ciclo de vida criptográfico enterprise (DAY 162 — Consejo 8/8)

> **Veto unánime:** No se autoriza rotación automática hasta Fases 0-4 implementadas y verdes.
> **ADR-045 "Crypto Epoch Coordination"** requerido antes de cualquier PR de Fase 2.

### BACKLOG-CRYPTO-VENDOR-KEY-001 — vendor.key → Vault (P0, INMEDIATO)
**Estado:** ⏳ OPEN — DAY 163
**Descripción:** `enterprise_vendor.key` vive solo en la VM. Vagrant destroy → clave perdida → sistema enterprise inoperativo. Script de bootstrap que sube la clave a `secret/argus/enterprise/vendor-key` con política de acceso restringida a Jenkins. Eliminar pubkey hardcodeada de CMakeLists — inyectar desde CI como secreto efímero.
**Test de cierre:** `vagrant destroy && vagrant up` → enterprise sigue operativo porque clave viene de Vault.
**Bloqueante para:** todo lo demás.

### BACKLOG-CRYPTO-HOT-RELOAD-001 — CryptoProvider::reload() RCU (P0)
**Estado:** ⏳ OPEN — DAY 163-164
**Descripción:** `CryptoProvider::reload()` con semántica Read-Copy-Update. Threads en vuelo usan keypair activo mientras se carga el nuevo. Sin lock global. Sin downtime. Base para rotación coordinada.
**Test de cierre:** reload() en caliente → threads en vuelo no interrumpen → nuevo material activo.

### BACKLOG-CRYPTO-EPOCH-001 — CryptoEpoch en etcd (P1) → ADR-045
**Estado:** ✅ CERRADA DAY 164 — CryptoEpochCoordinator 5/5 tests
**Descripción:** `CryptoEpoch` monotónico en etcd (`/argus/crypto/epoch/<component_id>`). Protocolo 6 fases: generate → pre-distribute → ACK-ready → commit → ACK-active → cleanup. Rollback si convergencia no alcanzada en T segundos. Cada componente expone: `crypto_epoch_local`, `crypto_epoch_target`, `rotation_state`. **ADR-045 debe aprobarse antes del primer PR.**
**Test de cierre:** rotación via etcd → todos los componentes convergen → 0 mensajes perdidos.

### BACKLOG-CRYPTO-DUAL-KEY-ZMQ-001 — Ventana dual-key ZMQ (P1)
**Estado:** ✅ CERRADA DAY 165 — FASE 3: wire header epoch_id, 13/13 tests
**Descripción:** `key_ring[epoch]` con ventana deslizante de 2 epochs en CryptoTransport. Grace period = `2 × max_clock_skew + deploy_time`. Acepta Keyₙ y Keyₙ₊₁ durante transición. Property tests: `decrypt(encrypt(msg, epoch), epoch+1)` falla fuera de ventana. **ADR-013 compliance obligatoria.**
**Test de cierre:** rotación durante tráfico activo → 0 mensajes perdidos en ventana de gracia.

### BACKLOG-CRYPTO-E2E-ROTATION-001 — test-e2e-rotation Vault HA (P1)
**Estado:** 🟡 60% DAY 165 — FakeEtcdServer 5/5 + test-e2e-vault PASSED. Pendiente: live rotation pipeline activo (Actos II-III EMECAS++)
**Descripción:** Harness con Vault HA (Raft, 3 nodos, Docker Compose). Tráfico ZMQ real durante rotación. Criterio: throughput no cae >5%, sin desconexiones >3s. Caos: Vault down, nodo retrasado, partición de red. **Gate obligatorio antes de cualquier PR de automatización.**
**Test de cierre:** rotación completa bajo tráfico → métricas dentro de umbrales → 0 split-brain.

### BACKLOG-CRYPTO-OPERABILITY-001 — Runbook + métricas + circuit breaker (P2)
**Estado:** ⏳ OPEN — DAY 167-168
**Descripción:** `argusctl crypto rotate --epoch=N+1` CLI. Métricas: `argus_crypto_epoch`, `argus_crypto_rotation_latency_seconds`, `argus_crypto_handshake_failures_total`, `argus_crypto_seed_age_seconds`. Circuit breaker: si `handshake_failures > umbral` → auto-revert a epoch-1. Alerta temprana: token enterprise expira <30 días → WARN/CRIT logs.
**Test de cierre:** drill de rotación manual exitoso + métricas visibles.

### BACKLOG-CRYPTO-JENKINS-AUTOMATION-001 — Jenkins pipeline rotación (P2)
**Estado:** ⏳ OPEN — DAY 168+
**Descripción:** Pipeline Jenkins: generación → Vault → epoch bump → espera ACK → gate E2E → rollback si falla. OIDC efímero para Jenkins→Vault (no token estático). **Solo después de Fases 0-5 verdes.**
**Test de cierre:** rotación automática valida en CI → 0 intervención manual.

### BACKLOG-EMECAS-VAULT-E2E-001 — Smoke test honesto Acto I (SeedFileProvider rejection)
**Estado:** ✅ CUBIERTO DAY 166 — BACKLOG-EMECAS-ENTERPRISE-001 3 actos verdes
**Propuesto:** DAY 163 (Claude, Kimi — Consejo 8/8)
**Descripción original:** Smoke test en Acto I que verificara: si `ARGUS_VAULT_ENABLED=ON`, entonces `SeedFileProvider` no debe ser el provider activo en runtime. Test rojo en DAY 163, verde al cerrar BACKLOG-CRYPTO-VENDOR-KEY-001. El Acto I de EMECAS++ no puede pasar silenciosamente usando `SeedFileProvider` cuando el flag dice `VaultProvider` — sería un gate que miente.
**Resolución:** BACKLOG-EMECAS-ENTERPRISE-001 (Acto I de EMECAS++ — arranque nominal con Vault) cubre este requisito. DAY 166: todos los componentes se autentican contra VaultProvider real en Acto I. La condición de honestidad está garantizada por diseño.

## BACKLOG-FEDER-001

**Estado:** ACTIVO — colaboración UEx/INCIBE en curso
**Contacto:** Andrés Caro Lindo — UEx/INCIBE — andresc@unex.es

**REALIDAD ACTUALIZADA DAY 160:**
- NO hay deadline FEDER sin el cual no. El 22-09-2026 era referencia de ritmo.
- Gate real: ser introducido OFICIALMENTE en el grupo de investigación de Andrés.
- Prerequisito de ese gate: demostrar que el pipeline produce datasets de valor científico.
- El FEDER es consecuencia del valor demostrado, no el objetivo en sí.
- Lo que le interesa a Andrés: producción de datasets de vanguardia, no la demo NDR per se.

**Convocatoria:** pendiente identificar — limitada a investigador independiente sin empresa
**Colaboración:** Andrés como co-investigador, no solo asesor. Posible infra UEx para servidor.
**Hardware en camino:** RPi × N + switch desde UEx. Email pendiente para añadir N100 x86.
**Emails enviados DAY 141:** hardware FEDER + scope standalone vs federado

### Gate de entrada

- [x] ADR-026 mergeado a main (XGBoost F1=0.9978)
- [x] ADR-030 Variant A infraestructura completa (DAY 133)
- [x] Pipeline E2E en hardened VM verde (`make check-prod-all`) — DAY 134 ✅
- [x] DEBT-VARIANT-B-BUFFER-SIZE-001 implementada ✅ DAY 142
- [ ] ADR-030 Variant B (ARM64) estable
- [ ] DEBT-IRP-NFTABLES-001 sesión 3/3 — integración firewall-acl-agent
- [ ] Demo técnica grabable < 10 minutos (`scripts/feder-demo.sh`)
- [ ] ADR-041 protocolo hardware: métricas validadas en x86 + ARM (`make feder-demo`)
- [ ] Golden set v1 creado y versionado (DEBT-ADR040-001)
- [ ] BACKLOG-ZMQ-TUNING-001 concluido
- [ ] BACKLOG-BENCHMARK-CAPACITY-001 concluido (FEDER Year 1 Deliverable)
- [ ] Clarificación scope con Andrés: NDR standalone vs federación (antes julio 2026)

---



---

## ADR-048 — Dataset Production Roadmap (DAY 160)

**Estado:** DEFINIDO DAY 160 — Consejo 8/8 + Founder
**Hipótesis central:**
> Un ataque MITRE controlado visto simultáneamente por 5 lenses calibradas para geometrías
> distintas del ataque produce datasets como el mundo nunca ha visto.
> Al añadir señal progresivamente (fase 1→5), el F1 del modelo ensemble mejora de forma
> medible y publicable. Esa curva de mejora es la contribución científica para Andrés/UEx.

**El plan — 5 fases de señal creciente:**

| Fase | Componentes activos | Dataset producido | Modelo entrenado |
|------|---------------------|-------------------|-----------------|
| **F1** | aRGus (ML behavioral, F1=0.9985) | Parquet ml-detector + firewall | XGBoost baseline |
| **F2** | aRGus + Suricata | F1 + eve.json (firmas) | Ensemble F1+F2 |
| **F3** | aRGus + Suricata + Zeek | F2 + conn/dns/ssl/files.log | Ensemble F1+F2+F3 |
| **F4** | aRGus + Suricata + Zeek + Wazuh | F3 + host events (HIDS) | Ensemble F1+F2+F3+F4 |
| **F5** | F4 + Neo4j (correlation engine) | F4 unificado vía community_id | Modelo final |

**Entregaremos a Andrés:**
- Datasets de CADA fase (no solo el final) — integridad científica
- Modelo entrenado de cada fase con métricas F1/Precision/Recall documentadas
- La curva de mejora F1 al añadir señal es la contribución publicable
- Proceso MITRE controlado (hackeo simulado) como ground truth reproducible

**La sesión MITRE:**
- Construida por nosotros — lo mejor que podamos
- Ejecutada contra el pipeline con los 5 engines activos simultáneamente
- Cada engine ve el ataque desde su propia geometría (behavioral, firma, protocolo, host, grafo)
- El dataset resultante tiene ground truth conocido y verificable

**community_id es el pegamento entre engines** — primary key de correlación cross-tool.
**Neo4j es el cerebro de la unión inteligente** — no un simple join, sino un grafo de correlación temporal.

**Dependencias técnicas por fase:**

| Fase | Prerequisito técnico | Estado |
|------|---------------------|--------|
| F1 | Pipeline aRGus completo + Parquet | ✅ DAY 159 |
| F2 | DEBT-ARGUSPP-SURICATA-001 | ⏳ OPEN |
| F3 | DEBT-ARGUSPP-ZEEK-001 | ⏳ OPEN |
| F4 | DEBT-ARGUSPP-WAZUH-001 | ⏳ OPEN |
| F5 | DEBT-ARGUSPP-CORRELATION-001 + Neo4j | ⏳ OPEN |
| Todas | DEBT-ARGUSPP-NTP-001 (sync temporal) | ⏳ OPEN P0 |
| Todas | DEBT-ARGUSPP-COMMUNITY-ID-001 | ⏳ OPEN P0 |
| F5 | DEBT-ARGUSPP-MITRE-001 (ADR-047) | ⏳ OPEN |

**Nota de integridad (Founder DAY 160):**
Entregaremos datasets de cada fase para que la comunidad científica pueda verificar
que la mejora del modelo es consecuencia real de la señal añadida, no de overfitting
ni de artefactos del proceso. La honestidad científica es no negociable.

## 🆕 Entradas DAY 201-204 — Eslabon 0 CERRADO (3/3) + emecas+++ (circuito bronce->Kuzu)

> Origen: sesiones DAY 201-204. Cierra `DEBT-CONFIG-BRONZE-HARDCODE-001` y
> `DEBT-CIRCUIT-BRONZE-ROTATION-FOLLOW-001` (ambas P0, ADR-058 §4). Anade el gate
> E2E rio-abajo que faltaba (nota informal DAY 203).

### HITO — Eslabon 0 completo (3/3 sub-features)

- **DAY 201** — `correlation_writer.base_dir` desde JSON (mitad WRITER de
  `DEBT-CONFIG-BRONZE-HARDCODE-001`).
- **DAY 202** — `correlation-engine` deriva `bronze_root` desde
  `correlation_engine.json` nuevo (mitad READER de la misma deuda).
- **DAY 203** — Bronce SEGMENTADO + escritura atomica `.tmp`->rename +
  `BronzeDirWatcher` (inotify puro, `IN_MOVED_TO`) en el reader. Cierra
  `DEBT-CIRCUIT-BRONZE-ROTATION-FOLLOW-001`. Verificado en EMECAS++ real:
  segmentos rotando bajo carga sintetica (`rotation_seconds=30`, valor de
  prototipo), cero fallos de rename atomico.
- **Hallazgo DAY 203 (no bloqueante):** `test_correlation_roundtrip.cpp` existia
  como fuente pero (aparentemente) nunca corria en `ctest` -> nota
  `DEBT-CORRELATION-ROUNDTRIP-ORPHANED-001` (P1).

### HITO DAY 204 — DEBT-CORRELATION-ROUNDTRIP-ORPHANED-001 cerrada por medicion

- **Causa raiz real (no la que se sospechaba):** el `add_test` SI estaba en
  `tests/CMakeLists.txt` — el problema era cache de CMake sin reconfigurar en el
  build dir de la VM. Tras reconfigurar, el test compilo y corrio, pero fallo RED:
  `Stats::current_file` devolvia el `.tmp` en curso, no el path final post-rename,
  y el test leia ese valor stale tras el `rename` atomico del destructor.
- **Fix:** campo nuevo `Stats::current_final_path` en `CorrelationWriter`
  (`correlation_writer.hpp/.cpp`), sin cambiar la semantica de `current_file`
  (sigue siendo el `.tmp` en curso, util para monitorizacion). Test actualizado
  a leer el campo nuevo. **4/4 PASSED** contra el bronce segmentado real.

### HITO DAY 204 — emecas+++: circuito completo bronce->Kuzu (ADR-058 §1)

- **`process_segment` extraida** de `correlation-engine/src/main.cpp` (antes lambda
  inline) a `correlation_engine/segment_processor.{hpp,cpp}`, anadida a la lib
  STATIC `correlation_engine`. `main.cpp` pasa a llamarla via un wrapper fino
  (`handle_segment`) que solo acumula contadores — mismo codigo ejercido por
  produccion y por el test nuevo, cero reimplementacion.
- **`test_bronze_to_kuzu_circuit.cpp`** (nuevo, `correlation-engine/tests/`):
  proceso unico, filesystem puro (sin ZMQ — ese tramo es Eslabon 1+). Dos casos:
  - `BronzeToKuzuCircuitHappyPath`: `CorrelationWriter` real -> segmento finalizado
    -> `process_segment` real -> `KuzuGraphSink` real -> `MATCH` en Kuzu confirma
    `NetworkFlow`+`Alert`+`ALERT_ABOUT`.
  - `TamperedRowNeverReachesKuzu`: fila con HMAC roto (bit-flip post-cierre) ->
    descartada antes del sink, grafo permanece vacio. Cierra ADR-058 §1 desde el
    lado adverso.
  - Cruza a `ml-detector` (CorrelationWriter + protobuf central de
    `/vagrant/protobuf/`) igual que `ml-detector/tests/test_correlation_roundtrip.cpp`
    cruza en sentido inverso — mismo patron ya establecido en el repo.
- **Target `emecas+++` en el Makefile:** alias de `emecas++` por ahora — el test
  de circuito completo ya corre dentro de `correlation-engine-test` ->
  `test-components` -> `test-all`, heredado sin logica nueva. Deja el hueco
  formado para cuando exista Eslabon 1 (Landing Zone): entonces `emecas+++` gana
  sus propios Actos rio-abajo sin tocar `emecas`/`emecas++`.
- **EMECAS++ completo ejecutado en `main`** tras el merge: destroy->up->bootstrap->
  test-all->test-e2e-synthetic (Acto I/II/III enterprise) — TODO VERDE, pipeline
  6/6 RUNNING confirmado post-gate (`vault: RUNNING [dev]` incluido).
- **PRs:** `day204/close-roundtrip-orphaned` (2 commits: fix `current_final_path` +
  circuito `emecas+++`) + `day204/emecas-plus-plus-target` (Makefile). Ambas ramas
  fusionadas y borradas (local+remoto).

## 🔵 BACKLOG — Circuito completo (NO producción) · features restantes DAY 195+

> **Encuadre (decisión Alonso DAY 195):** estas son las features que completan el CIRCUITO,
> asumiendo explícitamente que NO es el pipeline de producción. Producción requiere además los
> prerequisitos listados al final (ETCD HA, etc.). El circuito completo NO debe leerse como
> "listo para producción". La inferencia ML de ransomware se asume rota/incompleta
> (DEBT-RANSOMWARE-ML-HEAD-INERT-001) mientras se monta el circuito; el reentreno es posterior.
> Objetivo del circuito: microscopio afinado (join por community_id, correlación Wazuh↔community_id)
> que permita medir si una mejora del modelo es real antes de fiarse de plugins ensemble.

| ID | Feature | Contrato/Dependencia | Estado |
|----|---------|----------------------|--------|
| BACKLOG-CIRCUIT-ADAPTERS-ZMQ-001 | Productores ZMQ en los adapters (por crear) bajo contrato ADAPTER-V1 | AdapterSpec v1 (DAY 169) | ⏳ |
| BACKLOG-CIRCUIT-LZ-CONSUMERS-001 | Landing Zones del servidor: consumidores ZMQ que reciben los CSV de cada componente que cumple ADAPTER-V1 | ADAPTER-V1 | ⏳ |
| BACKLOG-CIRCUIT-ARROW-MEDALLION-001 | Capa Arrow/C++ que transforma el CSV de cada LZ: CSV→AVRO (bronce) → PARQUET cohesionado (plata) → PARQUET unificado (oro) | Apache Iceberg gobierna las LZ (DAY 182) | ⏳ |
| BACKLOG-CIRCUIT-KUZU-GOLD-001 | Conector Kuzu que toma el PARQUET unificado de ORO y crea/actualiza el grafo en cada update | DEBT-GRAPH-ENGINE-EXTRACTION-001 · graph-engine dueño del .kuzu | ⏳ |
| BACKLOG-CIRCUIT-GRAPH-QUERY-CYPHER-001 | Dashboard de consulta al grafo en Cypher/DDL de Kuzu (MATCH/sentencias) — mínimo viable, sin dependencia externa | conector Kuzu sobre ORO | ⏳ |
| BACKLOG-CIRCUIT-GRAPH-QUERY-NL-001 | Capa de lenguaje natural sobre el grafo, estilo rag-security, SOLO lado servidor admin (no público) | escalón sobre CYPHER-001; ADR de NL→plantilla (rechazo duro de ambigüedad, DAY 181) | ⏳ |

> **Nota (separación de hitos):** CYPHER-001 es el mínimo viable y no depende de nada externo.
> NL-001 es un escalón ambicioso y solo-admin — no debe quedar rehén del mínimo viable. Dos
> entradas separadas a propósito. El NL→plantilla ya tiene rechazo duro de la ambigüedad decidido
> por arbitraje (ADR-057 1ª vuelta, DAY 181): si la confianza no supera umbral, rechaza y pide
> reformular, NO devuelve candidatos.

**Prerequisitos de PRODUCCIÓN (NO incluidos en el circuito):**
- DEBT-ETCD-HA-QUORUM-001 (etcd HA con quorum — P0 post-FEDER, OBLIGATORIO)
- DEBT-RANSOMWARE-ML-HEAD-INERT-001 cerrada (reentreno contra ground truth de red)
- Demás deudas pre-FEDER/pre-producción ya listadas en este BACKLOG.

---

## 🏛️ DAY 169 — Día de arquitectura

**Estado:** rama de arquitectura. Sin merge de código de pipeline — trabajo de diseño.

- **ADR-046 v4 — APROBADO.** Cuarta iteración del Multi-Source Pipeline. Refina la
  separación de planos: plano de datos (telemetría cruda por fuente) vs plano de
  correlación (CrisisWindow + community_id como pegamento) vs plano de decisión.
- **AdapterSpec v1 — CERRADO.** Contrato formal del adaptador por fuente: cómo cada
  motor (Suricata/Zeek/Wazuh) entrega su Parquet con su esquema propio y cómo el
  correlation-engine lo une de forma aditiva vía `community_id`.
- **Separación de planos** consolidada como principio de diseño.
- **ADR-050 — PENDIENTE de redacción.** Los seis vectores de ataque de la sesión MITRE,
  el bootstrap de la víctima y la corrección criptográfica del canal de telemetría.
  Se redactará como hicimos con ADR-046 (borrador → Consejo).

### DEBT-ARGUSPP-COMMUNITY-ID-ARGUS-001 — community_id nativo en aRGus (P0)
**Severidad:** 🔴 P0 — gate del dataset federado
**Estado:** ABIERTO — DAY 169
**Componente:** `protobuf/network_security.proto` + `sniffer`

community_id viene de fábrica en Suricata, Zeek y Wazuh, pero NO en aRGus.
Trabajo pendiente:
1. `protobuf/network_security.proto`: añadir campo `community_id` (string, field ~20).
   protobuf3 backwards-compatible — campos nuevos no rompen componentes existentes.
2. `sniffer`: calcular community_id (SHA1 de la 5-tupla:
   src_ip + dst_ip + src_port + dst_port + proto).
3. Propagar por el pipeline: sniffer → ml-detector → correlation-engine.

**Catch crítico (Kimi — gate real):** la canonicalización debe ser idéntica byte a byte
a la de Zeek/Suricata para la misma 5-tupla. `proto` como número (6/17), no string;
orden de endpoints normalizado (menor primero). Si difiere, el join cross-tool falla
en silencio. Verificación obligatoria: misma 5-tupla → mismo community_id en las 4
herramientas, comparado a mano antes de declararlo cerrado.

**Test de cierre:** misma 5-tupla inyectada → community_id idéntico en aRGus, Suricata
y Zeek. Diff byte a byte = 0.

### ADR-050 — Sesión MITRE + corrección cripto telemetría (PENDIENTE redacción)
**Estado:** ⏳ BORRADOR PENDIENTE — DAY 169
**Contenido a redactar:** seis vectores de ataque de la sesión MITRE controlada,
bootstrap de las dos víctimas, corrección criptográfica del canal de telemetría.
Flujo: borrador → Consejo de Sabios → aprobación → implementación.

## 🔑 Decisiones de diseño consolidadas

| Decisión | Resolución | DAY |
|---|---|---|
| **Test RED→GREEN obligatorio** | Todo fix de seguridad requiere test antes del merge. | Consejo 7/7 · DAY 124 |
| **Property test obligatorio** | Todo fix de seguridad incluye property test si aplica. | Consejo 8/8 · DAY 125 |
| **Symlinks en seeds: NO** | resolve_seed(): lstat() ANTES de resolve(). | Consejo 8/8 · DAY 125-126 |
| **ConfigParser prefix fijo** | allowed_prefix explícito, default /etc/ml-defender/. | Consejo 8/8 · DAY 125-126 |
| **resolve_config() para configs** | lexically_normal() verifica prefix ANTES de seguir symlinks. | DAY 127 |
| **Taxonomía safe_path: 3 primitivas activas** | resolve() · resolve_seed() · resolve_config(). | Consejo 8/8 · DAY 127 |
| **CWE-78 execve()** | execv() sin shell. | Consejo 8/8 · DAY 128 |
| **RULE-SCP-VM-001** | scp/vagrant scp. Prohibido pipe zsh. | Consejo 8/8 · DAY 129 |
| **REGLA EMECAS** | vagrant destroy -f && vagrant up && make bootstrap && make test-all. | DAY 130 |
| **AppArmor como primera línea BSR** | AppArmor bloquea compiladores. check-prod-no-compiler es auditoría. | DAY 132 — founder |
| **cap_bpf reemplaza cap_sys_admin** | Linux ≥5.8: cap_bpf para eBPF. | Consejo 8/8 · DAY 133 |
| **cap_net_bind_service eliminada** | Puerto 2379 > 1024. Innecesaria. | Consejo 8/8 · DAY 133 |
| **LimitMEMLOCK en systemd** | etcd-server: LimitMEMLOCK=16M. | Consejo 8/8 · DAY 133 |
| **deny explícitos en AppArmor** | Mantener — claridad auditiva hospitalaria. | Founder · DAY 133 |
| **Walk-forward obligatorio (ADR-040)** | K-fold prohibido. Split sobre timestamp_first_packet. Mín. 3 ventanas. | ADR-040 · Consejo 8/8 · DAY 134 |
| **Golden set inmutable (ADR-040)** | ≥50K flows, SHA-256 embebido en plugin firmado. | ADR-040 · Consejo 8/8 · DAY 134 |
| **Guardrail asimétrico Ed25519 (ADR-040)** | Recall −0.5pp. F1 −2pp. FPR +1pp. Latencia p99 +10%. Exit 1 = no firma. | ADR-040 · Consejo 8/8 · DAY 134 |
| **IPW + uncertainty sampling (ADR-040)** | 5% exploración (P≈0.5). Ratio adaptativo [3%-10%]. | ADR-040 · Consejo 8/8 · DAY 134 |
| **CaptureBackend mínima (ISP)** | 5 métodos puros. EbpfBackend tiene métodos eBPF. main.cpp usa EbpfBackend directamente. | Consejo 5-2-1 · DAY 137 → Cerrado DAY 138 |
| **Variant B monohilo permanente** | libpcap no es thread-safe sobre mismo handle. zmq_sender_threads=1 hardcodeado, no configurable. | Consejo 8/8 · DAY 138 |
| **dontwait policy NDR** | Mejor perder paquete que bloquear loop captura. Exponer send_failures como métrica. | Consejo 8/8 · DAY 138 |
| **nftables transaccional para IRP** | nft -f atómico. Snapshot + rollback 300s. Fallback ip link down. iptables rechazado en Debian 12. | Consejo 8/8 · DAY 138 |
| **ODR es P0 bloqueante** | ODR violations en C++20 = UB. Bloqueante para cualquier tag posterior. | Consejo 8/8 · DAY 138 |
| **-Werror invariante permanente** | 0 warnings es invariante. Ningún merge sin grep -c warning: = 0. | Consejo 8/8 · DAY 140 |
| **Terceros deprecated: suprimir + doc** | APIs deprecated de terceros → suprimir por fichero + THIRDPARTY-MIGRATIONS.md. Nunca suprimir código propio. | Consejo 8/8 · DAY 140 |
| **[[maybe_unused]] en C++20** | Interfaces virtuales y código nuevo → [[maybe_unused]]. Stubs temporales → /*param*/ con DEBT. | Consejo 7/8 · DAY 140 |
| **Gate ODR pre-merge obligatorio** | make PROFILE=production all antes de merge a main. Jenkinsfile cuando haya servidor. | Consejo 8/8 · DAY 140 |
| **seL4 no diseñar ahora** | CaptureBackend (5 métodos) es reutilizable. Todo lo demás reescritura. YAGNI hasta equipo especializado. | Consejo 8/8 · DAY 138 |
| **seed-client-build dependencia explícita** | firewall y pipeline-build deben declarar seed-client-build. En VM limpia sin binarios previos el build falla silenciosamente. | DAY 141 |
| **Exclusión mutua Variant A/B** | Nunca simultáneas en el mismo hardware. Nivel 1: script bash via tmux (pre-FEDER). Nivel 2: robusto post-FEDER (DEBT-MUTEX-ROBUST-001). Lógica NO en binarios. | Consejo 8/8 · DAY 141-142 |
| **buffer_size_mb variable por diseño** | Permite trazar curva de optimización. pcap_create()+pcap_set_buffer_size() implementado DAY 142. | Consejo 8/8 · DAY 141 → Cerrado DAY 142 |
| **Warning classifier: grep/awk** | Script determinista. Un LLM no determinista no hace trabajo determinista. | Consejo 8/8 · DAY 141 |
| **auto_isolate: true por defecto** | El sistema protege sin configuración manual. Desactivar es acto explícito. | Consejo 8/8 + founder · DAY 142 |
| **IRP criterio multi-señal** | score >= 0.95 solo no es suficiente. FEDER: score AND event_type. Producción: señal más rica. | Consejo 8/8 + founder · DAY 142 |
| **fork()+execv() en IRP** | firewall-acl-agent nunca muere al disparar aislamiento. Operación atómica. | Consejo 8/8 · DAY 142 |
| **AppArmor enforce desde primer deploy** | Nuevos componentes: enforce desde el commit inicial. complain máximo 1 día en dev. | Consejo 8/8 · DAY 142 |
| **auto_isolate: false por defecto** | REEMPLAZA regla DAY 142. En hospitales, default false + WARNING. Activar es acto explícito. | Consejo 8/8 · DAY 143 |
| **SA_NOCLDWAIT para IRP** | fork()+execv() → sigaction SA_NOCLDWAIT. Kernel recoge hijos. Sin zombies. | Consejo 8/8 · DAY 143 |
| **/run/argus/irp/ para IRP** | Artefactos nftables fuera de /tmp. /run/ (volátil) + /var/lib/ (persistente). Falco vigila. | Consejo 8/8 · DAY 143 |
| **DEBT-PROTO-DETECTION-TYPES-001** | No ampliar enum sin datos MITRE reales. Sin datos no hay diseño. | Founder · DAY 143 |
| **IRP prob. conjunta multi-señal** | No topología por quirófano (inviable). Función de decisión con todas las señales disponibles + pesos. | Consejo 8/8 · DAY 143 |
| **etcd-server HA es deuda crítica** | Single-node etcd no es robusta. DEBT-ETCD-HA-QUORUM-001 obligatoria post-FEDER. | Founder · DAY 142 |

| **Open-core: un solo binario por arquitectura (DAY 150 — Consejo 8/8 + Founder)** | Plugin system como mecanismo de licencias. Community = seed-client. Enterprise = plugins firmados activados por licencia en Vault. Cero variantes de código. `ARGUS_VAULT_ENABLED` único separador compile-time. | DAY 150 |
| **ICryptoProvider interfaz abstracta (DAY 150 — Consejo 8/8)** | `SeedFileProvider` (community) y `VaultProvider` (enterprise) implementan la misma interfaz. Ningún componente ve `#ifdef` en lógica de negocio. El flag CMake solo controla qué `.cpp` se linka. | DAY 150 |
| **Migración por canal, no por componente (DAY 150 — Gemini/Consejo 8/8)** | ZeroMQ es bilateral. Si sniffer usa VaultProvider y ml-detector usa SeedFile, los keypairs derivados no coinciden y el canal se rompe. Migrar simultáneamente: etcd-server → sniffer+ml-detector → firewall-acl-agent → rag-ingester+rag-security. | DAY 150 |
| **TTL = ventana de renovación preferente (DAY 150 — Consejo 8/8)** | TTL no es fecha de muerte criptográfica. La clave expira solo por: revocación explícita firmada desde Vault, EMECAS, o tamper detection. Nunca por el paso del tiempo. | DAY 150 |
| **Firewall default-deny en EXTENDED_AUTONOMY (DAY 150 — Consejo 8/8 + Founder)** | Cuando Vault es inaccesible, el firewall-acl-agent pasa a bloquear todo tráfico nuevo. La pérdida de Vault es un indicador de ataque inminente, no una razón para relajar la defensa. | DAY 150 |
| **Reconciliación obligatoria post-Vault (DAY 150 — Consejo 8/8)** | Al recuperar conectividad con Vault, el nodo no vuelve a NORMAL automáticamente. Envía `key_version` actual. Vault responde: válida → NORMAL; revocada → nueva clave; no reconocida → EMECAS. | DAY 150 |
| **Cache cifrada obligatoria en prod (DAY 150 — Founder)** | Seed maestra en texto plano: JAMÁS. En producción, cache solo si filesystem cifrado (LUKS o equivalente). Sin cifrado de disco → Vault obligatorio en cada arranque. | DAY 150 |
| **MAC unicast como identidad primaria** | `HMAC-SHA256(K_pseudo, MAC)`. Jerarquía MAC→hostname→IP. `Host` vs `NetworkPresence`. MAC nunca sale del nodo. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Pseudonimización determinista K_pseudo** | HMAC-SHA256 con clave por instalación en Vault local. Coherencia temporal garantizada. Rotación es evento excepcional. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Paquete mensual edge→central** | Parquet ×2 + plugin firmado + metadatos. idempotency_key = firma Ed25519(batch_content). Estable a N reintentos. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Cola local batches pendientes (D9)** | `/var/spool/argus/batches/pending/`. Independiente de SQLite. Retención 90 días. FIFO. Backoff exponencial. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Neo4j DAG sin ciclos** | Patrón entidad persistente + episodio temporal. Sin PRECEDES materializado — ordenamiento por Episode.period ISO 8601. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Timestamps UTC epoch nanoseconds** | int64 UTC en Parquet. ISO 8601 con sufijo Z en JSON. Sin excepciones. system_clock en C++20, nunca steady_clock. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Vault jerarquía root+operativo** | Vault central = root of trust (wrapping keys). Vault local = operativo (K_pseudo, Ed25519, seeds). | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **Flujo GDPR Art. 17** | Borrado via comando firmado Ed25519 desde instalación → DELETE en Neo4j → auditoría certificada inmutable. | ADR-0043 v4 · Consejo 8/8 · DAY 147 |
| **FailureAction=poweroff ELIMINADO (DAY 149 — Consejo 8/8)** | systemd NO apaga el host en fallo crypto. Pipeline offline + alerta CRITICAL. Host sigue vivo para diagnóstico forense. En infraestructura crítica, el host offline es peor que el NDR offline. | DAY 149 |
| **Edge nodes autónomos (DAY 149 — Consejo 8/8)** | Los nodos edge siguen operando si el servidor central (Jenkins/Vault) está caído. Keypair en memoria, ZeroMQ abierto. Servidor central gestiona lifecycle y rotación pero no bloquea protección activa. Cache tmpfs TTL=72h prod. | DAY 149 |
| **EMECAS PROFILE=production en merge a main con código (DAY 149 — Founder)** | Cada merge a main que incluya código C++20 (no solo infra/docs) requiere `vagrant destroy -f && vagrant up && make bootstrap && make PROFILE=production test-all`. Registrado como recordatorio para DAY 150+ cuando se implemente vault_client. | DAY 149 |
| **SOS webhook desde edge (DAY 149 — Founder)** | Cada despliegue en cliente configura webhook de alerta (Discord/Telegram/email) que dispara desde el edge directamente. Independiente del servidor central. Escalado por TTL cache restante. Sin internet = problema físico que trasciende el software. | DAY 149 |
| **ADR-035 OQ-2 CERRADA** | Topología etcd parametrizada por tamaño de instalación. Single-node aceptado en instalaciones pequeñas con SPOF documentado. | ADR-0043 v4 · cierra ADR-035 OQ-2 · DAY 147 |
| **ADR-038 §Anonimización SUPERSEDIDA** | Rotating salt → HMAC determinista (ADR-0043 D2-D3). BitTorrent → ZeroMQ (ADR-0043 D4). Resto ADR-038 vigente. | ADR-0043 v4 · DAY 147 |
---

## 📊 Estado global del proyecto

```
Foundation + Thread-Safety:             100% ✅
Cross-check E2E community_id (3 ventanas):  100% ✅  DAY 171 — aRGus+Suricata+Zeek convergen al diana sobre paquete real
community_id helper observable + test TDH:  100% ✅  DAY 171 — community_id_log.{hpp,cpp}, ARGUS_CID_CROSSCHECK, TSV 7 campos
tools/community_id_crosscheck.py:           100% ✅  DAY 171 — paridad por valor, agree/disagree/solo
docs/acceptance_criteria.md congelado:      100% ✅  DAY 171 — Consejo 8/8, categorías DROP/CONFIG/POLICY/BUG/UNKNOWN
DEBT-ARGUSPP-COUNTER-DUMP-001:                0% ⏳  P1 DAY 172 — volcado contadores aRGus a fichero parseable
Consumidor F1 bronce→grafo (IGraphSink + loop):  100% ✅  DAY 179 — i_graph_sink.hpp + LoggingGraphSink + loop one-shot/--follow, 3/3 tests
DEBT-FLOWUID-SEQ-COLLISION-001:                    0% ⏳  P2 (seq_in_window=0 fijo en el loop)
DEBT-TEST-COL17-CONTRACT-DRIFT-001:                0% ⏳  P2 (fixture reader "4" vs símbolo DetectorSource)
DEBT-ENGINE-INOTIFY-001:                           0% ⏳  P3 (tail-poll vs inotify en --follow)
DEBT-DOC-FLOWUID-NEO4J-KUZU-001:                   0% ⏳  P3 (comentarios flow_uid.hpp dicen Neo4j)
HMAC Infrastructure:                    100% ✅
F1=0.9985 (CTU-13 Neris):              100% ✅
CryptoTransport (HKDF+AEAD):            100% ✅
ADR-025 Plugin Integrity (Ed25519):     100% ✅
TEST-INTEG-4a/4b/4c/4d/4e + SIGN:      100% ✅
arXiv:2604.04952 PUBLICADO:             100% ✅
PHASE 3 v0.4.0:                         100% ✅
PHASE 4 v0.5.0-preprod:                 100% ✅
ADR-026 XGBoost Prec=0.9945:            100% ✅
ADR-037 safe_path v0.5.1-hardened:      100% ✅  DAY 124
DEBT-PROD-APPARMOR-COMPILER-BLOCK-001:  100% ✅  DAY 133
DEBT-PROD-FALCO-EXOTIC-PATHS-001:       100% ✅  DAY 133
DEBT-PROD-FS-MINIMIZATION-001:           60% 🟡  DAY 133 (parcial)
vagrant/hardened-x86/ completo:         100% ✅  DAY 133
DEBT-PAPER-FUZZING-METRICS-001:         100% ✅  DAY 134
DEBT-KERNEL-COMPAT-001:                 100% ✅  DAY 134
ADR-040 ML Retraining Contract (def.):  100% ✅  DAY 134
ADR-041 HW Acceptance Metrics (def.):   100% ✅  DAY 134
make hardened-full EMECAS:              100% ✅  DAY 135
DEBT-PROD-APT-SOURCES-INTEGRITY-001:    100% ✅  DAY 135
DEBT-CONFIDENCE-SCORE-001:              100% ✅  DAY 135
arXiv replace v15→v18:                  100% ✅  DAY 135
v0.6.0-hardened-variant-a mergeado:     100% ✅  DAY 136
docs/KNOWN-DEBTS-v0.6.md:              100% ✅  DAY 136 (actualizado DAY 138)
DEBT-CAPTURE-BACKEND-ISP-001:           100% ✅  DAY 138
DEBT-VARIANT-B-PCAP-IMPL-001:          100% ✅  DAY 138 (8/8 tests)
DEBT-COMPILER-WARNINGS-CLEANUP-001:    100% ✅  DAY 144 (ODR LTO production gate PASSED)
ADR-029 Variant A vs B x86 (DAY 145):  100% ✅  DAY 145 (experimento comparativo completo)
Experimento Suricata vs aRGus (DAY 146):  100% ✅  DAY 146 (0 alertas ET Open vs F1=0.9985)
Paper Draft v19:                        100% ✅  DAY 145 (§6 ADR-029 + §10.9 + §11.17 + §12)
Paper Draft v20:                        100% ✅  DAY 146 (§8.13 Suricata + tab:comparison empírico)
Paper Draft v21:                        100% ✅  DAY 147 (§8.13 hallazgos reales + HTTP C2 + Springer 2023)
Paper Draft v22:                        100% ✅  DAY 147 (§8.14 tres paradigmas + abstract + conclusion + §13)
Paper Draft v23:                        100% ✅  DAY 148 (offline validation + §10 Future Work + abstract complementariedad)
arXiv replace v3 (v19→v23):            100% ✅  DAY 148 (submit/7576269)
Experimento Suricata offline (DAY 148): 100% ✅  DAY 148 (0 ET signatures, 323,154 pkts, irrefutable)
Experimento Zeek 8.1.2 (DAY 147):     100% ✅  DAY 147 (offline, 3 runs determinísticos, parse_results_zeek_v2.py)
Bug fix pipeline-status pgrep:          100% ✅  DAY 147 (commit 42c04b06)
Bootstrap múltiple x86 A/B:            100% ✅  DAY 145 (bootstrap-x86-ebpf + bootstrap-x86-libpcap)
feature/variant-b-libpcap mergeado:    100% ✅  DAY 145 → v0.7.0-variant-b
DEBT-PCAP-CALLBACK-LIFETIME-DOC-001:   100% ✅  DAY 141
DEBT-VARIANT-B-CONFIG-001:             100% ✅  DAY 141 (9/9 tests, 0 warnings)
Bug Makefile seed-client-build:         100% ✅  DAY 141 (commit 63a37d9d)
DEBT-VARIANT-B-BUFFER-SIZE-001:        100% ✅  DAY 142 (commit 7c4dba58)
DEBT-VARIANT-B-MUTEX-001 (Nivel 1):    100% ✅  DAY 142 (commit 9458a90d)
DEBT-IRP-NFTABLES-001:                 100% ✅  DAY 143 — CERRADA (sesión 3/3 completa)
DEBT-IRP-SIGCHLD-001:                 100% ✅  DAY 144 (SA_NOCLDWAIT + test NoZombiesAfterNForks)
DEBT-IRP-AUTOISO-FALSE-001:           100% ✅  DAY 144 (única fuente verdad + 5 tests)
DEBT-IRP-BACKUP-DIR-001:             100% ✅  DAY 144 (/run/argus/irp/ + AppArmor)
DEBT-IRP-TMPFILES-001:               100% ✅  DAY 146 (tmpfiles.d + provision.sh)
DEBT-IRP-IPSET-TMP-001:               100% ✅  DAY 146 (ipset_wrapper /run/argus/irp/)
DEBT-EMECAS-VERIFICATION-001:          100% ✅  DAY 146 (README blockquote EMECAS)
DEBT-IRP-FLOAT-TYPES-001:              100% ✅  DAY 148 — CERRADA (float consistente, parche IEEE 754 eliminado)
DEBT-IRP-PROB-CONJUNTA-001:             0% ⏳  P1 post-FEDER (función prob. conjunta multi-señal)
DEBT-PROTO-DETECTION-TYPES-001:         0% ⏳  Baja post-MITRE/CTF (ampliar enum DetectionType)
DEBT-ETCD-HA-QUORUM-001:                0% ⏳  P0 post-FEDER (OBLIGATORIO)
DEBT-MUTEX-ROBUST-001:                   0% ⏳  post-FEDER (tras HA etcd)
DEBT-IRP-MULTI-SIGNAL-001:              0% ⏳  post-FEDER
DEBT-IRP-LAST-KNOWN-GOOD-001:           0% ⏳  post-FEDER
DEBT-IRP-QUEUE-PROCESSOR-001:           0% ⏳  post-merge
BACKLOG-PAPER-METHODOLOGY-001:             0% ⏳  post-FEDER (paper cs.SE TDH+Consejo)
BACKLOG-DEPLOY-CALCULATOR-001:             0% ⏳  cuando llegue hardware físico
BACKLOG-HARDWARE-FEDER-001:               0% ⏳  coordinando con Andrés (RPi+N100+switch)
BACKLOG-ZMQ-TUNING-001:                100% ✅  DAY 155 — HWM + RECONNECT_IVL en todos los sockets
BACKLOG-BENCHMARK-CAPACITY-001:           0% ⏳  FEDER Year 1 Deliverable
BACKLOG-BUILD-WARNING-CLASSIFIER-001:    0% ⏳  post-FEDER (grep/awk script)
DEBT-LLAMA-API-UPGRADE-001:              0% ⏳  post-FEDER (salvo CVE)
DEBT-ODR-CI-GATE-001:                    0% ⏳  requiere servidor CI/CD
DEBT-GENERATED-CODE-CI-001:              0% ⏳  requiere servidor CI/CD
DEBT-MAYBE-UNUSED-MIGRATION-001:         0% ⏳  cosmético, post deudas P0
DEBT-EMECAS-AUTOMATION-001:              0% ⏳  post deudas P0
DEBT-JENKINS-SEED-DISTRIBUTION-001:      0% ⏳  pre-FEDER
DEBT-CRYPTO-MATERIAL-STORAGE-001:      100% ✅  DAY 149 (Vault dev mode + K_pseudo prototipo validado)
DEBT-KEY-SEPARATION-001:                 0% ⏳  post-FEDER
DEBT-ADR040-001..012:                    0% ⏳  post-FEDER Año 1
DEBT-ADR041-001..006:                    0% ⏳  pre-FEDER
ADR-0043 v4 Memoria Episódica Distribuida:  100% ✅  DAY 147 (Consejo 8/8 · ACEPTADO)
ADR-035 OQ-2 cerrada (etcd topología):     100% ✅  DAY 147 (referenciada en ADR-0043 D6)
DEBT-PARQUET-SCHEMA-001:                   100% ✅  DAY 149 (schema Arrow v1.0, 207K filas, 11-12x, roundtrip PASSED)
DEBT-VAULT-FEDERATION-001:                   0% ⏳  P1 pre-FEDER (offboarding instalaciones GDPR)
DEBT-LEGAL-DATA-RETENTION-001:               0% ⏳  P1 pre-FEDER (dictamen jurídico retención datos)
DEBT-KPSEUDO-ROTATION-MIGRATION-001:         0% ⏳  P1 pre-FEDER (migración Neo4j tras rotación K_pseudo)
DEBT-GDPR-ERASURE-001:                       0% ⏳  P1 pre-FEDER (flujo derecho al olvido Art. 17)
DEBT-KPSEUDO-HKDF-HIERARCHY-001:             0% ⏳  P3 post-FEDER (jerarquía HKDF para K_pseudo)
DEBT-VAULT-PROVISION-PROD-001:             100% ✅  DAY 149 (Vault/Ansible/Jinja2/Jenkins en Vagrant)
ADR-044 CI/CD Crypto Pipeline:             100% ✅  DAY 149 (definido, Consejo 8/8, impl DAY 150+)
ICryptoProvider + SeedFileProvider + VaultProvider: 100% ✅  DAY 151 (factoría, tests, etcd STEP 0)
DEBT-KEYPAIR-LIFECYCLE-PROD-001:          100% ✅  DAY 157 — 3 niveles dev/staging/prod, exit 1 en prod sin keypair
DEBT-BOOTSTRAP-STATUS-SIGNATURE-001:    100% ✅  DAY 157 — bootstrap-status.json firmado Ed25519, escritura atómica
DEBT-AUTONOMY-STATE-PERSISTENCE-001:    100% ✅  DAY 157 — autonomy_state_writer.h 9/9 tests + etcd-server STEP 0c
DEBT-AUTONOMY-CLOCK-INJECTION-001:        0% ⏳  P1 (clock no inyectable)
DEBT-FIREWALL-DENY-SELECTIVE-001:        100% ✅  DAY 155 — cadena argus-autonomy, whitelist obligatoria JSON
DEBT-AUTONOMY-ZMQ-EVENTS-001:           100% ✅  DAY 155 — AutonomyPublisher + AutonomySubscriber (ipc://)
DEBT-AUTONOMY-CRYPTO-INTEGRATION-001:   100% ✅  DAY 156 — CERRADA. 7/7 + 4/4 tests. EMECAS verde.
ADR-045 VaultClient Decomposition:      100% ✅  CERRADA DAY 154 — v0.8.0-adr045
Ansible+Jinja2 deploy_configs pipeline:    100% ✅  DAY 149 (3 templates, playbook, 9 OK 0 failed)
Paper Abstract v24:                        100% ✅  DAY 149 (architecturally complementary by design)
DEBT-PARQUET-TIMESTAMP-NS-001:               0% ⏳  P2 (firewall ms→ns en origen)
DEBT-VAULT-ENTROPY-MIXING-001:               0% ⏳  P2 post-FEDER (mezcla entropy externa)
DEBT-VAULT-HA-001:                           0% ⏳  P1 post-FEDER (Vault HA raft)
DEBT-CRYPTO-STAMPEDE-001:                    0% ⏳  P1 (jitter vault_client)
DEBT-CRYPTO-AUDIT-FINGERPRINT-001:           0% ⏳  P1 (fingerprint etcd)
DEBT-CRYPTO-HEARTBEAT-001:                   0% ⏳  P1 (heartbeat etcd)
DEBT-ALERTING-EDGE-SOS-001:                  0% ⏳  P1 pre-FEDER (SOS webhook edge)
ADR-044 provision_crypto.sh:                100% ✅  DAY 150 (Vault KV v1, familias A/B/C + etcd, idempotente)
ADR-044 vault_client.h/.cpp:               100% ✅  DAY 150 (derivación D12/D13, jitter, cache, 5/5 tests)
ADR-044 Jenkinsfile Provision Crypto:      100% ✅  DAY 150 (stage separado, condicional, artifact)
DEBT-CRYPTO-STAMPEDE-001:                  100% ✅  DAY 150 (jitter implementado en vault_client.cpp)
Decisión open-core plugin system:          100% ✅  DAY 150 (Consejo 8/8 + Founder)
Decisión autonomía extendida Opción D:     100% ✅  DAY 150 (Consejo 8/8)
DEBT-CRYPTO-AUTONOMY-001:                    0% ⏳  P1 pre-FEDER (máquina de estados EXTENDED_AUTONOMY)
DEBT-FIREWALL-AUTONOMY-MODE-001:           100% ✅  CERRADA DAY 154 (FirewallAutonomyReactor)
DEBT-CRYPTO-REVOCATION-LOCAL-001:            0% ⏳  P1 post-FEDER (revocación offline)
DEBT-CRYPTO-RECONCILIATION-001:            100% ✅  DAY 157 — shared_mode + staleness guard 30s, 9/9 tests
DEBT-CRYPTO-CACHE-PERSISTENT-PROD-001:       0% ⏳  P1 pre-FEDER (cache cifrada en prod edge)
DEBT-EMECAS-DUAL-COMPILATION-001:          100% ✅  DAY 162 — test-dual-compilation, 4/4 OK
DEBT-LICENSE-VAULT-001:                      0% ⏳  P2 post-FEDER (servidor licencias en Vault)
DEBT-PLUGIN-ENTERPRISE-001:                  0% ⏳  P2 post-FEDER (definir plugins enterprise)
ADR-031 aRGus-seL4:                      0% ⏳  branch independiente
DEBT-ALERTING-EDGE-SOS-001:             100% ✅  DAY 158 — alert_client.hpp 10/10 tests, Discord+Telegram
DEBT-FIREWALL-CRYPTO-FORMAT-001:        100% ✅  DAY 159 — dos bugs encadenados DAY 98, 100% drop rate resuelto
Synthetic injectors ADR-013 PHASE 2:    100% ✅  DAY 159 — SeedClient+CryptoTransport+LZ4-LE, DAY-49 code eliminado
make test-e2e (gate E2E real):          100% ✅  DAY 159 — synthetic-full + synthetic-firewall + live, EMECAS++ verde
DEBT-WIRE-PROTOCOL-TEST-001:            100% ✅  DAY 161 — 6/6 tests, common/tests/ + make test-wire-protocol
DEBT-E2E-LIVE-DELTA-001:                 60% 🟡  DAY 161 — fix delta OK, falta inyector sintético mínimo
DEBT-ALERTING-VAULT-001:                  0% ⏳  P2 (credenciales Discord/Telegram a Vault)
PASO 1 plugin-loader validate_or_abort():       100% ✅  DAY 162 — tuple<4>, ARGUS_VAULT_ENABLED, namespace correcto
PASO 4 test-e2e-vault:                          100% ✅  DAY 162 — 6/6 vault_provider + smoke etcd-server enterprise
BACKLOG-CRYPTO-VENDOR-KEY-001:                  100% ✅  DAY 163 — Modelo B, vault-enterprise-bootstrap, CMake guard
BACKLOG-CRYPTO-HOT-RELOAD-001:                  100% ✅  DAY 163 — CryptoProviderHandle RCU 9/9 tests, header-only
DEBT-ETCD-REGISTRAR-REAL-001:                     0% ⏳  P0 DAY 164 (StubEtcdRegistrar → HttpEtcdRegistrar real, prerequisito FASE 2)
BACKLOG-CRYPTO-EPOCH-001:                         0% ⏳  P1 DAY 164-165 (CryptoEpoch etcd + ADR-045 v2)
BACKLOG-CRYPTO-DUAL-KEY-ZMQ-001:                  0% ⏳  P1 DAY 165-166 (ventana dual-key ZMQ)
BACKLOG-CRYPTO-E2E-ROTATION-001:                  0% ⏳  P1 DAY 166-167 (test-e2e-rotation Vault HA)
BACKLOG-CRYPTO-OPERABILITY-001:                   0% ⏳  P2 DAY 167-168 (runbook + métricas + circuit breaker)
BACKLOG-CRYPTO-JENKINS-AUTOMATION-001:            0% ⏳  P2 DAY 168+ (Jenkins pipeline rotación)

DEBT-ENTERPRISE-PLUGIN-001:             100% ✅  DAY 160 — vault_provider.so 6/6 tests, Vault+Jenkins operacionales
DEBT-JENKINS-PROD-001:                    0% ⏳  P0 post-hardware (Jenkins CI/CD en hardware físico)
DEBT-EMECAS-TEST-TO-MERGE-001:            0% ⏳  P1 (pirámide 4 niveles: unit+wire+integ+E2E)
DEBT-WIRE-CRYPTO-INTEGRATION-TEST-001:    0% ⏳  P2 post-Suricata (test integración CryptoTransport+wire protocol)
DEBT-CONFIG-JINJA2-PIPELINE-001:          0% ⏳  P2 — Jinja2 config pipeline, varios días, post-hardware UEx
DEBT-PACKAGE-DEB-001:                     0% ⏳  P2 post-FEDER — paquete .deb artefacto primario
Jenkinsfile.dev + Jenkinsfile.prod:      100% ✅  DAY 161 — separación dev/prod, agent any vs argus-server
DEBT-ETCD-REGISTRAR-REAL-001:                  100% ✅  DAY 164 — HttpEtcdRegistrar REST 5/5 tests, WatchState CONNECTED/DEGRADED/STALE
BACKLOG-CRYPTO-EPOCH-001:                       100% ✅  DAY 164 — CryptoEpochCoordinator 5/5 tests, etcd-server integrado
BACKLOG-CRYPTO-DUAL-KEY-ZMQ-001:               100% ✅  DAY 165 — FASE 3: wire header epoch_id, 13/13 tests
BACKLOG-CRYPTO-E2E-ROTATION-001:               100% ✅  DAY 166 — Live rotation Acto II+III verdes, gate completado
BACKLOG-EMECAS-ENTERPRISE-001:                 100% ✅  DAY 166 — EMECAS++ 3 actos verdes, merge a main
DEBT-VAULT-RECONNECT-001:                       100% ✅  DAY 165/166 — caché inline preexistente confirmada, Acto III no requirió código nuevo
DEBT-CRYPTO-NEGATIVE-TEST-001:                  100% ✅  DAY 166 — test epoch_id=0xFFFF rechazado, EMECAS++ verde
BACKLOG-CI-ENTERPRISE-001:                        0% ⏳  P1 — Jenkins gate make emecas++ (post-merge, requiere hardware FEDER)
DEBT-FIREWALL-BUILD-LEGACY-001:                   0% ⏳  P3 — firewall-acl-agent/build ruta antigua (no bloquea)
DEBT-CMAKE-GRAPH-INVARIANTS-001:                  0% ⏳  P1 — lint CI targets duplicados CMake (DAY 163, Consejo 8/8)
BACKLOG-EMECAS-VAULT-E2E-001:                   100% ✅  DAY 166 — cubierto por BACKLOG-EMECAS-ENTERPRISE-001 Acto I
```

---

## 📝 Notas del Consejo de Sabios — ADR-0043 v4 (8/8) · DAY 147

> "ADR-0043 v4 — APROBADO UNÁNIMEMENTE. Cuatro versiones, tres rondas de revisión del Consejo, ocho modelos.
>
> **Decisiones clave:**
> - Identidad por MAC unicast con jerarquía de fallback (MAC→hostname→IP). DHCP no rompe la coherencia del grafo.
> - Pseudonimización determinista HMAC-SHA256 con K_pseudo por instalación en Vault local. La MAC nunca abandona el nodo.
> - idempotency_key = firma Ed25519(batch_content). Estable a través de cualquier número de reintentos.
> - Cola local /var/spool/argus/batches/ independiente de SQLite. Retención 90 días. OQ-1 convertida en D9.
> - DAG Neo4j sin PRECEDES materializado. Episode.period ISO 8601 como eje temporal.
> - Timestamps UTC epoch nanoseconds en Parquet. system_clock en C++20.
> - ADR-035 OQ-2 cerrada: topología etcd parametrizable por tamaño de instalación.
> - ADR-038 §Anonimización y §Canal de distribución supersedidos.
>
> **Deudas P0/P1 pre-FEDER registradas:** DEBT-PARQUET-SCHEMA-001 (P0 bloqueante), DEBT-VAULT-FEDERATION-001, DEBT-LEGAL-DATA-RETENTION-001, DEBT-KPSEUDO-ROTATION-MIGRATION-001, DEBT-GDPR-ERASURE-001.
>
> **Próximo paso:** examinar CSVs reales de ml-detector y firewall-acl-agent en entorno Vagrant para cerrar DEBT-PARQUET-SCHEMA-001. Sin schema real no hay contrato de interfaz.
>
> 'La memoria distribuida no es solo almacenamiento: es un pacto de confianza temporal entre el edge y el centro.' — Qwen"
> — Consejo de Sabios (8/8) · DAY 147
## 📝 Notas del Consejo de Sabios — DAY 147 (8/8)

> "DAY 147 — Experimento de tres paradigmas completado. CTU-13 Neris, condiciones idénticas.
>
> **Resultados:** Suricata 6.0.10: F1=0.000 (sin firmas, comportamiento correcto). Zeek 8.1.2 (default): F1=0.042, Precision=1.000, 14 TP (SSL::Invalid_Server_Cert). aRGus NDR: F1=0.9985, Recall=1.000, 646 TP.
>
> **Consenso P1 — Validez metodológica (7/8):** El modo offline de Zeek es estándar aceptado para pcaps históricos. La asimetría favorece a Zeek (100% paquetes vs Suricata live con 2,630 dropped). Declarar explícitamente en el paper — ya está hecho. Kimi (1/8): ejecutar `suricata -r neris.pcap` offline para blindar completamente la comparativa. Acción: P0 bloqueante DAY 148.
>
> **Consenso P2 — Framing científico (8/8):** Framing correcto y publicable. Refinamiento: usar 'measurement layer' (Zeek) vs 'classification layer' (aRGus) — más preciso que observabilidad/detección (Claude). ChatGPT: 'Observability does not imply classification' como frase del abstract. Kimi: elevar de benchmark a contribución taxonómica (arquitecturas de decisión, no ranking de rendimiento). Qwen: 'registrar el mundo vs juzgarlo automáticamente'. El experimento de tres vías es el único que produce el hallazgo — con dos sistemas sería invisible.
>
> **Consenso P3 — Zeek Phase 2 (7/8 → future work):** Phase 1 out-of-the-box suficiente para arXiv. Phase 2 con Intel framework, threat feeds, detect-botnets.zeek queda como future work explícito en §10. Gemini: feeds de 2026 no encontrarían nada de 2011 — Phase 2 reintroduce el paradigma de firmas. DeepSeek: si hay tiempo, un solo script IRC (detect-botnets.zeek) cierra el flanco del revisor.
>
> **Hallazgo adicional DAY 147:** Búsqueda ruleset ET Open agosto 2011 — no encontrado en fuentes públicas (Wayback Machine, GitHub ET, SecurityOnion, ossim). Neris escenario 42 usa HTTP C2 (no IRC según README), pero weird.log confirma IRC presente (irc_invalid_command:30). El paradigma gap es más profundo que signature aging solo.
>
> **Acciones DAY 148:**
> (1) `suricata -r neris.pcap` — 10 minutos, blinda la comparativa.
> (2) Refinar §8.14: measurement/classification layer.
> (3) §10 Future Work: Zeek Phase 2 con detect-botnets.zeek mencionado.
> (4) DEBT-IRP-FLOAT-TYPES-001 — aplazada de DAY 147.
> (5) Decisión arXiv replace v22.
>
> 'No estamos comparando herramientas — estamos comparando filosofías: registrar el mundo vs juzgarlo automáticamente.' — Qwen · DAY 147"
> — Consejo de Sabios (8/8) · DAY 147

## 📝 Notas del Consejo de Sabios — DAY 146 (8/8)

> "DAY 146 — Experimento comparativo Suricata 6.0.10 (50,010 reglas ET Open Mayo 2026) vs aRGus NDR sobre CTU-13 Neris 2011. Condiciones idénticas de hardware, VM, dataset y topología de red.
>
> **Resultado:** Suricata: 0 alertas. aRGus: F1=0.9985, Recall=1.0000.
>
> **Interpretación unánime (8/8):** No es un fallo de Suricata. El motor procesó el tráfico correctamente. Las reglas ET Open 2026 no cubren el botnet Neris 2011 porque esas firmas han sido retiradas. El resultado es el comportamiento esperado de un IDS de firmas cuando no existe regla para la amenaza.
>
> **Significado científico:** Primera comparativa directa publicada entre NDR ML embebido e IDS de firmas en producción sobre el mismo dataset. Corrobora Sommer & Paxson (2010): firmas = conocimiento previo necesario; comportamiento = generalización temporal. aRGus fue entrenado con datos sintéticos que modelan comportamiento, no con CTU-13 directamente.
>
> **Consenso sobre narrativa:** Los sistemas son complementarios, no competidores. Un despliegue hospitalario óptimo combinaría ambos. No atacar a Suricata en el paper.
>
> **Pendiente:** buscar ruleset ET Open histórico (~agosto 2011) para separar 'firma nunca existió' de 'firma retirada'. Ambos resultados son científicamente válidos.
>
> 4 deudas técnicas cerradas. EMECAS verde. v0.7.1-day146 tagueado.
>
> 'El cero de Suricata no es un error — es una coordenada en el mapa de la evolución de las amenazas.' — Qwen · adaptado"
> — Consejo de Sabios (8/8) · DAY 146


## 📝 Notas del Consejo de Sabios — DAY 144 (8/8)
## 📝 Notas del Consejo de Sabios — DAY 145 (8/8)

> "DAY 145 — Primer experimento comparativo ADR-029 Variant A (eBPF) vs Variant B (libpcap) en x86-64 VirtualBox. Resultado contraintuitivo: libpcap ~2× throughput que eBPF a 50/100 Mbps. Causa identificada: virtio no expone driver XDP nativo, eBPF cae a modo SKB genérico. En hardware físico con NIC XDP nativa, se espera inversión.
>
> **Sobre los 2,630 failed packets:** artefacto fijo del pcap CTU-13 Neris. Frames jumbo que superan MTU VirtualBox (errno=90 EMSGSIZE). Conteo idéntico en los 6 runs confirma origen en el fichero, no en el pipeline. El sniffer nunca ve esos frames — no son pérdidas de captura. Documentado en README, BACKLOG y paper v19 para evitar confusión futura.
>
> **Equivalencia funcional A/B confirmada:** ambas variantes procesan el corpus Neris completo sin errores de pipeline. La comparación de rendimiento real queda pendiente de hardware físico — que es exactamente el argumento FEDER.
>
> **Bootstrap múltiple:** `bootstrap-x86-ebpf` (Variant A, referencia) y `bootstrap-x86-libpcap` (Variant B). `bootstrap` queda como alias de A — el EMECAS habitual no cambia. `pipeline-status` distingue variante activa e impide invariant violation.
>
> **Paper v19:** §6 nueva subsección con tabla comparativa, interpretación virtio/SKB, y valor científico. El hallazgo es publicable tal cual: el delta A/B depende críticamente del hardware subyacente.
>
> 'Hacer ciencia es esto: observar algo contraintuitivo, identificar la causa, y convertirlo en evidencia empírica para el siguiente argumento.' — Founder DAY 145"
> — Consejo de Sabios (8/8) · DAY 145



> "DAY 144 — Tres deudas P0 IRP cerradas en una sesión de madrugada (04:00-08:00). Gate ODR production superado tras corregir tres categorías de violaciones reales bajo `-flto -Werror`.
>
> **DEBT-IRP-SIGCHLD-001 (8/8):** `SA_NOCLDWAIT` en `setup_signal_handlers()`. El kernel recoge hijos muertos automáticamente. `SigchldTest.NoZombiesAfterNForks` — 20 forks, 500ms, cero zombies. PASSED.
>
> **DEBT-IRP-AUTOISO-FALSE-001 (8/8 unánime):** `isolate.json` es la única fuente de verdad. Campo `auto_isolate` obligatorio. Fallo ruidoso si falta. Sin fallback silencioso. Un FP sobre ventilador mecánico es un evento clínico, no un bug. 5 tests nuevos PASSED.
>
> **DEBT-IRP-BACKUP-DIR-001 (8/8 unánime):** `/tmp` eliminado de la ruta IRP. `/run/argus/irp/` (tmpfs, 0700). AppArmor actualizado. provision.sh actualizado. Dry-run PASSED.
>
> **Gate ODR (confirmación empírica):** `make PROFILE=production all` encontró 3 ODR violations reales que el build debug nunca habría detectado: (1) `tree_0[]`..`tree_99[]` con tipos distintos en dos headers incluidos en distintas unidades de compilación → anonymous namespace; (2) protobuf stale de noviembre 2025 en `src/protobuf/` → eliminado (40k líneas); (3) `assert()` desactivado por `-DNDEBUG` en tests → `-UNDEBUG` en targets de test.
>
> **Consenso sobre experimento comparativo (P4):** No es una competición. Es una caracterización de paradigmas complementarios. La afirmación publicable es: 'Los sistemas basados en firmas y los basados en comportamiento son complementarios. Un despliegue hospitalario óptimo combinaría ambos.' aRGus como cooperador, no como sustituto.
>
> **Consenso P3 multi-señal:** Qwen propone acumulador de evidencia con decadencia exponencial — determinista, sin reentrenamiento, auditable, estándar NIST/MITRE. Superior a regresión logística para infraestructura crítica. Adoptado.
>
> 65/65 tests verdes. Gate ODR: ALL COMPONENTS BUILT [production].
>
> 'El gate ODR no es burocracia — es la única herramienta que ve lo que el compilador diario no ve.' — ChatGPT"
> — Consejo de Sabios (8/8) · DAY 144

## 📝 Notas del Consejo de Sabios — DAY 143 (8/8)

> "DAY 143 — DEBT-IRP-NFTABLES-001 sesión 3/3 CERRADA. IRP completo: config → disparo → fork()+execv() → AppArmor enforce → 12 tests. Bug IEEE 754 encontrado por tests — `float 0.95f → double 0.9499...` — corregido. 7/7 perfiles AppArmor enforce en hardened VM.
>
> Cinco deudas nuevas registradas tras Consejo:
>
> **DEBT-IRP-SIGCHLD-001 (8/8 unánime):** SA_NOCLDWAIT — el kernel recoge hijos muertos automáticamente. Sin zombies en ataques persistentes. P0 pre-merge.
>
> **DEBT-IRP-AUTOISO-FALSE-001 (8/8 unánime):** auto_isolate: false por defecto. La regla DAY 142 queda reemplazada. En hospitales, la automatización sin onboarding explícito es un riesgo de vida. P0 pre-merge.
>
> **DEBT-IRP-BACKUP-DIR-001 (8/8 unánime):** /tmp es peligroso para artefactos IRP. Migrar a /run/argus/irp/ (volátil) + /var/lib/argus/irp/ (persistente). Falco vigila ambas rutas. P0 pre-merge.
>
> **DEBT-IRP-FLOAT-TYPES-001 (dividido):** Mezcla float/double en lógica de decisión es un error de diseño. La tolerancia 1e-6 es un parche. Unificar tipos. Investigar qué produce exactamente el ml-detector antes de decidir el tipo correcto. P1 pre-FEDER.
>
> **DEBT-IRP-PROB-CONJUNTA-001 (8/8):** Dos señales AND no son suficientes para hospital. Función probabilidad conjunta sobre todas las señales disponibles — explicable, auditable, publicable. No implementar topología por quirófano (Gemini) — inviable a escala global. P1 post-FEDER.
>
> 'Un escudo que corta sin medir no protege: amputa.' — Qwen"
> — Consejo de Sabios (8/8) · DAY 143


## 📝 Notas del Consejo de Sabios — DAY 142 (8/8)

> "DAY 142 — Seis commits. Tres DEBTs cerradas. El IRP pasa de arquitectura a sistema ejecutable y verificable.
>
> P1 (8/8 + founder): Umbral único `score >= 0.95` para FEDER, pero nunca como señal única. Mínimo dos condiciones AND: score + event_type. En entornos hospitalarios, equipos médicos conectados a intranet/DMZ (monitores de quirófano, bombas de infusión) son activos que `firewall-acl-agent` debe proteger — un falso positivo que los aísle es inaceptable. La señal debe ser explicable, auditable y multi-componente. Platt scaling registrado como sub-tarea de DEBT-ADR040-002.
>
> P2 (8/8): `fork()+execv()` obligatorio. El firewall-acl-agent nunca puede morir durante un incidente. Es el único componente que puede registrar evidencia y ejecutar rollback. `FD_CLOEXEC` en descriptores heredados. `prctl(PR_SET_PDEATHSIG, SIGTERM)` en el hijo.
>
> P3 (8/8): AppArmor `enforce` desde el primer deploy. Perfiles aportados por Gemini y Kimi para combinar en sesión 3.
>
> P4 (8/8): Diseño actual de rollback correcto para FEDER. `DEBT-IRP-LAST-KNOWN-GOOD-001` registrada post-FEDER.
>
> Founder: el mutex via tmux es provisional — `DEBT-MUTEX-ROBUST-001` post-FEDER. La raíz del problema es etcd single-node — `DEBT-ETCD-HA-QUORUM-001` es deuda crítica obligatoria, no opcional. Un sistema de coordinación que depende de una única fuente de verdad que puede caer no es robusto en producción hospitalaria.
>
> 'auto_isolate: true por defecto. Instalar y funcionar. Un hospital que no toca la configuración debe estar protegido.' — Founder
>
> 'El agente de firewall debe sobrevivir al aislamiento. Un agente muerto durante un ataque activo es exactamente lo que el atacante busca.' — Claude, Grok, DeepSeek, Gemini, Kimi, Mistral, Qwen, ChatGPT (8/8)"
> — Consejo de Sabios (8/8) · DAY 142

---

## 📝 Notas del Consejo de Sabios — DAY 141 (8/8)

> "DAY 141 — Bug Makefile seed-client-build cerrado. DEBT-PCAP-CALLBACK-LIFETIME-DOC-001 cerrado. DEBT-VARIANT-B-CONFIG-001 cerrado — sniffer-libpcap.json propio + main_libpcap.cpp config-driven. 9/9 tests PASSED. 0 warnings. Emails FEDER enviados a Andrés Caro Lindo.
>
> Q1 (8/8 + founder): Exclusión mutua obligatoria. DEBT-VARIANT-B-MUTEX-001 registrada. Nivel 1 via script bash/python en Makefile, pre-FEDER. La lógica de detección NO entra en los binarios.
>
> Q2 (8/8 + founder): buffer_size_mb pre-FEDER obligatorio. Variable por diseño — script de barrido paramétrico para trazar curva de optimización.
>
> Q3 (8/8 + founder): Script grep/awk determinista para clasificar warnings de build.
>
> 'buffer_size_mb no es una opción de confort — es una variable experimental. Sin ella, el benchmark ARM64 mide el default del kernel, no el hardware.' — Claude"
> — Consejo de Sabios (8/8) · DAY 141

---

## 📝 Notas del Consejo de Sabios — DAY 140 (8/8)

> "DAY 140 — 192 → 0 warnings. `-Werror` activo como invariante permanente. ODR limpio con LTO."
> — Consejo de Sabios (8/8) · DAY 140

---

## 📝 Notas del Consejo de Sabios — DAY 138 (8/8)

> "DAY 138 — ISP cerrado. Pipeline Variant B completo. ODR P0 bloqueante confirmado."
> — Consejo de Sabios (8/8) · DAY 138

---

## 📝 Notas del Consejo de Sabios — DAY 136 (8/8)

> "DAY 136 — v0.6.0-hardened-variant-a mergeado. DEBT-IRP-NFTABLES-001 es P0 pre-FEDER. argus-network-isolate inexistente = fail catastrófico en demo."
> — Consejo de Sabios (8/8) · DAY 136

---

## 📝 Notas del Consejo de Sabios — DAY 134 (8/8)

> "ADR-040 + ADR-041: contratos de calidad ML y métricas de aceptación hardware. Walk-forward obligatorio. Golden set inmutable. Temperatura ARM ≤75°C gate no negociable."
> — Consejo de Sabios (8/8) · DAY 134

---

## 📝 Notas del Consejo de Sabios — DAY 133 (8/8)

> "Transición de 'diseño correcto' a 'comportamiento real verificable'. cap_bpf. AppArmor 6/6. 'Un escudo que no se prueba contra el ataque real es un escudo de teatro.' — Qwen"
> — Consejo de Sabios (8/8) · DAY 133

---


## 📝 Notas del Consejo de Sabios — DAY 165 (8/8)

> "DAY 165 — Deliberación sobre el diseño del protocolo EMECAS++ enterprise. Seis preguntas, 8 modelos, decisiones finales de Alonso como árbitro.
>
> **P1 — Arquitectura del protocolo (UNANIMIDAD C):** `make emecas` = OSS sin cambios. `make emecas++` = superset anidado. Enterprise ⊃ OSS — no puedes tener enterprise verde con OSS roto.
>
> **P2 — Vault dev suficiente (DECISIÓN ALONSO: Sí con evidencia):** Vault dev cubre el camino funcional. Pero se requiere evidencia de que VaultProvider funciona en el pipeline con retry/cache. DEBT-VAULT-RECONNECT-001 abierta P0.
>
> **P3 — Live epoch rotation en EMECAS (DECISIÓN ALONSO: SÍ, mayoría 7/8):** FakeEtcdServer valida lógica unitaria. La cadena real Vault→etcd→CryptoEpochCoordinator→CryptoProviderHandle RCU→wire header→firewall debe ejecutarse al menos una vez en el gate. Claude votó A (solo FakeEtcdServer) — posición minoritaria. El mejor test futuro será el pipeline CI/CD en hardware real (RPi5/N100).
>
> **P4 — Test negativo epoch_id incorrecto (DECISIÓN ALONSO: OBLIGATORIO, mayoría 6/8):** Un epoch_id incorrecto indica bug propio (situación de filo no vista) o abuso externo. Ambos peligrosos. Test obligatorio pre-merge. DEBT-CRYPTO-NEGATIVE-TEST-001 P0.
>
> **P5 — Jenkins gate (UNANIMIDAD):** Merge aceptable sin Jenkins. BACKLOG-CI-ENTERPRISE-001 P1 post-merge.
>
> **P6 — Naming (UNANIMIDAD B):** EMECAS++ oficial. EMECAS = community. EMECAS++ = community + enterprise.
>
> **Decisión Alonso — definición EMECAS++ real (3 actos):**
> Acto I: Arranque nominal — todos los componentes se autentican contra Vault, reciben claves, cifran/descifran, tráfico fluye. Medición: events_processed, crypto_errors==0, epoch_id correcto.
> Acto II: Rotación controlada (5 min o forzada) — pipeline sigue corriendo, epoch_id antes/después distintos, zero drops, crypto_errors==0.
> Acto III: Vault falla en entrega a un componente aleatorio — ese componente trabaja con clave anterior (caché RCU), notifica (log estructurado + señal Jenkins), resto funciona con clave nueva, al recuperar Vault el componente pendiente recibe nueva clave y la aplica. Zero downtime. Datos válidos para paper arXiv.
>
> **Bloqueantes identificados:**
> B1: Estado VaultProvider retry/cache — DESCONOCIDO, prerequisito del Acto III.
> B2: test-e2e-vault no terminado.
> B3: Mecanismo notificación hacia Jenkins — inexistente.
> B4: Script inyección fallo controlado — inexistente.
>
> 'No mergeas hasta ver los tres actos del protocolo verdes y reproducibles.' — Alonso · DAY 165"
> — Consejo de Sabios (8/8) · DAY 165 · feature/day161-enterprise-crypto-integration

## 🧬 HIPÓTESIS CENTRAL — Inmunidad Global Adaptativa

**Formulada:** DAY 128 | **Estado:** Pendiente demostración (DEBT-PENTESTER-LOOP-001)

Un sistema con ACRL converge hacia cobertura de técnicas ATT&CK en tiempo polinomial. Un sistema estático no converge nunca.

### LAB-RANSOMWARE-FIRETEST-SPEC — Diseño de laboratorio para validación de detección de ransomware en red
**Estado:** Diseño cerrado · ejecución pendiente de hardware — DAY 195
**Documento:** `docs/experiments/LAB-RANSOMWARE-FIRETEST-SPEC.md`
**Componente:** laboratorio físico (víctimas x86 + sensor + tap) · cierra el paso de captura del ACRL
Especificación de la prueba de fuego: detonar ransomware real en entorno aislado, capturar con el
sniffer de aRGus, medir qué detecta el pipeline (fast path vs cabeza ML). Hipótesis H1 registrada
con fecha (predicción Alonso: fast > ml). Separa dos experimentos ortogonales: E1 detección
(víctimas x86) y E2 port ARM64 (sensor en RPi, ejecutable YA sobre tráfico benigno). Alimenta
DEBT-RANSOMWARE-ML-HEAD-INERT-001 (diagnóstico) y el reentreno posterior.
**Prereq:** BACKLOG-HARDWARE-FEDER-001 (víctimas x86 + switch con port mirroring + sensor).
**Test de cierre:** detonación capturada → DUAL-SCORE medido → H1 confirmada o refutada.
**Estimación:** semanas (contención seria + procedencia de muestras), post-circuito.

---

*DAY 169 — 2026-05-29 · main @ 21642e87*
*"Via Appia Quality — Un escudo que aprende de su propia sombra."*

## 📝 Notas del Consejo de Sabios — DAY 159 (8/8)

> "DAY 159 — Dos bugs encadenados desde DAY 98 encontrados y corregidos. 61 días de 100% drop rate invisible en el firewall. Primera ejecución EMECAS++ completa con gate E2E real desde VM limpia: TODO VERDE.
>
> **Hallazgo sistémico (ChatGPT, convergencia 8/8):** El problema no fue el bug de endianness — fue que el pipeline tenía un hueco de testing entre unitario y E2E. Los contratos binarios entre componentes nunca fueron validados. La pirámide de testing tiene ahora 4 niveles obligatorios: unit → wire contract → integration → E2E. Cada nivel cubre fallos que el siguiente no puede detectar a tiempo.
>
> **Q1 — Test wire protocol (consenso: sí, ubicación debatida):**
> Test unitario en `common/tests/` — contrato cross-componente. ChatGPT: `common/tests/` porque el contrato pertenece al bus, no a un componente. Gemini propone además modo `check-wire` en `check_e2e_pipeline.py` que samplea mensaje real del bus ZMQ. Mistral en minoría: gate E2E suficiente. Decisión: DEBT-WIRE-PROTOCOL-TEST-001 en `common/tests/`, P1 siguiente merge.
>
> **Q2 — test-e2e-live delta vs absoluto (Gemini/Kimi/Mistral convergentes):**
> Snapshot justo antes del wait de 60s → delta ≥ 1 → mucho más robusto que absoluto histórico. Claude/Grok/DeepSeek: timestamp check sobre absoluto. Decisión: adoptar propuesta Gemini — snapshot+delta de ventana corta. DEBT-E2E-LIVE-DELTA-001 P1.
>
> **Q3 — DEBT-ALERTING-LIBCRYPTO-PROVIDER-001 (consenso: P2, no P0):**
> etcd-server ya alerta. Para FEDER, detección+respuesta > notificación granular. DeepSeek + Kimi: documentar la limitación single-point-alerting en el prospectus FEDER y en §7 del paper. Adoptado.
>
> **Q4 — Auto-adaptación ml_output_injector (unánime: No):**
> Solo endpoint ZMQ desde JSON. Crypto/compresión son canónicos via CryptoTransport — no leer más JSON. Gemini: añadir docstring en el fichero marcando explícitamente que asume LZ4+ChaCha20. DeepSeek: comentario TODO si en el futuro se añade Zstd. Adoptado.
>
> **Q5 — Paralelización test-e2e en Jenkins (unánime: No paralelizar internamente):**
> Estado compartido (pipeline, logs, ZMQ sockets, iptables) hace la paralelización interna peligrosa. Qwen + Kimi: estrategia nightly — `test-all` en cada PR, `test-e2e` en job nocturno. Para FEDER con baja frecuencia de merges, merge gate es aceptable. Grok: `timeout(time: 120, unit: MINUTES)` como safety net en Jenkins. DeepSeek: polling activo de logs para reducir sleeps. Adoptado.
>
> **Decisión Founder post-Consejo:** Prioridad inmediata → primer plugin enterprise real (`vault_provider.so` via ADR-025). Sin un plugin enterprise firmado, el modelo open-core es una promesa en papel. Cierra: DEBT-LICENSE-VAULT-001, modelo de negocio, demo FEDER enterprise. Jenkins en hardware físico real (DEBT-JENKINS-PROD-001) es el siguiente hito de infraestructura — requiere hardware FEDER.
>
> **EMECAS++:** `vagrant destroy -f && vagrant up && make bootstrap && make test-all && make test-e2e` — TODO VERDE. Tag `v0.9.3-day158` en main.
>
> 'Un test que pasa no es evidencia de ausencia de bug — es evidencia de ausencia del test correcto.' — ChatGPT · DAY 159"
> — Consejo de Sabios (8/8) · DAY 159 · v0.9.3-day158

## 📝 Notas del Consejo de Sabios — DAY 157 (8/8)

> "DAY 157 — Cuatro deudas cerradas. El plano de autonomía criptográfica adquiere persistencia, integridad y resiliencia operacional.
>
> **DEBT-AUTONOMY-STATE-PERSISTENCE-001 (6/8 original + correcciones B1):**
> `/var/lib/argus/crypto-autonomy-state.json` con fsync atómico + firma Ed25519. 9/9 tests. Integrado en etcd-server STEP 0c. Vector replay cubierto por timestamp + expiración 24h. Umbral configurable recomendado post-FEDER (ChatGPT: 1h-6h hospitalario; Kimi: 4h default; Claude/Qwen: 24h OK para FEDER MVP).
>
> **DEBT-BOOTSTRAP-STATUS-SIGNATURE-001 (7/8 consenso ExecStartPre=):**
> Fichero efímero firmado Ed25519. `ExecStartPost=` incorrecto — fichero ya no existe en ese momento. Corrección: `ExecStartPre=` en servicios dependientes. DEBT-BOOTSTRAP-STATUS-SIGNATURE-CONSUMERS-001 registrada (P2).
>
> **DEBT-KEYPAIR-LIFECYCLE-PROD-001 (8/8 unánime):**
> Política 3 niveles: dev=genera, staging=genera (pragmático FEDER), prod=exit 1 si ausente. ChatGPT y Kimi: staging debería requerir keypair preexistente para detectar errores de provisioning antes de prod. Registrado como mejora P2 post-FEDER.
>
> **DEBT-CRYPTO-RECONCILIATION-001 + STALENESS GUARD B1 (8/8 consenso bloqueante):**
> `shared_ptr<atomic>` resuelve ordering. Staleness guard 30s (configurable) previene firewall congelado si publisher muere silenciosamente. ChatGPT: 'último valor conocido' ≠ 'valor confiable' — distinción crítica para sistemas distribuidos. 9/9 tests incluyendo T9 staleness.
>
> **Inconsistencia detectada (ChatGPT):** `autonomy_state_writer.h` usa sk inyectado; `bootstrap-status.json` usa `crypto_material.sk` directamente. Cadena de confianza consistente pero API diverge. Registrado para refactorización futura.
>
> **`fsync(dirfd)` pendiente (Kimi):** Para garantía POSIX completa en EXT4/XFS con barrier=1, `fsync(fd)` del fichero no basta — se necesita `fsync(dirfd)` del directorio padre. P2 post-merge.
>
> **EMECAS DAY 157:** TODO VERDE. `vagrant destroy → up → make bootstrap → make test-all`.
>
> 'La autonomía sin staleness detection no es autonomía — es un estado zombie que el atacante puede explotar.' — Consejo DAY 157"
> — Consejo de Sabios (8/8) · DAY 157 · feature/day157-autonomy-state-persistence

## 📝 Notas del Consejo de Sabios — DAY 156 (8/8)

> "DAY 156 — DEBT-AUTONOMY-CRYPTO-INTEGRATION-001 CERRADA. Plano de autonomía criptográfica E2E funcionando en producción. 50/50 tests verdes. EMECAS verde en VM limpia.
>
> **Q1 — Persistencia de estado (6/8 contra 2 disidentes):**
> `/var/lib/argus/crypto-autonomy-state.json` + fsync atómico + firma Ed25519.
> tmpfs descartado unánimemente para hospitalario — reboot durante AUTONOMOUS es el escenario crítico.
> Disidentes: Claude y Grok (tmpfs) — reconocido error. ChatGPT: restart desde AUTONOMOUS debe
> pasar por RECONCILING, verificar Vault real antes de volver a NORMAL. No trust on reboot.
> Formato acordado: `{state, entered_at, sequence, node_id, reason, signature}`.
> `sequence` anti-replay obligatorio.
>
> **Q2 — poll_callback como proxy de Vault (mayoría: implementar canal):**
> Arquitectura final acordada (Qwen — propuesta más elegante):
> `AutonomySubscriber::run()` → actualiza `atomic<FirewallAutonomyMode> last_known_mode_`
> `poll_callback` → retorna `last_known_mode_.load()`
> No se crea un segundo socket — se reutiliza el canal `autonomy.sock` existente.
> Para MVP FEDER: feature flag `use_dedicated_health_channel` (default false).
> Registrar como DEBT-CRYPTO-RECONCILIATION-001: RESOLVED-PARTIALLY.
>
> **Q3 — Suricata (8/8 unánime): Eve JSON via file watcher.**
> Inotify sobre `/var/log/suricata/eve.json` (rotation-aware). Parser incremental.
> Solo eventos `alert` con `community_id` para correlación inicial.
> AppArmor para Suricata OBLIGATORIO antes de despliegue (historial RCE).
> ZMQ directo solo si latencia es cuello de botella demostrado.
>
> **Q4 — ZMQ slow joiner (7/8): nota técnica, NO ADR.**
> `docs/technical-notes/ZMQ-PUB-SUB-SLOW-JOINER.md`. Wrapper `ReliablePubSocket` (Qwen).
> Mistral (1/8 disidente): propuso ADR-047 — rechazado. Un ADR documenta decisiones con
> alternativas; el slow joiner es un gotcha de librería con solución canónica.
>
> **Q5 — Keypair (8/8 unánime): 3 niveles dev/staging/prod.**
> Dev: regenerar en cada destroy/up (correcto). Staging: Ansible Vault. Prod CPD UEx:
> generado UNA VEZ en bootstrap físico, TPM/HSM si disponible, /etc/argus/keys/ 0600 si no.
> NUNCA regenerar automáticamente en restarts. Rotación manual con procedimiento documentado.
> DEBT-KEYPAIR-LIFECYCLE-PROD-001 registrada.
>
> **ADR-046 — PENDING-REVISION (Consejo 8/8):**
> Tres condiciones para cerrar: (1) §Label leakage policy — features=solo aRGus, labels=Suricata,
> NUNCA mezclar en el vector de entrada; (2) §Deployment matrix — RPi5=aRGus-only,
> edge server x86≥16GB=aRGus++; (3) §8 reformulado como hipótesis o con datos reales.
>
> **Observación arquitectónica (ChatGPT):**
> 'El sistema empieza a mostrar comportamiento autónomo determinista. Muchos sistemas
> resilientes colapsan al perder componentes críticos. aRGus está empezando a comportarse
> como un sistema tolerante a particiones, no como un IDS tradicional.'
>
> 'La autonomía no se delega; se coordina. El publisher que hace bind primero no es un
> detalle — es el pacto de localidad que garantiza que el primer latido del hospital
> siempre llega.' — Qwen · DAY 156"
> — Consejo de Sabios (8/8) · DAY 156 · v0.9.1-day156

## 📝 Notas del Consejo de Sabios — DAY 155 (8/8)

> "DAY 155 — Tres deudas cerradas. La autonomía pasa de concepto a flujo operacional real.
>
> **P0 CERRADO — DEBT-FIREWALL-DENY-SELECTIVE-001 (8/8 unánime DAY 154 → ejecutado DAY 155):**
> Cadena dedicada `argus-autonomy` reemplaza regla garrote `-I INPUT 1 -j DROP`.
> Orden garantizado estructuralmente: lo→ESTABLISHED→CIDRs→DROP→INPUT hook.
> `whitelist_cidrs` obligatorio desde `firewall.json["autonomy"]["whitelist_cidrs"]` — sin defaults.
> `AutonomyConfig` + `parse_autonomy()` con fail-fast explícito en `ConfigLoader`.
> 12/12 tests. 49/49 firewall tests verdes. EMECAS HARDENED PASSED con `-flto -O3 -Werror`.
> Kimi: 'Un vagrant up en un laptop no sufre. Un hospital sí.' — ejecutado.
>
> **P1 CERRADO — DEBT-AUTONOMY-ZMQ-EVENTS-001:**
> `AutonomyPublisher` (`common/`): ZMQ PUB, topic `argus.crypto.autonomy`, `make_callback()`
> integra con `CryptoAutonomyStateMachine::TransitionCallback`. 4/4 tests.
> `AutonomySubscriber` (`firewall-acl-agent/`): ZMQ SUB event-driven + polling reconciliador 90s safety net.
> RECONCILING mapea a NORMAL. 6/6 tests.
> Transport: `ipc:///run/argus/autonomy.sock` (procesos separados confirmado — firewall no linkea common/).
>
> **P2 CERRADO — BACKLOG-ZMQ-TUNING-001:**
> HWM + RECONNECT_IVL en todos los sockets. Prerequisito de BACKLOG-BENCHMARK-CAPACITY-001 satisfecho.
>
> **Consenso Q1 — Proceso propietario SM (6/8 + Founder):**
> `etcd-server` instancia `CryptoAutonomyStateMachine` + `AutonomyPublisher` para FEDER.
> Ya es trust anchor, ya tiene health-check loop, ya conoce el estado de Vault.
> Un solo publisher = coherencia garantizada, sin split-brain.
> Migración post-FEDER a `argus-crypto-daemon` documentada (DeepSeek + Grok en disidencia razonada).
> ChatGPT: 'El componente coordinador es quien primero conoce la pérdida de quorum.'
>
> **Consenso Q2 — Endpoint (8/8 unánime):**
> `ipc://` correcto y suficiente para edge nodes co-locados.
> Endpoint configurable desde `firewall.json["autonomy"]["zmq_endpoint"]` para flexibilidad futura.
> El firewall autonomy plane debe ser local, determinista, fail-contained.
>
> **Consenso Q3 — Reconciliador (8/8 unánime):**
> `reconcile_interval_sec` configurable desde JSON (default 90s).
> Re-aplica último estado conocido — NO consulta Vault/etcd.
> Desired state reconciliation, no distributed state recomputation (ChatGPT).
>
> **Consenso Q4 — Estructura enterprise (6/8):**
> `enterprise/` en raíz del proyecto, paralelo a `common/`.
> `CMakeLists.txt` raíz: `add_subdirectory(enterprise)` condicional con `ARGUS_VAULT_ENABLED`.
> Documentar en `docs/OPEN_CORE.md`. Migración física post-FEDER.
> Disidentes ChatGPT + Kimi: `plugins/enterprise/` (argumentan plugin system existente).
>
> **Consenso Q5 — Benchmarks sintéticos (6/8):**
> Ejecutar en VirtualBox con disclaimer explícito: 'VirtualBox Synthetic Baseline — lower bound only'.
> Valor: detección de regresiones, calibración HWM, validación metodológica para paper.
> NO publicar como throughput de producción. Claude + Kimi en disidencia (datos ya en paper DAY 145).
>
> **Nuevas deudas registradas:**
> `DEBT-AUTONOMY-CRYPTO-INTEGRATION-001` (P0 DAY 156): integración en `etcd-server/main.cpp`.
> `DEBT-ENTERPRISE-LAYOUT-001` (post-FEDER): mover vault_client a `enterprise/`.
> `DEBT-BENCHMARK-SYNTHETIC-VIRTUALBOX-001` (P2 pre-FEDER): harness de benchmark con disclaimer.
>
> ChatGPT — transición arquitectónica: 'El sistema empieza a comportarse como una plataforma
> resiliente distribuida. Reconciliación, ownership único, deterministic enforcement,
> local-first autonomy y explicit state propagation son ahora más importantes que nuevas features.'
>
> 'La autonomía no se delega; se coordina. El IPC no es un detalle de implementación;
> es un pacto de localidad. Y el benchmark no mide mentiras: mide metodología.' — Qwen · DAY 155"
> — Consejo de Sabios (8/8) · DAY 155 · v0.9.0-day155

## 📝 Notas del Consejo de Sabios — DAY 154 (8/8)

> "DAY 154 — ADR-045 VaultClient decomposition completa. DEBT-FIREWALL-AUTONOMY-MODE-001 cerrada.
>
> **Hitos técnicos:**
> `ICryptoDeriver` + `HkdfCryptoDeriver`: 6 tests (determinismo, aislamiento family/index, seed inválido → nullopt, fingerprint).
> `IEtcdRegistrar` + `StubEtcdRegistrar`: 4 tests. VaultClient por composición completa (4º ctor). 7 tests common/.
> `FirewallAutonomyReactor`: AUTONOMOUS/DEGRADED → default-deny, NORMAL → lift. Executor inyectable. 6 tests. 48/48 firewall tests.
> EMECAS: bootstrap ✅ | test-all ✅ | hardened-full ✅ | check-prod-all ✅.
>
> **Consenso P1 — ZMQ directo (7/8 + Founder):**
> No polling como mecanismo principal. `TransitionCallback` ya definido en `crypto_autonomy.h` — el cableado es mínimo. Latencia 30s inaceptable en entorno ransomware activo. Añadir polling reconciliador 60-120s solo como safety net. Topic: `argus.crypto.autonomy`. Transport: `inproc://` si mismo proceso, `ipc://` si procesos separados. ChatGPT: 'Polling → race windows → comportamiento no determinista → debugging infernal en fail-closed systems.'
>
> **Consenso P2 — Default-deny SELECTIVO (8/8 UNÁNIME):**
> La regla actual `-I INPUT 1 -j DROP` es INCORRECTA para hospitales. Eleva a P0 DAY 155.
> Kimi: 'Un `vagrant up` en un laptop no sufre. Un hospital sí.' DROP en posición 1 rompe loopback → IPC interno del propio NDR queda ciego. Orden correcto: lo → ESTABLISHED → RFC1918 → DROP. Subnets whitelist configurables vía JSON.
>
> **Consenso P3 — HWM primero (8/8):**
> Sin HWM explícito, benchmarks no son reproducibles. Throughput alto con 50% drops silenciosos es una mentira. Medir tres estados: steady, failure, recovery.
>
> **Consenso P4 — ISP después (8/8):**
> `DEBT-CAPTURE-BACKEND-ISP-001` espera a post-benchmark. Reactor con señal real es P0 funcional; ISP es P2 de calidad.
>
> **ChatGPT — transición arquitectónica:**
> 'El sistema ya no es solo un NDR. Empieza a comportarse como una plataforma resiliente distribuida. Propagación de estado, reconciliación, persistencia, backpressure y recovery semantics son ahora más importantes que añadir features nuevas.'
>
> **Nueva deuda registrada:**
> `DEBT-FIREWALL-DENY-SELECTIVE-001` (P0, DAY 155): regla actual puede paralizar hospital en autonomía.
>
> 'No estamos comparando herramientas — estamos construyendo el sistema que protege a los que no tienen escudo.' — Founder · DAY 154"
> — Consejo de Sabios (8/8) · DAY 154 · v0.8.0-adr045

## 📝 Notas del Consejo de Sabios — DAY 151 (8/8)

> "DAY 151 — ICryptoProvider completa. etcd-server STEP 0 funcionando. ADR-045 aprobado.
>
> **Consenso Q1 — Prioridad DAY 152 (8/8):** Opción A — máquina de estados primero.
> `CryptoAutonomyStateMachine` es el núcleo de la propuesta de valor para infraestructura crítica.
> Sin ella, `ICryptoProvider` es una abstracción elegante sin comportamiento de resiliencia.
> `DEBT-EMECAS-DUAL-COMPILATION-001` es deuda de calidad, no de funcionalidad — DAY 153.
>
> **Consenso Q2 — Clase separada (8/8):** Sí, `CryptoAutonomyStateMachine` extraída.
> `VaultClient` ya tiene seis responsabilidades. La séptima la convierte en inmantenible.
> Founder amplía: VaultClient por composición completa — ADR-045 aprobado.
> `IVaultTransport`, `ICacheManager`, `IEtcdRegistrar`, `ICryptoDeriver`, `IJitterStrategy`.
> Independencia de proveedor: hoy Vault, mañana cualquier backend, pasado el nuestro propio.
>
> **Consenso Q3 — Exponer en ICryptoProvider (6/8 sí, 2/8 con matiz):**
> `get_operational_mode()` expuesto con default `NORMAL`. Community y enterprise tienen
> el mismo contrato. `SeedFileProvider` siempre retorna `NORMAL`. Nombre recomendado por Kimi:
> `OperationalMode` (`NORMAL`, `AUTONOMOUS`, `RECONCILING`, `DEGRADED`).
>
> **Principio rector adoptado (Founder, DAY 151):**
> Calidad sobre fechas. No hay deadline duro para FEDER. Los datasets se generan cuando
> el pipeline esté listo. La calidad no se negocia. Plan MITRE/CTF en backlog, después de
> infraestructura consolidada y primer plugin enterprise.
>
> **Nuevas deudas Consejo:**
> `DEBT-BOOTSTRAP-STATUS-SIGNATURE-001` (Claude+Grok, P1): bootstrap status sin firma Ed25519.
> `DEBT-AUTONOMY-STATE-PERSISTENCE-001` (Grok): estado autonomía firmado al entrar en AUTONOMOUS.
> `DEBT-AUTONOMY-CLOCK-INJECTION-001` (Kimi): Clock inyectable para tests sin esperar 30 días.
> `DEBT-AUTONOMY-ZMQ-EVENTS-001` (Grok): transiciones emiten evento ZeroMQ.
>
> **Fingerprint verificado en log real:** `0079087736d9d62a...` — estable entre arranques.
> Mismo `seed.bin` → mismo keypair → mismo fingerprint. Derivación determinista confirmada.
>
> **Plan DAY 152:** `CryptoAutonomyStateMachine` + `ICryptoProvider::get_operational_mode()`.
> **Plan DAY 153:** ADR-045 — `IVaultTransport` + `ICacheManager` primero.
> **Plan DAY 154:** `IEtcdRegistrar` + `ICryptoDeriver` + dual compilation CI.
>
> 'La soberanía tecnológica no es un objetivo teórico — es una decisión de diseño que se toma
> hoy, en cada interfaz que defines. Si `VaultClient` no es reemplazable, no somos soberanos.'
> — Founder · DAY 151"
> — Consejo de Sabios (8/8) · DAY 151

## 📝 Notas del Consejo de Sabios — DAY 150 (8/8)

> "DAY 150 — ADR-044 completado. 4 PRs mergeados. EMECAS verde. Decisiones arquitectónicas mayores adoptadas.
>
> **Consenso Q1 (8/8):** Un solo código fuente, interfaz abstracta `ICryptoProvider` con `SeedFileProvider` (community) y `VaultProvider` (enterprise). El flag CMake `ARGUS_VAULT_ENABLED` solo controla qué `.cpp` se linka — ningún componente ve `#ifdef` en lógica de negocio. `DEBT-EMECAS-DUAL-COMPILATION-001` registrada (DeepSeek): CI compila ambas variantes.
>
> **Consenso Q2 — Migración por canal (8/8 + Gemini):** ZeroMQ es bilateral. Migración simultánea por canal: etcd-server → sniffer+ml-detector → firewall-acl-agent → rag-ingester+rag-security. Orden dentro del canal: ChatGPT propone ml-detector antes que sniffer (latencia arranque); Gemini propone simultáneo. Decisión: simultáneo dentro del canal. Mezcla de providers en el mismo canal = claves incompatibles.
>
> **Consenso Q3 (8/8 — Kimi/Qwen):** etcd-server escribe estado en fichero local `/run/argus/etcd-bootstrap-status.json` (0600, AppArmor + Falco vigilando). Una vez etcd arranca, se registra en sí mismo vía loopback y borra el fichero. Un solo mecanismo de registro para todos los componentes.
>
> **Consenso Q4 — Opción D adoptada (8/8):** TTL = ventana de renovación preferente, nunca fecha de muerte. Máquina de estados NORMAL → EXTENDED_AUTONOMY → RECONCILIATION → REVOKED. Firewall default-deny en autonomía. Circuit breaker 30 días configurable. Logs firmados locales. Cache cifrada en prod (LUKS obligatorio). El hospital se protege hasta el último gramo de electricidad.
>
> **Consenso Q5 (8/8 — ChatGPT + DeepSeek):** No hay crippleware. Plugin system como mecanismo de licencias. Un solo binario por arquitectura. Community = técnicamente útil y respetable. Enterprise = governance, escala, compliance. `ARGUS_VAULT_ENABLED` suficiente para FEDER; roadmap post-FEDER con feature flags granulares en Vault.
>
> **Nuevas deudas registradas:**
> DEBT-CRYPTO-AUTONOMY-001 (P1), DEBT-FIREWALL-AUTONOMY-MODE-001 (P1),
> DEBT-CRYPTO-REVOCATION-LOCAL-001 (P1 post-FEDER), DEBT-CRYPTO-RECONCILIATION-001 (P1),
> DEBT-CRYPTO-CACHE-PERSISTENT-PROD-001 (P1), DEBT-EMECAS-DUAL-COMPILATION-001 (P1),
> DEBT-LICENSE-VAULT-001 (P2 post-FEDER), DEBT-PLUGIN-ENTERPRISE-001 (P2 post-FEDER).
>
> **Mañana DAY 151:**
> EMECAS. Integración etcd-server con VaultClient + ICryptoProvider (#ifdef ARGUS_VAULT_ENABLED).
> Implementar DEBT-CRYPTO-AUTONOMY-001 máquina de estados en vault_client.cpp.
>
> 'La elegancia no está en la pureza teórica, sino en la resiliencia operacional.
> En un hospital bajo ataque, un NDR que sigue detectando con claves stale pero válidas
> es infinitamente más valioso que un NDR criptográficamente puro pero apagado.' — Qwen · DAY 150"
> — Consejo de Sabios (8/8) · DAY 150

## 📝 Notas del Consejo de Sabios — DAY 149 (8/8)

> "DAY 149 — Arquitectura CI/CD criptográfica definida. ADR-044 aprobado unánimemente.
>
> **Consenso Q1-Q7 (síntesis):**
> Vault RNG suficiente para FEDER (NIST SP 800-90A). Cache tmpfs no viola TODO O NADA (TTL 72h prod).
> etcd-server excepción bootstrap (trust anchor operacional). Backend file para dev/FEDER, raft post-FEDER.
> Rotación manual orquestada para FEDER (no automática). Stage separado 'Provision Crypto' en Jenkinsfile.
> Paths por familia `argus/{env}/families/family_X/seed` (ADR-021 respetado).
>
> **Correcciones técnicas críticas (Kimi):**
> Derivación keypairs: `crypto_kdf_derive_from_key()` → component_seed → `crypto_sign_seed_keypair()`.
> Context string único por familia. Fingerprint = sha256(pk), no de seed ni sk.
>
> **Decisión D10 — FailureAction=poweroff ELIMINADO (ChatGPT, adoptado):**
> Host sigue vivo para diagnóstico forense. Pipeline offline + alerta CRITICAL.
> Edge nodes autónomos: siguen operando con keypair en memoria. TTL cache 72h prod.
> Cuando servidor central cae: logs registran el impasse, rotación se pospone, servicio continúa.
>
> **DEBT-ALERTING-EDGE-SOS-001 (Founder):**
> Webhook configurable por despliegue (Discord/Telegram/email) desde el edge directamente.
> Sin internet = problema físico. Con internet = SOS llega aunque el servidor central esté quemado.
>
> **Logros técnicos DAY 149:**
> DEBT-PARQUET-SCHEMA-001 cerrada (207K filas, 11-12x, roundtrip PASSED).
> Vault dev mode + K_pseudo prototipo (determinismo, aislamiento, post-destroy irrecuperable).
> Ansible + Jinja2 pipeline funcional (deploy_configs: 9 OK, 0 failed).
> Jenkins stage Deploy Configs integrado. Abstract v24.
> 5 PRs mergeados. Main limpio.
>
> **Mañana DAY 150:**
> EMECAS protocolo (vagrant destroy -f && vagrant up && make bootstrap && make test-all).
> Implementar scripts/jenkins/provision_crypto.sh (Vault backend file, seeds por familia, assert dev≠prod).
> Crear common/vault_client.h/.cpp (GET seed, tmpfs cache, etcd register, jitter, timeout 5s).
>
> 'El mayor riesgo ya no es criptográfico. Ahora es complejidad operacional emergente.
> Y eso, sinceramente, es una muy buena señal arquitectónica.' — ChatGPT · DAY 149"
> — Consejo de Sabios (8/8) · DAY 149

## 🆕 Entradas DAY 170 — community_id + backlog research/resilience

### DEBT-ZEEK-COMMUNITY-ID-PROVISION-001 — Persistir community_id en provision zeek
**Estado:** CERRADO — DAY 170 · **P1** (commits 6930abb2 + 6c parche raiz; verificado: local.zeek site/ trae @load community-id-logging + redef seed=0 tras `vagrant provision zeek`, idempotente)
`@load policy/protocols/conn/community-id-logging` + `redef CommunityID::seed=0` deben inyectarse en la provision del Vagrantfile de `experiments/zeek-comparative/`. Hoy es edicion manual volatil: se pierde en `vagrant destroy/up` y el join cross-tool falla en silencio. Verificado DAY 170: Zeek 8.2.0 emite `1:IN7uqVpMWxpmuhQTowSQB2XEe0E=` identico al oraculo pycommunityid con seed 0, sobre flujo Neris `147.32.84.165:1027 -> 74.125.232.195:80`.
**Test de cierre:** `vagrant destroy && up` en VM zeek -> conn.log trae columna community_id poblada sin intervencion manual.

### BACKLOG-RESILIENCE-ZMQ-LIMITS-001 — Endurecimiento ZMQ en 3 niveles
**Estado:** Diferido · **Tipo:** BACKLOG (no DEBT) · **Bloqueado por:** ADR-048 (etcd HA)
Heartbeat + fallback-to-etcd instrumentado (Nivel 1) -> ADR formal (Nivel 2) -> eval JetStream condicional al contador (Nivel 3). El propio Nivel 1 es el experimento que decide si el Nivel 3 existe. Detalle: `docs/BACKLOG-RESILIENCE-ZMQ-LIMITS-001.md`.

### BACKLOG-RESEARCH-KALMAN-001 — Kalman como sensor-fusion pre-XGBoost
**Estado:** RESEARCH/FUTURE · **Prereq:** aRGus+Suricata+Zeek+Wazuh+Neo4j integrados
Filtro de Kalman para fusion multi-fuente (7 casos de uso: anomaly scoring, correlacion temporal, slow scans, sensor fusion del ensemble...). Pregunta abierta critica: derivar Q/R/P0 del dataset sintetico DeepSeek antes de usarlo en el ensemble. Detalle: `docs/experiments/BACKLOG-RESEARCH-KALMAN-001.md`.

---

## 📝 Notas del Consejo de Sabios — DAY 181 (8/8) · ADR-057 (1ª vuelta)

> "DAY 181 — Primera vuelta del Consejo sobre ADR-057 (capa de consulta del grafo, bitemporalidad,
> NL→plantilla). Veredicto agregado: **dirección aprobada por los 8, Fase 0 (`ingested_at`) con luz
> verde unánime, todo lo demás condicionado a medir antes de implementar.** Nadie rechaza el ADR ni
> pide cambiar de rumbo. El Consejo no vota: entrega un paquete de mediciones baratas que disuelven
> casi todas las divergencias. Arbitraje de Alonso en los 5 puntos de juicio.
>
> **El único choque factual — concurrencia de Kuzu — se resuelve midiendo, no votando.**
> Kimi: Kuzu NO permite ni un lector READ_ONLY externo mientras el engine tiene el handle de
> escritura (issues primarios #3295 y #3872, error de lock exacto) → in-process es *físicamente
> obligatorio*, no elegido; propone eliminar el smoke. Qwen: lo contrario (MVCC permite RO
> concurrente, cita `transaction_manager.cpp`). Grok y Mistral matizan: RO+RO sí, RW+RO mezclados no.
> El caso de aRGus es engine con handle RW permanente, que es exactamente el escenario de los issues
> de Kimi. **Resolución [ÁRBITRO]: el smoke se ADELANTA a Fase 0, NO se elimina** — es lo único que
> zanja el desacuerdo Kimi↔Qwen con evidencia. Mide dos cosas distintas que el Consejo mezcló:
> (1) ¿multiproceso RW+RO? (resuelve el choque); (2) ¿contención de lectura in-process bajo carga de
> escritura? (p95 < +20%, escritura no bloqueada >100ms — Qwen) — válida aunque la 1 diga "no", y es
> la de verdad peligrosa (una consulta puede provocar drop de paquetes en el sniffer).
>
> **Corrección al ponente (Claude): el desacople de CLOCK-INJECTION estaba sobrevendido.**
> Cinco modelos convergen: `ingested_at` desacopla el EJE DE TRANSACCIÓN del reloj envenenado del
> sniffer (cierto y valioso), pero NO inmuniza el eje de evento (Gemini: si `flow_start_window` cae
> en el futuro por `bpf_ktime_get_ns()`, `T_v > T_t` = anomalía bitemporal), es first_seen y no
> transaction-time completo (ChatGPT, Kimi: no captura updates; es punto, no intervalo Snodgrass/
> Jensen), y se rompe en replay (Qwen: reflejaría el tiempo del replay). **Enmiendas incorporadas:**
> flag `temporal_anomaly=TRUE` cuando `flow_start_window > ingested_at + margen` (Gemini); jerarquía
> de fuentes — el WAL prevalece en replay, el campo Kuzu es vista del estado actual (Qwen); ns UTC +
> monotonía garantizada ante step NTP (Qwen, Mistral); índice sobre `ingested_at` (Mistral, Qwen).
>
> **Kuzu archivado (Kimi, DeepSeek — CRÍTICO, pero no es rechazo a Kuzu).** Solo 2/8 lo elevan a
> bloqueante; Grok lo defiende activamente; nadie propone abandonarlo. Lo que piden es plan de
> contingencia explícito — que YA EXISTE: `DEBT-KUZU-UPSTREAM-ARCHIVED-001` (P2, DAY 180) + abstracción
> `IGraphSink` + plan B fork `Vela-Engineering/kuzu`. Acción: referenciarlo en el §1 del ADR. El
> catálogo de plantillas queda como frontera de portabilidad — no acumular Cypher nativo fuera de él.
>
> **Catálogo tras arbitraje:** T1 (vecindario, con LIMIT fan-out + timeout obligatorio — un supernode
> explota O(d^n)) · T2 (contexto de alerta) · T3 (densidad de amenaza, acotada por tiempo) ·
> **T4 [ÁRBITRO: acotada y honesta]** (retro-hunt de IOC = apariciones + dos timestamps; NO
> point-in-time) · **T5 ELIMINADA** (7/8, filtro tabular → ORO) · **T6 [ÁRBITRO: sobrevive como
> bridge-ORO]** (la capa enruta a ORO; riesgo de scope creep asumido, condición de muerte si
> benchmark >2× lento vs DuckDB; "aprenderemos") · **T7 [ÁRBITRO: adoptada]** (camino de propagación/
> attack path, shortest path entre Alerts vía CORRELATES_FLOW — ChatGPT, genuinamente graph-native) ·
> T-hist (reconstrucción "a fecha de", futura, depende de DEBT-LABEL-WAL-001).
>
> **NL→plantilla [ÁRBITRO: rechazo duro].** Alonso: "no nos podemos permitir la ambigüedad". Si la
> confianza no supera umbral, rechaza y pide reformular — NO devuelve candidatos (el Consejo estaba
> dividido 5/3 hacia interactivo; el árbitro elige seguridad). El NL se DESACOPLA a ADR propio con
> benchmark obligatorio (convergencia 5/8): TinyLlama es generativo, no clasificador entrenado;
> params estrictos por gramática/regex, LLM solo clasifica la plantilla; umbral a MEDIR con corpus
> etiquetado. Riesgo de jailbreak (Kimi): forzar clasificación a plantilla de menor escrutinio →
> adversarial examples en el benchmark. Firma del catálogo: solo en arranque, no por query (Qwen);
> diferida a Fase 4 con revocación/rotación/TTL (Kimi).
>
> **Plan reordenado:** Fase 0 = `ingested_at` + smoke ADELANTADO (concurrencia + contención +
> monotonía NTP). Fase 1 = catálogo podado in-process con aislamiento de recursos. Fase 2 = benchmark
> T6 vs DuckDB. Fase 3 = NL (ADR propio). Fase 4 = firma + T-hist sobre WAL + smoke de recuperación
> ante corrupción del WAL (ChatGPT).
>
> **Nuevas deudas:** DEBT-NL-BENCHMARK-001 (P2), DEBT-KUZU-CONCURRENCY-SMOKE-001 (P1),
> restore_from_wal_smoke_test (bajo DEBT-LABEL-WAL-001).
>
> **Posiciones registradas:** in-process 8/8 · `ingested_at` Fase 0 8/8 · podar T5 7/8 ·
> NL rechazo-vs-interactivo 3/5 (árbitro: rechazo) · smoke eliminar(Kimi 1) vs adelantar(resto) →
> adelantar. Pendiente para 2ª vuelta o cierre: ejecutar el smoke y adjuntar resultados medidos.
>
> 'No introducir un modelo donde basta una tabla.' — ChatGPT · 'Un escudo que corta sin medir no
> protege: amputa.' — Qwen (reusada) · DAY 181"
> — Consejo de Sabios (8/8) · DAY 181 · ADR-057 1ª vuelta · feature/day170-community-id-protobuf

## 📝 Notas del Consejo de Sabios — DAY 170 (8/8)

> "DAY 170 — Cierre community_id cross-sensor + saneamiento BACKLOG + ritual del Consejo. Veredicto 8/8: aprobado con nota alta. El community_id pasa de campo del protobuf a invariante de identidad operacional verificable.
>
> **community_id sellado en los tres sensores de red:** aRGus (nativo, 8/8 tests contra oráculo pycommunityid v1.5.0 byte a byte, campo protobuf field 18), Zeek 8.2.0 (provisión local.zeek site/ con @load community-id-logging + redef CommunityID::seed=0) y Suricata 7.0.10 (community-id:yes + community-id-seed:0 en suricata.yaml). Diana E2E: 1:IN7uqVpMWxpmuhQTowSQB2XEe0E= sobre flujo Neris 147.32.84.165:1027 -> 74.125.232.195:80. Seed 0 explícito garantizado por provisión en los tres. DEBT-ARGUSPP-COMMUNITY-ID-ARGUS-001 y DEBT-ARGUSPP-COMMUNITY-ID-001 CERRADAS.
>
> **De-duplicación BACKLOG (DEBT-DOCS-BACKLOG-DEDUP-001 CERRADA):** corrupción arrastrada desde DAY 158 (append manual cat>>, no el script). 5336->2839 líneas. Lección elevada a regla: integridad documental se verifica con `grep secciones | sort | uniq -d` sobre el fichero completo, no con `grep -c` de cabecera. Idempotencia de provisión por LÍNEA, no por bloque.
>
> **Consenso 8/8 en las tres preguntas de arquitectura (sin segunda pasada):**
>
> **P1 — Wazuh <-> red:** (A)+(C). Descartar (B) como base. Grafo de doble arista: flujo<->flujo por community_id (determinista), host<->flujo por nodo Host identificado por host_id/agent_id CANÓNICO (nunca IP cruda) + ventana temporal. Ventana host<->red más laxa y causal-bidireccional que red<->red. NAT = agujero peligroso: menú de mecanismos (Translation node / agent_id / proceso+puerto_local / fallback temporal), SIEMPRE anotando en grafo y log el método usado y su confianza. (B) solo enriquecimiento oportunista.
>
> **P2 — Invariante seed:** gate de arranque P0 (análogo a NTP) + health-check de huérfanos continuo. Refinamiento Alonso+Qwen+Gemini: el gate se basa en el DATA-PLANE (el community_id que cada componente EMITE en runtime sobre un flujo de referencia), NO en lectura de config JSON/yaml — el fichero puede mentir; engañar al pipeline exigiría modificar binarios/plugins. Este enfoque unifica el gate sobre los tres sensores y disuelve la bifurcación que propuso Gemini (gate-estricto-aRGus + canario-pasivo-externos), resolviendo su preocupación de fragilidad ante cambios de versión por otra vía.
>
> **P3 — Identidad de flujo multi-nodo:** clave compuesta CON componente temporal. Refinamiento (objeción DeepSeek + formalización Gemini/Qwen): la 5-tupla se recicla en el tiempo, luego (node_id, community_id) tampoco es único. Identidad del nodo-flujo en Neo4j = flow_uid = hash(node_id || community_id || flow_start_window). community_id permanece como propiedad indexada (clave de correlación intra-nodo + verificable contra oráculo), nunca como identidad de nodo.
>
> **DAY 171 aprobado sin bloqueos:** cross-check E2E tres ventanas (cliente .50 replaya Neris; aRGus+Suricata+Zeek capturan en paralelo de eth1; los 3 deben emitir el mismo community_id sobre el mismo paquete). Añadidos del Consejo: registrar timestamp relativo de emisión + nº de paquete/flow por sensor; caso de IPs invertidas (respuesta); NAT simulado si es posible.
>
> 'El verdadero activo no es el hash — es que todos los sensores producen exactamente el mismo hash.' — ChatGPT · DAY 170"
> — Consejo de Sabios (8/8) · DAY 170

### Entradas DAY 170 derivadas del Consejo — ADRs + DEBTs

> **Nota de numeración (lección de hoy):** ADR-050 ya está reservado en este BACKLOG para la sesión MITRE + corrección cripto telemetría (DAY 169, pendiente redacción). Por tanto las dos ADRs nuevas toman 051 y 052. Verificado contra el BACKLOG antes de asignar.

#### ADR-051 — Seed Parity Gate & Correlation Health (PENDIENTE redacción)
**Estado:** ⏳ BORRADOR PENDIENTE — DAY 170 (Consejo 8/8) · recoge P2
Gate de arranque P0 basado en data-plane: el correlation-engine mide el community_id que cada sensor EMITE en runtime sobre un flujo de referencia y verifica paridad. Divergencia -> `SEED_MISMATCH`, abort. Health-check continuo: métrica `community_id.orphan_rate` (flujos sin corroboración cross-sensor cuando deberían tenerla); caída de matches a ~0 u orfandad sistemática >umbral en N ventanas -> alerta CRITICAL. NO lee config JSON/yaml — el fichero puede mentir. Flujo: borrador -> Consejo -> aprobación -> implementación.

#### ADR-052 — Multi-node Flow Identity & Host<->Net Correlation (RATIFICADA v3.2 — DAY 173)
**Estado:** ✅ RATIFICADA v3.2 (Consejo 8/8) — DAY 173. Ver sección "RATIFICADO DAY 173" arriba. · recoge P3 + P1
Identidad del nodo-flujo en Neo4j = `flow_uid = hash(node_id || community_id || flow_start_window)`. community_id como propiedad indexada (clave de correlación intra-nodo). Doble arista: flujo<->flujo (community_id, determinista) + host<->flujo (host_id/agent_id canónico + ventana temporal laxa causal-bidireccional). NAT: menú de mecanismos con anotación de método y confianza en grafo+log. Esquema Neo4j compartido -> P1 y P3 en un mismo ADR (separable a ADR-053 si el Consejo lo pide).

#### DEBT-NEO4J-FLOW-KEY-001 — ✅ CERRADA DAY 200 (superseded by ADR-052 v3.2, implementada en schema.cypher) — Clave de flujo temporal compuesta en Neo4j
**Severidad:** 🔴 P0 esquema — bloquea diseño del correlation-engine
**Estado:** ABIERTO — DAY 170 (Consejo 8/8) · recoge ADR-052
`flow_uid = hash(node_id || community_id || flow_start_window)` como identidad del nodo-flujo. `node_id` propiedad obligatoria en :NetworkFlow, :Alert, :TelemetryEvent. Constraint compuesto nativo Neo4j 5.x. Decidirlo con el grafo vacío es gratis; retrofitear con datos en producción es doloroso (unánime). Correlación intra-nodo por community_id; identidad/dedup inter-nodo por flow_uid.
**Test de cierre:** dos flujos misma 5-tupla en nodos distintos -> flow_uid distinto. Misma 5-tupla reciclada en el tiempo en el mismo nodo -> flow_uid distinto.
**Estimación:** 1 sesión (diseño esquema + constraint) antes de poblar el grafo.

#### DEBT-CORRELATION-SEED-GATE-001 — Gate paridad seed data-plane + health-check huérfanos
**Severidad:** 🟡 P1
**Estado:** ABIERTO — DAY 170 (Consejo 8/8) · DISEÑO CERRADO por ADR-051 v2.2 (DAY 173) · recoge ADR-051
Implementación del gate P0 data-plane + health-check `community_id.orphan_rate`. Prerequisito: correlation-engine con al menos dos sensores emitiendo sobre el mismo flujo.
**Test de cierre:** sensor con seed!=0 -> SEED_MISMATCH, abort. Orfandad sistemática inyectada -> alerta CRITICAL.
**Estimación:** 1-2 sesiones.

#### BACKLOG-RESEARCH-NAT-HOSTNET-001 — Puente host<->red bajo NAT
**Estado:** RESEARCH/FUTURE — DAY 170 (Consejo 8/8) · recoge P1
Mecanismos de correlación host<->red cuando IP interna (Wazuh) != IP observada (sensor red): Translation node con logs NAT / identidad agent_id-hostname / puente (proceso, puerto_local, timestamp) / fallback temporal degradado. SIEMPRE anotar en grafo y log el método usado y su confianza. Cubrir explícitamente los casos correctos, incorrectos e incompletos de medida. Nunca fallo silencioso por IP no coincidente. Prereq: Wazuh integrado (DEBT-ARGUSPP-WAZUH-001).

## DEBT-CORRELATION-TIMEOUT-CALIB-001 (P1)

**Qué:** medir el `source_wait_timeout` real por sensor = wall-clock de *aparición*
del cid diana relativo a T0 (lanzamiento de tcpreplay). NO el timestamp interno de
inicio de flujo (eso es A, ya hecho como sanity check).

**Por qué:** ADR-046 v4 usa 5s/10s/20s (argus/suricata/zeek) SUPUESTOS. El timeout
real es retardo-de-emisión: Suricata `flow.timeout`, Zeek cierre TCP. aRGus casi-real.
Calibrar con dato medido en vez de número inventado.

**Cómo:** refactor verificador one-shot → poll. T0 = `time.monotonic()` al inyectar;
sondear `read_*` en bucle corto hasta que el cid diana aparezca por sensor; estampar
primer éxito; Δ = t_aparición − T0.

**Rigor (no negociable):** medir sobre 2-3 FORMAS de flujo (sesión corta / larga /
múltiples flujos concurrentes), NO una sola muestra replayada. El timeout depende de
la forma del flujo. Resultado = suelo medido + margen explícito, NO distribución,
hasta tener tráfico real. Documentar como tal en ADR-046 v4.

**Alimenta:** `source_wait_timeout` argus/suricata/zeek en ADR-046 v4 (reemplaza supuestos).
**Prereq:** NTP P0 (cerrado DAY 167 — garantiza comparabilidad cross-VM). Setup multi-VM VERDE.
**Relación:** complementa DEBT-CORRELATION-SEED-GATE-001 (ambos data-plane).
Origen: nota DELTA DE TIEMPOS del Consejo DAY 170.

**Hallazgo DAY 172:** el TSV de cross-check de aRGus estampa timestamp SINTÉTICO
(contador 1.7e18+N, no system_clock real) — community_id_log.cpp corre bajo reloj
inyectado en el build de cross-check. Por eso A (minar artefacto) no aplica a aRGus.
B debe medir aRGus por wall-clock de aparición en el host (time.monotonic), no por
el ts interno. Verificar también si el path de PRODUCCIÓN usa reloj real o heredó el inyectado.
**Hallazgo DAY 172 (corrida real):** A revela que Suricata (eve.json .timestamp en
eventos flow = FIN de flujo / flow.timeout) y Zeek (conn.log ts = INICIO de conexión)
NO anclan el timestamp al mismo punto del ciclo de vida. Spreads observados 9.7ms
(flujos cortos) a 116s (flujos largos, dominados por flow.timeout de Suricata). El
'delta de inicio de flujo' que A pretendía medir NO es medible restando estos dos
campos: miden eventos distintos. CONSECUENCIA para B: source_wait_timeout debe medirse
por WALL-CLOCK de aparición (time.monotonic en host), nunca por timestamps internos —
quedan confirmados como no comparables entre sensores. CONSECUENCIA para ADR-046 v4:
los 5/10/20s supuestos son casi seguro muy bajos para Suricata en flujos largos.

## DEBT-MAKEFILE-CID-CROSSCHECK-001
target dedicado que arranque el sniffer con la env var, para que el cross-check sea reproducible con un make y no dependa de tu memoria

---

## ADR-046 v3 — aRGus++ Multi-Source Pipeline (DAY 158)

> Aprobado Consejo 8/8. Supersede ADR-046 v1 y v2.
> Principio rector: **la crisis es la ventana de correlación**.
> Disparadores múltiples (aRGus/Suricata/Zeek/Wazuh).
> community_id como primary key de correlación cross-tool.
> Secuencia: v1.0 (aRGus only) → v1.1 (+ Suricata) → v1.2 (+ Zeek) → v2.0 (+ Wazuh + Neo4j).

| ID | Descripción | Prioridad | Estado |
|---|---|---|---|
| DEBT-ARGUSPP-NTP-001 | NTP+chrony en todos los nodos. Health-check rechaza arranque si offset >1s. Gate P0 del correlation-engine. | P0 | OPEN |
| DEBT-ARGUSPP-COMMUNITY-ID-001 | Habilitar community_id en Suricata y Zeek desde configuración inicial. Primary key del join cross-tool. | P0 en v1.1 | CERRADO DAY170 — seed=0 explícito en aRGus(nativo)+Zeek(local.zeek)+Suricata(suricata.yaml) |
| DEBT-ARGUSPP-SURICATA-001 | Integrar Suricata en Vagrantfile + EMECAS. eve.json → rag-security → servidor. | P1 | OPEN |
| DEBT-ARGUSPP-ZEEK-001 | Integrar Zeek en Vagrantfile + EMECAS. conn/dns/ssl/files.log → servidor. | P1 | OPEN |
| DEBT-ARGUSPP-CORRELATION-001 | Implementación C++20 correlation-engine v1.0. Disparador aRGus + buffer + flush Parquet. Esquema Arrow con columnas opcionales para 4 fuentes desde v1.0. | P1 | OPEN |
| DEBT-ARGUSPP-TIMEOUT-CONFIG-001 | Mapa source_wait_timeout configurable por JSON (argus:5s, suricata:10s, zeek:20s, wazuh:90s). crisis_idle_timeout:120s separado. late_arrival:true para Wazuh tardío. | P1 en v1.0 | OPEN |
| DEBT-ARGUSPP-NEO4J-TTL-001 | TTL + compactación + cold storage Neo4j. Prerequisito de producción real. Grafo puede crecer explosivamente sin esto. | P1 pre-producción | OPEN |
| DEBT-ARGUSPP-RESOURCE-001 | Medir CPU/RAM/disco de las 4 fuentes en RPi5 y N100 bajo carga MITRE. Prerequisito para definir tiers de despliegue. | P1 con hardware | OPEN |
| DEBT-ARGUSPP-MITRE-001 | mitre-generator + Atomic Red Team. Ver ADR-047 (pendiente redacción). | P1 post-hardware | OPEN |
| DEBT-ARGUSPP-BENCHMARK-001 | Re-ejecutar BACKLOG-BENCHMARK-CAPACITY-001 con las 4 fuentes activas. | P1 post-hardware | OPEN |
| DEBT-ARGUSPP-WAZUH-001 | Wazuh agent en edge + manager en servidor central. P2 post-medición de recursos en hardware físico. | P2 | OPEN |
| DEBT-PAPER-SYNTHETIC-001 | Sección paper v24: curva F1 vs ratio académico/sintético. Refs: Arp et al.[2022], Wagner et al.[2022], Sommer&Paxson[2010]. | P2 | OPEN |
|DEBT-CORRELATION-TIMEOUT-CALIB-001 (P1)| OPEN |
**ADR-047 pendiente:** mitre-generator — orquestador de experimentos MITRE ATT&CK para ground truth reproducible. Consenso 8/8 Consejo DAY 158.

**Nota arquitectónica (DAY 158):** Cada herramienta genera su propio Parquet con su propio esquema.
El esquema final en Neo4j es aditivo. No se puede predefinir el esquema de Suricata/Zeek/Wazuh
hasta que se integren. community_id es el pegamento entre esquemas distintos.
Los timeouts del correlation-engine controlan cuánto espera el servidor a que converjan las señales
una vez abierta la CrisisWindow — no controlan el período de recolección del edge (que es continuo).
Una CrisisWindow es un registro de evento, no un dataset de entrenamiento. Los datasets de
entrenamiento se acumulan de cientos/miles de CrisisWindows a lo largo de días/semanas (ADR-040).


### DEBT-HARDWARE-STORAGE-001 — NVMe obligatorio en nodos de producción
**Severidad:** 🔴 P0 pre-producción
**Estado:** ABIERTO — DAY 160
**Componente:** hardware spec + deployment.yaml + ADR-048

SD cards en RPi5 bajo carga NDR continua (logs, Parquet, crypto cache, eventos)
fallan en semanas/meses por agotamiento de ciclos de escritura NAND.

**Solución:** RPi5 + NVMe HAT + SSD M.2 128GB (~110€/nodo vs ~90€ con SD).
- argus-collector: 256GB recomendado (acumula Parquet multi-engine)
- Resto de nodos: 128GB suficiente
- SD card: solo para recovery/imaging inicial, nunca en producción

**Campo en deployment.yaml:** `storage_type: nvme`
**Campo en hardware_profile.yml:** prerequisito de deploy en producción
**Impacto en BACKLOG-DEPLOY-CALCULATOR-001:** parámetros de escritura
  (HWM, buffer sizes, flush intervals) dependen del tipo de almacenamiento.

**Test de cierre:** nodo con NVMe desplegado + pipeline corriendo 72h
  sin degradación de escritura medible.

### DEBT-CORRELATION-ROUNDTRIP-ORPHANED-001 — test_correlation_roundtrip sin add_test
**Severidad:** 🟡 P1 — laguna de cobertura preexistente, expuesta DAY 203
**Estado:** ✅ CERRADA — DAY 204. Causa raiz corregida por medicion, no por
suposicion: el `add_test` SI existia en `tests/CMakeLists.txt` (contra lo que
registraba la nota DAY 203) — el build dir de la VM tenia cache de CMake sin
reconfigurar desde que se anadio el bloque. Tras `rm CMakeCache.txt CMakeFiles &&
cmake ..`, el target compilo y `ctest` lo listo, pero las 4 pruebas fallaron RED
contra el bronce segmentado: `Stats::current_file` devolvia `current_tmp_path_`
(el `.csv.tmp` en curso) en vez de `current_final_path_`, y el propio
`finalize_segment_locked()` hacia desaparecer ese path al renombrarlo. Fix
quirurgico: campo nuevo `Stats::current_final_path` (`correlation_writer.hpp/.cpp`),
test actualizado a leerlo. 4/4 PASSED contra el bronce segmentado real.
**Componente:** `ml-detector/tests/integration/test_correlation_roundtrip.cpp` + `ml-detector/tests/CMakeLists.txt`
`test_correlation_roundtrip.cpp` existe como fuente pero NO está registrado con
`add_test` en ningún CMakeLists — ni `make test-all` ni `test-e2e-synthetic-full`
lo ejecutan. Descubierto DAY 203 al verificar por qué EMECAS++ pasó verde tras
el cambio de segmentación .tmp->rename del bronce (DEBT-CIRCUIT-BRONZE-ROTATION-
FOLLOW-001): el verde era legítimo respecto al código nuevo, pero reveló que
`parse_and_verify` contra el contrato `correlation_v1` real no tiene ningún
test automatizado corriendo en CI desde que este fichero se creó. No preexistía
como deuda documentada porque nadie lo había verificado hasta ahora.
**Test de cierre:** `add_executable(test_correlation_roundtrip ...)` +
`add_test(...)` en `ml-detector/tests/CMakeLists.txt`; verificar que corre
dentro de `make test-all` o `test-components`; PASSED contra el formato de
bronce segmentado (DAY 203).
**Estimación:** 0.5-1 sesión.

---

## 🆕 Entradas DAY 200 — Reconciliación BACKLOG.md ↔ deudas del circuito (ADR-058 §6)

> Origen: TAREA 1 bloqueante pre-Eslabón 0. Medido DAY 199 (grep -c contra el fichero):
> de las ~19 deudas que ADR-058 §6 cita como existentes, solo 2 tenían entrada formal
> en BACKLOG.md (`DEBT-FLOWUID-SEQ-COLLISION-001`, `DEBT-FLOWUID-CANONICAL-ENCODING-001`).
> El resto existía como mención en ADR/plan/actas, no como entrada de backlog. Esta
> sección cierra esa brecha en una sola pasada, fuente canónica decidida antes de
> escribir (ADR-058 + PLAN — Circuito completo aguas abajo, DAY196→197).

---

### DEBT-CIRCUIT-BRONZE-ROTATION-FOLLOW-001 — Rotación de bronce sin follow en el reader
**Severidad:** 🔴 P0 — Eslabón 0
**Estado:** ✅ CERRADA — DAY 203 (bronce segmentado `.tmp`->rename atomico +
`BronzeDirWatcher` inotify `IN_MOVED_TO`, Eslabon 0 3/3). Verificado en EMECAS++ real:
segmentos rotando bajo carga sintetica, cero fallos de rename atomico.
**Componente:** `correlation-engine/src/main.cpp` + `ml-detector/src/correlation_writer.cpp`
El writer rota el CSV de bronce por fecha (`correlation_writer.cpp:177`); el reader abre
un handle fijo (`main.cpp:104`) y el modo `--follow` no sigue la rotación
(`main.cpp:125-132`, tail-poll sobre el mismo `ifstream`). Cuando el writer rota a
medianoche al fichero del día siguiente, el reader sigue tailando el de ayer y nunca ve
el nuevo — el circuito verde muere a medianoche. Roja **benigna** (causa conocida, parche
planificado): watcher `inotify`/`IN_CLOSE_WRITE` sobre el directorio (Eslabón 0), no sobre
un handle fijo.
**Test de cierre:** writer rota a las 00:00 (simulado) → el reader detecta el fichero
nuevo sin reinicio → filas post-rotación se materializan en Kuzu sin pérdida ni gap.
**Estimación:** incluida en Eslabón 0 (1 sesión).

---

### DEBT-CONFIG-BRONZE-HARDCODE-001 — bronze_root hardcodeado en zmq_handler
**Severidad:** 🔴 P0 — Eslabón 0
**Estado:** ✅ CERRADA — DAY 201+202 (writer: `CorrelationWriter.base_dir` desde JSON;
reader: `correlation-engine` deriva `bronze_root` desde `correlation_engine.json`
nuevo). Ambas mitades de la misma deuda, Eslabon 0 1/3 y 2/3.
**Componente:** `ml-detector/src/zmq_handler.cpp:154` (writer) + `correlation-engine` (reader)
El `base_dir` del bronce está hardcodeado a `/vagrant/logs/correlation/argus` en el
writer; el reader resuelve el path por `--bronze`/`ARGUS_BRONZE_CSV` (argv/env),
sincronizados a mano. El hermano `csv_writer` ya lee `base_dir` de JSON
(`config_loader.cpp:455`, patrón a calcar). Sin fuente única de verdad, el refactor a
ZMQ (Eslabón 6) y cualquier despliegue fuera de Vagrant quedan bloqueados.
**Test de cierre:** `bronze_root` + patrón de naming en JSON; writer y reader derivan el
mismo path de la misma raíz sin literal duplicado; test que cambia `bronze_root` en JSON
y verifica que ambos componentes lo siguen sin recompilar.
**Estimación:** incluida en Eslabón 0 (1 sesión).

---

### DEBT-GOLD-NODE-DIMENSION-001 — node_id/community_id/flow_start_window como columnas de primera clase del oro
**Severidad:** 🔴 P0 — precondición Via Appia (pre-Flujo A)
**Estado:** ABIERTO — DAY 199 · **AMPLIADA DAY 198** (medida V1, ADR-058 §4) — incluye
`flow_start_window` como 4º hash-input materializado, no solo `node_id`/`community_id`.
**Componente:** converter Flujo A (bronce→AVRO→Parquet oro) — greenfield
`node_id` (col 3) y `community_id` (col 4) ya son columnas de primera clase en bronce
[medido]. `flow_start_window` es **100% derivada** hoy: el writer nunca la escribe
(`correlation_writer.cpp:88-89` solo `flow_start_sec`/`flow_start_nano`); el reader la
computa en read-time (`main.cpp:117`, `window_micros(...)`) y es input directo del hash
`flow_uid` (`main.cpp:118`). Sin materializarla en el oro como columna, una fila del
ledger no es re-verificable independientemente: si cambia el bucketing de
`window_micros()`, el `flow_uid` re-derivado deja de coincidir con el que entró al hash
original. Precondición de Via Appia (ledger inmutable auto-contenido), no preferencia.
Sin las tres columnas, el dataset no puede estratificar por nodo — la hipótesis central
del proyecto (¿contribuyen nodos distribuidos a mejores datasets?) queda inmedible.
**Test de cierre:** el converter Flujo A arrastra `node_id`, `community_id` y
`flow_start_window` como columnas Arrow tipadas (no solo como ingredientes internos del
hash); `flow_uid` re-derivado desde las columnas del oro coincide bit a bit con el
`flow_uid` grabado en el mismo registro.
**Estimación:** 1 sesión (diseño esquema) + implementación con Eslabón 1.

---

### DEBT-GOLD-INTEGRITY-HMAC-001 — HMAC por-fila heredado + firma del Parquet consolidado
**Severidad:** 🔴 P0 — Flujo A
**Estado:** ABIERTO — DAY 199 (ADR-058 §2.6, decisión ratificada 9/9)
**Componente:** converter Flujo A (bronce→AVRO→Parquet oro) — greenfield
El HMAC-SHA256 por-fila de bronce (col 18) debe preservarse como **columna** del oro
(no descartarse en el converter), y el Parquet consolidado debe firmarse como artefacto
— **greenfield HMAC-SHA256 coherente con bronce, NO reutiliza el firmador Ed25519** del
pipeline `scripts/parquet/` (capa RAG-127, contrato distinto — confundir ambos firmadores
es exactamente `DEBT-DOCS-MEDALLION-DUALITY-001`). Razón: el replay del grafo es
coherente en el tiempo si y solo si las filas conservan su HMAC original verificable
contra clave.
**Test de cierre:** cada fila del oro conserva su HMAC de bronce, verificable contra la
clave de producción; el Parquet consolidado tiene firma de artefacto verificable
independiente del firmador RAG-127.
**Estimación:** 1 sesión, junto a Eslabón 1.

---

### DEBT-ZMQ-DELIVERY-GUARANTEE-001 — Handoff adapter→engine debe ser PUSH/PULL, no PUB/SUB
**Severidad:** 🔴 P0 — Eslabón 6 (post-circuito verde)
**Estado:** ABIERTO — DAY 199 (ADR-058 §2.5, AdapterSpec v1 §7.1 enmendado)
**Componente:** futuros adapters (Suricata/Zeek/Wazuh) + correlation-engine — greenfield
PUB/SUB es fire-and-forget por diseño (la regla slow-joiner resuelve el arranque, no la
garantía de entrega). AdapterSpec v1 §2 exige at-least-once — incompatible con PUB/SUB
puro para el handoff con garantía. El handoff adapter→engine debe usar **PUSH/PULL**
(encola en el sender hasta HWM); PUB/SUB se reserva para fan-out tolerante a pérdida
(p.ej. firewall-acl-agent en detección tiempo-real, que sí puede perder mensajes).
**Test de cierre:** adapter sintético + engine sobre PUSH/PULL — matar el PULL receptor
durante ráfaga no pierde eventos silenciosamente (se re-entregan al reconectar, dentro
del HWM configurado).
**Estimación:** 1-2 sesiones, con Eslabón 6.

---

### DEBT-HOST-DOMAIN-CONTRACT-001 — Contrato host_domain_v1 (Wazuh) separado de correlation_v1
**Severidad:** 🟡 P1 — pre-Eslabón 1 (bloquea el esquema del medallón)
**Estado:** ABIERTO — DAY 199 (ADR-058 §2.3, decisión ratificada: 6/8 separado)
**Componente:** adapter-wazuh (greenfield) + sink `:Host` en Kuzu
Wazuh no tiene flujo (`community_id` ausente estructuralmente) — extender
`correlation_v1` con una col `host_key` crearía un schema con dos columnas de identidad
mutuamente excluyentes (antipatrón). Contrato `host_domain_v1` separado, con su propia
zona bronce/LZ y sink `:Host`, unido al grafo `:NetworkFlow` por arista
`(:Host)-[:INVOLVES_IP]->(:NetworkFlow)` vía IP + ventana temporal (no fusionado en
`correlation_v1`). Nota DAY198: el nombre `host_domain_v1` reemplaza cualquier mención
histórica de "host_domain_v1" suelta en prompts de continuidad; el nombre del contrato
formal se fija al abrir esta deuda. La deuda de integración Wazuh en sí (agente + manager)
es canónicamente `DEBT-ARGUSPP-WAZUH-001` (F4, ya abierta) — esta deuda es el **contrato
de dominio**, no el despliegue del agente.
**Test de cierre:** `host_domain_v1` documentado (columnas, centinelas, join); sink `:Host`
+ arista `INVOLVES_IP` con método+confianza anotados; un solo grafo con múltiples sinks
  de parquet verificado en Kuzu.
  **Estimación:** 1-2 sesiones, antes del Eslabón 1.

---

### DEBT-PARQUET-KUZU-CONNECTOR-001 — Conector PARQUET→Kuzu (Flujo B) no existe
**Severidad:** 🟡 P1 — Eslabón 2
**Estado:** ABIERTO — DAY 199 · **AMPLIADA DAY 198** con orden de escritura del Flujo B
(medido §8.4/DAY197: no existe ni prototipo)
**Componente:** conector nuevo Parquet oro → Kuzu — greenfield
No es "re-apuntar" `kuzu_graph_sink` (que hoy lee bronce-CSV directo, Camino 0): es un
componente nuevo. **Orden de escritura del Flujo B (ampliación DAY198):** el conector
debe respetar el mismo orden causal que Camino 0 al aplicar `MERGE` — leer el Parquet
oro en orden de `ingested_at` creciente (no en orden arbitrario de partición/fichero),
para que la semántica `ON CREATE SET` sin `ON MATCH SET` (§ADR-058 V7) produzca el mismo
grafo que Camino 0 ante colisiones de `flow_uid`. Un orden de lectura distinto al orden
de escritura original invalidaría el test de equivalencia §3.1 aunque el contenido de las
filas sea idéntico.
**Test de cierre:** test de equivalencia Camino-0 ≡ Flujo-A+B (predicado ADR-058 §3.1)
sobre un evento sintético — grafo idéntico en ambos caminos, incluyendo el caso de
colisión de `flow_uid` con orden de llegada invertido; benchmark de ingesta (1M filas)
como gate de salida production-ready (no bloquea el circuito verde de un motor).
**Estimación:** 2-3 sesiones, Eslabón 2.

---

### DEBT-CIRCUIT-FS-DROP-001 — Handoff por fichero (ifstream) es interino
**Severidad:** 🟡 P1 — post-circuito verde
**Estado:** ABIERTO — DAY 199 (ADR-058 §2.5)
**Componente:** `correlation-engine/src/main.cpp` (Camino 0)
El Camino 0 lee bronce vía `ifstream` directo sobre fichero — válido para cerrar el
circuito verde de un motor (medible, simple), pero es un patrón de transporte interino.
Producción migra a ZMQ (Eslabón 6, `DEBT-ZMQ-DELIVERY-GUARANTEE-001`). Esta deuda marca
el compromiso explícito de no dejar el FS-drop como transporte permanente aunque
"funcione" — coherente con la regla de rama del plan (el ADR es commit de apertura del
mismo PR que la implementación).
**Test de cierre:** documentado el criterio de migración (cuándo el FS-drop deja de ser
aceptable — volumen, multi-nodo); Eslabón 6 lo sustituye sin romper el test de
equivalencia §3.1.
**Estimación:** 0.5 sesión (doc) + Eslabón 6 para el cierre real.

---

### DEBT-PARSE-VERIFY-SENTINEL-001 — Centinela -1 en campos numéricos: doc + vigilancia
**Severidad:** 🟢 P2 — **degradada de P0** (medida V2, ADR-058 §4, DAY 198)
**Estado:** ABIERTO — DAY 199
**Componente:** `correlation-engine/src/correlation_reader.cpp` (`parse_and_verify`)
Medido extremo a extremo: el proto no puede transportar `-1` en puertos (`uint32`,
`network_security.proto:105-106`); ICMP usa `0` (`test_community_id.cpp:62`), no `-1`;
el writer copia el puerto directo sin remapeo (`correlation_writer.cpp:91-92`); el
reader acepta `"0"` con `from_chars`. **No hay descarte silencioso de filas ICMP** — el
centinela `-1` temido no existe en `src_port`/`dst_port`. Se degrada de P0 a P2 porque el
riesgo real es residual: `flow_start_sec`/`flow_start_nano` **sí** son signed
(`int64_t`/`int32_t`) y un `-1` ahí sobrevive como valor sin marca de centinela,
propagándose al hash vía `window_micros(-1,-1)` — riesgo semántico, no de pérdida de fila.
El comentario de `correlation_reader.hpp:12` colapsa "campo numérico ilegible" sin
distinguir corrupto de centinela — trampa documental para un campo unsigned futuro con
centinela `-1`.
**Test de cierre:** documentar que el contrato usa `0` para puerto-ausente y la asimetría
signed(sec/nano)/unsigned(puertos); vigilancia explícita si se añade un campo unsigned
futuro con semántica de centinela negativo.
**Estimación:** 0.5 sesión (doc).

---

### DEBT-ADAPTERSPEC-ENVELOPE-001 — Enmienda AdapterSpec v1 → v1.1 (envelope + transporte)
**Severidad:** 🟢 P2 — doc, pasa por Consejo
**Estado:** ABIERTO — DAY 199 (ADR-058 §2.5, PLAN §3.1)
**Componente:** `docs/engineering_decisions/` — AdapterSpec v1
Dos correcciones documentales sobre el AdapterSpec v1 (DAY 169, ADR-046 v4 §3.10): (1)
el envelope protobuf `SecurityEvent` referenciado en §3 **no existe**
(`network_security.proto` solo tiene `NetworkSecurityEvent`) — el adapter emite filas
`correlation_v1` (CSV+HMAC), nunca protobuf; (2) el transporte interno NO es siempre
PUB/SUB — §7.1 se enmienda para el handoff adapter→engine (ver
`DEBT-ZMQ-DELIVERY-GUARANTEE-001`). El frame ZMQ, cuando llegue el Eslabón 6, transporta
los bytes del CSV firmado, no un protobuf reensamblado.
**Test de cierre:** documento AdapterSpec v1.1 redactado y subido al Consejo para
ratificación; §§2/4/6 conservados sin cambio.
**Estimación:** 0.5 sesión (doc) + ratificación Consejo.

---

### DEBT-DOCS-MEDALLION-DUALITY-001 — Dualidad de pipelines PARQUET (RAG-127 vs correlación)
**Severidad:** 🟢 P2 — doc
**Estado:** ABIERTO — DAY 199 (medida §8.1, ADR-058 §2.6)
**Componente:** `scripts/parquet/` (RAG-127, Ed25519) vs converter Flujo A (correlación-19, HMAC) — documentación
El único pipeline Parquet real hoy es `scripts/parquet/` — lee el CSV de 127 columnas
del RAG, firma Ed25519, **no** lee `correlation_v1`. Es una capa distinta (RAG-127,
análisis) del medallón de correlación (grafo, greenfield). Riesgo: confundir ambos
firmadores (Ed25519 vs HMAC-SHA256 del oro del circuito) o asumir que uno sustituye al
otro. Documentar la dualidad con warnings explícitos evita que un futuro cambio en uno
rompa el otro por asunción errónea de equivalencia.
**Test de cierre:** nota en `docs/` que distingue explícitamente ambos pipelines Parquet,
sus firmadores y sus contratos de entrada; referenciada desde ADR-058 y desde
`scripts/parquet/README` si existe.
**Estimación:** 0.5 sesión (doc).

---

### DEBT-JOIN-CONFIDENCE-001 — Ventana de join adaptativa vs reconstruibilidad del ledger
**Severidad:** 🟢 P2 — pre-join adaptativo (gobierna la cláusula de caducidad ADR-058 §3.2)
**Estado:** ABIERTO — DAY 199 (PLAN §10.8, ADR-058 §3.2)
**Componente:** correlation-engine (parámetros de ventana de join) — diseño diferido
Hoy los parámetros de ventana de join son deterministas y configurables en JSON — la
propiedad "Kuzu reconstruible desde el ledger" se mantiene. Si la ventana se vuelve
**adaptativa** (join no-determinista), dos caminos pueden tomar decisiones de join
distintas y el predicado de equivalencia ADR-058 §3.1 rompe **por diseño, no por bug**.
Este es exactamente el gatillo de la cláusula de caducidad del ADR-058: el predicado es
válido mientras el join sea determinista. Decisión diferida para el DDL: grabar el
contexto-de-decisión-de-join por época en el schema del ledger, o diferir hasta que el
join adaptativo exista realmente.
**Test de cierre:** ningún test de cierre hasta que se active un join adaptativo real;
la deuda existe para que esa activación no ocurra sin revisar primero el predicado de
equivalencia y el schema del ledger.
**Estimación:** diferida — sin sesión asignada hasta activación de join adaptativo.

---

### DEBT-NEO4J-FLOW-KEY-COMPOSITE-001 — PK compuesta (flow_uid, seq) no implementada
**Severidad:** 🟢 P2 — fidelidad, no bloqueante de equivalencia
**Estado:** ABIERTO — DAY 199 (medida V7, ADR-058 §6) · **resuelve drift de ID con
`DEBT-NEO4J-FLOW-KEY-001`** (ver nota de canonicidad abajo)
**Componente:** `correlation-engine/schema/schema.cypher` (PK simple `flow_uid`)
El schema actual usa `flow_uid` como PK simple. Ante colisión de `flow_uid` (por
`seq_in_window=0` fijo, `DEBT-FLOWUID-SEQ-COLLISION-001`), el `MERGE` con solo
`ON CREATE SET` (sin `ON MATCH SET`) descarta el segundo flujo colisionado de forma
**idéntica en Camino 0 y Flujo A+B** — la equivalencia §3.1 se sostiene ante la colisión.
Es deuda de **fidelidad** (se pierde un flujo real), NO de equivalencia (ambos caminos
pierden el mismo). Una PK compuesta `(flow_uid, seq)` resolvería la colisión pero no es
prerequisito del cierre del medallón.
**Nota de canonicidad (drift de ID, DAY199):** `ADR-058` §6 cita
`DEBT-NEO4J-FLOW-KEY-COMPOSITE-001` como la deuda viva de PK compuesta. El backlog tenía
únicamente `DEBT-NEO4J-FLOW-KEY-001` (DAY170), que es un objeto **distinto**: la decisión
de diseño original de usar `flow_uid = hash(node_id‖community_id‖flow_start_window)`
como identidad del nodo-flujo, ratificada y cerrada por ADR-052 v3.2 (DAY173) e
implementada en `schema.cypher` (PK simple `flow_uid`). **Decisión: dos IDs distintos,
ambos canónicos.** `DEBT-NEO4J-FLOW-KEY-001` se marca CLOSED (superseded by ADR-052 v3.2,
implementada); `DEBT-NEO4J-FLOW-KEY-COMPOSITE-001` es la entrada nueva y correcta para el
trabajo de PK compuesta pendiente, exactamente como la cita ADR-058.
**Test de cierre:** dos flujos con `flow_uid` colisionado y `seq` distinto →
distinguibles en Kuzu vía PK compuesta; sin regresión del test de equivalencia §3.1.
**Estimación:** 1 sesión, post-medallón (no bloqueante).

---

### DEBT-CIRCUIT-SCORE-NONTRIVIAL-REVAL-001 — Igualdad bit-exacta de scores double en el predicado de equivalencia
**Severidad:** 🟡 P1 — nueva V3 (medición DAY 199, ADR-058 §3.1/§8)
**Estado:** ABIERTO — DAY 199
**Componente:** converter Flujo A (bronce→AVRO→Parquet oro) — cols 14-16 (scores double)
El predicado de equivalencia ADR-058 §3.1 compara los 3 scores double (fast/ml/overall)
**bit a bit por defecto**, no con tolerancia ε. Justificación medida: ambos caminos
parten del mismo `double` producido por `parse_double` sobre el mismo bronce CSV; AVRO
`double` y Parquet `DOUBLE` son ambos IEEE 754 binary64 — un round-trip
double→AVRO→Parquet→double preserva los bits salvo que el converter (a) trunque a
`float32`, (b) **recompute el score en oro en vez de copiarlo**, o (c) reformatee vía
texto intermedio. Esta deuda formaliza la guarda explícita: el converter Flujo A debe
**copiar** los bytes del score, nunca re-evaluar/normalizar/recalcular el valor — un
converter que "limpia" o "normaliza" el score en la capa oro rompería la equivalencia
de forma silenciosa e indetectable sin este test. Incluye la guarda NaN (patrón de bits,
no `==`, porque `NaN != NaN` bajo IEEE 754) — relevante mientras
`DEBT-RANSOMWARE-ML-HEAD-INERT-001` deja scores ML sin inicializar/inertes.
**Test de cierre:** test de equivalencia sobre vector con scores conocidos (incluyendo
NaN sintético) → Camino 0 y Flujo A+B producen bytes idénticos en cols 14-16;
test negativo — un converter que recomputa/trunca el score falla el test.
**Estimación:** 1 sesión, con Eslabón 1/2.

---

### DEBT-CIRCUIT-PARSER-CROSSLANG-001 — Paridad de parsing cross-language en el converter Flujo A
**Severidad:** 🟡 P1 — nueva V3 (medición DAY 199, ADR-058 §3.1/§9)
**Estado:** ABIERTO — DAY 199
**Componente:** converter Flujo A (probable Python/pyarrow) vs `correlation_reader.cpp` (`parse_and_verify`)
El encoding canónico de `flow_uid` (`flow_uid.hpp`, `encode_flow_input`) ya tiene paridad
cross-language congelada y verificada byte a byte contra `hashlib.blake2b` — pero eso
cubre solo el **hash**, no el **parseo** del CSV bronce que lo alimenta. Si el converter
Flujo A reimplementa el parseo de `correlation_v1` (19 columnas, centinela `-1`,
verificación HMAC) en vez de reusar/replicar exactamente la lógica de
`parse_and_verify`, dos filas pueden divergir en qué se considera "descartable" —
p.ej. un campo numérico "ilegible" para un parser Python (`ValueError` en distinto punto
que `std::from_chars`) puede aceptar o rechazar una fila que el reader C++ trataría
distinto. Esta deuda exige que el converter **reuse** el encoding (`flow_uid.hpp` o los
vectores golden congelados) y **replique exactamente** las reglas de descarte de
`parse_and_verify` (nº columnas ≠19, HMAC inválido, centinela `-1`/`UNKNOWN`), no las
reimplemente de memoria.
**Test de cierre:** batería de vectores de bronce (válidos, HMAC inválido, columnas de
menos, centinela en cada posición numérica) parseados por ambos lados → mismo veredicto
(aceptar/descartar) en C++ y en el converter Flujo A, byte a byte donde aplique.
**Estimación:** 1 sesión, con Eslabón 1.

---

### DEBT-EVENT-ID-FACTORY-001 — Origen y preservación de event_id en el predicado de equivalencia
**Severidad:** 🟡 P1 — nueva V3 (medición DAY 199, ADR-058 §3.1)
**Estado:** ABIERTO — DAY 199
**Componente:** `ml-detector/src/correlation_writer.cpp` (col 2, event_id) + converter Flujo A
El predicado ADR-058 §3.1 exige `set(event_id)_C0 == set(event_id)_AB` para
`Alert ∪ TelemetryEvent`. No hay evidencia medida de que `event_id` (col 2 del contrato
bronce) sea tratado hoy como valor **opaco a preservar** por el converter Flujo A, ni de
cuál es su regla de generación en origen (¿UUID del writer? ¿derivado?). Si el converter
Flujo A regenera o reasigna `event_id` (en vez de propagar verbatim el de bronce), el
predicado de equivalencia falla estructuralmente sin que sea un bug de datos — sería un
bug de contrato no detectado hasta el test E2E. Esta deuda formaliza: (1) documentar el
origen/generación real de `event_id` en el writer; (2) garantizar que el converter Flujo A
lo copia verbatim, nunca lo deriva de nuevo.
**Test de cierre:** origen de `event_id` documentado; test de equivalencia con múltiples
`Alert`/`TelemetryEvent` → mismo conjunto de `event_id` en Camino 0 y Flujo A+B, sin
colisiones ni reasignación.
**Estimación:** 0.5 sesión (investigación) + 0.5 sesión (test), con Eslabón 1/2.

---

### DEBT-CIRCUIT-TEMPORAL-ANOMALY-PARITY-001 — Paridad del flag temporal_anomaly entre caminos
**Severidad:** 🟡 P1 — **reclasificada de P2** + alcance ampliado (medición DAY 199, ADR-057 §Fase0/DAY181)
**Estado:** ABIERTO — DAY 199
**Componente:** `graph-engine` (Camino 0, `ingested_at`/`temporal_anomaly`) + converter Flujo A
El flag `temporal_anomaly` (Fase 0 del grafo, DAY 182 — `ingested_at > flow_start_window
+ margen` → futuro-datación, señal de clock-injection, enmienda del Consejo DAY 181)
se calcula hoy en el path de escritura de Camino 0 (`build_cypher(ingested_at_ns)`). El
Flujo A/B no tiene definido cómo preserva o recalcula `ingested_at` a través de
AVRO→Parquet: si el converter usa el timestamp de **procesamiento del batch** en vez del
`ingested_at` original de bronce, el flag `temporal_anomaly` puede divergir entre caminos
para el mismo evento — rompiendo silenciosamente la sub-cláusula `props_veredicto` del
predicado §3.1 (el flag es parte del veredicto, cols 12-17 conceptualmente extendidas).
**Reclasificación:** pasa de P2 (guarda de Fase 0, aislada) a **P1** porque afecta
directamente la equivalencia formal del medallón, no solo la calidad del dato en Camino 0.
**Alcance ampliado:** cubre también el caso de replay (el Consejo DAY181 ya señaló que
`ingested_at` "reflejaría el tiempo del replay" si no se preserva la jerarquía de fuentes
— WAL prevalece en replay, campo Kuzu es vista del estado actual).
**Test de cierre:** evento sintético con `flow_start_window` futuro-datado → mismo valor
de `temporal_anomaly` en Camino 0 y Flujo A+B; test de replay → `ingested_at` preservado
desde bronce, no reescrito con el tiempo de reproceso.
**Estimación:** 1 sesión, con Eslabón 1/2 — depende de decisión de jerarquía de fuentes
(WAL vs Kuzu, aún abierta bajo `DEBT-LABEL-WAL-001`).

---
### DEBT-SECRETS-MANAGER-PERSISTENCE-001 — SecretsManager in-memory, sin persistencia cifrada
**Severidad:** 🟡 P1 — pre-producción, toca inmutabilidad/verificabilidad del ledger
**Estado:** ABIERTO — DAY 205 (medido, no bug — hueco arquitectónico sin decidir)
**Componente:** `etcd-server/src/secrets_manager.cpp` (`SecretsManager`)

Medido DAY 205: `SecretsManager::generate_hmac_key()` genera con `openssl rand` puro
y llama `store_key(key)` → `keys_storage_` (`std::map` en memoria, protegido por
`storage_mutex_`). **Cero persistencia a disco.** Confirmado por ausencia:
`sudo find / -iname "*hmac*"` en toda la VM no devuelve ningún fichero de secretos
fuera de headers de librerías del sistema. Consecuencia verificada: las claves que
firmaron los segmentos de bronce de la sesión anterior (`logs/correlation/argus/
2026-07-02-*.csv`) murieron con el proceso `etcd-server` de aquella sesión — filas
irrecuperables, sin relación con `grace_period_seconds`/`min_rotation_interval_seconds`
de ADR-004 (esa lógica protege rotación *voluntaria*, no muerte de proceso).

**No es una regresión de una decisión previa.** `DEBT-BRONZE-KEY-PROVISIONING-001`
(DAY 175) pedía que la clave viniera de etcd vía `/secrets/<componente>` — y eso se
cumple (`etcd_server.cpp:139`, `get_hmac_key()`). Lo que nunca se decidió es de qué
backend persiste `SecretsManager` por debajo. `SecretsManager` es de DAY 54, anterior
en ~100 días a la arquitectura `ICryptoProvider`/`VaultProvider` (DAY 150-166,
ADR-045 composición) — quedó fuera de ese refactor, no lo incumple.

**Decisión (Alonso, DAY 205):** las claves HMAC deben vivir en el backend cifrado de
Vault, integradas con la arquitectura `ICryptoProvider`/`VaultProvider` ya existente
— no un almacén paralelo nuevo. Coherente con el patrón "reusar, no reimplementar"
que gobierna el resto del proyecto desde ADR-045.

**Por qué no basta con "no persistir nunca" (descartado explícitamente):** un
atacante con acceso suficiente para robar un fichero de `/etc/ml-defender/` casi
siempre puede leer también la memoria del proceso vivo (`ptrace`, `/proc/<pid>/mem`,
core dump forzado) — la memoria pura no protege contra ese atacante, solo contra uno
más débil, al coste de que el propio sistema legítimo pierda la capacidad de
verificar su propio pasado. Para un ledger "Via Appia" (inmutable, durable Y
verificable), eso es peor: si algún día hace falta una investigación forense sobre
bronce de semanas atrás y la clave murió con un reinicio, se pierde la cadena de
custodia. Ver `DEBT-PROD-ANTI-PTRACE-HARDENING-001` para la mitigación complementaria
del vector de memoria (defensa en profundidad, no sustituto de esta deuda).

**Test de cierre:** `SecretsManager` persiste claves (activas y en grace period) en
el backend Vault cifrado, vía una interfaz compuesta con el patrón `ICryptoProvider`
existente (o una nueva `IHmacKeyStore` con el mismo espíritu que `IVaultTransport`/
`ICacheManager` de ADR-045). Un `pkill etcd-server` + restart recupera las mismas
claves activas y de grace period — filas de bronce firmadas antes del reinicio siguen
siendo verificables después. Rotación (`rotate_hmac_key`) sobrevive a reinicio del
proceso sin romper la ventana de gracia de ADR-004.
**Estimación:** 2-3 sesiones (diseño de interfaz + integración con Vault plumbing existente).

---

### DEBT-PROD-ANTI-PTRACE-HARDENING-001 — Mitigación multi-capa contra lectura de memoria de proceso
**Severidad:** 🟡 P1 — pre-producción, defensa en profundidad
**Estado:** ABIERTO — DAY 205 (decisión Alonso: máxima vigilancia, relajar solo con justificación profesional documentada de un admin)
**Componente:** Vagrantfile (hardened VM) + systemd units de los 6 componentes + perfiles AppArmor + Falco rules

Hallazgo DAY 205 (discusión sobre `DEBT-SECRETS-MANAGER-PERSISTENCE-001`): la
"seguridad" de que un secreto viva solo en memoria de proceso es ilusoria contra un
atacante con `CAP_SYS_PTRACE`/root — puede leer `/proc/<pid>/mem` sin necesidad de
`gdb`/`strace` instalados, con un `open()`+`pread()` de diez líneas compiladas a
mano. Mitigación en 5 capas, ninguna suficiente por sí sola — capas del kernel hacia
arriba, coherente con el patrón BSR ya establecido (AppArmor bloquea compiladores,
DAY 132-133):

1. **Blocklist de binarios LotL** (`gdb`, `strace`, `ltrace`) ausentes de la imagen
   hardened — defensa barata, mismo patrón que el bloqueo de compiladores.
2. **`CapabilityBoundingSet=~CAP_SYS_PTRACE`** en cada unit systemd del pipeline
   (los 6 componentes de `provision.sh` — `etcd-server`, `sniffer`, `ml-detector`,
   `firewall-acl-agent`, `rag-ingester`, `rag-security`).
3. **AppArmor `deny ptrace`** explícito en cada perfil — AppArmor media `ptrace`
   nativamente; ya hay perfiles `enforce` desde DAY 130+ para varios componentes.
4. **Yama LSM**: `sysctl kernel.yama.ptrace_scope=2` (o `3`, sin excepción alguna)
   system-wide — mismo patrón de tuning que `rp_filter`/`ip_forward` ya en el
   Vagrantfile.
5. **Falco vigilando** — regla custom sobre syscall `ptrace` o apertura de
   `/proc/*/mem` contra PIDs del pipeline. Se suma bajo el paraguas ya existente de
   `DEBT-PROD-FALCO-RULES-EXTENDED-001` (no ID nuevo para esta pieza — es una regla
   más dentro de esa deuda ya abierta).

**Nota de despliegue (Alonso, DAY 205):** postura inicial es máxima restricción en
las 5 capas. Si un administrador de una instalación real necesita relajar alguna
capa por una razón operativa legítima (p.ej. depuración forense autorizada), se
documenta esa excepción explícitamente — no se afloja por defecto. Mismo espíritu
que `DEBT-IRP-AUTOISO-FALSE-001`: proteger primero, negociar excepciones con
justificación después, nunca al revés.

**Test de cierre:** `gdb`/`strace`/`ltrace` ausentes de la imagen hardened (`dpkg -l`
vacío). `systemd-analyze security <unit>` confirma `CAP_SYS_PTRACE` fuera del
bounding set en los 6 units. Perfiles AppArmor con `deny ptrace` verificados
`enforce`. `sysctl kernel.yama.ptrace_scope` = 2 o 3 persistido en `/etc/sysctl.conf`.
Test RED: intento de `ptrace`/lectura de `/proc/*/mem` contra un PID del pipeline
desde un proceso no autorizado → bloqueado por al menos una capa Y detectado por
Falco.
**Estimación:** 1-2 sesiones (config + perfiles + regla Falco + test RED de verificación).


### DEBT-CIRCUIT-CANONICALIZE-PARITY-001 — Canonicalización IEEE 754 divergía entre Camino 0 y Flujo A+B
**Severidad:** 🟡 P1 — Eslabón 1 (equivalencia parcial §3.1)
**Estado:** ✅ CERRADA — DAY 207 (abierta y cerrada el mismo día, con evidencia).

Camino 0 (`segment_processor.cpp` → Kuzu) nunca canonicalizaba NaN/-0.0 en los
3 scores; Flujo A+B (converter) sí lo hacía, pero solo localmente en su propio
`.cpp`. Detectado durante el diseño del test de equivalencia parcial §3.1
(DAY 207), antes de que ninguna fila real con NaN/-0.0 hubiera llegado a
producción — corregido preventivamente.

Corrige la fila 16a de la tabla de cambios v2→v3 de ADR-058 (decreto original:
"punto único: converter" — DAY 199, antes de que el converter existiera como
código real). Ver sección "Corrección post-v3 (DAY 207)" en
`docs/adr/ADR-058-circuito-completo-aguas-abajo-v3.md` para el razonamiento
completo.

**Resolución:** punto único reubicado a `parse_and_verify`
(`correlation-engine/src/correlation_reader.cpp`), vía nuevo header
`correlation_engine/canonical_double.hpp`. El converter retira su copia local.

**Evidencia:**
- `test_correlation_reader.cpp`: 8/8 PASSED (incluye 2 tests nuevos NaN/-0.0,
  verificación bit-exacta vía `std::bit_cast<uint64_t>`).
- `make correlation-engine-test`: 7/7 PASSED (suite completa, sin regresión
  en Camino 0).
- Converter recompilado sin la copia local: 24/24 filas idénticas contra
  `logs/correlation/argus/2026-07-04-032653.csv` (mismo dataset del DAY 206).


### DEBT-KUZU-CONTINUITY-001 — Continuidad de KuzuDB como producto (riesgo de arquitectura, no bloqueante)
**Severidad:** 🟡 P2 — riesgo de arquitectura documentado, NO acción inmediata
**Estado:** ABIERTO — DAY 207 (decisión explícita: NO depreciar hoy)

**Hallazgo (Kimi, ronda de Consejo sobre Flujo B; verificado independientemente
por Claude vía búsqueda web, no aceptado sin comprobación):** KuzuDB fue
**archivado el 10 de octubre de 2025**, el mismo día que se publicó la versión
`0.11.3` — la misma que este proyecto tiene pineada (Vagrantfile, DAY 205). La
razón salió a la luz en **febrero de 2026**: una declaración ante la Digital
Markets Act de la UE reveló que **Apple adquirió Kùzu Inc. el 9 de octubre de
2025**, un día antes del archivado. Upstream queda en modo solo-lectura — no
habrá más fixes ni features de los autores originales. Existen forks
comunitarios (`LadybugDB`, `bighorn` de Kineviz) sin respaldo corporativo ni
continuidad garantizada.

**Fuentes verificadas (no solo la palabra de un modelo del Consejo):**
- https://github.com/kuzudb/kuzu (repo archivado, nota "working on something new")
- https://pypi.org/project/kuzu/ (confirma archivado, sin nuevos releases)
- The Register, "KuzuDB graph database abandoned, community mulls options" (14 oct 2025)
- BigGo News, "KuzuDB, the Promising Embedded Graph Database, is Suddenly Archived" (13 oct 2025)
- ArcadeDB blog, "Neo4j Alternatives in 2026" (13 mar 2026) — confirma adquisición Apple

**Decisión de Alonso (DAY 207) — NO depreciar hoy:** el objetivo actual del
proyecto es demostrar la hipótesis de que los datasets generados por el
pipeline vía grafo son de calidad suficiente para inferir datasets
comportamentales de calidad académica — no entregar una demo funcional del
pipeline. Una demo funcional llega después de demostrar la hipótesis, con
fondos FEDER ya asegurados para investigación posterior.

**La evaluación de migración (a FalkorDB, ArcadeDB, fork comunitario
LadybugDB, u otro engine C++) se difiere explícitamente a uno de estos dos
disparadores, no antes:**
1. La hipótesis inicial queda demostrada → estudio de alternativas post-FEDER
   (septiembre 2026), con tiempo y fondos, sin la presión de un plazo de demo.
2. Aparece un impedimento técnico real en Kuzu 0.11.3 que bloquee avanzar en
   la demostración de la hipótesis (no un riesgo teórico de continuidad, sino
   un bloqueo funcional concreto medido contra el pipeline real).

**Por qué no evaluar ya, con tiempo de sobra (razón explícita, no evasión):**
demasiadas opciones (FalkorDB, ArcadeDB, ArangoDB, Memgraph, forks propios),
tiempo limitado hoy, y no se sabe todavía si la versión actual de Kuzu será
insuficiente para el prototipo demostrador — evaluar migración antes de saber
si hace falta sería trabajo especulativo, contrario a "medir, no votar".

**Test de cierre (cuando se active, no antes):** evaluación comparativa de
alternativas (licencia, madurez, soporte Cypher, rendimiento embebido C++)
solo si se cumple el disparador 1 o 2 de arriba.
**Estimación:** no aplica hoy — evaluación futura, alcance a definir cuando se active.


### DEBT-PARQUET-GOLD-SCHEMA-MULTISENSOR-001 — Esquema Parquet gold para combinación configurable de señales (aRGus/Suricata/Zeek/Wazuh)
**Severidad:** 🟡 P1 — bloqueante para Flujo B completo (no para la v1 mono-fuente)
**Estado:** ABIERTO — DAY 207 (diseño pendiente, requiere su propia ronda de Consejo)

**Contexto:** durante el diseño de Flujo B (`parquet_to_kuzu_loader`,
`DEBT-PARQUET-KUZU-CONNECTOR-001`), Alonso señaló que el Parquet oro real de
producción puede combinar señales de aRGus + Suricata + Zeek + Wazuh, con
**activación configurable por señal** — necesario para el método científico:
poder determinar si activar/desactivar una señal aumenta, disminuye o altera
las combinaciones de detección resultantes. Esto es parte del objetivo de
"medida de precisión" del proyecto, no un detalle secundario.

**Por qué es una deuda separada, no parte de la propuesta ya ratificada:**
la ronda de Consejo de DAY 207 sobre `parquet_to_kuzu_loader` ratificó el
diseño **contra el esquema mono-fuente `correlation_v1`** (24 campos, todos
`source_sensor="argus"`). Ningún miembro del Consejo evaluó el caso
multi-sensor porque no estaba en el documento enviado — su ratificación NO
cubre esta cuestión, y sería incorrecto asumir que sí.

**Preguntas abiertas que esta deuda debe resolver (no responder aquí, dejar
para su propia sesión de diseño + Consejo):**
- ¿El esquema Parquet oro tiene columnas fijas comunes para todos los
  sensores (con `source_sensor` como discriminador de fila), o cada sensor
  aporta columnas propias además de las comunes (schema Arrow con nulls
  donde una señal no aportó dato)?
- ¿Cómo sabe `parquet_to_kuzu_loader` en tiempo de lectura qué combinación de
  señales está activa en un Parquet dado — un schema Arrow único
  superconjunto, o un schema por combinación?
- ¿El grafo Kuzu necesita poder trazar qué combinación de señales produjo
  cada `Alert`/`NetworkFlow` (más allá de `authoritative_source`, que hoy
  refleja el detector ganador, no el conjunto de señales activas)?

**Decisión de alcance (Alonso, DAY 207):** la v1 de `parquet_to_kuzu_loader`
se construye contra el esquema mono-fuente ya ratificado (coherente con "un
día, una batalla"). Esta deuda se resuelve en una sesión propia, con su
propia ronda de Consejo, antes de que Flujo B se considere completo para el
caso de producción real multi-sensor.

**Test de cierre:** diseño de esquema multi-sensor documentado y ratificado
por el Consejo; `parquet_to_kuzu_loader` extendido para manejar la(s)
combinación(es) de señales activas sin perder la propiedad de "mismo input →
mismo grafo bit a bit" entre Camino 0 y Flujo A+B, ahora con N fuentes en vez
de una.
**Estimación:** no evaluada todavía — depende del diseño de esquema, que aún
no existe.


### ACCION-3-DAY206 — Destino de bronze_to_gold_converter.cpp — RESUELTO
**Estado:** ✅ CERRADA — DAY 207 (decisión explícita, pendiente desde acción 3 de DAY 206).

**Decisión:** `bronze_to_gold_converter.cpp` **GRADÚA de prototipo a producción**.
Deja de vivir en `docs/design/eslabon-1-flujo-a-avro-parquet/converter-prototype/`
y pasa a `correlation-engine/tools/bronze_to_gold_converter.cpp` (movido con
`git mv`, historial preservado).

**Motivo:** consenso del Consejo de Sabios durante la ronda de ratificación de
Flujo B (`parquet_to_kuzu_loader`, DAY 207) — GLM, DeepSeek, Kimi y Qwen
coincidieron en que, si el converter se gradúa, su contraparte de Flujo B
debería vivir en el mismo directorio por simetría y cohesión del pipeline
Parquet→Kuzu. Con el converter ya graduado, `parquet_to_kuzu_loader` puede
construirse desde el principio en `correlation-engine/tools/` sin ambigüedad
de ubicación.

**Integración realizada:**
- `correlation-engine/CMakeLists.txt` — nuevo target `bronze_to_gold_converter`,
  enlazado contra la librería estática `correlation_engine` (hereda
  `libsodium`+`OpenSSL::Crypto` ya `PUBLIC` en ese target, sin repetir enlaces).
  Nuevo bloque `pkg_check_modules` para `avro-c`/`arrow`/`parquet`, con fallback
  defensivo de `PKG_CONFIG_PATH` (misma lección de `/usr/lib/x86_64-linux-gnu/
  pkgconfig` vs `/usr/lib64/pkgconfig` descubierta hoy en `eslabon1-smoke-build`).
  Sin `add_test` — es herramienta/medición ejecutada a mano, mismo patrón que
  `kuzu_concurrency_smoke`, no parte del CI (`ctest`).
- Compilado vía `cmake --build . --target bronze_to_gold_converter` (ya no vía
  `g++` suelto de línea de comandos).

**Verificación (medir, no votar):** ejecutado contra el mismo segmento bronce
real (`logs/correlation/argus/2026-07-04-032653.csv`) usado en las
verificaciones previas de DAY 206-207. Resultado: 24/24 filas convertidas, 0
descartadas, `flow_uid` de fila 0 (`rqEhfygxYytNrd1g28YhDD+XZ/y63hETuTfzSUqc1dY=`)
**bit-idéntico** al obtenido con el binario compilado a mano antes de la
integración en CMake. Cero regresión por el cambio de sistema de build.

**Documentación:** `docs/design/eslabon-1-flujo-a-avro-parquet/converter-prototype/`
se mantiene como registro histórico del proceso de diseño y ratificación
(README, evidence/, documento de diseño 9/9) — no se mueve, solo el `.cpp`.
El `README.md` de esa carpeta se actualiza con una nota señalando la nueva
ubicación del código.


---

## 🆕 Entradas DAY 223 — Gate de tests que no medía + esquema del grafo multi-sensor

### DEBT-MAKEFILE-TEST-GATE-MASKED-001 — El `||` de `test-components` se traga los fallos
**Severidad:** 🔴 P1 — integridad del gate de tests (afecta a qué podemos afirmar en el paper)
**Estado:** ABIERTO — DAY 223 · descubierta DAY 222
**Componente:** `Makefile` (raíz), target `test-components`
Cada componente termina en `|| echo "⚠️ No X tests configured"`. Ese `||` no distingue
**"no hay tests configurados"** de **"los tests fallan"**: en ambos casos el target sale 0.
**Afecta a:** sniffer, ml-detector, rag-ingester, etcd-server, rag-security, firewall.
Solo `correlation-engine-test` escala de verdad, porque entra como dependencia y sin `||`.
**Consecuencia:** `test-all` — y por tanto **EMECAS+++** — lleva un tiempo indeterminado dando
verde sin que ese verde signifique lo que parece. Misma familia que `DEBT-VERDICT-MONOCAPA-001`
y `DEBT-CE-TESTS-UNGATED-001`: un gate que aparenta medir y no mide.
**Para el paper:** toda afirmación del tipo "la suite pasa" sobre los componentes afectados
necesita asterisco hasta que esto se cierre.
**Test de cierre:** introducir un test que falle a propósito en un componente afectado y
comprobar que `make test-components` devuelve código ≠ 0. La ausencia de tests debe ser una
condición **declarada explícitamente** por componente, no el efecto colateral de un `||`.

DEBT-MLDETECTOR-TESTS-NOT-BUILT-001 — CERRADA DAY259 (refutada por medición, no arreglo).
Afirmación original ("10/11 tests del ml-detector no se construyen"): NO reproducida.
Evidencia, dos regímenes:
- build-production (incremental): ctest -N lista 11; los 11 binarios en disco (+ test_detectors);
  ctest → 11/11 passed, 0 failed.
- build-debug FROM-SCRATCH (emecas-day258-0530.log:18037-18064): 11/11 passed, 0 failed;
  la tabla de ctest sale completa → la máscara || NO disparó.
  GTest presente en las 3 cachés (GTest_DIR poblado). find_package sin REQUIRED no llegó a morder.
  Causa histórica del "10/11": no atribuida (nota de época anterior, ya resuelta o mal medida).
  NO cierra DEBT-MAKEFILE-TEST-GATE-MASKED-001 (máscara latente, viva) ni el fleco de test_detectors
  fuera de ctest — son deudas independientes, siguen abiertas.

### DEBT-GRAPH-SCHEMA-MULTISENSOR-001 — Esquema del grafo Kuzu ante múltiples sensores
**Severidad:** 🔴 P1 — integridad del grafo (pérdida silenciosa de eventos con un 2º sensor)
**Estado:** PARCIALMENTE CERRADO — abierta DAY 223 · avance medido DAY 222
**Componente:** `correlation-engine/schema/schema.cypher`,
`include/correlation_engine/cypher_builder.hpp`, `src/kuzu_graph_sink.cpp`
**Hermana de `DEBT-PARQUET-GOLD-SCHEMA-MULTISENSOR-001` — NO la sustituye.** Aquella cubre el
esquema columnar del Parquet ORO; ésta cubre **identidad y semántica de `MERGE`** en el grafo.
Esta entrada **reclama** la tercera pregunta abierta de aquella ("¿el grafo necesita trazar qué
combinación de señales produjo cada `Alert`/`NetworkFlow`?"), que es cuestión de grafo y quedó
allí por no existir esta entrada en DAY 207. *Pendiente:* añadir la línea recíproca en la
entrada del Parquet (diff aparte).

**Cerrado DAY 222:** `source_sensor` (col 1) viajaba íntegra writer → lib → reader → Parquet →
loader y **se caía al escribir el nodo**. Añadida a `Alert` y `TelemetryEvent`. **NO** a
`NetworkFlow`: identidad pura, el flujo es compartido entre sensores por diseño. RED→GREEN sobre
`test_graph_sink_loop`; `exec_row` 14→15 params; suite correlation-engine 9/9.

**🔴 BLOQUEANTE ABIERTO — colisión de `event_id`.** `event_id` es PK de `Alert`. El `event_id`
de Suricata no puede colisionar con el de aRGus: un `MERGE` machacaría el evento del otro sensor
**sin error y sin traza**. No es un hueco de diseño, es **pérdida de datos silenciosa** en cuanto
el adapter escriba la primera fila. Requiere decisión de esquema (namespacing `sensor:uid` vs
hash compuesto) ANTES de cualquier adapter. Si esa decisión resulta tener vida propia, se
promociona a `DEBT-GRAPH-EVENTID-COLLISION-001`. Relacionada: `DEBT-EVENT-ID-FACTORY-001`.

**Abierto — migración de catálogo.** `CREATE NODE TABLE IF NOT EXISTS` **NO migra catálogos Kuzu
existentes**. Una BD persistida de antes de DAY 222 no tiene `source_sensor` y necesita
recrearse. Tests y EMECAS+++ **NO lo detectan**: parten de base fresca / VM destruida. Riesgo
exclusivo de instalaciones con estado.

**Abierto — firma del bronce multi-productor.** Ver `DEBT-BRONZE-HMAC-KEY-POLICY-001` (la col 18
no es "mismos bytes" entre productores) y `DEBT-SECRETS-MANAGER-PERSISTENCE-001` (claves solo en
memoria). Firmar por adapter distribuye la clave a N productores; firmar en un colector único
rompe que el bronce sea "lo que emanó el sensor". Afecta a la cadena de custodia.

**✅ Discrepancia DIRIMIDA (DAY 224):** el 24 NO era errata. El documento de diseño
`docs/design/eslabon-1-flujo-a-avro-parquet/eslabon-1-flujo-a-avro-parquet.md` tiene la tabla
nominal completa: 0-18 bronce + 19 `flow_start_window` + 20 `seq_in_window` + 21 `flow_uid` +
**22 `ingested_at`** + **23 `temporal_anomaly`** (ambas clase E). Diseñadas 24, implementadas
22. **Faltan las cols 22 y 23** — ya cubiertas por `DEBT-CIRCUIT-TEMPORAL-ANOMALY-PARITY-001`,
que el propio documento marca como "implementación aún pendiente". No hace falta deuda nueva.

**Semántica objetivo (ya diseñada, no hay que inventarla):** dos sensores con el mismo `flow_uid`
convergen al MISMO nodo `NetworkFlow`, con un `Alert` cada uno colgando por `ALERT_ABOUT`.

**Test de cierre:** dos sensores distintos con `event_id` de generación independiente escriben
sobre el mismo `flow_uid`; el grafo conserva **DOS** `Alert` distintos, cada uno con su
`source_sensor`, colgando de **UN** solo `NetworkFlow`. El test debe fallar en RED antes del fix
de `event_id`.


---

## 🆕 Entradas DAY 224 — Inventario de Suricata + provisioning que no verifica

### DEBT-PROVISION-SED-SILENT-NOOP-001 — `sed -i` en provisioning no distingue "funcionó" de "no hizo nada"
**Severidad:** 🟡 P2 — provisioning silenciosamente incompleto
**Estado:** ABIERTO — DAY 224 (sospecha fuerte, NO confirmada contra la VM)
**Componente:** `experiments/suricata-comparative/Vagrantfile:60-62` (y auditar el resto)
El provisioning hace `sed -i 's/community-id: false/community-id: yes/' ... || sed -i '/eve-log:/a ...'`.
**`sed -i` devuelve 0 aunque no sustituya nada**, así que el `||` de respaldo NUNCA se ejecuta.
Si el patrón no casa (indentación distinta, clave comentada), la opción se queda apagada y nada
se queja. Misma familia que `DEBT-MAKEFILE-TEST-GATE-MASKED-001`.
**Evidencia (medida):** los logs de `logs/experiment/suricata-*/eve.json` (10-11 mayo, salidos de
ese banquillo) **no contienen `community_id` ni una sola vez** en las 211.136 líneas, ni al nivel
superior ni anidado. El Vagrantfile **raíz** sí hace `echo` de verificación (líneas 1180, 1267);
el del banquillo no. No confirmado contra el YAML de la VM — no se levantó, no aportaba al cierre.
**Test de cierre:** todo `sed` de provisioning que active una opción va seguido de una
verificación que falle ruidosamente si la opción no quedó puesta.

### Inventario medido de Suricata eve.json (DAY 224) — insumo para la puerta de diseño
Barrido **completo** de `logs/experiment/suricata-offline/eve.json`, 211.136 líneas:
`dns` 169.140 · `flow` 34.692 · `http` 2.810 · **`alert` 2.762** · `fileinfo` 1.120 · `smtp` 228 ·
`anomaly` 168 · `tls` 104 · `smb` 72 · `snmp` 32 · `stats` 6 · `sip` 2.
**Solo el 1,3% de los eventos son alertas.** El 98,7% es telemetría → un adapter que solo mapee
alertas tira casi todo. El adapter debe **enrutar por `event_type`** a dos tipos de nodo:
`Alert` y `TelemetryEvent`. No es un mapeo 1-a-1.
Claves presentes en el 100% de los eventos: `timestamp`, `flow_id`, `event_type`, `src_ip`,
`src_port`, `dest_ip`, `dest_port`, `proto`.
**Estos logs NO sirven como fuente del adapter** (sin `community_id`): valen para inventariar.
La fuente real es la VM `suricata` del Vagrantfile raíz, con provisión verificada.
**Cobertura de los 19 campos del bronce desde Suricata:** los ponemos nosotros (`schema_version`,
`source_sensor`, `node_id`, `authoritative_source`, `hmac_row`) · copia directa (`src_ip`,
`dest_ip`, `src_port`, `dest_port`, `proto`) · config (`community_id`) · **`flow_start_sec/nano`
NO es el `timestamp` del evento** — hay que sacarlo de `flow.start`, o el `flow_uid` diverge y
los sensores no convergen al mismo `NetworkFlow` · **sin contrapartida** (`final_classification`,
`threat_category`, `fast_detector_score`, `ml_detector_score`, `overall_threat_score`) ·
`event_id` a acuñar sin colisión (`DEBT-GRAPH-SCHEMA-MULTISENSOR-001`).

### DEBT-SNIFFER-IP-BYTE-ORDER-001 — Las IPs del camino principal del sniffer se
### serializan en orden de host, corrompiendo también el community_id

**Estado:** 🟢 ARREGLADA EN CÓDIGO (test_ip_format 6/6 + EMECAS+++) · E2E CON DATOS REALES PENDIENTE (paso 2 MITRE) · DAY 230
convergencia multi-sensor, que es el objetivo del paso 1 del plan de cierre)

**[MEDIDO] Síntoma.** Primera fila de `logs/correlation/argus-2026-07-20-094233.csv`:

    1,argus,10304186234549_254,cpp_sniffer_v33_day12,1:wKZAv8xH3F8xTZu9FJk9DGKDsGE=,
    10304,186234549,1.56.168.192,255.56.168.192,57621,57621,UDP,...

`1.56.168.192` es `192.168.56.1` con los bytes invertidos, y `255.56.168.192` es
`192.168.56.255` (broadcast host-only de VirtualBox). UDP 57621→57621 es
descubrimiento LAN de Spotify, coherente con un `.1 → .255`.

**[MEDIDO] El community_id hereda la corrupción.** Recalculado con el estándar
Corelight v1 (seed 0, proto 17):
- desde las IPs invertidas → `1:wKZAv8xH3F8xTZu9FJk9DGKDsGE=` ← **coincide con el CSV**
- desde las IPs correctas  → `1:hF8qbh3/+MvwfDC6onu0ugDlH/8=`

Luego el `community_id` que aRGus escribe en el bronce **no puede coincidir jamás**
con el que emiten Suricata y Zeek para el mismo flujo. La clave de join
multi-sensor está rota en origen.

**[MEDIDO] Causa raíz — una línea, y su arreglo ya existe 390 líneas más abajo.**

| Fichero:línea | Código | Veredicto |
|---|---|---|
| `sniffer/src/userspace/ring_consumer.cpp:844-845` | `struct in_addr src_addr = {.s_addr = event.src_ip};` | ❌ sin `htonl` — **camino principal, el que alimenta el bronce** |
| `sniffer/src/userspace/ring_consumer.cpp:1235-1236` | `src_addr.s_addr = htonl(event.src_ip);` | ✅ correcto — camino de alerta |

Ambos usan `inet_ntop` después; la única diferencia es la conversión. Como el CSV
sale invertido y procede del camino sin `htonl`, `event.src_ip` llega desde eBPF en
orden de **host**.

`compute_community_id()` NO es culpable: recibe las IPs como `std::string` ya
formateado (`community_id.cpp:31-37`) y pasó 8/8 contra el oráculo `pycommunityid`
en DAY 170. El hash y la cadena del CSV beben de la misma fuente equivocada, así
que **un solo arreglo repara las dos cosas**.

**Arreglo propuesto (no aplicado):**

    struct in_addr src_addr = {.s_addr = htonl(event.src_ip)};
    struct in_addr dst_addr = {.s_addr = htonl(event.dst_ip)};

**[PENDIENTE] Antes de aplicarlo, medir dos cosas:**
1. El sentido de `event.src_ip` en el programa eBPF (¿hay `bpf_ntohl` al rellenar
   el evento?). Toda la deducción cuelga de esto.
2. Si `sniffer/src/userspace/main_libpcap.cpp` (variante B) tiene el mismo defecto:
   el tramo leído en DAY 226 no llega a donde se fija `nf->source_ip()`. Los
   puertos sí se convierten bien con `ntohs`. Si las dos variantes discrepan,
   producen `community_id` distintos sobre el mismo tráfico.

**[MEDIDO] Por qué se ocultó 56 días — el eslabón que faltaba.** La diana
`1:IN7uqVpMWxpmuhQTowSQB2XEe0E=` se validó contra los tests unitarios de
`compute_community_id` y contra el `eve.json` de Suricata, pero **nunca contra un
CSV de bronce producido por el pipeline de aRGus**. Los tests pasan strings ya
correctos, así que el 8/8 era verde y el pipeline estaba roto a la vez.

**Definición de HECHO (no cerrar sin esto):** un test de regresión que lea una fila
real del bronce escrita por el pipeline y compare su `community_id` contra el
oráculo `pycommunityid` recalculado desde las IPs de esa misma fila. Sin ese test,
la deuda vuelve.

**Familia.** Misma que `DEBT-MAKEFILE-TEST-GATE-MASKED-001` (constructo que no
distingue "hizo" de "no hizo") y `DEBT-PROVISION-SED-SILENT-NOOP-001`: verificación
que mira el sitio equivocado.

**Referencias cruzadas.** `DEBT-ARGUSPP-COMMUNITY-ID-ARGUS-001` (cerrada en su
alcance — la función es correcta; el llamante no) ·
`DEBT-GRAPH-SCHEMA-MULTISENSOR-001` · `docs/design/multisensor-graph-identity/
puerta-diseno-multisensor.md` (D1, D2)
Añade también una línea recíproca en DEBT-ARGUSPP-COMMUNITY-ID-ARGUS-001 diciendo que su cierre cubre la función pero 
no el llamante, y que el camino a producción está bloqueado por esta deuda. 
Si no, esa entrada sigue leyéndose como "community_id resuelto".

Dos cosas de propina que van al paper, no al BACKLOG: aRGus no aporta ni una fila de ICMP (compute_community_id devuelve
nullopt para no-TCP/UDP y validate() rechaza el vacío, así que se descartan todas) mientras Suricata sí, y el event_id 
de aRGus usa un reloj monotónico de uptime, luego no es reproducible entre arranques. 
Ninguna de las dos es un bug; las dos matizan afirmaciones que el paper podría hacer de más.

### DEBT-VM-SENSOR-NO-TOOLCHAIN-001 — Las VMs de sensor no pueden compilar
### sus propios adapters

**Estado:** 🟡 ABIERTA · **Detectada:** DAY 226

**[MEDIDO]** En la VM `suricata`, `which cmake g++ pkg-config` no encuentra
ninguno de los tres; faltan `/usr/include/nlohmann/json.hpp` y
`/usr/include/openssl/hmac.h`. La VM se provisiona solo para ejecutar Suricata.

**Consecuencia.** `suricata-adapter/` no se puede construir donde vive su fuente
de datos. Aplicable por igual a `zeek` y `wazuh` cuando se creen.

**Arreglo.** Bloque `ADAPTER_TOOLCHAIN` compartido en el Vagrantfile raíz, con
verificacion por invocacion. Hoy se aplico a mano en la VM `suricata`: hasta que
esté en el Vagrantfile, un `vagrant destroy` lo pierde.

**Familia.** `DEBT-PROVISION-SED-SILENT-NOOP-001` y la deuda del restart de
Suricata: provisioning que no verifica el resultado real.

## DEBT-EVENT-ID-COLLISION-001 — el event_id de aRGus colisiona bajo carga
- **Severidad:** P2 (data-quality; NO afecta a la correlación, que va por community_id)
- **Medido (DAY 233):** 2.625 filas de bronce de aRGus (ventana nmap -A) →
  solo 1.522 nodos TelemetryEvent en Kuzu. El MERGE del evento es por event_id
  y funde los que colisionan.
- **Causa:** event_id = to_string(timestamp) + "_" + to_string(src_ip ^ dst_ip)
  (ring_consumer.cpp:854-855). Bajo un scan, muchos flujos comparten el mismo
  segundo de timestamp Y el mismo XOR de IPs (mismo par src/dst, distinto puerto)
  → mismo event_id.
- **Impacto:** subcontaje de observaciones por sensor; puede fundir dos alertas
  distintas del mismo par en un nodo. No corrompe el join (community_id es la clave).
- **Arreglo candidato:** incluir el puerto (o un discriminador de flujo) en el
  event_id. El event_id de Suricata (base64(BLAKE2b) determinista) NO colisiona así;
  converger hacia ese estilo.

## DEBT-FLOWUID-WINDOW-BUCKET-001 — window sin bucketizar infla nodos y aristas
- **Severidad:** P2 (cardinalidad; la correlación es válida pero sobre-representada)
- **Medido (DAY 233):** 44 community_id corroborados cross-sensor → 253 aristas
  CORRELATES_FLOW. El factor ~6× es porque cada sensor materializa una misma
  conversación como varios NetworkFlow.
- **Causa:** flow_uid = hash(node_id ‖ community_id ‖ flow_start_window ‖ seq),
  con window_micros = sec*1e6 + nanos/1e3 — precisión de MICROSEGUNDO, sin el
  floor(flow_start_epoch/N) que manda ADR-052 §3.1.4 (default 60s) + seq_in_window
  (hoy siempre 0, DEBT-FLOWUID-SEQ-COLLISION-001).
- **Impacto:** una conversación única = N nodos; el self-join los empareja todos.
  El recuento "por community_id" (44) es el honesto; el "por arista" (253) está inflado.
- **Arreglo candidato:** bucketing de §3.1.4 + seq_in_window transportado. LIGADO a
  DEBT-FLOWSTART-CLOCK-DOMAIN-001 y a node_id por-sensor (§3.1.2): arreglar el reloj
  sin dar node_id propio a cada sensor fundiría los nodos cross-sensor. Orden:
  node_id-distinto y bucket JUNTOS, nunca el reloj solo.

## DEBT-DOWNSTREAM-TO-GRAPH-NOT-AUTOMATED-001 — el camino telemetría→grafo es 100% manual
- **Severidad:** P1 (bloquea el criterio de cierre: "todos los datos generables por Makefile")
- **Medido (DAY 233):** el recorrido completo del dato adversarial al grafo se
  ejecutó a mano, comando a comando: disparo MITRE (nmap -A desde client) →
  suricata-adapter (eve.json→bronce) → bronze_to_gold_converter ×2 (aRGus y
  Suricata, CSV→avro→parquet) → parquet_to_kuzu_loader ×2 (misma BD) →
  poblador CORRELATES_FLOW (kuzu_query) → consultas de verificación.
- **Contraste:** el pipeline de RUNTIME (sniffer→ml-detector→firewall) SÍ está
  automatizado en pipeline-start; el downstream offline NO tiene ninguna tarea.
- **Impacto:** el resultado central del paper (44 flujos corroborados cross-sensor)
  hoy NO es reproducible por un tercero desde el repo — es anecdótico hasta que
  exista el target.
- **Arreglo (trabajo de DAY 234):** dos tareas y solo dos deben bastar —
  `pipeline-start` (levanta TODO, incluso exporta la clave del bronce al entorno)
  y `mitre-start` (dispara el ataque y arrastra adapters→converters→loaders→
  poblador→consultas). Registrar como criterio: cero comandos manuales entre
  "stack arriba" y "aristas cross-sensor en el grafo".
- **Nota:** el disparo MITRE se dejó manual A PROPÓSITO en DAY 233 porque el
  objetivo era AVERIGUAR qué técnica hace reaccionar a cada sensor (medido:
  nmap -A sí, nmap -sS no, hydra no llega a atacar por ssh key-only). Esa
  incógnita ya está resuelta → mitre-start puede fijar nmap -A como disparo canónico.

## DEBT-HMAC-KEY-INSECURE-TRANSPORT-001 — la clave de cifrado se sirve por GET HTTP en claro
- **Severidad:** P1 de seguridad (JAMÁS debe llegar a producción)
- **Medido (DAY 233):** el converter offline necesita ARGUS_BRONZE_HMAC_KEY_HEX y
  hay que sacarla a mano con `curl -s http://localhost:2379/secrets/ml-detector`
  → la clave HMAC de 64 hex viaja en TEXTO PLANO por un GET sin TLS ni auth. El
  ml-detector la obtiene por el mismo mecanismo (get_hmac_key → http::get al REST
  del etcd-server), no por Vault directo.
- **Agujero:** clave de cifrado expuesta en claro sobre la red, sin TLS, sin
  autenticación, accesible por cualquiera que alcance :2379. Tolerable SOLO en
  fase de construcción del laboratorio.
- **Doble fuente de verdad (DEBT-BRONZE-KEY-PROVISIONING-001, relacionada):** el
  firmante (ml-detector) está integrado con el almacén; el converter offline lee
  del entorno y NADIE lo cableó al almacén → por eso la extracción manual.
- **Arreglo (declarado explícitamente como NO-NUESTRO):** los componentes Y el
  converter deben ir DIRECTOS a Vault usando sus capacidades nativas (auth por
  token/AppRole, TLS, leases, secretos dinámicos), eliminando el REST plano
  intermedio. Es una de las PRIMERAS cosas a afrontar por quien mantenga el
  pipeline, junto con la creación de los modelos del ml-detector y el fast-path.

## 🆕 Entradas DAY 234 — mitre-start reproducible: hallazgos de la primera corrida E2E

### DEBT-MITRE-SURICATA-EVE-NOT-WINDOWED-001 — el adapter de Suricata en mitre-start lee el eve.json entero, no la ventana del ataque
**Severidad:** 🟢 P3 — polución de censo en stack caliente; NO corrompe el titular; neutralizada por el baseline destroy→up
**Estado:** ABIERTO — DAY 234 (medido: 2 corridas dejaron 113 alertas donde un ataque da ~48–65)
**Componente:** `scripts/mitre_start.sh` (paso del suricata-adapter) + `suricata-adapter` (lee la entrada completa)

La mitad aRGus se recorta por `mtime>T0` (solo el ataque de este run), pero el adapter de Suricata relee el `eve.json` acumulado → en stack caliente arrastra las alertas de runs anteriores (la corrida que murió en la línea 48 dejó su `nmap -A` en el eve.json sin consumir). Medido DAY 234: suricata=113 eventos en el grafo vs ~48 de un solo ataque; la tasa de corroboración baja (14/103) por denominador contaminado, aunque el titular (14 flujos, DISTINCT community_id cross-sensor) es correcto. Bajo `destroy -f && up` el eve.json nace vacío y desaparece. Fix opcional de hardening: windowear la lectura del adapter a T0, simétrico con argus. Decidir al promover mitre-start a tarea EMECAS+++.

### DEBT-EVENT-ID-COLLISION-001 — el event_id de aRGus colisiona bajo carga de scan y puede tragarse una corroboración del grafo
**Severidad:** 🟡 P2 — data-quality; en el peor caso reduce el titular cross-sensor sin avisar
**Estado:** ABIERTO — DAY 234 (medido DAY 233 y 234)
**Componente:** `ml-detector` (acuñación del event_id del bronce de aRGus) → PK de `TelemetryEvent`

El esquema `timestamp_(src^dst)` colisiona bajo scan: muchas filas del mismo segundo con el mismo XOR de IPs comparten event_id. Medido: DAY 233 argus 2625 bronce → 1522 TelemetryEvent; DAY 234 2414 → 1326. No afecta la CORRELACIÓN (va por community_id), pero el MERGE por PK conserva una sola fila; si dos colisionantes traen community_id distintos, **puede borrar del grafo un cid que sí está en el bronce**. Relación honesta: `titular_grafo ≤ intersección_grep`, nunca al revés. DAY 234 salió `14 == 14` (ninguna perdida en este run), no garantizado. Cuando el gate auto-verify de mitre-start vea `grafo < grep`, NO es bug de consulta: es esta colisión → WARN + log (dato de paper), no abort.

### DEBT-DATASETS-FETCH-NOT-AUTOMATED-001 — la reproducibilidad de los targets de eval exige descarga manual de datasets
**Severidad:** 🟡 P2 — rompe "reproducibilidad = propiedad del repo" para la ruta de eval ML del paper
**Estado:** ABIERTO — DAY 234
**Componente:** (sin target) — futuro `make fetch-datasets`

El baseline reproducible es `destroy -f && up` desde cero. `mitre-start` NO necesita datasets (genera su tráfico con `nmap -A` en vivo), pero los targets que respaldan los números de ML del paper (transferencia CICIDS2017→Neris 0.0001, PROBE 0, comparación de 3 paradigmas) consumen CTU-13 Neris y CICIDS2017, hoy en `/vagrant/datasets/` a mano. Para que "reproducible = un comando" cubra la ruta de eval hace falta `fetch-datasets` (descarga desde las URLs canónicas de Stratosphere IPS / UNB + verificación de checksum). Separado de mitre-start; solo la ruta de eval depende de él.

## 🆕 Entradas DAY 235

### DEBT-DOWNSTREAM-INGESTION-NOT-ORCHESTRATED-001
Severidad: 🟠 P2 · Abierto DAY 235
El camino aguas abajo (adapters de sensor → bronce → oro/Parquet → Kuzu → grafo) se
invoca A MANO, binario a binario (así se corrió el zeek_adapter en DAY 235). Falta un
COMPONENTE que corra full-time y unifique/gestione la ingesta de todos los componentes
aguas abajo hasta el grafo — responsable de que el grafo se mantenga actualizado y de que
los datos lleguen al futuro dashboard. Compatible con la decisión DAY 222 (sin switches en
JSON, grafo data-driven): es plano de CONTROL (mantiene el flujo corriendo), no de datos.
Pendiente: diseño (¿demonio? ¿watcher inotify como el correlation-engine, o scheduler?
¿qué dispara cada etapa?) y su puerta de Consejo.

### DEBT-ZEEK-ADAPTER-CONFIG-SURICATA-RESIDUE-001
Severidad: 🟢 P3 · Abierto DAY 235
zeek-adapter/config/zeek_adapter.json (generado por el scaffold) tiene input_path
apuntando a logs/day225-zeek-neris/eve.json — resto de Suricata y path inexistente. El
binario lo ignora si recibe la entrada por arg2, pero el default es incorrecto. Corregir a
la fuente Zeek (conn.log) antes del uso automatizado. Primera tarea de DAY 236.

### DEBT-ZEEK-PROTO-CASE-001
Severidad: 🟢 P3 · Abierto DAY 235 (decisión de diseño abierta)
Zeek emite proto en minúsculas (tcp/udp/icmp); Suricata lo dio en mayúsculas (TCP). No
afecta a la convergencia (protocol NO entra en flow_uid), pero la propiedad `protocol` del
nodo NetworkFlow podría oscilar entre sensores según el orden de escritura del MERGE. El
bronce de DAY 235 ya lleva minúsculas. Decidir normalización (¿uppercase canónico en todos
los adapters? ¿el grafo normaliza?) antes de que se fije en más bronce.

### DEBT-SCAFFOLD-GUIDANCE-SURICATA-CENTRIC-001
Severidad: 🔵 P4 · Abierto DAY 235
tools/scaffold_adapter.py genera un to_row.hpp con firmas SURICATA-shaped (parse_iso8601,
make_event_id de 4 args, to_row de 2 args) y una guía de pasos manuales que asume JSON/
eve.json/event_type. Para sensores TSV (Zeek) no aplica: hubo que reescribir
to_row.hpp/.cpp/test y adaptar main.cpp. Genericizar el molde y los pasos manuales para que
el andamiaje no arrastre supuestos de Suricata.

# 🆕 Entradas DAY 236 — para docs/BACKLOG.md

## ✅ RESUELTAS
- **DEBT-ZEEK-ADAPTER-CONFIG-SURICATA-RESIDUE-001 (P3)** — RESUELTA en `1eca3ca0`.
  `config/zeek_adapter.json` corregido: `input_path` → `/vagrant/logs/day235-zeek-neris/conn.log`
  (era `logs/day225-zeek-neris/eve.json`, resto Suricata inexistente); `node_id` se mantiene
  `cpp_sniffer_v33_day12` (D2, comparte punto de observación con aRGus); `hmac_key_env` es el
  NOMBRE de la variable de entorno, no su valor (el binario hace `getenv(nombre)`).

## 🆕 NUEVAS
- **DEBT-MITRE-ZEEK-CONN-NOT-WINDOWED-001 (P3)** — análogo de
  DEBT-MITRE-SURICATA-EVE-NOT-WINDOWED-001. Cuando Zeek entre en `mitre-start`, su `conn.log`
  acumulará conexiones entre corridas igual que el `eve.json`. El adapter necesita filtrar a
  `mtime>T0` o cada run arrastra el tráfico del anterior. El baseline `destroy -f && up` lo
  neutraliza (nace vacío) → es hardening para correr en caliente, NO bloqueo del MVP.
- **DEBT-FLOWUID-INVARIANT-DOC-DRIFT-001 (P4)** — el invariante escrito
  "flow_uid = hash(node_id ‖ community_id), sin tiempo (Opción B)" NO coincide con el código.
  `compute_flow_uid` (flow_uid.hpp:53) hashea con BLAKE2b
  `encode_flow_input(node_id, community_id, flow_start_window, seq_in_window)` — el window Y el
  seq SÍ entran en la preimagen (medido DAY 236: 17 call sites, todas 3-arg, incl.
  bronze_to_gold_converter.cpp:174). La deriva es BENIGNA para el mecanismo (el modelo cross-sensor
  de DAY 232 se apoya justamente en que el window separe los nodos de sensores con distinto reloj),
  pero es una afirmación falsa en docs/paper. Corregir el invariante para que refleje el código.

## 🔁 RECORDATORIOS (abiertas — elevar visibilidad para DAY 237)
- **DEBT-DOWNSTREAM-INGESTION-NOT-ORCHESTRATED-001 (P2)** — REFORZADA. El tramo bronce→oro→Kuzu de
  Zeek se corrió A MANO, binario a binario (adapter → converter → loader → kuzu_query). Falta el
  orquestador full-time. `mitre-start` es el candidato natural a absorber esta orquestación.
- **DEBT-ZEEK-PROTO-CASE-001 (P3, decisión abierta)** — Zeek escribe `proto` en minúsculas (`tcp`);
  Suricata en mayúsculas (`TCP`). Irrelevante para flow_uid, pero cuando ambos escriban al MISMO
  `NetworkFlow` en la BD compartida de mitre-start, la propiedad `protocol` del nodo puede oscilar
  según el orden de escritura (`ON CREATE SET`: gana el primero). Decidir antes del cross-sensor:
  normalizar a un caso, o documentar que `protocol` es "sensor-first".
- **DEBT-SCAFFOLD-GUIDANCE-SURICATA-CENTRIC-001 (P4)** — la guía embebida del scaffold asume
  JSON/nlohmann; no aplica a sensores TSV. Relevante al generar el adapter de Wazuh.

## 📊 HALLAZGO PARA EL PAPER (no es deuda)
- Censo del grafo de Zeek: **31.735 TelemetryEvent → 31.735 NetworkFlow (1:1, cero colapso)**,
  frente a Suricata **2.870 alertas → 775 NetworkFlow**. El ratio evento/flujo es propiedad de la
  granularidad de la fuente (stream de alertas agrupa varias por conexión; resumen de conexiones da
  una fila por conexión), no del diseño. El reuso de community_id (~16,7% en el Neris, DAY 225) NO
  desaparece: el window lo desambigua en flujos distintos → aflora en `CORRELATES_FLOW` (correlación
  por community_id), no en la identidad del nodo. flow_uid de la fila diana verificado bit a bit
  contra el recompute del converter (fontanería converter→loader→sink cuadra al bit).

## 🆕 Entradas DAY 237 — Zeek en mitre-start (los tres sensores en un grafo)

Contexto: `make mitre-start` corre ahora los TRES sensores (aRGus + Suricata + Zeek) de punta a
punta a una BD Kuzu compartida, cero comandos manuales. Zeek entra vía zeekctl LIVE sobre eth1
(intnet). Titular honesto medido: **44 flujos corroborados por los tres sensores** (estable con
DAY 233); **1089** = acuerdo de community_id implementación-independiente aRGus↔Zeek (validación del
estándar, no "detección corroborada").

### Resueltas / neutralizadas
- ✅ **DEBT-MITRE-ZEEK-CONN-NOT-WINDOWED-001 (P3)** — NEUTRALIZADA por el `zeekctl deploy` fresco en
  mitre-start: el deploy hace stop+start interno → el conn.log del spool nace vacío ~T0 → windowing
  por construcción. Queda como hardening OPCIONAL (para correr en caliente sin `destroy -f && up`),
  NO bloqueo. Medido DAY 237.

### Nuevas
- 🆕 **DEBT-ZEEK-WEBSOCKETS-MISSING-001 (P4)** — la VM `zeek` no tiene el módulo Python `websockets`
  → zeekctl arranca con warning y sus comandos `print` / `netstats` quedan no-funcionales
  (introspección en vivo del nodo: contadores de paquetes, drops de captura). NO afecta a la captura
  (conn.log se escribe igual, medido: 1126 filas) ni al pipeline. Impacto: el día que haya que
  verificar que Zeek no dropea paquetes durante un escaneo, `netstats` es la herramienta y hoy está
  muerta. Arreglo: añadir `websockets>=11.0` al provisioning de zeek (o al bloque ADAPTER_TOOLCHAIN).

### Reconfirmadas / reforzadas
- **DEBT-EVENT-ID-COLLISION-001 (P2)** — reconfirmada DAY 237: aRGus 2554 filas de bronce → solo 1466
  TelemetryEvent (~1088 colapsados por `timestamp_(src^dst)` bajo carga de scan). NO afecta el titular
  (la correlación va por community_id) pero pierde nodos de aRGus. Data-quality.
- **DEBT-MITRE-SURICATA-EVE-NOT-WINDOWED-001 (P3)** — reconfirmada: en caliente el eve.json acumulado
  (162 alertas con residuo pre-T0) infla el CENSO de nodos de Suricata, pero NO el titular — las
  alertas pre-T0 no tienen pareja windowed en aRGus/Zeek (que solo ven la ventana del ataque), así que
  no corroboran (medido DAY 237: 44 corroborados de 162). Mismo hardening que el windowing de Zeek.
- **DEBT-DOWNSTREAM-INGESTION-NOT-ORCHESTRATED-001 (P2)** — reducida, NO cerrada: mitre-start ya
  automatiza los TRES sensores E2E, pero sigue siendo un one-shot (dispara → mide → termina), no el
  orquestador full-time / plano de control continuo que mantendría el grafo vivo para el dashboard.
- **DEBT-FLOWUID-INVARIANT-DOC-DRIFT-001 (P4)** — abierta: el invariante "flow_uid sin tiempo, Opción B"
  de docs/prompt/paper NO coincide con el código (flow_uid.hpp:53 hashea `flow_start_window`). Corregir
  la documentación al código, no al revés.
- **DEBT-ZEEK-PROTO-CASE-001 (P3)** — abierta: proto en minúsculas (Zeek) vs mayúsculas (Suricata). No
  medido DAY 237 si la propiedad `protocol` del nodo osciló en el grafo compartido; decidir antes de
  pulir el cross-sensor para el paper.

### Notas para EMECAS+++ (cuando estén los 4 sensores, en rama feat/zeek-to-graph)
- Promoción de `mitre-start` a tarea de EMECAS+++: test de aceptación `destroy -f && up` desde cero
  (baseline limpio → censos limpios de un solo ataque, sin residuo) + gate auto-verify con la relación
  honesta `titular_grafo ≤ intersección_grep` (`>` = bug de consulta, rojo; `<` = colisión event_id,
  WARN+log NO abort; `==` verde). NO clavarlo como igualdad estricta.
- Decisión DAY 237: probar la nueva versión de EMECAS+++ en la rama de trabajo ANTES de mergear a main.

# BACKLOG — sección DAY 238 (añadir a docs/BACKLOG.md)

> Wazuh integrado en el laboratorio como dominio de HOST (no de red). Manager + 4 agentes
> enrolados; instalación de agentes codificada en el Vagrantfile. Rama `feat/zeek-to-graph`,
> commit `d31173ea`.

## Resumen de lo HECHO y medido (DAY 238)
- Reencuadre confirmado contra fichero: **Wazuh es host-domain**, no un 4º sensor de red. El
  provisioning instala `wazuh-manager` puro; `alerts.json` = eventos de host (FIM, SCA cis_debian12,
  rootcheck, syscollector, PAM, journald); `community_id` = 0 sobre 520 eventos. Va a su propio grafo /
  su propia BD Kuzu. Reconfirma DEBT-HOST-DOMAIN-CONTRACT-001 y la decisión DAY 225. Es la mitad
  EDR/host del híbrido (ADR-046); el pipeline NDR de red quedó cerrado en DAY 237 con 3 sensores.
- Manager `wazuh` (4.14.7) + CUATRO agentes enrolados y Active: `001 defender · 002 client ·
  003 suricata · 005 zeek`. Canal agente→manager confirmado E2E (alerts.json sube en vivo).
- Vagrantfile: constante `WAZUH_AGENT_INSTALL` + provision `wazuh-agent` en las 4 VMs de agente
  (dpkg del `.deb` cacheado en `/vagrant`, nombre por `env AGENT_NAME`, manager excluido). `ruby -c` /
  `vagrant validate` OK. Instalación reproducible PROBADA (`destroy&up zeek` completó desde provisioning).
- Herramientas nuevas: `tools/add_wazuh_agents.py` (inserta agentes en Vagrantfile) y
  `tools/fix_authd_force.py` (política force del manager). Ambas ancladas/idempotentes/con backup.

## Deudas NUEVAS (DAY 238)

### DEBT-WAZUH-DEB-NOT-IN-REPO-001 (P1)
El Vagrantfile referencia `provisioning/wazuh/wazuh-agent_4.14.7-1_amd64.deb`, pero el `.deb` está
**gitignored / sin commitear** (no salió en el `git status` del cierre; el commit `d31173ea` solo
metió Vagrantfile + los 2 scripts). El `.deb` vive en el disco de Alonso vía carpeta sincronizada, así
que funciona LOCAL, pero en un clon limpio la guarda del provision `wazuh-agent` hace `exit 1` y el
agente no se instala → "reproducible en mi máquina", justo lo que la batalla A venía a evitar.
Resolver: opción (i) `git add -f provisioning/wazuh/*.deb` (binario en git, versión clavada,
reproducible desde clon; recomendada) o (ii) descarga-una-vez desde una VM con internet con guarda
`[ -f ] ||`. Hermano de la deuda de datasets (pcap Neris, sin resolver desde DAY 234): el patrón que se
elija aquí sirve para ambos. BLOQUEA el cierre honesto de A.

### DEBT-WAZUH-AUTHD-FORCE-NOT-PROVISIONED-001 — ✅ RESUELTA (DAY 239)
**Estado:** RESUELTA. La política `<force>` del authd del manager (reemplazar-siempre) se
codificó en el provisioning como provision `authd-force` en el bloque `wazuh` del Vagrantfile
(tras `adapter-toolchain`): corre `tools/fix_authd_force.py` + `systemctl restart wazuh-manager`
+ verificación fail-loud del marcador `<disconnected_time enabled="no">0` en `ossec.conf`.
  **Evidencia (medida, no supuesta):**
- `destroy&up wazuh` desde cero → provision verde (`=== authd-force OK ===`); un manager nace
  con `force` codificada, sin pasos manuales.
- Prueba de enroll: manager fresco → `manage_agents -l` = `ID 001, Name zeek` (enroll limpio en
  registro vacío). Re-imaging con manager VIVO y zeek ya registrado (el escenario que en DAY 238
  rebotaba con `Duplicate agent name: zeek`) → 2ª `destroy -f zeek && up zeek` SIN error,
  `manage_agents -l` = un solo `ID 002, Name zeek` (`force` reemplazó el registro viejo).
  **Commit:** `48fa558f` (feat/zeek-to-graph). Cierra la batalla A.
  **Lección anexa:** no sondear liveness de daemons con `wazuh-control status` bajo `set -o pipefail`
  (sale exit≠0 por daemons opcionales caídos → falso negativo aunque el grep case). La v1/v2 del
  provision cayeron por esto; la v3 verifica solo el marcador en la config y deja la prueba de authd
  al enroll E2E.

### DEBT-WAZUH-AUTHD-NO-PASSWORD-001 (P3)
El enrollment del manager es SIN contraseña (`authd.pass` ausente) → cualquier host del intnet puede
enrolarse, y todos los agentes salen `IP: any`. Aceptable en laboratorio; misma familia "dev, no
producción" que la toy key HMAC y el `curl` inseguro al etcd. Material honesto para la sección de
despliegue Wazuh del paper. Se restringe con una `authd.pass` en el manager.

### DEBT-WAZUH-AGENT-INSTALL-ORDER-001 (P3)
En un `destroy&up`-desde-cero, el manager `wazuh` (autostart:false) debe estar ARRIBA antes que los
agentes para que el enroll no falle por manager ausente. El orden de bring-up no lo garantiza el
Vagrantfile (es manual/script). Relevante para la promoción de `mitre-start` a EMECAS+++ con los
sensores (decisión DAY 234): el gate tendrá que orquestar el orden manager→agentes.

## Deudas relacionadas ya existentes (no duplicar)
- **DEBT-HOST-DOMAIN-CONTRACT-001** — contrato `host_domain_v1` (Wazuh) separado de `correlation_v1`.
  Reconfirmada por medida DAY 238: Wazuh es host-domain, su grafo/BD propios. Es el trabajo del paso 2
  (adapter `alerts.json` → `host_domain_v1` → BD Kuzu propia).
- **DEBT-DATASET-PROVISIONING-001** (o equivalente registrado DAY 234) — descarga reproducible de
  blobs grandes en un `up` limpio. DEBT-WAZUH-DEB-NOT-IN-REPO-001 es el mismo patrón; resolver juntos.

# BACKLOG.md — delta DAY 241 (pegar en las secciones correspondientes, NO reescribir el fichero)

## Marcar HECHO / actualizar

- **Paso 2 del cierre (contrato host_domain_v1)** — el diseño se cerró DAY 240; la **Pieza 0
  (biblioteca `libs/host-domain-v1/`) queda CERRADA DAY 241**: lib de serialización del contrato
  bronce host, verde en la VM `defender` y colgada de `test-libs`/`clean-libs`. Golden byte-idéntico
  contra referencia Python (`tests/ref/host_domain_v1_ref.py`), sin oráculo C++. Queda la Pieza 1
  (`wazuh-adapter/`) para llevar el dato al bronce.

## Deudas NUEVAS a registrar

- **DEBT-HOST-DOMAIN-VALIDATE-V1-MINIMAL-001** (P3) — `validate()` de `host_domain_v1` v1 solo exige el
  invariante fundamental (`host_id` no vacío) + newline-guard heredado. Guards DIFERIDOS a un commit de
  contrato posterior, cuando se mida la necesidad: `rule_id` no vacío, rango de `rule_level`, formato de
  `event_id` (`wz1:`+base64). Mismo patrón de diferido que el guard D-D de `correlation_v1` (col 17).

- **DEBT-HOST-DOMAIN-P2-LOG-ROTATION-001** (P2) — el `wazuh-adapter` (Pieza 1) necesita watermark por
  `(inode, offset)`: `alerts.json` es live y rota; un offset a secas se rompe en la rotación. Para el
  camino reproducible del paper (`destroy&up`) lee el fichero fresco entero.

- **DEBT-HOST-DOMAIN-P1-FIM-SCA-ROOTCHECK-001** (P2) — FIM/syscheck/rootcheck/SCA no aparecen en el
  baseline (auth/sesión). Se provocan con técnica MITRE host-touching en `mitre-start` (paso 3); ahí se
  mide su forma de `data` y se amplían las comunes/columnas del contrato. Sin esto, el grafo host solo
  muestra higiene de auth, no "Wazuh cazó el ataque".

- **DEBT-HOST-DOMAIN-EMECAS-INTEGRATION-001** (P1, gate pre-merge) — EMECAS+++ aún NO se ha corrido con
  la sub-línea host. La lib ya entra por `test-libs`; falta correr el gate completo
  (`destroy→up→bootstrap→test-all`) con host y verlo verde antes del merge a main de `feat/zeek-to-graph`.

## Decisiones a documentar (no son deudas)

- **D-HOST-5** — en `host_domain_v1` se aplica `csv_string` a TODAS las columnas string (no-op salvo
  coma/comilla/newline) y `rule_level` va como entero crudo. Diverge a propósito del reparto crudo
  0,1,5,6,9,10 de `correlation_v1` (que era fidelidad byte a un oráculo que en host NO existe). Los
  campos JSON-celda llevan coma/comilla por construcción → obligan al quoting.

- **Clave HMAC del ledger host = COMPARTIDA con la red** (`ARGUS_BRONZE_HMAC_KEY_HEX`). Decisión por
  sencillez (demo, no producción): reutiliza el env var ya cableado en `mitre-start`, cero piezas nuevas.
  El aislamiento de una clave propia es preocupación de producción, deprioritizada a propósito.

# BACKLOG — delta DAY 242

> Bloque para MERGEAR en `BACKLOG.md` (no reemplaza el fichero). Actualiza el estado del
> circuito host y registra las deudas nuevas/vigentes tras cerrar la Pieza 1.

## Cierre host — progreso del circuito (bronce → oro → Kuzu, BD propia)

- ✅ **Pieza 0 — `libs/host-domain-v1/`** (DAY 241, commit `d1374c40`)
  Biblioteca del contrato bronce `host_domain_v1`: Row de 34 cols, `serialize()`/HMAC-SHA256
  (col 33), `mint_event_id` (BLAKE2b `wz1:`), `encode_string_list`, `validate`. Golden contra
  referencia Python (`host_domain_v1_ref.py`). Verde en `defender`, dentro de `test-libs`.
- ✅ **Pieza 1 — `wazuh-adapter/`** (DAY 242)
  `alerts.json` → parseo → `mint_event_id`(línea cruda) → `HostDomainV1Row` → `serialize()` →
  bronce host_domain_v1 CSV sellado, y para. `to_row` verificado byte-a-byte C++⟷Python sobre 6
  líneas reales del snapshot day240. **`make wazuh-adapter-test` en la VM `wazuh` = 2/2 Passed**
  (`host_domain_v1_golden` + `wazuh_adapter_to_row`). Buzón: `/vagrant/logs/host-domain`.
- ⏳ **Pieza 2** — host bronce → **oro Parquet** (`host_domain_v1`, 34 cols). El
  `bronze_to_gold_converter` de red es `correlation_v1`-específico → host necesita su equivalente.
- ⏳ **Pieza 3** — host oro → **Kuzu, SU PROPIA BD** (nodos Host/HostEvent/Rule/MitreTechnique,
  +Control P4). NUNCA el `$KUZU` de red.
- ⏳ **Bronce REAL** (siguiente batalla, DAY 243) — `destroy&up` + adapter sobre `alerts.json` vivo,
  clave HMAC compartida real → primeras filas host firmadas nacidas de provisioning.
- ⏳ **Reproducibilidad** — cablear el adapter host en el camino `destroy&up` (equivalente host de
  `mitre-start`).
- ⏳ **Gate** — EMECAS+++ con host verde en `feat/zeek-to-graph` → merge a main.

## Deudas host (registradas)

- **DEBT-HOST-DOMAIN-P2** — `alerts.json` es LIVE y rota; watermark por `(inode, offset)` sin
  implementar. Hoy se lee el fichero fresco entero (camino reproducible del paper). Pieza posterior.
- **DEBT-HOST-DOMAIN-P1** — FIM/SCA/rootcheck NO observados en el arranque; se provocan con técnica
  MITRE host-touching en `mitre-start` (paso 3). Sin eso, el grafo host solo muestra higiene de auth,
  no "Wazuh cazó el ataque".
- **DEBT-HOST-DOMAIN-EMECAS-INTEGRATION-001** — EMECAS+++ aún NO modificado/corrido con host; gate
  obligatorio antes del merge a main.
- **Guards diferidos `validate` v1 (host)** — `rule_id` no vacío, rango de `rule_level`, formato de
  `event_id` (`wz1:`+base64). A un commit de contrato posterior, cuando se mida la necesidad.
- **host-domain-v1-test self-build** — opcional quitar el prereq `: host-domain-v1-build` del target
  ahora que `wazuh-adapter-build` es el consumidor real (análogo ml-detector↔correlation-v1). No urge.
- **P4 — nodos Control/cumplimiento** — implementar o diferir; el mapeo (pci_dss/gdpr/hipaa/
  nist_800_53/tsc/gpg13) YA se captura en el bronce host. Útil para el encuadre hospitalario.

## Deudas vivas de antes (recordatorio)

- **DEBT-WAZUH-AGENT-INSTALL-ORDER-001** — en `destroy&up` desde cero, el manager (`wazuh`,
  autostart:false) debe estar ARRIBA antes que los agentes o el enroll falla; el orden no lo
  garantiza el Vagrantfile.
- **authd abierto** (enrollment sin contraseña) → restringir con `authd.pass`. Familia "dev, no
  producción", P2/P3.
- **DEBT-SNIFFER-IP-BYTE-ORDER-001** (lado red) — sigue registrada; no afecta al circuito host.

### DEBT-HOST-ADAPTER-ALERTS-PERMS-001  [PROGRAMADA DAY 244]
El wazuh-adapter corre como usuario `vagrant`, pero `/var/ossec/logs/alerts/alerts.json`
es 640 wazuh:wazuh → Permission denied. Fix PROBADO a mano (DAY 243): `usermod -aG wazuh
vagrant` (traversal+lectura del grupo confirmados en /var/ossec, logs, logs/alerts). FALTA
cablearlo al provision `wazuh` del Vagrantfile, con dependencia de `install-wazuh` (crea el
grupo wazuh). Incluir crear el buzón `/vagrant/logs/host-domain` en ese mismo provision.
Cierre = destroy&up desde CERO que produzca bronce host SIN un solo paso manual de permisos.

### DEBT-HOST-PIEZA-2-GOLD-001
host bronce → oro AVRO+Parquet host_domain_v1 (34 cols). El bronze_to_gold_converter de red
es correlation_v1-específico (19 cols) → host necesita su propio converter.

### DEBT-HOST-PIEZA-3-KUZU-001
host oro → Kuzu en SU PROPIA BD (esquema host_domain_v1: Host/HostEvent/Rule/MitreTechnique,
+Control opcional). NUNCA el $KUZU de red.

### DEBT-ADAPTER-AUTOMATION-DOWNSTREAM-001
Cada adapter con un main que ESCANEA una carpeta de CSVs → avro/parquet → inserta/actualiza
en su grafo, automático; trae la clave HMAC al inicio. HOY: REST HTTP en plano a etcd-server
(aceptable dev, "muy mal" prod). FUTURO: vault-client por HTTPS contra vault-server (clave
provisionada por Jenkins). Fallo-duro si falta la clave (para ejecución, no warning silencioso).
Rotación: mantener las 2 últimas claves (solape). etcd-client queda solo para liveness.

### DEBT-MITRE-START-WAZUH-REACT-001
mitre-start debe hacer REACCIONAR a Wazuh (host-touching → FIM/SCA/rastro). Hoy TOY_KEY;
objetivo = cada componente va directo a etcd con la clave real, sin TOY_KEY. Gate previo al PR
a main: EMECAS+++ con host verde en feat/zeek-to-graph.

### DEBT-WAZUH-AGENT-IN-EACH-PROVISION-001
Instalar el wazuh-agent en el provision del Vagrantfile de cada componente (no a mano).


- DEBT-HOST-ADAPTER-ALERTS-PERMS-001 → CERRADA DAY 244. Provision host-adapter-perms
  en el bloque wazuh del Vagrantfile (usermod + mkdir + verificacion por estado real).
  destroy&up en frio -> bronce host REAL sin pasos manuales. Commit <hash>.
- DEBT-HOST-PIEZA-2-GOLD-001 → CERRADA DAY 244. host-engine/ (converter bronce CSV -> oro
  Parquet, isla). Puerta HMAC C++ 533/533 (2a impl independiente), oro releible verificado.
  Commit    95e1e3db..487b4e79  feat/zeek-to-graph -> feat/zeek-to-graph.

## DAY 245

CIERRA:
- DEBT-HOST-PIEZA-3-KUZU-001 — ✅ CERRADA. Grafo host oro Parquet → Kuzu, isla en host-engine
  (schema host_domain_v1.cypher + host_parquet_to_kuzu_loader + host_row + test). Medido en la
  BD: Host=1, HostEvent=533, Rule=14, MitreTechnique=3; T1548.003 dedup desde 5402+5403; 5715
  → T1078+T1021 con Lateral Movement. Loader con self-mkdir (cierra fragilidad DAY 228).

NUEVAS (afloradas al construir Pieza 3):
- DEBT-HOST-LOADER-CYPHER-INTERPOLATION-001 (P2) — el loader construye Cypher por interpolación
  de strings con escape (cy()), no prepared statements. Suficiente para Wazuh v1; frágil ante
  full_log adversarial. Endurecer con prepared statements como el sink de red.
- DEBT-HOST-LOADER-SCHEMA-VALIDATION-001 (P2) — el loader lee las columnas del oro por índice
  posicional (enum Col) sin validar el schema del Parquet. Un reorden del converter Pieza 2
  desalinearía en silencio. Misma familia que la fragilidad del loader de red. Validar
  nombres/tipos al abrir.
- DEBT-PIPELINE-STATUS-LOGFILES-001 (P3) — enriquecer `pipeline-status` para que liste los
  ficheros de log actuales de cada componente (tail rápido).

REFINA:
- DEBT-ADAPTER-AUTOMATION-DOWNSTREAM-001 — el primer corte de etcd-client en los adapters se
  ADELANTA a pre-main (antes: migración de secretos post-merge). Adapters en pipeline-start +
  visibles en pipeline-status.
### DEBT-ENV-BOOTSTRAP-NOT-REPRODUCIBLE-001 (P2)
pipeline-start ya no arrastra pipeline-clean/pipeline-build (se quitó para evitar rebuilds).
Consecuencia DAY 246: entorno recién despertado no es reproducible sin `bootstrap` manual —
faltaban libcorrelation_v1.so (test-all + ml-detector caídos) y los tools de mitre-start.
4 tropiezos el mismo día. Fix: bootstrap como parte de pipeline-build, o declarar/forzar el
prerequisito. emecas NO se afecta (bootstrapea de por sí).

### DEBT-MITRE-START-GUARDS-SENSOR-001 (P3)
Los converters de suricata (l.59) y zeek (l.66) en mitre_start.sh no tienen el guard
`grep -q "descartadas: 0" || die` que aRGus (sección 3) sí tiene → un descarte HMAC silencioso
pasaría inadvertido. Paridad pendiente. Código medido DAY 246.

### DEBT-TEST-ALL-NOT-STANDALONE-001 (P3)
test-all asume que bootstrap instaló libcorrelation_v1.so (correlation-v1-test solo hace ctest,
no install). `make test-all` a pelo peta en correlation-engine-build. Medido DAY 246.

### DEBT-TEST-INTEG-SIGN-ABORT-001 (P3)
test_integ_sign aborta con `terminate called without an active exception` (en vez de SKIP limpio)
cuando el plugin .so es symlink colgante, y su exit!=0 NO propaga al make. Medido DAY 246.

### DEBT-SIGN-PLUGINS-ON-BUILD-001 (P3)
libplugin_xgboost.so quedó sin .sig tras un rebuild → Check 2/8 de test-provision-1 bloquea el
arranque en modo producción hasta `make sign-plugins` manual. Los plugins deberían firmarse al
construirse. Medido DAY 246.

### DEBT-HMAC-KEY-INSECURE-TRANSPORT-001 — ACTUALIZACIÓN DAY 246
(A) cerró el teatro de la toy key: los 3 productores de red firman con la clave HMAC real de
etcd. PERO el transporte sigue HTTP plano (curl a :2379). Sin cambio: sigue P1. El fix correcto
(HTTPS/Vault) es post-main.

### DEBT-HOST-DOMAIN-EMECAS-INTEGRATION-001 — RESUELTA (DAY 247)
host-engine (converter+loader+test_host_row) enganchado a test-all (Makefile:1236) y verde
dentro de emecas+++ from-scratch (2h01m). Provisioning de defender confirmado con arrow/parquet/
openssl/kuzu para compilar el engine sin instalar nada. Bloqueador del PR: eliminado.

### DEBT-MITRE-START-GUARDS-SENSOR-001 — RESUELTA (DAY 247)
Converters suricata (l.59) y zeek (l.66) ahora con guard `grep -q "descartadas: 0" || die`,
paridad con aRGus. Commit f2e606e5.

### DEBT-HMAC-KEY-INSECURE-TRANSPORT-001 (P1) — DIFERIDA post-0.0.1
(A) cerró el teatro de la toy key: los 3 sensores de red firman con la clave HMAC REAL de etcd
(head 0450d862, 0 descartes). PERO el transporte sigue HTTP plano (curl a :2379). Fix correcto:
Vault HTTPS/auth/leases. Feature diferida conscientemente; documentada en el PR y el paper.

### DEBT-ENV-BOOTSTRAP-NOT-REPRODUCIBLE-001 (P2) — DIFERIDA
pipeline-start ya no arrastra pipeline-clean/pipeline-build → entorno no reproducible sin bootstrap
manual. Mordió 4× el DAY 246 (test-all, ml-detector, tools de mitre-start). emecas NO se afecta
(bootstrapea de por sí). Fix: bootstrap como parte de pipeline-build, o declarar/forzar el prereq.

### DEBT-TEST-ALL-NOT-STANDALONE-001 (P3) · DEBT-TEST-INTEG-SIGN-ABORT-001 (P3) · DEBT-SIGN-PLUGINS-ON-BUILD-001 (P3)
Fricciones de entorno caliente (DAY 246), NO fragilidad del gate — emecas from-scratch las resuelve.
test-all asume bootstrap; test_integ_sign aborta (terminate) en vez de skip y no propaga exit!=0;
xgboost pide sign-plugins manual tras rebuild. Menores, diferidas.

### FEATURES DIFERIDAS post-pre-release-0.0.1 (roadmap "avanzar el pipeline")
Vault productivo · rotación de claves real · fault-injection real · transporte HMAC seguro ·
DEBT-ADAPTER-AUTOMATION-DOWNSTREAM-001 (B: adapter autónomo) · DEBT-MITRE-START-WAZUH-REACT-001.
No bloquean el pre-release; un pre-release espera tener deudas nombradas.

## DAY 248 — deudas afloradas por la herramienta de datasets (correlacionadas con PROMPT DAY 249)

DEBT-OVERALL-SCORE-LITERAL-001
overall_threat_score = 0.75 CONSTANTE en los 1089 eventos MALICIOUS (medido dataset-modeA-20260803-064544).
El "score continuo" de la clase maliciosa es un flag binario disfrazado: no permite ordenar por severidad.
Fix: o el fast path emite un score real, o se documenta como binario. Tarea: FASE FIX / honestidad del paper.

DEBT-DATASET-DRIVER-CONTRACT-001
El contrato entre el traffic driver (mitre_start.sh) y el harness downstream es IMPLÍCITO: el driver debe
dejar el bronce en la ruta esperada, con node_id correcto y clave HMAC del store vivo. Para que drivers
alternativos (CTU replay; el de los alumnos de Andrés) se integren, hay que NOMBRAR el contrato.
Tarea: DAY 249 (ctu-start localiza el seam) + sección del paper "la generación de datasets es función del driver".

DEBT-DATASET-AUTHSOURCE-POLYMORPHIC-001
authoritative_source cambia de vocabulario por sensor: argus = arbitraje de detectores
(DETECTOR_SOURCE_ML_PRIORITY / _DIVERGENCE); suricata/zeek = el nombre del sensor. No es bug (es procedencia
honesta) pero un consumidor lo tratará como categórica uniforme y errará. Tarea: documentar en la data card del dataset.

DEBT-FLOWSTART-CLOCK-DOMAIN-001 (REFINADA DAY 248)
Medido: flow_start_sec=0 ⟺ EXACTAMENTE los eventos MALICIOUS/fast-alert (1089/1089). La ruta benigna
RAW_CAPTURE trae timestamp real. La deuda del reloj está LOCALIZADA 100% en la ruta fast-alert, no dispersa.
Reencuadre §0 reproducibilidad (reloj→epoch) sigue vigente; ahora con el sitio exacto.

## 🆕 Entradas DAY 249

- DEBT-DATASET-DRIVER-CONTRACT-001 (P2) [ACTUALIZADA] — el seam driver↔harness de
  mitre_start.sh es UNA línea (la de tráfico); contrato escribible ("poner tráfico en la
  subred que aRGus vigila entre T0 y T0+drenaje; downstream agnóstico"). DOS drivers
  demostrados (nmap, CTU tcpreplay). Falta: enforcement/validación del contrato para el 3º.
- DEBT-CTU-REPLAY-GSO-DROP-001 (P3) — 2630/323154 frames Neris (0.81%) son super-frames
  GSO/TSO no replayables en Ethernet (EMSGSIZE), deterministas. Declarar en data card.
  Limpieza opc.: pre-filtrar con `tcpdump -r in -w out 'less 1515'`. NO --mtu-trunc (corrompe).
- DEBT-DATASET-LAB-BACKGROUND-IN-WINDOW-001 (P3) — la ventana mtime>T0 recoge fondo de lab
  (argus 120/8.8%, zeek 18, suricata 0). Propiedad por-lente. Filtrar a 147.32 o dejar que el
  join contra labels lo auto-limpie.
- DEBT-DATASET-XSENSOR-TELEMETRY-ONLY-001 (P2) — el titular cross-sensor cuenta solo
  TelemetryEvent → Alert de argus fuera; el 217 es co-visibilidad, no detección corroborada.
- DEBT-PIPELINE-STATUS-ALL-VMS-001 (P3) — pipeline-status muestre TODAS las VMs; quitar
  rag-security/rag-ingester.
- DEBT-PIPELINE-START-DISABLE-RAG-001 (P3) — desactivar rag-security/rag-ingester del arranque
  de pipeline-start (ahorro de recursos; NO deprecar).
- DEBT-PIPELINE-START-BINARY-GUARD-001 (P2) — pipeline-start compruebe binarios compilados y
  los compile si faltan (hoy asume y fracasa; onboarding / "yo dentro de un año").
<!-- ============================================================= -->
<!-- DAY 250 — join bias-vs-ground-truth + automatización Makefile -->
<!-- Append a docs/BACKLOG.md. BACKLOG↔PROMPT trazables.           -->
<!-- ============================================================= -->

### DAY 250 — deudas nuevas (correlacionadas con tarea)

- **DEBT-BIAS-DENOMINATOR-LENS-OBSERVABLE-001** — El denominador del `bias-report`
  (flujos botnet contra los que se mide el recall/visibilidad de cada lente) es
  *lens-observable*: son los flujos botnet vistos por ≥1 lente. Un flujo botnet que
  NINGUNA lente capturó no deja fila y por tanto no cuenta → el recall real de cada
  lente podría ser menor. El denominador VERDADERO exige extraer las 5-tuplas botnet
  directamente del pcap replayado.
  - *Tarea correlacionada:* `bias-denominator-true` (futuro) — `tshark -r <neris.pcap>`
    → set de 5-tuplas → intersección con las labels botnet del binetflow = denominador
    independiente de las lentes. NO bloqueante del número actual; refina el caveat.
  - *Estado:* ABIERTA, diferida. Declarar el caveat en la data card mientras tanto.

- **DEBT-BIAS-KEY-5TUPLE-AMBIGUITY-001** — 2 de las 14358 5-tuplas casadas (0.014%)
  aparecen en el binetflow a la vez con label Botnet Y con label clean (Background/Normal),
  ambas sobre el host infectado 147.32.84.165. El join las cuenta como botnet ("botnet si
  cualquiera"). Es solape del propio etiquetado manual del CTU, no un fallo del join.
  - *Tarea correlacionada:* ninguna (magnitud despreciable). Declarar como límite del
    ground-truth en la data card / sección del paper.
  - *Estado:* ACEPTADA-Y-DECLARADA.

- **DEBT-BIAS-FASTPATH-LAB-FP-UNMEASURED-001** — El fast-path de argus disparó MALICIOUS
  también sobre ~51 flujos de fondo de lab (sin-label: no son botnet ni CTU). Como el
  tráfico de lab no está etiquetado, esos falsos positivos reales NO se miden contra las
  labels del CTU → la `precision=1.000` del bias-report es contra el ground-truth del CTU,
  NO absoluta. Relacionada con DEBT-DATASET-LAB-BACKGROUND-IN-WINDOW-001.
  - *Tarea correlacionada:* al redactar el paper, declarar la precision como condicional
    al ground-truth CTU; el FP absoluto exigiría etiquetar el fondo de lab (fuera de alcance).
  - *Estado:* ABIERTA (documental), no bloqueante.

### DAY 250 — deuda actualizada

- **DEBT-DATASETS-FETCH-NOT-AUTOMATED-001** *(ACTUALIZADA)* — La mitad de LABELS queda
  CERRADA: `scripts/fetch_neris_labels.sh` + target `make fetch-neris-labels` descargan y
  verifican (sha256 pineado) el binetflow del MCFP, gemelo de `fetch_neris.sh`. Con el pcap
  ya pineado (DAY 249) y las labels ahora, ambos ficheros CTU son reproducibles desde
  `vagrant destroy -f && up`. Falta menor: `bias-report` NO cuelga de `fetch-neris-labels`
  como prerequisito (decisión: mantener bias-report independiente del host/VMs; el guard del
  script avisa si el binetflow falta). Revisar si se prefiere la garantía dura.
  - *Estado:* CTU (pcap+labels) CERRADA para reproducibilidad. Queda la política de
    acoplamiento como decisión abierta menor.
### DAY 251 — denominador verdadero y autopsia del hueco lens-observable

- **DEBT-REPLAY-OFFLINE-VS-WIRE-FIDELITY-001** — El denominador "verdadero" del pcap
  OFFLINE (14255 5-tuplas botnet) sobre-cuenta respecto al cable replayado. 67 flujos
  (0.47%) presentes en el pcap NO aparecen en el conn.log crudo de zeek ni en el bronce
  de argus (dos pilas de captura independientes, eth1/eth2) → no llegan al cable
  replayado. Consistente con los 2630 frames GSO EMSGSIZE (0.81%). El denominador
  operativo es el lens-observable (14188); el "verdadero" es cota superior. → Declarar
  como límite de fidelidad de replay en la data card del paper. Correlaciona con:
  target `bias-denominator-true` del Makefile.
- **DEBT-BIAS-DENOMINATOR-LENS-OBSERVABLE-001** — CERRADA/ACTUALIZADA. Medida por
  `bias_denominator_true.py` + `autopsy_67.py`: el hueco lens-observable NO era ceguera
  del banco sino fidelidad de replay (ver DEBT-REPLAY-OFFLINE-VS-WIRE-FIDELITY-001).
## DAY 252 — paper v25 a arXiv (sesgo por-lente + denominador verdadero)

### Cerradas
- **DEBT-BIAS-DENOMINATOR-LENS-OBSERVABLE-001** — CERRADA. Denominador verdadero
  medido (14255, cota superior del pcap offline) vs operativo (14188 lens-observable).
  `make bias-denominator-true`.
- **DEBT-PAPER-BIAS-SECTION-001** — CERRADA. Subsección `sec:eval:bias` en main.tex con
  tab:denominators + tab:perlens + 5 caveats + los 67. Cada figura tras un `make`. Paper v25 en arXiv.
- **DEBT-BIAS-REPORT-GRANULARITY-UNCOMMANDED-001** — CERRADA. La granularidad por-lente y el
  split fast/ml de argus (caveats 2-4) salían de awks manuales de DAY 250; ahora los emite
  `join_bias_labels.py` extendido → `make bias-report`.

### Nuevas (no bloqueantes del cierre)
- **DEBT-REPLAY-OFFLINE-VS-WIRE-FIDELITY-001** — el denominador true del pcap offline
  sobre-cuenta vs el cable; 67 flujos (0.47%) no llegan, medido en 2 pilas de captura.
  Declarado como cota superior en el paper. No se ataca; es límite del dataset ajeno de 2011.
- **DEBT-README-STALE-DAY191-001** (P1, batalla DAY 253) — README ancla en DAY ~191-211,
  se contradice la fecha, afirma F1/Recall sin el subconjunto conductual, es diario y no
  puerta. Reescritura total (opción B: poda Vía Appia + histórico a CHANGELOG/docs/HITOS.md).

### Diferidas sin cambios
DEBT-BIAS-KEY-5TUPLE-AMBIGUITY-001 (0.014%, declarada) · DEBT-BIAS-FASTPATH-LAB-FP-UNMEASURED-001 ·
DEBT-EVENT-ID-COLLISION-001 · DEBT-CTU-REPLAY-GSO-DROP-001 · DEBT-DATASET-DRIVER-CONTRACT-001 ·
DEBT-HMAC-KEY-INSECURE-TRANSPORT-001 · DEBT-PIPELINE-START-DISABLE-RAG-001 /
-BINARY-GUARD-001 / -STATUS-ALL-VMS-001 / -STATUS-LOGFILES-001 (overhaul pipeline-start/status).

<!-- ============================================================= -->
## DAY 257 — cierre DEUDA-DDOS-REPRO-PIN (rama diag/ml-heads)
<!-- ============================================================= -->

> Contexto: línea de i+d+i en `diag/ml-heads` (NO main; main protegida), ataca la
> P0 de clasificación (hermana host: DEBT-RANSOMWARE-ML-HEAD-INERT-001). El skew
> train/serve por geo quedó reparado DAY 255+ (contrato del detector a 9 features
> sin `geographical_concentration`; commits 2c9f3fbf/9090cedb/b179faa0/d3874f68), y
> la propiedad de reproducibilidad del artefacto DDoS cerrada DAY 256 (commit
> 882fcaf9: target `ddos-regen` + censo `census_ddos_splits.py` + MANIFEST). Aviso
> honesto vigente para el paper: esto prueba el MÉTODO de reparación del skew (Fase
> 1), NO promete detector DDoS útil sobre Neris (Betas sintéticas; accuracy 1.0 =
> sintético). Detector útil = Fase 2 (features reales + labels Neris).

### DEBT-DDOS-REPRO-PIN — Entorno numérico del crank in-VM sin pinnear
**Severidad:** 🟡 P1 — reproducibilidad del artefacto del paper (el asterisco del claim)
**Estado:** ✅ CERRADA — DAY 257 (commit 7d8ba303, en origin/diag/ml-heads)
**Componente:** `Vagrantfile` (provisioning de defender) + `ml-training/requirements-ddos-pinned.txt`

El provisioning de defender instalaba las deps numéricas del crank DDoS con
`pip3 install pandas scikit-learn` SIN `==` (Vagrantfile:440), y numpy entraba
transitivo sin fijar -> un `vagrant up` futuro traería otras versiones y otro sha del
`.hpp`. El `make ddos-regen` de DAY 256 reproducía `56f0c5ae...` byte a byte DENTRO
de la VM caliente, pero el claim "reproducible desde cero" quedaba sin medir.

**Arreglo (Camino B, medido):** fichero `requirements-ddos-pinned.txt` con el closure
de 8 versiones del `/usr/bin/python3` que produjo el sha (numpy==2.4.6,
scikit-learn==1.9.0, pandas==3.0.5, scipy==1.17.1, joblib==1.5.3,
threadpoolctl==3.6.0, python-dateutil==2.9.0.post0, pytz==2022.7.1). El provisioning
reemplaza el `pip install` sin `==` por `pip3 install -r requirements-ddos-pinned.txt`
con hard-fail y SIN fallback apt (los `python3-pandas`/`python3-sklearn` del repo
producirían otro entorno -> otro sha). NO se toca `ml-training/requirements.txt`
(pide numpy<2.0.0 para el mundo onnx/matplotlib; medido que NO gobierna el intérprete
del crank).

**Medida que zanja (HECHO, no supuesto):** `vagrant destroy -f defender && vagrant up
defender` desde VM limpia -> freeze idéntico 8/8 -> `make ddos-regen` reprodujo
`56f0c5ae8640...cf9bc68` byte a byte (Puerta 3 verde; censo GO: geo=0, 9 features,
240 nodos internos / 340 hojas / 580 total). El asterisco "reproducible en mi VM
caliente" CAE -> reproducible from-scratch.

**Caveat honesto que queda (declararlo, no esconderlo):** el pin fija las 8 versiones
pip, NO la imagen del box ni el minor del intérprete ni la estabilidad de los wheels
de PyPI. Ese residuo es supply-chain estándar; el CENSO de splits (geo=0 / 9 features
/ 240-340) es el invariante PORTABLE que sobrevive aunque el sha drifte por esa vía.
Claim del paper = sha bit-exacto anclado a box+fecha + censo como invariante portable.

**Test de cierre:** ✅ cumplido — from-scratch reproduce el sha y el censo; el
`.gitignore` mantiene los `.pkl`/dataset fuera (regenerables por comando, garantía del
manifiesto).

### DEBT-DDOS-HPP-COPIA-DUPLICADA — Dos copias del ddos_trees_inline.hpp que pueden divergir en silencio
**Severidad:** 🟢 P2 — footgun de mantenimiento
**Estado:** ✅ CERRADA — DAY 257 (commit b921ff04): copia huérfana de scripts/ eliminada (git rm), .gitignore sella re-tracking, ddos-regen verde tras el borrado. Fuente única = ml-detector/include.
**Componente:** `ml-training/scripts/ddos_detection/ddos_trees_inline.hpp` (copia de la
manivela) + `ml-detector/include/ml_defender/ddos_trees_inline.hpp` (canónica que
consume el detector)

Hoy ambas son byte-idénticas (`56f0c5ae`), pero la Puerta 3 de `ddos-regen.sh` solo
diffea la de `ml-detector/`. Un cambio futuro que regenere solo una dejaría la otra
rancia sin que el gate lo note. Resolver: eliminar la duplicación (la de `scripts/`
es la que la manivela produce en su working dir) O ampliar el diff de la Puerta 3 a
ambas rutas. OJO: el `.hpp` de `scripts/` SÍ está trackeado -> no `rm` a ciegas.
**Test de cierre:** el gate falla si las dos copias divergen, o solo existe una copia
trackeada.
**Estimación:** 0.5 sesión.

### DEBT-INTERNAL-HPP-COPIA-DUPLICADA — Copia obsoleta del internal_trees_inline.hpp fuera de la fuente única
**Severidad:** 🟢 P2 — footgun de mantenimiento
**Estado:** ✅ CERRADA — DAY 258 (commits 20b176dd + 7f0403e5): copia de scripts/ eliminada (git rm), .gitignore sella re-tracking. Fuente única = ml-detector/include.
**Componente:** `ml-training/scripts/internal_traffic/internal_trees_inline.hpp` (copia de la
manivela) + `ml-detector/include/ml_defender/internal_trees_inline.hpp` (canónica que
consume el detector)

Mismo patrón que DEBT-DDOS-HPP-COPIA-DUPLICADA. La copia de `scripts/` divergía de la
canónica (`diff -q` difiere) y no la consumía nada vivo: `internal_detector.cpp:3` incluye
solo la de `ml-detector/include/ml_defender/`; las referencias a la de scripts/ eran el
`print()` de ejemplo de `GenerateInternalCPPForest.py`, docs, y un `model_verification_report`
fechado. La manivela `GenerateInternalCPPForest.py` sigue VIVA — se retira su salida local
trackeada, no el generador. A diferencia del DDoS, esta cabeza NO tiene `*-regen.sh` con
gate de diff; la garantía anti-divergencia es el `.gitignore`, no un test de gate.
**Test de cierre:** `git ls-files ml-training/scripts/internal_traffic/internal_trees_inline.hpp`
= vacío, y la ruta está en `.gitignore`.
**Estimación:** ya cerrada.

### DEBT-TRAFFIC-HPP-COPIA-DUPLICADA — Copia obsoleta del traffic_trees_inline.hpp fuera de la fuente única
**Severidad:** 🟢 P2 — footgun de mantenimiento
**Estado:** ✅ CERRADA — DAY 258 (commits 20b176dd + 7f0403e5): copia de scripts/ eliminada (git rm), .gitignore sella re-tracking. Fuente única = ml-detector/include.
**Componente:** `ml-training/scripts/external_traffic/traffic_trees_inline.hpp` (copia de la
manivela) + `ml-detector/include/ml_defender/traffic_trees_inline.hpp` (canónica que
consume el detector)

Mismo patrón que DEBT-DDOS-HPP-COPIA-DUPLICADA. La copia de `scripts/` divergía de la
canónica (`diff -q` difiere) y no la consumía nada vivo: `traffic_detector.cpp:3` incluye
solo la de `ml-detector/include/ml_defender/`; las referencias a la de scripts/ eran el
`print()` de ejemplo de `GenerateTrafficCPPForest.py`, docs, y un `model_verification_report`
fechado. La manivela `GenerateTrafficCPPForest.py` sigue VIVA — se retira su salida local
trackeada, no el generador. A diferencia del DDoS, esta cabeza NO tiene `*-regen.sh` con
gate de diff; la garantía anti-divergencia es el `.gitignore`, no un test de gate.
**Test de cierre:** `git ls-files ml-training/scripts/external_traffic/traffic_trees_inline.hpp`
= vacío, y la ruta está en `.gitignore`.
**Estimación:** ya cerrada.

### DEBT-DDOS-DOCS-STALE-10FEAT — Docs de ml-training/scripts apuntan a la era 10-features
**Severidad:** 🔵 P3 — higiene documental, sin impacto en código
**Estado:** ✅ CERRADA — DAY 258 (commit c0a9d9aa): retirados los 4 docs que contenían los hits (no corregidos, eliminados); test grep = 0. Ver DEBT-ML-DEAD-GENERATORS-RETIRED.
**Componente:** `ml-training/scripts/README.md`, `ml-training/scripts/INSTRUCCIONES_CLAUDE_INTEGRACION.md`,
`ml-training/scripts/documentation/TECHNICAL_INTEGRATION_GUIDE.md`,
`ml-training/scripts/ddos_detection/generate_ddos_inline.py` (muñón muerto)

Medido DAY 257 (`git grep ddos_trees_inline -- 'ml-training/**'`): varios docs y guías
describen el `.hpp` con datos de la era vieja de 10 features — "612 nodos" (hoy 580),
`#include "ddos_trees_inline.hpp"`, y `cp`/rutas a `ml-detector/src/` (la copia real
que consume el detector vive en `ml-detector/include/ml_defender/`). El muñón muerto
`generate_ddos_inline.py` escribe a `/vagrant/ml-detector/src/ddos_trees_inline.hpp`
(ruta que ya no es la canónica). Nada de esto afecta al pipeline (la manivela es
`ddos-regen.sh` -> `GenerateDDOSCPPForest.py`, y el detector incluye la ruta de
`include/`), pero engaña a quien herede el repo. Alinear los docs a: 580 nodos, 9
features (sin geo), fuente única `ml-detector/include/ml_defender/ddos_trees_inline.hpp`,
manivela = `make ddos-regen`. Considerar borrar o marcar como muerto el
`generate_ddos_inline.py` en el mismo barrido (ya anotado como muñón en DAY 255).
**Test de cierre:** `git grep -n "612 nodos\|ml-detector/src/ddos_trees_inline" -- 'ml-training/**'`
= 0 (o solo notas históricas explícitas).
**Estimación:** 0.5 sesión (barrido documental).

### DEBT-ML-DEAD-GENERATORS-RETIRED — Subsistema de generación de cabezas obsoleto, retirado
**Severidad:** 🟢 P2 — higiene de pipeline, retira armas que disparan torcido
**Estado:** ✅ CERRADA — DAY 258 (commit 008b2d17): git rm de 4 ficheros (−400 líneas).
**Componente:** `ml-training/scripts/generate_all_models.py` (orquestador),
`ml-training/scripts/ddos_detection/generate_ddos_inline.py`,
`ml-training/scripts/external_traffic/generate_traffic_cpp_forest.py`,
`ml-training/scripts/ransomware/extract_full_forest.py`
Medido DAY 258 (`git grep` sobre Makefile/Vagrantfile/ml-training/ml-detector): subsistema
desconectado del árbol vivo, ningún caller externo (ni build, ni Vagrant, ni la manivela
canónica `make ddos-regen`). Los generadores producen cabezas con skew medido — el DDoS
demostrado DAY 255-257; las demás son la misma familia rota. `generate_internal_inline.py`
era un fantasma: invocado en la tabla del orquestador, inexistente en el repo (el
orquestador petaría al correrlo). `generate_ddos_inline.py` era un muñón a medio construir
("Implementar lógica similar a extract_full_forest.py"). Retirados para dejar la cabeza
limpia: Fase 2 reconstruye sobre el extractor real, sin generador zombie compitiendo por
ser la manivela. NO arregla ninguna cabeza — despeja el terreno.
**Hilos vivos que este corte destapa (NO resueltos):**
- Copias `.hpp` duplicadas en `internal_traffic/` y `external_traffic/`: CERRADAS DAY 258
  (DEBT-INTERNAL-HPP-COPIA-DUPLICADA, DEBT-TRAFFIC-HPP-COPIA-DUPLICADA; commits 20b176dd +
  .gitignore 7f0403e5). Mismo patrón y resolución que DEBT-DDOS-HPP-COPIA-DUPLICADA.
- DEBT-DDOS-DOCS-STALE-10FEAT sigue ABIERTA; este commit borró 2 hits del muñón (líneas
  src/ de generate_ddos_inline.py) pero NO cierra la deuda documental.
- Hermana viva: DEBT-RANSOMWARE-ML-HEAD-INERT-001.
  **Test de cierre:** ya cerrada — `git ls-files ml-training/scripts/generate_all_models.py` = vacío.
  **Estimación:** 0 (hecha).

### DEBT-GATE-BARE-CTEST-PASSES-UNCONFIGURED-001 · P3 · acuñada DAY260

**Síntoma:** un componente cuyo build no está configurado pasa el gate en verde. rag-security es el caso medido: `ctest -N` da 0 tests, y al quitar la máscara `||` de test-components (DEBT-MAKEFILE-TEST-GATE-MASKED-001) no se cae, porque bare ctest en la versión de la VM devuelve exit=0 cuando no hay tests configurados.

**Causa raíz:** ctest 3.25 no distingue "cero tests reales" de "el build nunca corrió configure". Ambos casos → exit=0 → verde trivial. El gate no puede diferenciar un componente sin cobertura de uno sin construir.

**Fix conocido:** `ctest --no-tests=error` (introducido en CMake 3.26) convierte "cero tests" en fallo explícito, cerrando el hueco.

**Bloqueante:** la VM tiene CMake 3.25; el mínimo del repo es 3.20. Aplicar `--no-tests=error` exige subir el mínimo del repo a ≥3.26 (o al menos la toolchain de la VM). Esperar a ese bump antes de tocar el gate — hacerlo ahora rompería el build en cualquier entorno <3.26.

**Correlación:** enlazar con la tarea de PROMPT que ejecute el bump de CMake (BACKLOG↔PROMPT).


### DEBT-DDOS-GEO-DEADCODE — geo write-only-dead tras deprecar el RAG

**Síntoma:** `geographical_concentration` (campo 8 de `DDoSFeatures`) se produce en
`ml_defender_features.cpp:34` y hoy solo la consumen los caminos de enriquecimiento
(`csv_event_writer.cpp:405` col 83; `rag_logger`). La cabeza DDoS NO la consume desde
DAY255: `ring_consumer:1462` y el modelo de 9 la omiten por nombre.

**Causa:** decisión correcta de DAY255 (`PLAN-reparacion-cabezas-ml.md:48`, desacoplar
entrada-de-modelo de enriquecimiento). Geo se conservó como enriquecimiento post-mortem.
Deprecado el artefacto RAG, pierde su último consumidor → write-only-dead en todo el árbol.

**Fix:** borrado coordinado en un movimiento — productor `ml_defender_features.cpp:34` +
`extract_ddos_geographical_concentration`; `reserved 8;` en `network_security.proto` (NO
reutilizar el tag); col 83 de `csv_event_writer` (verificar si la deprecación se la lleva);
fixtures `test_csv_feature_extraction`, `test_rag_logger_artifact_save` y el `0.5f` de
`test_proto3_embedded_serialization`. Árbitro: compilador + tests de serialización.

**Bloqueante:** deprecación del artefacto RAG (evento externo, sin ejecutar). Ortogonal a
la cabeza DDoS — ni Fase 1 ni Fase 2. No tocar antes: geo sigue viva mientras exista col 83.

## DAY281 — Cabeza DDoS: qué mide de verdad `traffic_escalation_rate`

Punto 1 del plan DAY280 CERRADO (fórmula serve leída y verificada contra el log al decimal).
Todo cruce por `seq` de `[VICTIM-WINDOW]` o por la línea `Flow:`; nunca por hora.

### Nuevas (P0 de la cabeza DDoS)

- **DEBT-DDOS-HEAD-ESCALATION-TRAIN-SERVE-SEMANTICS-001 (P0)** — misma etiqueta, otra magnitud.
  - Train (`SyntheticDDOSGenerator.py:28,59,68,98`): "tasa de crecimiento" sintética.
    Normal N(0,05; 0,02); ataque lognormal(1,2; 0,3) / (0,8; 0,3) / (0,6; 0,3) (medianas ≈ 3,3 / 2,2 / 1,8).
  - Serve (`ml-detector/src/feature_extractor.cpp`, `extract_level2_ddos_features`, índice [7]):
    `flow_bytes_per_second / 1e6`. Verificado: 46,314 pps × 482 B = 22 323 B/s → 0,0223 (log: 0,022).
  - Es el rasgo de mayor importancia del bosque (0,33, DAY255). Mismo patrón que geo (DAY255), peor:
    no es un centinela, es otra magnitud.

- **DEBT-DDOS-HEAD-SCALED-THRESHOLDS-RAW-INPUT-001 (P0)** — `GenerateDDOSCPPForest.py`
  (`normalize_thresholds`, L11-30, L269-270) pasa cada umbral por el `MinMaxScaler` de train; el
  ml-detector compara esos umbrales con valores CRUDOS sin escalar. Afecta a los 9 rasgos.
  - Rasgo 7 (escalation): 64 splits, 0,0038–0,0134, mediana 0,0059 ⇒ frontera efectiva en serve =
    **3,8–13,4 KB/s de caudal por flujo**. `tree_1`: `escalation <= 0.0057` con hojas puras 0/1 = el
    "solape ~0,006" de DAY280.
  - Rasgo 8 (saturation): 37 splits, 0,166–0,471; serve ≈ 0,001 ⇒ siempre rama "normal" (muerto).
  - `ddos_scaler.pkl` no está trackeado (solo en el sandbox de la manivela).
  - Herramienta: `scripts/d281_hpp_thr.sh [IDX]`.

- **DEBT-DDOS-HEAD-CONSTANT-FEATURES-001** — en el extractor del ml-detector:
  `disp = normalize(1,0,10) = 0,1` (constante) y `protocol = (1.0 > 5) ? 1 : 0 = 0` (constante).
  La cabeza trabaja con 7 rasgos efectivos. Los constantes NO son neutros: fijan la ruta
  (`tree_0` raíz `protocol_anomaly_score <= 0,306` → siempre izquierda).

- **DEBT-DDOS-DUAL-SERVE-DEFINITIONS-001** — dos definiciones serve de los 9 rasgos con el mismo nombre:
  (a) sniffer `ddos_embedded` (`ml_defender_features.cpp:35-36`, fórmulas con aggregator), consumida
  solo por el detector propio del sniffer (`ring_consumer.cpp:1480-1496`); (b) ml-detector
  `extract_level2_ddos_features(nf)` desde campos genéricos de flujo, que es LO QUE COME EL BOSQUE
  (`zmq_handler.cpp:581-605`, verificado: `Features{...}` se construye desde `ddos_features_vec`).
  **CORRIGE conclusiones previas:**
  - DAY261-263 "productor y consumidor leen por nombre del proto": falso para el consumidor ML.
  - DAY272 "disp clavada en 0,100 por el cap de 10 000 del aggregator": es `normalize(1,0,10)` hardcodeado.
  - Grieta B (`source_ip_dispersion` con `log2(uniq+1)/log2(ev+2)`) trabajó sobre la definición (a),
    que la cabeza ML no consume.

- **DEBT-DDOS-HEAD-MIXED-SCOPE-VECTOR-001** — dentro del MISMO vector conviven alcances:
  escalation usa el flujo acumulado; saturation y symmetry usan `total_forward_packets` (=1).
  Evento `12514083606146_51`: `Packets: 1`, `Duration 0,410 s`, `Flow Packets/s 46,31` (≈19 pkts),
  `Fwd IAT Min 8,4 s`. Amplía DEBT-FLOW-COUNTS-SCOPE-MISMATCH-001.

- **DEBT-DDOS-HEAD-SCORES-FAST-ALERTS-001** — los fast-alert (vector vacío) pasan por la cabeza de
  flujo: 4 703 de 6 361 eventos del mini flood (74 %), todos `class=0`; con vector 0 un fast-alert
  sacó `ddos_prob = 0,4717` (a un paso del umbral).
  DECIDIDO DAY281 (Alonso): el fast-alert se CONSERVA en el sniffer (señal de capa 1 propia), pero
  deja de evaluarse con cabezas de flujo y entra en la fusión como una puntuación más. Implementación
  en la rama nueva (paso 4 del orden acordado en el prompt DAY282).

### Orden acordado para la rama nueva (DAY281)

1. Observabilidad: todas las puntuaciones por cabeza en el log del ml-detector.
2. Contrato único de rasgos DDoS train/serve. Preferencia: calcularlos en el SNIFFER (ml-detector
   sobrecargado), condicionada a un inventario medido de factibilidad. Sin MinMaxScaler.
3. Reentrenar y medir importancias; decidir entonces qué rasgos sobran.
4. Fast-alert fuera de las cabezas de flujo, como entrada propia a la fusión.
5. Fusión y firewall obedeciendo `final_decision`.

- **DEBT-ML-DETECTOR-EVENT-PER-PACKET-001** — ≈ 1 evento por paquete de ingreso en un único flujo TCP
  (121 eventos / ~120 KB; 3 005 / ~3 MB). Un flujo legítimo = miles de alarmas. Orden de magnitud
  (totales parciales).

### Cambios de estado

- DEBT-FAST-ALERT-EMPTY-FEATURES-001 → CONFIRMADA: fast-alert = `Packets: 0`, 23 rasgos L1 a 0,
  rasgos DDoS a 0 (no NaN) → son los "4 653 todo a 0" de DAY280.
- DEBT-DDOS-HEAD-UNIDIRECTIONAL-UDP-001 → REFORMULAR/CERRAR: el disparo es por caudal por flujo,
  no por UDP unidireccional ni por "1 paquete".

### Higiene (menor)

- `extract_ddos_traffic_escalation_rate` del sniffer: nombre y comentario ("how quickly traffic volume
  increases") no corresponden a la fórmula (`min(pps/1000, 1)`).
- Comentarios "10 features" en `feature_extractor.cpp:222` y `contract_validator.cpp:80` (son 9).
- `ml-detector/src/main.cpp:307`: `traffic_escalation_rate = 0.5f` (sin revisar; parece autotest).

### Medidas DAY281 (por seq / por Flow)

| Episodio | Resultado |
|---|---|
| Mini flood (seq 4814–4874) | FAST 4 703 → 0,000/c0. NORM: 0,000 37 c0; 0,001–0,003 128 c0; 0,004–0,013 317 c0 / 487 c1; ≥0,014 689 c1. **Recall NORM 70,9 %; sobre todos 18,5 %** |
| DNS 200 clientes (seq 2127–2247) | 2 352 NORM → 0,000/c0 (0 FP) |
| Subida TCP legítima client→defender:9000, 2 KB/s | 121 NORM → 0,001–0,003/c0 |
| Subida TCP legítima client→defender:9000, 50 KB/s | 3 005 NORM → ≥0,014/**c1 (100 % FP)** |

- El sink recibió 122 880 y 3 072 000 B completos: el firewall no bloqueó pese a 3 005 veredictos
  DDoS (coherente con DEBT-FIREWALL-GATES-ON-LEVEL1-001).
- Totales de la subida parciales (log aún creciendo); proporciones 100/100 sin tramo mezclado.
- Frase honesta para el paper: "una subida TCP legítima de 50 KB/s es clasificada como DDoS en el 100 %
  de sus eventos; la frontera efectiva de la cabeza es un caudal por flujo de ~4–13 KB/s".

Artefactos: `scripts/d281_hpp_thr.sh`, `d281_esc_bins.sh`, `d281_esc_bins_flow.sh`,
`d281_tcp_sink.py`, `d281_tcp_upload.py`; logs `/vagrant/logs/lab/d281_*`,
`d281_ml_detector_pre_upload.log` (log DAY280 completo: DNS + mini flood).
- **DEBT-FAST-ALERT-MONOTONIC-TIMESTAMP-001 (P1)** — los eventos fast-alert llevan en `timestamp_utc_ns`
  un reloj MONOTÓNICO (ns desde el arranque de la VM), no ns de época.
  - Origen: `sniffer/src/userspace/ring_consumer.cpp:1245`,
    `alert.set_event_id("fast-alert-" + std::to_string(event.timestamp))`; `event.timestamp` es el reloj
    del kernel. Ej.: `fast-alert-2191819413719` = 2 192 s ≈ 36,5 min de uptime.
  - MEDIDO DAY281 (`scripts/d281_fastalert_ts.sh`): 100 % de las filas fast-alert con hora no-época en los
    29 CSV de eventos que tienen fast-alert, desde 2026-03-08 (6 680/6 680) hasta 2026-09-26 (5 522/5 522).
    PREEXISTENTE: no lo introduce `docs/ml-heads-grieta-b`.
  - Impacto: los fast-alert (74 % de los eventos del flood DAY280) quedan en 1970 en Parquet/grafo; roto
    todo orden o cruce temporal que los incluya.
  - Arreglo (rama aparte): hora de pared en la construcción del fast-alert (o convertir monotónico→época
    con el offset de arranque), manteniendo el id único.

- **DEBT-PARQUET-VALIDATOR-FIRST-ROW-ONLY-001** — `scripts/parquet/validate_roundtrip.py` solo comprueba
  `timestamp_utc_ns[0]` de cada fichero. El fallo anterior pasó 6 meses sin detectarse porque ningún
  fichero empezaba por un fast-alert (2026-09-24: 33 398 fast-alert de 33 601 filas, y pasó).
  Arreglo: validar el mínimo de la columna (o todas las filas).

- **DEBT-GATE-VALIDATES-LAB-LOGS-001** — `test-parquet` convierte y valida los CSV de laboratorio acumulados
  en `/vagrant/logs` (desde febrero), que sobreviven a `vagrant destroy`: el resultado del gate depende del
  histórico del lab, no de fixtures. Misma familia que DEBT-EMECAS-STALE-BUILD-CACHE-001.

- **Cuarentena DAY281 (para desbloquear EMECAS+++):** movidos (no borrados) a
  `/vagrant/logs/lab/quarantine_d281/`: `logs/ml-detector/events/2026-09-25.csv` y su
  `2026-09-25.parquet`. Motivo: la 1.ª fila del CSV es un fast-alert (fallo preexistente, arriba).
  Revertir cuando se cierre DEBT-FAST-ALERT-MONOTONIC-TIMESTAMP-001.

- **Arreglado DAY281 en la rama:** `test_ddos_kernel_reader` esperaba que `start()` fallara con ruta CSV
  vacía; `e2cac4b0` (DAY279, `[DDOS-VWIN-D279:CSV-OPTIONAL]`) hizo el CSV opcional a propósito y no
  actualizó el test. Corregido el test (patcher `patch_kreader_test_csv_optional_d281.py`).
  Lección: `e2cac4b0` cambió el comportamiento sin pasar el `ctest` del sniffer.

## DAY282 — rama feat/ddos-head-contract

Hecho:
- Paso 1 (observabilidad) CERRADO: `[HEAD-SCORES]` por evento, nivel info, con src/dst, clase:puntuacion de las
  4 cabezas (`na` = no evaluada), gate, l1, fast, cat. Validado 1:1 con `[DUAL-SCORE]` en 3 corridas.
  Herramienta: `scripts/d282_head_scores.sh LOG [FILTRO|!FILTRO]`.
- DEBT-ML-DETECTOR-L3-THRESHOLDS-NOT-LOADED-001 — CERRADA. `level3_web` y `level3_internal` nunca se leian del
  JSON (UB; medido level3_web = 0 en arranque DAY281). Ahora get_required + inicializadores + logs de arranque
  corregidos. Efecto medido: subida TCP legitima 50 KB/s ⇒ 100 % SUSPICIOUS_INTERNAL (1422/1422).

Deuda nueva:
- DEBT-ML-DETECTOR-DECISION-BEFORE-HEADS-001 (P0 para la fusion): final_score/final_decision, clasificacion,
  bronce y CSV se producen ANTES de evaluar las cabezas L2/L3; las cabezas no pueden influir.
- DEBT-ML-DETECTOR-TRAFFIC-SCORE-SEMANTICS-001 (medida): traffic guarda la confianza de la clase predicha, no
  P(INTERNAL) (p<0.5 = 0 en todas las corridas). No comparable con las demas cabezas.
- DEBT-ML-DETECTOR-FORCE-GATE-SETS-ATTACK-001: con FORCE_ALL_HEADS, threat_category = "ATTACK" aunque L1 = 0;
  el flag de diagnostico altera el evento que sale por ZMQ.
- DEBT-ML-DETECTOR-THREAT-CATEGORY-LAST-WINS-001: DDOS → RANSOMWARE → SUSPICIOUS_INTERNAL se pisan en orden.
- DEBT-ML-INTERNAL-HEAD-NONREPRODUCIBLE-001: misma subida, internal class0 (corrida 1) vs class1 (corridas 2-3).
  Extractor sin estado (medido) ⇒ la entrada difiere. Hipotesis: asignacion forward/backward del flujo
  (rasgo [7] exfiltracion). Rasgos [1] y [2] constantes.
- DEBT-DDOS-HEAD-DNS-UNANSWERED-FP-001: 80 FP DDOS en ambiente = DNS sin respuesta del client a 8.8.8.8 y 1.1.1.1
  (40+40). Hipotesis: duracion ≈ 0 ⇒ bytes/s enorme. Matiza "DNS 0 FP" de DAY281 (condicion distinta).
- DEBT-DDOS-DUAL-SERVE-DEFINITIONS-001 — AMPLIADA: son TRES definiciones (train, ml-detector, sniffer), ver
  docs/ddos-head-contract-inventory.md.
- DEBT-SNIFFER-DUPLICATE-INFERENCE-001: el sniffer ejecuta las 4 cabezas por evento (mismo modelo, otra entrada)
  y el ml-detector pisa su resultado. Coste en hot path sin medir.
- DEBT-SNIFFER-TRAFFIC-CONTEXT-CONSTANT-001 (deducida, sin medir): `traffic_context = probability >= 0.5` con
  probability = confianza de la clase predicha ⇒ siempre INTERNAL.
- DEBT-CSV-THREAT-CATEGORY-FROM-SNIFFER-001 (hipotesis): la col 9 del CSV lleva la categoria del sniffer.
- DEBT-REPO-BAK-FILES-TRACKED-001: `sniffer/src/userspace/ml_defender_features.cpp.bak.day79` trackeado; ensucia
  git grep. Retirar en commit de limpieza aparte.

## DAY283 — D2: coste de la inferencia en el sniffer (medido en production)

### Medido

- **Instrumentación nueva (solo observación)** en `run_ml_detection` del sniffer, cada 10 s en
  `/vagrant/logs/lab/sniffer.log`: `[ML-TIME]` (llamadas, suma ns, máx, histograma log2) y `[ML-PHASE]`
  (extract | ddos | ransom | traffic | internal | post). Bucket b = [2^b, 2^(b+1)) ns.
  Script: `scripts/d283_phase_delta.sh ANTES DESPUES` (delta entre dos líneas `[ML-PHASE]`).
- **Debug frente a production** (ambiente, coste total por llamada): Debug `-O0`: mediana 65–131 µs,
  p99 0,5–1 ms, media 136 µs. Production `-O3 -flto`: mediana 33–65 µs, p99 262–524 µs, media 48 µs.
  Predicción (5–15× más rápido) REFUTADA: solo ~2×.
- **Desglose por fase, production** (media por llamada):

  | Fase | Ambiente | Subida TCP 50 KB/s |
    |---|---|---|
  | extract | 0,13 µs (0,3 %) | 0,33 µs |
  | ddos | 6,0 µs (mediana 2–4 µs) | 12,8 µs |
  | ransom | 24,1 µs (47 %, cola ~4 ms) | 30,6 µs |
  | traffic | 7,0 µs | 16,4 µs |
  | internal | 7,0 µs | 17,5 µs |
  | post | 6,6 µs | 17,5 µs |
  | total | 51 µs | 95 µs |

  Predicción "la extracción domina" REFUTADA: `extract` es copiar del proto, ~100 ns. Bajo la subida,
  todas las fases (incluidas extract y post) se encarecen ~2× a la vez ⇒ máquina entera cargada
  (mononúcleo emulado en portátil), no una cabeza concreta. Medianas en el mismo bucket o adyacente.
- **Carga 2 (CICDDoS2019, 12 000 pkts a 100 pps) — delta INVÁLIDO**: la foto de "después" se tomó a los
  ~40 s de un replay de 120 s. Protocolo corregido: tomar la foto de después cuando `calls` vuelva al
  goteo del ambiente.
- **Hallazgo principal: caudal del consumidor del ring.** `calls` ≈ `Paquetes procesados` (15 849 vs
  15 840) ⇒ una inferencia por evento del ring. El flood entró entero (~12 300 llamadas) pero el sniffer
  lo drenó a **~40–90 eventos/s**, 3–4 min después de acabar el replay. A ~50–95 µs por llamada, el ML es
  **< 1 %** del presupuesto por evento (~10–25 ms). El cuello NO es la inferencia.
- **Conclusión D2:** inferir DDoS en el sniffer es asumible por coste (~6–13 µs). La decisión
  infiere/solo calcula es de diseño, no de rendimiento. El coste de CALCULAR los rasgos
  (`populate_protobuf_event`) sigue sin medir.

### Deuda nueva

- **DEBT-SNIFFER-CONSUMER-THROUGHPUT-001 (candidata a P0).** El consumidor del ring no pasa de ~40–90
  eventos/s en production; a 100 pps acumula cola (probablemente en el propio ring, antes de
  `handle_event`: procesados y llamadas avanzan juntos; confirmar con la progresión completa). Explica la
  pérdida del 86 % a 1000 pps (DAY270) y el retraso. La hipótesis "es artefacto de Debug" queda
  debilitada: en production el consumidor sigue por debajo de 100/s. Siguiente: cronometrar el camino
  completo por evento (`process_raw_event` ya cronometra en 525–637 → `total_processing_time_us`: mirar
  primero), serialización, ZMQ, logging por evento, timeouts del sondeo.
- **DEBT-SNIFFER-UNTRUSTED-HEADS-IN-HOT-PATH-001.** Las cabezas ransomware, traffic e internal, todavía no
  validadas, corren por evento en serie dentro de `run_ml_detection` del sniffer. Suman ~75 % del coste
  de inferencia (ransomware 47 %, cola hasta ~4 ms) y cada evento DDoS paga su latencia. No se
  desactivan: sería irreal. Medido en mononúcleo emulado en portátil con otros procesos; revisar con
  multinúcleo y al abordar cada cabeza.
- **DEBT-BUILD-PRODUCTION-PROFILE-ROT-001.** El perfil production llevaba tiempo sin compilarse; rompía por
  `-Werror=unused-parameter` bajo `NDEBUG` en `correlation_v1_golden_vectors.hpp:40` (arreglado DAY283).
  EMECAS no ejercita production: valorar un build production en el gate. Build completo production ≈ 1 h.
- **DEBT-TESTS-ASSERT-VACUOUS-UNDER-NDEBUG-001.** Los tests que comprueban con `assert` pasan en vacío en
  production. Primer caso medido y arreglado (`assert_golden_state_legal` → `fprintf` + `abort`). Censar
  el resto (`git grep -c 'assert(' -- '*/tests/*'`).
- **DEBT-SNIFFER-EVENTS-SENT-STUCK-25000-001.** `Paquetes enviados` clavado en 25 000 exactos y por encima
  de `Paquetes procesados`. Número redondo inmóvil: ¿tope o contador de otra cosa? Sin investigar.
- **DEBT-SNIFFER-ML-TIME-STAT-001 (menor).** `Avg ML detection time` acumula µs truncados (error del
  30–50 % a 2–3 µs) y solo se imprime al parar. Sustituido en la práctica por `[ML-TIME]`.

### Resuelto de las comprobaciones baratas

- `traffic_context` del sniffer no está fijo: vale INTERNAL si `traffic_pred.probability >= 0.5`. La
  hipótesis pasa a "la cabeza traffic siempre da ≥ 0.5" (medible con `[HEAD-SCORES]`).

## DAY284 — Caudal del sniffer, descartes ZMQ y fast alerts en el ml-detector (MEDIDO)

Rama `feat/ddos-head-contract`. Perfil production, `FORCE_ALL_HEADS=1`. Carga: CICDDoS2019
`_0125_50k_lab.pcap`, `tcpreplay --pps=100 --limit=12000` desde el client por `eth1`.

### 0. Infraestructura: Vagrant no arrancaba (CERRADO)

- Síntoma: `ForwardPortCollision` en el 5571 con el puerto libre (lsof/nc vacíos) y las cinco VMs
  `aborted` tras la caída del host del 2026-09-29.
- Causa medida: la actualización de macOS (15.8.1, 2026-09-30) cambió el connect no bloqueante
  rechazado: el socket queda escribible con el error en SO_ERROR. `Socket.tcp(connect_timeout:)` de
  Ruby 3.3.8 (embebido en Vagrant 2.4.9) devuelve un socket muerto y `is_port_open?` da TODOS los
  puertos por ocupados. Control: `TCPSocket.new` = ECONNREFUSED, `Socket.tcp` con timeout = "abierto",
  Python = ECONNREFUSED. Refs: hashicorp/vagrant#13845, PR #13842, Ruby Bug #22223.
- Descartados por medida: arriendos `fp-leases` (vacío), VMs fantasma, Bitdefender (su protección web
  es solo un complemento de navegador), Little Snitch (sin cambios desde el 4-sep).
- Arreglo: `vagrant_port_check_fix.rb` cargado desde el Vagrantfile; se activa solo si un sondeo
  detecta el falso positivo (comprueba SO_ERROR + `remote_address`, que da EINVAL en socket muerto).
- **DEBT-VAGRANT-PORT-CHECK-MACOS-001**: quitar el parche cuando Vagrant publique el arreglo (el
  sondeo dejará de imprimir `[argus] port-check fix ACTIVO`).

### 1. Corrección de DAY283: el defender NO es mononúcleo

`ksoftirqd/0..5`, `nproc`=6, ml-detector al 408 % bajo carga. Las conclusiones de DAY283 que
suponían un solo núcleo deben releerse con esto.

### 2. DEBT-SNIFFER-CONSUMER-THROUGHPUT-001 — causa medida y arreglada (CERRADA)

DAY283 decía "el consumidor del ring saca ~40–90 ev/s". FALSO como límite del consumidor.

- `Paquetes procesados` (hilo del ring, `handle_event` L517) sigue la llegada a ~100/s: el ring va al día.
  El ML corre en otro hilo (`feature_processor_loop` → `process_event_features` → L841).
- Sin tráfico entrante la etapa del ML drena a 100–140/s; el hundimiento a ~35–40/s ocurre SOLO
  mientras llega tráfico.
- Muestreo de pilas (24 muestras con gdb durante la llegada): el hilo ZMQ pasa 18/24 en `write()` de
  líneas `[CRYPTO]` con flush; el procesador 11/24 esperando `_IO_stdfile_1_lock`; el ring 10/24 en
  log de `[FAST ALERT]`. Tres hilos serializados en `std::cout` sobre vboxsf (`/vagrant`, ~467 µs/write).
- Segundo factor: `TimeWindowAggregator::get_window_stats` (8/24 muestras del procesador, rellena
  `unordered_set` por la ventana, se llama varias veces por evento). A 100 pps cabe en el margen.
- A/B (mismo replay):
  | Config | ev/s en llegada | Cola tras replay |
  |---|---|---|
  | log en /vagrant, antes del arreglo | ~40 | ~110 s |
  | log en /tmp (SNIFFER_LOG) | ~100 | < 10 s |
  | log en /vagrant, con arreglo | **~101** | **< 10 s** |
- Arreglo: 4 logs por evento tras `g_verbosity` (mecanismo existente, defecto NONE): `[CRYPTO]
  Compressed` y `Encrypted` (DETAILED), `[DUAL-NIC]` (DETAILED), `[FAST ALERT]` (BASIC).
- Hipótesis refutadas por medida (no reintentar): despertares perdidos en `wait_for` (todos los push
  llevan notify), afinidad/cuota de CPU (`Cpus_allowed_list` 0-5 por hilo, `cpu.max`=max, afinidad
  desactivada en el perfil `dual_nic`), log como causa en ambiente (descartado mal con datos de
  ambiente; bajo carga es lo dominante).

### 3. Descartes ZMQ sniffer → ml-detector (MEDIDO, pendiente de código)

- `send_protobuf_message` envía con `zmq::send_flags::dontwait` (L746). Con la cola llena el mensaje
  se DESCARTA al instante con una línea `[ERROR] ZMQ send falló!` por mensaje.
- `send_timeout_ms: 250` de `sniffer.json` es **configuración muerta**: no hay `sndtimeo` en el código.
- Colchón: `sndhwm` 10000 (sniffer) + `rcvhwm` **1000** (ml-detector).
- Corrida 4: 2030 descartes concentrados en ~20 s al final del replay (≈ todo lo que llegó en esa
  ventana). Eran las 2030 de las 2410 líneas del log (las "0,19 líneas/evento" restantes).
  Corrida 5 (log del ml-detector en local): 554, también al final.
- `Paquetes enviados` ≈ 2 × `calls` (cada evento del flood lleva su fast alert). El "25 000 clavado"
  de DAY283 es muy probablemente esto mismo: ml-detector saturado → todos los send fallan.
- **DEBT-SNIFFER-ZMQ-SILENT-DROP**. Decisión de Alonso: la saturación debe verse SIEMPRE, por defecto
  y sin verbose, como resumen periódico `[ZMQ-DROP] descartados=N en los últimos 10 s` (sustituye a la
  línea por mensaje, que además escribe en vboxsf justo cuando el sistema va peor).
- Decisión de Alonso (diseño): la relación sniffer↔ml-detector de cada despliegue (1:1, 1:N, N:N,
  distribuido) se dimensiona por medición y se acepta así; el código deja la saturación visible para
  que el admin ajuste. Contrapresión ml-detector→sniffer y modelo numérico de dimensionado: backlog,
  después de las cabezas.

### 4. ml-detector: más lento que la llegada y la mitad de su trabajo es inútil (MEDIDO)

- Escribe ≥ 3 líneas por evento (`[VICTIM-WINDOW]`, `[HEAD-SCORES]`, `[DUAL-SCORE]`) en
  `/vagrant/logs/lab/ml-detector.log` (701 963 líneas). A/B con `ML_DETECTOR_LOG` en local: ayuda, pero
  NO basta (P16 refutada: siguen 554 descartes).
- Tarda ~6,5 min en procesar lo que el replay entrega en 120 s (30–83 `[HEAD-SCORES]`/s); cuando el
  sniffer deja de producir llega a ~320/s durante 10 s.
- **52 % de sus inferencias son fast alerts**: 13 611 de 26 182 `[HEAD-SCORES]` con `event=fast-alert-…`.
  Ids únicos (no hay duplicados). Cada fast alert pasa por TODAS las cabezas sobre un vector
  vacío/constante (puntuaciones idénticas alerta tras alerta: `l1=0:0.9563, ddos=0:0.4717, …`).
- Código: el sniffer marca la alerta solo por el prefijo del id (`"fast-alert-" + timestamp`,
  ring_consumer L1252). `ml-detector/src` no contiene "fast-alert": no hay desvío; todo mensaje sigue
  level1 → cabezas → `[DUAL-SCORE]` (zmq_handler.cpp ~L417–436).
- Con `FORCE_ALL_HEADS=1` el desperdicio es máximo; sin él, level1 (BENIGN) frenaría el nivel 2.
- Conecta con la decisión DAY281 punto 4 (fast alert fuera de las cabezas de flujo, como entrada
  propia a la fusión). Ahora con beneficio medido: ~mitad de la carga del ml-detector bajo flood.
- Hallazgo lateral (fuera de foco): la heurística rápida de RANSOMWARE se dispara con el flood DDoS
  casi en cada paquete (`ExtIPs=1–2, SMB=0`, `fast=0.75`). Mal calibrada para este tráfico.
- Sospecha pendiente: competencia por CPU del host (el sniffer bajó a 35–110 ev/s en la corrida 5,
  cuando el ml-detector corría más). A/B diseñado: `vagrant halt suricata zeek` y repetir.

### 5. Decisiones de Alonso sobre logs

- `[ZMQ-DROP]`: siempre visible, por defecto.
- `[VICTIM-WINDOW]`, `[HEAD-SCORES]`, `[DUAL-SCORE]`: tras el `--verbose` existente del ml-detector.
- Defecto de producción = log mínimo; verbose solo cuando hace falta. Futuro (backlog, tras las
  cabezas): activar verbose en caliente y de forma autónoma (etcd como canal; Falco/Wazuh vigilando)
  avisando al admin. Requiere el mecanismo de cambios en caliente, que aún no existe.

### 6. Otros cambios

- rag-ingester (deprecado) fuera de `pipeline-start`, `pipeline-start-x86-libpcap` y `pipeline-status`.
  Build, seeds, tests, `pipeline-stop` y el componente, intactos.
- `SNIFFER_LOG` y `ML_DETECTOR_LOG` en el Makefile (defecto = ruta actual) para A/B de logs.
- Herramientas en `scripts/`: `d284_sampler.sh` (acepta `LOG=`; tolera log truncado),
  `d284_calls_rate.sh`, `d284_cpu_drain.sh`, `d284_cpu_summary.sh`, `d284_pmp.sh`,
  `d284_pmp_summary.sh`, `d284_drain_probe.sh` y los patchers `d284_patch_*.py`.

### 7. Notas sin investigar

- `tcpreplay` en el client tarda 146–326 s para 120 s de envío (probable: lee el pcap de 25 MB desde
  vboxsf). No afecta al defender. Usar siempre el reloj del defender.
- La columna "Paquetes procesados" mostró `0` unos 30 s y volvió a su valor: otro bloque de
  estadísticas con la misma etiqueta.
- `top -H` atribuyó 50 % al TID del hilo main, que dormía en las 24 muestras de gdb.
- `rag-ingester` gastaba 87 % de un núcleo en ambiente (ya fuera del arranque).

---

## 🆕 Entradas DAY285 (2026-10-02) — rama `feat/ddos-head-contract`

Commits: `829267e4` (EventKind + [ZMQ-DROP] + logs a debug + resúmenes) y el commit
`perf(ml-detector)` (rag_logger y csv_writer fuera del camino caliente, guarda de plugins).
Patchers en `scripts/d285_patch_*.py` (atómicos, idempotentes, `--check`).

### 1. Medidas del día (mismo replay: `_0125_50k_lab.pcap`, 12 000 pkts a 100 pps, `FORCE_ALL_HEADS=1`, build production)

| Corrida | Cambio | ml-detector termina tras el inicio | Pico ml-detector | Descartes sniffer→ml-detector |
|---|---|---|---|---|
| DAY284 (base) | — | 6,5 min | — | 554 |
| A | EventKind + logs por evento a debug | ~5 min | ~111 msg/s | 0 |
| A' | + rag_logger/csv_writer apagados + guarda de plugins | **~2,4 min (drena <20 s tras el replay de 127 s)** | **~192 msg/s** | 0 |

- El sniffer procesa al ritmo de llegada (~100 ev/s) en las dos corridas: el arreglo DAY284 se sostiene.
- En A, el sniffer había enviado 22 969 mensajes cuando el ml-detector solo había recibido ~10 000:
  ~13 000 mensajes esperaron en los búferes ZMQ (mucho más que `rcvhwm` 1000). 0 descartes NO significaba
  "el ml-detector aguanta" (hipótesis refutada).
- Desvío de fast alerts medido en A: 10 092 de 23 212 mensajes (44 %) no abrieron la compuerta
  (`attacks` = aperturas = eventos de flujo con FORCE_ALL_HEADS ≈ paquetes procesados por el sniffer).
- `[ZMQ-DROP-OUT]` (ml-detector→firewall): 0 en A'.

### 2. CERRADAS

- **Fast alert y ventana ransomware fuera de level1 y de las cabezas** (decisión DAY281 punto 4).
  Nuevo `enum EventKind { FLOW = 0; FAST_ALERT = 1; RANSOMWARE_WINDOW = 2; }`, campo
  `NetworkSecurityEvent.event_kind = 37`. Los tres productores del sniffer lo fijan
  (`populate_protobuf_event`, `send_fast_alert`, `send_ransomware_features`). En el ml-detector,
  `is_flow_event` decide: si no es FLOW no corre level1, `ml_score = 0` (evita `1 - 0 = 1.0`),
  `final_score = fast` (decisión aguas abajo idéntica a la de antes), `authoritative_source = FAST_ONLY`,
  sin `rf_verdict`, la compuerta no abre ni con FORCE_ALL_HEADS y se conserva la `threat_category`
  del sniffer. `FLOW = 0` protege a inyectores y tests que no rellenen el campo.
  Descartado reutilizar `authoritative_source` como marca de entrada (campo de salida sobrescrito por el
  ml-detector; convención implícita, mismo error de fondo que DAY255).
- **DEBT-SNIFFER-ZMQ-SILENT-DROP**: el `[ERROR] ZMQ send falló!` por mensaje se sustituye por
  `[ZMQ-DROP] descartados=N en los últimos X s (total=M)` cada 10 s desde `zmq_sender_loop`,
  siempre visible, solo si N > 0. `zmq_send_failures` también cuenta fallos de cifrado (raros).
- **Logs por evento del ml-detector a debug** (`--verbose` existente = nivel debug):
  `[DUAL-SCORE]`, `[VICTIM-WINDOW]`, `[HEAD-SCORES]` (además envuelto en `should_log(debug)`),
  `Score divergence`, `DDoS ATTACK`, `RANSOMWARE ATTACK`, `SUSPICIOUS INTERNAL`, `🚨 ATTACK`,
  `Failed to send event`. Motivo extra: `logger.cpp:37` hace `flush_on(warn)` → cada warn por evento
  era un volcado síncrono. Resúmenes siempre visibles (warn, cada 10 s, solo si hay algo):
  `[ZMQ-DROP-OUT] descartados=N …` y `[DETECCIONES] ddos=N ransomware=M internal=K …`
  (contadores nuevos en `ZMQHandler::Stats`).
- **DEBT-ML-DETECTOR-LAG-UNDER-LOAD-001 — CERRADA para 100 pps.** Causa dominante medida:
  `rag_logger_` creaba DOS ficheros cifrados por evento (`event_<id>.pb.enc` + `.json.enc`) sobre
  vboxsf para todo evento con score ≥ 0,70 (todas las fast alerts, 0,75): **25 014 ficheros / 98 MB
  solo el 2026-10-02**, directorios diarios desde 2025-12-11. La inferencia (~6 µs, DAY283) nunca fue
  el coste. Arreglo: `rag_logger.enabled=false` y `csv_writer.enabled=false` en
  `ml_detector_config.json` (interruptores nuevos, opcionales, por defecto true); invocación de
  plugins solo si `loaded_count() > 0` (con `plugins.enabled: []` se serializaba el evento entero
  por mensaje para 0 plugins). Verificado: 0 artefactos nuevos durante A' (26 572 → 26 572).
  Dimensionado a más pps: sigue en backlog (decisión DAY284).

### 3. Hallazgos que explican el arreglo (configuración muerta, otra vez)

- La sección `rag_logger` de `ml_detector_config.json` no la leía nadie (`save_*_artifacts: false`
  daba falsa tranquilidad). El RAG Logger se crea desde `../config/rag_logger_config.json`. Reducida a
  `enabled` + comentario.
- `create_rag_logger_from_config` lee claves en la raíz del JSON, pero `rag_logger_config.json` las
  anida en `thresholds`/`performance` → siempre valores por defecto del código (artefactos activos).
- `csv_writer_` se creaba siempre que hubiera clave HMAC (sin interruptor). Su único consumidor era
  `make parquet-convert` (`scripts/parquet/generate_parquet.py`, Parquet antiguo de
  DEBT-PARQUET-SCHEMA-001, 2026-05-12, anterior al circuito bronce→oro). Ningún proceso vivo dependía
  del `.jsonl` ni del CSV de rasgos (verificado: `argus-network-isolate` y `rag/start.sh` solo
  escriben sus propios logs).
- `plugin_loader_` es un objeto en la pila de `main()`; su dirección se pasaba siempre → nunca nulo.

### 4. Descartado

- **Punto 5 del prompt (A/B `vagrant halt suricata zeek`)**: decisión de Alonso. En modo no distribuido
  el resto de componentes forma parte del entorno real; no es contención espuria.

### 5. Deudas nuevas (backlog; NO son trabajo inmediato — el foco es arreglar las cabezas)

- **DEBT-RAG-LOGGER-FACTORY-NESTED-CONFIG-001 (P3)**: la factoría ignora las secciones anidadas de
  `rag_logger_config.json`; además el log de arranque dice "encrypted artifacts enabled" fijo. Solo
  importa si el RAG Logger vuelve a encenderse.
- **DEBT-TEST-PARQUET-LEFTOVER-LOGS-001 (P2, decidir antes del merge a main)**: `test-parquet` está en
  `test-all` (EMECAS+++) y pasa gracias a CSV de corridas antiguas que sobreviven en `/vagrant`
  (carpeta del host). En un clon limpio fallaría. Opciones: sacarlo de `test-all` (prueba un camino
  retirado) o darle fixtures propios.
- **DEBT-RAG-ARTIFACTS-ACCUMULATED-001 (decisión de Alonso)**: meses de artefactos en
  `/vagrant/logs/rag/artifacts/` (~26 000 ficheros/día en días de replay). No se ha borrado nada.
- **DEBT-ML-DETECTOR-DUPLICATE-FILE-SINK-001 (P3)**: cada línea de log se escribe dos veces
  (stdout → `ml-detector.log` y file sink rotativo → `detector.log`).
- **DEBT-CORRELATION-WRITER-VBOXSF-001 (P3, medir antes)**: el bronce (imprescindible) se escribe por
  evento sobre vboxsf; si pesa, cambiar dónde escribe, no quitarlo.
- **DEBT-ZMQ-QUEUE-DEPTH-INVISIBLE-001 (P3)**: con búferes grandes la cola entre sniffer y ml-detector
  (13 000 mensajes en A) no se ve en ningún log; `[ZMQ-DROP]` solo ve descartes, no retraso.
- **DESIGN-PLUGIN-HOT-LOAD-ETCD (diseño, Alonso)**: carga de plugins nuevos asíncrona, disparada por
  notificación de etcd (etcd local ← maestro). Exige tocar etcd-server; el maestro quizá no existe.
- **Observación para el trabajo de la cabeza DDoS**: con solo ambiente tras el replay, la cabeza marca
  ~4 detecciones cada 10–40 s (`[DETECCIONES]`). Medir su tasa de falsos positivos sobre benigno.

### 6. Medido también (contexto para la fusión)

- Bajo el flood, level1 etiqueta BENIGN tanto los flujos (`l1=0:0.9168`) como las fast alerts
  (`l1=0:0.9563`) → `attack_detected_level1=false` → el firewall (que decide por level1,
  DEBT-FIREWALL-GATES-ON-LEVEL1-001, P0) **no actúa ante el flood**. La cabeza DDoS sí marca el flujo
  (`ddos=1:0.8833`, `cat=DDOS`) y ese veredicto no llega a nada.
- Hoy `final_score = max(fast_ransomware, level1)`: ninguna de las dos señales es fiable; la cabeza DDoS
  no entra. Decisión de Alonso: `final_decision` solo con las señales arregladas (al principio, solo
  la cabeza DDoS); cada cabeza entra a medida que se arregle.

### 7. Errores propios del día (para el registro de falsas evidencias)

- Predicción "drena ≤ 3,5 min" refutada en A: supuse que el coste estaba en la inferencia.
- Hipótesis "0 descartes ⇒ el cuello está en el sniffer" refutada: eran búferes ZMQ grandes.
- Protocolo con muestreo cada 30 s sobre un `📊 Stats` de 60 s: dos lecturas iguales dentro del mismo
  minuto parecían "drenado".

## DAY286 — D1: contrato DDoS v2 en el sniffer (rama `feat/ddos-head-contract`)

### Hecho (medido)

- **Contrato DDoS v2: 8 rasgos, solo tráfico entrante, calculados UNA vez en el sniffer** (`ddos_embedded`):
  `syn_ack_ratio` (1), `mean_packet_size` (11), `reflection_signature` (12), `packet_size_entropy` (5),
  `flow_packet_count` (13), `flow_completion_rate` (7), `victim_rate_ratio` (14), `victim_pps` (15).
  Fuera del vector (campos conservados en el proto con comentario, no `[deprecated]` por `-Werror`):
  `packet_symmetry` (2) y `traffic_amplification_factor` (6) — la captura no ve la vuelta;
  `source_ip_dispersion` (3) — hasta tener un pcap multi-origen; `protocol_anomaly_score` (4) → 12;
  `traffic_escalation_rate` (9) → 14; `resource_saturation_score` (10) → 15. Geo (8) ya estaba fuera.
- Centinelas `MISSING_FEATURE_SENTINEL` para 11–15 en `init_embedded_sentinels` (sin dato ≠ 0).
- `sniffer/include/ddos_contract_v2.hpp`: funciones puras (`reflection_signature`, `victim_pps`,
  `victim_ewma_step`) con `static_assert`. Puertos reflejables: 17, 19, 53, 69, 111, 123, 137, 138, 161,
  389, 1434, 1900, 3702, 5683, 11211; destino ≥ 1024.
- Línea de observación `[DDOS-V2]` en el ml-detector (debug). El ml-detector sigue comiendo su extractor viejo.
- **Verificación E2E** (commit `d9901d67`): reflexión de prueba 20/20 `refl=1`, 442 B; flood CICDDoS2019
  482 B, 100 pps, entropía 0; subida TCP legítima 1090 B, 50 pps, entropía 0,9, completion 0,5.
- **H2 medida offline** sobre `ddos_windows.csv` (12 días, 77 episodios, scripts `d286_h2_*`):
  - EWMA simple: los floods repetidos a la misma víctima envenenan la línea base (ep2/ep4 arrancan en 2–7).
  - Congelar desde línea base vacía dispara FP en claves nuevas (Neris): ventanas ≥ 10 de 135 a 752.
  - Congelar solo claves calientes (W = 30) recupera el ambiente (67) y mantiene el arranque (64/77).
  - **Elegida la opción B** (Alonso: evitar SIEMPRE falsos positivos permanentes): α = 0,1; α/60 si la clave
    está caliente (≥ 30 ventanas vistas) y ratio ≥ 5; suelo 10 pps; desalojo a 3600 ventanas sin aparecer.
    Un flood sostenido > ~2 min deja de "escalar" (ratio cruza 5 hacia la ventana ~125); el nivel lo
    sigue marcando `victim_pps`. Víctima fría (sin historia): solo marca el arranque (10 → ~1 en ~20 ventanas).
- **Campo 14 implementado** en `DdosVictimBoard::publish_window` (escritor único, una vez por ventana).
  Test caso 11 (`test_ddos_victim_board`, 36 checks): fría = 10; ausente = 0; caliente 5,075 → 5,041 (con α
  normal sería 3,6); decaimiento tras hueco = 10. **Equivalencia offline ↔ implementación: 0 discrepancias
  en 3485 eventos (max_diff 0,0005).**
- **Definición única de la duración de ventana**: `ddos_window_ms()` movida a `ddos_kernel_agg.hpp`
  (redondeo al ms) y usada por el tablero, que antes truncaba (−1 ms en 74/152 ventanas frente al CSV;
  causaba 1169 discrepancias de hasta 0,008). Tras el arreglo: 119/119 ventanas iguales.

### Correcciones de días anteriores

- **DAY270 — "el flood son flujos de 1 paquete": FALSO.** Salía de la línea `Packets: N fwd` del
  ml-detector, que vale 1 en el 100 % de los eventos (13 109/13 109), incluida una subida cuyo flujo tiene
  1502 paquetes. `flow_packet_count` real del flood: p50 49, p90 161, máx 200. El hallazgo del veto de
  level1 (medido con la compuerta) sigue en pie; la explicación "unidad de flujo de 1 paquete", no.
- **DAY282 (inventario)** — "el sniffer tiene por flujo lo necesario para symmetry y amplification": los
  rasgos de vuelta valen 0 siempre (ver DEBT-SNIFFER-FLOW-UNIDIRECTIONAL-001).
- **M1 (DAY286)**: en tráfico que termina en el propio defender la captura solo ve la entrada (subida de
  1500 paquetes: 0 eventos con origen `192.168.100.1:9999`). En tráfico entre otras máquinas sí se ven los
  dos sentidos.

### Deuda nueva

- **DEBT-SNIFFER-FLOW-UNIDIRECTIONAL-001** (P0 para level1 y las otras cabezas; NO bloquea DDoS). `FlowKey`
  = 5-tupla del paquete sin normalizar (`ring_consumer.cpp:557` y `:828`), `ShardedFlowManager` busca exacto
  ⇒ cada sentido es un flujo propio y `dpkts`/`dbytes`/`bwd_*` = 0 siempre. Evidencia en ejecución: Wazuh
  `.10:45661 ↔ .12:1514` visto como dos flujos con `0 bwd`. Arreglo: clave canónica + 5-tupla del iniciador
  en `FlowStatistics` + captura de ambos sentidos. Se atiende al trabajar las otras cabezas (Alonso),
  modificando el proto entonces si hace falta.
- **DEBT-ML-DETECTOR-PACKET-COUNT-PER-EVENT-001**: `Packets:` del ml-detector y probablemente los rasgos de
  recuento de level1 (`Subflow Fwd Packets = 1` junto a `ACK Flag Count = 66`) son por evento, no por flujo.
- **DEBT-SNIFFER-FLOW-PACKET-CAP-200** (sin investigar): `flow_packet_count` máx exacto 200 en el flood.
  Afecta al dataset.
- **DEBT-FAST-ALERT-DDOS-SENTINELS-001** (menor): las fast alerts llevan todos los rasgos DDoS a centinela
  (incluidos 14 y 15) aunque llevan `victim_window`. Revisar al meter la fast alert en la fusión.
- **DEBT-MAKE-RAG-DEPRECATED-001** (Alonso): quitar `rag-ingester` y `rag-security` de `pipeline-build`, y
  `rag-security` de `pipeline-start`, cuando sea seguro (comprobar antes dependencias y EMECAS).
- **DEBT-BUILD-PRODUCTION-O0-COMPONENT-001** (sin investigar): un componente se configura con `-g -O0`
  dentro de `pipeline-build PROFILE=production`.
- **DEBT-REPO-SFM-COPIES-TRACKED-001**: `sniffer/src/flow/sharded_flow_manager{.cpp.original,_original,_fix1,_fix2,_fix3}.cpp`
  trackeados (ensucian `git grep`).
- **DEBT-REPO-PYCACHE-TRACKED-001**: `protobuf/__pycache__/*.pyc` trackeado.
- Notas: con `VERBOSE=1` el drenado de 12 000 paquetes tarda ~9 min (~40 líneas/evento sobre vboxsf) →
  recoger datasets sin VERBOSE. Los eventos `ransomware-features-*` (cada 30 s) no llevan `victim_window`
  (`absent`): correcto. Homónimo en el proto: `syn_ack_ratio` del mensaje ransomware (L94) es ACK/SYN.
- **Límite honesto (paper)**: el HTTP flood (capa 7) no lo ve ningún rasgo de flujo; solo en parte `victim_pps`.

# BACKLOG — sección DAY287

Formato: ID / estado / descripción medida / qué desbloquea.

## CERRADAS en DAY287

### DEBT-SNIFFER-IP-FRAGMENT — CERRADA (commit c60c25ba)
El sniffer no trataba los fragmentos IPv4 no-primeros: parseaba bytes de la carga como puertos
TCP/UDP y generaba flujos fantasma. Medido en el bloque B de CICDDoS2019 (UDP ~4 KB fragmentado,
5000 tramas): de 4990 filas UDP, 3144 (63 %) eran basura.
Arreglo:
- Kernel (`sniffer/src/kernel/sniffer.bpf.c`): offset de fragmento (`(ip[6] & 0x1F) << 8 | ip[7]`)
  != 0 → se cuenta en `ddos_victims` (antes del reserve) pero no se parsean puertos ni se envía al
  ring. Contador nuevo `STAT_FRAG_SKIPPED` (stats[3]); `STAT_MAX` 3 → 4. Identidad de contabilidad
  ahora: `suma(ddos_victims) = stats[0] + stats[1] + stats[2] + stats[3]`.
- Variant B (`sniffer/src/userspace/main_libpcap.cpp`): `(ntohs(iph->ip_off) & IP_OFFMASK) != 0`
  → `return 0` (no emite evento), mismo criterio que el XDP.
- `snap_delta.py`: lee stats[3] y lo incluye en la identidad.
  Verificado: bloque B pasa de 4990 a 1770 filas reales; stats[3]=3224; victim_pps 82,5 → 97,9.

### Punto 2 del plan (dataset por el mismo código) — CERRADO (commit c7293346 + DAY287)
Escritor de dataset DDoS v2 de laboratorio en el ml-detector (ver prompt de continuidad 1.1).
Cinco familias de ataque recogidas y etiquetadas por construcción + benigno del lab.

## ABIERTAS nuevas de DAY287

### DEBT-STOP-FLUSHES-TAIL — nueva, P3
`make pipeline-stop` mata el ml-detector sin correr destructores. Consecuencia medida: el bronce
`correlation_v1` pierde las últimas filas de su búfer (24 en una corrida de 5000) y deja el último
segmento en `.tmp` sin el rename atómico. El escritor de dataset v2 ya mitigó su lado con flush por
fila. No bloquea DDoS. Arreglo futuro: handler de señal que haga flush+finalize en los writers, o un
`pipeline-stop` graceful.

### DEBT-DATASET-NTP-OVERSAMPLE — nueva, para el punto 3
La corrida NTP generó 696877 filas (64504 flujos reales). Al consolidar el dataset hay que
submuestrear por familia o NTP aplastará al resto. No es un bug: son muchas observaciones por flujo a
lo largo del tiempo (el sniffer emite una fila por paquete).

### DEBT-NPING-NO-FIXED-COUNT — nueva, para el punto 3
`nping` 0.7.93 no respeta `-c N` (envía hasta Ctrl-C) y no varía el puerto origen en una ejecución.
Para corridas reproducibles de tamaño fijo, generar los ataques como pcap (como el SYN flood) y
reproducir con `tcpreplay --limit N`. Pendiente: `gen_reflection.py` análogo a `gen_syn_flood.py`.

### Realismo de CICDDoS2019 (anotación para el paper, no es deuda de código)
- Solo está el día de entrenamiento (01-12); falta el día de test (11-03). Solo 2 familias de ataque
  disponibles (UDP 440 y UDP frag), ambas volumétricas. No hay SYN, UDP-lag ni reflexión con puerto
  real en lo descargado.
- El tráfico de ataque de CIC no lleva el puerto de servicio como origen → `reflection_signature`
  nunca se dispara con CIC. Las reflexiones reales (NTP/DNS) sí. Esto justifica generar ataques en el
  lab para cubrir lo que CIC no trae.

## HEREDADAS que siguen abiertas (contexto)
- DEBT-FIREWALL-GATES-ON-LEVEL1-001 (P0): el firewall debe obedecer `final_decision`, no level1.
  Va después de cerrar la cabeza DDoS.
- DEBT-SNIFFER-FLOW-UNIDIRECTIONAL-001: la clave de flujo sin normalizar parte cada sentido en dos
  flujos (bwd=0). Backlog; no bloquea DDoS.
- DEBT-SNIFFER-FLOW-PACKET-CAP-200: tope de 200 paquetes por flujo. No afecta a las familias de hoy
  (flujos cortos), pero hay que tenerlo presente para floods de flujo largo.
- Pérdida del ring a 1000 pps (DAY270/274): el consumer pierde ~86 % de un flood a 1000 pps. El
  contador del kernel no pierde. Dimensionado sniffer↔ml-detector: backlog, tras las cabezas.

## DAY288 — dataset DDoS v2 (corridas reproducibles)

### Cerradas
- **nping para el dataset** (abierta DAY287) → CERRADA. Sustituido por pcaps generados
  (`scripts/dataset_lab/gen_syn_flood.py`, `gen_reflection.py`, seed 42, sha256 verificado) y
  `tcpreplay --limit`.
- **Sobremuestreo NTP** (abierta DAY287) → CERRADA. Las corridas nping no entran en el dataset; cada
  corrida nueva tiene 3000 paquetes fijos.

### Nuevas
- **DEBT-SNIFFER-FLOW-STATE-MISSING** — En la corrida nping NTP de DAY287 (86251 flujos), 2833
  eventos `kind=0` salieron con los rasgos de flujo a centinela y los de víctima vivos, concentrados
  en un episodio transitorio (deciles 6–7, 0 en el 8). Ante una reflexión masiva real la cabeza
  recibiría centinelas. Reproducir con un pcap de reflexión de muchos flujos y medir la causa
  (¿tope de la tabla de flujos?). Mientras tanto, la consolidación excluye `syn_ack_ratio <= -9000`.
- **DEBT-LAB-VM-STALL** — Episodios de parón en el defender: sondeos del lector de hasta 16 s y
  paquetes entregados en ráfaga (434 en 981 ms durante una corrida a 30 pps). Causa sin medir (VM
  casi ociosa; `st` de VirtualBox no fiable). Mitigado con compuerta de estabilidad + QA por corrida
  y vmstat/top en cada corrida.
- **DEBT-ML-DETECTOR-CPU-PER-EVENT** — A 100 pps UDP (~200 ev/s, FORCE_ALL_HEADS): ml-detector
  ~320 % CPU (~16 ms/evento), sniffer hasta ~110 %, firewall-acl-agent 30–50 % sin bloquear nada.
  Entra en el dimensionado por modo de despliegue (decisión DAY284).
- **DEBT-VICTIM-EWMA-COLD-KEY** — Con clave de víctima fría (<30 ventanas vistas) el EWMA usa α
  rápido y un ataque sostenido se normaliza: el ratio cae a ~1 en ~10–20 ventanas. Punto ciego ante
  ataques a víctimas/protocolos sin historia.
- **DEBT-VICTIM-EWMA-HOT-LEGIT** (medido, acotado) — Clave caliente + carga legítima nueva y alta:
  `victim_rate_ratio` ≥5 durante ≈134 ventanas (≈2,2 min) y luego se autocorrige; independiente de
  la carga si la línea base previa ≪ carga. No es permanente. Decidir si 2,2 min es aceptable cuando
  el firewall obedezca a la fusión.
- **victim_rate_ratio redundante bajo el suelo** — Si la línea base está por debajo de 10 pps, el
  ratio es `victim_pps/10` exacto (medido en SYN caliente). Vigilar en las importancias.
- **Fast alert dependiente de historia y familia** — ~1 por flujo nuevo en reflexión UDP; SYN: 2–5
  (frío) frente a 80 (caliente). Tenerlo en cuenta al diseñar su peso en la fusión (punto 4).
- **DEBT-DATASET-CLOCKS** — `ts_ns` del dataset es reloj monotónico y `ts_ms` de
  `ddos_windows.csv` es epoch: no se alinean directamente. Añadir una columna de epoch al escritor o
  un reloj común.
- **QA de corridas a baja tasa** — La banda de pps [0,5R, 1,5R] no sirve a 2 pps (se cuelan ventanas
  de ambiente). Para benignos de baja tasa, aceptar por `max_window_ms` ≤ 1500.

### Correcciones a notas anteriores
- Firma del bloque A de CICDDoS2019: `flow_pkts` medio ≈ 51 (66 flujos en 3000 tramas), no "~2".
- Bloque B: `mean_size` ≈ 1457,6 sobre el tramo inicial del pcap.
- Hipótesis "tope de ~200 paquetes por flujo" REFUTADA (benign_2: flow_pkts hasta 603; benign_20:
  hasta 2948).- **DEBT-SNIFFER-RING-CONSUMER-THROUGHPUT** — A 100 pps el sniffer consume ~1 núcleo (~10 ms de CPU
  por paquete); por encima de ~100 pps el ring pierde eventos (DAY270/274). Requisito para validar
  la cabeza DDoS a tasas reales. Paso 0: contador de `reserve` fallidos + `perf record` del sniffer
  a 100 pps. Palancas: eventos por flujo y no por paquete, contadores por flujo en el kernel,
  consumidor desacoplado con envío por lotes, muestreo bajo presión, XDP nativo. Orden acordado:
  después del primer entrenamiento y ANTES de cablear (prompt DAY289 §4.4).
- **Dataset: benigno con reflection_signature=1** — Comprobar en la consolidación si el ambiente
  trae respuestas DNS/NTP legítimas; si no, generarlas antes de dar el entrenamiento por bueno.
- **Cobertura del dataset DDoS** — Faltan: tasas reales (>100 pps), avalancha legítima, UDP
  legítimo de volumen, multi-origen, floods ACK/RST/ICMP, pulsos. Ataques lentos, repartidos y de
  capa de aplicación van a cabezas propias (otra unidad de observación).

## 🆕 Entradas DAY 289

### DEBT-SNIFFER-WINDOW-AGG-INCREMENTAL-001
**Severidad:** 🟡 P1 (rendimiento) — **Estado:** ABIERTO DAY289
`TimeWindowAggregator::get_window_stats` recorre todo `events_` e inserta IPs y puertos en
`unordered_set` locales: O(eventos en ventana) por llamada. Tras [WINSTATS-CACHE-D289] se llama una
vez por evento, pero con el búfer al tope (10 000) sigue siendo el mayor coste en espacio de usuario a
1000 pps. Propuesta: agregador incremental (contadores por IP/puerto con alta y caducidad), O(1) por
evento. Estimación DAY289: ~2× (~600 ev/s). Medir con `day289_anillo_medir.sh`.

### DEBT-ML-DETECTOR-EVENT-PER-PACKET-001 (actualización DAY289)
Pasa a EN CURSO como emisión por flujo desde el sniffer (palanca 1 de §4.2). Medido DAY289: techo del
consumidor ~305 ev/s tras la caché de ventana; un flood realista no cabe emitiendo por paquete.

### DEBT-SOURCE-IP-DISPERSION-KEYED-001
**Severidad:** 🟢 P2 — **Estado:** ABIERTO DAY289 (decisión de Alonso: se sigue calculando)
Hoy cuenta IPs distintas (origen y destino) de TODO el tráfico de 30 s, sin víctima ni dirección. Lo
leen la columna 78 de `csv_event_writer` y, vía extractor propio del ml-detector, el bosque viejo.
Redefinir con clave al trabajar cada cabeza: abanico de entrada por víctima (DDoS distribuido; posible
HyperLogLog por víctima en eBPF) y abanico de salida por origen (escaneo, lateral, ransomware).

### DEBT-SNIFFER-TOLOWER-PER-EVENT-001
**Severidad:** 🟢 P2 — **Estado:** ABIERTO DAY289
`tolower` ~4 % del perfil a 100 y 1000 pps en un hilo del sniffer distinto del consumidor: trabajo de
cadenas por evento. Localizar el llamador y quitarlo del camino caliente.

### DEBT-VAGRANT-PERF-TOOL-001
**Severidad:** 🟢 P3 — **Estado:** ABIERTO DAY289
`linux-perf` instalado a mano en el defender. Si se queda como herramienta de medida, al
Vagrantfile. Notas: en perf 6.1 la clave por hilo es `--sort pid`; las pilas DWARF no se resuelven
(revisar símbolos de depuración o frame pointers en el perfil de medida).

### DEBT-DATASET-LAB-GENERATORS-SHARED-001
**Severidad:** 🟢 P3 — **Estado:** ABIERTO DAY289
`gen_reflection.py` lee argv al importarse; `gen_benign_dns_ntp.py` copia sus funciones. Extraer un
módulo común sin alterar los sha256 de los pcaps ya publicados en el MANIFEST.

### DEBT-REPO-BAK-FILES-TRACKED-001
**Severidad:** 🟢 P3 — **Estado:** ABIERTO DAY289
`sniffer/src/userspace/ml_defender_features.cpp.bak.day79` está trackeado y aparece en los `git grep`.
Retirarlo del árbol (queda en la historia).

### DEBT-SENSOR-LAN-INGRESS-NO-RESPONSES-001
**Severidad:** 🟡 P1 (diseño) — **Estado:** ABIERTO DAY289
Medido: el XDP de ingreso en la cara LAN ve las consultas salientes de los clientes pero nunca sus
respuestas (entran por la WAN). Una reflexión real contra la LAN también llegaría por la WAN.
Distinguir respuesta no solicitada de legítima exige ver las consultas: sensor en ambas caras o
correlación con el sentido contrario. Afecta al diseño de reflection_signature.

### DEBT-DISTRIBUTED-SHARDING-BY-VICTIM-001
**Severidad:** 🟢 P2 (diseño, producción) — **Estado:** ABIERTO DAY289
Reparto sniffer → N ml-detector: por clave de víctima (IP destino) para que cada instancia vea el
estado completo de sus víctimas; un reparto aleatorio rompe los rasgos agregados. El dimensionado real
(cuántas instancias por instalación) exige hardware y carga distribuida reales, x86 y ARM.

### DEBT-DDOS-RATE-THRESHOLD-PER-DEPLOYMENT-001
**Severidad:** 🟡 P1 (diseño, abierto) — **Estado:** ABIERTO DAY289, SIN DECIDIR
Medido: reentrenando con contraste, para la reflexión UDP el modelo se reduce a un umbral absoluto de
victim_pps (salto 20→25 pps idéntico en todas las familias), fijado por las tasas del dataset. Opción a
valorar: el modelo aprende forma y salto relativo (régimen caliente) y el umbral absoluto es un
parámetro medido por despliegue (criterio DAY284).

### NOTA DAY289 — corrección al prompt DAY288
`STAT_RESERVE_FAIL` (stats[1]) existe desde DAY275 [RING-LOSS-D275:RESERVE]; el prompt DAY288 lo daba
por no instrumentado.

## DAY290 — hallazgos laterales (medidos; fuera del PR de la cabeza DDoS salvo indicación)

**PR propio inmediatamente después de la cabeza DDoS (decisión de Alonso):**
- DEBT-SNIFFER-FLOW-EXPIRY-001: `ShardedFlowManager::cleanup_expired_flows` no se llama nunca (timeout
  120 s letra muerta) y es O(n²) (`lru_queue->remove` sobre std::list con `lru_pos` disponible). Barrido
  desde la cola de la LRU en O(caducados), periódico, con lock por shard corto. El timeout es parámetro del
  contrato de rasgos (reinicia `flow_packet_count`): al entrar, repetir la batería DDoS.
- DEBT-SNIFFER-FLOWTABLE-CONFIG-001: `shard_count=16`, `max_flows_per_shard=10000`, `flow_timeout_ns`
  hardcodeados en ring_consumer.cpp:142-145 → sniffer.json con validación estricta (ausente o inválido ⇒
  no arranca).
- DEBT-CONFIG-JSON-AUDIT-001: todos los JSON de componentes con `_doc` (rango, formato, límites) y lectura
  estricta; límites inferidos con pruebas.

**Memoria / robustez:**
- DEBT-SNIFFER-FLOWSTATS-UNBOUNDED-001: 6–8 vectores por flujo crecen sin límite en flujos largos.
  Medido: 1,7–2,2 kB por flujo de 1 paquete; techo con LRU llena ~270–350 MB. Bajo flood la LRU expulsa
  el estado de flujos legítimos (borrado de historia).
- DEBT-SNIFFER-STATS-COPY-001: `get_flow_stats_copy` copia todos los vectores en cada evento (O(n) oculto).
- DEBT-SNIFFER-UNBOUNDED-QUEUES-001: `processing_queue_` y `send_queue_` son std::queue sin límite: sin
  contrapresión y sin visibilidad (ZMQ-DROP solo cuenta el envío final).

**Agregador / otras cabezas (con datos de esas cabezas, por el principio "agregador propio si lo piden los datos"):**
- DEBT-AGG-SHARED-RANSOMWARE-001: traffic (4) e internal (4) + `source_ip_dispersion` leen el
  TimeWindowAggregator del procesador de ransomware; su pasada O(10 000) bajo mutex bloquea al hilo del anillo.
- DEBT-AGG-WINDOWSTATS-MIXED-001: `get_window_stats` mezcla src y dst en `unique_ips` y `unique_ports`.
- DEBT-AGG-CAP-RATE-SKEW-001: deque con tope 10 000 y expulsión solo por tamaño ⇒ a 1000 pps la ventana
  "de 30 s" cubre ~10 s: rasgo dependiente de la tasa.
- Emisión por víctima (contrato v3) junto con el agregador incremental.

**Higiene:**
- DEBT-SNIFFER-PLUGIN-DOUBLE-001: bloque de plugins duplicado en process_raw_event con
  PLUGIN_LOADER_ENABLED activo (doble invocación, doble cuenta de descartes).
- DEBT-SNIFFER-PAYLOAD-UNUSED-001: análisis de carga sin consumidor (hoy solo con verbosidad BASIC+):
  cablearlo al protobuf o retirarlo.
- Ficheros muertos trackeados: `ml_defender_features.cpp.bak.day79`, `sharded_flow_manager_fix*.{hpp,cpp}`,
  `.original`.
- DEBT-GATE-PROFILE-MISMATCH-001: `pipeline-build PROFILE=production` + `test-components` sin PROFILE
  ⇒ tests sobre build-debug sin avisar. Hacer que el gate falle o avise si el perfil no coincide.

**Medida:**
- day289_anillo_medir.sh: la línea `top -H` es inválida para el hilo principal (41–67 % fantasma; kernel
  0,0 %) y `--sort tid` falla en perf 6.1. Sustituir por `day290_cpu_hilos.sh` (/proc) y `--sort pid`.
- Caracterizar el techo del anillo en HARDWARE REAL con ≥3 corridas por tasa y dispersión (en la VM, a
  1000 pps: 43 % y 29 % con el mismo binario).
- udpB: exactamente 2 filas por flujo (máx. 4) sin explicar. dns/ntp: conteos idénticos (misma secuencia
  de puertos del generador).

## DAY291 — hallazgos laterales y deuda (fuera del PR de la cabeza DDoS salvo indicación)

**PR de configuración (justo después de la cabeza DDoS):**
- DEBT-CONFIG-POLICY-001: aplicar a TODOS los componentes la política DAY291 (ausente / tipo erróneo /
  fuera de rango ⇒ defecto validado + `[CONFIG-DEFAULT]`, el proceso arranca). Hoy `config_manager.cpp`
  del sniffer toma defectos en SILENCIO (`kernel_json.get(campo, defecto)`) y no valida nada.
- DEBT-CONFIG-REMINDER-001: recordatorio periódico al admin mientras haya campos con defecto aplicado.
- DEBT-CONFIG-CHECK-001: `--check-config` local (validar el JSON antes de desplegar, sin arrancar).
- DEBT-CONFIG-JSON-AUDIT-001 (ya existente): `_doc_*` con tipo, rango, defecto y significado en todos los JSON.

**Enterprise (producción distribuida, lejos):**
- `--check-config` distribuido vía etcd-clients, lanzable desde un LLM maestro, con el estado de cada instalación.
- LLM maestro que lee los logs de cada despliegue, detecta `[CONFIG-DEFAULT]`, avisa al admin y propone el
  valor documentado como óptimo; si el admin no responde en un plazo prudencial, lo corrige él dejando
  constancia (fecha, hora, motivo). El rango documentado es el LÍMITE DURO para cualquier actor automático;
  todo cambio auditado y reversible.
- Pruebas automáticas recorriendo valores exóticos DENTRO del rango para encontrar los valores medidos
  óptimos por hardware de cada instalación.
- Cambio de configuración en caliente (local y distribuido): aún no existe.

**EWMA por víctima / cabeza DDoS:**
- DEBT-TOOLS-H2-EQUIV-001: `scripts/d286_h2_equiv.py` lleva la fórmula SIN histéresis; retirarlo o
  actualizarlo (hoy lo sustituye `scripts/d291_paridad.py`).
- DEBT-DDOS-COLD-VICTIM-001: una víctima atacada en frío (< 30 ventanas vistas) no entra en bajo_presion y
  el ataque se absorbe como antes. La condición de clave caliente se queda (sin ella el ambiente da 10×
  episodios); medir y diseñar una entrada específica para claves frías.
- DEBT-DDOS-PULSE-001: ataques en pulsos (ráfagas cortas repetidas): medir entrada/salida de bajo_presion
  por pulso con la histéresis.
- DEBT-DDOS-AMBIENT-CLEAN-001: el "ambiente" de `ddos_windows.csv` mezcla destinos de replays viejos
  (Neris/CTU); capturar ambiente limpio para medir el coste real en falsos positivos.
- DESIGN-REFLECTION-UNSOLICITED: la señal clásica de reflexión es "respuesta sin pregunta previa"; en la
  topología actual el sensor no ve las consultas salientes emparejadas. Respuestas DNS legítimas grandes
  (DNSSEC/TXT) y reflexión son indistinguibles paquete a paquete.
- DESIGN-FIREWALL-REFLECTORS: en reflexión, las IP de origen son reflectores (servidores inocentes);
  decidir qué se bloquea en el paso 5 (fusión + firewall).

**Laboratorio:**
- DEBT-SNIFFER-READER-STARTUP-001: tras un reinicio inmediato del pipeline, el lector tardó ~2 min en
  publicar la primera ventana (`sondeos_30s=0`); la compuerta de estabilidad esperó. Sin medir la causa.
- DEBT-LAB-ALIAS51-001: el alias 192.168.100.51 del client no persiste; provisionarlo en el Vagrantfile
  (y el receptor TCP) para que las corridas en caliente sean reproducibles.

## DAY292 — batería caliente, reentrenamiento y deuda destapada

**Dataset de la cabeza DDoS (para iterar, ver docs/ml-heads/consejo_day292.md):**
- DEBT-DDOS-DATASET-SIGNATURE-001: los generadores producen tamaños FIJOS por familia (ntp 482, dns 1442, syn 54) ⇒ el modelo
  aprende firmas, no comportamiento (familia fuera: sin ntp ~0 %). Tamaños aleatorios y benigno que solape tamaños de ataque.
  Medido: una respuesta DNS legítima de 1442 B marcada como ataque (modelo A).
- DEBT-DDOS-DATASET-TCP-BENIGN-001: TCP benigno solo en las corridas SYN ⇒ "sin syn" marca ~99 % del inocente TCP.
  Base mixta UDP+TCP en todas las corridas.
- DEBT-DDOS-DATASET-BASE-VOLUME-001: base siempre 10 pps ⇒ victim_rate_ratio y victim_pps colineales; el modelo B eligió un
  umbral absoluto de ~30-40 pps fijado por las tasas del lab. Bases de 10/50/200 pps.
- DEBT-DDOS-COLD-VICTIM-001 (ampliada): con el modelo relativo, víctima sin historia (< 30 ventanas) ⇒ recall 0-13 % en frío.
  Opción: regla de respaldo solo mientras la clave está fría.

**Detección:**
- DEBT-DDOS-ONSET-LATENCY-001: la foto de víctima es de la ventana de 1 s anterior ⇒ latencia de detección 0,5-1,5 s y filas
  de arranque indistinguibles (D4 las saca del entrenamiento). Opción: estimación de ventana parcial o ventanas sub-segundo.
- DEBT-DDOS-ENTRY-PHASE-001: el ratio durante el ataque varía hasta ~17 % según la fase de entrada (ventana parcial < K_in
  absorbida con α rápido). En la práctica K_in=3 deja fuera 3× y deja entrar 4×.
- DEBT-FIREWALL-PACKET-DECISION-001: el modelo decide por paquete; antes de cablear el firewall, política k-de-n o por
  víctima para no bloquear por un FP aislado (paso 5).

**Lab / herramientas:**
- CERRADA DAY292: day292_post.sh registraba antes de medir (registro huérfano si la medida fallaba). Ahora mide primero.
- day292_base_medir.py no filtraba dst .1 (conclusión errónea "el TCP de ambiente no comparte clave"; corregida).
- Identificar ambiente_victima (~90 filas/corrida de otros orígenes hacia .1: quién y qué protocolo) y las 105 filas de
  centinela del ambiente.
- Piloto TCP: 1433/1500 segmentos (hipótesis Nagle en atasco de la VM); no se repitió en la batería (2103-2104 por corrida).
- El CSV del escritor incluye event_kind=2 (EVENT_KIND_RANSOMWARE_WINDOW); las medidas filtran kind=0.
- Fast alerts: 0 en las corridas SYN calientes (frío: 2-4). Para el paso 4.

## DAY292 — tras el Consejo (síntesis en docs/ml-heads/consejo_day292_sintesis.md)
- DEBT-DDOS-COLD-SUSTAINED-001: medir si un ataque sostenido a víctima fría se detecta alguna vez (hipótesis: la EWMA lo
  absorbe con α rápido antes de llegar a 30 ventanas). Bloque 1d sobre las corridas frías de DAY288; después fase D de la v3.
- DEBT-FIREWALL-PER-VICTIM-001: la mitigación (drop temporal) es por VÍCTIMA, no por origen (en reflexión el origen es un
  reflector). El firewall-acl-agent bloquea hoy por IP de origen con reincidencia (RECIDIVISM-D276): rediseñar en su PR.
- DEBT-DDOS-STATS-SEEDS-001: repetir los entrenamientos con varias semillas y varios splits por corrida; intervalos.
- DEBT-DDOS-RATES-UNSEEN-001: tasas no vistas por interpolación (45/75/150) en la batería v3.
- DEBT-DDOS-LONG-ATTACK-001: ataque largo (horas) bajo τ=3600 s y segundo ataque posterior (pregunta de DeepSeek; refutada
  solo para 90 s).
- DEBT-LAB-RING-CEILING-001: el techo del consumidor (~305 ev/s) limita las bases de la v3 a ~250 pps totales.
- DEBT-LAB-BATTERY-RUNNER-001: ejecutor desatendido de baterías desde el Mac.
- El PR feat/ddos-head-contract cierra con el firewall en SOMBRA (registra final_decision y lo que habría bloqueado).
- DEBT-DDOS-EWMA-WARMUP-FREEZE-001 (GLM): congelar la EWMA en el suelo hasta que la clave tenga 30 ventanas; simular offline
  sobre ventanas frías; si se cumple la predicción (frío 60/100 ~90-100 %), parámetro en sniffer.json con defecto validado.
- DEBT-DDOS-COLD-RECAPTURE-001: re-capturar el frío con el binario actual (posterior a DAY290/291).
- DEBT-DDOS-FACTORIZED-001: modelo factorizado (estado de presión + clasificador condicional) frente al plano.
- DEBT-DDOS-SLOW-RAMP-001: rampas lentas (ratio ≈ 1+1/(αT)) invisibles por diseño: medir en v3 o declarar fuera de alcance.
- DEBT-DDOS-SRC-NEWNESS-001: rasgo victim_src_newness (contrato v2.1); requiere pcaps multi-origen.
- DEBT-FIREWALL-SATURATION-BREAKER-001: disyuntor de saturación (> 20 % marcado > 10 s ⇒ alarma + solo modo suave).
- DEBT-DDOS-BENIGN-BULK-001: benigno bulk (pocos flujos, muchos paquetes, minutos) y ataque de flujo largo en la v3.

## DAY293 — bloque 1 offline (docs/ml-heads/bloque1_day293.md)
- DEBT-DDOS-EWMA-WARMUP-FREEZE-001: CERRADA, medida y no adoptada (1d; D10).
- DEBT-DDOS-COLD-SUSTAINED-001: CERRADA con resultado: con la pizarra actual, un ataque constante sobre una víctima sin historia
  es invisible para el estado de presión (0/15 corridas frías). Va al paper como límite.
- DEBT-DDOS-BOARD-SNAPSHOT-001: foto de la pizarra por víctima al parar y recarga al arrancar; firmada y cifrada con clave en
  Vault aprovisionada en `make provision-crypto`; antigüedad máxima y ruta en sniffer.json con defecto validado; sin rotación
  por ahora (D11). PR propio, después de la cabeza DDoS.
- DEBT-DDOS-COLD-ADMIN-RULE-001: regla fría declarada por el admin en el JSON, fuera del modelo (D12).
- DEBT-DDOS-STAGE2-BEHAVIOUR-001: rasgos de comportamiento por origen para la etapa 2 (cuota del origen en los pps de la víctima,
  novedad del origen): contrato v2.1. La etapa 2 actual separa por firmas de tamaño del lab (1b).
- DEBT-DDOS-ENCAPS-001: el factorizado es frágil ante encapsulación (+78 B ⇒ FP inocente durante 24 %): aumento de datos en v3.
- DEBT-DDOS-SATURATION-BREAKER-001: redefinir el disyuntor de saturación (tal como se propuso salta en todo ataque real).
- DEBT-DDOS-V3-BENIGN-SURGE-001: la v3 debe incluir subidas benignas ≥ 4× sin ataque: único origen posible de eventos de
  bloqueo falsos con mitigación por víctima; la política (D14) no está validada frente a FP sin ellas.
- DEBT-CONFIG-DEFAULTS-PRODUCTION-001: los valores por defecto de todos los JSON son de laboratorio; un despliegue real exige un
  juego optimizado, documentado y consensuado con el personal profesional de la instalación.

## DAY293 — bloque 2 (cableado en sombra)
- DEBT-EVENT-TIMESTAMP-TIMEBASE-001 (MEDIDO en el E2E): event_timestamp lleva DOS bases de tiempo. Eventos de flujo:
  segundos desde el arranque de la VM (monotónico, ~33900 s). Otros eventos (cada ~30 s, probablemente ventana ransomware):
  epoch (~1,79e9 s). Mezclarlos congeló el reloj de la sombra del firewall (corregido: solo eventos de flujo). Revisar todo
  lo que ordene o una por tiempo de evento: bronce correlation_v1 (flow_start_sec), oro, grafo. PR propio.
- DEBT-PIPELINE-START-ALIVE-001: make pipeline-start no detecta un pipeline vivo (falla con "duplicate session" a mitad y
  deja corriendo los binarios viejos). Debe avisar o parar antes de compilar/arrancar.
- DEBT-FIREWALL-CONFIG-SILENT-DEFAULTS-001: get_optional del firewall aplica defectos en silencio y convierte tipos sin
  avisar (cubierto por el parser común de arranque, DEBT-CONFIG-CHECK-001).
- DEBT-FIREWALL-RATELIMIT-RULE-001: en modo real el firewall instala un límite de conexiones TCP nuevas (100/60 s -> DROP)
  independiente de las cabezas; revisar en el PR de la mitigación por víctima.
- DEBT-DDOS-V2-MODEL-ID-001: kModelName/kModelVersion de ddos_v2 escritos a mano en ddos_v2_head.hpp; que los emita el exportador.
- Registro para el paper: hasta DAY293 el firewall del lab corría con dry_run=false y bloqueaba IPs de ORIGEN por level1.
- DEBT-LAB-VM-NTP-001: sincronizar por NTP (chrony) los relojes de las VMs del Vagrantfile (defender, client, sensores).
  Medido DAY293: el client va ~14 s por detrás del defender. No causa el fallo de la sombra (todo lo marca el defender),
  pero complica cruzar logs entre VMs. Hacerlo en el aprovisionamiento (Vagrantfile / provision.sh), no a mano.

## DAY294 — relojes del lab
- DEBT-LAB-VM-NTP-001 CERRADA [ARGUS-LAB-NTP-D294]. Rediagnóstico medido: chrony YA estaba aprovisionado en todas las VMs.
  Causa real: el client no tiene salida a Internet por diseño (ruta por defecto via 192.168.100.1 tras client-setup), pierde
  sus fuentes NTP (Reach 340 -> 0) y su reloj corre suelto (Residual freq +1619 ppm, ~1,6 ms/s -> los ~14 s de DAY293).
  Arreglo: el defender sirve la hora a 192.168.100.0/24 (allow + local stratum 10); el client usa server 192.168.100.1
  (provisioner nuevo client-ntp); makestep 1 -1 en ambas (salto si desfase > 1 s, p. ej. tras suspender el portátil).
  Medido: client ^* 192.168.100.1, última muestra -1,5 us (+-17 ms); el defender lista a .50 en chronyc clients.
  Aplicable sin reaprovisionar todo: vagrant provision defender --provision-with ntp-sync; vagrant provision client --provision-with client-ntp.
- Nota: Vagrantfile:182 `iptables -t nat -A POSTROUTING -o eth1 -j MASQUERADE` es regla muerta (eth1 = 192.168.56.20 host-only,
  sin Internet; 0 paquetes). El client sin Internet es diseño del lab (comentario de client-setup). No se toca.
- [FW-DRYRUN-VERIF-D294] ARREGLADO: con dry_run=true el firewall no crea los ipsets pero la verificación del Day 52
  (main.cpp) exigía que existieran -> [FATAL] y moría al arrancar en un kernel limpio (tras rearrancar la VM). Ahora en
  dry_run la verificación se omite con aviso [DRY-RUN]; en modo real, mismo FATAL. Ayer no se vio porque los ipsets
  seguían en el kernel de corridas con dry_run=false.
- DEBT-PIPELINE-START-COMPONENT-DOWN-001: make pipeline-start termina "bien" aunque un componente quede STOPPED
  (medido DAY294: firewall muerto, solo se veía en el estado final). Debe fallar o avisar en claro. Misma familia que
  DEBT-PIPELINE-START-ALIVE-001.
- E2E DAY294 de la sombra DDoS (ntp 60 + base .51, VMs sincronizadas por NTP): 1 INICIO (2 s de reloj de eventos tras el
  primer DROP), 1 FIN (29,3 s tras el último DROP, hold=30), origenes solo 192.168.100.50:5357, 0 del inocente .51,
  p1_min 0,96. Último DROP en el defender 05:01:11,05 UTC frente a fin_ataque del client 05:01:11. Evidencia en
  logs/lab/day294/ (sin trackear).
- Corrida benigna DAY294 (day294_benigna_client.sh): 0 INICIO; 2 DROP aislados (dns30, dns100) absorbidos por k=3/5.
- DEBT-FIREWALL-NONFLOW-EVENTS-001: bajo dnsperf el firewall recibe ~37 eventos/s que no son de flujo (antes ~1 cada 30 s).
  Identificar el tipo (event_kind) y quién los emite.
- DEBT-SHADOW-EVENT-CLOCK-LAG-001: durante dns100 el reloj de eventos de flujo de la sombra avanza ~0,55 s por s de
  pared y recupera después (6315->6351 en un resumen). ¿Retraso de cola (sniffer/ml-detector/ZMQ) o semántica de
  event_timestamp? Afecta a time_to_block bajo carga. Medir junto a DEBT-EVENT-TIMESTAMP-TIMEBASE-001.
- EMECAS+++ DAY294 cayó en test-parquet: 2026-10-01.parquet con 36904 de 37283 filas (99 %) con timestamp_utc_ns
  MONOTÓNICO (884 s - 12567 s desde el arranque), misma familia que DAY281 (2026-09-25.csv) y
  DEBT-EVENT-TIMESTAMP-TIMEBASE-001. No es regresión de feat/ddos-head-contract (datos del lab de DAY284).
  CSV y Parquet a logs/lab/quarantine_d294/.
- DEBT-PARQUET-VALIDATOR-FIRST-ROW-001: validate_roundtrip.py solo comprueba timestamp_utc_ns de la PRIMERA fila de
  cada fichero; esconde filas monotónicas en el resto y solo destapa el problema cuando un fichero empieza por una.
  Debe comprobar todas las filas (o contar y fallar con el recuento por fichero).

## DAY294 — tras el Consejo (decisiones D15-D22 en docs/ml-heads/consejo_day294_sintesis.md)
- fix/event-timestamp-timebase (EN CURSO): DEBT-EVENT-TIMESTAMP-TIMEBASE-001 por D16 (monotónico + ancla + CLOCK_STEP
  + boot_id/node_id/seq), D17 (retraso enq/deq, eventos por tipo; cierra DEBT-SHADOW-EVENT-CLOCK-LAG-001 y
  DEBT-FIREWALL-NONFLOW-EVENTS-001 si se explican), DEBT-PARQUET-VALIDATOR-FIRST-ROW-001, y D15 como aceptación.
- DEBT-DDOS-V2-AUDIT-TWIN-001 (A2): corrida gemelo .61; reformular "0 del inocente" como discriminación por tipo de tráfico.
- DEBT-DDOS-V2-ACCOUNTING-001 (A1): 5357 DROP frente a un máximo de 5292-5352 posibles; ¿duplicados?
- DEBT-DDOS-V2-LONG-ATTACK-001 (A5): ¿la EWMA absorbe un ataque largo y la sombra da FIN en mitad?
- DEBT-DDOS-V2-WARM-BASELINE-001 (A6): solo medido con víctima en el suelo de 10 pps.
- Rama de medidas y modelo (después): D18 batería v3 con ejes, D19 rasgos por origen, D21 disyuntor, D20 mitigación
  real (tras familia fuera > 60 %). D22 calibración con cliente, en paralelo.
- Semana del 2026-10-12: PR propio de limpieza de scripts de la raíz (inventario, git grep de referencias, git mv a
  scripts/lab/ o scripts/archive/, EMECAS+++) y README.md actualizado.

## DAY295 — contrato temporal v1 (rama fix/event-timestamp-timebase; docs/timebase/contrato_temporal_day295.md)
- DEBT-LAB-CHRONY-NO-AUTOSTEP-001: tras suspender el Mac, chrony del defender detectó 257,6 s y CORRIGIÓ
  GRADUALMENTE 14 min pese a makestep 1 -1 (el client sí saltó solo, 4 min después de detectarlo). Mitigación: regla del
  lab + target lab-clock-step (en esta rama). Evidencia: journals de chrony del 2026-10-12.
- DEBT-SNIFFER-VARIANT-B-TIMEBASE-001: main_libpcap.cpp no estampa time_context y sella event_timestamp con
  system_clock al EMITIR (no al capturar). Sus eventos llegan al firewall como sin_time_context.
- DEBT-SYNTHETIC-TOOLS-TIMEBASE-001: synthetic_sniffer_injector y generate_synthetic_events no cumplen el contrato v1
  (sin time_context). Útiles además como prueba de las 8 causas de anomalía del firewall.
- DEBT-SNIFFER-CONFIG-TRIPLE-COPY-001: SnifferConfig -> StrictSnifferConfig -> SnifferConfig copiados a mano campo a
  campo (config_types.cpp, main.cpp:593, ~60 asignaciones). Un eslabón olvidado = defectos en silencio.
- DEBT-TIMEBASE-COMMON-001: timebase_lite.hpp del firewall duplica read_boot_id y mono_now de sniffer/timebase.hpp;
  unificar en common/.
- DEBT-FIREWALL-SHADOW-WINDOW-MS-001: la ventana de la sombra es 1 s fijo (mono_ns / 1e9). Hacerla configurable
  (window_ms) exige recalibrar m, k/n y hold_windows: rama de calibración.
- DEBT-TIMEBASE-MULTINODE-001: la v1 supone sniffer y firewall en el mismo nodo (retraso_otro_boot = anomalía). El
  modo distribuido necesita reloj de la sombra por productor y retraso sin restar relojes de nodos distintos.
- DEBT-FLOWUID-TIMEBASE-VERIFY-001 (HIPÓTESIS, sin medir): con flow_start_time monotónico, la ventana de flow_uid de
  aRGus no podía coincidir con la de Suricata/Zeek para el mismo flujo. Verificar en el grafo con bronce nuevo (epoch)
  y revisar las medidas pasadas que usaran flow_uid o tiempos entre sensores.
- DEBT-PARQUET-VALIDATOR-FIRST-ROW-001 (sigue abierta): validate_roundtrip.py lee solo la fila [0].
- DEBT-EVENT-ID-COLLISION-001 (sin cambios, fuera de esta rama): reacuñar con boot_id/seq resolvería la colisión pero
  empeoraría la reproducibilidad entre replays (consulta al Consejo DAY180, sin síntesis). Diseño propio.
- DEBT-COUNCIL-DUP-HOOK-001: en 3ad52bac entraron 8 copias idénticas de la plantilla del Consejo (sha 419dc4d1),
  corregido en 69071d1b; segunda vez tras DAY292. Hook pre-commit que rechace ficheros consejo_* idénticos en el índice.
- Aviso del escáner de secretos en cada commit: "Unrecognized key in config: paths_ignore".
- Para el PR de limpieza de la semana: firewall-acl-agent/proto/network_security.pb.h es una copia muerta (CMake usa
  ${CMAKE_BINARY_DIR}/proto); avisos de graphify en PR #143 sobre day287/288_*.sh (mkdir que falta, división por cero
  en awk, PIDs no guardados, glob vacío).
- Los logs de /vagrant/logs/lab/ se acumulan entre arranques (líneas de arranques anteriores al buscar).
- FUTURO (Alonso): instalación inmutable: sin compiladores, editores ni salida al exterior en el sitio; cambios solo
  por artefactos firmados con hash autorizado. Avisos [TIMEBASE-ANOMALIA] y [CONFIG-DEFAULT] hacia el admin (colores,
  Discord, correo) y LLM maestro que actúa tras un tiempo configurable, con override humano (ver DAY291).

## DAY296 — fix/event-timestamp-timebase (contrato temporal v1, aceptacion parcial)
Hecho y medido (detalle en docs/timebase/contrato_temporal_day295.md §8):
- lab-clock-step (Makefile), probado OK y en fallo. D17 tramos sniffer_mld / mld_interno / mld_fw + causas 8 y 9.
- [LOG-LEVEL-D296] logging.level del firewall conectado (defecto info): retraso medio 14-39 -> 3,3-5,9 ms.
- [BUILD-PROFILE-D296] set-build-profile.sh con los perfiles del Makefile. Lab: PROFILE=production tambien al arrancar.
- DEBT-PARQUET-VALIDATOR-FIRST-ROW-001 CERRADA: todas las filas; 32 dias monotonicos borrados (decision de Alonso).
- [BRONZE-FASTALERT-D296] fast-alerts fuera del bronce hasta que sean fiables (decision de Alonso).
- Saltos +-5 s en ataque, correccion gradual provocada y suspension real: aceptados (ver §8 del contrato).
- Disco del Mac: 38 -> 199 GiB libres (RanSMAP, UNSW-NB15, TON_IoT y 9 boxes sin uso; docs/borrados_datasets_day296.md).

Pendiente en esta rama (DAY297): D15 A1 contabilidad, A2 gemelo .61 (10 y 60 pps), A5 ataque largo (primero offline);
EMECAS+++, PR, merge.

Deudas nuevas:
- DEBT-LAB-RUNTIME-STANDARD-001 (RAMA PROPIA tras esta, decision de Alonso): una sola forma de fijar perfil, ruta de config y
  nivel de log en todos los componentes. Incluye: PROFILE vs build-active (DEBT-PROFILE-COHERENCE-001); build-debug escrito a
  mano en Makefile 712, 1385, 1416, 1517, 1519, 1539; argus-network-isolate compila Debug fijo; config del firewall via enlace
  en /etc/ml-defender; revisar logging.level en sniffer y ml-detector (hipotesis: tambien escriben DEBUG a vboxsf, tramo
  sniffer_mld); doble vaciado por linea del logger del firewall; aviso periodico de [CONFIG-DEFAULT]; ficheros .hpp.broken en
  firewall-acl-agent/include; en el client, /vagrant/*.sh da Permission denied (montaje sin noexec; causa sin medir).
- DEBT-FW-IPSET-TESTS-SKIPPED-001 (RAMA PROPIA, decision de Alonso): 21 IPSetWrapperTest saltadas en test-components
  (sospecha: dry_run / ipset). ¿Han corrido alguna vez en el lab?
- DEBT-TIMEBASE-VALIDATOR-UNITTEST-001: tb_validar_time_context (10 causas) sin pruebas unitarias; solo E2E.
- DEBT-SHADOW-FIN-EVENT-DRIVEN-001: el FIN de la sombra solo se emite al llegar un evento; en silencio se retrasa sin limite.
- DEBT-SNIFFER-RANSOM-WINDOW-WALLTS-001: ring_consumer.cpp:1534 sella event_id/event_timestamp de la ventana de ransomware
  con system_clock al emitir, no con epoca derivada del contrato v1.
- DEBT-TIMEBASE-ORDER-OBSERVABILITY-001: producer_seq no aparece en ningun log ni en el bronce; el orden no es verificable.
- DEBT-TIMEBASE-ANCHOR-PERIOD-001: anchor_period_s = 1,0 -> tras un salto, hasta 1 s de flujos con el ancla vieja.
- DEBT-PARQUET-ML-TIMESTAMP-HISTORIC-001: revisar analisis pasados que usaran timestamp_utc_ns del Parquet del ml-detector
  (89 % monotonico desde 2026-03-08; datos ya borrados).
- DEBT-BRONZE-FASTALERT-ZERO-START-001 (mitigada): volver a incluir las fast-alerts cuando sean fiables, con epoca derivada.
- DEBT-FIREWALL-NONFLOW-EVENTS-001: muy probable que sean fast-alerts (~1 por paquete DNS); confirmar por event_kind.
- DEBT-LAB-CHRONY-NO-AUTOSTEP-001 (matizada): en DAY296 chrony salto (+134 s) tras ~2 min; en DAY295 corrigio gradualmente.
- Disco (decision de Alonso pendiente): Kali 62 GB, tdh-engine 16 GB, VMs experiment-* 11 GB, recrear argus-wazuh (76 GB;
  medir antes el uso interno), logs/rag 11 GB (rag deprecado; ver si rag-security lo lee), zips de CICDDoS2019 10,4 GB.
- DEBT-HARDENED-REVERIFY-001: volver a pasar `make hardened-full` desde VM destruida (ultimo verde: abril 2026, DAY134;
  desde entonces cambiaron proto, perfiles de compilacion y contrato temporal) antes de documentar la imagen endurecida.
- DEBT-APPARMOR-DUPLICATE-PROFILES-001: dos juegos de perfiles AppArmor (security/apparmor/ con 7, tools/apparmor/ con
  6 de nombre antiguo ml-defender-*). Medir cual instala setup-apparmor.sh y retirar el otro.
- DEBT-FALCO-RULES-COUNT-001: setup-falco.sh tiene 11 reglas; en DAY133 se acordaron 13 (10 + 3 del Consejo:
  config tamper, sustitucion de modelos/plugins, AppArmor tamper). Comprobar cuales faltan.
- Falco detecta pero no responde: capa de respuesta (Falco -> firewall-acl-agent con respuesta por regla), futura.

## DAY297 — fix/event-timestamp-timebase (aceptacion D15: A1, A2, A5; contrato temporal, anexo 9)
Hecho:
- Contadores de producer_seq en el firewall ([TIMEBASE-SEQ-D297] + detalle [TIMEBASE-SEQ-DET-D297]; test_seq_tracker
  51/51; campo ddos_shadow.seq_ventana). 0 duplicados y 0 huecos en 15262, 17129 y 26110 eventos.
- Orquestador de corridas scripts/timebase/lab_corrida.sh (+ ayudante en el defender, contabilidad, cliente del gemelo).
- A1 aceptada: cable = DROP = sombra al evento; un flujo por paquete. A2 medida: gemelo marcado igual que el atacante
  (0,9956 / 0,9917); NTP legitimo de la misma victima, 0 DROP. A5 confirmada offline contra la funcion de produccion.
- Seccion 7 duplicada del contrato temporal eliminada (heredoc mal cerrado en DAY295: una linea basura y el bloque
  repetido; contenido identico).
Cerradas por medida:
- DEBT-DDOS-V2-ACCOUNTING-001 (A1): sin duplicados ni perdidas con el binario actual (DAY294 no reconstruible).
- DEBT-DDOS-V2-AUDIT-TWIN-001 (A2): "discrimina el tipo de trafico, no el comportamiento del origen".
- DEBT-TIMEBASE-ORDER-OBSERVABILITY-001 en el firewall (secuencia visible y contada); sigue sin ir al bronce.
Deudas nuevas o cambiadas:
- DEBT-DDOS-COLDSTART-ETAPA1-001 (SIGUIENTE RAMA, decision de Alonso): warm_windows no protege la etapa 1; 32 DROP en el
  primer segundo contra el manager Wazuh (.12 -> .1 TCP). La prueba hay que provocarla (trafico en los primeros segundos).
- DEBT-DDOS-V2-LONG-ATTACK-001 (CONFIRMADA offline; misma rama que la anterior): FIN de la sombra a los 15,6-24,8 min de
  un ataque sostenido. Causa comun: la etapa 1 no consume bajo_presion. Corrida en vivo de ~20 min como antes/despues.
- DEBT-TIMEBASE-SEQ-DELIVERY-ORDER-001 (futuro proximo, decision de Alonso): flujo adelantado por la fast-alert
  siguiente; 12 casos a 120 pps. Siguiente paso: mld_recv/mld_send en el detalle.
- DEBT-SNIFFER-EVENT-ID-NOT-UNIQUE-001: event_id = ts_ns + "_" + (src XOR dst); tambien es correlation_id (grafo).
- DEBT-LAB-ENV-VMS-001: anotar en cada medida que VMs estaban levantadas (DAY297: las cinco; el trafico de Wazuh cambia
  el reposo y puede disparar el arranque en frio).

## DAY298 — etapa 1 con histéresis (rama fix/ddos-etapa1-histeresis; medidos antes y después)

**Resueltas en la rama (pendiente de merge):**
- DEBT-DDOS-V2-LONG-ATTACK-001 — RESUELTA (pasos 2+3). Antes: la EWMA aprendía con alfa lento dentro de
  bajo_presion y la etapa 1 (ratio crudo) dejaba de pasar a t = tau·ln(3(r−1)/(2r)); A5 en vivo 888,6 s
  (885,7 predichos con r medido 6,786), 84,3 % marcado. Después: EWMA congelada en presión; A5 en vivo
  sin corte, FIN a fin_ataque + 30 s, 62978/63000 = 99,97 % marcado; .51 legítimo 0 DROP (10510 pases de la
  etapa 1 rechazados por el RF). Offline: test_ddos_victim_board 13a (2 h sostenido, ratio mín 7,0).
- DEBT-DDOS-COLDSTART-ETAPA1-001 — RESUELTA salvo persistencia (paso 4). La etapa 1 consume
  DDoSFeatures.victim_state (proto campo 16): FRIO nunca pasa (frío benigno 50 pps: 200 pases antes → 0);
  clave fría con pps >= ddos_victim_ewma_abs_pps (defecto 200, seguro no óptimo) entra en presión desde la
  primera ventana (frío 300 pps: 13373 pases = 13373 marcados). Precio documentado: frío 60 pps se aprende
  como base (antes 1,2 % marcado, después 0). El pico de 140 pps de DAY297 fue tráfico real puntual (Wazuh),
  no artefacto: la primera ventana del agregador se descarta (window_ms = 0).

**Nuevas o pendientes de la misma rama (siguiente sesión, DAY299):**
- DEBT-DDOS-ESTADO-ARRANQUE-001: los eventos sellados en la ventana de arranque del lector salen sin
  victim_state (≈ 1 s de tráfico por arranque: 53 / 66 / 298 / 2 medidos). Decisión de Alonso (b): sellar
  FRIO en esa ventana y renombrar el aviso para que diga sin ambigüedad que es una anomalía de la cabeza
  DDoS (propuesta: [DDOS-V2-ANOMALIA] estado_victima_ausente). Test incluido.
- DEBT-DDOS-STATE-PERSIST-001 (paso 4): volcar el estado por víctima (ewma, seen, bajo_presion, instante)
  cada snapshot_s y en la parada si llega; restaurar al arrancar con caducidad; fallo de lectura o
  escritura = aviso y arranca igual. Sin esto, tras un reinicio todas las víctimas vuelven a frío.
- DEBT-DDOS-STATE-HMAC-001: integridad del fichero de estado (un fichero manipulado podría precargar una
  base alta y cegar la detección). Depende de la provisión de claves HMAC.
- DEBT-FW-PROTECTED-RANGES-001 (paso 5): DMZ, intranet y externos críticos en el JSON del firewall; DROP de
  la cabeza DDoS sobre un origen protegido = ALERTA_PROTEGIDO, nunca bloqueo automático.
- DEBT-DDOS-AUTO-EXIT-001: salida automática de presión si en N horas el RF no da ningún positivo para la
  víctima (requiere realimentación ml-detector → sniffer; N en el JSON). Abierta, rama de medidas y modelo.
- DEBT-DATASET-WRITER-VICTIM-STATE-001: el volcado del dataset del ml-detector no lleva victim_state ni el
  resultado de la etapa 1; hoy se miden con el resumen [DDOS-V2] del ml-detector.
- Tests de la PR: integración sniffer → proto → ml-detector en test-components; objetivo make del E2E del
  laboratorio con criterios PASA/FALLA automáticos; EMECAS+++ desde cero (recompila tools/build-production,
  que conserva el proto anterior).

**Cifras nuevas para deudas existentes:**
- DEBT-TIMEBASE-SEQ-DELIVERY-ORDER-001: seq_desorden crece con el ritmo: 0,03 % de los eventos a 60 pps,
  5,1 % (1417/27785) a 300 pps (frio_atq300_despues). seq_ventana ya es configurable en el JSON del firewall.
- DEBT-SNIFFER-FLOW-EXPIRY-001 + DEBT-SNIFFER-FLOWTABLE-CONFIG-001: confirmado DAY298 que cleanup_expired_flows
  no se llama nunca (A5 en vivo exigió pcaps sin 5-tuplas repetidas, gen_disjunto.py). Rama propia
  inmediatamente después del merge de esta (decisión de Alonso DAY298), antes de la vía rápida XDP.
- Observación del laboratorio: el sniffer arranca ~145 s después del inicio de pipeline-start; la primera
  fila del dataset llega a +140 s.

## 🆕 Entradas DAY299 [DDOS-AGG-AVISO-D299]

### DEBT-DDOS-ESTADO-ARRANQUE-001 — ✅ RESUELTA DAY299 (código b05f880c, medida e586aa31)
- Causa medida: sin foto del agregador (have_snapshot=false; la baseline no se publica) el evento salía sin
  victim_state, y además el consumidor del anillo arranca ANTES que el lector (main.cpp). El diagnóstico de
  DAY298 (window_ms==0) era incorrecto.
- Arreglo: plazo de arranque ddos_victim_arranque_ventanas (sniffer.json, [2,60], defecto 5). Sin foto dentro
  del plazo = FRIO; fuera del plazo o sin lector = sin estado + [DDOS-ARRANQUE] ERROR (sniffer) +
  [DDOS-V2-ANOMALIA] estado_victima_ausente (ml-detector, antes [DDOS-V2] sin_estado). Agregador apagado =
  [DDOS-ARRANQUE] AVISO. Línea [DDOS-ARRANQUE] primera foto por arranque.
- Medido: frío con ataque de 300 pps presente en el arranque: estado_victima_ausente 298 -> 0; primera foto a
  1015-1035 ms; 648 eventos FRIO (fast alerts incluidas); pases = marcados = 51655; DROP solo .50.
  Agregador apagado: 12 avisos, ~3000 por 10 s durante el ataque (~17900 de 18000 paquetes), 0 DROP.
- Nace docs/operaciones/GUIA_OPERACIONES.md: cada aviso al administrador tiene su sección.

### DEBT-DDOS-SNAPSHOT-STALE-001 — ABIERTA
Si el lector muere DESPUÉS de publicar, la foto se queda vieja y se sigue sellando su estado. snapshot_age_ms
viaja en el evento, pero nadie lo vigila. Propuesta: edad máxima en ventanas en el JSON, aviso y estado
desconocido al superarla.

### DEBT-HEADS-VENTANA-BASE-ARRANQUE-001 — ABIERTA (decisión de Alonso DAY299)
Todas las cabezas comparten la unidad de tiempo: una ventana base del pipeline en el JSON, y cada cabeza
expresa sus ventanas y su plazo de arranque como múltiplos. Hoy DDoS = 1 s (lector del kernel) y el
agregador de ransomware = 30 s. El plazo de arranque se generaliza a cada cabeza al certificarla, configurable
y medido.

### DEBT-LAB-FRIO-SOLAPE-001 — ABIERTA (herramienta del laboratorio)
El sniffer arranca entre ~140 y >215 s tras el inicio de pipeline-start (pipeline-start entero: 226-262 s).
Un pcap disjunto de un solo origen tiene un techo de ~64k tuplas (~210 s a 300 pps), así que una corrida fría
sin RETRASO_S puede no solapar (frio_atq300_d299: 0 paquetes del ataque vistos). Mitigado con RETRASO_S en
lab_frio.sh. De fondo: caducidad de flujos (DEBT-SNIFFER-FLOW-EXPIRY-001) o pcaps multiorigen; medir por qué
varía pipeline-start.

### DEBT-CONFIG-KERNEL-STRUCT-DUP-001 — ABIERTA
ddos_kernel_agg_interval_ms está en dos structs (sniffer/include/config_manager.hpp:96 y config_types.h:157).
Medir cuál se usa y unificar.

### Nota DAY299 a DEBT-TIMEBASE-SEQ-DELIVERY-ORDER-001
seq_desorden 6232 / 106867 = 5,8 % a 300 pps (frio_atq300_d299b), en línea con el 5,1 % de DAY298.

### DEBT-PIPELINE-STOP-GRACEFUL-001 — ABIERTA (decisión de Alonso DAY299) [SNIFFER-STOP-D299]
pipeline-stop hacía tmux kill-session de cada componente: SIGHUP, y ninguno lo trataba, así que morían sin su
parada ordenada (medido DAY299 en el sniffer: 0 líneas [Cleanup] en sniffer.log). Hecho DAY299 para el
sniffer: target sniffer-stop (SIGTERM, espera SNIFFER_STOP_GRACE_S, SIGKILL de último recurso con aviso),
pipeline-stop lo llama primero, y el sniffer trata SIGHUP como parada ordenada. Pendiente: lo mismo para
ml-detector, firewall-acl-agent y el resto (decisión de Alonso: los procesos deben hacer su parada ordenada
también ante SIGHUP). El firewall lo necesitará para volcar strike_states_ en la parada.

### DEBT-SNIFFER-SHUTDOWN-HANG-001 — ABIERTA (P1) [D299-CIERRE]
Con sniffer-stop (SIGTERM), el sniffer ejecuta su limpieza ([Cleanup], parada del lector y volcado de
parada medidos), pero NO termina en 15 s y acaba en SIGKILL (2 de 2 paradas, DAY299). Se cuelga en algún
paso posterior al lector: anillo, thread manager, ZMQ (linger) o loader eBPF. Medir qué paso es la última
línea del log antes del SIGKILL. Además, el aviso de sniffer-stop dice «sin volcado de parada», y es falso
cuando el volcado ya se hizo: corregir el texto (p. ej. «parada incompleta»). Y medir por qué la
restauración dice «volcado de hace 60 s» cuando el rearranque fue inmediato.

### DEBT-FW-IPSET-TESTS-SIN-ROOT-001 — ABIERTA (P1) [D299-CIERRE]
Los 21 IPSetWrapperTest, test_recidivism_e2e y los dos *_injection_integration hacen GTEST_SKIP sin root:
en test-components se saltan siempre. make test-firewall-e2e existe (Makefile:3058), pero ni test-all ni
EMECAS lo llaman. El camino real del ipset no lo valida ningún gate. Va con el punto 3b de la rama.

### PENDIENTE de la rama (punto 3b): drop temporal real de punta a punta [D299-CIERRE]
Decisión de Alonso DAY299: un test E2E con dry_run apagado solo durante el test, donde una IP entra en el
ipset con un drop temporal calculado y sale al vencer (basta probar el mecanismo). Antes de diseñar,
medir: (1) soporte de ipset en el kernel del defender (ver [FW-DRYRUN-VERIF-D294]); (2) qué camino toma
un DROP de ddos_v2 con dry_run=false (la sombra decide por víctima; el ipset guarda orígenes con el
timeout de RECIDIVISM-D276); (3) conmutador del JSON del firewall que se restaure siempre.

### Nota DAY299 — calibración de los valores por defecto [D299-CIERRE]
Decisión de Alonso: los defectos de la persistencia, el plazo de arranque y abs_pps son seguros, no
óptimos. Más adelante se diseñarán experimentos para hallar los óptimos de cada instalación (dependen de su
topología); los lanzarán los administradores, y aRGus dará el método y una guía.

### DEBT-SNIFFER-SHUTDOWN-HANG-001 — RESUELTA DAY300 [BACKLOG-PARADA-D300]
Causa medida: cuatro hilos dormian con sleep_for(30 s) no interrumpible y su parada hacia join():
estadisticas y procesador ransomware (ring_consumer), extraccion ransomware (RansomwareFeatureProcessor) y
heartbeat (etcd-client, este retenia el final de main). La parada tardaba 0-30 s y sniffer-stop (15 s)
acababa en SIGKILL (2/2 en DAY299). Arreglo [PARADA-INMEDIATA-D300]: condition_variable::wait_for con
predicado y notify_all tras poner la bandera (sin despertar perdido); intervalos sin cambios. Medido DAY300:
3/3 paradas ordenadas (337, 1086, 448 ms), con [Cleanup], volcado de parada, All components stopped,
Heartbeat thread stopped y Sniffer stopped correctly. Edad de restauracion exacta: -0,64 s frente a
volcado_wall_ns del CSV y el arranque del proceso; el "volcado de hace 60 s" de DAY299 era el hueco real.
Criterio aceptado: parada ordenada, sin SIGKILL, < 2 s. stats_interval_seconds validado con
[CONFIG-DEFAULT]; aviso de sniffer-stop corregido (el volcado pudo hacerse antes del SIGKILL).

### DEBT-SNIFFER-MAIN-LOOP-POLL-001 — ABIERTA [BACKLOG-PARADA-D300]
El bucle principal (main.cpp, while g_running) sondea con sleep_for(1 s) fijo: la parada ve la senal con
hasta 1 s de retraso (explica la dispersion 337-1086 ms). Arreglo propuesto: esperar la senal en lugar de
sondear (sigwait/signalfd), que elimina el numero fijo en vez de llevarlo al JSON.

### DEBT-SNIFFER-CONFIG-SILENT-DEFAULTS-001 — ABIERTA [BACKLOG-PARADA-D300]
config_manager.cpp lee muchos campos con get(campo, defecto) sin aviso (p. ej.
zmq.queue_management.queue_timeout_ms, processing.user_processing.queue_timeout_seconds,
monitoring.performance_tracking). Incumple la regla del JSON (defecto validado + [CONFIG-DEFAULT] con
campo, formato y limites). Migrar campo a campo al patron de timebase/kernel_space.

### DEBT-SNIFFER-RANSOMWARE-STOP-RACE-001 — CERRADA DAY305 (feat/heads-switch, 01bcadb8, [HEADS-SNIFFER-D305]) [BACKLOG-PARADA-D300]
RingBufferConsumer::stop() libera ransomware_processor_ (shutdown_ransomware_detection) ANTES de
shutdown_consumers(): un consumidor aun vivo puede usar el procesador liberado. Ademas las estadisticas
finales dicen "Ransomware Detection: DISABLED" porque shutdown pone ransomware_enabled_=false antes de
print_stats (falso: estuvo activo toda la corrida). Ransomware se inicializa siempre, sin interruptor JSON.

### DEBT-ETCD-CLIENT-DEAD-VARIANTS-001 — ABIERTA (higiene) [BACKLOG-PARADA-D300]
etcd-client/src/etcd_client_base.cpp y etcd_client_manual.cpp estan trackeados pero no se compilan
(CMakeLists solo usa etcd_client.cpp) y conservan el sleep_for del heartbeat; tambien
etcd-client/include/etcd_client/etcd_client.hpp.day54_hmac_only. Borrar o documentar.

### DEBT-LAB-GDB-PROVISION-001 — ABIERTA [BACKLOG-PARADA-D300]
gdb no esta en el aprovisionamiento del defender (instalado a mano DAY300 para el volcado de pilas de
d300_parada.sh). Anadir al Vagrantfile si se quiere tener siempre a mano para diagnostico.

### DEBT-SNIFFER-MAIN-LOOP-POLL-001 — RESUELTA DAY300 [BACKLOG-SIGWAIT-D300]
[SIGWAIT-D300]: SIGINT/SIGTERM/SIGHUP se bloquean con pthread_sigmask en main antes de crear ningun hilo
(mascara heredada) y el hilo principal las espera con sigwait(); sin manejador asincrono, sin sondeo, sin
numero fijo. Medido: 15 de 16 hilos con SigBlk & 0x4003 = 0x4003 y el principal dormido en do_sigtimedwait
(dentro de sigwait el kernel le desbloquea temporalmente las senales esperadas y /proc muestra SigBlk=0 en
ese hilo: es lo correcto; d300_sigblk.sh lo comprueba asi). Paradas 4/4 en 123-231 ms (antes 337-1086 ms).
Hijos: solo dos system("sysctl -w ...") cortos en dual_nic_manager, que heredan la mascara sin efecto.

### DEBT-SNIFFER-CONFIG-SILENT-DEFAULTS-001 — AMPLIACION (decision de Alonso DAY300) [BACKLOG-SIGWAIT-D300]
Un valor correcto leido del JSON tambien se registra en el log (campo=valor, fuente JSON), no solo los
defectos: el log de arranque debe recoger la configuracion efectiva completa, campo a campo.

### OBS-DDOS-PRESION-BASE-MINIMA-001 — ABIERTA (medir en el E2E del reinicio) [BACKLOG-SIGWAIT-D300]
DAY300, sin trafico de ataque, una victima entro en bajo_presion durante unos 4 min de vida del sniffer
(volcado de parada: "1 bajo presion"); la restauracion la conservo y salio sola en menos de 60 ventanas
(el primer volcado periodico ya la escribio con 0). Hipotesis NO medida: victima con EWMA casi nula (en
el CSV hay bases de 0,33 pps) y K_in=3: una rafaga de 1-2 paquetes cruza el umbral. En sombra solo afecta
a la etapa 1. Medir que victima y con que tasas antes de decidir nada (p. ej. suelo minimo de pps).

### DEBT-DDOS-STATE-PERSIST-001 — E2E HECHO DAY300 [BACKLOG-E2E-REINICIO-D300]
Reinicio del sniffer a mitad de un ataque de 60 pps (bajo abs_pps): sin estado, 0 marcados tras el rearranque
(razon 0,000, DROP/cable 0,416); con parada ordenada, razon 1,305 y DROP/cable 0,924; con kill -9 (volcado
periodico de hace 34 s), razon 1,236 y 0,920. Un solo episodio de sombra cuando hay estado. Inocente .51: 0 DROP.
Detalle: docs/ml-heads/day300_reinicio_e2e.md. Scripts: d300_reinicio_e2e.sh / _client.sh / _analisis.sh.

### DEBT-SNIFFER-ZMQ-DROP-ARRANQUE-001 — ABIERTA [BACKLOG-E2E-REINICIO-D300]
En los primeros 10 s tras cada rearranque del sniffer con trafico aparece [ZMQ-DROP] (15 y 4 eventos medidos
DAY300). Medir la causa (conexion al ml-detector, HWM, cola) antes de decidir.

### DEBT-SNIFFER-LOG-INTERLEAVE-001 — ABIERTA [BACKLOG-E2E-REINICIO-D300]
Varios hilos escriben en std::cout sin exclusion y las lineas se mezclan (DAY300: "[ZMQ-DROP] descartados="
seguido de "[ML-PHASE] ..." en la misma linea). Rompe los grep de diagnostico. Escribir cada linea completa
de una vez (buffer local + una sola escritura, o logger con cerrojo).

### OBS-FW-SOMBRA-DROP-FUERA-EPISODIO-001 — ABIERTA [BACKLOG-E2E-REINICIO-D300]
antes2 (DAY300): los resumenes [SOMBRA-DDOS] suman 8980 DROP y el FIN cuenta 8976; los 4 de la diferencia son
de ts=17472 (el "primer DROP", ratio 3,3), anteriores al inicio del episodio (17473). Hipotesis NO verificada:
la ventana tuvo menos de m=5 DROP, no fue positiva y el FIN no la incluye. Comprobar en DdosShadowPolicy.


### DEBT-DEPLOY-TEMPLATES-001 — ABIERTA (vision de Alonso DAY300) [PROTEGIDOS-D300]
Plantillas de despliegue por instalacion: cada instalacion tendra su propia tarea de despliegue (Jenkinsfile)
escrita a partir de plantillas que aRGus provee (hoy solo existe una muy generica: todo on premise en la misma VM
Vagrant). El script de despliegue debe calcular o pedir al admin los rangos protegidos (dmz, intranet, externos
criticos) en lugar de dejar los valores del laboratorio. Objetivo: plantillas para despliegue distribuido real en
maquinas fisicas, con un motor mas avanzado que Vagrant e imagen segura minima Debian por maquina; por ejemplo,
sniffers en maquinas propias, una maquina mayor con dos o tres ml-detector dando servicio a varios sniffers, el
firewall-acl-agent en la maquina a proteger de la DMZ, y la parte de grafo (Suricata, Zeek, Wazuh, Falco y Kuzu)
en otras maquinas. Requiere hardware de pruebas. Poner especial atencion a los rangos protegidos en las plantillas.

### DEBT-FW-PROTECTED-RANGES-001 — tandas 2a y 2b DAY300 [PROTEGIDOS-D300]
2a (3c273162): ddos_protegidos.hpp y test_ddos_protegidos. Correccion: el test tiene 38 comprobaciones (medido),
no 36 como dice el mensaje del commit. 2b: cableado en config y sombra (ALERTA_PROTEGIDO, el origen protegido no
entra en el episodio), JSON con valores de laboratorio documentados y guia. Pendiente 2c (con el paso 3b): ipset de
whitelist en hash:net cargado con los rangos protegidos y barrera en batch_processor (camino real).

## Cierre DAY300 [BACKLOG-CIERRE-D300]

### DEBT-FW-PROTECTED-RANGES-001 — SOMBRA HECHA DAY300
E2E (.50 a 60 pps + .61 protegido a 30 pps, misma victima, 180 s): FIN solo .50 (10742 de 10800), 5371
ALERTA_PROTEGIDO intranet, .61 y .51 0 DROP, identidad 16113 = 10742 + 5371 (diferencia 0). Pendiente 2c con el
paso 3b: ipset de whitelist en hash:net (hoy hash:ip y whitelist.json vacio) cargado con los rangos protegidos y
barrera en batch_processor.

### DEBT-HEADS-SWITCH-001 — CERRADA DAY305 (feat/heads-switch; ver seccion Cierre DAY305)
Interruptor por JSON/etcd de cada cabeza (ddos, ransomware, fast-path y las demas), todas o ninguna, con aviso
del estado en el log. Configuracion en etcd (un solo sitio) y activable en RUNTIME. Con todas apagadas: ningun
calculo (tampoco fast-path), ninguna recomendacion del ml-detector y el firewall no actua sobre el ipset aunque
dry_run este apagado. El sniffer sigue capturando y enviando su senal al grafo (solo se apaga la clasificacion de
aRGus). El fast-path es una cabeza propia en el sniffer. Medido DAY300: ransomware se inicializa siempre sin
interruptor; [ML-PHASE] muestra ransomware/traffic/internal calculando por evento; los intervalos de ransomware
(RANSOMWARE_EXTRACTION_INTERVAL_SEC y extraction_interval_seconds_, 30 s fijos) pasan al JSON del bloque de la
cabeza con la constante como respaldo; arreglar a la vez DEBT-SNIFFER-RANSOMWARE-STOP-RACE-001 y el
"Ransomware Detection: DISABLED" falso. Riesgo a medir antes de apagar ransomware: el TimeWindowAggregator de las
features DDoS embebidas es el de la ruta ransomware (grieta B, DAY263).

### Paso 3b — NOTA DE DISENO DAY300
Medido: la sombra de ddos_v2 hace return antes de cualquier bloqueo (zmq_subscriber.cpp, [DDOS-SHADOW-D293]);
hoy no existe el camino ddos_v2 -> ipset. El 3b empieza por el diseno con Alonso.

## DAY301 — paso 3b (mitigación real de ddos_v2), deudas nuevas

- **DEBT-FW-ENFORCEMENT-POINT-001**: bloqueo solo en INPUT. Cuando el defender es pasarela (en el lab el client
  ya enruta por él) hace falta FORWARD: lista de cadenas configurable en el JSON (INPUT/FORWARD), con defecto
  INPUT y [CONFIG-DEFAULT].
- **DEBT-FW-RATELIMIT-ACCEPT-ALL-001**: el rate limiting heredado aceptaba toda conexión TCP nueva (ACCEPT antes
  del DROP) y se creaba aunque enable_rate_limiting=false. Desde DAY301 no se crea; con true solo avisa. Rehacer
  sin ACCEPT, dentro de la cadena de aRGus, si se quiere.
- **DEBT-FW-IPV6-SETS-001**: los sets son family inet; los rangos protegidos IPv6 (fc00::/7 del defecto) no van a
  la whitelist del kernel (aviso [CONFIG-AVISO]); solo los protege la barrera del suscriptor. Sets inet6 gemelos.
- **DEBT-FW-LOG-LEVEL-PERIODIC-DUMP-001**: los volcados periódicos de métricas salen con nivel CRASH
  (context=periodic_metrics, is_running=1): confunden a quien filtre por gravedad.
- **DEBT-FW-LEGACY-STEPS-001**: los pasos 5-8 antiguos de zmq_subscriber son inalcanzables y tienen
  timeout_sec 300/600/3600 e ipset_name fijos en el código (el registro BLOCKED mentía sobre el timeout).
  Retirarlos o reescribirlos en la tanda b2.
- **DEBT-FW-SET-TYPE-EXISTING-001**: un set que ya existe en el kernel no cambia de tipo al cambiar set_type
  (hay que destruirlo con el agente parado). Detectar el tipo real y avisar.
- **DEBT-FW-CLEANUP-ON-STOP-001**: cleanup_rules existe pero main no la llama: las reglas sobreviven a la parada.
  Hoy es deseable (los bloqueos siguen durante un reinicio); documentarlo en la guía y ofrecer limpieza explícita.
- **DEBT-FW-E2E-FALSE-PASS-001** (amplía DEBT-FW-IPSET-TESTS-SIN-ROOT-001): los tests con GTEST_SKIP dentro de un
  único binario salían como Passed sin root (0,02 s frente a 0,13 s con root). Patrón nuevo: sin gtest, salida
  77 + SKIP_RETURN_CODE. El gate debe ejecutar test-firewall-e2e con root y fallar ante cualquier Skipped.
- **DEBT-FW-MIN-DROPS-ORIGEN-TECHO-001**: el techo 100 de ddos_mitigacion.min_drops_origen es provisional; fijarlo
  con la distribución de DROP por origen medida en el E2E.
- **DEBT-FW-STRIKE-DEFAULTS-DUPLICATED-001**: la escalera por defecto vive en dos structs (RecidivismConfigNew y
  RecidivismConfig) además del JSON; una sola fuente.
- **Ampliación de CONFIG-SILENT-DEFAULTS**: el bloque ddos_shadow lee en silencio los valores válidos (solo avisa
  de los defectos); ddos_mitigacion ya registra cada valor con [CONFIG].


## Cierre DAY303 [CIERRE-D303]

Resuelto DAY303 (EMECAS+++ production desde cero, 2h32m, rc=0): perfil por defecto production; pipeline-build
compila tools y termina con set-build-profile; rag por perfil; clean-host-builds en el Mac antes de vagrant up;
emecas-frescura con sello; puerta e2e/perf del firewall con root (ctest_label_gate.sh); lab-e2e (reinicio
antes/ordenada/kill9, protegidos, mitigacion) con veredictos estrictos; espera ESTABLE con fondo ICMP controlado;
tools/build y crypto-transport/build fuera de git; emecas_run.sh / emecas_watch.sh.

### DEBT-RAG-DEPRECATION-CERT-001 — ABIERTA, siguiente rama (decision de Alonso DAY303)
Deprecado de rag/rag-security nunca certificado: se quito parte del Makefile pero sigue compilandose, arrancando,
perfilado en AppArmor/Falco, con semillas y tests que lo nombran. Inventario K6 en docs/ml-heads/prompt_day304.md.

### DEBT-PIPELINE-STATUS-LIVENESS-001 — ABIERTA
pipeline-status solo comprueba que el proceso existe. rag-security salia RUNNING sin registrarse en etcd desde
septiembre (MAC verification failed, K8). Comprobar registro en etcd o heartbeat aceptado por componente.

### DEBT-APPARMOR-FIREWALL-BIN-NAME-001 — ABIERTA
tools/apparmor-promote.sh usa firewall_acl_agent; el binario es firewall-acl-agent (FIREWALL_BIN). Si el perfil
usa ese path, AppArmor no confina el binario real. Medir en la VM hardened.

### DEBT-FW-LEGACY-LINK-DIR-001 — ABIERTA
firewall-acl-agent/build es un directorio real: ln -sfn $(FIREWALL_BUILD_DIR) $(FIREWALL_LEGACY_LINK) crea el
enlace DENTRO. (clean-host-builds lo borra en EMECAS; en el dia a dia persiste.)

### DEBT-BUILD-INCREMENTAL-001 — ABIERTA
pipeline-build recompila todo en cada llamada (DAY303: 08:35-08:48 y 09:43-09:56 sin cambios de fuente
intermedios relevantes). Medir que cmake/make reconfigura y por que.

### DEBT-EMECAS-SENSOR-VMS-001 — ABIERTA
EMECAS levanta defender, client y suricata; zeek y wazuh no entran en el gate (make up levanta las 5).

### DEBT-LAB-ESTABLE-LECTOR-001 — MITIGADA
day288_esperar_estable.sh necesita trafico: el lector del kernel solo escribe claves con paquetes. Mitigado con
fondo ICMP controlado (d303_esperar_estable_lab.sh). Solucion de fondo: un latido del lector por sondeo.

### DEBT-LAB-VIVOS-DIA-001 — ABIERTA
lab_corrida_defender.sh con DIA invalido (no dayNNN) hace que el E2E diga "quedan procesos vivos": mensaje
enganoso. Distinguir DIA invalido de proceso vivo.

### DEBT-GIT-BUILD-ARTIFACTS-001 — ABIERTA
Quedan versionados common-rag-ingester/build (5 ficheros; va con DEBT-RAG-DEPRECATION-CERT-001) y
plugin-loader/build-enterprise (4; medir quien lo usa antes de quitarlo).

### DEBT-BUILD-BASURA-001 — ABIERTA
Directorios sin dueno en el Makefile: common/build-vault, plugin-loader/build-debug, ml-detector/build_detector_test,
sniffer/build-prod (los build-* los borra clean-host-builds; el resto persiste).

### DEBT-MAKE-DEAD-TARGETS-001 — ABIERTA
test-alert-client y test-wire-protocol no los llama nadie.

### DEBT-VAULT-COMMON-BUILD-001 — ABIERTA
Los actos de Vault reconfiguran common/build con ARGUS_VAULT_ENABLED=ON y lo instalan con sudo make install: en
una sesion manual contamina los builds OSS posteriores (en EMECAS lo limpia clean-host-builds en la siguiente).

### DEBT-PROVISION-LIBS-PROFILE-001 — ABIERTA (a medir)
provision.sh compila las librerias con CMAKE_BUILD_TYPE=Release, no con los flags del perfil production; medir
si pipeline-build las recompila con CMAKE_FLAGS y cual queda instalada en /usr/local/lib.

### DEBT-SANITIZERS-PREPROD-001 — ABIERTA (decision de Alonso DAY303)
Pase ASan/TSan (emecas++++) solo en hardware real de preproduccion/produccion. Existe tsan-all; falta objetivo asan.

### DEBT-SYNTH-E2E-FAIL-FAST-001 — ABIERTA
test-e2e-synthetic-full espera "Injection complete" con timeout 60 y no reacciona a "Error" del injector:
con etcd-server caido tardo 60 s en fallar y sin decir por que. Fallar al ver Error con su mensaje.

### DEBT-MAKE-PREFLIGHT-001 — PROPUESTA (DAY303)
make preflight de segundos antes de cualquier corrida larga: expandir cada vagrant ssh -c (uniendo lineas de
continuacion) y comprobar con shlex 4 argumentos; ficheros del repo con salto de linea final; ningun build*/
versionado; LAB_E2E_DIA con formato dayNNN; patrones de estado que no casen con su propio pgrep.
Habria cazado 3-4 de los fallos de DAY303 antes de lanzar nada.

### Practica DAY303 (Alonso)
Ramas pequenas con su EMECAS al final; EMECAS cuando el Mac no se usa (de noche).

### Leccion DAY303
Nunca printf >> sobre ficheros del repo: .gitignore no terminaba en salto de linea y el anadido rompio la regla
seed-repro/*.json. Siempre patcher que compruebe el salto final.

## Cierre DAY304 [CIERRE-D304]

Resuelto DAY304 (PR #146, merge 772ff15e; EMECAS+++ production desde cero, emecas_20261022_101530.log, 28/28,
rc=0, 2h16m; 239 ficheros, -27 380 lineas): retirado el subsistema RAG entero. rag-security (rag/, submodulo
llama.cpp + .git/modules, TinyLlama), rag-ingester, common-rag-ingester, ml-training/scripts/rag_shield,
contrib/*/pca_pipeline (7 IAs), shared/indices, tools/legacy/test_reducer.cpp. Fuera del vagrant up: llama.cpp,
FAISS (+BLAS/LAPACK) y la provision SQLite del dia 40. Pipeline de 4 componentes; gates ajustados:
test-provision-1 CHECK 5 (4 units), post-up-verify (4 seed.bin), LAB-E2E (umbral 4). plugin-loader intacto
(TEST-INTEG-4b/4e/SIGN). Lista de cierre con 20 predicciones falladas: docs/ml-heads/day304_deprecar_subsistema_rag.md.

### DEBT-RAG-DEPRECATION-CERT-001 — CERRADA DAY304
git grep sin rastro fuera de historicos aprobados + EMECAS+++ verde (arriba).

### DEBT-GIT-BUILD-ARTIFACTS-001 — PARCIAL DAY304
common-rag-ingester/build salio con el componente. Queda plugin-loader/build-enterprise (medir quien lo usa).

### DEBT-PIPELINE-STATUS-LIVENESS-001 — SIGUE ABIERTA
Desaparece el caso rag-security (RUNNING sin registrarse en etcd), no el problema: el estado solo mira el proceso.

### DEBT-RAG-LOGGER-BRANCH-001 — ABIERTA (nueva DAY304, rama propia)
RAG Logger de ml-detector (rag_logger.enabled=false desde D285) y lo que cuelga de el: rag_logger_config.json,
CTX_RAG_ARTIFACTS (contexts.hpp: ya sin consumidor), /vagrant/logs/rag, clave /secrets/rag/log_hmac_key
(etcd-server.json, unica auto_generate; la usa el test de integracion de etcd-client), scripts/explore_rag_logs.sh
(habla de "FAISS readiness"), scripts/day15_automated_test.sh, scripts/test_rag_logger.sh, scripts/tsan/run_tsan_test.sh,
.PHONY muertos rag-log-*/test-rag-*/rag-watch/rag-validate/rag-consolidate/verify-rag-logs-day23 del Makefile,
DEBT-RAG-ATTACKFAMILY-HARDCODED-001. Decidir retirar o mantener con medida.

### DEBT-REPO-RESIDUOS-001 — ABIERTA (ampliada DAY304)
site/ (19 MB), emecas++.md y emecas+++.md (1,2 MB), .md de cierre sueltos en la raiz ("Cierre day255 reparacion
ddos.md"), scripts/test_rag_logger.sh.backup trackeado, .gitignore con lineas pegadas ("logs/# ONNX models...",
"*.npz" con cabecera pegada ya separada en DAY304) y una linea "rm --cached ml-detector/build-asan/ml-detector"
usada como patron.

### DEBT-VAGRANT-EARLY-FW-BUILD-001 — ABIERTA (nueva DAY304)
El bloque "Build components" del Vagrantfile compila firewall-acl-agent durante el provisionado, antes de que exista
libcrypto_transport: "CMake Error at CMakeLists.txt:103 (find_library) CRYPTO_TRANSPORT_LIB" en cada vagrant up
(ya en DAY303, linea 4191). El bootstrap lo recompila en orden; es ruido que confunde al leer el log.

### DEBT-SECRET-IN-HISTORY-001 — ABIERTA (nueva DAY304, baja)
rag-ingester/config/etcd_encryption.key (32 bytes) estaba trackeado; DAY304 lo quita del arbol, sigue en la historia
(blob 4bbdd622). Medido: 0 copias vivas, nadie lo nombra. La historia no se reescribe: si algun entorno uso esa
clave, rotarla.

### DEBT-MAKE-PREFLIGHT-001 — AMPLIACION DAY304
Anadir: comprobar las cuentas fijas de los gates (^N$, grep -q "N", -lt N, "esperados N", "N/N") contra las listas
reales (COMPONENTS de provision.sh, UNITS de install-systemd-units.sh, pipeline-status). Habria cazado los dos
fallos de cuenta de DAY304 (CHECK 5 y post-up-verify).

### Leccion DAY304
Al retirar un componente, medir quien CUENTA, no solo quien nombra. Y antes de relanzar un EMECAS caido, medir el
target que fallo contra la VM viva (un minuto en vez de dos horas).

## Cierre DAY305 [BACKLOG-CIERRE-D305]

Rama `feat/heads-switch`. Documento: docs/ml-heads/day305_interruptor_cabezas.md.

### DEBT-HEADS-SWITCH-001 — CERRADA DAY305
Modelo decidido por Alonso: el sniffer recoge rasgos SIEMPRE y su unica cabeza es el fast-path
(fast_detector.enabled: alerta por paquete y ventanas de ransomware). La inferencia de las cabezas vive solo en el
ml-detector, con un enabled por cabeza. Regla de enabled en todos los componentes: booleano o texto true/false sin
distinguir mayusculas; ausente o invalido -> APAGADA con [CONFIG-DEFAULT]. Linea [HEADS] con el estado EFECTIVO al
arrancar y cada monitoring.heads_log_interval_seconds (10-3600, def 60) en ml-detector y sniffer. level1 apagada ya
no mata el ml-detector. Laboratorio: solo ddos_v2 encendida, fast-path apagado. Retirada la inferencia duplicada
del sniffer (run_ml_detection, ~20 us por evento). Pruebas: test_heads_config (71 comprobaciones por componente).
Regresion: lab-e2e-protegidos PASA 5/5 (FIN 10770 de .50, alertas 5384 de .61, identidad exacta, 0 del inocente).
El cambio EN CALIENTE queda en DEBT-ETCD-REMOTE-ADMIN-001.

### DEBT-SNIFFER-RANSOMWARE-STOP-RACE-001 — CERRADA DAY305
El procesador de ransomware se para y libera DESPUES de unir los hilos que lo usan; antes se emite la ventana
pendiente (si el fast-path esta encendido) y se vacia la cola de envio. ransomware_enabled_ ya no se toca al parar:
las estadisticas finales ya no dicen "DISABLED" en falso. Medido en vivo: parada limpia.

### DEBT-ETCD-REMOTE-ADMIN-001 — ABIERTA (diseno; decision de Alonso DAY305)
Administracion remota de una instalacion a traves de su etcd-server: un admin autorizado (interfaz futura, junto a la
del grafo) pide un cambio; el etcd-server, que conoce todos los componentes y su JSON, modifica esa parte y avisa al
componente. El JSON de cada componente da los defectos; manda el mensaje del etcd-server. Un proceso superior podria
hablar con varias instalaciones. Primer caso de uso: encender/apagar cabezas en caliente. Apagar cabezas es una
accion de seguridad critica: mensaje firmado, registrado en el receptor y visible en [HEADS].
Segundo caso de uso, SI LA MEDIDA LO JUSTIFICA: recogida selectiva de rasgos en el sniffer (solo los de las cabezas
activas en sus ml-detector, union si son varios). Puede ser una gran mejora o infima: medir antes el coste de
populate por evento y el tamano del protobuf (hoy los campos sin recoger viajan igual: centinela NaN, DAY77).
Nunca como interruptores sueltos en el JSON del sniffer (fuente de verdad duplicada).
Medido DAY305: etcd-server es propio (httplib: /register, /unregister, /components, /seed, /validate, /health,
/info, /secrets/keys; config bajo /config/<componente>), sin watch; los componentes no releen su config tras
registrarse. Requisito previo: etcd-server distribuido, con protocolo de consenso y eleccion de lider.

### DEBT-DDOS-V1-RETIRE-001 — ABIERTA, rama siguiente (decision de Alonso DAY305)
Retirar la cabeza DDoS v1 entera para que no interfiera con ddos_v2: DDoSDetector, ddos_trees_inline.hpp, bloque
ml.level2.ddos del JSON (aun declara 10 rasgos con geo), su paso en zmq_handler, el test_detectors que la compila y
sus rasgos v1 en el recolector del sniffer (packet_symmetry, source_ip_dispersion, protocol_anomaly,
amplification, geo, escalation, saturation). En el protobuf los campos quedan marcados obsoletos, sin reutilizar.
La historia de git la conserva.

### DEBT-FW-MITIGACION-ATADA-A-SOMBRA-001 — ABIERTA
La mitigacion real de ddos_v2 en el firewall solo se ejecuta con ddos_shadow.enabled: apagar la sombra apaga la
mitigacion (zmq_subscriber.cpp, return antes del bloque [DDOS-MITIGACION-B2-D302]). Separar las dos llaves.

### DEBT-SNIFFER-RANSOMWARE-PARAMS-001 — ABIERTA
Numeros fijos en RansomwareFeatureProcessor::initialize: FlowTracker(100000, 300), DNSAnalyzer(1000),
IPWhitelist(10000, 24 h), max_events 10000 (agregador y extractor) y cleanup_old_events(600 s). Al JSON con _doc,
rango y defecto validado.

### DEBT-SNIFFER-STOP-PROCESSING-QUEUE-001 — ABIERTA
Al parar, flush_current_batch() mete el lote pendiente en processing_queue_, pero los hilos de rasgos ya estan
saliendo: esos eventos de flujo no se procesan ni se envian. La cola de ENVIO si se vacia desde DAY305.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY305
etcd-server/src/{component_registry.cpp.backup, etcd_server.cpp.backup, etcd_server.cpp.backup.day62,
main.cpp.backup}, sniffer/src/userspace/ml_defender_features.cpp.bak.day79, sniffer/include/payload_analyzer.hpp.v1.0,
ml-detector/tests/CMakeLists.txt.backup, ml-detector/tests/unit/test_detectors.cpp.backup,
scripts/timebase/__pycache__/ (sin trackear; anadir a .gitignore).

### Leccion DAY305
Antes de poner un interruptor, medir QUE hace de verdad lo que se va a apagar: el sniffer ejecutaba cabezas que
nadie sabia que corrian alli (y tiraba el resultado). Y un interruptor que solo cambia un mensaje es peor que no
tenerlo: fast_detector.enabled y "Ransomware Detection: DISABLED" decian algo que el codigo no hacia.


---

## Cierre DAY306 (24-oct-2026) — rama feat/ddos-v1-retire

Documento: `docs/ml-heads/day306_retirar_ddos_v1.md`. Marca en el código: `[DDOS-V1-RETIRE-D306]`.

### DEBT-DDOS-V1-RETIRE-001 — CERRADA DAY306 (pendiente EMECAS+++ y merge)
Retirada la cabeza DDoS v1 entera. ml-detector: DDoSDetector, ddos_trees_inline.hpp, extract_level2_ddos_features,
su paso en zmq_handler, ml.level2.ddos y thresholds.level2_ddos (con [CONFIG-OBSOLETO] si un JSON aun los trae).
Proto: campos 2, 3, 4, 6, 8, 9 y 10 de DDoSFeatures reservados (numeros y nombres). Sniffer: fuera los siete
extractores v1 y sus centinelas. CSV: columnas 77-79, 81 y 83-85 vacias. sniffer.json: fuera fast_detector.ddos
(PLANNED, nadie lo leia). Borrados 40 ficheros: manivela v1, XGBoost DDoS, metadatos level2_ddos, linea ddos_head_A
y parcheadores de la raiz que solo les servian. Regresion ddos_v2 PASA en tres corridas (FIN 10765/10778/10753,
alertas 5383/5388/5377, identidad exacta), dentro del rango historico.
Arreglos de paso: etcd_client.cpp ya no lanza sin ml.level2.ddos; el CSV elige la prediccion level2 por model_type
(antes por posicion, y con ddos_v2 en la 0 la v1 caia en la columna de ransomware).
Erratum: el commit dfa5e0b1 (mensaje "3/5", sniffer.json) lleva tambien los 40 borrados; el 76cecd17 ("4/5") solo
lleva Makefile y .gitignore. No se reescribe la historia.

### DEBT-PROTO-CONTRACTS-SPLIT-001 — ABIERTA (decision de Alonso DAY306), rama propia mas adelante
Contratos protobuf propios entre sniffer y ml-detector y entre ml-detector y firewall, para repartir la carga de
forma optimizada. El contrato actual (NetworkSecurityEvent unico) quedara deprecado. Los campos reservados en DAY306
son el primer paso.

### DEBT-DDOS-V2-PINNED-ENV-001 — CERRADA DAY337 (#198)
ml-training/requirements-ddos-pinned.txt lo instala el Vagrantfile (linea 417), pero su comentario documenta el
entorno de la manivela v1 (sha 56f0c5ae, DAY256). Medir con que entorno se entrena la v2
(export_ddos_v2_fact_rf.py) y reescribir el comentario o el pin.
Cerrada DAY337: la v2 se entrenó con sklearn 1.9.0 (cabecera de ddos_v2_forest_inline.hpp); del resto de versiones no
quedó registro. El fichero y su comentario salen del repo; el entorno, con su cierre entero y sus hashes, está en
provisioning/ml-entreno/requirements.txt (make ml-entreno). Ver DAY337.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY306
tools/generate_synthetic_events.cpp y los targets day38-step2/day38-step3 (escriben a logs/rag/, RAG retirado
DAY304); scripts de analisis que parsean formatos de log anteriores a DAY306 (scripts/d279_*,
scripts/d282_head_scores.sh, join_flood_escalation*.py); parcheadores historicos de la raiz; run_crank_sandbox.sh
(sin trackear).

### DEBT-DOCS-CSV-SCHEMA-V1-001 — ABIERTA (va con DEBT-RAG-LOGGER-BRANCH-001)
ml-detector/docs/feature_schema.md y los comentarios de csv_event_writer.hpp describen las columnas 76-85 de la v1;
contract_validator.cpp resume "40 embedded (4x10)". Actualizar cuando la rama del RAG Logger decida el formato del CSV.

### Leccion DAY306
Una regresion de replay se predice como rango observado, no como identidad: el mismo E2E varia +-25 eventos entre
corridas. Y git rm mete los borrados en el indice al momento: va justo antes del commit que debe llevarlos.

## Cierre DAY307 (25-oct-2026) — rama feat/sniffer-flow-expiry (en curso)

Documento: `docs/ml-heads/day307_tabla_flujos.md`. Herramientas: `scripts/flow_expiry/`. Regla de la rama (Alonso):
cada paso se mide antes y despues. Ningun commit del dia cambia lo que sale del sniffer (paridad byte a byte en
300000 eventos, d307_paridad_rasgos.cpp, sha256 64471c1e...).

Hecho (commits 290f342d, 62b3c204, 0f5e5a8e, 73d27542, bdf2506b): include canonico de sharded_flow_manager.cpp
(incluia _fix3.hpp, ODR latente desde Day 45) y fuera 9 residuos _fix*/_original; fuera la clase FlowManager y
scripts/verify_integration.sh; fuera TimeWindowManager por flujo y la clase FeatureExtractor (sin lector vivo);
fuera el mecanismo feature_groups de sniffer.json y sus dos JSON; fuera el calculo de los 5 rasgos DDoS en populate
(ring_consumer los sobrescribia siempre con la foto en lock). Medido: RAM por flujo 1697 -> 658 B (tabla llena
265 -> 103 MB); populate por evento 121 -> 92,7 us de media (flujos de 501+ paquetes 289 -> 216 us).

### DEBT-SNIFFER-FLOW-EXPIRY-001 — EN CURSO (esta rama)
Medido DAY307: el estado de un flujo que nunca esta inactivo crece ~30 B por paquete sin limite (10 M paquetes =
292 MB un solo flujo) y la copia por evento es O(n) (7,7 ms a 1 M paquetes). Pendiente: paso 1 (estadisticos
incrementales en FlowStatistics, con diseno y tolerancia de paridad escritos antes del codigo), limpieza periodica
desde la cola de la LRU (hoy cleanup_expired_flows no se llama y es O(n^2)), guarda en should_expire (resta sin
signo), decision sobre tope de duracion activa, bateria de la etapa 2 y E2E antes/despues.

### DEBT-SNIFFER-FLOWTABLE-CONFIG-001 — ampliada DAY307 (esta rama)
sniffer.json declara tres timeouts de flujo (kernel_space.flow_timeout_seconds,
processing.feature_extraction.flow_timeout_seconds, bloque user_space con flow_table_size 1000000 y
gc_interval_seconds 60) y ninguno se aplica: la tabla real es 16 x 10000 escrita en ring_consumer.cpp:131 y no
caduca. La configuracion de la tabla ira en un solo sitio del JSON, validada y registrada en el log, y los campos
que mienten se quitan en el mismo cambio.

### DEBT-SNIFFER-TESTS-NOT-REGISTERED-001 — ABIERTA (esta rama)
test_ring_consumer_protobuf (4), test_sharded_flow_multithread (6) y test_sharded_flow_full_contract (3) se
compilan pero no tienen add_test: test-components no los ejecuta nunca. Pasan los tres (a mano, DAY307).
Misma familia que DEBT-MLDETECTOR-TESTS-NOT-BUILT-001.

### DEBT-SNIFFER-FLOW-UNIDIRECTIONAL-001 — ABIERTA (decision de diseno)
ring_consumer.cpp construye la FlowKey con los campos del paquete y FlowKey no normaliza el sentido: cada sentido
de una conversacion es un flujo propio. dpkts, bwd_* y los rasgos backward salen siempre a 0; el SYN-ACK de la
respuesta cae en el flujo inverso. ddos_v2 se entreno asi: cambiarlo exige medir y probablemente reentrenar.

### DEBT-SNIFFER-FLOWKEY-HASH-001 — ABIERTA
FlowKey::Hash combina los campos con XOR y desplazamientos (debil). Afecta al reparto entre shards. Medir el
reparto antes de cambiarlo.

### DEBT-SNIFFER-CONFIG-CEREMONIAL-001 — ABIERTA (rama propia)
La configuracion del sniffer es en buena parte ceremonial: campos sin consumidor, defectos aplicados en silencio
con get(campo, defecto) (contra la regla DAY291/DAY300), dos modelos de configuracion (SnifferConfig y
StrictSnifferConfig, con campos que nunca se rellenan) y 20 validate_*_section vacios. Auditoria campo a campo de
sniffer.json: consumido / no consumido / leido en silencio; un solo modelo.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY307
scripts/timebase/__pycache__/ sin trackear ni ignorado; commit-message.txt (buffer de commits con -F, ya no se usa);
day290_patch_ddos_snap.py nombra ficheros borrados en DAY307.

### Lecciones DAY307
Con LTO el hash del .o no compara codigo (guarda ubicaciones fuente): comparar el preprocesado. git log -S cuenta
apariciones; para una linea, git log -G. Un inventario no se trunca. En un bucle con | grep, $? es el del grep.
Los logs de ctest llevan colores ANSI dentro de la linea. Una prediccion de tiempo medio pesa eventos, no
conversaciones.

## DAY308 (26-oct-2026) — rama feat/sniffer-flow-expiry, paso 1

Documento: `docs/ml-heads/day308_paso1_diseno.md` (diseno antes de medir, resultado en la seccion 7). Herramientas:
`scripts/flow_expiry/d308_*`. Paso 1 hecho: FlowStatistics sin vectores por paquete (acumuladores de tamano fijo,
sumas enteras exactas en __int128); copia por evento O(1); populate desde los acumuladores. Medido (defender): paridad
E/V/D 0/0 ulp/0 en 300000 eventos, sin banderas y con las de produccion; RAM 658 -> 625,6 B por flujo; 0 B por
paquete (antes ~30, DAY307); copia a 1 M paquetes 7,7 ms -> 0,3 us; populate aislado ~0,6 us, plano. 82/82.

### DEBT-SNIFFER-FLOW-EXPIRY-001 — EN CURSO (esta rama)
Paso 1 (estadisticos incrementales) hecho DAY308. Quedan: caducidad (limpieza periodica desde la cola de la LRU,
guarda en should_expire, decision sobre tope de duracion activa, configuracion de la tabla en un solo sitio del JSON),
bateria de la etapa 2 y E2E antes/despues, registrar los 3 tests en ctest, EMECAS+++.

### DEBT-SNIFFER-LENHIST-UNBOUNDED-001 — ABIERTA (rama propia)
len_hist (histograma de longitudes por flujo, [DDOS-SNAP-D290]) crece con las longitudes DISTINTAS del flujo, ~48 B
por longitud. Medido DAY308 (d308_ram_hist, fase C): 70,8 kB por flujo con 1461 longitudes (40-1500), 122,7 kB antes
del paso 1. Tabla llena (160000 flujos) extrapolada a ~11 GB (no medido). Un atacante en la red puede forzarlo variando
la longitud de sus paquetes: vector de agotamiento de memoria del sniffer. Ademas la foto DDoS recorre el mapa entero
en el lock en cada evento: O(k), 23-36 us de media en el tramo 501+ del instrumento, hoy el coste dominante por evento.
La foto de ddos_v2 (cabeza entrenada) depende de la entropia exacta de ese histograma: cualquier cambio necesita
diseno propio y medir el efecto en la cabeza.

### DEBT-PARIDAD-FLAGS-PRODUCCION-001 — ABIERTA (metodo)
La referencia de paridad de DAY307 (logs/lab/day307/paridad/antes.tsv) se genero sin las banderas de produccion
(-O3 -march=native -flto). Con ellas, el codigo de antes cambia 104784 de 300000 eventos en las ultimas cifras
(entropias, incluida la de ddos_v2, y desviaciones en float) por fusion FMA. Desde DAY308 antes y despues se comparan
en los dos perfiles (referencia de produccion: logs/lab/day308/paridad/prod_hoy.tsv). Pendiente: que los instrumentos
documenten su perfil y que el de produccion sea el de registro; -march=native hace que el resultado dependa de la CPU.

### Lecciones DAY308
Las medidas de tiempo del lab no escriben en /vagrant (vboxsf): solo eso anadia ~0,55 us por evento en el defender.
Una cifra absoluta no se lleva de una maquina a otra con un factor supuesto: se mide en la maquina de registro. Antes de
predecir RAM, medir el sizeof (el alineamiento de __int128 rellena). Una prueba de mutacion dice que ve cada
herramienta: el instrumento de paridad no veia marcas repetidas; el test si. Las secciones escritas antes de medir no
se reescriben: el resultado va aparte.

## DAY308 — paso 2 (rama feat/sniffer-flow-expiry)

Documento: `docs/ml-heads/day308_paso2_diseno.md` (diseno antes de medir, resultado en la seccion 6). Commit 97e48add.

### DEBT-SNIFFER-FLOWTABLE-CONFIG-001 — CERRADA DAY308
La tabla de flujos se configura en un solo sitio, la seccion flow_table de sniffer.json (shards, max_flows_per_shard,
idle_timeout_s 300, active_timeout_s 0 = sin tope, cleanup_interval_ms 1000, log_interval_s 60), con defectos iguales
en el codigo (flow_table_params.hpp), [CONFIG-DEFAULT] por campo y linea [FLOW-TABLE] con el valor y el origen. Fuera
kernel_space.flow_timeout_seconds, processing.feature_extraction.flow_timeout_seconds y user_space ([CONFIG-OBSOLETO]
si vuelven).

### DEBT-SNIFFER-FLOW-EXPIRY-001 — EN CURSO (esta rama)
Pasos 1 (estadisticos incrementales) y 2 (caducidad) hechos DAY308. Caducidad: limpieza por inactividad desde la cola
de la LRU (80000 flujos, 72000 caducados: 6,0 s -> 32 ms en el defender), tope de duracion activa perezoso (desactivado
por defecto), should_expire con guarda, contadores en la linea [FLOW-TABLE]. E2E: marcas_futuras=0 (mismo reloj).
Quedan: bateria de la etapa 2 (ddos_v2) y E2E antes/despues, registrar los 3 tests en ctest, EMECAS+++, PR.

### Barrido de idle_timeout_s y active_timeout_s — rama propia (decision DAY308)
Los defectos (300 s, sin tope) son seguros, no optimos. El valor optimo se mide con una herramienta de barrido fuera de
linea (pcap -> ShardedFlowManager real + foto DDoS, varios valores) en tres ejes: memoria y flujos vivos, efecto en la
puntuacion y decisiones de ddos_v2 (entrenada sin caducidad, con corridas cortas) en ataque, ataque largo y benigno, y
coste de la limpieza. Va junto a DEBT-DDOS-V2-LONG-ATTACK-001.

### Correccion de metodo — total de tests de make test-components
El "out of 82" que se comprobaba desde DAY307 es el numero de tests del firewall, no el total. Hay cinco lineas de
resumen (flow_uid 9, sniffer 19, ml-detector 15, autonomia 3, firewall 82 = 128): se comprueban las cinco, cada una con
su numero esperado, y que todas digan 0 tests failed.

### Errata del commit 1612f037 (paso 1)
Su mensaje dice "0 B por paquete (antes ~47)" y "copia ... 7,9 ms": son cifras de otra maquina. En el defender, DAY307
midio ~30 B por paquete (292 MB a 10 M paquetes) y 7,7 ms. Las cifras correctas estan en day308_paso1_diseno.md.

### Lecciones DAY308 (paso 2)
Un factor entre maquinas medido en un tipo de trabajo no vale para otro: la persecucion de punteros (list::remove) pago
x3,4 en la VM; mirar 16 colas apenas paga nada. Un resumen de herramienta se lee entero antes de convertirlo en regla.

## DAY309 (27-oct-2026) — rama feat/sniffer-flow-expiry, registro de tests

Parcheador: `scripts/flow_expiry/d309_registrar_tests.py` ([TESTS-REG-D309], solo sniffer/CMakeLists.txt, 4 lineas
add_test). Medido en el defender y desde el Mac: pipeline-build production con 0 diagnosticos; make test-components
PROFILE=production con flow_uid 9, sniffer 23 (antes 19), ml-detector 15, autonomia 3, firewall 82 = 132, 0 fallos.

### DEBT-SNIFFER-TESTS-NOT-REGISTERED-001 — CERRADA DAY309
El inventario completo de sniffer/CMakeLists.txt (cada add_executable contra su add_test) daba 5 tests sin registrar,
no 3: los tres de la deuda, test_proto3_embedded_serialization y test_payload_analyzer. Registrados los cuatro que
pasan: test_sharded_flow_full_contract (3), test_ring_consumer_protobuf (4), test_sharded_flow_multithread (6) y
test_proto3_embedded_serialization (3). test_payload_analyzer queda fuera (DEBT-SNIFFER-PAYLOAD-ANALYZER-001).
Notas medidas al registrarlos:
- test_proto3_embedded_serialization solo enlaza network_security.pb.cc: comprueba el comportamiento de protobuf y que
  existan y se serialicen los campos v2 del .proto, no el arreglo de send_ransomware_features que dice vigilar; su
  comentario nombra el rag_logger, ya retirado. Se registra porque salta si alguien vuelve a tocar esos campos.
- test_sharded_flow_multithread imprime Duration y Throughput pero no los afirma (sus aserciones son de cuentas).
  ShardDistribution no mide el reparto entre shards, solo que los 1000 flujos se recuperan (el reparto sigue en
  DEBT-SNIFFER-FLOWKEY-HASH-001). Las lineas "142/142 features" y "Shards: 16" son texto fijo, no medidas.
- Los fixtures de los tres tests de DAY46 fijan idle_timeout_ns = 120 s (valor heredado del renombrado del paso 2);
  ninguno depende de la caducidad. El defecto del codigo sigue en 300 s (flow_table_params.hpp).
- El target test-hardening del Makefile (compila y lanza a mano los tres de DAY46) se queda: entrada directa a ese
  subconjunto.

### DEBT-SNIFFER-PAYLOAD-ANALYZER-001 — ABIERTA
test_payload_analyzer (18 pruebas, nunca en ctest) falla 4 de 18: 10 nota de rescate, 11 API criptografica, 12
direccion .onion, 13 mayusculas/minusculas. Causa leida en el codigo: el commit 00a67a6a hizo perezosa la busqueda de
patrones (solo con entropia > 7,0 o cabecera PE) y esas pruebas usan texto plano, de entropia baja: siguen afirmando
el contrato anterior. La prueba de tiempo se llama test_performance_under_10us pero su umbral es 250 us; medido en el
defender: 160-199 us en 6 corridas sobre 512 B aleatorios (entropia alta: rama cara, 53 patrones con tolower byte a
byte). Margen ~25 %: fragil en ctest con la VM cargada. En produccion (ring_consumer.cpp, Layer 1.5) solo corre con
verbosidad BASIC o superior ([PAYLOAD-VERBOSE-D290]) y su resultado solo llega a la linea [Payload] Suspicious del log
(TODO: llevarlo al protobuf); con verbose, cada payload de entropia alta (TLS) pagaria ~180 us por evento en el hilo
del consumidor. Su futuro (arreglar test y aserto de tiempo, conectarlo o borrarlo) se decide con la reescritura de la
cabeza ransomware, la unica que podria consumirlo.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY309
sniffer/include/payload_analyzer.hpp.v1.0 y sniffer/src/userspace/payload_analyzer.cpp.v1.0 (version anterior a la
busqueda perezosa) estan trackeados: se borran (la historia de git los conserva).

### DEBT-SNIFFER-FLOW-EXPIRY-001 — EN CURSO (esta rama)
Registro de tests hecho DAY309. Quedan: bateria de la etapa 2 (ddos_v2) y E2E antes/despues, con una corrida que deje
inactivos mas de idle_timeout_s flujos que luego vuelven (las corridas de DAY292-294 duran 210 y 450 s y no ejercitan
la caducidad); EMECAS+++ production; PR.

### Lecciones DAY309
Antes de predecir lo que mide un test, leer el codigo que prueba y no solo el test: la prediccion de la prueba de tiempo
(1-50 us) fallo porque su payload aleatorio toma la rama cara. Un inventario se saca contra el fichero (cada
add_executable con su add_test), no se hereda de la lista de una deuda.

## DAY309 — paso 2: antes/despues de la caducidad en ddos_v2 (rama feat/sniffer-flow-expiry)

Documento: `docs/ml-heads/day309_diseno.md` (diseno y predicciones antes de medir; resultado en la seccion 4).
Herramientas en `scripts/flow_expiry/d309_*` (corrieron desde logs/lab/day309/tools para usar las mismas en main y en
la rama; mismo sha256). "Antes" = main 57d1d400 (git switch --detach + pipeline-build production); el diff main..rama
sin docs/ ni scripts/ esta todo en sniffer/.
- A, make lab-e2e-mitigacion: PASA en los dos lados (C1-C5 dentro del ruido; no ejercita la caducidad).
- B, bateria DAY292 (ntp, dns, syn a 60 pps) y benigna DAY294: rasgos predichos con simulacion de la tabla sobre las
  tuplas reales, 1-2 de 1-2 en cada lado; decisiones iguales en ntp, dns y syn (0,17-0,82 %); la benigna dio 0 frente a
  8 positivos aislados, explicados por la etapa 1 en el borde de K (abajo), sin INICIO en ningun lado.
- C, corrida "hueco" (mismo ataque NTP tras 330 s de silencio): fpk del ataque que vuelve 2,080 en main y 1,027 en la
  rama, fila por fila como la simulacion; decisiones iguales (p1 = 1,0, 2 INICIO / 2 FIN, mismos DROP). Rama: 6 474
  caducados, marcas_futuras 0, desalojos_lru 0.
Conclusion: la caducidad cambia exactamente el rasgo predicho y en ninguna corrida cambia una decision.

### DEBT-SNIFFER-FLOW-EXPIRY-001 — EN CURSO (esta rama)
Hechos: pasos 1 y 2 (DAY308), registro de tests y antes/despues A, B y C (DAY309). Quedan: EMECAS+++ production, PR,
merge y etiqueta.

### DEBT-DDOS-V2-ETAPA2-FP-BENIGNOS-001 — ABIERTA (medido DAY309)
La etapa 2 de ddos_v2 da p1 > 0,5 en trafico legitimo: los primeros ~68 eventos de una subida TCP (fpk 1-68, p1
0,53-0,99) y el agente Wazuh (.12:1514, p1 hasta 1,0). Solo los protege la etapa 1 (ratio >= K). En la benigna de
DAY309 el arranque de la subida coincidio con ratio 5,0 (rama) frente a 2,814 (main): 8 positivos aislados frente a 0,
absorbidos por k=3/5 (0 INICIO). El "TCP 50 KB/s: 0 positivos" de DAY294 depende de cuando arranca la subida respecto
a la presion sobre la victima. Evaluador fuera de linea con el mismo bosque: scripts/flow_expiry/d309_p1_filas.cpp.
Relacion: bateria v3 y reentrenamiento (la etapa 2 aprende firmas de los generadores, bloque1_day293.md).

### Lecciones DAY309
Antes de predecir lo que mide un test, leer el codigo que prueba, no solo el test. Un inventario se saca contra el
fichero (cada add_executable con su add_test), no se hereda de la lista de una deuda. pgrep -f / pkill -f se encuentran
a si mismos cuando su linea de comandos contiene el patron: vigilar un servicio por su puerto y pararlo por su PID. Un
comprobador se lee por su TEXTO, no por su codigo de salida (un fallo no capturado de Python sale con rc 1). Un
criterio relativo no sirve con base 0: para positivos aislados se predice una cuenta absoluta. Una corrida que falla
para la cadena: no se sigue con el paso siguiente. Un analisis que agrupa por origen filtra tambien por protocolo (el
ping de fondo de esperar ESTABLE sale de .50). Un tail corto puede cortar justo la parte que importa: el analisis va a
fichero y se lee entero.

## Cierre DAY309 (27-oct-2026) — feat/sniffer-flow-expiry en main

PR #151 mergeada en main (6605c296), etiqueta pre-release-flow-expiry-0.0.8. EMECAS+++ production verde sobre
69d8f207: 28/28 hitos, los cinco E2E del lab con PASA, 2 h 05 min. test-components: flow_uid 9, sniffer 23,
ml-detector 15, autonomia 3, firewall 82 = 132, 0 fallos.

### DEBT-SNIFFER-FLOW-EXPIRY-001 — CERRADA DAY309
Paso 1 (FlowStatistics de tamano fijo, copia por evento O(1)) y paso 2 (caducidad desde la cola de la LRU, tope activo
perezoso, guarda en should_expire, contadores en [FLOW-TABLE]) en main; antes/despues A, B y C en
docs/ml-heads/day309_diseno.md: la caducidad cambia el rasgo predicho (flow_packet_count del ataque que vuelve) y no
cambia ninguna decision. Defectos seguros, no optimos: su valor optimo, en el barrido de rama propia.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY309 (cierre)
- Parcheadores de un solo uso ya aplicados y commiteados en scripts/flow_expiry/ (d307_*, d308_* y d309_* que solo
  parchean: d309_registrar_tests.py, d309_backlog.py); los instrumentos de medida se quedan. Desde DAY309 los
  parcheadores de un solo uso no se commitean.
- Tres copias del esqueleto de corrida del lab (d302_mitigacion_e2e.sh, d309_hueco_e2e.sh, d309_corrida_e2e.sh): un
  unico envoltorio con el client como parametro.

### Orden de ramas despues de DAY309 (sin cambios)
RAG Logger del ml-detector (DEBT-RAG-LOGGER-BRANCH-001, con DEBT-DOCS-CSV-SCHEMA-V1-001) -> residuos del repo -> REA.
En ramas propias mas adelante: DEBT-SNIFFER-LENHIST-UNBOUNDED-001, barrido de idle_timeout_s/active_timeout_s con
DEBT-DDOS-V2-LONG-ATTACK-001, DEBT-DDOS-V2-ETAPA2-FP-BENIGNOS-001, DEBT-SNIFFER-PAYLOAD-ANALYZER-001.

## DAY310 — rama feat/rag-logger-retire (RAG Logger, CsvEventWriter, clave del bronce)

Documento: `docs/ml-heads/day310_diseno.md` (inventario, M0-M4, decisiones D1-D4/E1-E4/F1-F3, predicciones antes de
medir y resultados aparte, secciones 9 y 12). Parcheadores de un solo uso en logs/lab/day310/tools (no se commitean).

### DEBT-RAG-LOGGER-BRANCH-001 — EN CURSO (esta rama)
Hechos: paso 1 RAG Logger fuera (9a5ccf0f), 1b restos y `requires_rag_analysis` reservado en el proto (d745b930),
paso 2 CsvEventWriter fuera (7999008d), paso 3 clave del bronce desde el etcd-server (bloque `bronze_key` en el JSON,
10-3600 s, defecto 60; comprobacion periodica en hilo propio; [BRONCE-CLAVE], [BRONCE-SIN-CLAVE] critico,
-RECUPERADA, -CAMBIADA con corte de segmento, -SIN-CONFIRMAR / -CONFIRMADA; en el log solo la huella de 8 hex).
ml-detector 15 -> 13 tests. El paso 3 se commitea con P4 de protegidos ABIERTO (abajo).
Quedan: explicar P4; instrumento de reinicio del etcd-server con el pipeline vivo (SIN-CONFIRMAR -> CONFIRMADA +
CAMBIADA, segmento cerrado, que acepta el conversor con la clave nueva); paso 5 docs (`contract_validator.cpp`,
resumen "40 embedded (4x10)": medir antes); EMECAS+++ production; PR.

### DEBT-DOCS-CSV-SCHEMA-V1-001 — CERRADA DAY310 (paso 2, 7999008d)
El CSV del ml-detector y su esquema (`feature_schema.md`, `schemas/ml_detector.py`) se retiran con el CsvEventWriter.

### DEBT-BRONZE-SEGMENT-COLLISION-001 — CERRADA DAY310 (paso 3)
Hallazgo medido: el nombre del segmento tiene resolucion de segundos; un segundo segmento abierto en el mismo segundo
pisaba en el rename el fichero final del anterior y se perdian filas sin aviso (`write_record` devolvia true). Pasaba
con mas de max_events_per_file (10000) eventos en un segundo, y con el paso 3 en cada cambio de clave. Arreglo: sufijo
-1, -2... si el nombre existe. Instrumento `scripts/bronze_key/d310_colision_segmentos.cpp`: antes 1 fichero y 1 fila
de 3; despues 3 y 3 (VM). Las filas perdidas antes de DAY310 no se pueden recuperar.

### OBS-FW-SOMBRA-DROP-FUERA-EPISODIO-001 — ABIERTA, actualizada DAY310
Corrida lab_protegidos_p3 (binarios del paso 3): resumenes 16115 DROP frente a FIN 10743 + alertas 5370 = 16113, sobran
2. lab_protegidos_p2 (paso 2) cuadra: 16158 = 10773 + 5385. Refutadas en p3: H1 (ventana anterior al INICIO: el primer
DROP es el primer_evento del INICIO y no hay DROP fuera del episodio) y H3 (duplicados o anomalias: seq_dup, huecos y
anomalias de [TIMEBASE] a 0 en p3 y en p2). No descartado: efecto del paso 3 (p2 y p3 son binarios distintos), aunque
DAY300 ya midio una diferencia de 4 sin el. Siguiente: leer en DdosShadowPolicy como cuentan resumen y FIN y en el
comprobador de protegidos de donde sale "alertas", antes de otra hipotesis.

### DEBT-ETCD-SECRETS-UNAUTHENTICATED-001 — ABIERTA (leido en el codigo DAY310; sin medir en el lab)
`etcd-server/src/etcd_server.cpp`: GET /secrets/{componente} devuelve la clave HMAC activa y POST /secrets/rotate/
{componente} la rota, por HTTP, sin autenticacion, en 0.0.0.0:2379. Consecuencia: la firma del bronce protege de la
corrupcion accidental pero no de quien alcance el puerto (leer la clave y firmar filas falsas; rotarla, y el
ml-detector la adopta por E2). Los adapters de otras VMs piden /secrets/ml-detector por red, asi que escuchar solo en
127.0.0.1 no basta tal cual. Medida pendiente: si el client llega al puerto. Decision de Alonso DAY310: se cierra dentro
de DEBT-ETCD-HA-TLS-RAFT-001, antes de REA. El paper no puede decir que el bronce prueba su origen mientras
siga asi.

### DEBT-ETCD-HA-TLS-RAFT-001 — ABIERTA, PRIORITARIA (decision de Alonso DAY310: ANTES de REA)
etcd-server con HTTPS, autenticacion de componentes y en HA con Raft por instalacion, entregando las claves HMAC a los
componentes en ventana de dos (activa + anterior). Minimo dos PR, puede que mas. Absorbe la mitad etcd-server de E4:
persistir las claves y no regenerarlas en cada arranque (hoy viven solo en memoria: tras cada reinicio del etcd-server
el bronce firmado con la clave anterior ya no se puede verificar) y la desincronizacion con adapters y conversor que la
pidieron antes del reinicio. Cierra DEBT-ETCD-SECRETS-UNAUTHENTICATED-001 y DEBT-ETCD-SECRETS-CONFIG-HARDCODED-001;
enlaza con DEBT-ETCD-REMOTE-ADMIN-001. Mientras no exista, F1 (abajo) hace del etcd-server un punto unico de fallo del
arranque. Va antes de REA porque REA lo senalaria de inmediato. El HA del etcd-server se viene pidiendo desde hace mas
de seis meses.

### DEBT-ETCD-MASTER-CLUSTER-001 — ABIERTA (mas adelante, DAY310)
Un etcd-server maestro (cluster por zona horaria) capaz de hablar con los etcd-server de cada despliegue y de guardar
su copia de respaldo. Despues de DEBT-ETCD-HA-TLS-RAFT-001 y de DEBT-FW-HMAC-KEY-ALARM-001.

### DEBT-ETCD-SECRETS-CONFIG-HARDCODED-001 — ABIERTA (D4, DAY310)
El etcd-server ignora el bloque `secrets` de su JSON (valores fijos en main.cpp). El JSON es la ley: leerlo, con
[CONFIG]/[CONFIG-DEFAULT] por campo.

### DEBT-BRONZE-KEY-ID-001 — ABIERTA (DAY310)
Re-verificar el grafo a posteriori es imprescindible y la retencion la fija la ley (pueden ser anos). Hoy un segmento
no dice con que clave se firmo. Preferencia de Alonso (con dudas): camino b, la huella de la clave en el nombre del
segmento; historial de claves en Vault (solo versiones de clave); registro de ingesta por segmento fuera de Vault.
Antes de disenar: medir cuanto vive el bronce en disco y quien depende del formato del nombre del segmento. Depende de
la persistencia de claves de DEBT-ETCD-HA-TLS-RAFT-001: sin ella no hay historial que guardar.

### DEBT-FW-HMAC-KEY-ALARM-001 — ABIERTA, ampliada DAY310: comportamiento identico de los componentes ante el etcd-server
Decision de Alonso: sniffer, ml-detector y firewall se comportan EXACTAMENTE igual con el etcd-server, en el camino
feliz y en todos los casos limite. Va justo despues de DEBT-ETCD-HA-TLS-RAFT-001 y antes de REA.
Hoy (leido en el codigo DAY310) el firewall pide la clave una sola vez al arrancar (zmq_subscriber.cpp); sin clave da
un solo WARN ("CSV signing disabled") y no escribe filas de su CSV (solo `if (hmac_key_.has_value())`), nunca la vuelve
a pedir y, si el etcd-server se reinicia con otra clave, sigue firmando con la vieja para siempre (filas que ya nadie
puede verificar). El ml-detector, con el paso 3, si comprueba, avisa, recupera y corta segmento. Casos a cubrir igual
en los tres: etcd-server caido al arrancar, responde sin clave, cae con el pipeline en marcha (modo extendido con la
vigente), vuelve con otra clave (ventana de dos), clave invalida; alarma periodica por intervalo del JSON; solo la
huella en el log. Medir antes el sniffer (que pide, cuando y que hace sin respuesta).

### Decision F1 (Alonso DAY310), con su coste anotado
Sin etcd-server el ml-detector no arranca (ya era asi, main.cpp:154-163): un componente sin registro podria inyectar
datagramas fabricados. Coste: hasta DEBT-ETCD-HA-TLS-RAFT-001, si el etcd-server no esta al arrancar no hay
clasificacion ni firewall. Y el argumento del impostor necesita un etcd-server que autentique, que hoy no hay
(DEBT-ETCD-SECRETS-UNAUTHENTICATED-001). Revisar F1 cuando se decida la mitigacion.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY310
Del inventario DAY310: parcheadores de d285, d306 y d309 ya aplicados; monitor_day23.sh, tsan_investigation_inside_vm.sh,
day287_medir_sumidero.sh, d281_fastalert_ts.sh, write_day208_continuity.py. Comprobar con git grep que nada los llama
antes de borrar.

### Lecciones DAY310
Un recuento por fichero se hace con git grep -c, no con cut -d: (rutas con ":"). La fecha de un cambio es su llegada a
la rama que corre. Antes de borrar un componente, mirar quien lo compila, no solo quien lo llama. "Firmado" no es una
sola cosa: cada canal tiene su mecanismo. Antes de inventar un parametro, leer el validador. Una prediccion de git status
lleva su premisa explicita. Antes de una hipotesis sobre una cuenta, leer el codigo que cuenta. Cada corrida se nombra
por lo que cambio. Una decision de seguridad se contrasta con lo que hace hoy, en su codigo, el componente del que
depende.

### Orden de ramas despues de DAY310 (decision de Alonso)
1. Terminar feat/rag-logger-retire (P4, reinicio del etcd-server, paso 5, EMECAS+++, PR).
2. DEBT-ETCD-HA-TLS-RAFT-001: HTTPS + autenticacion + claves persistidas en ventana de dos + HA Raft (minimo dos PR).
3. DEBT-FW-HMAC-KEY-ALARM-001 ampliada: sniffer, ml-detector y firewall identicos ante el etcd-server.
4. REA (para aprender y porque se usara a menudo).
Mas adelante: DEBT-ETCD-MASTER-CLUSTER-001. Residuos del repo (DEBT-REPO-RESIDUOS-001): sitio por decidir.

## DAY311 — rama feat/rag-logger-retire (P4, reinicio del etcd-server, paso 5)

Documento: `docs/ml-heads/day310_diseno.md`, secciones 13 (P4, etcd alcanzable) y 14 (reinicio, paso 5, test de Kuzu).
Parcheadores de un solo uso en logs/lab/day311/tools (no se commitean). Commits: 4d152671 (AISLADO + P4) y 7ae4c93c
(paso 5 + test de Kuzu + instrumento de reinicio).

### DEBT-RAG-LOGGER-BRANCH-001 — EN CURSO (esta rama, pasos 1-5 hechos)
Hechos DAY311: P4 explicado y cerrado (abajo); instrumento de reinicio del etcd-server medido (R1-R6 como se
predijo, R7 explicado); paso 5, el resumen del contrato lee el esquema del descriptor [CONTRACT-ESQUEMA-D311].
EMECAS+++ production sobre 7ae4c93c (punta de codigo): rc 0, los 5 E2E del lab con RESULTADO PASA (reinicio antes,
ordenada, kill9, protegidos y mitigacion), componentes 9/23/13/3/82, 19 carteles "PASSED". Queda: PR.

### OBS-FW-SOMBRA-DROP-FUERA-EPISODIO-001 — CERRADA DAY311 (4d152671)
Causa medida en el bronce de p3: los 2 DROP de más eran de 192.168.100.11 → 192.168.100.12 TCP (agente Wazuh de la VM
de Zeek → wazuh-manager, dport 1514), dos eventos del mismo flujo con p1 0,74 y 0,70: falso positivo aislado de la
etapa 2, NO efecto del paso 3. El resumen cuenta todo DROP; el FIN solo los de su víctima; una víctima que nunca llega
a episodio se borraba sin rastro. Arreglo [SOMBRA-AISLADO-D311]: registro AISLADO por víctima que no llega a episodio,
línea `[SOMBRA-DDOS] aislados:` por resumen (drop, victimas, detalle_omitido, drop_pendientes_fuera/_episodio), P4 =
FIN + alertas + aislados + pendientes; casos 7-10 en test_ddos_shadow_policy (mutación: fallan los 4). Protegidos p4:
PASA, 16116 = 10746 + 5370 + 0 + 0. EMECAS+++ DAY311 (3 VMs, sin Zeek ni Wazuh): P4 PASA con 16129 = 10750 + 5375 +
aislados 4 + 0, y los 4 son OTRA causa: `AISLADO victima=192.168.100.1 proto=17 eventos_drop=4 ventanas_positivas=0`
de .50, la primera ventana del ataque (5630) con < m DROP; el estado se borraba y el episodio empezaba en la siguiente
(INICIO 5633). Es el mecanismo que DAY300 sospechaba para los 4 de antes2 (en p3 no era ese; en EMECAS si). Dos
causas medidas de DROP fuera de episodio, las dos visibles ahora en AISLADO. Sin este arreglo, ese EMECAS daba FALLA en P4.

### DEBT-DDOS-V2-ETAPA2-FP-BENIGNOS-001 — ABIERTA, dato DAY311
Segundo caso medido: 2 eventos de un flujo legítimo .11 → .12:1514 (agente Wazuh) con p1 0,74/0,70 durante el ataque de
protegidos p3; de 45 filas .11 → .12 solo esas 2 pasaron la etapa 1. En p2 y p4 (43 filas) ninguna. En EMECAS (3 VMs)
no hay Zeek ni Wazuh, asi que este caso no puede salir alli. Con AISLADO, en produccion se ven en el log del firewall.

### DEBT-ETCD-SECRETS-UNAUTHENTICATED-001 — ABIERTA, MEDIDA DAY311
Desde el client (ml-client, .50/.51): `curl http://192.168.100.1:2379/secrets/keys` → 200. El etcd-server escucha en
0.0.0.0:2379. La posición del atacante en el lab alcanza el servicio que entrega y rota las claves HMAC sin
autenticación. (No se pidió /secrets/ml-detector: no hacía falta sacar una clave para el dato.)

### DEBT-ETCD-HA-TLS-RAFT-001 — ABIERTA, PRIORITARIA, datos medidos DAY311
Reinicio del etcd-server con el pipeline vivo (day311/lab_etcd_reinicio_1): el bronce firmado antes (3380 filas, 11
segmentos) solo verifica con la clave anterior, que el etcd-server ya no tiene; tras el reinicio no se puede
re-verificar. El registro vuelve vacío salvo el propio etcd-server: los tres componentes reciben 404 en cada latido y
nadie se vuelve a registrar. Leído: `get_hmac_key` genera la clave en la primera petición con consulta y generación bajo
bloqueos separados (dos primeras peticiones simultáneas podrían generar dos claves).

### DEBT-ETCD-HEARTBEAT-LOG-STATUS-001 — ABIERTA (nueva DAY311)
El endpoint `/v1/heartbeat` del etcd-server escribe `log_request(req, 200, …)` antes de decidir y luego responde 404 si
el componente no está registrado: el log dice 200 cuando la respuesta es 404. Registrar el estado real.

### DEBT-FW-HMAC-KEY-ALARM-001 — ABIERTA, ampliada DAY311
Medido: los latidos fallidos no se ven. `http::post` (etcd-client) escribe `HTTP POST connection failed` / `HTTP POST
failed: 404` y devuelve false; `send_heartbeat()` no lo mira y el `catch` con `Heartbeat failed` nunca salta. Un
componente que el etcd-server ya no reconoce no lo sabe. Entra en el comportamiento idéntico de los tres ante el
etcd-server: latido rechazado = re-registro o alarma periódica, igual en sniffer, ml-detector y firewall.

### DEBT-KUZU-TEST-DANGLING-001 — ABIERTA (arreglo DAY311, prueba pendiente)
test_kuzu_graph_sink guardaba un string_view a un flow_uid temporal (comportamiento indefinido; arreglado
[KUZU-TEST-DANGLING-D311]). ExplicitCommitPersistsBatch falló 2 de 3 veces DAY311 con el binario entero (1 NetworkFlow
en vez de 2). La predicción del "antes" con el test aislado falló (0 de 50): aislado no reproduce. Pendiente: binario
entero viejo frente a nuevo, 50 y 50, y AddressSanitizer. Revisar si otros tests pasan temporales a make_bindings.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY311
`scripts/timebase/__pycache__/` aparece como `??` (lo genera d311_p4_cuentas.py): añadir `__pycache__/` al .gitignore.

### Lecciones DAY311
Un recuento por víctima no se compara con uno global sin preguntar qué otras víctimas hay. Un instrumento débil (una
foto cada 10 s) no refuta nada. Una columna que depende de una función apagada no discrimina. Antes de medir un
servicio, comprobar que está en marcha. El prompt del terminal no dice en qué máquina se está: hostname primero. Antes
de predecir el texto de un log, leer la función que lo escribe. Un fallo intermitente se reproduce en las condiciones
en que falló. Un log puede mentir: el etcd-server escribe 200 y responde 404.

### Orden de ramas después de DAY311 (sin cambios)
1. Terminar feat/rag-logger-retire (EMECAS+++, PR).
2. DEBT-ETCD-HA-TLS-RAFT-001 (con los datos medidos DAY311).
3. DEBT-FW-HMAC-KEY-ALARM-001 ampliada.
4. REA.
Más adelante: DEBT-ETCD-MASTER-CLUSTER-001. Residuos: sitio por decidir.

## DAY312–314 — rama feat/etcd-mtls-vault (PR1 de DEBT-ETCD-HA-TLS-RAFT-001: etcd-server en un nodo, HTTPS + mTLS, claves en Vault)

Documento: `docs/ml-heads/day312_diseno.md` (diseño y secciones de resultados DAY312, DAY313 y DAY314). Parcheadores de
un solo uso, no se commitean. Commits: DAY312 e7309db2 … ee6d07ac (VM etcd, Vault servidor, etcd 3.6.16, despliegue,
4b.1); DAY313 f4658796 (4b.2); DAY314 a29942fc (4b.3) y 0ddfe530 (4b.4).

### DEBT-ETCD-HA-TLS-RAFT-001 — EN CURSO (PR1: pasos 0-4 hechos salvo 4b.6)
- 4b.2: HTTPS + mTLS, autorización por (OU, CN) con tabla en el JSON, `tls.modo` mtls|http (http solo en el defender
  hasta el paso 6), registro y latido del etcd-server en proceso, `[ETCD←]` con el status real. Medido 20/20.
- 4b.3: registro en el etcd real (gRPC + TLS, RBAC); muerto se marca y no se borra; etcd caído = lecturas de la copia y
  escrituras 503. Medido 28/28; etcd de vuelta, primer latido 200 en 0,7 s; parada 0,07–0,12 s.
- 4b.4: claves HMAC en Vault (kv v2, `cas_required=true`), `<CN>/<huella8>` inmutable y `<CN>/ventana` con CAS;
  enfriamiento medido desde la creación de la activa; Vault caído = última ventana con sus dos claves, sin ella 503 y
  nunca una clave sin guardar; lista de direcciones de Vault con reintentos y sin defecto. Medido 29/29 (banco y lab),
  ctest 9/23/13/7/82. En el banco, un fallo real (la copia no traía la clave anterior tras reiniciar) cazado por la 2.ª
  pasada del instrumento y arreglado con su test.
- Decisiones DAY314 (V1-V4, direcciones sin defecto, `almacen.endpoints`/`prefijo` desde el inventario, un clúster por
  despliegue, marcador de despliegue descartado): en el diseño y en `prompt_day315.md`.
- Siguiente (DAY315): pasos 1-3 de DEBT-ANSIBLE-DEPLOY-CONFIGS-001 (abajo). Después 4b.6, pasos 5-8.

### DEBT-ETCD-HEARTBEAT-LOG-STATUS-001 — CERRADA DAY313 (4b.2)
`[ETCD←]` se escribe después de responder, con el status real, el CN y el OU. Medido: el latido de un no registrado sale
`status=404`.

### DEBT-ETCD-SECRETS-UNAUTHENTICATED-001 — CERRADA en la VM etcd (4b.2); el defender, hasta el paso 6
Con mTLS: sin certificado o de otra CA no hay respuesta HTTP; `/seed` y `/secrets/keys` fuera (403). El defender sigue en
`tls.modo=http` (transición, aviso periódico `[ETCD-TLS-DESACTIVADO]`) hasta el paso 6.

### DEBT-ETCD-SERVER-LOG-TIMESTAMP-001 — ABIERTA (nueva DAY314)
El log del etcd-server no lleva hora: 143 `std::cout/cerr` en `src/` e `include/` (solo `secrets_manager` usaba spdlog).
Un grep del log mezcla arranques sin poder saber cuál es cuál (medido DAY314). Arreglo: un único logger con la hora
como primer campo, patrón en el JSON (defecto ISO-8601 UTC con milisegundos) registrado con su origen, y un test que
compruebe que cada línea empieza por la hora. Decisión de Alonso: parcheador aparte, antes del paso 8.

### DEBT-ANSIBLE-DEPLOY-CONFIGS-001 — ABIERTA (nueva DAY314), plan aprobado para DAY315
Medido: el stage «Deploy Configs — Ansible/Jinja2» de `Jenkinsfile.prod` nunca pudo funcionar. Ansible solo carga
`group_vars/` junto al inventario o al playbook y el repo las tiene en `ansible/group_vars/` (`argus_config_base`
indefinida; reproducido con ansible-core 2.14.18, la del defender). Con las variables arregladas, las plantillas de
DAY161 sobrescriben `sniffer.json` (-502/+8 de 561 líneas) y `ml_detector_config.json` (-371/+9 de 423), y en dev el
destino es `/vagrant`: los JSON del repo. `dev.yml`/`prod.yml` duplican `argus_dev.yml`/`argus_prod.yml`.
Plan (Alonso DAY314):
1. Borrar las dos plantillas, sus tareas y los duplicados; después mover `group_vars` junto al inventario.
2. etcd-server por entorno: tarea que toma el JSON del repo y sustituye solo `almacen.endpoints` y `almacen.prefijo`
   desde el inventario; escribe en `/etc/ml-defender/etcd-server/etcd-server.json` de la VM etcd (nunca en `/vagrant`)
   y comprueba `--check-config`. Dev: target del Makefile con el inventario dev (un miembro elegido a mano); la VM etcd
   entra en el inventario. Pseudo-distribuido: Jenkins con el inventario de preproducción (crearlo) o producción.
3. `almacen.endpoints` en modo etcd sin defecto: `[ETCD-ALMACEN-FATAL]`, no arranca.

### DEBT-CONFIG-JINJA2-PIPELINE-001 — ACTUALIZADA DAY314 (punto 4 del plan, diferido)
Cambio de enfoque: nada de plantillas completas que se desfasan (medido: las de DAY161 destruirían los JSON). El patrón
es el del etcd-server: JSON del repo como única fuente + solo los campos del despliegue sustituidos desde el inventario.
Aplicarlo a sniffer y ml-detector (y al resto de la lista de DAY161) cuando toque.

### Preguntas abiertas (Alonso decide, PR2)
- Arrancar sin etcd-server: modo sin registro (cifrado ZMQ intacto, sin bronce ni grafo) frente a no arrancar (DAY310).
  Alonso DAY314: «arrancar desprotegido es muy peligroso si un atacante ha entrado en la DMZ».
- Una CA por despliegue (falla cerrado si una plantilla apunta al clúster de otro despliegue). El marcador de
  despliegue en etcd quedó descartado.

### Pendientes de DAY313 que siguen abiertos
`make up` no levanta la VM etcd (añadirla antes del paso 8); fijar cpp-httplib en `v0.63.0`; `test_autonomy_integration`
falló una vez en el banco (vigilar); `scripts/timebase/__pycache__/` al .gitignore (DEBT-REPO-RESIDUOS-001).

### Lecciones DAY312–314
Probar lo que se compila en el mismo sistema y con las mismas opciones (Debian 12, GCC 12, production): un GCC 13 sin
LTO no ve el falso `-Wstringop-overflow` de GCC 12. Un parcheador no está aplicado hasta que `--check` lo dice. Un
instrumento se pasa al menos dos veces seguidas: la primera parte de un estado limpio. Una predicción que depende del
estado se escribe en función del estado medido justo antes. Un camino de despliegue que nadie ha ejecutado no existe:
medirlo antes de construir encima (Ansible DAY314).

## DAY315 — rama feat/etcd-mtls-vault (DEBT-ANSIBLE-DEPLOY-CONFIGS-001 pasos 1-3 y 4b.6)

Documento: `docs/ml-heads/day312_diseno.md`, sección «Resultados DAY315». Commits: fbd42be4 (paso 1), 58cb72ac
(pasos 2a-2c), 23c2e4f8 (paso 3), 68ebbdaa (4b.6). Medido al final: ctest 9/23/13/7/82; registro 28/28; claves 29/29;
paso 3 15/15 y B4 10/10, dos veces seguidas cada uno; `d312_etcd_vm_deploy.sh` PASA (binario `6d837186`);
`make deploy-configs` dev `etcd ok=7 changed=0`.

### DEBT-ETCD-HA-TLS-RAFT-001 — EN CURSO (PR1: pasos 0-4 hechos, 4b.6 incluido)
- 4b.6 / B4: `/register` con el CN completo (`/secrets/<CN>`, `/config/<CN>`); antes `firewall-acl-agent` acababa en
  `/secrets/firewall` y con mTLS daba 403. `crypto_token` fuera del servidor y de etcd-client.
- `HttpEtcdRegistrar` y `CryptoEpochCoordinator` (common/, ADR-045): ningún binario los usa; se decide en el paso 5.
- Siguiente: paso 5 (libetcd_client con TLS y lista de endpoints; hoy sniffer, ml-detector y firewall solo usan
  `endpoints[0]`), empezando por medir qué cliente usa cada uno. Luego pasos 6, 7 y 8.

### DEBT-ANSIBLE-DEPLOY-CONFIGS-001 — CERRADA DAY315 (pasos 1-3; el punto 4 sigue en DEBT-CONFIG-JINJA2-PIPELINE-001)
- Paso 1: fuera las plantillas Jinja de sniffer y ml-detector, sus tareas y los `group_vars` duplicados; `group_vars`
  junto al inventario. Medido antes: `make deploy-configs` sí cargaba variables y habría sobrescrito los JSON del repo.
- 2a: clave de despliegue propia (defender → usuario `argus-deploy` de la VM etcd, huella publicada). Cazado:
  `ansible.cfg` con `host_key_checking = False` dejaba conectar con una huella falsa; arreglo con
  `ansible_host_key_checking: true`.
- 2b: Ansible escribe `/etc/ml-defender/etcd-server/etcd-server.json` en la VM etcd = JSON del repo con
  `almacen.endpoints`/`almacen.prefijo` del inventario, validado con `--check-config`. `d312` ya no lo copia.
- 2c: inventarios reales fuera del repo, ejemplo RFC 5737 dentro, `INVENTARIO=` obligatorio en
  `deploy-configs-prod`, `ARGUS_INVENTARIO` obligatorio en `Jenkinsfile.prod`, sin `etcd_servers` = `[ETCD-CONFIG-ENTORNO]`.
- Paso 3: en modo etcd los campos del almacén (endpoints, prefijo, tres rutas; endpoints sin repetir) son fatales
  (`[ETCD-ALMACEN-FATAL]`); sin endpoints se niega a arrancar en 0,04 s.

### DEBT-ETCD-CLIENT-DEAD-VARIANTS-001 — CERRADA DAY315 (68ebbdaa)
Borradas `etcd_client_base.cpp`, `etcd_client_manual.cpp`, `etcd_client.hpp.day54_hmac_only` y
`etcd_client.cpp.day54_broken`. Los 9 `*.backup*` ignorados que quedan van a DEBT-REPO-RESIDUOS-001.

### Medido DAY315: Jenkins no puede hacer preproducción hoy
`Jenkinsfile.dev`: «Build .deb» y «Deploy Vagrant Test» son un `echo` de DEBT-PACKAGE-DEB-001 y DEBT-DEPLOY-VAGRANT-001.
`Jenkinsfile.prod`: pide el agente `argus-server`, que no existe, y lanza `vagrant up`. Solo el etcd-server tiene
despliegue de binarios (`d312_etcd_vm_deploy.sh`, desde el Mac). DEBT-DEPLOY-VAGRANT-001 no tiene entrada propia en este
BACKLOG (solo aparece en la lista de DAY167).

### Preproducción de laboratorio (DAY315) — fusionada en DEBT-LAB-PREPROD-TOPOLOGIAS-001 (sección DAY316, abajo)
Prevista como DEBT-PREPROD-LAB-001; la entrada de DAY316 pide fusionarlas, así que no se abre un identificador nuevo.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY315
9 `*.backup*` ignorados en `etcd-client/` y `etcd-server/` (engañaron a un `grep -r` del parcheador de 4b.6); binario
`firewall-acl-agent/fuzz/fuzz_validate_chain` trackeado; `scripts/timebase/__pycache__/`.

### Pendientes DAY315
- RBAC de etcd por prefijo en producción: el rol del lab cubre `readwrite /argus/`; con prefijos por despliegue
  (`/argus/<hospital>/<planta>/`) tiene que cubrirlos.
- `d312`: 25 paquetes Debian frente a 26 medidos DAY314; sin explicar.
- Siguen: `make up` sin la VM etcd (antes del paso 8; tras parar el Mac queda `aborted`), cpp-httplib sin fijar a
  `v0.63.0`, `test_autonomy_integration`, DEBT-ETCD-SERVER-LOG-TIMESTAMP-001, DEBT-CONFIG-JINJA2-PIPELINE-001.

### Lecciones DAY315
Una comprobación de huella que nadie ha visto fallar no comprueba nada: control negativo con huella falsa. Antes de
ejecutar un target «de configuración», medir adónde escribe. Una VM recién arrancada puede tener dpkg cogido: se espera.
Ficheros ignorados engañan a `grep -r`: `git grep`. El mensaje de `fbd42be4` no describe el cambio; la historia no se
reescribe, queda descrito aquí.

## DAY316 — diseño (conversación): firewall en modo pasarela, agresor interno y estado compartido

Conversación de diseño, sin código. No cambia el orden de ramas (sigue PR1/PR2 de DEBT-ETCD-HA-TLS-RAFT-001). Punto de
partida: ¿pararía aRGus un gusano tipo WannaCry (EternalBlue/DoublePulsar, SMB 445, todo de 2017 y todavía peligroso en
hospitales con equipos médicos sin parchear)? Respuesta: el cifrado ocurre en el host y es invisible desde la red; la
propagación es muy visible, pero pararla depende más de DÓNDE actúa el firewall que del modelo.

### DEBT-FW-ENFORCEMENT-POINT-001 — AMPLIADA DAY316
Sigue vigente lo de DAY301 (lista de cadenas INPUT/FORWARD en el JSON, defecto INPUT con [CONFIG-DEFAULT]). Se añade:
- Leído en el código DAY316: un único salto `INPUT -I 1 -j <cadena>` ([ARGUS-CADENA-D301],
  `firewall-acl-agent/src/core/iptables_wrapper.cpp` 449-548). El enum `IPTablesChain` ya conoce FORWARD, pero nada lo
  engancha. El agente protege solo la máquina donde está instalado (servidor de la DMZ, norte-sur). El tráfico de un PC a otro dentro del mismo segmento conmutado no pasa por ningún Linux: ni INPUT ni
  FORWARD lo ven. Contra la propagación lateral hace falta un punto de control entre segmentos (pasarela Linux entre
  VLANs con FORWARD) o bloqueo en el switch.
- En modo pasarela: INPUT (proteger la propia pasarela) y FORWARD a la vez.
- dry_run debe simular también las reglas de FORWARD (como se exigió para INPUT en DAY301).
- Hipótesis a medir: qué pasa con las conexiones ya establecidas (conntrack) cuando entra el bloqueo.

### DEBT-FW-PROTECTED-RANGES-INTERNAL-AGGRESSOR-001 — ABIERTA (nueva DAY316), decide Alonso
Medido en el diseño (DEBT-FW-PROTECTED-RANGES-001, DAY300): aRGus nunca bloquea un rango protegido (defecto RFC 1918 y
fc00::/7). Es lo correcto para DDoS (agresor externo), pero en una propagación tipo WannaCry el agresor es un host
interno, es decir, una IP protegida: aunque la cabeza ransomware lo detecte, el firewall se negaría a bloquearlo.
Opciones:
- A: protección por cabeza (los rangos protegidos valen para las cabezas de tráfico externo; ransomware puede aislar).
- B: bloquear solo el tráfico lateral del host interno (hacia otros internos y en los puertos de propagación: 445, 135,
  139), dejándolo alcanzable para que el admin lo investigue. Propuesta de Claude: la más prudente en un hospital.
- C: aislamiento total con doble llave (interruptor propio en el JSON, defecto false, aviso muy visible en el log).
Relación: DEBT-IRP-NFTABLES-001 (argus-network-isolate aísla una interfaz de la propia máquina, no un host interno
remoto) y la regla permanente DAY142 (nunca señal única; un FP sobre un equipo médico es inaceptable).

### DEBT-FW-MULTI-AGENT-SHARED-STRIKES-001 — ABIERTA (nueva DAY316), después de la PR2 (HA Raft)
Doble protección en un despliegue: el mismo paquete Debian en dos papeles, servidor de la DMZ (INPUT) y pasarela entre
segmentos (INPUT+FORWARD). Las capas fallan por separado. Problema: `strike_states_` vive en cada agente; con dos
agentes una IP puede ir por strikes distintos en cada uno.
- El etcd-server sigue SIN estado (D1, DAY312: fachada HTTPS); el estado va al etcd real, como el registro y los
  latidos. Ruta propuesta: `<prefijo>/firewall/strikes/<ip>`.
- "Un episodio = un strike" con dos agentes: transacción con compare-and-swap en etcd (mismo patrón que
  `cas_required=true` en Vault).
- Volumen bajo (un strike por episodio, nunca por paquete): encaja con etcd. Nada de tráfico de alta frecuencia ahí.
- Con etcd caído: cada agente sigue bloqueando con su copia en memoria, aviso en el log y sincronización al volver
  (regla DAY314: proteger al hospital primero).
- Autorización por CN de instancia (p. ej. firewall-acl-agent-nodo2): solo la ruta de strikes.
- El ipset sigue siendo local; en etcd va el expediente (strikes, último DROP, escalón). El volcado de `strike_states_`
  en la parada queda como copia local de respaldo.
- Ámbito por agente en su JSON (modo, rangos protegidos, cabezas que le competen); logs identificando al agente.
Orden: (1) FORWARD en un agente, medido; (2) dos agentes con estado independiente, midiendo las inconsistencias
reales; (3) estado compartido en etcd, con el HA cerrado.

### DEBT-LAB-PREPROD-TOPOLOGIAS-001 — ABIERTA (nueva DAY316), cuando todas las cabezas estén operativas
Laboratorio con las dos configuraciones y la doble protección: servidor de la DMZ (INPUT) y pasarela Linux con
`ip_forward=1` entre dos subredes (FORWARD), con el sensor viendo el tráfico de un PC a otro. Métrica principal por
topología: tiempo desde la detección hasta que la regla está aplicada. Si la entrada del entorno de preproducción de
DAY315 (VM objetivo mínima, campo de pruebas de DDoS y ransomware) se registra aparte, fusionarlas.
Fusión DAY315 (prevista como DEBT-PREPROD-LAB-001): objetivo Alpine diminuto (128–256 MB), el client como atacante,
DDoS y ransomware SIMULADO (Atomic Red Team / mitre-start); solo funcional, no de capacidad (Mac de 2019). Solo cuando
todas las cabezas estén certificadas (hoy solo DDoS). Antes, medir la RAM. Después del paso 6 de DEBT-ETCD-HA-TLS-RAFT-001.

### DEBT-RANSOMWARE-ML-HEAD-INERT-001 — nota DAY316 para la reescritura de la cabeza
- Desde la red se ve la propagación (un host interno abriendo conexiones al 445 hacia muchos destinos; EternalBlue/
  DoublePulsar sobre SMBv1; DNS del killswitch; Tor), no el cifrado. La pieza ya existe: `count_unique_ips` solo
  destino (diversidad SMB, `time_window_aggregator` cpp:240).
- Las firmas de EternalBlue/DoublePulsar (Suricata) cubren WannaCry original; la cabeza aporta en variantes sin firma.
  El caso difícil: propagación con credenciales robadas (PsExec/WMI, estilo NotPetya), parecida a un admin.
- Datos reales, nunca sintéticos (detonación controlada en red aislada, VMs Windows sin parchear).
- Criterio de HECHO propuesto: dos métricas por separado, recall sobre el host que se propaga y tiempo hasta la
  regla aplicada. Predicción escrita antes de medir: detección alta; contención desconocida hasta medir la topología;
  el cifrado en el paciente cero, imposible desde la red.

## DAY316 — paso 5, commit A (rama feat/etcd-mtls-vault)

Documento: `docs/ml-heads/day312_diseno.md`, sección «Resultados DAY316 — paso 5, commit A». Commit `fe99a7e70` (42 ficheros,
+1045/-1068). Medido: `test-components` 9/23/13/7/82; los tres componentes registrados por mTLS en el etcd-server de la VM
etcd, cada uno con su CN; `test-e2e-synthetic` PASSED; `mitre-start` rc 0 (argus 1518, suricata 32, zeek 1074, invariante 0,
1051 corroborados).

### DEBT-ETCD-HA-TLS-RAFT-001 — EN CURSO (paso 5: commit A hecho)
libetcd_client habla HTTPS con certificado de cliente, con lista de 1-7 direcciones (sin respuesta o 5xx: siguiente; 4xx:
respuesta final) y un lector único del bloque `etcd`. sniffer, ml-detector y firewall usan el etcd-server de la VM etcd
(`https://192.168.100.20:2379`). Siguiente: commit B (DEBT-FW-HMAC-KEY-ALARM-001), después paso 6 (etcd-server de la VM como
servicio, `make up` levanta la VM etcd, fuera el etcd-server del defender y los modos http/memoria), 7 y 8.

### DEBT-HMAC-KEY-INSECURE-TRANSPORT-001 — CERRADA DAY316 (lo que hacía de ella una P1)
La clave HMAC ya no viaja en claro ni sin autenticación: los componentes la piden por mTLS con su certificado
(`/secrets/<CN>`, solo el CN propio) y mitre/ctu/custom-start por mTLS con el certificado de `bronze-to-gold-converter`
(`/secrets/valid/ml-detector`, regla `ou:bronze-to-gold-converter`); las claves viven en Vault (PR1). Medido en mitre-start:
0 descartadas en los tres converters. Queda, con su propia entrada: el converter recibe la clave por variable de entorno
(DEBT-BRONZE-KEY-PROVISIONING-001). Hasta el paso 6 el etcd-server del defender sigue arrancando en HTTP con claves de
memoria que ya no usa nadie.

### DEBT-ETCD-CLIENT-MANUAL-TESTS-CTEST-001 — ABIERTA (nueva DAY316, decisión de Alonso)
`test_hmac_integration_client`, `test_put_config_integration` y `test_service_discovery` (etcd-client) nunca han entrado en
ctest y necesitaban un etcd-server en HTTP. En el commit A solo pasan a `endpoints = {"https://127.0.0.1:2379"}` y les falta
la PKI. Entran en ctest como los demás, con la PKI desechable de `test_etcd_cliente_tls` (E2).

### DEBT-ETCD-CONFIG-SIZE-ENDIAN-001 — ABIERTA (nueva DAY316, medida)
`PUT /v1/config/<CN>`: el cliente antepone el tamaño original en little-endian (`etcd_client.cpp`, `memcpy` de un
`uint32_t`) y el etcd-server lo lee en big-endian (`etcd_server.cpp` 374-378). Medido en la VM: `Size mismatch:
header=3882352640 vs HTTP=26855` (26855 = 0x68E7 → bytes `E7 68 00 00` → 0xE7680000). El servidor descarta el prefijo y
usa la cabecera HTTP, así que hoy guarda bien. Arreglo: un único orden de bytes escrito en los dos lados y con test; con
el arreglo, el desacuerdo pasa de aviso a error.

### DEBT-PKI-AT-REST-001 — ABIERTA (nueva DAY316)
`ca.key` en el Mac y las `.key` de los componentes en claro en disco (0600 root). En producción, la CA fuera de línea y lejos
del despliegue; para las claves de cliente, pedirlas a Vault al arrancar y tenerlas solo en memoria, o TPM/HSM.

### DEBT-GRAPH-HUECO-SIN-CLAVE-001 — ABIERTA (nueva DAY316)
Estado deseado de Alonso: sin etcd-server el pipeline sigue protegiendo aunque no pueda firmar. Ese periodo tiene que verse en
el grafo como evento (p. ej. una fila firmada de tipo hueco al recuperar la clave, con inicio, fin y filas perdidas), no solo
en el log (`[BRONCE-SIN-CLAVE]`). Toca correlation_v1: diseño propio.

### DEBT-CONFIG-AT-REST-PROTECTION-001 — PROPUESTA DAY316 (pendiente de que Alonso la confirme)
Los JSON de los componentes son configuración sensible (direcciones del etcd-server, rutas de certificados, rangos
protegidos, umbrales). Hoy, en el lab, son ficheros del repo legibles en `/vagrant`. Propuesta para producción: propiedad de
root y permisos mínimos, integridad comprobada al arrancar (firma, como los plugins) y entregados solo por Ansible; el
cifrado en reposo (TPM/LUKS) se mide aparte. El código no se puede ejecutar cifrado: lo que se protege es el disco y el
camino de entrega.

### DEBT-LAB-VAULT-CLAVES-PRUEBA-001 — ABIERTA (nueva DAY316)
`d314_claves_medir.sh` rota con `force` la clave del CN real `ml-detector`, y cada pasada deja en Vault claves inmutables para
siempre (medido: `c10f19d3` → `60768287`), además de `argus-hmac/d312/prueba`. Propuesta: un CN de prueba propio para los
instrumentos y rehacer la VM etcd antes del paso 8.

### DEBT-PIPELINE-STATUS-LIVENESS-001 — AMPLIADA DAY316
Alonso: `pipeline-status` está desfasado. Además de mirar solo el proceso, enseña el etcd-server del defender (que con el
commit A ya no usa ningún componente) y Vault en modo dev, y no ve el etcd-server de la VM etcd. Junto con
DEBT-PIPELINE-STATUS-ALL-VMS-001 y -LOGFILES-001.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY316
Cuatro parcheadores viejos sin trackear en `scripts/` (`d313_4b2_parche.py`, `d313_4b3_parche.py`, `d314_4b4_parche.py`,
`d314_docs_parche.py`); `etcd-client/src/etcd_client_simple.cpp` es un script de bash con extensión `.cpp` (nadie lo
compila); el bloque `etcd` de `correlation-engine/config/correlation_engine.json` (declarado, no consumido, con
`localhost:2379`).

### Pendientes DAY316
- `registerService` con rutas escritas en el código (sniffer `/vagrant/sniffer/config/sniffer.json`, firewall
  `../config/firewall.json`): debe registrar el JSON con el que arrancó. Commit B o paso 6.
- El etcd-server de la VM se arranca a mano (`vagrant ssh etcd -c "bash /vagrant/scripts/etcd_ha/d313_es_vm.sh arrancar"`,
  sin `sudo`) hasta el paso 6.

### Lecciones DAY316 (commit A)
Una línea de éxito solo vale si es de esta ejecución (`sudo bash d313_es_vm.sh` no pudo escribir su fichero de comprobación
y el `grep` mostró el OK viejo). Un log por comando. Un servidor falso responde también lo que el cliente pide antes de la
ruta bajo prueba.

### Diseño del commit B (DAY316) — `docs/ml-heads/day312_diseno.md`, «Diseño del commit B (paso 5)»
Decisiones G1-G7 de Alonso: un hilo mantenedor en la librería con un solo ritmo (`heartbeat_interval_seconds`: latido si
está registrado, reconexión si no); ninguno de los tres sale por etcd (deja atrás F1 de DAY310); la config se sube al
registrarse y al volver a registrarse, desde el JSON con el que arrancó; el firewall pide su clave cada
`hmac_key.check_interval_seconds` y abre un CSV por clave; fuera la semilla muerta del sniffer. B1 (librería y arranque) y
B2 (clave del firewall, cierra DEBT-FW-HMAC-KEY-ALARM-001).

### DEBT-SNIFFER-LIBPCAP-ETCD-001 — ABIERTA (nueva DAY316, G7)
El sniffer libpcap (variante B, `main_libpcap.cpp`, `sniffer-libpcap.json`) no habla con etcd: ni registro, ni latidos,
ni config subida, aunque su JSON ya trae el bloque `etcd` del commit A. Mismo comportamiento que la variante A cuando se
retome (lector único y mantenedor de la librería).

## DAY316 — paso 5, commits B1 y B2 (rama feat/etcd-mtls-vault)

Documento: `docs/ml-heads/day312_diseno.md`, «Resultados DAY316 — commits B1 y B2». Commits `370210a28` (B1) y `cde7dd213`
(B2). Con ellos el paso 5 de DEBT-ETCD-HA-TLS-RAFT-001 queda hecho: commits `fe99a7e70` (A), `370210a28` (B1), `cde7dd213`
(B2), y sus documentos `c256e88c4` y `8d56ff747`.

### DEBT-ETCD-HA-TLS-RAFT-001 — EN CURSO (pasos 0-5 hechos)
Los tres componentes hablan mTLS con el etcd-server de la VM etcd, arrancan sin él, se registran (o reanudan el latido)
cuando vuelve y suben el JSON de arranque. Siguiente: paso 6 (Vault y etcd-server fuera del defender: etcd-server de la VM
como servicio systemd, `make up` levanta la VM etcd, fuera `tls.modo=http` y los modos memoria, `pipeline-start` sin
`etcd-server-start` del defender), paso 7 (instrumento de reinicio de DAY311 en la VM: medido en parte con B1 y B2, misma
huella y registro conservado) y paso 8 (EMECAS+++ production). La decisión F1 de DAY310 (sin etcd-server el ml-detector no
arranca) queda sustituida por G2 (DAY316): ninguno sale por etcd.

### DEBT-FW-HMAC-KEY-ALARM-001 — CERRADA DAY316 (`370210a28` + `cde7dd213`)
Los tres componentes se comportan igual con el etcd-server (mantenedor común de la librería). El firewall pide su clave cada
`hmac_key.check_interval_seconds` con los mismos casos que el ml-detector (sin clave, modo extendido, confirmada, cambiada,
recuperada) y un CSV por clave. Medido en el lab: clave al arrancar, modo extendido y confirmación con la misma huella.

### DEBT-FW-CSV-SIN-FILAS-EN-GATE-001 — ABIERTA (nueva DAY316, decisión H1 c de Alonso)
Medido: desde D302 el firewall solo escribe CSV en acciones de la mitigación ddos_v2 (`habilitada=false` en el lab): ninguna
fila desde el 29-oct; `test-parquet` validaba ese CSV viejo (verde falso). Criterio de Alonso: en `firewall_blocks-*.csv`
va una fila solo cuando el firewall bloquea de verdad, ordene el bloqueo la cabeza que sea (DDoS, ransomware o las otras
dos); lo que no se bloquea no tiene sentido escribirlo. Falta: que cada cabeza que bloquee escriba su fila, y que el gate
tenga un caso que bloquee para que `test-parquet` valide datos de esa corrida. Pregunta abierta para Alonso: hoy D1 escribe
también `DRY_RUN_BLOCK`/`DRY_RUN_RENEW` (lo que se habría bloqueado); ¿siguen yendo al CSV? Relacionada:
DEBT-FW-LEGACY-STEPS-001 (pasos 5-8 inalcanzables).

### CSV viejo del firewall — archivado DAY316 (decisión H2 de Alonso)
`logs/firewall_logs/firewall_blocks.csv` (19 MB, 29-oct, firmado sin huella conocida) movido a
`logs/firewall_logs/archivo/`. Con B2 ya no lo lee nadie.

### Pendiente de DAY316 cerrado
`registerService` con rutas escritas en el código (sniffer `/vagrant/sniffer/config/sniffer.json`, firewall
`../config/firewall.json`): cerrado con B1 (se sube el JSON de `-c`, en ruta absoluta desde B2).

### Lecciones DAY316 (B1, B2)
Un test con hilos espera al hecho que comprueba. Un servidor falso atiende todos los métodos del cliente. Un `grep -c`
también cuenta líneas de configuración: mirar la línea. Un verde que valida datos de hace una semana no es un verde.

### Plan acordado al cierre de DAY316 (Alonso): primero certificar etcd, después lo demás
1. **Cierre del PR1** (un nodo): paso 6 (etcd-server de la VM como servicio; `make up` y `make emecas` levantan y
   aprovisionan la VM etcd sin pasos manuales; fuera del defender etcd-server, Vault dev y modos `http`/`memoria`;
   `pipeline-status` comprueba el etcd-server Y el etcd de la VM, no solo procesos), paso 7 (reinicio), paso 8 (EMECAS+++).
2. **PR2 — HA de verdad (Alonso: al menos 3 nodos etcd)**: cuántos levanta la imagen, cada uno con su etcd-server y
   Vault HA. Tests nuevos: tirar un nodo (también el líder) y comprobar que uno de los otros dos toma el control; que el
   estado de los componentes (registro, latidos, config) sigue sincronizado entre los nodos; medir cuánto tardan todos
   en estar sincronizados tras la caída y la vuelta. Antes, la RAM (diseño, sección 6: VMs pequeñas o `ip netns`).
3. **DEBT-ETCD-VIGILANCIA-FALCO-WAZUH-001 — ABIERTA (nueva DAY316)**: que Falco y Wazuh vigilen etcd y el etcd-server
   (procesos, ficheros de datos y certificados, puertos, accesos), como el resto del pipeline. Falco ya existe en la VM
   hardened-x86 (`hardened-setup-falco`, DEBT-PROD-FALCO-RULES-EXTENDED-001, DEBT-FALCO-ARGUS-GRAPH-RULES-001); medir qué
   vigila hoy antes de diseñar. Después del PR2 (las reglas dependen de cuántos nodos y dónde).
4. **Producción**: que el Jenkinsfile produzca el pipeline (medido DAY315: hoy no puede; DEBT-PACKAGE-DEB-001,
   DEBT-DEPLOY-VAGRANT-001).
5. **Preproducción**: imagen mínima con dos o tres servidores detrás del firewall en FORWARD, para ver llegar la protección
   a esos servidores (DEBT-LAB-PREPROD-TOPOLOGIAS-001, DEBT-FW-ENFORCEMENT-POINT-001). Cuando el etcd esté certificado y
   las cabezas también.

## DAY317 — diseño del paso 6 de DEBT-ETCD-HA-TLS-RAFT-001 (rama feat/etcd-mtls-vault)

Documento: `docs/ml-heads/day312_diseno.md`, «Diseño del paso 6». Decisiones de Alonso: el Vault dev del defender se
queda hasta DEBT-VAULT-REST-SECRETS-001; los Actos I y III de `emecas++` usan un JSON de prueba propio con `-c`;
`pipeline-status` con estado real (cada miembro etcd: sano, líder, retraso; Vault; etcd-server); sin etcd-server, aviso
claro (`pipeline-start` avisa, EMECAS falla); `ml-defender-etcd-server.service` en la VM etcd y los targets del Makefile
la gestionan allí; un único `etcd-server.json`. Commits previstos: 6a (unidad), 6b (Makefile), 6c (`pipeline-status`),
6d (defender).

### DEBT-VAULT-ENTERPRISE-SMOKE-VM-001 — ABIERTA (nueva DAY317, decisión 2 de Alonso)
`test-e2e-vault` (Acto I) y `vault-fault-inject` (Acto III) arrancan un etcd-server `build-vault` en el defender contra
el Vault dev, con `etcd-server.smoke-enterprise.json` (`http`/`memoria`). Por ellos el código sigue aceptando esos
modos. Se llevan a la VM etcd junto con DEBT-VAULT-REST-SECRETS-001; entonces salen los modos `http`/`memoria`.

### Aclaraciones DAY317 para el PR2
La clave HMAC sale de Vault (etcd-client → etcd-server → Vault), no de etcd; ningún componente habla con Vault. El Vault
que va a HA es el de la VM etcd (raft integrado, 3 nodos). Un etcd-server por máquina junto a su etcd, con la lista de
todos los miembros (etcd lleva cada petición al líder). Por medir: que `EtcdRegistryStore` pase todas las direcciones.
Propuesta: que el playbook de Ansible genere también `vault.hcl` y `etcd.conf.yml` desde el inventario de cada
despliegue (hospital y planta).

## DAY317 — paso 6 de DEBT-ETCD-HA-TLS-RAFT-001 hecho (rama feat/etcd-mtls-vault)

Documento: `docs/ml-heads/day312_diseno.md`, «Resultados DAY317 — paso 6». Commits `8834cad88` (6a: etcd-server de la VM
como `ml-defender-etcd-server.service`), `4df098f34` (6b: Makefile con la VM etcd, `etcd_vm_estado.sh`), `2e7cfea2a`
(6c: `pipeline-status` con el estado real), `86ab61607` (6d: el defender deja el etcd-server).

### DEBT-ETCD-HA-TLS-RAFT-001 — EN CURSO (pasos 0-6 hechos)
El etcd-server corre en la VM etcd como servicio systemd, junto a etcd y Vault, y vuelve solo tras reiniciar la VM;
`make up` y `make emecas` levantan la VM etcd y EMECAS la despliega tras compilar (`etcd-vm-deploy`, con control
estricto). En el defender nada escucha en 2379; en 8200 solo el Vault dev en 127.0.0.1 (decisión 1). Siguiente: paso 7
(reinicio en la VM, bronce anterior verificable) y paso 8 (EMECAS+++ production).

### DEBT-PIPELINE-STATUS-LIVENESS-001 — AVANZADA DAY317
`pipeline-status` enseña el estado real de la VM etcd: el etcd-server (systemd y `/health`), cada miembro etcd (sano,
líder, term, retraso respecto al líder) y cada nodo del Vault de las claves HMAC. Los componentes del defender siguen
mirándose solo por proceso.

### Hallazgo DAY317 — corregido en 6d
Las unidades systemd de sniffer, ml-detector y firewall en el defender llevaban
`Requires=ml-defender-etcd-server.service` (contra G2). Fuera.

## DAY317 — diseño del paso 7 de DEBT-ETCD-HA-TLS-RAFT-001

Documento: `docs/ml-heads/day312_diseno.md`, «Diseño del paso 7». Instrumento nuevo
`scripts/etcd_ha/d317_reinicio_vm.sh` (+ ayudante del defender) que sustituye al de DAY311 (se borra): reinicia el
etcd-server de la VM con el pipeline vivo y tráfico benigno, y da un veredicto PASA/FALLA (misma huella de bronce y CSV,
ningún registro nuevo, latidos 200, todo el bronce del intervalo verificable con la clave de antes y la de después).
Decisión de Alonso: primero se mide a mano; luego se decide si entra en `lab-e2e`.

## DAY317 — paso 7 de DEBT-ETCD-HA-TLS-RAFT-001 hecho

Documento: `docs/ml-heads/day312_diseno.md`, «Resultados DAY317 — paso 7». `reinicio_vm_2`: VEREDICTO PASA (misma huella
de bronce y CSV tras reiniciar el etcd-server de la VM con el pipeline vivo, ningún registro nuevo, latidos 200, los 16
segmentos del intervalo verificables con la clave de antes y la de después). `reinicio_vm_1` paró por un fallo del
instrumento (valor de `vagrant ssh` sin sanear), arreglado. DEBT-ETCD-HA-TLS-RAFT-001: pasos 0-7 hechos; queda el 8
(EMECAS+++ production).

---

## DAY317 — Resultado del EMECAS+++ y DEBT-FW-MANIFIESTO-PROTEGIDOS-001 [MANIFIESTO-PROTEGIDOS-D317]

### Resultado del EMECAS+++ (paso 8), miércoles 2026-11-04
`make emecas+++ PROFILE=production`: 2 h 20 min, **FALLA** en `lab-e2e-protegidos`, criterio P2. Todo lo anterior
pasó: test-all, firewall e2e/perf, test-e2e-synthetic, los tres reinicios (R1-R3 PASA en antes, ordenada y kill9),
P1, P3, P4 y P5. El Acto IV no llegó a correr (`err_to_row` del adapter de Suricata sigue sin medir desde cero).

```
[VEREDICTO] FALLA P2 episodio: FIN=1 (esperado 1), origenes=192.168.100.50:10780,192.168.100.20:3
```

Medido: 192.168.100.20 es la VM etcd; el episodio es UDP (`proto=17`); la VM etcd sincroniza con chrony contra el
defender (`server 192.168.100.1`, poll 64 s); 207 s de episodio / 64 s = 3 peticiones NTP de cliente que `ddos_v2`
marcó junto con la reflexión NTP. El HTTPS del etcd-server (TCP) es normal. Con la mitigación real (hoy en sombra) la
VM etcd quedaría una hora en el blacklist: **DoS autoinfligido del plano de control**. P2 hizo bien su trabajo y no se
relaja. Diseño y decisiones: `docs/adr/ADR-060-manifiesto-firmado-rangos-protegidos.md`.

### DEBT-FW-MANIFIESTO-PROTEGIDOS-001 — ABIERTA, BLOQUEANTE para el merge de PR1 (decisión de Alonso DAY317)
Entra en esta PR: EMECAS no deja pasar sin ella y no se debilita EMECAS por haber hecho su trabajo.
Un manifiesto firmado (Ed25519, clave privada en Vault transit por hospital, pública compilada en el firewall) por
despliegue, con categorías `infraestructura`, `intranet`, `dmz`, `externos_criticos`; sustituye a `ddos_protegidos` de
cada `firewall.json`. Entradas estrechas `{cidr, interfaz, mac?, motivo}`, límites de prefijo por categoría desde la
plantilla de despliegue (`infraestructura` solo /32 y /128). Versión monótona, deshacer firmado, candado (la mitigación
real exige manifiesto verificado), último verificado en memoria y aviso periódico, comprobación continua kernel ↔
manifiesto, alertas de spoofing por interfaz y MAC, Falco, Wazuh y audit de Vault. `argus-infra` solo en la máquina
del admin.
Pasos: 8e.1 firewall · 8e.2 Vault transit · 8e.3 `argus-infra` y rutas del etcd-server · 8e.4 vigilancia ·
8e.5 bootstrap del lab, veredicto P1-P6 y EMECAS+++.
**Test de cierre:** EMECAS+++ PROFILE=production rc 0 con `lab-e2e-protegidos` P1-P6 PASA, .20 aprovisionado en
`infraestructura` por `argus-infra` en el bootstrap, y los tests de 8e.1 (firma, versión, despliegue, límites,
caché, candado) en verde.

### Limitación del laboratorio (decisión de Alonso DAY317)
`argus-infra` vive en la VM etcd: no hay RAM para una VM admin y Vault solo escucha en 127.0.0.1. En producción la
máquina admin la fija la plantilla de despliegue de Jenkins. Escrito también en el `_doc` correspondiente.

### Medido DAY317: la whitelist exime de TODO bloqueo de aRGus
`iptables_wrapper.cpp`: `--match-set <whitelist> src ... RETURN` antes del blacklist. Un origen protegido no queda
exento solo de la cabeza DDoS, sino de todo bloqueo. Razón de más para que la lista sea un manifiesto firmado.

### DEBT-DDOS-V2-NTP-CLIENTE-001 — ABIERTA (nueva DAY317)
`ddos_v2_fact_rf@day293-f3d6b261` marca con p1 >= 0,96 una petición NTP de cliente legítima (48 bytes,
`.20:<p> -> .1:123`) que cae dentro de un episodio de reflexión NTP contra la misma víctima. Defecto del modelo; el
manifiesto evita el daño, no lo corrige. Destino: `diag/ml-heads`.
**Test de cierre:** con el modelo corregido, una corrida de `lab-e2e-protegidos` SIN .20 en el manifiesto da `origenes=` solo .50.

### DEBT-FW-DOS-PERSONAS-001 — ABIERTA, no bloqueante (nueva DAY317)
Regla de dos personas para firmar el manifiesto (Vault control groups). No ahora: muchos hospitales no tendrán dos
administradores. Campo futuro en la plantilla, desactivado por defecto.

### Hipótesis sin medir (Alonso DAY317): el DDoS autoinfligido, primo malvado del DoS autoinfligido
En un despliegue distribuido real, el tráfico legítimo del propio aRGus (N componentes reconectando a la vez al
etcd-server tras una caída, latidos alineados, muchos clientes NTP contra el mismo servidor de hora) podría parecer un
DDoS contra un nodo del plano de control. Se mide en PR2 (3 nodos). Sin predicción todavía: no adelantarse.

### Pendiente de decidir: eve.json de Suricata (medido DAY317)
Los dos avisos `json ilegible` del adapter de Suricata (líneas 9393 y 20447 de `/var/log/suricata/eve.json`) son
huellas de apagados bruscos de la VM (arranques del 1, 2 y 3 de noviembre sin `shutdown` en `last -x`): un registro
cortado con otro pegado, y 3024 bytes `\0` de asignación diferida de ext4. El adapter hizo lo correcto (Error, no
Skip; `err_to_row=2`; 0 descartadas en la conversión). Opciones propuestas, a decidir por Alonso: (c) `mitre_start` y
`ctu_start` dan al adapter solo lo escrito desde T0 (tamaño en bytes en T0 y `tail -c +N`; si el fichero encoge, se
lee entero y se avisa) y (b) `err_to_row=0` obligatorio; opcional, las dos líneas reales (recortadas) como casos de
`test_to_row`.

### Lecciones DAY317
EMECAS debe levantar la topología de producción, no un subconjunto: con solo defender y client no existía .20 y P2
pasaba. El fallo no estaba en el código de ninguna pieza, sino en la topología. El DoS autoinfligido no solo viene de
que alguien escriba en la lista protegida: también de que falte algo en ella. Antes de afirmar una causa, mirar el
protocolo del episodio (la primera hipótesis, el HTTPS del etcd-server, cayó con `proto=17`).

---

## DAY318 — Diseño fino de 8e cerrado [MANIFIESTO-PROTEGIDOS-D318]

Documento: `docs/adr/ADR-060-manifiesto-firmado-rangos-protegidos.md`, sección 6 (cerrada) y precisiones en D1, D2,
D3, D5, D8, D10, consecuencias y plan. Decisiones de Alonso DAY318:
- **D-A** set nuevo `hash:net,iface` con `ipset swap` atómico; fuera `ipsets.whitelist` (medido en el defender: ipset
  v7.17, `eth2`, `src,src` y `swap` funcionan).
- **D-B** un manifiesto por hospital, con `comun` y `plantas`; solo `motivo` corto (ni ubicación ni función: sería un
  mapa del hospital); fuera el defecto RFC 1918.
- **D-C** aviso `[PROTEGIDOS-INFRA-INCOMPLETA]` si un host de `etcd.endpoints` falta en `infraestructura`; no cierra el
  candado (el hospital siempre protegido). Se compara al aplicar cada manifiesto, no por paquete.
- **D-D** 8e.2 (Vault transit) se commitea antes que 8e.1; EMECAS, al final de la rama.
- **D-E** clave pública con el patrón de ADR-025 (`-D` o fichero traído de Vault; sin ella, `FATAL_ERROR`); el
  firewall enlaza libsodium.
- **D-F** fuera `ranura_clave`: se prueban las dos ranuras.
- **D-G** la barrera de usuario protege por IP siempre; la interfaz y la MAC atan la exención del kernel y el
  antispoofing en `raw PREROUTING` generado desde el manifiesto (8e.4), con todo registrado.
- **D-H** `protegidos.consulta_sec` pasa a 8e.3; 8e.1 trabaja con la caché.
- **D-I** IPv6 como hoy: protegido en la barrera, omitido en el kernel con aviso hasta DEBT-FW-IPV6-SETS-001.

### DEBT-FW-SPOOFING-ORIGENES-AJENOS-001 — ABIERTA, permanente (nueva DAY318)
Falsificar orígenes ajenos (IPs de terceros) con herramientas de fabricación o manipulación de paquetes (Scapy,
hping3, o Polymorph de shramos, que además manipula el tráfico en tiempo de ejecución) no se resuelve desde el borde
del hospital: depende de que los operadores apliquen BCP 38. Lo falsificado con el origen de un protegido sí se cubre
(antispoofing por interfaz y MAC desde el manifiesto, 8e.4). Ideas sin medir: en TCP, que la cabeza DDoS pese solo los
orígenes con el saludo completo (`diag/ml-heads`); en la reflexión UDP el origen que se ve es el reflector real.
Postura de partida (Alonso DAY318): mejor pasarse de duros mientras se diseña y registrarlo todo; si resulta demasiado
lesivo, se mide y se suaviza. Se revisa en cada rama que toque la cabeza DDoS o el firewall.

### Hallazgos DAY318
- El aprovisionamiento del Vagrantfile pone `rp_filter=0` en todas las interfaces del defender (modo gateway). El
  antispoofing de 8e.4 no depende de él; en 8e.4 se mide si el lab lo necesita.
- `firewall-acl-agent/src/rules/*.cpp` (`whitelist_manager`, `rate_limiter`, `temporal_acl`) no se compila: código
  muerto. Sin decidir (DEBT-REPO-RESIDUOS-001).
- La barrera de usuario recorre la lista entera por cada DROP de la cabeza DDoS (no por paquete). Con miles de
  entradas, medir y cambiar a un árbol de prefijos.
- `make up` no arranca el pipeline, ni lo ha hecho nunca (git): solo `make pipeline-start`, `make bootstrap` y EMECAS.
  Un primer `pipeline-status` con la VM etcd apagada tras un `make up` no se reprodujo (la VM arrancó con un
  `vagrant up` posterior); si vuelve a pasar: `make halt`, `make up` mirando la VM `etcd`, `vagrant status`.

---

## DAY318 — paso 8e.2 hecho [PROTEGIDOS-PUBKEY-D318]

Commit de código: «DAY318 paso 8e.2: Vault transit para el manifiesto de protegidos ...». Decisiones de Alonso DAY318:
E1 certificado nuevo `argus-infra` separado de `admin` (ADR-060, D9 bis); E2 dos audit devices (fichero + syslog) con
rotación; E3 `argus_hospital_id` en `group_vars` (lab: `hospital-lab`); E4 Vault en Ansible va con PR2; E5
DEBT-VAULT-GESTION-TRAS-INIT-001.

### Medido en el banco (Debian 12, Vault 2.2.1 real, dos pasadas idénticas)
- Desde cero y segunda pasada: rc 0; sonda: clave ed25519, `exportable=False`, `deletion_allowed=False`, los dos audit
  escriben.
- La firma de Vault transit se verifica con `crypto_sign_verify_detached` de libsodium 1.0.19; con un byte de la carga o
  un bit de la firma cambiados, no verifica (confirma D-E para 8e.1).
- Permisos: 7 de 7 con 403 (ver ADR-060, D9 bis).
- Mutaciones: Vault de DAY317 sin transit, otro hospital y syslog caído dan rc 1 con su mensaje. Con syslog caído Vault
  sigue respondiendo: el audit de fichero basta para no bloquearlo, y la sonda lo canta.
- Fallo del instrumento corregido antes de entregar: la primera sonda de syslog buscaba en los últimos 5 minutos y dio
  OK con líneas de una pasada anterior (en la VM habría pasado igual al reaprovisionar). Ahora cuenta antes y después.

### Medido en el lab
`vagrant destroy -f etcd && vagrant up etcd`: inicializado con audit de fichero + syslog, `protegidos-hospital-lab`
ed25519 no exportable versión 1, los dos audit escriben, ningún `❌`. `etcd-vm-deploy`: PASA, SANO.
`make protegidos-pubkey`: clave versión 1, huella 52ba6180cf5e8e9a, en el defender. `pipeline-start`: 8/8, los tres
componentes RUNNING. Se perdieron las claves HMAC de prueba del lab (previsto: DEBT-LAB-VAULT-CLAVES-PRUEBA-001).

### DEBT-VAULT-GESTION-TRAS-INIT-001 — ABIERTA (nueva DAY318, decisión E5 de Alonso)
El root de Vault se revoca tras el `init`: nadie puede rotar la clave transit del manifiesto (las dos ranuras de D3) ni
cambiar políticas o el CIDR autorizado sin rehacer Vault. Lo mismo para `argus-hmac/`. Hace falta una identidad de
gestión de Vault propia, con su certificado y su auditoría. Va con PR2 (Vault HA). Sin la regla de dos personas: en los
hospitales no suele haber tanta gente y uno puede no estar disponible (Alonso DAY318; DEBT-FW-DOS-PERSONAS-001 sigue
sin decidir).

### Para 8e.4 (Alonso DAY318)
Falco y Wazuh avisan cuando la partición del audit de Vault pasa de un umbral (p. ej. 75 %) y cuando falla uno de los
dos audit devices, con prioridad en el log. Retención del audit en el lab: 30 días (`logrotate`); en producción la fija
la ley de cada hospital.

---

## DAY318 — pasos 8e.1a y 8e.1b hechos [PROTEGIDOS-MANIFIESTO-D318]

Commits: 3af32373c (8e.1a, el verificador, sin cambiar el comportamiento del agente) y f9076a97c (8e.1b, el
cableado). Diseño: ADR-060, secciones 5 y 6.

### Medido en el banco (Debian 12, GCC 12.2.0, opciones de production, dos pasadas)
- 8e.1a y 8e.1b: 117/117 tests en cada pasada, los mismos que el control.
- Mutaciones del verificador (8e.1a): todas detectadas, después de exigir `!ok` en cada rechazo (`rech()`) y de
  añadir la caché con la misma versión y otro contenido.
- Mutaciones del cableado (8e.1b), las 8 detectadas: candado siempre abierto, candado que ignora el nulo, rangos que
  no se renuevan, sin `swap`, entradas malas aceptadas, temporal sin borrar, regla `src` en vez de `src,src`, tipo
  del set mal leído. `test_argus_cadena_root` corre contra el kernel de verdad.

### Medido en el lab (PROFILE=production)
- `pipeline-build` rc 0. `test-firewall`: 94/94 (2 de rendimiento saltados, como antes). `test-firewall-e2e`: 23/23,
  0 saltados en el gate; `test_argus_cadena_root` 58/58.
- La huella compilada (52ba6180cf5e8e9a) es la del sha256 de `protegidos_pubkey_actual.hex`: la misma clave que
  trajo `make protegidos-pubkey` de `protegidos-hospital-lab`.
- Arranque: cinco `[CONFIG] protegidos.*` del JSON y ningún `ddos_protegidos`; `[PROTEGIDOS-SIN-MANIFIESTO]` (no hay
  caché hasta 8e.3); regla `ml_defender_protegidos src,src RETURN`; rangos `NINGUNO`; resumen con
  `infraestructura=0 manifiesto=ninguno`.

### Hallazgos DAY318 (8e.1)
- En `dry_run` el agente no crea ningún set: la whitelist vieja no ha existido nunca en el kernel del defender del
  lab (medido: ningún set ni regla de aRGus). Los sets solo los crean los E2E que ponen `dry_run=false`.
- La llamada al candado dentro de `zmq_subscriber` no tiene test unitario (el suscriptor no tiene ninguno); la
  función `candado_cerrado` sí. La cubre el E2E de 8e.5.
- libsodium del lab: ver DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001 (medido DAY318).
- `firewall-acl-agent/config/rules/` (`blacklist.json` y `whitelist.json`, vacíos) tampoco se usa; va con
  `src/rules` en DEBT-REPO-RESIDUOS-001.

### Pendiente
- `lab-e2e-mitigacion` y `lab-e2e-protegidos` fallan hasta 8e.5: sin manifiesto el candado para la mitigación, y
  `d303_veredicto_protegidos.sh` busca líneas de log que ya no existen (se reescribe en 8e.5 con P1–P6).
- 8e.3: anti-rollback entre reinicios (ADR-060, sección 6), `[INFRA-CAMBIO]`, `consulta_sec`.

---

## DAY318 — diseño de 8e.3 cerrado [PROTEGIDOS-MANIFIESTO-D318]

Decisiones de Alonso F-A..F-I: ADR-060, sección 5 (8e.3). La más discutida, F-A: la clave pública va compilada
también en el etcd-server, no se lee de Vault. Aclarado en la discusión (DAY318):
- La **privada del manifiesto** no está en ningún disco: vive solo dentro de Vault transit (ed25519, no exportable,
  sin borrado, 8e.2). Vault firma por dentro y devuelve la firma: hace de HSM.
- La **pública** no es secreta (que REA la vea no da nada, D9). El riesgo es sustituirla, y eso exige cambiar el
  binario (firma ADR-025, Falco y Wazuh).
- El par **no se regenera** con cada build ni con cada EMECAS: es por hospital y de larga vida; solo cambia en una
  rotación deliberada (dos ranuras, D3). Jenkins recibe la pública con `-D`. En el lab cambia cada vez que se
  destruye la VM etcd (Vault nace de cero) y el bootstrap la vuelve a traer ([4b/8]).
- Lo que sí está en disco es la **privada TLS de `argus-infra`** (`/etc/argus-pki/argus-infra.key`, VM etcd): da
  derecho a pedir firmas (desde 127.0.0.1, token de 300 s). Es la que hay que proteger: DEBT-FW-ARGUS-INFRA-LLAVE-HW-001.
- Vault puede caerse y hoy no está en HA (Alonso DAY318; DEBT-VAULT-HA-001, PR2). Con F-A, Vault caído solo impide
  firmar versiones nuevas: el etcd-server y los firewalls verifican y protegen sin Vault.

### DEBT-FW-ARGUS-INFRA-LLAVE-HW-001 — ABIERTA (nueva DAY318, Alonso)
En producción la privada del certificado de `argus-infra` no puede estar en el disco de una máquina: va en una
llave hardware (USB tipo YubiKey o smartcard PIV) de la que no se puede extraer, y firmar exige tenerla enchufada;
Vault registra en su audit quién firmó, cuándo y desde dónde. En el lab queda en el disco de la VM etcd porque no hay
VM admin (RAM) ni hardware. Va con DEBT-VAULT-GESTION-TRAS-INIT-001 y con la máquina del admin (ADR-060, D8).
**Test de cierre:** sin la llave enchufada `argus-infra` no consigue token de Vault; con ella, firma y queda en el
audit.

---

## DAY318 — pasos 8e.3a, 8e.3b y 8e.3c hechos [PROTEGIDOS-MANIFIESTO-D318]

Commits: a5a41ba4 (8e.3a `libs/protegidos`), 465e6aa4 (8e.3b etcd-server), 91981329 (8e.3c consulta del firewall).
Diseño: ADR-060, sección 5 (F-A..F-I).

### Medido en el banco
- 8e.3a: 117/117 con `native` y con `skylake`; una mutación en la librería la caza el ctest del firewall.
- 8e.3b: firewall 117/117 y etcd-server 8/8 (antes 7) con `skylake` y `native`. Prueba de punta a punta con el
  etcd-server real (mTLS), firma real de Vault 2.2.1 transit y `curl` por rol, 12/12 dos veces (404 sin manifiesto;
  PUT con firewall-acl-agent o admin 403; PUT con argus-infra 201; GET devuelve los bytes exactos; sniffer 403;
  repetida y rollback 409; alterada tras firmar 403). 6 mutaciones detectadas.
- 8e.3c: 117/117 con `skylake` y `native`; `test_protegidos_manifiesto` 125 comprobaciones; 3 mutaciones (sin suelo,
  sin bajas, fichero de versión ausente como error) detectadas. La consulta y el arranque de `main.cpp` no tienen test
  unitario: la primera prueba real es 8e.3d (publicar la versión 1 y verla aplicada sin reiniciar).

### Medido en el lab (PROFILE=production)
- El etcd-server de la VM y el firewall tienen la misma huella de clave (`52ba6180cf5e8e9a`); reglas 14/15 y 15/15;
  `[ETCD-PROTEGIDOS] protegidos.hospital_id=hospital-lab (JSON)`; `--check-config` sin defectos; `GET` con argus-infra
  404 (aún no hay manifiesto).
- El firewall: `consulta_sec=30`, `suelo=0` y `[PROTEGIDOS-CONSULTA] ... 404`: llega al etcd-server con su certificado y
  authz le deja pasar.

### Hallazgos DAY318 (8e.3)
- **`-march=native` engaña al banco:** el defender es `skylake` y el banco otra CPU. Con LTO, GCC 12.2 dio en el lab un
  falso `-Werror=stringop-overflow` (37 bytes en el búfer corto de 16 de `std::string`) en
  `test_ipset_injection_integration` que en el banco no salía. Reproducido con `-march=skylake`; arreglado sin
  desactivar el aviso (cadenas con `ostringstream`). Desde entonces el banco compila también con `-march=skylake`.
- El despliegue del etcd-server a la VM copia `libsodium.so.23` como librería propia: es el enlace del FIX DAY107 a la
  `.so.26` (1.0.19) copiado con `cp -L` (ver DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001).
- La escritura del manifiesto en etcd no es una transacción (primero `protegidos/v/<N>`, después `protegidos/vigente`)
  y un `PUT` a la vez lo asegura un mutex: con varios etcd-server (PR2) hace falta una transacción de etcd.

### DEBT-FW-TEST-IPSET-INJECTION-DEBIL-001 — ABIERTA (nueva DAY318, Alonso)
`test_ipset_injection_integration` pasa aunque el validador de CIDR lo acepte todo (medido DAY318 en el banco, también
en el árbol de 8e.1b): lo más probable es que la línea inyectada (`add argus_h2_evil ...`) falle por sí sola porque ese
set no existe. Arreglo: que el test cree antes el set víctima.
**Test de cierre:** con el validador mutado (acepta todo), el test falla; con el bueno, pasa.


---

## DAY319 — pasos 8e.3d-0 y 8e.3d hechos [PROTEGIDOS-MANIFIESTO-D319]

Commits: a831c44b0 (8e.3d-0, `GET /v1/protegidos/v/{n}` en el etcd-server) y 6b88a0c84 (8e.3d, `tools/argus-infra/`).
Diseño fino G-A..G-G (decisiones de Alonso DAY319):
- G-A configuración `/etc/argus-infra/argus-infra.json` (lab: `tools/argus-infra/argus-infra.lab.json`): hospital,
  plantas, límites, Vault, etcd-server y TLS sin defecto sano (no firma); `timeout_s` [1, 120], 10, con aviso.
- G-B plantilla sin firmar separada (`tools/argus-infra/plantillas/hospital-lab.json`); los límites salen siempre de la
  configuración, nunca de la plantilla ni de la versión anterior.
- G-C el historial se lee del etcd-server (ruta nueva, solo `ou:argus-infra`), no de un archivo local.
- G-D firmante desde la identidad de Vault. Cambiado tras medir: `<cn> entidad=<entity_id>` (<= 64 caracteres), porque el
  etcd-server y el firewall registran el firmante con `saneado()`, que corta a 64, y el entity_id salía cortado.
- G-E cada cambio: login, vigente validado (reglas portadas de libs/protegidos + transit verify), N+1, diff, confirmación
  tecleando el número de versión (`--si` para el bootstrap), sign, verify, PUT, GET byte a byte, revoke-self.
- G-F órdenes init, list, add, del, diff, verificar (con la cadena `hash_anterior`), deshacer N. Salidas 0/1/2/3.
- G-G `tools/argus-infra/`, instalado por el aprovisionador `argus-infra` de la VM etcd (run: always); `make test-argus-infra`.

### Medido en el banco (Debian 12, GCC 12.2, Python 3.11.2, Vault 2.2.1, etcd 3.6.16)
- etcd-server 8/8 con native y skylake; mutaciones (ceros a la izquierda, devolver la vigente, el firewall lee el
  histórico, tabla por defecto sin la regla): 4/4 detectadas.
- argus-infra: unittest 19/19; prueba diferencial C++ (libs/protegidos) contra el porte en Python con 8000 cargas al azar,
  0 discrepancias de motivo (con `repetidas` mutada, 94: el instrumento detecta); E2E contra el etcd-server real 43/43 en
  tres pasadas (native x2, skylake); 12/12 mutaciones detectadas (dos sobrevivían a los unitarios, base64 sucio y clave
  duplicada con el mismo valor: casos añadidos tras medir que libs/protegidos los rechaza).
- Fallos de predicción (no del código): un segundo `15u` en test_etcd_server_authz; en el chroot faltaba el plugin LTO de
  `ar` (`/usr/lib/bfd-plugins`).

### Medido en el lab (PROFILE=production)
`pipeline-build` rc 0; ctest del etcd-server 8/8; `etcd-vm-deploy` SANO; `regla 16/16`; aprovisionador `argus-infra` OK
(Python 3.11.2); `make test-argus-infra` 19 OK; huella 52ba6180cf5e8e9a en argus-infra, etcd-server y firewall.
Publicadas v1..v5. El firewall, al arrancar, aplica la vigente desde el etcd-server (`[PROTEGIDOS-MANIFIESTO] verificado
version=3 ... entradas=2 (infraestructura=1 intranet=1 dmz=0 externos_criticos=0) (etcd-server)`, caché y `.version`=3) y,
sin reiniciar, `[INFRA-CAMBIO] version 3 -> 4 ... altas=[intranet 192.168.100.62/32 eth2]` y `4 -> 5 ... bajas=[...]`.
Primera prueba real de 8e.3c: PASA. Lab vigente al cierre: v5 (contenido de la plantilla).

### Hallazgos DAY319
- `[INFRA-CAMBIO]` solo se escribe si ya había vigente (con la primera versión, solo `[PROTEGIDOS-MANIFIESTO]`).
- La VM etcd es `autostart: false`: `vagrant up` a secas no la levanta y `etcd-vm-deploy` falla con "vagrant ssh-config".
  Para el cierre del PR1 hay que comprobar el arranque del lab con la VM etcd (plan de DAY316).
- Los ficheros nuevos de `tools/argus-infra` quedaron 100644 en git (el parcheador aplica el modo, pero git en el Mac no lo
  registró): no afecta (el Vagrantfile instala con `install -m 0750` y los tests se lanzan con `python3 -I`).

### Pendiente (por orden)
8e.3e (borrar `set/get/del/list_keys` del etcd-client), docs de 8e.3 en ADR-060 (F-C con la ruta del historial, G-A..G-G,
firmante corto), 8e.4, 8e.5 (bootstrap con `argus-infra init --si`, P1-P6, `test-argus-infra` en EMECAS), EMECAS+++ y
cierre del PR1.


---

## DAY320 — paso 8e.3e hecho y docs de 8e.3 [PROTEGIDOS-MANIFIESTO-D320]

Commit e2f4bb79 (8e.3e). Fuera del etcd-client todo lo que pide `/kv/...` (rutas que el etcd-server no tiene): `set`,
`get`, `del`, `list_keys` y los 6 que se apoyan en ellos, `save_config_master`, `save_config_active`, `get_config_master`,
`get_config_active`, `get_component_config` y `rollback_config` (decisión de Alonso DAY320, tras medir que borrar solo los
4 rompía la librería). Se quedan `put_config` (va por `put_config_impl`) y el `mutex_`. ADR-060 al día: 8e.3 hecho, F-C con
`GET /v1/protegidos/v/{n}`, G-A..G-G y firmante corto, F-I con el alcance real.

### Medido en el banco (Debian 12, GCC 12.2.0, CMake 3.25.1, libsodium 1.0.19, httplib v0.63.0; banco rehecho)
- Base (2cc8c344) y parcheado, con Release (como `etcd-client-build`), native y skylake (opciones de production), dos
  pasadas: 12/12 compilan sin avisos del código y ctest de etcd-client 5/5.
- `nm -DC`: `EtcdClient` exporta 26 símbolos (antes 36); el diff son exactamente los 10, ninguno nuevo.
- Mutación: una sonda que llama a los 10 métodos compila contra la base; contra el parcheado, 10 "has no member named".
- Parcheador `d320_8e3e.py`: `--check`, `--apply`, idempotente; con un fichero alterado o en estado mezclado no escribe.

### Medido en el lab (PROFILE=production)
`pipeline-build` rc 0 (etcd-server, ml-detector, sniffer, firewall y tools recompilados contra la cabecera nueva);
`make etcd-client-test` 5/5; en el defender, 0 símbolos de la familia en `/usr/local/lib/libetcd_client.so`.

### Hallazgos DAY320
- **Buscar usos por palabra, no por `objeto.metodo(`.** El primer `git grep` (`.set(`, `->set(`) daba 0 usos y se le
  escaparon las llamadas sin calificar dentro de la propia clase; la compilación del banco lo cazó. Para borrar un
  método: `git grep -w`.
- `etcd-client-build` (y crypto-transport, seed-client, plugin-loader, vault-client) compila con
  `-DCMAKE_BUILD_TYPE=Release` y sin los flags de `PROFILE` (`CXX Flags (from Makefile):` vacío); los consumidores sí van
  con production. Anotado, sin decidir.
- `common/EtcdServiceRegistry.{h,cpp}` (habla con la API v3 de etcd directamente) solo lo cita
  `scripts/build_and_run.sh`, que exige `service1/`, `service2/` y `docker-compose.yaml`, que no existen en el repo: el
  script siempre aborta. Es de la época de Docker. Candidato a borrar, sin decidir.
- `EtcdClient::set_encryption_key` (no-op desde DAY98) y `has_encryption_key`: nadie los llama. Candidatos a borrar, sin
  decidir.

### DEBT-ETCD-CLIENT-TEST-R2-CARRERA-001 — ABIERTA (nueva DAY320, Alonso)
`test_etcd_cliente_tls` (DAY316, mantenedor G1-G3) falla de vez en cuando en R2 ("el etcd-server aparece: se registra
en <= 1 latido y sube la config del JSON de arranque"). Medido DAY320 en el banco, en el árbol base 2cc8c344 sin ningún
cambio: 1 de 30 y 1 de 60 ejecuciones, más 1 en la matriz. Con R2 instrumentado en una copia aparte: en los 60 casos el
servidor falso cuenta `register=1 config=1` y `reg=1`; en el que falla, las líneas `[ETCD-CLIENTE-REGISTRADO] sniffer` y
`config subida: ...` aún no están en la salida capturada. Es una carrera del test (comprueba el log en cuanto el
servidor cuenta la petición, antes de que el hilo mantenedor escriba su línea), no del cliente.
Arreglo: que R2 espere (`espera(...)`) también a las dos líneas del log antes de comprobar.
**Test de cierre:** 200 ejecuciones seguidas de `test_etcd_cliente_tls` sin un fallo de R2; y con la espera del log
quitada, vuelve a fallar alguna (el instrumento detecta).

### Pendiente (por orden)
8e.4 (vigilancia: kernel <-> manifiesto, antispoofing en raw PREROUTING, MAC, rp_filter, versión en latido y
pipeline-status, Falco/Wazuh, alarma de disco del audit de Vault al 75 %), 8e.5 (bootstrap con `argus-infra init --si`,
`d303_veredicto_protegidos.sh` P1-P6, `test-argus-infra` en EMECAS), EMECAS+++ PROFILE=production y cierre del PR1.

---

## DAY320 — paso 8e.4a hecho y diseño fino de 8e.4 [PROTEGIDOS-VIGIA-D320]

Commit fe4c94d3 (8e.4a). Diseño fino de 8e.4 (H-A..H-J, decisiones de Alonso DAY320) y precisión de `dry_run`:
ADR-060, sección 7. Cuatro commits: 8e.4a vigía (hecho), 8e.4b antispoofing, 8e.4c versión en el latido, 8e.4d
Wazuh/Falco (dentro del PR1).

### Medida previa de 8e.4b (H-B), en el defender
`scripts/etcd_ha/d320_medir_antispoof.sh` (solo mide, lo deja todo como estaba; entra en el commit de 8e.4b): v1 16/17,
v2 19/19. ipset 7.17 con `hash:ip,mac`; seis reglas fijas en raw PREROUTING clasifican no protegido / spoofing por
interfaz / por MAC / bueno con coste constante; DROP en raw efectivo; `iptables-restore --noflush` atómico; 2-3 ms por
lectura; `rp_filter` 0 en todas las interfaces. Fallo de la v1 = fallo de predicción: con `-j` en modo solo contar el
paquete seguía por la cadena (doble cuenta posible en sombra); la v2 usa `-g`.

### Medido en el banco (Debian 12, GCC 12.2, banco del firewall rehecho DAY320)
- Base 117/117. 8e.4a: native y skylake, dos pasadas, 119/119; 0 avisos del código (los 3 avisos de siempre son del
  enlazador por libsodium .so.23/.so.26).
- `test_protegidos_vigia` 42/42 (puro; wrappers falsos); `test_protegidos_vigia_root` 34/34 (kernel real, S1-S9).
- Mutaciones: m1 ignorar lo que sobra, m2 ignorar la interfaz, m3 ignorar las opciones, m4 no mirar el orden de la
  cadena, m5 no releer el set, m6 no releer las reglas, m7 no quitar el RETURN con un set ajeno: 7/7 cazadas.
- Fallos de predicción, parados y corregidos antes del lab: (1) con un set ajeno de tipo `hash:ip`, iptables acepta
  `--match-set ... src,src` y el RETURN seguía eximiendo su contenido: el vigía rehace la cadena sin RETURN; (2) m5
  sobrevivía (la sustitución real nunca "miente"): el paso pasó a plantilla para probarlo con wrappers falsos.

### Medido en el lab (PROFILE=production)
`pipeline-build` rc 0; `test-firewall` 95/95 (con `test_protegidos_vigia`); `test-firewall-e2e` PASA (24 tests, 0
saltados; `test_protegidos_vigia_root` 34/34). `lab-e2e-vigia` PASA: V0 sin divergencias; E1 (entrada de más) 6 s,
E2 (RETURN borrado) 26 s, E3 (`nomatch`) 25 s, E4 (regla ajena delante del salto) 25 s, límite 35; set y cadena iguales
que al empezar; 0 `[PROTEGIDOS-VIGIA] ERROR`; JSON restaurado (cmp 0). `lab-e2e-mitigacion` PASA con C7: .20 en 0 de
459 muestras del blacklist y su entrada del set de protegidos 223 -> 529 paquetes durante los ataques; en la misma
corrida `[SOMBRA-DDOS] protegidos: ... infraestructura=2`: `ddos_v2` volvió a marcar DROP a la VM etcd (el DoS
autoinfligido del DAY317) y la barrera lo paró con la mitigación real.

### Hallazgos DAY320 (8e.4a)
- Las guardas de `d302_mitigacion_e2e.sh` y `d320_vigia_e2e.sh` exigen `firewall.json` sin cambios pendientes (lo
  modifican durante la prueba y lo restauran con cmp): los E2E que tocan el JSON se lanzan después del commit.
- `LAB_E2E_DIA` vale `day303` por defecto: las corridas de hoy quedaron en `logs/lab/day303/`. Funciona, pero confunde;
  sin decidir.
- `make test-firewall-e2e` va por la etiqueta `e2e`: un test de root nuevo entra solo en el gate.

### Pendiente (por orden)
8e.4b (antispoofing; H-B a H-G, con `d320_medir_antispoof.sh`), 8e.4c (versión en el latido y `pipeline-status`),
8e.4d (Wazuh y Falco, con su configuración en ficheros propios), docs de cada uno, 8e.5 (bootstrap con
`argus-infra init --si`, `d303_veredicto_protegidos.sh` P1-P6, `test-argus-infra` en EMECAS), EMECAS+++
PROFILE=production y cierre del PR1.

---

## DAY320 — paso 8e.4b hecho: antispoofing en raw PREROUTING [PROTEGIDOS-ANTISPOOF-D320]

Commits 345f8607 (8e.4b), 6479804f (`vm()` del E2E) y 3c67ca40 (limpieza del kernel tras los E2E). Diseño y medidas:
ADR-060, sección 7 (8e.4b). Manifiesto del lab: la entrada de prueba .62 se firma y se quita en cada corrida de
`lab-e2e-antispoof` (dos versiones por corrida; v9 al acabar el DAY320).

### Medido en el banco (Debian 12, GCC 12.2)
- native y skylake, dos pasadas: 121/121, 0 avisos del código (los 3 del enlazador por libsodium, como siempre).
  `test_protegidos_antispoof_root` sale Skipped (77): el kernel del banco no tiene `hash:ip,mac`; con
  `ARGUS_TEST_SIN_IPMAC=1`, 15/15. `test_protegidos_antispoof` 41/41.
- Mutaciones, 8/8 cazadas: a1 `-j` en vez de `-g`; a2 sin la regla de `lo`; a3 `DROP` en modo cuenta; a4 una red sin
  ruta en `set_redes`; a5 el paso no vuelve a leer; a6 `set_cuadra` no normaliza; a7 `--limit-burst 5` siempre escrito;
  a8 MAC comparada distinguiendo mayúsculas. Las primeras versiones de a5 y a6 eran equivalentes al original (no
  cambiaban nada observable): se rehicieron, y se quitó una comprobación de opciones redundante. a2 hacía caer el test
  puro con un segfault: el test lleva ahora guardas y falla limpio.
- `d320_limpia_kernel.sh`: `test_d320_limpia_kernel.sh` 9/9 en el banco y 9/9 en el defender (con `hash:ip,mac`);
  T1 reproduce el defecto (con la limpieza antigua quedan 14 líneas raw y el set de protegidos); mutaciones k1-k7
  cazadas.

### Medido en el lab (PROFILE=production)
`pipeline-build` rc 0; `test-firewall` 96/96; `test-firewall-e2e` PASA (25 tests, 0 saltados;
`test_protegidos_antispoof_root` 16/16). `lab-e2e-antispoof` PASA:
- S1, spoofing por MAC: `SPOOF-MAC` +20 y 0 a mangle;
- S2, spoofing por interfaz: `SPOOF-IF` +20 y 0 a mangle;
- S3, el tráfico legítimo de .20 suma 0 al spoofing (su entrada del set de protegidos de 209 a 531 paquetes);
- S4, 5 `ARGUS-SPOOF-IF` y 5 `ARGUS-SPOOF-MAC` en el journal, 0 `[PROTEGIDOS-RUTA]` y 0 `ERROR`.

`lab-e2e-vigia` y `lab-e2e-mitigacion` siguen PASA con el antispoofing instalado. Tras el arreglo del kernel,
repetidos los tres: trap `quedan raw=0 filter=0 sets=0` y `lab-kernel-limpio` PASA en cada uno; C7 .20 en 0 muestras
del blacklist, su entrada del set de protegidos de 398 a 1026 paquetes.

### Hallazgos DAY320 (8e.4b)
- `iptables -S` no imprime `--limit-burst 5` (es el valor por defecto): las reglas esperadas lo omiten cuando
  `log_rafaga` vale 5, o el vigía vería una divergencia que no existe.
- El kernel imprime las MAC en mayúsculas: se comparan sin distinguir.
- El kernel del banco no tiene `hash:ip,mac`. El test de root sale con 77, o corre sin MAC con
  `ARGUS_TEST_SIN_IPMAC=1`; la prueba con MAC es la del defender.
- El banco, para `ip netns exec`, necesita `/run/argus/irp`, un `proc` montado de nuevo y la raíz del chroot montada
  sobre sí misma.
- `vm()` de `d320_antispoof_e2e.sh` devolvía el código del filtro, no el del comando remoto: un `grep -q` remoto que
  casaba daba 1. Arreglado en 6479804f.
- Con la mitigación real, el agente instala el antispoofing en todos los E2E que la usan, y los traps de vigía y
  mitigación no lo retiraban: quedaban en el defender las tres cadenas raw en modo descarta y cuatro sets. Arreglado en
  3c67ca40 (ayudante único, `make lab-test-limpia-kernel` y `make lab-kernel-limpio` en `lab-e2e`).
- `d302_mitigacion_e2e.sh` tenía `CHAIN=ML_DEFENDER_TEST` escrito en el script; ahora lo lee de `iptables.chain_name`
  (3c67ca40).
- `LAB_E2E_DIA` sigue valiendo `day303`: las corridas de hoy están en `logs/lab/day303/`. Sin decidir.
- Sin medir: si `vagrant reload etcd` aplica la MAC fija del Vagrantfile a una VM ya creada.

### DEBT-FW-ANTISPOOF-RP-FILTER-001 — CERRADA DAY321 (1818f4ec, 8e.4c)
Cerrada con el test de cierre: `test_protegidos_rp_filter` (33/33) lee un árbol `/proc` falso con 0, 1 y 2, valores
ilegibles y nombres que saldrían de la raíz, y en el defender sale `[PROTEGIDOS-RP-FILTER] eth2=0 (all=0 if=0, sin
filtro)`. Texto original:
H-F (ADR-060, sección 7) dice que el agente lee `rp_filter` y lo informa, sin cambiarlo. 8e.4b no lo hace: solo lo lee
el script de medida. Arreglo: al arrancar y cada `aviso_sec`, leer `/proc/sys/net/ipv4/conf/{all,<interfaz>}/rp_filter`
de las interfaces del manifiesto y escribir el valor efectivo (el máximo de `all` y el de la interfaz) en el log.
**Test de cierre:** un test que lee un árbol `/proc` falso con valores 0, 1 y 2 y comprueba el valor efectivo y la línea
del log; en el defender, la línea aparece con `rp_filter` 0 en todas.

### DEBT-ARGUS-INFRA-MOD-001 — ABIERTA (nueva DAY320)
`argus-infra` no tiene `mod`: cambiar la interfaz o la MAC de una entrada son dos versiones firmadas (`del` y luego
`add`), y entre una y otra la entrada no está en el manifiesto vigente. Sin medir cuánto dura esa ventana en el agente.
Arreglo: `mod`, que firma una sola versión con la baja y el alta, y `[INFRA-CAMBIO]` que lo muestra como un cambio.
**Test de cierre:** en `test_argus_infra.py`, `mod` deja una única versión nueva cuyo `diff` con la anterior es solo el
campo cambiado; en el lab, el agente pasa de la entrada vieja a la nueva sin ninguna vuelta del vigía en la que falte.

### Pendiente (por orden)
8e.4c (versión del manifiesto en el latido y en `pipeline-status`, H-H), 8e.4d (Wazuh y Falco, con su configuración en
ficheros propios), docs de cada uno, 8e.5 (bootstrap con `argus-infra init --si`, `d303_veredicto_protegidos.sh`
P1-P6, `test-argus-infra` en EMECAS), EMECAS+++ PROFILE=production y cierre del PR1. Sin orden decidido:
DEBT-FW-ANTISPOOF-RP-FILTER-001 y DEBT-ARGUS-INFRA-MOD-001.

## DAY321 — paso 8e.4c hecho: versión del manifiesto en el latido y en pipeline-status [LATIDO-DATOS-D321]

Commits: `1818f4ec` (8e.4c), el arreglo de `test-firewall` (`[ARGUS-GATE-PERF-D321]`) y este de documentación.
Diseño y decisiones en ADR-060, sección 7 («8e.4c»). Cierra DEBT-FW-ANTISPOOF-RP-FILTER-001.

### Decisiones de Alonso (DAY321)
- Datos del latido: solo enteros. Regla única en `libs/latido/datos_latido.hpp` para el etcd-client y el etcd-server.
- Datos mal formados: el etcd-server guarda el latido sin ellos, responde 200 y lo dice en `datos_rechazados`.
- `pipeline-status` lee de etcd con `etcdctl`, sin ruta nueva.
- E2E del desfase con `protegidos.consulta_sec=3600` solo durante la prueba (`lab-e2e-latido`, dentro de `lab-e2e`).
- `rp_filter` (H-F) dentro de 8e.4c.
- `test-firewall` excluye también `perf` (los dos `IPSetWrapperPerfTest` corren en `test-firewall-perf`).

### Medido en el banco (Debian 12, GCC 12.2, banco rehecho DAY321)
- native y skylake, dos pasadas cada uno: etcd-client 5/5, etcd-server 9/9, firewall 122/122, 0 avisos del código.
- `test_latido_datos` 8 tests; L1-L7 en `test_etcd_cliente_tls` (35/35); `test_protegidos_rp_filter` 33/33.
- etcd 3.6.16 real (TLS y RBAC como el Vagrantfile) con el etcd-server compilado y latidos por curl con el certificado
  de cada componente: 16/16 en las cuatro compilaciones (datos en `latido/<CN>`, desfase, por delante, ilegible,
  rechazo sin perder el latido, todo o nada, muerto con su versión, revivido, regla `propio` con 403, filtro de
  `pipeline-status`).
- 16 mutaciones cazadas, todas compilando (la primera pasada contaba un fallo de compilación como cazada: corregido el
  script y repetidas las 16).
- `ctest -N`: con `-LE "e2e"` entraban 97 tests en `test-firewall`; con `-LE "e2e|root|perf"`, 95, y salen exactamente
  los dos `IPSetWrapperPerfTest`.

### Medido en el lab (PROFILE=production)
- `pipeline-build` rc 0; `test-firewall` 97/97 (los dos perf salían Skipped, sin root); etcd-server 9/9; etcd-client
  5/5 (R2 no saltó); `test-firewall-e2e` PASA (25, 0 saltados).
- `etcd-vm-deploy` SANO, con `⚠️ protegidos: v9 publicada; ningún componente informa protegidos_version` (el firewall
  aún con el binario viejo). Tras `pipeline-start`: `✅ protegidos: v9 publicada; 1 componente al día` y
  `- firewall-acl-agent v9 al día (activo, latido hace 7 s)`; en el log `protegidos_version=9 (nuevo)` y
  `[PROTEGIDOS-RP-FILTER] eth2=0 (all=0 if=0, sin filtro)`.
- `lab-e2e-latido` PASA (7 min 49 s): L0 al día con v9 en 5 s; L1 v10 publicada, firewall en v9 DESFASADO a los 4 s y
  veredicto SANO; L2 al día con v10 a los 4 s del rearranque; L3 v11 por la consulta periódica en 37 s (límite 75);
  L4 0 rechazos en el firewall y en el journal del etcd-server. Lab vigente: v11.

### Hallazgos DAY321
- Un 4xx al latido deja al etcd-client desregistrado y «sin servicio»: por eso los datos malos no pueden rechazar el
  latido entero.
- `--estricto` de `etcd_vm_estado.sh` lo usan también `etcd-vm-deploy`, `etcd-server-start` y `etcd-vm-aviso`, con el
  firewall parado: la línea de protegidos solo informa.
- La baja ordenada (`/unregister`) borra `latido/<CN>`: un firewall parado deja de salir en `pipeline-status`; solo
  sale como muerto si cae sin darse de baja.
- `test-firewall` lanzaba sin root los tests `perf`, que salían Skipped desde DAY303.
- El banco necesita `/run/argus/irp` (lo crea `provision.sh`) para los tests de ipset del firewall.
- `LAB_E2E_DIA` sigue valiendo `day303`: la corrida de hoy está en `logs/lab/day303/`. Sin decidir.

### Pendiente (por orden)
8e.4d (Wazuh y Falco, con su configuración en ficheros propios, H-I y H-J), sus docs, 8e.5 (bootstrap con
`argus-infra init --si`, `d303_veredicto_protegidos.sh` P1-P6, `test-argus-infra` en EMECAS), EMECAS+++
PROFILE=production y cierre del PR1. Sin orden decidido: DEBT-ARGUS-INFRA-MOD-001.

## DAY321 — pasos 8e.4d-1 y 8e.4d-2 hechos: Wazuh y Falco vigilan a aRGus [VIGILANCIA-D321]

Commits: `464c733bc` (8e.4d-1, el manager), el de 8e.4d-2 (los sensores, `feat(vigilancia): 8e.4d-2 …`) y este de
documentación. Diseño y decisiones en ADR-060, sección 7 («8e.4d»). Queda 8e.4d-3 (el E2E).

### Decisiones de Alonso (DAY321)
- Los sensores van en la máquina que vigilan (Falco ve las syscalls del kernel donde corre; el FIM y el journal son
  locales); el manager de Wazuh queda en su VM. Falco en la VM etcd y en el defender; la VM etcd pasa a 1536 MB.
- Falco no habla con Wazuh: escribe JSON en un fichero y el agente de Wazuh lo lee.
- Configuración de los agentes centralizada en el manager, un grupo por máquina (`argus-etcd`, `argus-defender`).
- El E2E de la vigilancia, dentro de `lab-e2e`.
- Versión del manager fijada (`provisioning/wazuh/VERSION`), la misma para los agentes.
- **Todo el software de terceros sale de su mantenedor oficial, con su firma** («un admin de un hospital lo va a
  exigir sí o sí»): fuera el `.deb` del agente guardado en el repo; agente y Falco desde el apt firmado de cada uno,
  con la versión fija y la clave comprobada por huella. Claude no pasa binarios de terceros.
- `std::system` del sniffer: deuda aparte (DEBT-SNIFFER-SYSTEM-SYSCTL-001); mientras, la regla de Falco permite
  exactamente esas dos órdenes.
- Hora de las VMs: la zona del despliegue, como deuda en un commit aparte (DEBT-LAB-ZONA-HORARIA-001). Hasta entonces,
  los scripts dicen «UTC» cuando muestran horas de las VMs.

### Medido en el banco
- Manager 4.14.10 en un chroot: decoders y reglas con `wazuh-logtest`, 27/27 casos (`casos_reglas.tsv`);
  `verify-agent-conf` y `wazuh-analysisd -t` de los dos grupos; el despliegue restaura lo anterior si algo no valida.
- Falco 0.43.1 extraído del `.deb` oficial (sha256 `7b89e294…`, el que da el índice `Packages` del repositorio):
  `--dry-run` con las reglas de aRGus, 3 reglas activas que piden 5 syscalls (64 con las del motor de estado).
  `falco_instalar.sh` con stubs y el binario real: restaura lo anterior con la configuración que duplica la carga y con
  una regla rota.
- `lib_apt_oficial.sh` contra las claves reales: las dos buenas pasan; clave ajena, descarga que no es clave, otra
  lista al mismo repositorio y huellas vacías se rechazan sin tocar nada; idempotente.
- `test_argus_disco.py` 16/16; 9 mutaciones cazadas. `argus_disco_instalar.sh` con stubs: restaura con `umbral_pct=0`.

### Medido en el lab
- `vagrant reload etcd`: Falco 0.43.1, argus-disco (`uso=4 umbral=75 estado=OK`) y el agente 4.14.10-1 conectado.
  Defender: agente de 4.14.7-1 a 4.14.10-1 y Falco. client, suricata y zeek: agente de 4.14.7-1 a 4.14.10-1.
- `vigilancia-manager-deploy`: etcd (005) en `argus-etcd`, defender (002) en `argus-defender`; 27 PASA.
- `test-vigilancia-disco` 16/16. `d321_comprobar_sensores.sh` (v2): los cinco agentes 4.14.10-1 en hold y conectados,
  0 errores en el `ossec.log` de etcd y defender desde su arranque; RSS de Falco 101 MB (etcd) y 160 MB (defender);
  MemTotal de la VM etcd 1463 MB; vault en `/usr/bin/vault` en las dos VMs y etcd en `/usr/local/bin/etcd` (lo que
  suponen las reglas); pipeline-status en ✅.

### Hallazgos DAY321
- `agent_groups` devuelve rc 0 aunque falle (Error 1017): se comprueba por el resultado.
- `verify-agent-conf` no ve una opción desconocida dentro de `<syscheck>`; solo el agente al recibirla.
- El decoder de iptables de serie (regla 4100) se queda con las líneas del kernel: las de `ARGUS-SPOOF-*` cuelgan de
  4100 (`if_sid`) y el campo `action` es estático (se compara con `<action>`).
- Actualizar el manager dejó a los agentes ~80 s desconectados.
- Falco: `proc.name`/`proc.pname` son el `comm` del kernel, 15 caracteres; las reglas van por ruta del ejecutable
  (DEBT-HARDENED-FALCO-RUTAS-001 para las de la hardened). `config.d` se funde en modo `append`: un `rules_files` ahí se
  suma al del paquete (cargaba las reglas dos veces); se apagan todas y se encienden las `argus_*`. El postinst deja
  `config.d/engine-kind-falcoctl.yaml` (`engine.kind: modern_ebpf`, el mismo valor).
- Con dos grupos (`default` y el de aRGus) el agente recibe los dos fundidos: su `agent.conf` no tiene el sha256 del
  del grupo.
- El client no tiene salida a Internet después de `client-setup` (ruta por el defender, sin NAT): una subida de
  versión del agente se hace con `vagrant reload client` (al arrancar sale por la NAT de VirtualBox y el agente se
  aprovisiona antes de `client-setup`). Con la versión ya puesta, el script no usa la red.
- En la VM etcd, 17 eventos `argus_lab_clave_leida_admin` (NOTICE, nivel 4 en Wazuh) a las 12:03 UTC, la hora del
  primer `pipeline-status` (que lee `etcd-server.key` con sudo): es el rastro que la regla quiere dejar, pero 17 por
  cada `pipeline-status` es ruido. Por confirmar (DAY322) que salen de ahí y cuántos da cada `pipeline-status`.
- Falco publicado va por la 0.45.2; nos quedamos en la 0.43.1 (la medida en las VMs). La configuración de aRGus pasa
  `--dry-run` en 0.45.2.

### DEBT-SNIFFER-SYSTEM-SYSCTL-001 — ABIERTA (nueva DAY321)
El sniffer activa el reenvío con `std::system("sysctl -w net.ipv4.ip_forward=1 > /dev/null 2>&1")` (y lo mismo para
IPv6): un shell por arrancar, y la regla de Falco tiene que permitir a `dash` hijo del sniffer con esas dos órdenes
exactas. `autonomy_reactor` también usa `std::system`. Arreglo: escribir `1` en `/proc/sys/net/ipv4/ip_forward` y en
`/proc/sys/net/ipv6/conf/all/forwarding` sin shell, y quitar la excepción de `provisioning/falco/argus_lab.yaml`.
**Test de cierre:** test unitario de la escritura contra un `/proc` falso; en el lab, el sniffer arranca sin hijos y
`argus_lab_hijo_inesperado` no salta sin la excepción.

### DEBT-LAB-ZONA-HORARIA-001 — ABIERTA (nueva DAY321, Alonso)
Las VMs están en UTC y el reloj de Alonso en Europe/Madrid: las horas de los logs confunden. Arreglo: la zona del
despliegue en su `group_vars` y `timedatectl set-timezone` en cada VM (commit aparte). Sin hacer, los scripts dicen
«UTC» al mostrar horas de las VMs.
**Test de cierre:** `timedatectl` en cada VM da la zona del `group_vars`, y una línea nueva del journal sale en esa hora.

### DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001 — ABIERTA (nueva DAY321, Alonso)
Todo software de terceros tiene que venir de su mantenedor, verificado con su firma o su sha256 oficial. Hecho en
8e.4d: agente de Wazuh, manager y Falco (apt firmado, versión fija, clave por huella; la descarga de Falco para la
hardened, fijada). Hecho DAY323 [JENKINS-CLAVE-D323]: la clave del repositorio de Jenkins, de pkg.jenkins.io por huella
(`provisioning/jenkins/CLAVE`, `5E386EAD…7198F4B714ABFC68`; antes, un keyserver de terceros sin comprobar nada).
Queda: el JDK de Jenkins se instala con `curl https://get.sdkman.io | bash` sin verificar (Adoptium tiene apt firmado
para bookworm); libsodium se descarga en el Vagrantfile sin comprobar sha256 ni firma; etcd tiene sha256
fijo pero no consta de dónde sale; la huella de la clave de Wazuh (`0DCFCA55…29111145`) está medida en la descarga pero
Wazuh no la publica en su documentación (contrastarla con Wazuh); el resto del Vagrantfile y de `provisioning/`, por
inventariar.
**Test de cierre:** un script que recorre lo que se descarga en el Vagrantfile y en `provisioning/` y falla si algo no
se comprueba contra la firma o el sha256 publicado por su mantenedor.

### DEBT-HARDENED-FALCO-RUTAS-001 — ABIERTA (nueva DAY321)
Las reglas de Falco de la hardened comparan `proc.name`/`proc.pname` con nombres de más de 15 caracteres
(`firewall-acl-agent`…): el kernel los guarda truncados y la condición no casa nunca. Arreglo: por ruta del ejecutable
(`proc.exepath`, `proc.pexepath`), como `provisioning/falco/argus_lab.yaml`.
**Test de cierre:** en la hardened (`check-prod-falco`), un evento que tiene que saltar por el firewall salta.

### Pendiente (por orden)
Commit de 8e.4d-2 (con `git add` de sus 19 ficheros), 8e.4d-3 (`lab-e2e-vigilancia` dentro de `lab-e2e`: FIM en
`/etc/argus-pki`, umbral del disco bajado, audit de Vault roto con `chattr`, divergencia del vigía y lectura ajena de
una clave por Falco, comprobados en el `alerts.json` del manager), sus docs, 8e.5 (bootstrap con `argus-infra init
--si`, `d303_veredicto_protegidos.sh` P1-P6, `test-argus-infra` en EMECAS), EMECAS+++ PROFILE=production y cierre del
PR1. Sin orden decidido: DEBT-ARGUS-INFRA-MOD-001, DEBT-SNIFFER-SYSTEM-SYSCTL-001, DEBT-LAB-ZONA-HORARIA-001,
DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001, DEBT-HARDENED-FALCO-RUTAS-001.

## DAY322 — el arranque de Vault sin Vagrant, destapado por Falco [VAULT-ARRANQUE-D322]

Commits: `886515c78` (medidor de eventos de Falco, `scripts/etcd_ha/d322_medir_falco_admin.sh`), `31ae20e62` (Vault
arranca y se dessella sin Vagrant; desellado con identidad propia), `3cb29fee0` (Falco solo cuenta lecturas con éxito;
`vault-arranque` no reinstala una identidad sin cambios) y este de documentación. Diseño y decisiones en ADR-060,
sección 7 («8e.4d, DAY322»).

### Decisiones de Alonso (DAY322)
- Las 17 trazas NOTICE `argus_lab_clave_leida_admin` por cada `pipeline-status` se aceptan; se mide en 8e.4d-3 cuántas
  deja un `etcd-vm-check` con etcd caído y, si pasa de un límite, se agrupan en Wazuh.
- El desellado del lab tiene identidad propia (opción b): `CN=OU=argus-vault-unseal`, sin políticas en Vault.
- El test del reinicio de Vault entra en `lab-e2e-vigilancia`.
- Regla de Falco aparte para los intentos fallidos de leer una clave (EACCES/EPERM, WARNING), en 8e.4d-3 con su E2E.

### Medido en el lab (horas UTC)
- Falco en la VM etcd: 17 eventos por `pipeline-status` (2 `curl` + 15 `etcdctl`, padre `/usr/bin/sudo`,
  `etcd-server.key`) en las cuatro pasadas medidas (DAY321 12:03, 12:57 y 13:00; DAY322 06:30). Y 7 CRITICAL a las
  06:26 y 06:28: `curl` con padre `bash` y `etcd-server.key`, de `argus-vault-unseal`.
- Arranque del DAY322 (06:25:57): `logrotate.service` 06:25:59-06:26:00 rota `audit.log`; su `postrotate` manda SIGHUP a
  Vault (PID 459) en arranque: `Failed with result 'protocol'`; `argus-vault-unseal`: «Dependency failed»;
  `Restart=on-failure` levanta Vault a las 06:26:07, sellado. El etcd-server (PID 540, sin reinicio) avisa
  `[ETCD-VAULT-NO-DISPONIBLE]` y `[ETCD-VAULT-RECUPERADO]` a los 16 s, cuando el `systemctl start` del aprovisionador
  `etcd-server-unit` de `make up` arrastra el desellado por `Wants=` (06:26:13; otra vez con `vagrant up etcd`, 06:28:46).
- Tras el arreglo, `d322_reinicio_vault.sh`: R1 logrotate rota en el arranque, R2 Vault a la primera (NRestarts=0),
  R3 desellado por su unidad sin aprovisionadores, R4 Vault y etcd-server sanos, R5 tras SIGKILL vuelve desellado en
  7 s (NRestarts 0 -> 1), R6 0 CRITICAL (34 NOTICE de los `etcd_vm_estado.sh` del propio test). VM de vuelta en 40 s.
- `install` de una clave en `/etc/argus-pki`: 0 eventos; `install` de `argus-vault-unseal.key` a `/tmp`: 1 CRITICAL
  (`proc=/usr/bin/install padre=/usr/bin/sudo`).

### Medido en el banco
- Vault 2.2.1 (releases.hashicorp.com, SHA256SUMS con firma de HashiCorp) con el listener del lab (mTLS obligatorio):
  el desellado nuevo en 6 casos (sin inicializar rc 0; sellado; ya desellado; sin `unseal.key`; certificado de otra
  CA, curl rc 56; Vault parado, curl rc 7). Sin certificado de cliente, `sys/seal-status` no responde (rc 56): la
  identidad hace falta.
- Falco 0.43.1 (tarball oficial, firma con la huella de `provisioning/falco/CLAVE`): `--dry-run` con las reglas nuevas,
  3 activas. En el contenedor no hay eBPF: el linaje (`proc.apid[2] = 1`) se midió en el lab (R5 + R6).
- `vault_arranque_instalar.sh` con `systemctl` simulado: otra CA, CN ajeno, clave que no casa y sin PKI fallan; bueno,
  idempotente, rotación e identidad sin cambios (no reescribe la clave). `postrotate` con estados simulados: activo,
  arrancando->activo, parado, fallido, arrancando siempre (60 esperas). `logrotate -d` acepta el fichero.
  `d312_pki.sh init` (9 hojas) y `cliente` sobre una PKI vieja. `d322_reinicio_vault.sh` con `vagrant` simulado: pasa,
  falla un criterio, falla la previa y la VM no vuelve (el trap deshace la rotación pendiente).
- `strace` de GNU install 9.4: `openat(destino, O_RDONLY|O_PATH|O_DIRECTORY)` antes de crear el destino.

### Hallazgos DAY322
- Dos predicciones fallidas, y las dos se pararon a medir: la caída de Vault no era la red (la unidad ya tiene
  `After=network-online.target`) sino el SIGHUP de logrotate; y quien desellaba no era un reinicio del etcd-server sino
  el `start` de su unidad activa, que arranca sus `Wants=` inactivos.
- La macro de lectura de Falco contaba `open` fallidos: el sondeo `O_PATH|O_DIRECTORY` de `install` daba un CRITICAL
  en cada `vagrant up` (los aprovisionadores `file` de la identidad son `run: always`).
- Las unidades que escribía `vault-server` con `umask 077` salían 0600 («marked world-inaccessible» en el journal); las
  de `vault-arranque` van 0644.
- Por vigilar: el aprovisionador `vault-server` (solo al crear la VM) usa `vault status` con la clave del etcd-server;
  si alguna vez corre con Falco instalado, dará CRITICAL. En un lab desde cero Falco se instala después.
- Sin probar en el lab: el camino desde cero (`vault-arranque` antes de `vault-server`, Vault sin inicializar: el
  desellado da rc 0 en el banco). Lo cubre el EMECAS+++.

### DEBT-VAULT-SELLADO-ALERTA-001 — ABIERTA (nueva DAY322, aceptada por Alonso)
En producción no hay clave de desellado en disco: tras un reinicio o una caída, Vault queda sellado hasta que alguien
lo desselle (procedimiento manual, o auto-unseal con HSM/KMS). El etcd-server sigue (`[ETCD-VAULT-NO-DISPONIBLE]`,
última ventana conocida; sin ella `/secrets` da 503) y el pipeline sigue protegiendo sin firmar. Falta que Wazuh lo
convierta en una alerta que el admin vea, y el procedimiento de desellado escrito y disponible para el admin (Alonso:
«con el tiempo se lo aprenderá de memoria»).
**Test de cierre:** con Vault sellado a mano, el `alerts.json` del manager tiene la alerta en menos de un minuto y el
procedimiento lo deja desellado.

### Pendiente (por orden)
8e.4d-3 (`lab-e2e-vigilancia` dentro de `lab-e2e`: FIM en `/etc/argus-pki`, umbral del disco bajado, audit de Vault
roto con `chattr`, divergencia del vigía, lectura ajena de una clave, intento fallido de leer una clave (regla nueva),
el reinicio de Vault de `d322_reinicio_vault.sh` y las trazas de un `etcd-vm-check` con etcd caído, comprobados en el
`alerts.json` del manager), sus docs, 8e.5 (bootstrap con `argus-infra init --si`, `d303_veredicto_protegidos.sh`
P1-P6, `test-argus-infra` en EMECAS), EMECAS+++ PROFILE=production y cierre del PR1. Sin orden decidido:
DEBT-ARGUS-INFRA-MOD-001, DEBT-SNIFFER-SYSTEM-SYSCTL-001, DEBT-LAB-ZONA-HORARIA-001, DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001,
DEBT-HARDENED-FALCO-RUTAS-001, DEBT-VAULT-SELLADO-ALERTA-001.

## DAY322 — paso 8e.4d-3 hecho: `lab-e2e-vigilancia` [VIGILANCIA-E2E-D322]

Commit `9aea549ba` y este de documentación. Diseño en ADR-060, sección 7 («8e.4d-3, DAY322»).

### Decisiones de Alonso (DAY322)
- C4 (divergencia del vigía) la provoca el propio test: `d320_vigia_e2e.sh` con `D320_EVENTOS=E1`.
- C8 midió primero (sin PASA ni FALLA) y, con el dato, es criterio con `VIG_C8_MAX_TRAZAS` = 60 por defecto, como
  parámetro: otro despliegue puede necesitar un número mayor.
- Regla de Falco para los intentos fallidos de leer una clave (EACCES/EPERM, WARNING).
- DEBT-VAULT-SELLADO-ALERTA-001 aceptada.

### Medido en el lab (horas UTC; suricata y zeek apagadas: 32 GB en el Mac, las seis VMs ocupaban 19,2 GB de RSS)
- Sonda de C3 (08:35): con `audit.log` en `chattr +i`, el login da HTTP 200, Vault escribe dos `[ERROR] audit: log …
  underlying pipeline error` (petición y respuesta: reabre el fichero y ese `open` falla) y la 100520 llega al manager
  en 1 s.
- Falco con la regla nueva: 4 reglas activas en la VM etcd y en el defender (las mismas 5 syscalls).
- Corrida 1 (08:41-08:49) y corrida 2 (09:06-09:14), las dos PASA: C1 554 en 8-12 s y 553 en 11-12 s; C2 100541 en
  45-69 s; C3 100520 en 10 s; C5 100551 en 10 s; C6 100552 en 10 s (`usuario=nobody res=EACCES`, `fichero=` la ruta
  pedida); C8 14 trazas en Falco (4 `curl` + 10 `etcdctl`) y 14 alertas 100553, `etcd-vm-check` de 36 s; C7 R1-R6;
  C4 E1 reconciliado en 3-11 s y la 100511 y la 100512 del defender con 3 ms de diferencia.

### Medido en el banco
- `alertas_wazuh.sh` con un `alerts.json` falso (espera, agente, texto, argumentos mal formados); copia y restauración
  de `disco.json` (una segunda bajada no pisa la copia); `--dry-run` de Falco con 4 reglas; el driver con `vagrant`
  falso: todo bien, una alerta que falta, C8 con trazas de más, con alertas de menos y sin línea de partida.

### Hallazgos DAY322 (8e.4d-3)
- C8: predicción fallida, de ~255 a 14 trazas: el bucle de 2 s de `etcd_vm_estado.sh` lo frena el timeout de cada
  `etcdctl` con etcd parado. Menos ruido que un `pipeline-status` sano: no se agrupa.
- Dos errores míos cazados antes de dar nada por bueno: `alerta()` cruzaba agente y espera (lo vio el ensayo con
  `vagrant` falso) y `sudo wc -l < fichero` (la redirección la abre `vagrant`: salía vacío; lo vio la primera corrida,
  donde C8 resumió el fichero entero).
- Wazuh no agrupa ni descarta las trazas NOTICE de Falco: 14 en el agente, 14 en el manager.

### Pendiente (por orden)
8e.5 (bootstrap con `argus-infra init --si`, `d303_veredicto_protegidos.sh` P1-P6, `test-argus-infra` en EMECAS),
EMECAS+++ PROFILE=production (cubre el lab desde cero: `vault-arranque` antes de `vault-server`) y cierre del PR1
(README del etcd-server, push, PR). Sin orden decidido: DEBT-ARGUS-INFRA-MOD-001, DEBT-SNIFFER-SYSTEM-SYSCTL-001,
DEBT-LAB-ZONA-HORARIA-001, DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001, DEBT-HARDENED-FALCO-RUTAS-001,
DEBT-VAULT-SELLADO-ALERTA-001.

## DAY322 — 8e.5 hecho: bootstrap del manifiesto y P1-P6; EMECAS+++ desde cero, cuatro paradas [PROTEGIDOS-BOOTSTRAP-D322]

Commits: `aae32596d` (8e.5), `b8831bcb9` (antispoof desde el manifiesto), `c772cb27b` (avance y resumen de EMECAS),
`bd3f8bb18` (R3 por flujo), `218e0aaea` (grupo del agente de Wazuh; C7 en una VM nueva). Documentados el DAY323.

### Decisiones de Alonso (DAY322)
- `argus-infra init`: rc 4 propio (`SALIDA_YA_HAY`) si ya hay un manifiesto publicado; el bootstrap da por buenos 0 y 4.
- Avance y resumen de EMECAS: un log por paso; se guardan todas las corridas.
- El agente de Wazuh pide su grupo al registrarse (`WAZUH_AGENT_GROUP`); `provisioning/wazuh/argus/grupos.tsv` es la
  única fuente.
- «No revocamos nada»: el pipeline arranca con el etcd-server ya desplegado (orden normal); sigue la decisión DAY316
  (si al arrancar no responde ninguno, los componentes protegen sin firmar).

### EMECAS+++ desde cero: cuatro corridas, cada parada con su causa medida y su arreglo
1. `lab-e2e-antispoof`: esperaba `ips_mac=1 mac=1`, escritos a mano con la v11 del lab; con la v1 de la plantilla, .20
   lleva su MAC (`08:00:27:a2:00:20`): `redes=3 ips_mac=2 mac=2`. Lo esperado sale ahora del manifiesto publicado
   (`b8831bcb9`).
2. `lab-e2e-reinicio-antes`, R3: 3 marcas tras el reinicio que eran AISLADO de 192.168.100.12 (manager de Wazuh) -> .1
   por TCP, no del ataque (UDP). R3 cuenta solo el flujo del ataque (`bd3f8bb18`).
3. `vagrant-up`: el wheel de pandas 3.0.5 llegó corrupto. El hash fijado es el oficial de PyPI (`2c0cf1dd…c78a`,
   11 323 634 bytes): pasajero. Si se repite, reintentar la descarga hasta 3 veces sin aflojar el hash.
4. `lab-e2e-vigilancia` (6 fallos): la VM etcd nace después que la wazuh y su agente se quedaba en `default`
   (`agent.conf` de 76 bytes), y C7 exigía una entrada de logrotate que una VM nueva no tiene (`218e0aaea`).
En la 4.ª pasaron vagrant-up (55 min), bootstrap (38 min), test-all, test-argus-infra, test-vigilancia-*, firewall,
synthetic y lab-e2e hasta vigilancia.

### Hallazgos DAY322 (8e.5 y EMECAS)
- Ninguna de las cuatro paradas era del producto: eran de los tests o del orden en que nacen las VMs, y tres solo se
  ven desde cero (la plantilla v1, la VM etcd después que la wazuh, una VM sin historia de logrotate).
- `make emecas-progreso`: con un paso fallido, el reloj de la cabecera seguía contando hasta ahora (arreglado DAY323).

## DAY323 — EMECAS+++ desde cero en verde: Suricata ciego, un reloj por sensor, una ventana MITRE que mezclaba días, Jenkins sin clave y el NTP de los sensores en el episodio DDoS [SURICATA-ARRANQUE-D323] [LAB-NTP-SENSORES-D323] [MITRE-VENTANA-D323] [JENKINS-CLAVE-D323] [PROTEGIDOS-SENSORES-D323]

Commits: `d44e0a2d0` (Suricata), `6387cfd75` (un solo reloj), `2fcac3ce9` (ventana MITRE), `2f74f5047` (Jenkins),
`95d349c89` (sensores en la plantilla), `443fffb96` (veredicto de protegidos), el de `[EMECAS-PROGRESO-D323]` y este de
documentación.

### Las corridas
1.ª EMECAS+++ desde cero sobre `218e0aaea` (06:39-11:02 hora de Madrid, 4h23m): pasaron los 21 primeros pasos, también
lo que el DAY322 quedó sin probar en esta configuración (lab-kernel-limpio, restore, reinicio del etcd-server, los
actos de emecas++). Paró en mitre-check: `suricata: eventos en el grafo > 0 (0)`. Arreglos: Suricata, el reloj y la
ventana MITRE (abajo).
2.ª (13:36): paró en vagrant-up a los 18 min: `NO_PUBKEY 7198F4B714ABFC68` del repositorio de Jenkins en el
`apt-get update` de `vault-install`. Arreglo: Jenkins.
3.ª (14:23): paró en lab-e2e, P2 de protegidos: `origenes=192.168.100.50:10783,192.168.100.10:1,192.168.100.11:1,
192.168.100.12:1`. Arreglo: los sensores en la plantilla y el veredicto.
4.ª (18:10, sobre `443fffb96`): ver «EMECAS+++ desde cero con los arreglos».

### Medido en el lab (horas UTC)
- Suricata: el adapter leyó 1982 eventos y los descartó todos (solo guarda `alert`; hubo 0). El log decía
  `0 signatures processed` y captura en eth0, la NAT (solo 10.0.2.15). El proceso era de las 06:11:50 (lo arranca
  `apt-get install` con la configuración de fábrica); las reglas son de las 06:12:15 y el yaml de las 06:12:58, y nadie
  lo reiniciaba. Tras `systemctl restart`: 53 345 firmas, eth1, mitre-check PASA. El 3-nov funcionó en una VM que se
  había reiniciado.
- Lo que el veredicto daba por bueno: los bronces de Suricata del 04-nov empiezan con las mismas alertas, del 3-nov a
  las 10:51; `mitre_start.sh` copiaba el eve.json entero. Hoy, en la misma VM, 32 → 64 eventos de una corrida a otra.
- Zeek: 8 filas (7 de .1 → .20:2379 y un NTP), ninguna del barrido. A las 10:00:00 zeekctl rotó el conn.log a mitad
  de la corrida: el barrido (1072 líneas de .50) quedó en `conn.09:59:34-10:00:00.log.gz` y la cosecha copiaba solo el
  del spool. La corrida de las 10:33, sin hora en punto, dio 1077.
- `zeekctl stop` vuelve en el acto y el archivado sigue en segundo plano: `post-terminate` y un `archive-log` por
  fichero, en serie, unos 55 s cada uno; 121 s para dos ficheros.
- Relojes: suricata (162.159.200.1), zeek y wazuh (195.95.153.59) tomaban la hora del pool de Debian por la NAT, cada
  uno con su referencia; client y etcd, del defender. Las VMs derivan de 2000 a 4600 ppm (de 3 a 7 minutos al día sin
  NTP).
- Un FATAL del loader (`gold Parquet not found`) acabó en `mitre_start.sh rc=0`.
- Jenkins: la clave del repositorio se pedía a keyserver.ubuntu.com con los errores a `/dev/null`. No respondió, el
  anillo quedó vacío, apt rechazó el repositorio, el bloque dijo «✅ Jenkins instalado (puerto 8080)» sin Jenkins y el
  repositorio roto tumbó el `apt-get update` de `vault-install`, tres aprovisionadores después. La descarga oficial
  (`https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key`) trae `5E386EADB55F01504CAE8BCF7198F4B714ABFC68`, la
  publicada en el changelog 2.543. Al reinstalar en el defender roto, dpkg se quedó preguntando qué hacer con el
  `/etc/default/jenkins` que el bloque viejo había escrito sin Jenkins.
- El NTP de los sensores: con la hora del defender, suricata, zeek y wazuh mandan UDP/123 a .1 (31, 22 y 34 consultas
  en la corrida; ningún otro UDP suyo a .1). Las que caen dentro del ataque UDP a .1 entraron en el episodio de la
  cabeza DDoS, un evento por sensor. .20 (etcd, protegido) ya iba al defender: sus consultas dan alerta, no bloqueo.

### Decisiones de Alonso (DAY323)
- Un solo reloj para el lab, el del defender. Si un sensor no va con él es un bug operacional, y la prueba falla
  diciéndolo; no se compensa.
- El grafo del día lleva solo los datos de esa sesión: los de otro día, mezclados, son datos sucios.
- Se arregla todo; cada arreglo se prueba aparte y, con todos probados, EMECAS+++ otra vez desde cero.
- Jenkins se arregla ya, con la clave del mantenedor comprobada por huella. Si no se puede instalar, el up sigue
  (EMECAS no usa Jenkins; las claves del lab las crean los aprovisionadores de Vagrant, no Jenkins), pero sin dejar un
  repositorio roto.
- Los sensores del lab son infraestructura del NDR: entran en la plantilla del manifiesto, con MAC vacía.
- El problema de fondo (tráfico legítimo hacia la víctima dentro del episodio) es deuda; al afrontarla, primero se mide
  qué ve el modelo. Alonso: «van a ser las dos cosas, como mínimo; no descartemos alguna sorpresa».

### Los arreglos, cada uno probado aparte antes de EMECAS
- `d44e0a2d0`: la provisión reinicia Suricata con las reglas y el yaml ya escritos y comprueba, en las líneas del log
  con el pid nuevo, `Engine started`, `eth1: creating` y firmas > 0; si no, falla. `suricata-update` con 3 intentos
  (antes `|| true`). Probado: 6 casos con los logs medidos; `vagrant destroy -f suricata` y `vagrant up suricata`: eth1
  y 53 345 firmas; mitre-check PASA sin tocar nada a mano.
- `6387cfd75`: provisión `lab-ntp` (run: always) en suricata, zeek y wazuh: hora del defender o la provisión falla;
  `lab-clock-step` recorre `LAB_CLOCK_VMS` (por defecto `client`, como hasta ahora) y mitre-check lo pasa primero con
  client suricata zeek. Probado: las tres VMs con `C0A86401 (192.168.100.1)`; con chrony del defender parado, ❌ y rc 1;
  lab-clock-step con cinco VMs < 1 ms.
- `2fcac3ce9`: una ventana [T0, T1] del reloj del defender para los tres sensores: `scripts/mitre_ventana.py` filtra
  cada bronce (fila a fila, byte a byte: el HMAC sigue valiendo) y cuenta las filas del ataque (.50 ↔ .1). Zeek se
  cosecha tras el stop y su archivado (`scripts/mitre_zeek_cosecha.sh`, `MITRE_ZEEK_ARCHIVO_MAX_S` = 300 s), también lo
  que una rotación archivó. Adapter, converter (sin filas es fallo), loader y consultas comprueban su resultado. El
  veredicto exige filas del ataque por sensor. `test-mitre-ventana` (15 casos; 7 mutaciones cazadas) va antes de
  mitre-check. Medido en el lab: archivado en 114 s; 13 ficheros conn del día, de los que la ventana dejó 1093 filas
  (1069 del ataque); Suricata `dentro=33 fuera=64`; argus, 541 filas anteriores a T0 fuera.
- `2f74f5047`: `scripts/jenkins/jenkins_instalar.sh` con `repo_oficial` (como Wazuh y Falco) y
  `provisioning/jenkins/CLAVE`; «✅» solo si dpkg lo da por instalado; si no, rc 3, aviso y repositorio retirado, y el up
  sigue. Nunca una pregunta de dpkg: fuera el `/etc/default/jenkins` de un intento fallido, y `confdef`/`confold` sin
  terminal. Probado en el defender roto: clave falsa → rechazo con la huella real y rc 3, apt sano después; caso bueno →
  Jenkins 2.580.2; reinstalación con un `/etc/default/jenkins` suelto → sin pregunta; idempotente.
- `95d349c89`: .10, .11 y .12 como `infraestructura` en `tools/argus-infra/plantillas/hospital-lab.json` y las tres
  aserciones de `test_argus_infra.py` que fijaban la plantilla (22 tests). Probado publicándolos en el manifiesto vivo
  (`argus-infra add`, v2-v4) y repitiendo lab-e2e-protegidos: P2 = solo .50.
- `443fffb96`: el veredicto de protegidos saca la infraestructura de la línea «rangos protegidos» que escribe el
  firewall (lo que aplica) y P1 exige todas las entradas de la plantilla; antes, .20 escrita a mano y P3 contaba como
  «de otro origen» las alertas de los sensores. Probado con logs sintéticos (lo de hoy PASA; un sensor en `origenes=`,
  una alerta de una IP fuera del manifiesto o un manifiesto sin una entrada de la plantilla FALLAN) y con la corrida
  real: P1-P6 PASA.
- `[EMECAS-PROGRESO-D323]`: `make emecas-progreso` para el reloj de la cabecera en el fallo (test nuevo; sin el
  arreglo, falla).

### EMECAS+++ desde cero con los arreglos
**PASA, rc=0, en 4h02m** (18:10-22:13 hora de Madrid, sobre `443fffb96`): la primera emecas+++ verde desde cero del
PR1. mitre-check con los criterios nuevos: argus 1777 eventos en el grafo (1253 del ataque en la ventana), Suricata
31 (31), Zeek 1114 (1068), invariante 0, 1080 flujos corroborados. Los tiempos de cada paso quedan en
`logs/lab/emecas_tiempos_emecas+++.tsv` (dan el porcentaje de `make emecas-progreso` desde ahora).

### Hallazgos DAY323
- Tests que no podían fallar por la razón correcta: (1) provisión que no comprueba su efecto (Suricata instalado sin
  mirar si captura; `|| true`); (2) aserciones débiles («> 0» pasaba con alertas del día anterior y con NTP y etcd);
  (3) resultados que dependen del reloj o del estado (la rotación a la hora en punto, el eve.json acumulado, un reloj
  por sensor). Solo los destapa una corrida desde cero. Regla para lo nuevo: cada operación comprueba su efecto
  concreto, sobre estado nuevo, y se prueba también que falla cuando debe.
- Dos predicciones fallidas de Claude, paradas a medir: que el barrido de Zeek seguía en memoria (era la rotación: lo
  dijeron los nombres de los archivados) y que los 1076 de Zeek del 04-nov eran acumulados (el `deploy` empieza un log
  nuevo en cada corrida; en Suricata sí lo eran).
- Un arreglo puede destapar otro problema: «un solo reloj» hizo que el NTP de los sensores fuera a la víctima del
  ataque del lab y destapó que la cabeza DDoS mete tráfico legítimo en el episodio. Y dos tests tenían listas escritas
  a mano (el veredicto de protegidos y `test_argus_infra.py`): lo esperado tiene que salir de la fuente (el manifiesto,
  la plantilla), como ya se hizo con antispoof el DAY322.

### DEBT-CTU-START-VENTANA-001 — ABIERTA (nueva DAY323)
`scripts/ctu_start.sh` tiene los patrones que tenía `mitre_start.sh`: el eve.json entero, `ls -t … | head -1` para la
salida de cada adapter, Zeek copiado del spool y pasos sin comprobar. No está en EMECAS. Arreglo: lo mismo que
`mitre_start.sh` (`mitre_ventana.py`, `mitre_zeek_cosecha.sh` y las comprobaciones de cada paso).
**Test de cierre:** ctu-start en una VM con corridas anteriores deja en el grafo solo las filas de su ventana, y falla
si un paso falla.

### DEBT-DDOS-COLATERAL-LEGITIMO-001 — ABIERTA (nueva DAY323, Alonso; ampliada DAY327, ver DAY327)
Durante un ataque contra una víctima, la cabeza DDoS mete en el episodio el tráfico legítimo de un paquete que llega a
esa víctima (medido DAY323: NTP de los sensores a .1, un evento por sensor en `origenes=`). Fuera del modo sombra se
bloquearía a quien solo pidió la hora o un nombre. En un hospital: cualquier equipo que consulte NTP o DNS a un
servidor atacado; y, al revés, las respuestas legítimas a lo que la DMZ pregunta fuera (53/123 → puerto alto) se
parecen a una reflexión. Primer paso: medir qué ve el modelo en esos eventos (escritor del dataset DDoS v2 o
`[HEAD-SCORES]` en verbose). Dos líneas, probablemente las dos: (1) benigno de servicio en el entrenamiento, en los dos
sentidos (consultas a la víctima y respuestas a lo que pregunta la DMZ), sin que el puerto solo decida, porque los
floods y amplificaciones van precisamente a 53 y 123; (2) un umbral de evidencia por origen en la atribución del
episodio, configurable en el JSON (DAY323: .50 con 10 783 eventos, cada sensor con 1). Va con los rasgos por origen.
**Test de cierre:** un cliente no protegido que consulta NTP y DNS a la víctima durante el ataque no aparece en
`origenes=`, y el atacante sí.

### Pendiente (por orden)
Cierre del PR1 (README del etcd-server, push, PR). Después, PR2 (HA): ≥3 nodos etcd (caída de uno, reelección, cuánto
tardan en sincronizar; apagar todos y encender uno a uno), Vault en HA y su Ansible, nº de nodos en el inventario y
plantilla Jinja2 de `etcd.conf.yml`, en PRs pequeños. Después del PR2, la «dieta de adelgazamiento» (código deprecado
fuera; Trivy). Más tarde (toca Jenkins y exige otro EMECAS): DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001. Sin orden decidido:
DEBT-ARGUS-INFRA-MOD-001, DEBT-SNIFFER-SYSTEM-SYSCTL-001, DEBT-LAB-ZONA-HORARIA-001, DEBT-HARDENED-FALCO-RUTAS-001,
DEBT-VAULT-SELLADO-ALERTA-001, DEBT-CTU-START-VENTANA-001, DEBT-DDOS-COLATERAL-LEGITIMO-001.

## DAY324 — residuos del repositorio y README del etcd-server

### Hecho
- Parcheadores de un solo uso DAY313-DAY323 (45, nunca en `main`) archivados en la rama
  `archivo/parcheadores-d313-d323` (`42dd0d85e`), que no se mergea. Entraron en `main` por error con el PR #155 y
  salieron con un commit nuevo en el PR #157. Las menciones en BACKLOG y `docs/ml-heads/day312_diseno.md` a
  `scripts/d313_*`, `scripts/d314_*` y `scripts/etcd_ha/d317_6d_defender.py` se leen en esa rama:
  `git show origin/archivo/parcheadores-d313-d323:archivo/parcheadores-D313-D323/<ruta>`.
- ggshield: `.gitguardian.yaml` al formato v2 (`secret.ignored_paths`; con `paths_ignore` no se excluía ninguna ruta)
  (PR #156). El aviso de `d317_6d_defender.py` era un falso positivo: los cuatro valores son sha256 de versiones de
  `etcd_server_authz.hpp` y `secrets_manager.hpp` en la historia (`1e75d0618`, `0ddfe530d`, `86ab61607`).
- `.gitignore`: `__pycache__/` y `*.pyc` en cualquier directorio, en lugar de tres reglas de una sola ruta
  (`scripts/timebase/__pycache__` seguía sin ignorar; medido con `git check-ignore`) (PR #157).
- `etcd-server/README.md` (pendiente del PR1): qué hace, rutas y roles, configuración, despliegue en la VM etcd y qué
  pasa si cae etcd, Vault o el propio etcd-server.

### DEBT-REPO-PYCACHE-TRACKED-001 — CERRADA DAY324 (PR #157)
`protobuf/__pycache__/network_security_pb2.cpython-311.pyc` fuera del repositorio; lo ignora `.gitignore`.

### DEBT-REPO-RESIDUOS-001 — ampliada DAY324
- Hecho: `__pycache__` en `.gitignore` y parcheadores DAY313-DAY323 archivados (arriba).
- Queda (para la «dieta» tras el PR2): unos 180 scripts de un solo uso con seguimiento en `scripts/etcd_ha/` y
  `scripts/timebase/`. Antes de archivarlos, ver cuáles usan el Makefile, el Vagrantfile o el aprovisionamiento:
  `make etcd-vm-deploy` llama a `scripts/etcd_ha/d312_etcd_vm_deploy.sh` y `lab-e2e-reinicio-etcd` a
  `scripts/etcd_ha/d317_reinicio_vm.sh`; esos se quedan (y quizá merecen un nombre que no sea de un día).
- `etcd-server/tests/test_secrets_manager.cpp`: su `add_executable` está comentado en `etcd-server/CMakeLists.txt`
  (no se compila ni se ejecuta). Decidir: cablearlo o borrarlo.
- Ramas viejas en el remoto: `chore/cleanup-temp-scripts` (14-may-2026) y `chore/preserve-scratch-scripts`.

## DAY325 — reinicio de uno en uno del clúster etcd, restos del renombrado y un lab-e2e rojo que venía del anfitrión [ETCD-REINICIO-D325] [PLANO-CONTROL-D324]

### Hecho
- `d207ce9b0` **F1**: `etcd_cluster.yml` sin CRITICAL de Falco (etcdctl con sudo; stat sin leer las claves; salud tras
  reinicio desde control-1, sin curl) y reinicio de uno en uno (`serial: 1`, salud de TODOS antes del siguiente).
  `make test-etcd-reinicio` (R0-R6). Medido: PASA; 0 CRITICAL; 1 escritura de 147 fallida a la primera (propuesta en
  vuelo al ceder el liderazgo; el reintento entra).
- `627885d5e` restos del renombrado etcd → control-1 en tres E2E de lab-e2e y en `d321_medir_falco_hijos.sh`; el
  detector de C1 de `test-plano-control` caza también `vm etcd "…"`, bucles sobre nombres de VM y el agente `etcd`.

### Hallazgos DAY325
- lab-e2e-protegidos rojo (1.ª corrida): **rehacer Vault sin rehacer el defender deja al firewall sin manifiesto**: el
  Vault nuevo empieza en la versión 1 con otra clave y el defender conserva el suelo anti-retroceso (versión 5) y la caché
  vieja. Apartando los dos, el firewall acepta la v1. Un EMECAS desde cero no lo ve (destruye también el defender).
- lab-e2e-protegidos rojo (2.ª corrida): el Mac ahogado por una compilación ajena (carga 46, swap 5,3 de 6,1 GB):
  `slow fdatasync` de 5-13 s en etcd, reelecciones continuas (término 164 → 216), 18 714 alertas de infraestructura (Raft
  25-36 veces la línea base) y ningún DROP del ataque. Corrida no válida como prueba; sí como experimento de estrés.
- Al reiniciar al líder, una escritura en vuelo puede perderse y el cliente solo lo ve por el plazo (5 s).

### Decisiones de Alonso (DAY325)
- Reinicio del clúster: se deja el orden de la lista de nodos en el PR2b; para el PR2e, seguidores primero y líder al final.
- F2 (DEBT-FALCO-RUIDO-ADMIN-001): tar y sha256sum del despliegue como traza Notice; la clave pública del manifiesto por
  `argus-infra clave-publica`, sin curl; test de silencio de Falco en EMECAS desde la creación de las VMs hasta justo
  antes de lab-e2e. Borrar los instrumentos d321 que ya no hacen falta.
- Comprobación de recursos del anfitrión al empezar lab-e2e y EMECAS (DEBT-LAB-RECURSOS-ANFITRION-001).

## DAY326 — lab-e2e entero en verde con 3 nodos y Falco sin ruido de administración [CLAVE-PUBLICA-D326] [FALCO-RUIDO-D326] [CLAVE-BRONCE-D326] [DESELLADO-PY-D326]

### Hecho
- **`make lab-e2e` entero en VERDE** (04:55-06:42Z, Mac a carga ~6), primera vez con el plano de control de 3 nodos y
  tras el renombrado: reinicios del sniffer, protegidos P1-P6, mitigación C1-C7, vigía, antispoof S1-S4, latido L0-L4,
  vigilancia C1-C8 (C8: 16 trazas ≤ 60; C7: Vault arranca y se dessella solo) y reinicio del etcd-server.
- `f409059ca` `argus-infra clave-publica` (cliente de Vault de la herramienta; solo Ed25519 de 32 bytes; 25 tests);
  `protegidos_pubkey.sh` la usa; se borra `protegidos_pubkey_vm.sh` (curl). Huella `a1b73e22cf85899a`, la misma.
- `1ac905740` Falco: `iptables-restore` del firewall permitido por su nombre cortado (`iptables-restor`; la lista lo
  tenía con 16 caracteres y nunca casaba: 4 CRITICAL en lab-e2e) y argus-infra con sudo leyendo su clave = Notice.
- `b6c8dcfe7` saca `scripts/local_checks.sh`, que entró vacío y por error en `1ac905740`; el prototipo queda en la rama
  `proto/local-checks`.
- `151109ec4` `etcd-vm-deploy` sin CRITICAL: `tar` con sudo (solo la orden exacta del script) y `sha256sum` hijo de sudo
  sobre semilla y private.pem del etcd-server = Notice; `d312_etcd_vm_deploy.sh` usa `sudo sha256sum $(sudo find …)`.
- `51f4ebd29` `scripts/bronze_key/clave_bronce.py`: la clave HMAC activa por mTLS con la identidad del conversor, en
  Python estándar (bloque etcd del JSON del ml-detector; 8 tests; `make test-clave-bronce`, paso en emecas). La usan
  mitre/ctu/custom-start y las claves A y B del E2E del etcd-server; se borra `clave_bronce_ml_detector.sh`.
- `[DESELLADO-PY-D326]` desellado del Vault del lab en Python estándar (8 tests; `make test-vault-unseal`, paso en
  emecas); Falco vigila `/etc/vault.d/unseal.key` (antes no) y reconoce al desellado por binario, `proc.args` y
  fichero, no por el árbol de procesos.
- Cada regla nueva con su prueba que debe fallar, medida: `python3`, `cat` y `tar` cualesquiera sobre las mismas claves
  siguen dando CRITICAL.

### Hallazgos DAY326
- Las CRITICAL de lab-e2e no venían de C5 (que las provoca a propósito) sino de herramientas legítimas que Falco no
  conocía: argus-infra (14), curl del desellado al arrancar (1), curl de las claves A/B (4), iptables-restore (4).
- **Carrera del desellado**: al arrancar la VM, Falco abrió la fuente de syscalls 1,7 s antes del desellado y aún no
  conocía al proceso (padre=<NA>); la regla vieja pedía padre bash y abuelo pid 1. En el reinicio de C7 (2,07 s) no pasó.
  En una VM recién creada no aparece (Falco ya corre cuando el aprovisionador dessella): EMECAS no lo habría visto.
- Falco en control-2/3 activo y con las reglas cargadas (provocado: `sudo head -c 0 /etc/etcd/tls/etcd.key` = 1 CRITICAL).
- El kernel corta proc.name a 15 caracteres; GNU tar no lee si la salida es /dev/null; `vagrant ssh -c` añade `\r`.
- `vault operator unseal` solo acepta la clave como argumento (visible en el proceso) o por el aviso interactivo.

### Decisiones de Alonso (DAY326)
- Desellado en Python estándar (no `vault` oficial: no lee la clave por stdin); vigilar `unseal.key` con el desellado
  como único lector; claves A/B con una orden propia sin curl; iptables-restore como hijo permitido del firewall.
- Las recomendaciones al admin sobre dónde guardar la clave de desellado en producción van a ADR-060 sección 7 y al
  procedimiento de DEBT-VAULT-SELLADO-ALERTA-001 (pendiente de escribir).

### DEBT-FALCO-RUIDO-ADMIN-001 — CERRADA DAY327 (casi cerrada DAY326; test de silencio en emecas, verde desde cero)
Hecho (arriba). Queda: el test de silencio en EMECAS (0 CRITICAL `argus_*` en defender y control-1..3 desde la creación
de las VMs hasta justo antes de lab-e2e) y su primera corrida desde cero.

### DEBT-VAULT-SELLADO-ALERTA-001 — ampliada DAY326
Además del aviso de Vault sellado y el procedimiento de desellado, escribir para el admin dónde guardar la clave de
desellado en producción: Shamir con `-pgp-keys` y la clave PGP privada en YubiKey (umbral 1 por las guardias), HSM
(solo Vault Enterprise), KMS de nube (confianza en el proveedor; depende de Internet), transit desde el Vault de la VM
admin del hospital; nunca en claro en disco. Comprobar contra la documentación de Vault 2.2.1 antes de fijarlo.

### DEBT-LAB-RECURSOS-ANFITRION-001 — CERRADA DAY327 (nueva DAY325, Alonso; recursos_anfitrion.py, ver DAY327)
lab-e2e y EMECAS comprueban al empezar la carga de CPU, la RAM disponible, el swap y el disco del Mac; si falta algo no
arrancan y dicen qué recurso, cuánto hay y cuánto se exige. Umbrales en configuración, con rango y defecto avisado; test
que pruebe que falla cuando debe. Datos: DAY325 (rojo) carga 46 y swap 5,3/6,1 GB con la presión de memoria en verde (la
memoria sola no lo habría detectado); DAY326 (verde) carga ~6 en lab-e2e, 4,65 recién arrancado, swap 0, 170 GB libres.

### DEBT-PROTEGIDOS-SUELO-REVAULT-001 — ABIERTA (nueva DAY325; opción decidida DAY326)
**Decidido DAY326 (Alonso): (b)**, «a falta de algo mejor»: el suelo guarda (huella de la clave, versión); si la huella
compilada en el firewall no es la del suelo, el suelo se reinicia con aviso en el log. No debilita el anti-retroceso: un
manifiesto viejo va firmado con la clave vieja y no verifica con la nueva, y cambiar la clave compilada exige cambiar el
binario. Hay que tocar el firewall (C++), el formato del suelo (con migración), sus tests y ADR-060; lo difícil es la
rotación (ranura actual y siguiente: qué huella manda). Mientras tanto, y en cualquier caso: el rechazo por suelo debe
salir como error claro y periódico en el log («versión X ≤ suelo Y; huella del suelo ≠ huella compilada»). Test que pide:
suelo del linaje viejo + clave nueva → acepta la v1 con aviso; manifiesto de versión mayor firmado con la clave vieja →
sigue rechazado. Un análisis del binario (REA) no lo encontraría: el binario hace lo que se diseñó; el fallo es de estado
a lo largo del ciclo de vida y solo lo enseña un E2E (rehacer Vault sin rehacer el defender).
El problema (DAY325): tras rehacer Vault, el suelo anti-retroceso y la caché del firewall son del linaje anterior y el firewall se queda sin
manifiesto. Decidir: (a) paso manual del runbook (retirar suelo y caché en cada firewall), o (b) el firewall ata el suelo
a la huella de la clave compilada y lo reinicia con aviso cuando cambia (toca el modelo de seguridad de ADR-060). Medir
si el etcd-server tiene un estado equivalente. En el defender, `/var/lib/ml-defender/firewall-linaje-anterior/` (borrar
al cerrarla).

Propuesta DAY326 (Claude, por medir; Alonso: «mediremos todo lo que haga falta»): en un JSON con rango y defecto
avisado, carga media de 5 min ≤ 8 (la mitad de las 16 CPU lógicas; la de 1 min salta con picos y la de 15 arrastra),
swap usado ≤ 1 GB (la señal más limpia), disco libre ≥ 50 GB (medir cuánto crece en un EMECAS) y, solo en EMECAS antes
del vagrant up, RAM disponible ≥ 20 GB. Registrar los mismos valores también al terminar, como dato. Medir antes el Mac
tranquilo con el lab arriba.

### DEBT-EMECAS-PLANO-CONTROL-001 — CERRADA DAY327 (decidida DAY326, Alonso; los dos tests en emecas, verdes desde cero)
`test-etcd-cluster` y `test-etcd-reinicio` entran en EMECAS, en el grupo de `test-argus-infra` (antes del test de
silencio de Falco y de lab-e2e: sus trazas Notice no cuentan como CRITICAL ni caen en la ventana de C8). Alonso: «son
pocos minutos, y encima nos dice si el HA va bien entre PR». Bajar el ruido del escritor de `test-etcd-reinicio` (una
escritura cada 2 s, intervalo en su configuración). Antes: cronometrar los dos y medir las trazas con el escritor a 2 s.

### DEBT-CURL-FUERA-PRODUCCION-001 — ABIERTA (nueva DAY326)
Quedan usos de curl en las VMs del lab: `etcd-vm-check` lee `/health` del etcd-server con `sudo curl` (Notice en Falco)
y otros por inventariar (`git grep -n curl -- scripts Makefile Vagrantfile`). Ninguno nuevo; en producción no puede
existir curl. Sustituirlos por herramientas propias en Python estándar, como `clave_bronce.py` y el desellado.

### Para el PR2e (anotado DAY325)
- Reinicio del clúster etcd: seguidores primero y líder al final (hoy el reinicio persigue al líder y una escritura en
  vuelo puede perderse).

## DAY327 — test de silencio de Falco, recursos del anfitrión y EMECAS+++ desde cero hasta mitre-check [FALCO-SILENCIO-D327] [RECURSOS-ANFITRION-D327] [CORRELATES-CROSS-SENSOR-D327]

### Hecho
- `9a91811f2` `scripts/vigilancia/falco_silencio.py` (`make falco-silencio`, VMs arriba; `make test-falco-silencio`,
  31 tests): 0 CRITICAL de reglas `argus_*` en el defender y en cada nodo de control desde la creación de la VM
  (`eventos.json` y sus rotados, también `.gz`). Antes de contar, en cada VM: Falco en marcha y una **sonda** (nobody
  intenta leer una clave vigilada; WARNING de `argus_lab_clave_intento_fallido`) que Falco tiene que escribir; sin eso es
  NO MEDIDO y FALLA. En emecas, justo antes de lab-e2e. Medido: con la historia de DAY326, FALLA (379 CRITICAL); desde
  una marca, PASA.
- `346ca4ff` `test-invariant-seed` compara las semillas con `sudo sha256sum` (antes `od` desde `sudo bash`: 4 CRITICAL
  por EMECAS) y exige las 4 leídas (antes una ilegible no contaba). Falco: macros `argus_lab_invariante_semilla` y
  `argus_lab_inyector_sintetico` (cada inyector de test-e2e-synthetic, por ruta e hijo de sudo, solo su clave y su
  semilla) = Notice. Medido: 20 CRITICAL antes, 0 después.
- `0333d7f56` el escritor de `test-etcd-reinicio` escribe con una pausa de `ETCD_REINICIO_ESCRITOR_S` s ([1, 10],
  defecto 2). Medido: 67 escrituras en 137 s, 0 fallidas, 6 reinicios.
- `0270e609e` `test-etcd-cluster` (55 s suelto, 1m19s en EMECAS) y `test-etcd-reinicio` (198 s, 5m34s) en emecas tras
  `test-argus-infra`.
- `c8e21b4b2` el R3 del reinicio (modo antes) cuenta las marcas de origen protegido: marcas tras el corte = AISLADO de
  otros flujos + `ALERTA_PROTEGIDO`. El primer EMECAS del día paró aquí: 4 marcas del manager de Wazuh
  (`192.168.100.12`, infraestructura desde DAY323) que el firewall alertó sin bloquear, como manda el diseño; el
  veredicto de DAY322 no conocía esa línea. Probado sobre los logs de esa corrida (pasa; con una alerta quitada, falla).
- `ec2e3f4e1` + `7e54fdeae` `scripts/emecas/recursos_anfitrion.py` + `recursos_anfitrion.json` (16 tests,
  `make test-anfitrion-recursos`; `make anfitrion-recursos RECURSOS_PERFIL=emecas|lab_e2e`): carga a 5 min, swap,
  presión y nivel de memoria de macOS y disco. Perfil `emecas` tras `vagrant destroy` (el Mac sin el lab); `lab-e2e`
  suelto empieza por el perfil `lab_e2e`. Si falta algo, no arranca y lista los procesos que más gastan.
- `2e4c63bdd` se borran `d321_medir_falco`, `d321_medir_falco_hijos`, `d321_medir_vigilancia` y
  `d321_comprobar_sensores` (decidido DAY325); el comentario de `argus_lab.yaml` deja de citar uno.
- `9a5a3771b` `kuzu_query` imprime el mensaje de error de Kuzu (antes solo «la consulta no tuvo exito»).
- `7ccee51c0` + `c89da507f` `mitre_start.sh`: (1) el poblador de `CORRELATES_FLOW` solo empareja eventos de sensores
  distintos (`Alert` o `TelemetryEvent`); (2) mitre_start.sh y ctu_start.sh se quedan solo con la línea de 64 hex de
  `clave_bronce.py`. `make mitre-check` en VERDE sobre el lab de la corrida: titular 1215, invariante 0.
- **EMECAS+++ desde cero (14:17-19:15, 4h58m): 29 pasos en verde y rojo en `mitre-check`** (paso 30). Primera vez con
  los tres nodos y todos los pasos nuevos: `anfitrion-recursos`, `test-etcd-cluster`, `test-etcd-reinicio`,
  `test-clave-bronce`, `test-vault-unseal`, `test-falco-silencio`, `test-anfitrion-recursos`, `falco-silencio` (0
  CRITICAL desde la creación de las 4 VMs), lab-e2e entero (1h51m) y los actos de emecas++. Los arreglos de
  mitre-check se probaron sueltos sobre ese lab: falta la corrida que certifique.

### Hallazgos DAY327
- **El sniffer del defender ve el tráfico Raft entre los nodos de control** (puerto 2382, el líder `.21` con `.20` y
  `.22`): en la ventana MITRE de 96 s, 12227 de las 13915 filas de aRGus son etcd (88 %), y aRGus da un `flow_uid` nuevo
  a casi cada latido: ~1060 filas por sentido y conexión. El 11-nov (un nodo) eran ~1700 filas en total.
- Con eso el poblador viejo de `CORRELATES_FLOW` (todos los pares del mismo `community_id`) quiso crear ~8,5 millones de
  aristas aRGus-aRGus (cuatro grupos de ~2000 flujos) y Kuzu falló. El nuevo: 6,9 s, 13801 aristas sobre la misma BD.
- `vagrant ssh -c` lanzado desde una terminal abre pty y el stderr de la VM llega en el stdout; con `nohup` (EMECAS),
  no. `clave_bronce.py` (clave por stdout, `[CONFIG]` por stderr) dio len=270 en `make mitre-check` en primer plano y
  64 en EMECAS.
- **El swap no separa el Mac sano del ahogado**: 7,2 GB con el lab sano (lab-e2e verde), 5,3 GB ahogado (DAY325). Sí
  separan la carga (≤ 8,2 sano, 46 ahogado) y la presión de memoria (1 en todas las muestras del día). Tras `vagrant
  destroy` el swap bajó de 7,2 a 1,5 GB en 40 s y a 0,76 GB en unos minutos; la carga a 5 min tardó en bajar de 7,8.
  Umbrales (JSON): carga 12 en los dos perfiles; swap 4096 MB (emecas) y 16384 MB (lab_e2e, solo techo).
- Cabeza DDoS y manager de Wazuh: `ratio=3.1968` (DAY322: 3,19) en las marcas tras un arranque en frío del sniffer; ver
  DEBT-DDOS-COLATERAL-LEGITIMO-001.
- Leyendo `crypto-transport/src/transport.cpp`: ChaCha20-Poly1305 IETF (AEAD) con clave HKDF de `seed.bin` + contexto
  fijo y nonce = contador que **arranca en 0 en cada proceso**: misma clave, mismos nonces tras cada reinicio. Sin medir.

### Decisiones de Alonso (DAY327)
- Recursos del anfitrión: dos perfiles (emecas tras el destroy, lab_e2e con el lab arriba) con los umbrales medidos.
- `od` del invariante de semillas → `sha256sum`; los inyectores sintéticos, macro Notice en Falco («lo que tú me
  recomiendes»).
- DEBT-DDOS-COLATERAL-LEGITIMO-001 hay que perseguirla hasta una explicación lógica y cerrarla: «puede morder mucho más
  adelante en modo distribuido en producción».
- La reutilización de nonce de crypto-transport va al BACKLOG como deuda, con la medida como primer paso.

### DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001 — ABIERTA (nueva DAY327)
Una conexión TCP larga y con tráfico continuo (el Raft entre nodos etcd: latido cada 100 ms) sale en el bronce como
~11 flujos nuevos por segundo y sentido, cada uno con su `flow_uid` (medido DAY327: 2120 nodos `NetworkFlow` para una
sola 5-tupla en 96 s). Es carga en todo el pipeline (sniffer, ml-detector, bronce, oro, grafo) y en producción, con el
plano de control en HA, permanente. Además hace cuadrático cualquier emparejamiento por 5-tupla (el poblador de
`CORRELATES_FLOW` sigue siéndolo entre sensores). Primero medir en el sniffer por qué se cierra y se abre el flujo (la
caducidad de DAY307, la clave de flujo, el tope de paquetes por flujo de DEBT-SNIFFER-FLOW-PACKET-CAP-200 o la
emisión por evento); relacionada con DEBT-SNIFFER-FLOW-UNIDIRECTIONAL-001.

### DEBT-CRYPTO-NONCE-REINICIO-001 — ABIERTA (nueva DAY327; P1, sin medir)
`CryptoTransport` (`crypto-transport/src/transport.cpp`): la clave sale de HKDF(`seed.bin`, contexto fijo del canal) y el
nonce de 96 bits es un contador en memoria que empieza en 0 (`nonce_counter_{0}`). Tras cada reinicio del sniffer o del
ml-detector se cifra otra vez con los nonces 0, 1, 2… bajo la misma clave. Con ChaCha20-Poly1305 eso rompe la
confidencialidad (XOR de dos protobuf) y la autenticidad (se repite la clave de un solo uso de Poly1305: se pueden
falsificar mensajes). Además: la cabecera (`epoch_id`) no va como datos asociados del AEAD y el receptor no comprueba que
el nonce crezca (reinyección). Primer paso, medir: dos arranques del sniffer con captura entre sniffer y ml-detector y
ver si el primer mensaje de cada uno lleva el nonce 0. Arreglo (cambio de protocolo, su ADR, tests negativos y EMECAS):
clave por arranque (valor aleatorio en el HKDF, enviado en la cabecera) o XChaCha20-Poly1305 con nonce aleatorio; no
persistir el contador (un kill -9 o restaurar el disco lo hace retroceder). Fuera del PR2b.

### DEBT-DDOS-COLATERAL-LEGITIMO-001 — ampliada DAY327
El manager de Wazuh (`.12`) hacia `.1` por TCP: marcado con `ratio=3.1968` (k_ratio=3) tras un arranque en frío del
sniffer, en DAY322 y en DAY327; en una corrida suelta del mismo día, 0 marcas. Hipótesis sin medir: en frío, una ráfaga
periódica normal se compara con una base casi vacía. Hoy no muerde porque `.12` está en el manifiesto de protegidos;
el tráfico legítimo a ráfagas de un hospital (copias, monitorización, actualizaciones) no lo estará, y cada reinicio del
sniffer abre una ventana en frío. Mientras siga, el admin tenderá a manifiestos anchos, que son inmunidad para un intruso.
Después del PR2, antes de REA.

## DAY328 — EMECAS+++ desde cero parado en C7: oops de ext4 con el kernel 6.1.0-55 de Debian al reiniciar control-1 [KERNEL-EXT4-OOPS-D328]

### Hecho
- **EMECAS+++ desde cero (05:03-09:50), sobre `19ee5962e`: verde hasta lab-e2e y colgado en C7 de
  `lab-e2e-vigilancia`** (`d322_reinicio_vault.sh`); parado a mano (`rc=143`). No certifica. Tiempos: vagrant-up
  52m46s, bootstrap 40m17s, test-all 15m37s. De `lab-e2e-vigilancia`, C3, C5, C6 y C8 en ✅ antes de C7.
- Ningún cambio en el código: el día fue de diagnóstico. Pruebas guardadas fuera del repo, en el Mac:
  `~/argus-evidencias/d328/` (salidas `d328_*.txt`, capturas de consola y el volcado de memoria de control-1).

### Hallazgos DAY328 (todos medidos salvo donde se dice)
- **Oops del kernel en ext4 al arrancar control-1 con `6.1.0-55-amd64` (Debian 6.1.192-1, compilado el 14-nov)**:
  `BUG: kernel NULL pointer dereference, address: 0`, `RIP: ext4_mb_load_buddy_gfp+0xbc/0x380 [ext4]`. Dos arranques
  de dos: (1) el `systemctl reboot` de C7, a los 12,1 s, en `kworker/u4:3` (`writeback wb_workfn (flush-8:0)`); (2)
  tras `VBoxManage controlvm … reset`, a los 16,7 s, en un `unlinkat`. `RBX` = `0x3e2` y `0x3e0` (misma zona).
- **Consecuencia: la VM queda viva y sin sistema de ficheros.** El hilo que muere tenía abierta una operación de
  jbd2; `jbd2/sda1-8` espera para siempre en `jbd2_journal_wait_updates` y todo lo que escribe se pone detrás
  (`wait_transaction_locked`): journald (no muere ni con SIGKILL), rsyslog, etcd, vault, Wazuh, cron, sshd, sudo.
  Más de 40 tareas en `D`, carga 30, presión de E/S (`/proc/pressure/io`, `full`) 94 %, con memoria de sobra (393 MB
  disponibles, presión 0) y el disco ocioso (12 lecturas y 0 escrituras en 10 s, nada en vuelo). Responden el ping, el
  saludo de sshd y el puerto de etcd (2381); Vault (8200) no; las sesiones ssh tardan minutos o no vuelven.
- **control-3, reiniciada con el mismo kernel, arranca sana** (carga 0,03, presión de E/S 0): no es «el `-55` rompe
  cualquier VM»; depende de algo del disco de control-1 (único nodo con Vault, y el que tocan C2 y C3). Sin medir qué.
- **Las dos corridas no probaron el mismo kernel**: el EMECAS de DAY327 instaló `linux-image-6.1.0-54-amd64` y el de
  DAY328 `linux-image-6.1.0-55-amd64`. Debian publicó kernel entre una y otra.
- **El lab no ejecuta el kernel que instala**: la caja está fijada (`debian/bookworm64` `12.20240905.1`) y las VMs
  corren su kernel, `6.1.0-25-amd64` (6.1.106-3, de 2024), con el último instalado y esperando un reinicio (medido en
  control-2). El único arranque del kernel instalado en todo EMECAS es el reinicio de C7, en control-1.
- **El examinador de C7 se cuelga en vez de fallar**: `V()` y el reboot de `d322_reinicio_vault.sh` son
  `vagrant ssh control-1 -c …` sin tiempo límite; la espera de 300 s solo se mira entre llamadas. Además
  `lab_e2e_vigilancia.sh` manda la salida de C7 a `c7_reinicio_vault.txt`: `emecas_actual.log` quedó mudo desde las
  08:49 y EMECAS habría seguido así hasta cerrar el portátil.
- Pista del origen (lectura de Claude, sin confirmar): el código de la traza comprueba si un resultado es un error
  (`cmp $-4096`) y, como no lo es, lo usa, pero es nulo (`RAX=0`); después mira dos bits de la página. Tiene la forma
  de un parche de ext4 traído a la rama 6.1 con `IS_ERR()` donde 6.1 devuelve NULL. Sin informe público encontrado
  para 6.1.192; en marzo de 2026 hubo uno con la misma función en 6.1.167-rc1.
- `make emecas-progreso` calcula con los 22 pasos de la última corrida buena («paso 22/22 lab-e2e», «fin ~09:05»):
  hoy son más de 30 y el porcentaje no vale.
- `emecas_run.sh` rechaza bien un segundo lanzamiento (sale con 1 antes de tocar nada). Para parar una corrida:
  `kill -TERM -<pgid del make>; sleep 5; kill -KILL -<pgid>` (la limpieza de salida de C7 abre otra sesión).
- El anfitrión pasó `anfitrion-recursos` con carga a 5 min de 11,24 (máximo 12): justo. Con el lab arriba, como DAY327
  (carga ~5, swap 7,1 GB, nivel 80-82).
- Herramientas que sirvieron con la VM sorda: `VBoxManage controlvm <vm> screenshotpng` (la consola),
  `VBoxManage debugvm <vm> dumpvmcore` + `strings` (el `kern.log` de rsyslog en memoria), `/proc/pressure/*`,
  `/proc/diskstats`, `/proc/[0-9]*/task/*/status` (sin `ps`, que se cuelga) y `sudo cat /proc/<pid>/task/<tid>/stack`.
  No sirvieron: `VBoxManage debugvm osdmesg` (no reconoce el kernel) ni `VBoxManage metrics` (Guest Additions 6.0.0
  con VirtualBox 7.2.10).
- Sin medir: si Vault dejó de atender por su audit device de syslog con journald muerto; cómo ve el clúster etcd a un
  miembro que acepta conexiones y no puede escribir.

### Decisiones de Alonso (DAY328)
- **Todas las imágenes del pipeline deben ser iguales, con el mismo kernel**: «es mejor tender a la homogeneidad, al
  menos en lo que podemos controlar». Se reconstruye en cada EMECAS, así que es fácil; el error fue no fijar la
  versión del kernel.
- Se documenta lo aprendido y se conserva el volcado de memoria de control-1 por si hay que informar a Debian; si hay
  datos para armar el informe, se envía («igual les viene bien»).
- `emecas-progreso`: hay que darle un repaso cuando acabe la corrida buena.

### DEBT-LAB-KERNEL-HOMOGENEO-001 — CERRADA DAY329 (nueva DAY328, Alonso; opción (c): fecha de Debian por snapshot en group_vars/all.yml, kernel-homogeneo verde en EMECAS+++; ver DAY329)
Todas las VMs del lab con el mismo kernel, el que se instala es el que corre, y la versión declarada en un solo sitio.
Hoy: caja fijada, kernel en ejecución el de la caja (2024), kernel instalado el último de Debian (cambia de un día a
otro) y solo control-1 lo arranca, en C7. Antes de decidir, medir: (1) por dónde llega el kernel nuevo
(`unattended-upgrades`, activo por DEBT-DEBIAN-BASE-SECURITY-001, o un `apt-get` del aprovisionamiento); (2) si el
`6.1.0-54` (6.1.190-1) sigue instalable desde los repositorios oficiales o hay que ir a snapshot.debian.org; (3) cuánto
añade a `vagrant-up` reiniciar las 8 VMs. Propuesta de Claude, sin decidir: versión en `group_vars/argus_dev.yml`,
paquete retenido, reinicio de cada VM dentro de `vagrant up` y un paso de EMECAS que compare `uname -r` de todas con la
versión declarada (con su test de que falla cuando debe); subir de kernel = un commit que cambia esa línea y su EMECAS.
Alternativas: quedarse en el kernel de la caja (homogéneo, pero de 2024) o fijar la fecha entera de Debian por
snapshot (kernel y resto de paquetes). Mientras Debian no arregle el `-55`, no arrancarlo en control-1.

### DEBT-E2E-VAGRANT-SSH-SIN-LIMITE-001 — CERRADA DAY329 en C7 (nueva DAY328; con_limite.pl, test-c7-limite y línea de vida c7:; el resto de E2E en DEBT-E2E-VAGRANT-SSH-RESTO-001; ver DAY329)
`scripts/etcd_ha/d322_reinicio_vault.sh`: cada llamada a la VM con tiempo límite (parámetro con rango y defecto, como
los otros dos) y veredicto ❌ si se agota, diciendo en qué paso; test de que falla cuando la VM no contesta. Revisar
con el mismo criterio el resto de E2E que usan `vagrant ssh` (sin medir cuántos). Que `lab_e2e_vigilancia.sh` deje en
el log de EMECAS una línea de vida mientras C7 corre. Va antes del siguiente EMECAS.

### DEBT-KERNEL-EXT4-OOPS-6-1-192-001 — ABIERTA, solo seguimiento (nueva DAY328; externa: informada DAY328 como Debian #1154153, confirmada por otro afectado, bisección upstream 29897d75d649; el lab no arranca el -55: ver DAY329)
Informar a Debian (`src:linux` 6.1.192-1) con la traza, las pilas y el volcado. Borrador en
`~/argus-evidencias/d328/d328_informe_debian.txt`. Faltaría, si se puede: `dumpe2fs -h` del disco de control-1
(arrancándola con el kernel `6.1.0-25` desde GRUB) y la traza entera del segundo arranque. Seguir el informe: cuando
haya kernel arreglado, probarlo con C7.

### DEBT-EMECAS-PROGRESO-REFERENCIA-001 — ABIERTA (nueva DAY328, menor)
`make emecas-progreso`: que la referencia de pasos y tiempos se actualice con la última corrida buena y que, si la
corrida en curso tiene pasos que la referencia no conoce, lo diga en vez de dar un porcentaje. Con su test.

## DAY329 — fecha de Debian fija para todo el lab, tiempo límite en C7 y EMECAS+++ desde cero VERDE: PR2b certificado [DEBIAN-FECHA-D329] [KERNEL-HOMOGENEO-D329] [C7-LIMITE-D329]

### Medido
- **Por dónde entraba el kernel nuevo** (log de EMECAS de DAY328 y control-3): en defender, el
  `apt-get install … linux-headers-amd64` del `Vagrantfile` (el metapaquete sin versión arrastra
  `linux-image-amd64` 6.1.192-1 desde bookworm-security); en el resto de VMs, `unattended-upgrades` (control-3:
  16-nov 06:22, `linux-image-amd64` y ~120 paquetes más —libc6, systemd, openssh, openssl, grub…— en plena corrida, sin
  rastro en el log de EMECAS). `scripts/vagrant-provision.sh` (con `apt-get upgrade -y` y kernels de backports y
  experimental) no lo usa nadie. Defender compilaba eBPF contra headers del `-55` con el `-25` en marcha.
- El `6.1.0-54` (6.1.190-1) sigue en bookworm-security; ya hay un `linux-image-amd64` 6.1.192-2 (sin saber si arregla
  el #1154153). snapshot.debian.org desde el lab: `apt-get update` en 4 s; en `20261115T000000Z`,
  `linux-image-amd64` 6.1.190-1 → `linux-image-6.1.0-54-amd64` (el de DAY327).
- La caja trae todas sus fuentes de Debian en `/etc/apt/sources.list` (con `deb-src` y bookworm-backports, que nadie
  usa); `sources.list.d` solo tiene terceros.
- **EMECAS+++ desde cero VERDE** (17-nov 08:35-13:10, 4h35m, rc=0, 35 pasos): vagrant-up 29m13s, vagrant-reload 6m09s,
  vagrant-provision 42m08s (77 min frente a 53-57 min del up único: el coste de la homogeneidad), kernel-homogeneo 32 s
  (8 VMs en `6.1.0-54-amd64`, fecha `20261115T000000Z`; 16 líneas `debian-fecha` ✅, up y provision), bootstrap 31m21s,
  test-all 15m37s, lab-e2e 1h48m (C7: control-1 de vuelta en 44 s, R1-R6 ✅, R5 en 6 s), mitre-check 10m02s y, por
  primera vez desde DAY323, todo lo de detrás.
- El primer lanzamiento (08:26) cayó en vagrant-up a los 3 s: «'apt-espera' is not a known provisioner». En Vagrant, el
  `name:` de un aprovisionador `shell` es solo su etiqueta; con nombre: `config.vm.provision "<nombre>", type: "shell"`.
- `con_limite.pl` (tiempo límite): un `alarm` sobre `vagrant` dejaba vivo su `ssh` hijo (61 s con límite 10); se mata
  el grupo de procesos. En su grupo, con un terminal como entrada, leerlo la detenía (SIGTTIN): falso «no contesta»
  (`rc=142`); se le da `/dev/null`. Los tests dan 5/7 y 0/2 con el código anterior.

### Decisiones de Alonso (DAY329)
- **Opción (c)**: fijar la fecha entera de Debian por snapshot (kernel y resto de paquetes), en un único lugar
  (`group_vars/all.yml`: «las cosas importantes, por cultura, tratamos siempre de ponerlas en un único lugar»).
- Si falta la fecha es un problema del fabricante: debe parar y notificarlo a aRGus; el cliente no debería verlo nunca
  porque lo habría visto antes el laboratorio.
- **Versiones de terceros fijadas también**, en el fichero de cada lente (`argus_dev.yml`, `suricata_dev.yml`…), para
  saber en todo momento en qué versión nos movemos. Protocolo: lo más actualizado posible que funcione, cercano en el
  tiempo y, a ser posible, certificado por el fabricante para ese kernel. En su propio PR, después del PR2b.
- El reinicio, en tres pasos en el Makefile; asegurarse de que un reinicio arranca de verdad el kernel nuevo
  (`kernel-homogeneo`).
- Bug de Debian #1154153: hecha nuestra parte; está en manos de los mantenedores del kernel.

### DEBT-LAB-VERSIONES-TERCEROS-001 — ABIERTA (nueva DAY329, Alonso; su propio PR, después del PR2b)
Cada versión de terceros, en el group_vars de su lente como fuente única (`argus_dev.yml`; `suricata_dev.yml`,
`zeek_dev.yml`, `wazuh_dev.yml` cuando lleguen), validada con formato y límites, y el Vagrantfile y los
aprovisionadores leyendo de ahí. Hoy: Falco 0.43.1 (`provisioning/falco/VERSION`), Wazuh 4.14.10-1
(`provisioning/wazuh/VERSION`), Vault `VAULT_PIN` (por localizar), etcd v3.6.16 con sha256 y Apache Arrow 24.0.0-1
escritos en el `Vagrantfile`; **sin fijar: Zeek** (repositorio OBS) y el `.deb` `apache-arrow-apt-source-latest`. Por
inventariar: libbpf 1.4.6 y lo que se descargue de GitHub. Criterio para elegir versión: el protocolo de Alonso
(arriba). Un paso de EMECAS que compare lo instalado con lo declarado, con su test.

### DEBT-E2E-VAGRANT-SSH-RESTO-001 — ABIERTA (nueva DAY329, parte pendiente de DEBT-E2E-VAGRANT-SSH-SIN-LIMITE-001)
76 scripts trackeados usan `vagrant ssh` (`git grep -l`, sin contar los parcheadores). Revisarlos con el criterio de
C7: cada llamada con `scripts/emecas/con_limite.pl` y `argus_lab_llamada_vm_limite_s`, ❌ con el paso si no contesta;
primero los que corren dentro de EMECAS.

### DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 — ABIERTA (nueva DAY329, menor)
Borrar `scripts/vagrant-provision.sh`: no lo usa nadie (`git grep` vacío) y hace `apt-get upgrade -y` e instala kernels
de bookworm-backports y experimental, justo lo contrario de DEBT-LAB-KERNEL-HOMOGENEO-001.

## DAY330 — grub-pc sin disco, ONNX Runtime fuera de GitHub y Zeek con la serie fijada: tres PRs cortos con su EMECAS+++ VERDE [GRUB-DISCO-D330] [TERCEROS-ONNX-D330] [TERCEROS-ZEEK-D330]

### Hecho
- **#167** (`fix/lab-grub-install-devices`): `debian-fecha` fija `grub-pc/install_devices` al disco de `/boot`, sacado
  de la VM (`scripts/emecas/grub_disco.sh`, como lo elige el propio postinst), antes del `full-upgrade`, y lo comprueba
  después; test `test_grub_disco.sh` en `test-kernel-homogeneo`.
- **#168** (`fix/lab-onnx-nuget`, apilada sobre la de grub; un solo EMECAS para las dos): ONNX Runtime 1.17.1 del paquete
  NuGet oficial de Microsoft (`Microsoft.ML.OnnxRuntime`), con el SHA512 que publica NuGet
  (`provisioning/onnxruntime/VERSION` y `SHA512`, `scripts/terceros/onnxruntime_instalar.sh`); fuera el `wget -q` sin
  comprobar de GitHub; test `test-onnxruntime-instalar` en EMECAS.
- **PR de Zeek** (`feat/lab-terceros-zeek`): Zeek desde OBS con la clave comprobada por huella
  (`provisioning/zeek/CLAVE`) y la **serie** fijada (`provisioning/zeek/VERSION` = `9.0`), con `apt-mark hold`
  (`scripts/vigilancia/zeek_instalar.sh`, con `repo_oficial` de `lib_apt_oficial.sh`); fuera el `curl` sin comprobar y
  el `zeek` sin fijar; test `test-zeek-instalar` en EMECAS.
- **EMECAS+++ desde cero VERDE dos veces**: grub + ONNX el 18-nov 11:38-15:54 (4h16m, rc=0; 8 `grub-install success`, 16
  líneas `debian-fecha` con el disco, `[TERCEROS-ONNX] ✅`, `Found ONNX Runtime (manual)`) y Zeek, con `main` ya al día,
  el 18-nov 16:57-21:40 (4h43m, rc=0).

### Medido (DAY330)
- **grub-pc**: la caja `debian/bookworm64` 12.20240905.1 (fijada en las 6 definiciones de VM) trae
  `grub-pc/install_devices` **sin valor** (`config.dat-old`). El postinst de `grub-pc` 2.06-13+deb12u2, con la lista
  vacía y en noninteractive, para con «You must correct your GRUB install devices» (líneas 664-690): no adivina el disco
  y `grub-pc.config` no lo rellena. El EMECAS de las 08:52 cayó así en el defender (`vagrant-up`, 3m05s); el del DAY329,
  con la misma caja, fecha y paquete, tenía disco en las 8 VMs. **De dónde salió ese valor el DAY329 no está medido.**
  Probado el arreglo sobre el defender roto: `apt` configura el `grub-pc` a medio configurar sin pedir
  `dpkg --configure -a`.
- **ONNX Runtime**: `github.com/microsoft/onnxruntime` da 404 desde el 17-nov-2026 (repositorio, API y ficheros de las
  releases; medido desde el defender con `wget -S`); PyPI, NuGet y onnxruntime.ai siguen. El EMECAS de las 09:16 cayó
  1h40m después en `bootstrap` («ONNX Runtime not found»): el `wget -q` falló sin dejar fichero, el `tar` y los `cp`
  fallaron detrás y el bloque, sin `set -e`, siguió. El `.nupkg` de NuGet 1.17.1: 83644213 bytes, SHA512 igual al
  `packageHash` del catálogo (autor Microsoft, 25-02-2024), `libonnxruntime.so` con SONAME `libonnxruntime.so.1.17.1` y
  9 cabeceras; no trae `libonnxruntime_providers_shared.so` (solo para proveedores no CPU). Firma de autor
  (`.signature.p7s`) sin comprobar.
- **Zeek**: el lab tenía `zeek` 9.0.1-0 (9 paquetes, con `zeek-btest`) sin fijar. OBS guarda **una sola versión** de
  cada paquete (`apt-cache madison`), así que la versión exacta no se puede fijar; hay paquetes por serie (`zeek-7.0`,
  `zeek-8.0`, `zeek-9.0`) y `zeek-lts` = 9.0.1-0. `zeek-9.0` depende con `=` de los suyos, **no declara conflicto** con
  `zeek` y comparte `/opt/zeek` (el instalador para si hay paquetes fuera de la serie: probado sobre la VM vieja, se negó
  nombrando los 9). Clave `F9FA0223B56B116C363737EF5DA57BDD6DD785CA` («security OBS Project», la del proyecto security
  entero), creada el 23-sep-2024, **caduca el 2-dic-2026**; no la publica nadie más.
- **Recursos del anfitrión**: un EMECAS lanzado justo tras el `destroy` de las 8 VMs cayó en `anfitrion-recursos` por el
  swap (4500 MB, máximo 4096; carga 5,09), con Safari y un vídeo abiertos (tres procesos WebKit, ~1,6 GB). Un minuto
  después: swap 2392 MB, carga 1,88.
- **DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001**: en control-2, `ss -tn` contra los peers de etcd (2382) dos veces con 60 s:
  13 conexiones ESTAB, **las mismas** (puertos iguales, ninguna nueva ni cerrada). El Raft no se reconecta: los ~11
  flujos nuevos por segundo y sentido de DAY327 los produce el sniffer partiendo una conexión larga.
- Hipótesis de Claude que los datos tumbaron hoy: el `install_devices` de la caja apunta a un `by-id` viejo (estaba sin
  valor); el postinst elige el disco por la firma del sector de arranque, o lo rellena `grub-pc.config` (ninguno de los
  dos); el 404 de GitHub es un límite de peticiones (el repositorio ya no existe); `=== ` en zsh (se expande como
  `=orden`); y dos cuentas mal (8 líneas de `debian-fecha` en vez de 16; 3 commits en vez de 2). En la rama de grub se
  quedó sin hacer el commit de la implementación y entró solo el del test (`9f8a66c34`); se completó después
  (`a2e78794d`), con el EMECAS medido sobre la copia de trabajo.

### Decisiones de Alonso (DAY330)
- Orden: terceros por lente, después DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001, después el PR2c. Un PR y un EMECAS por tema.
- Zeek: la **serie** fijada (opción (a)), no la versión exacta.
- grub: su propio PR, antes del de Zeek.
- ONNX Runtime: del paquete oficial (opción (b), NuGet), y anotar el riesgo de fondo (opción (c)).

### DEBT-LAB-GRUB-INSTALL-DEVICES-001 — CERRADA DAY330 (#167)
Ver arriba. Queda sin medir de dónde salió el valor el DAY329; ya no se depende de él.

### DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 — ABIERTA (nueva DAY330; hechos ONNX Runtime #168, libsodium DAY331, Vault #177 y Arrow #178 DAY333, etcd #180 y libbpf #181 DAY334; inventario y siete lentes DAY335, #183 y #190: el Vagrantfile, sin descargas sin verificar; lente pip partida en A-D DAY336: A hecho (#192, jinja2 y cryptography de Debian), B hecho DAY337 (#196 validate_roundtrip.py sin numpy y #198 el entorno de entrenamiento ML a un venv opcional con hashes), C hecho DAY338 (#200 pyarrow 26.0.1 con su hash, instalado por la provisión), D hecho DAY340 (#205 semgrep 1.187.0 a un venv opcional con el lock de su cierre); quedaban E (reglas de suricata-update), F (caja de Vagrant sin checksum) y G (reglas p/c de make audit), DAY340; G hecha DAY346 (#219), E hecha DAY353 (#236); queda F; ver DAY336 a DAY353)
Descargas de terceros en los aprovisionadores sin el sha256/SHA512 o la firma que publica su mantenedor y sin comprobar
que terminaron, en bloques sin `set -e`. Hecho: ONNX Runtime. Quedan, al menos: libsodium 1.0.19 y XGBoost 3.2.0 (en el
mismo bloque `all-dependencies`, junto al de ONNX) y lo que se baje con `wget`/`curl` en el `Vagrantfile` y los
`scripts/` de aprovisionamiento (inventario con `git grep`). `scripts/install-ml-detector-deps.sh` no lo usa nadie y aún
apunta al GitHub de ONNX: borrar (como DEBT-LAB-PROVISION-SCRIPT-MUERTO-001). Una lente por PR.

### DEBT-ONNX-RUNTIME-ORIGEN-001 — ABIERTA, seguimiento (nueva DAY330, opción (c) de Alonso)
`ml-detector` depende de ONNX Runtime, cuyo repositorio desapareció de GitHub el 17-nov-2026 sin explicación de
Microsoft (siguen PyPI, NuGet y la documentación). Vigilar si vuelve o si Microsoft dice algo; si NuGet dejara de
publicarlo, evaluar alternativas (compilar desde una copia del código verificada, otro motor de inferencia). Comprobar la
firma de autor del `.nupkg` (DEBT-SUPPLY-CHAIN-ORIGEN-OFICIAL-001).

### DEBT-EMECAS-ESPERA-ANFITRION-001 — ABIERTA (nueva DAY330, menor)
Tras el `vagrant destroy` de un lab lleno, el swap tarda en bajar y `anfitrion-recursos` puede parar el EMECAS
(medido DAY330: 4500 MB contra 4096). Que espere él solo, con un límite del JSON y su test, a que el anfitrión baje de los
umbrales, en vez de fallar al primer intento.

### DEBT-LAB-VERSIONES-TERCEROS-001 — sigue ABIERTA (avance DAY330; Vault y Arrow a `provisioning/<producto>/` DAY333; etcd y libbpf DAY334)
Hecho: Zeek (serie 9.0 con `apt-mark hold`) y ONNX Runtime (1.17.1 con SHA512). **Ojo**: se han puesto en
`provisioning/<producto>/` (`VERSION`, `CLAVE`, `SHA512`), igual que Falco y Wazuh, y no en el group_vars de cada lente
que decidió Alonso el DAY329. Pendiente de su decisión: llevarlos todos (Falco, Wazuh, Zeek, ONNX y los que vengan) a
group_vars en un PR propio, o dejar `provisioning/<producto>/` como el sitio. Falta también: Vault `VAULT_PIN`, etcd y
Arrow (en el `Vagrantfile`), el `.deb` del repositorio de Arrow, libbpf 1.4.6, y un paso de EMECAS que compare lo
instalado con lo declarado. La clave de OBS caduca el 2-dic-2026: comprobar ese día que OBS la ha prorrogado con la
misma huella.

---

## DAY331 — libsodium verificada, main sin los parcheadores del #171 y XGBoost medido [DOCS-D331]

### Hecho DAY331
- **#172** (sin EMECAS: no toca ni el lab ni el pipeline): quita de main los 4 `scripts/etcd_ha/d330_*.py` que entraron
  al mergear por error el #171, que era la rama de archivo `archivo/parcheadores-d330`. Siguen en esa rama
  (`fec9ad2fa`). Medido antes: nada del repo los citaba fuera de los propios parcheadores.
- **PR de `fix/lab-terceros-libsodium`** (merge `be3a544b0`), EMECAS+++ production desde cero **VERDE en 4h27m**
  (`logs/lab/emecas/emecas_20261119_085504.log`). Cuatro commits:
  - `86b8487a4`: `provisioning/libsodium/{VERSION,MINISIGN_PUBKEY,SHA256}` y `scripts/terceros/libsodium_instalar.sh`
    con su test. Baja de download.libsodium.org (`releases/` y, si ya no está, `releases/old/`) y comprueba la firma
    minisign con la clave publicada por libsodium, que el comentario de confianza nombre `libsodium-<VERSION>.tar.gz` y
    el SHA256 fijado. Compila en `/usr/local`, crea el enlace `libsodium.so.23 -> .so.26` (FIX DAY107) y deja una marca
    (`/usr/local/lib/argus-libsodium.verificado`). Si algo falla, para. Test: 25 casos puros (Mac) y 35 con `--vm`
    (defender), entre ellos que falla con un byte cambiado, otra clave, la firma de otro fichero, otro SHA256 y la
    1.0.18 firmada de verdad presentada como la 1.0.19.
  - `be5be7b48`: el `Vagrantfile` llama al instalador; fuera el `curl` a GitHub sin comprobar.
  - `3c0b71c7d`: `tools/provision.sh` llama al mismo instalador y lee `SODIUM_REQUIRED` de `VERSION`; fuera su copia
    (con solo el SHA256), `SODIUM_URL`, `SODIUM_SHA256` y el bloque del FIX DAY107.
  - `7e40c09b8`: `check-system-deps` lee la versión de `VERSION` y la compara exacta (`grep -qxF`).
  - En el log del EMECAS: líneas 8362-8366 (desde el `Vagrantfile`: bajada, comprobada, compilada, enlace, ✅) y
    10239-10242 (desde `provision.sh full`: «ya instalada y comprobada (marca …)»). Un solo instalador, y el segundo
    paso no recompila.
- Parcheadores d331 en la rama de archivo `archivo/parcheadores-d331` (`a43d27147`), **solo con push, sin PR**.

### Decisiones de Alonso DAY331
- **DEBT-LAB-VERSIONES-TERCEROS-001: opción A.** Las versiones (con su hash, clave o firma) de todos los terceros viven
  en `provisioning/<producto>/`, como ya Falco, Wazuh, Zeek, ONNX y ahora libsodium; no en el group_vars de cada lente
  (lo decidido DAY329 queda sustituido). Si algún día un admin pide otra forma, se considera.
- libsodium: **firma minisign y SHA256, las dos**.
- **XGBoost: candidato a retirar.** Las cabezas se renuevan con el método de `ddos_v2` (entrenamiento reproducible con
  sklearn y árboles exportados a C++, sin dependencia en ejecución). Orden: primero libsodium (hecho), después el PR de
  retirar XGBoost (DEBT-XGBOOST-RETIRAR-001).
- **Ramas de archivo: solo `git push`, nunca PR** (el #171 se mergeó con un clic en la web).

### Medido DAY331
- **libsodium, dos instaladores**: el bloque del `Vagrantfile` (`curl -fsSL` de
  `github.com/jedisct1/libsodium/releases/download/1.0.19-RELEASE/`, sin comprobar nada) corría antes que
  `tools/provision.sh full` (`install_libsodium_1019`: `wget` de download.libsodium.org con SHA256 fijado desde DAY97),
  y este, al ver la 1.0.19 ya puesta y las cabeceras de HKDF, se saltaba la instalación: el instalador que comprobaba
  nunca instalaba nada en un lab desde cero.
- **Firma**: `minisign -Vm libsodium-1.0.19.tar.gz -P RWQf6LRCGA9i53mlYecO4IzT51TGPpvWucNSCh1CBM0QTaLn73Y7GFO3` →
  «Signature and comment signature verified», trusted comment `timestamp:1694614745 file:libsodium-1.0.19.tar.gz`;
  sha256 `018d79fe…`, igual que el de `provision.sh`. `minisign` 0.11-1 está en el snapshot de bookworm.
- **download.libsodium.org**: la 1.0.19 está en `releases/`; la 1.0.18, solo en `releases/old/` (y la 1.0.19 no está
  en `old/`). El día que libsodium mueva la 1.0.19, el instalador la busca en `old/`.
- **Debian**: bookworm (snapshot 20261115) trae `libsodium-dev 1.0.18-1+deb12u1`. `libsodium23` la piden
  `libsodium-dev`, `libzmq5` y `vim`; `libsodium-dev`, `libzmq3-dev`. No se puede quitar mientras se use el ZeroMQ de
  Debian.
- **Quién enlaza con qué** (NEEDED en el defender): `libzmq.so.5` → `libsodium.so.23`; nuestras `libvault_client`,
  `libcrypto_provider` y `libhost_domain_v1` → `.so.23` (con `ldd` resuelven a `/usr/local/lib/libsodium.so.23`, el
  enlace a la 1.0.19); `libcrypto_transport` y `libplugin_loader` → `.so.26`. Un `ldd` de `libzmq` suelta resuelve a
  `/lib/x86_64-linux-gnu/libsodium.so.23` (la 1.0.18); eso no dice qué carga un proceso (el cargador no carga dos
  veces el mismo soname ni el mismo fichero): para eso, `/proc/<pid>/maps` de un componente en marcha (sin medir).
- **CMake, tres maneras de buscar libsodium**: `NO_DEFAULT_PATH` con `/usr/local` primero (crypto-transport,
  plugin-loader, libs/protegidos, enterprise/plugins/vault_crypto); `find_library` sin rutas (sniffer); nombre a secas
  o `pkg_check_modules` sin rutas (common, libs/host-domain-v1, etcd-server, correlation-engine, adapters). Las del
  último grupo enlazan con la 1.0.18 del multiarch y en ejecución pasan por el enlace a la 1.0.19.
- **XGBoost**:
  - Ningún JSON carga `libplugin_xgboost.so` (solo `plugins/test-message/test_config.json`, que es otro plugin); solo
    lo ejercita `test-integ-xgboost-1`.
  - `ml-detector/src` y `ml-detector/include` no nombran XGBoost ni una vez.
  - La cabeza DDoS v2 es un RandomForest de sklearn (`ml-training/scripts/ddos_detection/export_ddos_v2_fact_rf.py`)
    exportado a `ml-detector/include/ml_defender/ddos_v2_forest_inline.hpp`: no depende de XGBoost ni para ejecutarse
    ni para entrenarse. `requirements-ddos-pinned.txt` no instala xgboost (solo lo nombra en un comentario).
  - El nivel 1 va por ONNX (`level1/level1_attack_detector.onnx`).
  - `traffic_detector.cpp`, `internal_detector.cpp` y `ransomware_detector.cpp` son árboles embebidos en C++ (de
    XGBoost según un comentario de `ml-detector/CMakeLists.txt:232`; sin medir).
  - El wheel 3.2.0 pide `numpy`, `scipy` y `nvidia-nccl-cu12` (CUDA, en un aRGus solo de CPU).
  - En el `Vagrantfile`: `pip install xgboost==3.2.0` sin hash, alternativa `apt-get install python3-xgboost || true`
    sin versión fijada, cabeceras por `curl` a `raw.githubusercontent.com` con `|| true` y el symlink de
    `libgomp-e985bcbb.so.1.0.0` con el sufijo escrito a mano.
  - El binario del ml-detector no está en `/usr/local/bin`, `/usr/bin` ni `/opt` del defender: su `readelf` está
    pendiente.
- **main y los parcheadores**: además de los 4 del #171, main tiene ~185 ficheros `d300`–`d322`. De ellos, 20 tienen
  dependencias reales (Makefile, Vagrantfile, Ansible, `scripts/vigilancia/`, `scripts/bronze_key/` o código C++); el
  resto, solo referencias entre parcheadores.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: libsodium hecha (DAY331). Quedan Vault `VAULT_PIN`, etcd, Arrow y
  su `.deb` y libbpf. XGBoost no se endurece: se retira (DEBT-XGBOOST-RETIRAR-001).
- **DEBT-LAB-VERSIONES-TERCEROS-001**: decidida (opción A). Se cierra cuando todos los terceros estén en
  `provisioning/<producto>/`.
- **DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001** (nota DAY331): medidas arriba. Antes de diseñar nada, medir qué libsodium
  carga de verdad cada componente en marcha (`/proc/<pid>/maps`). Candidata, sin probar: que crypto-transport y
  plugin-loader enlacen la 1.0.19 en estático (`/usr/local/lib/libsodium.a`) con `-Wl,--exclude-libs,ALL`, de modo que
  el resto del proceso use solo la de Debian y el enlace del DAY107 sobre. Sin prioridad: funciona.

### DEBT-XGBOOST-RETIRAR-001 — CERRADA DAY332 (PR de `fix/xgboost-retirar`; ver DAY332)
Retirar XGBoost del lab: `plugins/xgboost` (`libplugin_xgboost.so`), `libxgboost.so` y sus cabeceras, los modelos
`.ubj` y su firma (`sign-models`), `test-integ-xgboost-1`, el bloque del `Vagrantfile` (pip, apt, curl y `libgomp`), la
línea de `security/apparmor/argus.ml-detector`, `tools/check-xgboost-version.sh`, las líneas de `check-system-deps` y
lo que toque en `tools/prod/collect-libs.sh` y `tools/prod/build-x86.sh`. Las cabezas embebidas (traffic, internal,
ransomware) se quedan como están hasta su renovación con el método de `ddos_v2`. Antes de borrar: `readelf -d` del
binario real del ml-detector (predicción: sin `NEEDED` de xgboost ni gomp).
**Test de cierre:** `git grep -n -i xgboost` fuera de `docs/`, `ml-training/` y los nombres de las cabezas embebidas no
devuelve nada; en el defender no hay `libxgboost.so` ni `libplugin_xgboost.so`; el ml-detector arranca con las mismas
cabezas que antes (su log de arranque igual salvo XGBoost); EMECAS+++ verde desde cero.

### DEBT-REPO-PARCHEADORES-EN-MAIN-001 — ABIERTA (nueva DAY331)
main lleva ~185 ficheros `d300`–`d322` (`scripts/etcd_ha/`, `scripts/timebase/`, `scripts/flow_expiry/`,
`scripts/heads/`, `scripts/ddos_v1/`, `scripts/bronze_key/`). Algunos son herramientas vivas con nombre de día (los 20
con dependencias reales y lo que ellos llaman: `d300_protegidos_e2e.sh`, `d302_mitigacion_e2e.sh`,
`d303_esperar_estable_lab.sh`, `d312_pki.sh`, `d313_es_vm.sh`, `d320_vigia_e2e.sh`, `d322_reinicio_vault.sh`…); el resto
son parcheadores ya aplicados o medidas de un solo uso. Arreglo: calcular el cierre transitivo de las vivas; las demás,
a una rama de archivo (solo push); renombrar las vivas, si se decide, en otro PR.
**Test de cierre:** en main no queda ningún `d3xx_*` que no esté en el cierre de las vivas; cada fichero quitado está en
una rama de archivo; EMECAS+++ verde desde cero.

### Lecciones DAY331
- GitHub deja mergear una rama de archivo con un clic (#171): a las ramas de archivo no se les abre PR.
- Dos instaladores de lo mismo esconden cuál manda: el bueno nunca corría. Lo importante, en un único lugar.
- `ldd` de una biblioteca suelta no dice qué carga un proceso: Claude dio por hecho «dos libsodium en el mismo
  proceso» con esa medida y Alonso lo paró («esto funcionaba ayer»). Para lo que carga un proceso,
  `/proc/<pid>/maps`.
- `pgrep -f <nombre>` dentro de un `vagrant ssh -c` se encuentra a sí mismo: usar `pgrep -x`.
- Hipótesis de Claude que los datos tumbaron hoy: seis (menos de 15 referencias a `d3xx_`, `wget` en vez de `curl`,
  la ruta de la 1.0.18, las dos libsodium por proceso, el log del EMECAS a tres niveles, el `pgrep -f`). Parar y medir
  funcionó cada vez.

## DAY332 — XGBoost fuera del lab: la cabeza DDoS v2 no lo necesita ni para entrenar [XGBOOST-RETIRAR-D332]

### Hecho DAY332
- **PR de `fix/xgboost-retirar`**, EMECAS+++ production desde cero **VERDE en 4h29m**
  (`logs/lab/emecas/emecas_20261120_084852.log`; 8 VMs, 28/28 hitos). Cuatro commits:
  - `711daabe2`: el `Vagrantfile` deja de instalar XGBoost 3.2.0 (pip sin verificar, recurso a `apt` y dos `curl` a
    raw.githubusercontent.com sin comprobar) y de compilar y desplegar `plugin_xgboost`. Fuera también la mención en
    `ml-training/requirements-ddos-pinned.txt`, que solo lo nombraba en un comentario.
  - `012b86d06`: el `Makefile` pierde las tres comprobaciones (`check-xgboost-version.sh`, `libxgboost.so`,
    `libplugin_xgboost.so`), `deploy-models` y sus dos llamadas en los bootstrap, `test-integ-xgboost-1` y
    `sign-models`.
  - `d8fb8b804`: `git rm` de `plugins/xgboost/`, `plugins/test-message/test_integ_xgboost_1.cpp`,
    `tools/check-xgboost-version.sh`, los cuatro scripts de entrenamiento que importaban `xgboost`
    (`train_xgboost_baseline.py`, `train_xgboost_level1_v2.py`, `ransomware/train_xgboost_ransomware.py`,
    `internal_traffic/train_internal_traffic_model_deepseek.py`) y los cuatro `.ubj`.
  - `3f8e481ff`: `Jenkinsfile.dev`, `tools/prod/build-x86.sh`, `tools/prod/collect-libs.sh` y el perfil AppArmor del
    ml-detector dejan de nombrar `libxgboost.so` y `libplugin_xgboost.so`.
- Se quedan: los árboles compilados dentro de `traffic_detector.cpp`, `internal_detector.cpp` y
  `ransomware_detector.cpp`, y los `.json` de `ml-detector/models/production/`; se rehacen al repensar esas cabezas.
- Parcheadores d332 en la rama de archivo `archivo/parcheadores-d332`, **solo con push, sin PR**.

### Medido DAY332
- **Binario real del ml-detector**: `ml-detector/build-production/ml-detector` (19-nov 10:25, el del EMECAS DAY331).
  `objdump -p` desde el Mac (el de Xcode lee ELF; no hace falta levantar el lab): sus `NEEDED` son protobuf, ONNX
  Runtime 1.17.1, etcd_client, crypto_transport, seed_client, correlation_v1, lz4, crypto, spdlog, plugin_loader, zmq,
  fmt y las de C/C++. **Ni `libxgboost.so` ni `libplugin_xgboost.so`.**
- Los «árboles XGBoost generados» que nombra `ml-detector/CMakeLists.txt` (línea 232) son código C++ compilado en los
  tres detectores: no piden la biblioteca.
- **DDoS v2 no necesita XGBoost en ningún momento**: `requirements-ddos-pinned.txt` solo lo nombraba en el comentario
  de la línea 1 (no lo fijaba) y ningún script de DDoS lo importa. Los cuatro que lo importaban entrenaban las cabezas
  antiguas, y no los llamaba nadie.
- Los `.ubj` solo los leía `plugin_xgboost` (`MLD_XGBOOST_MODEL_PATH`); `deploy-models` y `sign-models` solo los
  servían a él. `test-integ-xgboost-1` y `sign-models` no los llamaba ningún target.
- El plugin no lo compilaba el `Makefile` sino el `Vagrantfile`.
- Después del PR: ningún `import xgboost` fuera de las actas del Consejo; las únicas menciones fuera de `docs/` son una
  cadena de datos en `correlation-engine/tests/test_cypher_injection.cpp`, el comentario del CMake (cierto: los árboles
  siguen) y los scripts históricos de `scripts/ddos_v1/`.

### Decisiones de Alonso DAY332
- **Retirar XGBoost solo después de medir que DDoS v2 no lo necesita para entrenar.** Las cabezas internal,
  ransomware y traffic están rotas: se repensarán y reentrenarán con la misma tecnología que DDoS v2.

### Deudas
- **DEBT-XGBOOST-RETIRAR-001**: CERRADA (arriba). Con ella pierden su objeto DEBT-XGBOOST-HEADERS-001,
  DEBT-XGBOOST-APT-001 y DEBT-XGBOOST-TEST-REAL-001, que solo citaba el código retirado.
- **DEBT-DOCS-XGBOOST-001 — ABIERTA (nueva DAY332, va con la documentación)**: la documentación aún presenta XGBoost
  como parte del pipeline (ADR-026 Track 1, `docs/XGBOOST-VALIDATION.md`, `docs/xgboost/`, el README). Revisarla
  contra lo medido hoy.
- Menor, sin deuda propia: en los dos bootstrap la numeración salta de `[5/8]` a `[6b/8]` al irse `[6/8]`.

### Lecciones DAY332
- Antes de retirar algo, preguntar quién lo va a necesitar (Alonso paró a preguntar si DDoS necesitaba XGBoost para
  entrenar). La respuesta salió en dos `git grep`.
- Un paquete nombrado en un comentario de un requirements no es una dependencia: mirar la línea, no el fichero.
- `objdump -p` del Mac lee los `NEEDED` de un binario ELF sin levantar ninguna VM.

## DAY333 — Vault y Arrow desde su mantenedor, con la clave comprobada por huella [TERCEROS-VAULT-D333] [TERCEROS-ARROW-D333]

### Hecho DAY333
- **#177, `fix/lab-terceros-vault`** (merge `ea13bcb0b`), EMECAS+++ production desde cero **VERDE en 4h25m**
  (`logs/lab/emecas/emecas_20261121_073114.log`). Dos commits:
  - `ce090f9e8`: `provisioning/vault/{VERSION,CLAVE}` y `scripts/terceros/vault_instalar.sh` con su test
    (`test-vault-instalar`, también en el EMECAS: 22 casos; los 14 rechazos fallan contra un comprobador que lo acepta
    todo). Usa `scripts/vigilancia/lib_apt_oficial.sh` (`repo_oficial` + `instalar_fijado`), como Zeek y Wazuh. El
    repositorio se configura siempre, también con Vault ya instalado, y se borra el anillo viejo
    (`hashicorp-archive-keyring.gpg`) si ya no lo nombra apt.
  - `7b2af9a54`: `VAULT_INSTALL` llama al instalador; fuera `VAULT_PIN` y la clave bajada con `wget` e instalada sin
    comprobar.
  - Comprobado en el log (18/18): la clave `D55C0D1AC78A8D8126CB631CFC9CA96ACA026560` aceptada por huella, 2.2.1-1
    desde cero y fijada en el defender y en control-1, el binario dice `v2.2.1`, ninguna otra VM instala Vault.
- **#178, `fix/lab-terceros-arrow`** (merge `a1e1f3e34`), EMECAS+++ production desde cero **VERDE en 4h37m**
  (`logs/lab/emecas/emecas_20261121_132623.log`). Dos commits:
  - `bee01c358`: `provisioning/arrow/{VERSION,CLAVE}` y `scripts/terceros/arrow_instalar.sh` con su test
    (`test-arrow-instalar`: 22 casos, 14 rechazos). Las claves se bajan del `KEYS` oficial de Apache Arrow y solo se
    instalan si sus 25 huellas están en `CLAVE`; si queda el paquete `apache-arrow-apt-source`, se purga. El log
    registra quién firmó el `InRelease` (solo se mide).
  - `2ea109691`: el bloque de Arrow de `all-dependencies` llama al instalador, con `|| exit 1` (antes un fallo ahí
    no paraba nada); fuera el `wget -q` de `apache-arrow-apt-source-latest-bookworm.deb`.
  - Comprobado en el log: 25 claves aceptadas por huella, `InRelease` de bookworm firmado por
    `BE7EF45DBAD38E4EECED390E9CBA4EF977CA20B8` (David Li), `libarrow-dev` y `libparquet-dev` 24.0.0-1 desde cero y
    fijados; ni `FALLA`, ni `AVISO`, ni el `.deb`.
- Parcheadores d333 en la rama de archivo `archivo/parcheadores-d333`, **solo con push, sin PR**.

### Medido DAY333
- **HashiCorp rotó la clave de su repositorio apt el 10-sep-2026.** La nueva, `D55C0D1AC78A8D8126CB631CFC9CA96ACA026560`
  (creada el 9-sep-2026, caduca el 8-sep-2031), es la única del fichero `https://apt.releases.hashicorp.com/gpg`; con
  ella verifica el `InRelease` de bookworm del 20-nov-2026. Contrastada con la que publica HashiCorp en su *Official
  Packaging Guide* («Current fingerprint»). La anterior, `798AEC654E5C15428C8E42EEAA16FCBCA621E701`, firmó de
  ene-2023 a sep-2026. El `VAULT_INSTALL` de antes habría instalado cualquier clave sin decir nada.
- En el índice de HashiCorp para bookworm sigue `vault 2.2.1-1` y ya está la 2.2.2-1 (no se sube: es otro cambio).
- **El `.deb` de Arrow no tiene scripts de mantenedor** (solo `conffiles`, `control`, `md5sums`): pone
  `apache-arrow.sources` y un anillo de 23 claves. El riesgo era que se instalaba sin comprobar nada y decidía en qué
  claves confiaba apt, no código como root.
- `https://downloads.apache.org/arrow/KEYS` (sha256 `32aadf06…`): 24 bloques con **25 claves**; `gpg --dearmor` las
  conserva todas. Las 23 del `.deb` de JFrog están todas en `KEYS` (contraste por dos canales); `KEYS` añade
  `3D749227…` y `9656D049…`, de 2026. `libarrow-dev` y `libparquet-dev` 24.0.0-1 son la última versión del índice.
- **etcd v3.6.16 ya está bien**: el sha256 fijado en `etcd-install` (`c8c0d96d…`, desde `db33e3f87`) es la línea de
  `etcd-v3.6.16-linux-amd64.tar.gz` del `SHA256SUMS` oficial y el digest que da GitHub del asset. La release (22-oct,
  `ivanvc`) trae 8 ficheros, sin ninguna firma: el sha256 es lo más fuerte que publica etcd. Le falta solo el orden:
  `provisioning/etcd/{VERSION,SHA256}`, `scripts/terceros/etcd_instalar.sh` y su test.
- Antes de `vault-install` ya hay `curl` en el defender y en control-1: estas lentes no añaden usos de `curl` y
  quitan dos `wget`.

### Decisiones de Alonso DAY333
- **Arrow, opción (a)**: confiar en las 25 claves del `KEYS` de Apache (el modelo del mantenedor: firma el
  responsable de cada release) y no solo en la que firma hoy. Registrar en el log quién firma, sin fallar.
- **Arrow antes que etcd**: etcd ya estaba verificado; Arrow era el agujero.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza (título arriba). Quedan etcd (solo orden) y libbpf 1.4.6, y
  el inventario con `git grep` de lo que se baje con `wget`/`curl`.
- **DEBT-LAB-HARDENED-VAULT-CLAVE-001 — ABIERTA (nueva DAY333, menor)**: `vagrant/hardened-x86/Vagrantfile` y
  `vagrant/hardened-arm64/Vagrantfile` instalan Vault a la antigua (clave de HashiCorp con `wget`, sin comprobar la
  huella). El EMECAS no los ejercita. Arreglo: que usen `scripts/terceros/vault_instalar.sh`. También lo hace
  `tools/fix_vagrantfile_day160.py`, un parcheador viejo en main (va con DEBT-REPO-PARCHEADORES-EN-MAIN-001).
- **Mejora posible, sin deuda propia**: `lib_apt_oficial.sh` podría exportar al anillo solo las huellas de `CLAVE`
  (hoy instala la descarga entera si todas sus claves están en `CLAVE`). Sería para todas las lentes, en su PR.

### Lecciones DAY333
- Una clave de repositorio que no se comprueba se cambia sin que nadie lo vea: HashiCorp rotó la suya en septiembre y
  el lab la aceptó sin más. La huella en `provisioning/<producto>/CLAVE`, contrastada con el mantenedor.
- Antes de afirmar qué hace un `.deb`, abrirlo (`dpkg-deb -e`/`-c`): el de Arrow no tenía scripts de mantenedor.
- Los intervalos `{n}` en expresiones de awk no son portables (gawk, mawk, el awk del Mac): longitud con `length()`.
  Los tests del Mac se prueban también con `mawk`.
- Un `git switch` de más deja los commits en otra rama: `git log --oneline -3` antes de seguir. Se arregla sin
  reescribir nada con `git merge --ff-only`.
- Claude no ejecuta en el repo ningún `git` que escriba, ni siquiera `fetch`: el de hoy dejó un
  `.git/objects/maintenance.lock` (apartado a `.git/stale-maintenance-lock-d333-claude`).
- Una predicción con un número se cuenta sobre el caso real: el comprobador dio 18 con una pasada por VM, no los 22 del
  log sintético.

## DAY334 — etcd y libbpf desde su mantenedor, con su hash o su commit fijado [TERCEROS-ETCD-D334] [TERCEROS-LIBBPF-D334]

### Hecho DAY334
- **#180, `fix/lab-terceros-etcd`** (merge `0e8668946`), EMECAS+++ production desde cero **VERDE en 4h52m**
  (`logs/lab/emecas/emecas_20261122_074159.log`). Dos commits:
  - `0a8a001fb`: `provisioning/etcd/{VERSION,SHA256}` (3.6.16 y el SHA256 del `SHA256SUMS` oficial) y
    `scripts/terceros/etcd_instalar.sh` con su test (`test-etcd-instalar`, también en el EMECAS: 33 casos; los 23
    rechazos fallan contra funciones que lo aceptan todo). Baja con `wget --https-only`, saca del tarball solo `etcd`,
    `etcdctl` y `etcdutl` por nombre exacto, comprueba que los tres dicen la versión y deja la marca
    `/usr/local/lib/argus-etcd.sha256`.
  - `558adf090`: el aprovisionador `etcd-install` llama al instalador; fuera la versión y el sha256 escritos en el
    heredoc `ETCD_INSTALL` y la descarga con `curl`.
  - Comprobado en el log: en control-1, control-2 y control-3, tarball de 25263894 bytes con el SHA256 de
    `provisioning/etcd/SHA256` y `etcd Version: 3.6.16`.
- **#181, `fix/lab-terceros-libbpf`** (merge `4d6f00313`), EMECAS+++ production desde cero **VERDE en 4h33m**
  (`logs/lab/emecas/emecas_20261122_132014.log`). Dos commits:
  - `ce8d1f738`: `provisioning/libbpf/{VERSION,COMMIT}` (1.4.6 y `fdf402b384cc42ce29bb9e27011633be3cbafe1e`) y
    `scripts/terceros/libbpf_instalar.sh` con su test (`test-libbpf-instalar`: 27 casos, 18 rechazos; el tag se prueba
    con un repositorio git de juguete, sin red). Clona el tag y para si no apunta al commit fijado; compila la estática
    y la compartida; al final comprueba que `libbpf.so.1` resuelve a `/usr/lib64/libbpf.so.<VERSION>` y deja la marca
    `/usr/local/lib/argus-libbpf.commit`.
  - `24e8ee484`: el bloque «CRITICAL: libbpf 1.4.6» de `all-dependencies` pasa a ser la llamada al instalador.
  - Comprobado en el log: en el defender, desde cero, tag `v1.4.6` clonado y comprobado contra `fdf402b3…`, y
    `libbpf.so.1 -> /usr/lib64/libbpf.so.1.4.6`.
- Parcheadores d334 (`d334_etcd_lente.py`, `d334_libbpf_lente.py`) en la rama de archivo `archivo/parcheadores-d334`,
  **solo con push, sin PR**.

### Medido DAY334
- **etcd**: el tarball oficial de v3.6.16 se bajó de nuevo y su sha256 sigue siendo `c8c0d96d…`, el de su
  `SHA256SUMS`. Las primeras líneas de versión son `etcd Version: 3.6.16`, `etcdctl version: 3.6.16` y
  `etcdutl version: 3.6.16` (antes solo se comprobaba `etcd`).
- **libbpf no publica ni firma ni hash.** El tag `v1.4.6` es ligero (sin objeto tag) y apunta a `fdf402b3…`
  («libbpf: bump version to v1.4.6», Andrii Nakryiko), commit sin firma; `git ls-remote` da el mismo. Contra el
  repositorio real, el instalador rechaza el `v1.4.7` (`ca72d073…`). Hay también 1.4.7 y 1.8.0: no se sube.
- **El sniffer enlaza `libbpf.so.1` dinámica** (`objdump -p sniffer/build-production/sniffer`), aunque el
  `Vagrantfile` compilaba con `BUILD_STATIC_ONLY=y`: en el `src/Makefile` de la v1.4.6, `install` depende de `all`,
  y en esa segunda llamada, sin la variable, se construía también la compartida.
- **En el defender hay dos `libbpf.so.1` con el mismo SONAME**: la 1.4.6 en `/usr/lib64` y la 1.1.2 de bookworm
  (`libbpf1 1:1.1.2-0+deb12u1`) en `/usr/lib/x86_64-linux-gnu`. El sniffer en marcha carga la 1.4.6
  (`/proc/<pid>/maps`), pero solo porque `/etc/ld.so.conf.d/libbpf.conf` va antes que `x86_64-linux-gnu.conf` en la
  caché de ldconfig. Desde #181, el aprovisionamiento lo comprueba; al arrancar el proceso, sigue dependiendo de ese
  orden (deuda abajo).
- **La 1.1.2 no se puede quitar**: `apt-get -s remove libbpf1` se lleva también iproute2, chrony, ifupdown e
  isc-dhcp-client.
- **`curl` sigue en los nodos de control**: lo instala `etcd-base` (`apt-get install -y nftables chrony curl`) y lo usa
  `scripts/vigilancia/lib_apt_oficial.sh` para bajar las claves apt (Vault, Falco, Wazuh, Zeek, Arrow).
- **Avance del inventario de descargas del `Vagrantfile`** (`git grep -e wget -e curl -- Vagrantfile`, sin terminar):
  CMake 3.25.0 (`wget`, sin hash, solo si la instalada es < 3.20), Crypto++ 8.7.0 (`wget` del zip, sin hash, solo si
  falla apt), SDKMAN (`curl -s https://get.sdkman.io | bash`, sin comprobar nada, como root) y Kuzu v0.11.3 (`curl`,
  con un sha256 fijado tras la primera descarga, sin contrastar con el mantenedor).

### Decisiones de Alonso DAY334
- **libbpf, opción (a)**: dejar el `git clone` del tag y fijar el commit (no el tarball que genera GitHub ni el paquete
  de Debian).
- La 1.1.2 de bookworm se queda: la necesitan binarios nativos de bookworm.
- Lo del `Makefile` (`status`, `check-libbpf`) y la determinación del cargador van en PRs aparte.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza (título arriba). Queda el inventario con `git grep` de lo
  que se baje con `wget`/`curl` (primeros candidatos, arriba), un PR por lente.
- **DEBT-LAB-CURL-NODOS-001 — ABIERTA (nueva DAY334)**: `curl` en las VMs del lab por `etcd-base` y por
  `lib_apt_oficial.sh`. Las lentes etcd y libbpf no lo añaden, pero tampoco lo quitan. Arreglo: que
  `lib_apt_oficial.sh` baje las claves con `wget` (o con lo que ya haya) y que `etcd-base` no instale `curl`; medir
  antes quién más lo usa en cada VM.
- **DEBT-MAKE-CHECK-LIBBPF-001 — ABIERTA (nueva DAY334, menor)**: `make status` (compara versiones como texto con awk)
  y `make check-libbpf` dan por buena cualquier libbpf ≥ 1.2.0, usan `vagrant ssh` sin límite y no miran qué
  `libbpf.so.1` se carga. Reescribirlos contra `provisioning/libbpf/VERSION`, con `con_limite.pl`; no borrarlos.
- **DEBT-SNIFFER-LIBBPF-ORDEN-LDCONFIG-001 — ABIERTA (nueva DAY334)**: al arrancar, el sniffer carga la 1.4.6 solo por
  el orden de ldconfig. Que no dependa de él: RUNPATH a `/usr/lib64` en el binario o enlazar `libbpf.a`. Medir con
  `/proc/<pid>/maps` y `objdump -p`.
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001**: se añade que `scripts/install-sniffer-deps.sh`, `scripts/vagrant-provision.sh`
  y `ml-training/scripts/Vagrantfile_optimized` instalan `libbpf-dev` de apt (la 1.1.2 con sus cabeceras); no los
  llama nadie.
- **DEBT-LAB-VERSIONES-TERCEROS-001**: etcd y libbpf ya están en `provisioning/<producto>/`.

### Lecciones DAY334
- Leer antes de predecir: la descarga de etcd era con `curl`, no con `wget`.
- `objdump -p` dice si una biblioteca se enlaza dinámica; un `BUILD_STATIC_ONLY=y` en una llamada a `make` no dice
  nada de la siguiente.
- Con dos bibliotecas del mismo SONAME, cuál carga un proceso lo decide el orden del cargador: medir con
  `/proc/<pid>/maps`, y que el instalador compruebe a qué resuelve (`ldconfig -p`) en vez de suponerlo.
- Antes de quitar un paquete de la distribución, simular: `apt-get -s remove` dice qué más se llevaría.
- Un tag ligero no lleva firma y se puede mover: se fija el commit, y el test lo prueba con un repositorio git de
  juguete (`file://`), sin red.
- Los `.py` y `.sh` que se pasan como fichero pueden no llegar a Descargas: entregarlos como bloque `cat > f <<'EOF'`
  y comprobar el sha256 en el sitio.

## DAY335 — el Vagrantfile, sin descargas de terceros sin verificar: cpp-httplib, etcd-cpp-apiv3, Kuzu y Temurin con su commit, hash o clave; fuera Atomic Red Team, CMake y Crypto++ de la red [TERCEROS-GIT-FIJADO-D335] [TERCEROS-HTTPLIB-D335] [TERCEROS-ETCDCPP-D335] [TERCEROS-ATOMIC-FUERA-D335] [TERCEROS-KUZU-D335] [TERCEROS-CMAKE-CRYPTOPP-D335] [TERCEROS-TEMURIN-D335]

### Hecho DAY335
- **Inventario de descargas** del `Vagrantfile` y de los `scripts/` de aprovisionamiento: `git grep` de `wget`, `curl`,
  `git clone` y `pip install` (el de `wget`/`curl` solo no ve los dos últimos). Cada uno, a una lente.
- **Un solo EMECAS+++ production desde cero para las siete lentes**, apiladas, sobre `terceros/d335-temurin`
  (`959173fb2`): **VERDE en 4h30m** (`logs/lab/emecas/emecas_20261123_085823.log`). En el log, los cinco instaladores
  dan ✅ con su commit o SHA256, ningún reintento de clon, Jenkins 2.580.2 instalado con el Java de Temurin.
- **PRs**: #183 (pieza 1) a main (merge `9a454c71b`). #184 a #189 se mergearon cada uno en su base apilada (la rama del
  anterior) y no llegaron a main; los mismos siete commits entraron con #190 (`terceros/d335-temurin`, merge
  `10896f29d`). Comprobado: `git diff --stat 959173fb2 main` vacío (main es lo que pasó el EMECAS). Los parcheadores
  d335 van a `archivo/parcheadores-d335`, **solo con push, sin PR**.
- **Pieza 1, `scripts/terceros/lib_git_fijado.sh`** (#183, `88e26c103` y `899a55742`): `gf_version_valida`,
  `gf_commit_de_fichero` y `gf_clonar` salen de `libbpf_instalar.sh` sin cambiar una línea; libbpf la carga. `gf_clonar`
  reintenta el clon hasta 3 veces (`GF_INTENTOS`, como el `wget -t 3` de los demás), 10 s entre intentos
  (`GF_ESPERA_S`), avisando por stderr; si el tag apunta a otro commit, para al primero. `test-lib-git-fijado`: 28
  casos, 16 rechazos (repositorio de juguete con un tag movido y un `git` falso que falla los N primeros clones).
  `88e26c103` crea la biblioteca ya con los reintentos aunque su mensaje solo hable de estos (las dos piezas se
  aplicaron sin commitear la primera); lo deja dicho `899a55742`.
- **cpp-httplib** (`4b5f51550`): `provisioning/cpp-httplib/{VERSION,COMMIT}` (0.67.0, `7800c3dc…`) y
  `scripts/terceros/cpphttplib_instalar.sh`. Antes, `git clone` de la rama principal, sin tag ni commit. Marca
  `/usr/local/lib/argus-cpp-httplib.commit` con el commit y el sha256 de la `httplib.h` instalada.
  `test-cpphttplib-instalar`: 16 casos, 7 rechazos.
- **etcd-cpp-apiv3** (`8a3bcfb88`): `provisioning/etcd-cpp-apiv3/{VERSION,COMMIT}` (0.15.3, `e31ac4d4…`) y
  `scripts/terceros/etcdcpp_instalar.sh`. Antes, `git checkout v0.15.3` sin comprobar a qué apuntaba, y un fallo de
  `make` no paraba. Para si falla cmake, make o make install. Marca `/usr/local/lib/argus-etcd-cpp-api.commit`.
  `test-etcdcpp-instalar`: 19 casos, 8 rechazos.
- **Atomic Red Team, fuera** (`066c25294`, decisión de Alonso): se clonaba sin commit en el client y nada lo usaba.
  `55328a21a` quita su mención de la cabecera de `lib_git_fijado.sh`.
- **Kuzu** (`63f588fa8`): `provisioning/kuzu/{VERSION,SHA256}` (0.11.3, `e99f9671…`) y
  `scripts/terceros/kuzu_instalar.sh` con `wget`. Fuera el `curl`, la URL y el sha256 escritos en el `Vagrantfile` y la
  rama `PENDIENTE_PINEAR`, que instalaba sin comprobar. Saca `libkuzu.so`, `kuzu.hpp` y `kuzu.h` por nombre exacto
  (antes `kuzu.h` era opcional). Marca `/usr/local/lib/argus-kuzu.sha256` con el SHA256 y el de los tres ficheros.
  `test-kuzu-instalar`: 27 casos, 18 rechazos.
- **CMake y Crypto++, solo de apt** (`7cdad3182`): fuera el instalador de CMake 3.25.0 y el zip de Crypto++ 8.7.0,
  bajados con `wget` sin hash y ejecutados como root. Quedan la comprobación de cmake >= 3.20 y el `apt-get`, que paran
  si fallan.
- **Temurin** (`959173fb2`): `provisioning/temurin/{VERSION,CLAVE}` (`21.0.7.0.0+6-0`, huella
  `3B04D753C9050D9A5D343F39843C48A565F8F04B`) y `scripts/terceros/temurin_instalar.sh` con `repo_oficial` e
  `instalar_fijado` de `lib_apt_oficial.sh`, en hold; borra `/root/.sdkman`. Lo llama `jenkins_instalar.sh`, que toma
  `JAVA_DIR` del paquete; si falla, rc 3 y el lab sigue sin Jenkins (decisión DAY323). Fuera el
  `curl -s https://get.sdkman.io | bash` como root, y `unzip` y `zip`, que solo usaba SDKMAN. `test-temurin-instalar`:
  19 casos, 9 rechazos.
- Todos los tests nuevos van en el EMECAS, detrás de `test-libbpf-instalar`, y cada rechazo falla contra funciones que
  lo aceptan todo.

### Medido DAY335
- **Antes de tocar nada, en el defender y el client**: cmake 3.25.1 de apt en `/usr/bin` y nada en `/usr/local/bin`;
  `libcrypto++-dev` 8.7.0 en `ii` y nada en `/usr/local/include/cryptopp` (las dos ramas de descarga no se ejecutaban);
  `httplib.h` dice 0.67.0; `libetcd-cpp-api.so` en `/usr/local/lib`; Java de SDKMAN Temurin-21.0.7+6; atomic-red-team en
  `a0e3f9bc…` (2026-11-06).
- **Tags ligeros** (una línea en `git ls-remote`, sin `^{}`): cpp-httplib `v0.67.0` → `7800c3dc…` («Release v0.67.0»,
  yhirose, 2026-11-18); etcd-cpp-apiv3 `v0.15.3` → `e31ac4d4…` (Tao He, 2023-07-27); Kuzu `v0.11.3` → `27cba5b9…`.
  Ninguno firmado. Lo instalado de cpp-httplib venía de la rama principal: decía 0.67.0 sin saber de qué commit.
- **Kuzu**: el digest sha256 que GitHub muestra junto a `libkuzu-linux-x86_64.tar.gz` en la release (visto por Alonso
  en el navegador) es `e99f9671…`, el que fijaba el `Vagrantfile`. El tarball (8,09 MB) trae `kuzu.h`, `kuzu.hpp` y
  `libkuzu.so` en su raíz; la versión solo va como cadena dentro de la `.so`.
- **etcd-cpp-apiv3 v0.15.3**: con el build por defecto, la única biblioteca real es `libetcd-cpp-api.so`, sin SOVERSION;
  la versión queda en `lib/cmake/etcd-cpp-api/etcd-cpp-api-config-version.cmake`. **El build no es reproducible bit a
  bit**: tres compilaciones del mismo commit, tres sha256 de la `.so` (dos en el entorno de Claude, `d230cdbc…` en el
  EMECAS). Lo que se contrasta con el mantenedor es el commit; el sha256 de la marca solo sirve para ver si la `.so`
  cambia después.
- **Atomic Red Team**: nada lo usaba (`git grep` sin docs: solo el clon y el `echo` de herramientas; `mitre-start` usa
  nmap, hydra y sqlmap). El clon superficial ocupa 419 MB y cada EMECAS+++ lo volvía a bajar.
- **Temurin**: la huella de la clave de `packages.adoptium.net` es la misma que publica Adoptium en
  `adoptium.net/installation/gpg-verification/` (contrastada por Alonso); con ella, `gpgv` da firma buena al
  `InRelease` de bookworm. El `.deb` de `temurin-21-jdk` (177 MB) deja el JDK en `/usr/lib/jvm/temurin-21-jdk-amd64`,
  depende de `adoptium-ca-certificates` (del mismo repositorio) y su `postinst` registra `java`, `javac`… en
  `update-alternatives` con prioridad 2111. Con otro JDK de igual prioridad ya instalado (el OpenJDK 21 de Ubuntu, en el
  entorno de Claude), `/usr/bin/java` se queda con el que estaba: el empate no lo cambia. En el defender no hay otro.
  Jenkins usa `JAVA_HOME` con la ruta explícita.
- Nada más usaba `unzip` ni `zip` (ONNX Runtime abre el `.nupkg` con el `zipfile` de Python).

### Decisiones de Alonso DAY335
- Jenkins se queda en el lab: sirve para probar que construye los binarios de un futuro entorno y que habla con Vault,
  Ansible, Jinja2 y git.
- Todas las lentes en un mismo EMECAS (PRs apilados).
- Un clon que falla se reintenta: 3 intentos y, si no, para y avisa.
- Atomic Red Team, fuera hasta que empiece RESEARCH-MITRE-ATTACK-RANSOMWARE-001.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza (título arriba). El `Vagrantfile` ya no tiene descargas de
  terceros sin verificar (las de apt van por `lib_apt_oficial.sh`). Queda la **lente pip**: `pip3 install` en el
  `Vagrantfile` sin `--hash` (`ml-training/requirements-ddos-pinned.txt` tiene 8 `==` y ningún `--hash`; `jinja2`,
  `semgrep` y `cryptography` van sin versión). Merece su EMECAS: `semgrep` arrastra muchas dependencias.
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001**: se añade `scripts/install-ml-detector-deps.sh` (baja CMake y ONNX Runtime de
  GitHub; no lo llama nadie).
- **DEBT-REPO-PARCHEADORES-EN-MAIN-001**: se añaden `tools/fix_vagrantfile_day160.py` y `fix_firewall_odr.py` (en la
  raíz), parcheadores viejos que siguen en main.
- **DEBT-TERCEROS-DESCARGA-COMUN-001 — ABIERTA (nueva DAY335, menor)**: los instaladores que bajan un fichero con `wget`
  y su SHA256 (etcd, Kuzu, ONNX Runtime, libsodium) repiten las mismas funciones (versión, fichero de hash, sha256
  portátil, descarga). Llevarlas a una biblioteca, como `lib_git_fijado.sh` para los de git, sin cambiar lo que hacen;
  un PR con su EMECAS.
- **DEBT-LAB-VERSIONES-TERCEROS-001**: cpp-httplib, etcd-cpp-apiv3, Kuzu y Temurin ya están en
  `provisioning/<producto>/`. Subir de versión es otro cambio, con su EMECAS: hay etcd-cpp-apiv3 v0.15.4 (`ba621638…`) y
  Temurin 21 más recientes que la 21.0.7 (abril de 2025); Kuzu no tendrá más (archivado).

### Lecciones DAY335
- En una pila de PRs, mergear uno cuya base no es main no lo lleva a main: o se borra la rama al mergear (GitHub pasa
  el siguiente a main) o se cambia la base del siguiente antes de pulsar. Al final, `git diff --stat <commit del
  EMECAS> main` vacío.
- Al aplicar dos piezas seguidas, commitear cada una antes de empezar la siguiente.
- `git grep -e wget -e curl` no ve los `git clone` ni los `pip install`: también son descargas.
- Antes de fijar algo, preguntar quién lo usa: Atomic Red Team no lo usaba nadie, y las descargas de CMake y Crypto++ no
  se ejecutaban. Retirar es más barato que fijar.
- Un build desde fuentes puede no ser reproducible: el sha256 de lo compilado no es una referencia; lo que se contrasta
  es el commit.
- La huella de una clave, por dos canales: la de la clave descargada y la que publica el mantenedor en su web.
- Con dos alternativas de igual prioridad, `update-alternatives` mantiene la que estaba: no suponer a qué apunta
  `/usr/bin/java`; usar la ruta explícita.
- Antes del EMECAS, `git status`: un `curl` lanzado en la raíz del repo dejó `adopt.json` sin trackear.

## DAY336 — lente pip (A): jinja2 y cryptography de Debian; apt-get update de los repositorios oficiales con reintentos [PYTHON-APT-D336] [APT-REINTENTO-D336]

### Hecho DAY336
- **Inventario de la lente pip**, medido en el defender (lab de DAY335): 67 paquetes de pip. 9 del entorno ML (los 8
  de `requirements-ddos-pinned.txt` y `narwhals` 2.29.0, que pide scikit-learn 1.9.0 y no está fijado); pyarrow 26.0.1
  en `/home/vagrant/.local` (lo instala `parquet-convert` con `pip3 install --upgrade pyarrow`, en cada EMECAS, como
  `vagrant`); 57 de semgrep 1.186.0 (mcp, uvicorn, starlette, httpx, pydantic, diez de opentelemetry…). jinja2 3.1.2 y
  cryptography 38.0.4 salen de apt: sus `pip3 install` no bajaban nada. Script de medida: `medir_pip_d336.sh`.
- **PR A, `terceros/d336-python-apt`** (`d96372349`): fuera `pip3 install jinja2` y `pip3 install cryptography`;
  `python3-jinja2` y `python3-cryptography` en el `apt-get` de Python, de la fecha fijada.
  `scripts/terceros/python_apt.sh` comprueba que los dos `import` resuelven a `/usr/lib/python3/dist-packages`, en la
  provisión y en `vault-enterprise-bootstrap` (que ya no instala nada). `test-python-apt` en el Mac: 17 casos, 10
  rechazos contra funciones que lo aceptan todo; contra el `Vagrantfile` de antes, 3 fallos.
- **PR B′, `terceros/d336-apt-reintento`**, apilado sobre el A (DEBT-APT-OFICIAL-UPDATE-SIN-REINTENTO-001):
  `actualizar_indices` en `lib_apt_oficial.sh` hace `apt-get update -qq --error-on=any` con las esperas de
  `provisioning/apt-oficial/ESPERAS_S` (30 60: 3 intentos; ausente o mal formado, 30 60 con aviso). `instalar_fijado`
  comprueba antes con `ao_version_visible` (`apt-cache madison`) que la versión fijada está en los índices. La usan
  falco, zeek, wazuh-agente, vault, arrow, temurin, jenkins y dos bloques del `Vagrantfile` (`dist/vendor` de Falco y
  wazuh-manager), que antes no comprobaban ni el código de salida. `test-apt-oficial-reintento`: 34 casos, 10 rechazos
  contra las funciones de antes (`apt-get update -qq` a secas); contra el árbol de antes, 30 fallos.
- **EMECAS+++ production desde cero de A y B′ apilados**: **VERDE en 4h27m**
  (`logs/lab/emecas/emecas_20261124_190219.log`). Antes, cuatro corridas en rojo, ninguna por el PR:
  `emecas_20261124_074510.log` (paso 35, test-firewall-e2e: el caso A8 de `test_protegidos_antispoof_root`),
  `emecas_20261124_135805.log` (paso 3, anfitrion-recursos: carga 21,69 recién destruido el lab) y
  `emecas_20261124_140644.log` y `emecas_20261124_153352.log` (paso 6, provisión: `download.falco.org` dio 503 a
  control-1). En las cinco, las cuatro líneas `[PYTHON-APT] ✅`.
- **Fuera del repo**: Orca (stablyai, IDE de agentes), Codex de OpenAI y opencode, borrados del Mac. Orca tenía un
  servicio en launchd (`com.stablyai.orca.terminal…`) con dos shells abiertos, uno con `opencode` dentro; no dejó
  worktrees, ramas ni hooks en el repo. Pendiente de Alonso: revocar las sesiones y claves en OpenAI y en el proveedor
  de opencode.

### Medido DAY336
- **pyarrow**: la 26.0.1 (PyPI, 3-nov-2026) es la que pasó el EMECAS verde de DAY335: `RECORD` del 23-nov 09:57 UTC y
  `ROUNDTRIP PASSED` con 150 307 filas del firewall. Solo la usan `generate_parquet.py` y `validate_roundtrip.py` (las
  dos puntas, Python); el wheel trae su libarrow, ajena a la Arrow C++ 24.0.0 del pipeline. Wheel
  `pyarrow-26.0.1-cp311-cp311-manylinux_2_28_x86_64.whl`, sha256 según PyPI `39cb0f2418282c24bea6ceda77b03e5a8f0a5766b63a8bf194d4e2a2c423548c`.
- pandas 3.0.5 no pide `tzdata` (no está instalado). `urllib3` 2.8.0 y `protobuf` 6.33.6 vienen de pip (semgrep) y
  van antes que los de apt en `sys.path`; sin medir a qué resuelve el `requests` de apt.
- **El A8 de antispoof es intermitente**: 1 fallo en 36 logs del EMECAS (el de hoy); repetido 5 veces seguidas, 5
  verdes. El CHECK de la línea 158 junta dos condiciones y no dice cuál falla.
- **Falco**: solo lo instalan defender y control-1/2/3. `download.falco.org` falló en las tres corridas que llegaron a
  la provisión: 504 en control-3 a las 07:45 (IP `3.67.33.93`, después de instalar, en un `update` que salió con 0 y
  nadie vio) y 503 en control-1 a las 14:06 y a las 15:33 (IP `3.77.103.135`). No falla siempre en la misma petición:
  servidor intermitente, no un límite por número de peticiones.
- **apt 2.6.2** (control-1, con `download.falco.org` llevado a `127.0.0.1:9` solo en la línea de comandos): sin opción,
  `W: Failed to fetch` y rc 0; con `--error-on=any`, `E: Failed to fetch` y rc 100. En el defender, un `update` normal
  con la opción da rc 0.
- Recién destruidas las 8 VMs, la carga a 5 min del Mac llega a 21,69 y tarda unos 8 min en bajar de 6: el EMECAS
  destruye en el paso 1 y mide en el paso 3, así que con el lab encendido conviene destruirlo antes y esperar.
- `dist/vendor/falco_<V>_amd64.deb` ya es una caché (ADR-030), pero su `CHECKSUMS` se regenera con el `sha256sum` de lo
  bajado: referencia circular.

### Decisiones de Alonso DAY336
- semgrep sale de la provisión base a un target opcional que lo instala en un venv con su lock de hashes (lo usa solo
  `make audit`, que no está en el EMECAS).
- pyarrow 26.0.1, fijada con su hash; la instala la provisión y `parquet-convert` solo comprueba.
- B′ (reintento) antes que la caché. La caché de descargas, **opcional** (apagada por defecto). En producción habrá
  siempre un repositorio cacheado en la intranet, para no abrir más puertos a internet de los necesarios.
- Fuera Orca, Codex y opencode del Mac. El merge de A y B′ a main, lo primero de DAY337.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. La lente pip, partida: **A** hecho (jinja2, cryptography).
  Quedan **B** entorno ML (`narwhals==2.29.0` y `--hash` en los 9, con `--require-hashes --no-deps` y `pip3 check`;
  hashes de `pip3 download` en el defender contrastados con PyPI; el test, también con el sha `56f0c5ae` del `.hpp`,
  que hoy no comprueba nadie), **C** pyarrow 26.0.1 (hash de arriba, a la provisión, como root) y **D** semgrep (venv
  opcional; quitarlo de la base deja de tapar urllib3 y protobuf de apt: medirlo después).
- **DEBT-APT-OFICIAL-UPDATE-SIN-REINTENTO-001 — nueva y hecha DAY336** (B′; en main por el #195, DAY337: el #193
  se mergeó en la rama de A).
- **DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001 — ABIERTA (nueva DAY336, menor)**: los `apt-get update -qq` contra el
  Debian fijado del `Vagrantfile` (unos cinco: toolchain de adapters, herramientas de red, unbound, Suricata, Zeek)
  tampoco comprueban nada; con `actualizar_indices`.
- **DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 — ABIERTA (nueva DAY336)**: A8 de `test_protegidos_antispoof_root`
  (línea 158, modo descarta). Primero partir el CHECK en dos para saber qué condición falla; hipótesis sin medir: los
  300 ms de `usleep` o el `DROP` de raw aún no aplicado.
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 — ABIERTA (nueva DAY336; Falco hecho DAY341, #207, encendida por decisión de
  Alonso DAY341; el agente de Wazuh, DAY342, #209; ver DAY341 y DAY342)**: bajar cada artefacto una vez y copiarlo a las VMs
  que lo usan (Falco en 4, wazuh-agent en varias, etcd en 3). Opcional, apagada por defecto, encendida desde el JSON del
  lab. La autoridad es el hash del repo (`provisioning/<producto>/`), comprobado en cada VM; la caché solo transporta.
  Los de apt, con `apt-get download` en la primera VM y `apt-get install ./<deb>` en las demás. Partir de
  `dist/vendor/` y dejar de regenerar su `CHECKSUMS`. Por producto, empezando por Falco. El mismo mecanismo apuntará
  en producción al repositorio de la intranet.
- **DEBT-EMECAS-ESPERA-ANFITRION-001**: se añade lo medido hoy (destruir y medir enseguida da 21,69).

### Lecciones DAY336
- Un `pip install` sin `--upgrade` da por bueno lo de apt y no baja nada: antes de fijar, ver a qué fichero resuelve
  el `import`.
- `--require-hashes` pide el cierre entero: medir el árbol (`pip3 show`, `Requires:`), no solo las versiones; así salió
  `narwhals`.
- `vagrant ssh -c` corre como `vagrant`: un `pip install` sin root acaba en `~/.local`.
- `apt-get update` sale con 0 con un repositorio caído: `--error-on=any`.
- Un servidor intermitente no deja patrón: contar en los logs por VM y corrida antes de construir hipótesis (la del
  límite por número de peticiones no se sostuvo).
- Tras destruir el lab, esperar a que baje la carga antes de lanzar el EMECAS.
- Un programa que da a un agente el teclado de tus terminales es un shell remoto: inventario (procesos, launchd,
  `~/Library`, llavero, repo) y fuera. Al mover a la Papelera varias rutas que acaban igual, un destino por ruta.

## DAY337 — merge de A y B′; lente pip B: validate_roundtrip.py sin numpy y el entorno de entrenamiento ML a un venv opcional con hashes [PARQUET-SIN-NUMPY-D337] [ML-ENTRENO-D337]

### Hecho DAY337
- **Merge de DAY336**: A entró por el **#192** (`fb2d636ee`). El **#193** (B′) se mergeó con su base de partida,
  `terceros/d336-python-apt` (`67447f2ba`), y no llegó a main; B′ entró por el **#195** (`f1a902246`), el mismo
  `b9e19ed17`, sin EMECAS nuevo: `git diff --stat b9e19ed17 main` solo dio los dos ficheros de docs del **#194**
  (`159d6987c`). DEBT-APT-OFICIAL-UPDATE-SIN-REINTENTO-001 queda cerrada en main por el #195.
- **#196, `terceros/d337-parquet-sin-numpy`** (`797f5547d`, merge `b2b0ab384`): la comprobación de `timestamp_utc_ns`
  en todas las filas pasa a `scripts/parquet/filas_ts.py` (`fallos_ts`: nulos, `< TS_MIN_NS`, del futuro, no múltiplo
  de 1 ms), solo con `pyarrow.compute`, lineal; `validate_roundtrip.py` la usa y ya no importa numpy. Mismos mensajes
  que la función de antes: 0 diferencias en 20000 columnas aleatorias (nulos, varios trozos, negativos, extremos de
  int64, valores en el límite); el validador entero, igual con un Parquet bueno (`ROUNDTRIP PASSED`) y con uno malo (los
  mismos 3 `FAIL`). `scripts/parquet/test_filas_ts.py`, en el defender con numpy bloqueado
  (`sys.modules['numpy'] = None`): 15 casos, 9 rechazos contra una función que lo acepta todo; contra el validador de
  antes, 2 fallos. En `make test-parquet`, antes del roundtrip.
- **#198, `terceros/d337-ml-entreno`** (`59a8d32bd`, merge `e0b36abf2`): el entorno de entrenamiento ML sale de la
  provisión base. `provisioning/ml-entreno/requirements.txt`: el cierre entero, 10 paquetes, cada uno con el sha256 de
  su wheel cp311 (los 8 de `requirements-ddos-pinned.txt`, más narwhals 2.29.0 y six 1.17.0).
  `scripts/terceros/ml_entreno_instalar.sh`: como root, venv `/opt/argus/ml-entreno`, `--require-hashes --no-deps
  --only-binary=:all:`, `pip check` y `pip freeze` exactamente igual al lock; si ya lo es, no baja nada. `make
  ml-entreno`, opcional y fuera del EMECAS. Fuera del `Vagrantfile` el `pip3 install -r requirements-ddos-pinned.txt` y
  fuera el fichero. `test-ml-entreno` en el Mac (35 casos, 23 rechazos contra funciones que lo aceptan todo; contra el
  `Vagrantfile` de antes, 1 fallo), en el EMECAS tras `test-apt-oficial-reintento`. El **#197** se mergeó con su base de
  partida, `terceros/d337-parquet-sin-numpy` (`c52f487a1`), y no llegó a main: tercera vez (DAY335, #193, #197); el
  #198 lleva el mismo `59a8d32bd`, y `git diff --stat 59a8d32bd main` sale vacío.
- **EMECAS+++ production desde cero de #196 y #198 apilados**: **VERDE en 5h08m**
  (`logs/lab/emecas/emecas_20261125_094402.log`). `✅ test-parquet-filas`, `ROUNDTRIP PASSED` y `✅ test-ml-entreno`.

### Medido DAY337
- **Quién usa el entorno ML**: de los 28 `.py` que nombra el Makefile, solo `validate_roundtrip.py` importa algo de él
  (numpy). 40 `.py` importan pandas, sklearn, scipy, joblib, dateutil, pytz o narwhals: ninguno lo llama el Makefile,
  el `Vagrantfile`, un `.sh` o un `.yml` (solo los nombra, para renombrarlos, `scripts/cleanup_scripts.sh`, que no llama
  nadie); los que se llaman entre sí son de análisis o entrenamiento. El sha `56f0c5ae` (`.hpp` v1) y `ddos-regen` se
  borraron DAY306: ya no hay nada que comprobar con él.
- **La v2 de DDoS**: cabecera de `ddos_v2_forest_inline.hpp`: `sklearn 1.9.0; random_state 42; K de entrenamiento 3;
  2026-10-10T04:20:04Z` (consolidado `f3d6b261…`, `logs/lab/day292/`, fuera del repo). Del resto de versiones no quedó
  registro.
- **pyarrow 26.0.1 sin numpy**: `requires_dist` vacío en PyPI; en un venv sin numpy, `import pyarrow` y
  `pyarrow.compute` funcionan y `to_numpy()` da `ImportError`; el validador de antes, `ModuleNotFoundError`.
- **Los 10 sha256 del lock**, iguales por tres caminos: `pip download` en el defender, `pip download` fuera del lab y
  la API JSON de PyPI.
- **El defender (lab de DAY336)**: Python 3.11.2; las 8 versiones fijadas y narwhals ya en la 2.29.0 (la última, sin
  fijar); six 1.16.0 de apt (`/usr/lib/python3/dist-packages`); numpy de pip (`/usr/local`); `python3-venv` instalado
  (está en el `apt-get` de Python del `Vagrantfile`). `make ml-entreno` en ese lab: los 10 instalados (8 desde la caché
  de pip de root, pytz y six bajados), `No broken requirements found`; la segunda y la tercera, sin descargas; sklearn
  1.9.0, pandas 3.0.5, scipy 1.17.1, pip 23.0.1.
- **El defender recién provisionado (tras el EMECAS)**: `import numpy` da `ModuleNotFoundError`; de numpy,
  scikit-learn, pandas, scipy, joblib, threadpoolctl, narwhals y pyarrow, `pip3 list` solo muestra pyarrow 26.0.1;
  `/opt/argus/ml-entreno` no existe.
- **Los 41 min de más del EMECAS frente a DAY336 son de red**: vagrant-up 44m20s (+17m25s) y vagrant-provision 56m23s
  (+13m20s). Suma de los `Fetched … in …` de apt por paso: los mismos 1318,4 MB en vagrant-up, en 1143 s frente a 251 s,
  y 2429,1 MB en vagrant-provision, en 1188 s frente a 420 s (+1660 s, unos 28 min). Todas las VMs, más lentas (control-2,
  317 s frente a 40 s en vagrant-up). 0 reintentos de `apt-get update` en las dos corridas. El resto, unos 10 min
  repartidos entre los pasos de las VMs.

### Decisiones de Alonso DAY337
- Lente pip B como **B2**: el entorno de entrenamiento ML fuera de la base, a un target opcional con venv y lock de
  hashes (como D, semgrep); en un venv, no en el Python del sistema.
- `validate_roundtrip.py` sin numpy: «eliminar superficie de contacto innecesaria; menos a verificar».
- DEBT-DDOS-V2-PINNED-ENV-001, cerrada con lo medido (solo la versión de sklearn).
- La frase del README sobre terceros (línea 87: «All third-party software…»), se corrige en un PR de README al cerrar
  la lente pip.
- Pilas de PRs: el segundo se abre cuando el primero ya está en main, contra main.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. Lente pip: **A** (#192) y **B** (#196 y #198) hechos.
  Quedan **C** pyarrow 26.0.1 y **D** semgrep.
- **DEBT-DDOS-V2-PINNED-ENV-001 — CERRADA DAY337 (#198)**.
- **DEBT-APT-OFICIAL-UPDATE-SIN-REINTENTO-001 — CERRADA DAY337 (#195)**.
- **DEBT-EMECAS-RESUMEN-APT-001 — ABIERTA (nueva DAY337, menor)**: que `resumen.md` muestre, al lado de cada paso, la
  suma de los `Fetched <MB> in <tiempo>` de apt (MB y segundos), para que una corrida lenta por la red se explique
  sola.
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: se añade lo medido hoy (28 min de apt más lento en una corrida).

### Lecciones DAY337
- **Pilas de PRs**: tres veces se ha mergeado un PR con base distinta de main (DAY335, #193, #197); avisar de cambiar
  la base antes de pulsar no basta. El EMECAS se corre sobre la punta de la pila; el segundo PR se abre después del
  merge del primero, ya contra main.
- **Ningún número sin su medida**: Claude dio el sha256 de un script como calculado sin haberlo calculado. El script
  llegó entero; el número era inventado. Todo sha256 o cifra que se presente como medida sale de una herramienta
  ejecutada en la sesión, sobre los mismos bytes.
- Antes de quitar algo de la base, buscar quién lo usa por debajo (`to_numpy()`); mejor quitar la dependencia que
  verificarla.
- `sys.modules['x'] = None` en un test prueba que el código no usa `x` aunque siga instalado.
- Un EMECAS lento: sumar los `Fetched` de apt por VM antes de sospechar del PR.
- En zsh, nada de `<…>` en un comando: lo toma por redirección.

## DAY338 — lente pip C: pyarrow 26.0.1 con su hash, instalado por la provisión [PYARROW-D338]

### Hecho DAY338
- **Ramas**: borradas en GitHub las ya mergeadas `terceros/d336-python-apt`, `terceros/d336-apt-reintento`,
  `terceros/d337-parquet-sin-numpy`, `terceros/d337-ml-entreno` y `docs/d333` a `docs/d337`; antes, comprobado que los
  merges #193 (`67447f2b`) y #197 (`c52f487a`), que solo estaban en dos de ellas, tienen sus dos padres en main y el
  árbol de su segundo padre (no añaden nada). Borrada `fix/lab-terceros-vault`, en local y en GitHub: sus dos commits
  sin subir (`bee01c358`, `2ea109691`, lente Arrow de DAY333) ya estaban en main; la única línea distinta de
  `arrow_instalar.sh` era `apt-get update -qq` frente al `actualizar_indices` del B′ de DAY336 (`b9e19ed1`): main iba
  por delante. Archivo: `archivo/parcheadores-d337` (`d9b56e107`, DAY337) y `archivo/parcheadores-d338` (`f763eebed`).
- **Los parcheadores de DAY336 se perdieron**: estaban en `/tmp` del Mac y no sobrevivieron a un reinicio; no hay
  `archivo/parcheadores-d336`. Su código está en main (#192, #195, #194).
- **#200, `terceros/d338-pyarrow`** (`d56e09eaf`, merge `36e1b6d3a`): `provisioning/pyarrow/requirements.txt`, una
  línea, `pyarrow==26.0.1` con el sha256 de su wheel. `scripts/terceros/pyarrow_instalar.sh`: como root en la
  provisión del defender (tras ONNX Runtime), `pip3 install --require-hashes --no-deps --only-binary=:all:
  --break-system-packages` en `/usr/local`; si el import ya da esa versión desde ahí, no baja nada. Con `--comprobar`
  (como `vagrant`, lo que hace ahora `make parquet-convert`) solo comprueba versión y origen: una copia en `~/.local`
  taparía a la de la provisión, y sale con 1 diciendo cómo quitarla. Antes, `parquet-convert` hacía `pip3 install
  --upgrade pyarrow` como `vagrant` en cada corrida: la última de PyPI, sin versión ni hash, en `~vagrant/.local`.
  `test-pyarrow-instalar` en el Mac (42 casos, 27 rechazos contra funciones que lo aceptan todo; `python3`, `pip3` e
  `id` de juguete; contra el `Makefile` y el `Vagrantfile` de antes, 3 fallos; también con mawk), en el EMECAS tras
  `test-ml-entreno`. En la copia de Claude, antes de entregarlo, el test cazó un fallo del propio script: `pip3 install
  "pyarrow"`, con comillas, se le escapaba a `pya_sin_pip`.
- **EMECAS+++ production desde cero del #200**: **VERDE en 4h09m** (`logs/lab/emecas/emecas_20261126_084111.log`).
  `git diff --stat d56e09eaf main`, vacío.

### Medido DAY338
- **El cierre de pyarrow 26.0.1 es solo pyarrow**: `Requires-Dist` vacío en el METADATA del wheel y `requires_dist`
  null en la API JSON de PyPI; `Requires-Python: >=3.11`.
- **El sha256 del wheel** `pyarrow-26.0.1-cp311-cp311-manylinux_2_28_x86_64.whl` (55016622 bytes), igual por `pip
  download` y en la API JSON de PyPI: `39cb0f2418282c24bea6ceda77b03e5a8f0a5766b63a8bf194d4e2a2c423548c`, el de DAY336.
- **Dónde instala pip como root en el defender**: en el log del EMECAS, `[PYARROW] ✅ pyarrow 26.0.1
  /usr/local/lib/python3.11/dist-packages/pyarrow/__init__.py`, en la provisión (línea 8312) y en `parquet-convert`
  (línea 17359). Era una predicción sin medir hasta esta corrida.
- **Sin medir**: por qué el EMECAS fue 59 min más corto que el de DAY337 (no se sumaron los `Fetched` de apt;
  DEBT-EMECAS-RESUMEN-APT-001).

### Decisiones de Alonso (final de DAY337)
- **Orden de las cabezas**: la siguiente, **ransomware**: su ruta llena la ventana que lee DDoS (es cableado:
  `ring_consumer.cpp`, `set_aggregator(ransomware_processor_->get_aggregator())`), y en la literatura el DDoS suele
  acompañar al ransomware; se mide que DDoS v2 y ransomware funcionan bien a la par. Después, antes la que comparta
  ruta y features con las ya hechas.
- **Inventario por cabeza justo antes de empezar ransomware**: qué features consume cada una, de dónde sale cada una y
  con qué ventana; del código de ese día.
- La cabeza ransomware actual no es válida; se trabajará cuando toque, paso a paso.
- `is_external_ip` y el orden de bytes, «tiene que entrar pronto, no se puede perder»: deuda nueva abajo.
- Uno o varios ml-detector, o repartir el tráfico por hardware (RSS, flow steering): se decide con la medida de CPU
  por etapa, cuando existan las cabezas v2. El hardware real, si algún día hay fondos de investigación.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. Lente pip: **A**, **B** y **C** (#200) hechas. Queda **D**
  semgrep.
- **DEBT-SNIFFER-IS-EXTERNAL-IP-BYTE-ORDER-001 — ABIERTA (nueva DAY338; hasta hoy no estaba en el BACKLOG)**:
  `TimeWindowAggregator::is_external_ip` (`sniffer/src/userspace/time_window_aggregator.cpp:392`) compara la IP como un
  entero con el primer octeto en los bits altos (`(ip & 0xFF000000) == 0x0A000000` para 10/8, `0xAC100000` para
  172.16/12…); el comentario dice «Convert to host byte order if needed (assuming network byte order)», pero no
  convierte nada. La usan `fast_detector.cpp:40` y `ransomware_feature_processor.cpp:97`, con `dst_ip` del evento. Si
  `dst_ip` llega con el otro orden, cada IP interna cuenta como externa, o al revés, en el fast path y en la ruta de
  ransomware. Nunca se ha medido. Primero medir, con un evento real del sniffer, con qué orden llega `evt.dst_ip` (misma
  familia que DEBT-SNIFFER-IP-BYTE-ORDER-001); el arreglo, si hace falta, en su PR con su EMECAS, antes de la cabeza
  ransomware.

### Lecciones DAY338
- **`/tmp` del Mac no es archivo**: se vacía al reiniciar; ahí se perdieron los parcheadores de DAY336. Todo
  parcheador, también los de documentación, a `scripts/etcd_ha/` (sin trackear) y se ejecuta desde ahí, hasta su rama
  de archivo.
- **Un parcheador que lleva ficheros enteros dentro** (líneas de miles de caracteres) no se pega en zsh con
  `cat <<'EOF'`: se entrega como fichero y Alonso comprueba su sha256 en el Mac antes de ejecutarlo.
- **Lo que una medida no ha medido, se dice como predicción**, y el EMECAS lo convierte en medida (pip como root en
  `/usr/local`, línea 8312).
- Antes de borrar una rama con commits propios, comprobar con `git merge-base --is-ancestor` que están en main; un
  `git diff` no vacío puede ser main por delante.

## DAY339 — `is_external_ip`: el orden de bytes medido en el bronce; multicast y broadcast, no externos [EXTIP-ORDEN-D339] [EXTIP-MULTICAST-D339]

### Hecho DAY339
- **#202, `fix/d339-is-external-ip-orden`** (`931fec97`, merge `7a9f43f5`): sin cambio de lógica. El comentario de
  `TimeWindowAggregator::is_external_ip` («assuming network byte order») se cambia por el contrato medido (orden
  numérico de host, el de `sniffer.bpf.c`). Test nuevo `sniffer/tests/test_is_external_ip.cpp`, registrado en
  `sniffer/CMakeLists.txt` tras `test_ip_format`: oráculo externo (los enteros se construyen desde los cuatro octetos
  con la fórmula del eBPF, `sniffer.bpf.c:315`) y control de que el test discrimina el orden (cada caso no capicúa se
  comprueba también con los bytes invertidos y tiene que dar la respuesta contraria). Sin `assert()` (production lleva
  `-DNDEBUG`). En la copia de Claude: 14 casos ok; con `is_external_ip` invirtiendo la IP, 9 fallos.
- **#203, `fix/d339-is-external-ip-multicast`** (`b86f5fd4`, merge `30d6603c`), apilado sobre el #202: `is_external_ip`
  devuelve `false` para `224.0.0.0/4` y `255.255.255.255`. Decisión de Alonso: opción (a), solo lo medido; la clase E
  (`240/4`) y el resto de rangos especiales de IANA siguen como estaban. El test pasa a 22 casos (multicast, broadcast y
  sus bordes); con el código del #202 fallan exactamente los 5 nuevos; con el orden invertido, 13 fallos. Solo usan
  `is_external_ip` el fast path (`fast_detector.cpp`) y la ruta de ransomware (`ransomware_feature_processor.cpp`).
- **Antes del EMECAS, en el defender** (perfil production): `make pipeline-build` y `make test-components` verdes
  (9, 24, 13, 9 y 95 tests, 100 %); `test_is_external_ip`, Passed (test 19 de 24 del sniffer).
- **EMECAS+++ production desde cero sobre la punta de la pila** (`fix/d339-is-external-ip-multicast`): **VERDE en
  4h16m** (`logs/lab/emecas/emecas_20261127_090132.log`, hito 28/28). Primero el #202 contra main y, después, el #203
  abierto ya contra main. `git diff --stat` entre la punta del EMECAS y main, vacío; los tres ficheros de main dan los
  sha256 de llegada de los parcheadores.
- Ramas `fix/d339-*` borradas en local y en GitHub. Archivo: `archivo/parcheadores-d339` (`51780819a`, los dos
  parcheadores; `281947882`, los cuatro scripts de medida).

### Medido DAY339 (bronce `logs/correlation` del Mac: 38 814 ficheros, 42 758 221 filas `argus`)
- **El eBPF escribe `event->dst_ip = ip[16]<<24 | ip[17]<<16 | ip[18]<<8 | ip[19]`** (`sniffer.bpf.c:315`), sin
  cambios desde `f1501b55` (23-sep-2025). La misma referencia `event` de `process_raw_event` va a
  `fast_detector_.ingest` y a `ransomware_processor_->process_packet`, y su copia en `QueuedEvent`, a
  `ip_host_to_buffer` del bronce (`ring_consumer.cpp:1040`). Una IP bien pintada en el bronce es, por tanto, una medida
  del campo que recibe `is_external_ip`.
- **Desde el arreglo de texto de DAY229** (`599f704a`, 24-jul-2026), **ninguna fila real del sniffer con la IP
  invertida**. Filas con fecha de flujo (17-jul a 26-nov): 39 430 272 a `192.168.x.x`, 0 con el lab al revés
  (`x.x.168.192`).
- **Las invertidas**: 12 476 a `255.56.168.192` (`192.168.56.255` al revés) y 44 388 a `251.0.0.224` (`224.0.0.251` al
  revés), en 3521 y 3395 ficheros modificados del 7-jun al 20-jul-2026 (`archive-pre-neris/` incluido), todos
  anteriores al 24-jul. En las muestras, también `src_ip` invertida (`1.56.168.192`, el anfitrión host-only), puertos
  57621 y 5353, `node_id` `cpp_sniffer_v33_day12`; `flow_start_sec` con valores de unos miles (segundos desde el
  arranque, no fechas). Lo que salía invertido era el texto, no el campo: `is_external_ip` siempre ha recibido el orden
  que espera.
- **Una fila sintética en el bronce real del lab**: `logs/correlation/argus-2026-09-04-062100.csv.tmp`, línea 98,
  `event_id` `synthetic-97`, `node_id` `synth-node-00`, `dst_ip` `251.0.85.146`. No es del sniffer; no se ha medido qué
  la escribió.
- **Multicast contado como externo** (antes del #203): 111 259 filas `argus` a `224.0.x.x`, de 913 987 que
  `is_external_ip` daba por externas.

### Deudas
- **DEBT-SNIFFER-IS-EXTERNAL-IP-BYTE-ORDER-001 — CERRADA DAY339** (#202): medida en el bronce; no hacía falta
  arreglo de lógica; comentario corregido y `test_is_external_ip`.
- **DEBT-SNIFFER-IS-EXTERNAL-IP-MULTICAST-001 — nueva y CERRADA DAY339** (#203): multicast y broadcast limitado, no
  externos. Cambia `new_external_ips_30s` en tráfico con multicast; la cabeza ransomware v2 se entrenará ya con esta
  definición (la v1 es inerte, DEBT-RANSOMWARE-ML-HEAD-INERT-001).
- **DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 — ABIERTA (nueva DAY339; aviso de datos)**: el bronce de
  `logs/correlation` modificado antes del 24-jul-2026 tiene `src_ip`/`dst_ip` invertidas en el texto en parte de sus
  filas. Todo uso de esos ficheros para entrenar, comparar o reproducir resultados tiene que saberlo; decidir si se
  marcan, se apartan o se reescriben (nunca en silencio).
- **DEBT-BRONCE-SINTETICO-EN-LAB-001 — ABIERTA (nueva DAY339)**: medir qué generador escribe filas `synthetic-*` /
  `synth-node-*` en `/vagrant/logs/correlation` (el bronce real del lab) y por qué queda un `.csv.tmp`; los datos de
  prueba, fuera del directorio del bronce real.
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: sin cambios; queda la lente pip **D** (semgrep).

### Lecciones DAY339
- **Un criterio de «sospechoso» ancho da cifras sin significado**: «privada si se lee al revés» contaba toda IP externa
  acabada en `.10` o `.127` (13 807 filas). Antes de contar, calcular lo que daría el azar.
- **`sort | head` con `pipefail` sale con 141** (SIGPIPE): `sed -n '1,Np'` lee hasta el final.
- **Agrupar por `int(x/86400)` mete en el «día 0» lo vacío, lo negativo y los segundos desde el arranque**: mirar el
  valor tal cual antes de agrupar (la v2 y la v3 se contradecían por eso). La fecha de modificación de los ficheros
  fecha lo que la columna no puede.
- **Un parcheador que sustituye un fichero conserva su modo** (`os.replace` dejaba en `100644` el
  `time_window_aggregator.cpp`, que está en `100755`): `git diff --summary` vacío antes del `git add`.
- **Probar en el defender antes del EMECAS** (`make pipeline-build`, `make test-components`): el CMake entero, con
  el compilador y los flags de production; si algo falla, no se pierde una corrida de 4 h.
- **`gh pr create` sin `--title` entra en modo interactivo**, y «Continue in browser» no crea nada. La rama tiene que
  estar en GitHub antes: «Head ref must be a branch» es que falta el push.
- **En este Mac, un fichero descargado con el mismo nombre sustituye al anterior en Descargas** (no hay `(1)`):
  comprobar el nombre con `shasum`, no suponerlo.

## DAY340 — semgrep en su venv con lock de hashes (lente pip D); inventario de lo que aún baja sin verificar [SEMGREP-D340]

### Hecho DAY340
- **#205, `fix/d340-semgrep-venv`** (`94ca3f83`, `ac8ce134`, `be637966`; merge `e7849156`): semgrep sale de la
  provisión base. `provisioning/semgrep/requirements.txt` fija semgrep 1.187.0 y su cierre entero, extras incluidos: 67
  wheels cp311 con su sha256. `scripts/terceros/semgrep_instalar.sh` lo instala como root en el venv
  `/opt/argus/semgrep` con `--require-hashes --no-deps --only-binary=:all:` y comprueba `pip check`, que `pip freeze` es
  exactamente el lock y que la primera línea de `semgrep --version` es la del lock; si ya lo es, no baja nada.
  `contrib/audit/audit.mk`: `SEMGREP_VENV := /opt/argus/semgrep`, target `audit-semgrep` (opcional, fuera del EMECAS) y
  `$(SEMGREP_VENV)/bin/semgrep` en `audit-tools` y en los dos `semgrep scan` de `audit-taint`. `Vagrantfile`: fuera el
  bloque `pip3 install semgrep --break-system-packages`. Test `test-semgrep-instalar` (Mac, sin VMs ni red), paso nuevo
  del EMECAS tras `test-pyarrow-instalar`: 46 casos; los 27 de rechazo fallan contra funciones que lo aceptan todo; antes
  del parcheador fallaban exactamente los 4 de estructura; también con `mawk` 1.3.4.
- **Hashes por tres caminos**: `pip download --only-binary=:all: semgrep==1.187.0` en el defender (venv desechable en
  `/tmp`, 67 wheels), el mismo fuera del lab (67) y la API JSON de PyPI: 67 de 67 iguales. Los dos `pip download` solo
  difieren en el fichero de cryptography 50.0.2 (`manylinux_2_34` en el defender, `manylinux2014` fuera); los dos
  coinciden con PyPI. El lock lleva el del defender, el que elige su pip.
- **En el defender, antes del EMECAS**: `make audit-semgrep` instaló las 67 wheels, `pip check` limpio («No broken
  requirements found»), semgrep 1.187.0; la segunda pasada no bajó nada; `make audit-tools` verde con el venv; `semgrep
  scan --metrics off --config contrib/audit/argus-taint.yml` sobre `firewall-acl-agent/src/core/autonomy_reactor.cpp`:
  2 reglas, 1 fichero, 0 hallazgos.
- **EMECAS+++ production desde cero sobre `be637966`**: la primera corrida (`emecas_20261128_080529.log`) cayó a las
  2h06m en `test-firewall-e2e` (paso 39): `FALLA linea 158` de `test_protegidos_antispoof_root`, 15/16 comprobaciones
  (el A8 intermitente, ver Deudas); `test-semgrep-instalar` había pasado (3 s). La segunda, **VERDE en 4h41m**
  (`emecas_20261128_103851.log`, hito 28/28); el A8, 16/16. `git diff --stat be637966 main` tras el merge, vacío.
- Rama `fix/d340-semgrep-venv` borrada en local y en GitHub (`git merge-base --is-ancestor be637966 main` antes).

### Medido DAY340
- **El cierre de semgrep en el Python del sistema del defender** (lab del EMECAS de DAY339, antes del #205): 63
  paquetes con la raíz; 57 de pip en `/usr/local/lib/python3.11/dist-packages` (la cifra de DAY336) y 6 de apt en
  `/usr/lib/python3/dist-packages`: colorama 0.4.6, idna 3.3, mdurl 0.1.2, packaging 23.0, pygments 2.14.0 y requests
  2.28.1. El recorrido (`semgrep_cierre_d340.py`, en el archivo) no seguía los extras: `mcp` pide `pyjwt[crypto]`, que
  trae cryptography (en el defender, de apt). El cierre real lo da `pip download`: 67 wheels, que añaden cffi 2.1.1,
  charset-normalizer 3.5.3, cryptography 50.0.2 y pycparser 3.12, y traen sus propias idna 3.20, packaging 26.4,
  pygments 2.21.0 y requests 2.34.2.
- **La versión instalada era 1.187.0, no la 1.186.0 de DAY336**: el `pip install semgrep` sin versión bajaba la última
  de PyPI en cada VM nueva (1.187.0 es del 24-nov-2026); dos EMECAS no probaban el mismo código.
- **urllib3 y protobuf**: el `import` resolvía a urllib3 2.8.0 y protobuf 6.33.6 en `/usr/local`. urllib3 tapaba al
  `python3-urllib3` 1.26.12-1+deb12u4 de apt, del que depende (instalado) `python3-requests`, del que dependen a su vez
  python3-dnspython, python3-reportbug, python3-winrm, python3-requests-toolbelt, python3-requests-ntlm,
  python3-requests-kerberos y python3-libcloud. **protobuf no está en apt** (`dpkg-query`: no existe
  `python3-protobuf`): solo existía porque lo traía semgrep. En el repo, nada carga en el Python del sistema un paquete
  que solo traiga semgrep: `protobuf/network_security_pb2.py` es lo único con `google.protobuf` y nadie lo importa
  (`protobuf/generate.sh` solo cuenta sus líneas); cryptography y requests llegan de apt.
- **Después del #205, en el lab del EMECAS verde**: en `/usr/local/lib/python3.11/dist-packages`, solo pyarrow 26.0.1;
  semgrep, fuera del PATH; `/opt/argus/semgrep` no existe (es opcional); urllib3 1.26.12 y requests 2.28.1 de
  `/usr/lib/python3/dist-packages`; `import google.protobuf`, `ModuleNotFoundError`; «Instalando semgrep», 0 veces en el
  log.
- **Dependabot** (`gh api …/dependabot/alerts`, 8 abiertas, todas creadas el 28-nov-2026 y todas sobre
  `provisioning/semgrep/requirements.txt`): mcp 1.29.0, 5 (1 high y 4 medium; parcheada en 1.30.0); opentelemetry-api
  1.37.0, 2 medium (parcheadas en 1.45.1 y 1.45.2); wcmatch 8.5.2, 1 medium (parcheada en 11.2). No se arreglan en el
  lock: semgrep 1.187.0, la última en PyPI, declara `mcp==1.29.0`, `opentelemetry-api~=1.37.0` y `wcmatch~=8.3`. Las
  mismas versiones estaban antes del #205 en `/usr/local` de cada VM; ahora, solo en el venv opcional, que nadie
  instala si no se pide.
- **Inventario de lo que se sigue bajando sin verificar** (en la copia de Claude, main `e7849156`; `git grep` de
  `wget`/`curl`, `git clone`, `pip install`, repositorios apt y `suricata-update`, más `box_*` en el `Vagrantfile`):
  - en lo que corre el lab: **`suricata-update`** (`Vagrantfile:1238`) baja las reglas ET Open en cada provisión de la VM
    `suricata`, sin versión ni hash; **la caja** `debian/bookworm64` tiene `box_version` (`12.20240905.1`) pero no
    `box_download_checksum`;
  - en `make audit`: las reglas `--config p/c`, del registro de semgrep.dev en cada ejecución, sin hash (y, sin medir,
    las métricas que semgrep envía por defecto con reglas del registro);
  - en scripts que no llama nadie: `scripts/install-ml-detector-deps.sh` (CMake 3.25.0 y ONNX Runtime con `wget`),
    `scripts/vagrant-provision.sh` (docker, docker-compose `latest`, backports y experimental) y
    `setup_zeek_experiment.py` (el repositorio apt de Zeek, con la clave por `curl` sin huella);
  - fuera del lab: `.github/workflows/docs.yml` hace `pip install mkdocs-material` sin versión.
  Y una versión sin fijar con el origen verificado: **Jenkins** (`Vagrantfile:675` → `scripts/jenkins/jenkins_instalar.sh`)
  se instala con `apt-get install jenkins`, la última de pkg.jenkins.io; la clave sí va por huella
  (`provisioning/jenkins/` solo tiene `CLAVE`). El README decía «with a pinned version» también para Jenkins: corregido.
  Lo demás que instala el lab llega verificado: apt de terceros con huella de la clave y versión fijada
  (`lib_apt_oficial.sh`), Debian de `snapshot.debian.org` a la fecha del lab, etcd, Kuzu, ONNX Runtime y libsodium por
  SHA256, SHA512 o minisign, libbpf, cpp-httplib y etcd-cpp-apiv3 por commit, y pyarrow, `ml-entreno` y semgrep por lock
  con hashes. El «Vagrantfile, sin descargas sin verificar» de DAY335 se quedaba corto: aquellos `git grep` no veían
  `suricata-update` ni la caja.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. Lente pip **D** hecha (#205). Sigue ABIERTA con tres lentes
  nuevas (decisión de Alonso DAY340): **E**, las reglas de `suricata-update` (versión y hash, o una copia fijada y
  verificada); **F**, la caja de Vagrant (`box_download_checksum` con el hash que publica Debian para la versión
  fijada); **G**, las reglas `p/c` de `make audit` (una copia fijada en el repo, o fuera, y `--metrics off`). Una lente
  por PR.
- **DEBT-AUDIT-SEMGREP-DEPENDABOT-001 — ABIERTA (nueva DAY340)**: las 8 alertas de Dependabot sobre el lock de semgrep
  (ver Medido). No hay arreglo dentro del lock mientras semgrep fije `mcp==1.29.0`, `opentelemetry-api~=1.37.0` y
  `wcmatch~=8.3`. Vigilar cada versión nueva de semgrep; cuando las suelte, subir el lock con los hashes medidos otra
  vez por los tres caminos y su EMECAS. Si se cierran las alertas en GitHub mientras tanto, lo decide Alonso, y con
  la razón escrita (semgrep solo en el venv opcional de `make audit`; nunca se ejecuta `semgrep mcp`).
- **DEBT-TERCEROS-PIP-COMUN-001 — ABIERTA (nueva DAY340, menor)**: `ml_entreno_instalar.sh` (`me_*`),
  `pyarrow_instalar.sh` (`pya_*`) y `semgrep_instalar.sh` (`sg_*`) repiten las funciones de lock (validarlo,
  normalizar nombres como pip, comparar con `pip freeze`, que el `Vagrantfile` no instale con pip). Llevarlas a una
  biblioteca, como `lib_git_fijado.sh`, sin cambiar lo que hacen; un PR con su EMECAS.
- **DEBT-CI-DOCS-PIP-SIN-VERSION-001 — ABIERTA (nueva DAY340, menor)**: `.github/workflows/docs.yml` instala
  `mkdocs-material` sin versión ni hashes (GitHub Actions; no toca el lab).
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001**: se añade `setup_zeek_experiment.py` (raíz del repo; añade el repositorio apt
  de Zeek con la clave por `curl`, sin huella; no lo llama nadie).
- **DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001**: en los logs de corrida guardados (`logs/lab/emecas/emecas_2026*.log`),
  el test aparece en 19 y falla en 2, las dos con `FALLA linea 158`: `emecas_20261124_074510.log` y
  `emecas_20261128_080529.log`.
- **DEBT-LAB-VERSIONES-TERCEROS-001**: se añade Jenkins (sin `provisioning/jenkins/VERSION`; `apt-get install jenkins`
  sin versión), con su EMECAS.
- **DEBT-SEMGREP-CPP-HANG-001**: su «pendiente asociado» (semgrep con pipx en `/home/vagrant/.local/bin`) queda
  sustituido por el venv del #205; el `--metrics off`, con la lente G.

### Lecciones DAY340
- **Un `pip install` sin versión hace que dos corridas no prueben lo mismo** (1.186.0 en DAY336, 1.187.0 en el lab de
  DAY339): fijar es también poder repetir.
- **El cierre de un paquete incluye lo que piden sus extras** (`pyjwt[crypto]` → cryptography): recorrer
  `Requires-Dist` sin extras se queda corto; el cierre real, el de `pip download` en un entorno limpio.
- **El mismo paquete y versión puede bajar otro fichero según el pip y la plataforma** (cryptography `manylinux_2_34`
  frente a `manylinux2014`): el hash del lock, el del fichero que elige el pip donde se instala.
- **Un lock nuevo trae las alertas de Dependabot de su cierre**. Antes de prometer un arreglo, leer en el METADATA del
  paquete raíz si fija sus dependencias por arriba.
- **`git grep` de `wget`/`curl` no ve todas las descargas**: tampoco `suricata-update`, la caja de Vagrant ni las reglas
  de un registro. Inventariar por canal (apt, fichero, git, pip, reglas, cajas).
- **Un fallo conocido en un EMECAS se cuenta antes de repetir** (`FALLA linea N` en todos los logs guardados) y se
  repite el EMECAS entero: el método exige un verde de punta a punta sobre la rama.
- **`git pull` enseña el stat del fast-forward**: no confundirlo con la salida (vacía) del `git diff --stat` que va
  detrás.

## DAY341 — caché de descargas por corrida: Falco, una sola descarga y el hash en el repo [CACHE-DESCARGAS-D341]

### Hecho DAY341
- **#207, `fix/d341-cache-falco`** (`7b897900`, `e286c7e7`; merge `d3f2847d`), primer producto de
  DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisiones de Alonso DAY336 y DAY341):
  - `provisioning/falco/SHA256`: el sha256 de `falco_0.43.1_amd64.deb`, `7b89e294…6e3cb`, del índice `Packages` firmado
    de download.falco.org (clave de `provisioning/falco/CLAVE`). Falco no lo publica por otro canal; la firma del índice
    basta (decisión de Alonso DAY341).
  - `lib_apt_oficial.sh`, funciones genéricas para los demás productos: `ao_sha256_esperado`, `ao_deb_comprobado`,
    `ao_descargar_fijado`, `ao_deb_obtener` (orígenes `descarga`, `cache` y `directo`) y `ao_instalar_deb_fijado`
    (instala desde la ruta del .deb, comprueba antes con `dpkg-deb -f` que es el paquete y la versión, y lo deja en
    hold).
  - `falco_instalar.sh ORIGEN [NOTA]`: el defender (`descarga`, la VM de desarrollo, decisión de Alonso DAY341) deja el
    .deb en `dist/vendor/`, y lo reutiliza si ya está con el hash del repo; los nodos, `cache` con la caché encendida
    (sin el .deb, FALLAN: no descargan; decisión de Alonso DAY341, opción a) o `directo` apagada. En todos los casos se
    comprueba el hash antes de instalar.
  - `all.yml`: `argus_lab_cache_descargas: true` y, al lado, `argus_lab_cache_descargas_descripcion`, que dice qué hace
    encendido y apagado (lo pidió Alonso); los valida `lab_comun.rb`. Falta o mal: `true` y la descripción del código,
    con aviso. El defecto del código es el valor del fichero (regla DAY308; decisión de Alonso DAY341, que sustituye el
    «apagada por defecto» de DAY336). El valor aplicado, de dónde sale y la descripción van al log de cada aprovisionador
    `falco` y al paso nuevo del EMECAS.
  - Makefile: `cache-descargas-vaciar`, paso nuevo del EMECAS justo tras `vagrant-destroy` (vacía `dist/vendor/` y dice
    cada fichero que borra: cada corrida baja Falco una vez de su mantenedor); `vendor-download` compara con
    `provisioning/falco/SHA256`; `test-apt-deb-fijado`, paso nuevo del EMECAS tras `test-apt-oficial-reintento`.
  - Fuera: el bloque de `dist/vendor/` del `Vagrantfile` (bajaba el .deb una segunda vez en el defender y regeneraba
    `CHECKSUMS` con el `sha256sum` de lo bajado: un hash circular) y `dist/vendor/CHECKSUMS`. Su borrado entró en
    `7b897900`, el commit del `all.yml`, porque el `git rm` se hizo antes del primer commit; no se reescribe.
- **Tests**: `test-apt-deb-fijado` 39/39 en el Mac (bash 3.2); sus 16 rechazos fallan contra funciones que lo aceptan
  todo; contra main, 23 fallos (todos los casos que acaban bien y los estáticos). `test_lab_comun.rb` 24/24; contra un
  validador que lo acepta todo fallan exactamente los 7 rechazos nuevos. `falco_instalar.sh` entero, en la copia de
  Claude con apt, dpkg, systemctl y falco de juguete: sin origen, con la caché vacía y con otro hash, falla; con el .deb
  bueno, instala desde su ruta y con hold; la segunda pasada, 0 `apt-get install`.
- **EMECAS+++ production desde cero sobre `e286c7e7`: VERDE en 4h33m35s** (`emecas_20261129_090438.log`, hito 28/28).
  `cache-descargas-vaciar` borró `dist/vendor/falco_0.43.1_amd64.deb` (línea 28); `origen del .deb`: `descarga` en el
  defender y `cache` en control-1/2/3; **una sola descarga**, la del defender (línea 9366); los tres control, «de la
  caché (no se baja)» (12962, 13089, 13217). `git diff --stat e286c7e7 main` tras el merge, vacío. **Corregido
  DAY342**: no era una sola; el defender volvía a bajar Falco en el `apt-get install` (líneas 9362 y 9377 son los dos
  `Get:`); arreglado en el #209 (ver DAY342).
- Rama `fix/d341-cache-falco` borrada en local y en GitHub (`git merge-base --is-ancestor e286c7e7 main` antes).
- Archivo: `archivo/parcheadores-d341` (`fdd740b3`, `d341_cache_falco.py`). El mensaje de su commit dice «#PR» en vez de
  «#207»; no se reescribe.

### Medido DAY341
- **El .deb de Falco 0.43.1 no declara dependencias**: `apt-cache show falco=0.43.1` y `dpkg-deb -f` del .deb, sin
  `Depends`, `Pre-Depends` ni `Recommends`. Se instala desde el fichero sin el repositorio de Falco en la VM.
- **Los tres sha256 coinciden** (`sort -u`, una línea): el del .deb de `dist/vendor/`, el de su `CHECKSUMS` y el campo
  `SHA256` del índice firmado (`Filename: stable/falco-0.43.1-x86_64.deb`).
- **El orden de provisión** (log del verde de DAY340): el defender (8418, 9352) antes que control-1, control-2 y
  control-3 (12945, 13071, 13198). La caché depende de ese orden.
- **El EMECAS «desde cero» no bajaba Falco**: en el verde de DAY340, «Falco 0.43.1 .deb ya presente en
  /vagrant/dist/vendor/» (línea 8418). El .deb de corridas anteriores sobrevivía en el Mac y el `CHECKSUMS` se rehacía
  con él. Desde el #207, cada corrida lo baja una vez.
- **El YAML de Ruby (Psych, YAML 1.1) lee `yes` como `true`**: `argus_lab_cache_descargas: yes` es válido; `"false"`
  entre comillas, `0` o `"no"` son mal formados.

### Deudas
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: avanza. Falco hecho (#207). Sigue ABIERTA para los demás productos, cada uno
  con su `provisioning/<producto>/SHA256` y con `ao_deb_obtener`: wazuh-agent (varias VMs), etcd (3 nodos) y los
  demás. El orden, por decidir.
- **DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 — ABIERTA (nueva DAY341, menor)**: `ao_descargar_fijado` hace un solo
  `apt-get download`. `actualizar_indices` reintenta el `apt-get update`, pero un 503 de download.falco.org (DAY336)
  justo en la descarga para la corrida. Antes, la caché que sobrevivía entre corridas lo escondía.
- **DEBT-HARDENED-FALCO-DEB-SIN-HASH-001 — ABIERTA (nueva DAY341)**: `vagrant/hardened-x86/scripts/setup-falco.sh`
  instala el `falco_*.deb` que haya en `dist/vendor/` sin comprobar su hash; solo lo comprueba `make vendor-download`,
  si se llama antes. Que compruebe `provisioning/falco/SHA256` él mismo.

### Lecciones DAY341
- **Una caché que sobrevive entre corridas esconde la descarga**: «desde cero» tiene que incluir la caché. Antes de
  diseñar, mirar en el log si el artefacto se bajó o ya estaba.
- **Antes de instalar desde el fichero, leer sus dependencias** (`dpkg-deb -f <deb> Depends Pre-Depends Recommends`):
  si alguna solo está en el repositorio del tercero, `apt-get install ./<deb>` sin ese repositorio falla.
- **El defecto del código, el valor del fichero** (DAY308): un «apagado por defecto» que el fichero enciende deja dos
  verdades. Si cambia lo decidido, cambian los dos.
- **Un mensaje con un comando también se prueba**: `test_provision_with.sh` cazó un `--provision-with falco` escrito en
  el mensaje de `vendor-download` (con solo `name:`, «is not a known provisioner»).
- **Un `git rm` deja el borrado en el índice**: entra en el siguiente commit, aunque el `git add` nombre otros
  ficheros. Para separar commits, el `git rm` justo antes del commit al que pertenece.
- **Un YAML booleano se prueba con el parser que lo lee**: Psych acepta `yes` como `true`; no suponer YAML 1.2.
- **`gh pr create` con un 504**: repetirlo y comprobar después con `gh pr view` que hay un solo PR (DAY341: #207, uno).

## DAY342 — caché de descargas por corrida: el agente de Wazuh, y una sola descarga de verdad [CACHE-DESCARGAS-D342]

### Hecho DAY342
- **#209, `fix/d342-cache-wazuh-agente`** (`68000017`, `a8671628`; merge `2f8188a7`), segundo producto de
  DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY342: el agente de Wazuh antes que etcd):
  - `provisioning/wazuh/SHA256`: el sha256 de `wazuh-agent_4.14.10-1_amd64.deb`, `873cfec3…11db94`, del índice
    `Packages` firmado de packages.wazuh.com/4.x/apt (clave de `provisioning/wazuh/CLAVE`), leído en el defender
    (`Size: 13599160`). El .deb bajado da ese valor en la VM y en el Mac (`shasum`).
  - `wazuh_agente_instalar.sh ORIGEN [NOTA]`, como `falco_instalar.sh`: el defender (`descarga`) consigue siempre el
    .deb, también con el agente ya puesto, porque la caché sirve a las demás VMs; las demás (`cache` o `directo`), solo
    si hay que instalar. El repositorio de Wazuh y su `apt-get update`, solo si hay que bajar (`preparar_repo`). Instala
    con `ao_instalar_deb_fijado`, con `WAZUH_MANAGER`, `WAZUH_AGENT_NAME` y `WAZUH_AGENT_GROUP` delante de la llamada
    (bash las pasa a los hijos de la función: comprobado).
  - `Vagrantfile`: `ARGUS_LAB_CACHE_ORIGEN` (`cache` con la caché encendida, `directo` apagada), en un único sitio y
    también para Falco. El defender pasa `descarga`; client, suricata, zeek y los tres nodos de control,
    `ARGUS_LAB_CACHE_ORIGEN`. `WAZUH_AGENT_INSTALL` pasa los argumentos (`"$@"`).
  - `ao_instalar_deb_fijado` (segundo commit): antes del `apt-get install`, una copia del .deb comprobado en
    `/var/cache/apt/archives` (`AO_APT_ARCHIVOS`) con el nombre que apt espera (`paquete_versión_arquitectura.deb`, el
    epoch como `%3a`), comprobada con `cmp` y borrada al acabar, salga bien o mal; sin poder dejarla, FALLA sin llamar a
    apt. El log lo dice: «(copia en /var/cache/apt/archives: apt no lo vuelve a bajar)».
  - `all.yml` y `lab_comun.rb`: la descripción de `argus_lab_cache_descargas` acaba en «Hoy: Falco y el agente de
    Wazuh.», la misma en los dos.
- **Tests**: `test-apt-deb-fijado` 58/58 en el Mac (bash 3.2); sus 18 rechazos fallan contra funciones que lo aceptan
  todo. Contra el código roto a propósito: con el script y el `Vagrantfile` de antes, 10 fallos; con el `exit 0` del
  «nada que hacer» antes de `ao_deb_obtener`, 1; con el `ao_instalar_deb_fijado` de antes, los 5 casos nuevos que
  deben fallar. `test-apt-oficial-reintento` y `test_lab_comun.rb` (24/24), verdes.
- **EMECAS+++ production desde cero sobre `68000017`: VERDE en 4h37m** (`emecas_20261130_090852.log`). **Sobre
  `a8671628`: VERDE en 4h39m** (`emecas_20261130_153124.log`, hito 28/28). `git diff --stat a8671628 main` tras el
  merge, vacío.
- Rama `fix/d342-cache-wazuh-agente` borrada en local y en GitHub. Archivo: `archivo/parcheadores-d342`
  (`d342_cache_wazuh_agente.py`, `d342_cache_apt_archivos.py` y el de docs).

### Medido DAY342
- **El agente de Wazuh se bajaba 7 veces por corrida**, una por VM (verde de DAY341: defender, client, suricata, zeek y
  control-1/2/3, 13,6 MB cada vez). Su .deb depende de `libc6`, `lsb-release`, `debconf`, `adduser` y `procps`, todos
  de Debian: en las VMs sin el repositorio de Wazuh salen de los índices que deja `debian-fecha` (instalado en las 7).
- **apt vuelve a bajar el .deb local si el repositorio del mantenedor está en las fuentes**: en el defender,
  `apt-get install -y /vagrant/dist/vendor/<deb>` bajó otra vez el paquete del repositorio (misma versión, mismo hash
  del índice). Pasaba con Falco desde el #207 (líneas 9362 y 9377 de `emecas_20261129_090438.log`, 52,2 MB cada vez) y
  con el agente en la corrida de `68000017` (5809 y 5823). Reproducido en el defender con `apt-get install --reinstall
  --download-only`: «Se necesita descargar 13,6 MB» sin la copia, «0 B/13,6 MB» con ella en `/var/cache/apt/archives`.
  En el client, sin el repositorio de Wazuh, apt ya usaba el fichero.
- **Descargas por red en un EMECAS+++ desde cero** (`Get:` con `https://`): DAY341, el agente 7 y Falco 2;
  `68000017`, 2 y 2; `a8671628`, 1 y 1, las dos en el defender (líneas 5810 y 9367). Instalaciones «copia en», 11 (el
  agente en 7 VMs y Falco en 4).
- **3 de los 7 agentes reciben su grupo al aprovisionarse**, los de control: defender, client, suricata y zeek se
  provisionan antes que la VM wazuh y quedan en `pending` (aviso, no fallo, desde DAY321). Igual en DAY341 (3): no es
  del PR.
- **`W: Download is performed unsandboxed as root`**: una vez por cada .deb que el defender baja a `/vagrant/dist/vendor`
  (vboxsf, donde `_apt` no escribe): 1 en DAY341 (Falco), 2 en DAY342 (Falco y el agente). No para nada; el hash se
  comprueba después.
- **Vault se instala en dos VMs**, el defender y control-1 (`Vagrantfile:704` y `:1584`, dentro de `if primero`): dos
  descargas de 188 MB por corrida, sin medir aún en el log.

### Deudas
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: avanza. Falco (#207) y el agente de Wazuh (#209). Sigue ABIERTA para los
  demás. Candidatos, por medir con los `Get:` del log: Vault (defender y control-1, 188 MB) y etcd (3 nodos, tarball
  con `wget`: hace falta el equivalente de `ao_deb_obtener` para ficheros y decidir quién descarga, porque el defender
  no lo usa). El manager de Wazuh (solo la VM wazuh) no gana nada.
- **Corrección de DAY341**: el #207 no dejó una sola descarga de Falco (ver Medido); arreglado en el #209.

### Lecciones DAY342
- **apt vuelve a bajar un .deb local si el repositorio del mantenedor está en las fuentes** (DAY342: en el defender,
  `apt-get install ./<deb>` bajó otra vez Falco y el agente de Wazuh, misma versión y mismo hash): una copia comprobada
  en `/var/cache/apt/archives`, con el nombre que apt espera, lo evita («0 B/13,6 MB»).
- **«Una sola descarga» se mide contando los `Get:` por red de todo el log** (DAY342: en DAY341 se miró la línea del
  paso de descarga y se escapó la del `apt-get install`).
- **Antes de predecir un recuento, leer el orden de las VMs** (DAY342: predije 7 agentes con su grupo y eran 3; los
  cuatro primeros se provisionan antes que el manager, igual que en DAY341).
- **`vagrant ssh -c` habla el idioma de la VM**: apt escribe `Des:` donde el log del EMECAS escribe `Get:`.
- **Un comando con un hueco (`FECHA`) no es un comando**: se da con el nombre real.

## DAY343 — caché de descargas por corrida: Vault, una sola descarga de 188 MB; clave de OBS de Zeek a punto de caducar [CACHE-DESCARGAS-D343]

### Hecho DAY343
- **Medido antes de elegir producto** (punto 1 de la continuidad): `scripts/etcd_ha/d343_contar_descargas.sh LOG` cuenta
  los `Get:N https://` de paquetes (no de índices) por servidor, paquete, versión y VMs. Sobre el último verde de DAY342
  (`emecas_20261130_153124.log`): 1961 paquetes por red y 73 líneas de índices. De terceros, **solo Vault se bajaba en
  más de una VM** (`vault 2.2.1-1 [188 MB]`, defender y control-1); Falco y el agente de Wazuh, 1 (defender); Temurin y
  Arrow, 1 (defender); wazuh-manager (622 MB), 1 (wazuh). Zeek no salía: su repositorio es `http://` (ver Medido).
- **#211, `fix/d343-cache-vault`** (`e81171ae`; merge `64a2055c`), tercer producto de DEBT-LAB-TERCEROS-CACHE-CORRIDA-001:
  - `provisioning/vault/SHA256`: `4bc5e8c3…ef96f54` para `vault_2.2.1-1_amd64.deb`, del índice `Packages` firmado de
    apt.releases.hashicorp.com (`apt-cache show vault=2.2.1-1` en el defender: `Size: 187583966`, `Depends: openssl`).
  - `vault_instalar.sh ORIGEN [NOTA]`, como Falco y el agente: `ao_deb_obtener` y `ao_instalar_deb_fijado`. El defender
    (`descarga`) consigue siempre el .deb; control-1 (`ARGUS_LAB_CACHE_ORIGEN`), solo si hay que instalar. El repositorio
    de HashiCorp y su `apt-get update`, solo si hay que bajar (`vault_preparar_repo`); hasta DAY342 se ponía siempre,
    para migrar las VMs a la clave rotada el 10-sep (migración que ya hizo cada EMECAS desde cero desde DAY333). El
    borrado del anillo de antes de la rotación, igual que antes.
  - `Vagrantfile`: `VAULT_INSTALL` pasa `"$@"`; defender, `["descarga", ARGUS_LAB_CACHE_NOTA]`; control-1,
    `[ARGUS_LAB_CACHE_ORIGEN, ARGUS_LAB_CACHE_NOTA]`. `all.yml` y `lab_comun.rb`: «Hoy: Falco, el agente de Wazuh y Vault.»
  - Tests: `test-vault-instalar` 32/32 (origen y `SHA256`); `test-apt-deb-fijado` 69/69 (estáticos de Vault);
    `test_lab_comun.rb` 24/24. Contra el código de main fallan los 10 estáticos nuevos de código y los 3 de origen (el
    de la línea de `SHA256` es un dato y pasa). Los caminos de `main` (descarga/cache, instalado o no, sin caché, origen
    malo), probados con dobles en la copia de Claude.
- **EMECAS+++ production desde cero sobre `e81171ae`**: la primera (`emecas_20261201_071355.log`) FALLÓ a las 2h00m en
  `test-firewall-e2e` (antispoof, líneas 146 y 149; ver Medido); repetida entera, **VERDE en 4h33m**
  (`emecas_20261201_095218.log`, hito 28/28). `git diff --stat e81171ae main` tras el merge, vacío.
- Archivo: `archivo/parcheadores-d343` (`d343_contar_descargas.sh`, `d343_cache_vault.py` y el de docs).

### Medido DAY343
- **Vault, de 2 descargas a 1**: en las dos corridas de `e81171ae`, `vault 2.2.1-1`, 1 vez, en el defender («bajado del
  mantenedor a la caché /vagrant/dist/vendor»); control-1, «de la caché /vagrant/dist/vendor (no se baja)»; las dos,
  «copia en /var/cache/apt/archives». De terceros por `https://`, una descarga por artefacto (1962 paquetes por red en
  total; los repetidos son de `snapshot.debian.org`).
- **Zeek se baja por `http://` y desde un espejo**: `zeek_instalar.sh` pone el repositorio de OBS con `http://` (la clave,
  por https), y OBS redirige a un espejo (`mirror.aardsoft.fi` en DAY342): `libbroker-9.0-dev`, `zeek-9.0*`,
  `zeekctl-9.0`, solo en la VM zeek, una vez cada uno. La integridad la da el `InRelease` firmado con la clave de
  `provisioning/zeek/CLAVE`; el transporte, sin cifrar.
- **La clave de OBS de Zeek caduca el 2-dic-2026 a las 12:27:55 UTC** (13:27 en Madrid) y el 1-dic no estaba prorrogada:
  `Release.key` de download.opensuse.org (sha256 `b67ae73b…fcfc1377`), huella `F9FA0223B56B116C363737EF5DA57BDD6DD785CA`
  (la de `provisioning/zeek/CLAVE`), creada 1727094475, caduca 1796214475; la de `/usr/share/keyrings/zeek.gpg` en la
  VM zeek, la misma. Sin prórroga, la provisión de zeek fallará en el `apt-get update --error-on=any`.
- **Antispoof, otra comprobación**: en `emecas_20261201_071355.log`, `test_protegidos_antispoof_root` falló en las
  líneas 146 (`.22` y `.23` no deben mover `_IF` ni `_MAC`) y 149 (lo que entra por `lo` no cuenta), no en la 158 (A8).
  `i0` se lee una vez antes de la 146: un solo incremento de `_IF` después de esa lectura hace fallar las dos. Repetido
  20 veces en el defender con el lab en reposo: 20/20, 16/16 comprobaciones. ctest pasó los 25 de `e2e` uno tras otro
  (12,45 s reales, 12,15 s·proc). En los logs guardados, `FALLA linea`: 24-nov (158), 28-nov (158) y 1-dic (146 y 149).
- **`W: Download is performed unsandboxed as root`**: también con Vault, en el defender (aviso; el hash se comprueba
  después).

### Deudas
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001**: avanza con Vault (#211). De lo que baja apt, ya no queda nada de terceros que
  se baje en más de una VM (medido). Sigue ABIERTA para etcd (3 nodos, tarball con `wget`: hace falta el equivalente de
  `ao_deb_obtener` para ficheros y decidir quién descarga, porque el defender no lo usa).
- **DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001**: se amplía al bloque A2-A7 (líneas 146 y 149, ver Medido). El arreglo:
  que cada `CHECK` de contadores imprima el valor esperado y el leído (y partir el de la 158), para que el próximo fallo
  diga qué contador subió y cuánto. Hipótesis sin medir: paquetes contados después de los 300 ms del `usleep` bajo la
  carga del EMECAS.
- **DEBT-LAB-ZEEK-REPO-HTTP-001 — ABIERTA (nueva DAY343)**: el repositorio de OBS de Zeek, `http://` (ver Medido).
  Decidir si se pasa a `https://` (y comprobar que el espejo al que redirige lo sirve) o si basta la firma. Con la deuda
  madre de terceros.
- **DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001 — ABIERTA (nueva DAY343)**: comprobar el 2-dic, antes de las 12:27:55 UTC, si OBS
  ha prorrogado la clave con la misma huella; si sí, `vagrant provision zeek --provision-with install-zeek` en el lab y
  medir la caducidad nueva; si no, ninguna provisión de zeek pasa después de esa hora.
- **DEBT-CRYPTO-POSTCUANTICA-001 — ABIERTA, prioridad BAJA (pedida por Alonso DAY342)**: inventariar dónde aRGus negocia
  o firma claves y planificar el paso a criptografía postcuántica (ML-KEM para el intercambio, ML-DSA para la firma)
  cuando OpenSSL, Vault y libsodium lo soporten bien. Motivo: en un hospital, el tráfico grabado hoy podría descifrarse
  con un ordenador cuántico futuro. Hoy no se cambia ningún mecanismo de cifrado.

### Lecciones DAY343
- **Un parcheador con datos en líneas largas, con los datos escapados en ASCII** (`ascii()`, no `repr()`): el Python
  3.9.6 del Mac rechazó un fichero UTF-8 válido («Non-UTF-8 code starting with '\xe2'») con una línea de miles de
  caracteres; con los datos en ASCII, el mismo cambio entró. Hipótesis sin medir: el tokenizador parte las líneas largas
  y corta un carácter multibyte.
- **Un recuento «por red» cuenta también `http://`** (DAY343: Zeek no salía en el de `https://`).
- **Un intermitente se mide también en aislado, con el lab en reposo, antes de relanzar** (DAY343: 20/20 bien frente a
  1 fallo en la corrida): separa «el test está mal» de «falla bajo carga» en minutos, no en 4 h.
- **Antes de dar por hecho qué falló, leer las líneas** (DAY343: predije el A8 de la 158 y eran la 146 y la 149).

## DAY344 — la clave de OBS de Zeek, desde la API: prorrogada allí, caducada en el espejo [ZEEK-CLAVE-API-D344]

### Hecho DAY344
- **#213, `fix/d344-zeek-clave-obs`** (`58bed68b`; merge `1e980caf`), DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001:
  - `zeek_instalar.sh` baja la clave de `https://build.opensuse.org/projects/security:zeek/signing_keys/download?kind=gpg`
    (la API de OBS) en vez de la `Release.key` del espejo; `repo_oficial` sigue comprobando la huella contra
    `provisioning/zeek/CLAVE`, que no cambia de huella (solo su comentario). La lista de apt, igual (`http://` al espejo).
  - `test_zeek_instalar.sh`: la URL de la API, 1 vez; la `Release.key` del espejo, 0 (contra main fallan los dos).
- **EMECAS+++ production desde cero sobre `58bed68b`: VERDE en 4h17m** (`emecas_20261202_080620.log`, de 08:06 a 12:23
  hora de Madrid; la VM zeek, aprovisionada antes de la caducidad).
- **Después de la caducidad**, en el lab de ese verde: `/usr/share/keyrings/zeek.gpg` con caducidad 1864125169, y
  `vagrant provision zeek --provision-with install-zeek`, bien («✅ zeek 9.0.1-0 … 9 paquetes fijados»), sin
  `EXPKEYSIG`. `git diff --stat 58bed68b main` tras el merge, vacío.
- Rama `fix/d344-zeek-clave-obs` borrada en local y en GitHub. Archivo: `archivo/parcheadores-d344`
  (`d344_zeek_clave_api.py` y el de docs).

### Medido DAY344
- **El espejo y la API de OBS no dan la misma clave**: con la misma huella `F9FA0223B56B116C363737EF5DA57BDD6DD785CA`,
  - `download.opensuse.org/repositories/security:/zeek/Debian_12/Release.key` (sha256 `b67ae73b…fcfc1377`, el mismo
    fichero que el 1-dic): caducidad 1796214475 (2-dic-2026 12:27:55 UTC). A las 07:30 UTC, sin cambios; a las
    12:46 UTC, gpg ya la marca caducada (`pub:e`). El `InRelease` (Date 11-nov) está firmado con esa huella: con la clave
    del espejo, «Good signature … [expired]».
  - `build.opensuse.org/projects/security/signing_keys/download?kind=gpg` y `…/security:zeek/…` (los dos, el mismo
    fichero: sha256 `909acf47…a78a1e`, 12:52 UTC): caducidad 1864125169 (26-ene-2029 12:32:49 UTC). Con ella, el mismo
    `InRelease`, «Good signature» sin aviso de caducidad. Alonso la midió allí a las 06:46 UTC (autofirma del 18-nov).
  - `api.opensuse.org/source/security/_pubkey`: HTTP 401 (pide usuario).

### Deudas
- **DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001 — CERRADA (#213)**: la clave, de la API; medido después de la caducidad.
- Sin medir: cuándo publica el espejo la clave prorrogada (el commit lo deja dicho; aviso programado el 3-dic).

### Lecciones DAY344
- **Una prórroga de OBS puede estar en build.opensuse.org antes que en download.opensuse.org**: mirar las dos fuentes
  antes de decir «no prorrogada» (DAY344: Claude lo dijo a las 07:30 UTC mirando solo el espejo; Alonso ya la había
  encontrado en la API a las 06:46 UTC).
- **Un EMECAS anterior a la caducidad no prueba un arreglo de la caducidad**: hace falta la medida de después (aquí,
  la provisión de zeek hecha después de las 12:27:55 UTC).
- **«No commits between main and <rama>» en `gh pr create` es un PR ya mergeado desde la web** (DAY343 #212, DAY344
  #213): se comprueba con `git log origin/main`, no se repite.

## DAY345 — etcd, una descarga por corrida: el defender baja el tarball a dist/vendor/ [CACHE-DESCARGAS-D345]

### Hecho DAY345
- **#215, `fix/d345-etcd-cache`** (`1bd93b60`; merge `9ce7ad79`), cuarto y último producto de
  DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 (decisión de Alonso DAY345, opción A: descarga el defender, como Vault):
  - `scripts/terceros/lib_cache_fichero.sh` (nuevo): `cf_fichero_obtener ORIGEN NOMBRE PATRON SHA256 CACHE URL`, el
    equivalente de `ao_deb_obtener` para ficheros que no son .deb. `descarga` baja a un `.parcial` que solo se renombra
    comprobado y borra las demás versiones (`PATRON`); `cache` copia a un temporal y comprueba la copia (lo que se usa
    es lo comprobado; sin el fichero, FALLA y dice quién lo baja); `directo` baja a un temporal. Rechaza enlaces,
    sha256 mal formados, URLs que no son `https://` y nombres con `/` o `.` inicial.
  - `etcd_instalar.sh ORIGEN [NOTA]`: `descarga` (el defender, que no usa etcd: solo deja el tarball comprobado en
    `dist/vendor/`, no instala y no mira la marca), `cache` o `directo` (los nodos). Sin `wget` propio; fuera
    `etcd_sha256`, que dejaba de usarse (su prueba pasa a `cf_sha256`).
  - `Vagrantfile`: `ETCD_INSTALL`, único sitio que llama a `etcd_instalar.sh`; `etcd-descarga` en el defender, solo con
    `argus_lab_cache_descargas` (con la caché apagada el defender bajaría algo que nadie usa); los nodos de control, con
    `ARGUS_LAB_CACHE_ORIGEN`.
  - `all.yml` y el defecto de `lab_comun.rb`: la descripción de la caché nombra el tarball de etcd (iguales, 373
    caracteres; `test_lab_comun.rb` 24/24).
  - Tests: `test-lib-cache-fichero` (nuevo, 30 casos con 16 rechazos; un `wget` de juguete que cuenta las descargas;
    en el EMECAS) y `test-etcd-instalar` (33 → 44, 24 rechazos). Contra el código de main caen exactamente los 10 casos
    nuevos; contra la biblioteca sin la comprobación del hash en `cache`, exactamente los 2 de ese caso.
  - Antes del PR, en el entorno de Claude con el tarball real de etcd 3.6.16 (25 263 894 bytes, sha256 `c8c0d96d…`):
    `descarga` lo baja y no instala; `cache` instala sin bajar; repetido, «ya instalado»; `descarga` otra vez, no baja;
    `directo` baja e instala; `cache` con la caché vacía y sin origen, FALLAN.
- **EMECAS+++ production desde cero sobre `1bd93b60`: VERDE en 4h29m** (`emecas_20261203_071347.log`, de 07:13:47 a
  11:43:28 hora de Madrid). `git diff --stat 1bd93b60 main` tras el merge, vacío.
- Rama `fix/d345-etcd-cache` borrada en local y en GitHub. Archivo: `archivo/parcheadores-d345` (`d345_etcd_cache.py`,
  sha256 `637a83a6…8504ae2`, y el de docs).

### Medido DAY345
- **Antes** (EMECAS verde de DAY344, `emecas_20261202_080620.log`): `[TERCEROS-ETCD] tarball bajado` 3 veces, una por
  nodo de control; `ya instalado`, 0 (la provisión va una sola vez, en `vagrant-provision`).
- **Después** (`emecas_20261203_071347.log`): defender, `tarball bajado` 1 y `[CACHE-FICHERO] bajado del mantenedor` 1;
  control-1, control-2 y control-3, `tarball de la caché` 1 cada uno; `ya instalado` 0; ningún `FALLA`.
  `test-lib-cache-fichero`, paso 27/53, 30/30 en 1 s. Todo como se predijo.
- **La clave de OBS prorrogada ya está en el espejo**: el 3-dic a las 05:50 UTC, desde el entorno de Claude, la
  `Release.key` de `download.opensuse.org/repositories/security:/zeek/Debian_12/` y la de la API de build.opensuse.org,
  el mismo fichero (`cmp`): sha256 `909acf47…a78a1e`, huella `F9FA0223B56B116C363737EF5DA57BDD6DD785CA`, caducidad
  1864125169 (26-ene-2029 12:32:49 UTC). Una sola medida y desde otra red: no dice a qué hora cambió el espejo (el
  2-dic a las 12:46 UTC aún daba la caducada). El lab sigue bajándola de la API (#213).
- `test-apt-deb-fijado` deja 2 directorios `tmp.*` en `/tmp` por corrida, cada uno con un `falco_0.43.1_amd64.deb` de
  juguete (medido en el entorno de Claude: 4 tras dos corridas; ninguno de `test-lib-cache-fichero` ni de los modos
  reales de `etcd_instalar.sh`).
- En el entorno de Claude, `test-etcd-instalar` da 43/44 en main y en la rama: el `tar` de ese entorno guarda como
  fichero normal un enlace que apunta fuera de la carpeta, y el caso «tarball con un enlace en lugar de etcd» no ve el
  enlace. Con un enlace relativo, `etcd_extraer` lo rechaza (rc=1). En el Mac, 44/44.

### Deudas
- **DEBT-LAB-TERCEROS-CACHE-CORRIDA-001 — CERRADA (decisión de Alonso DAY345)**: cada artefacto de terceros se baja una
  vez por corrida. Falco (#207), el agente de Wazuh (#209), Vault (#211) y etcd (#215); por apt, medido DAY343.
- **DEBT-TEST-APT-DEB-FIJADO-TMP-001 — ABIERTA (nueva DAY345, menor)**: `test-apt-deb-fijado` no borra el temporal del
  modo `directo` de `ao_deb_obtener` (2 por corrida; ver Medido). Que el test lo borre y lo compruebe.
- Sigue abierta DEBT-TERCEROS-DESCARGA-COMUN-001: `lib_cache_fichero.sh` es hoy solo de etcd; ONNX Runtime y libsodium
  podrían usarla.

### Lecciones DAY345
- **Un test que falla solo en un entorno: leer qué hace allí la herramienta antes de tocar el código** (DAY345: el `tar`
  del entorno de Claude cambia por un fichero el enlace que sale de la carpeta; el de Debian y el del Mac, no).
- **Un parcheador por anclas: si dos cambios están cerca, sus contextos se pisan**: se juntan en una sola ancla y se
  comprueba que, aplicadas en orden, dan exactamente el fichero nuevo (DAY345, en el generador de Claude).
- **`date -d "… +256 minutes"` de GNU toma `+256` como zona horaria** (DAY345: dio 05:19 en vez de 11:30): se suma en
  segundos, con `@epoch`.

## DAY346 — auditoría sobre todo el repo: los 11 hallazgos de semgrep a 0 y lente G [AUDIT-TAINT-D346]

### Hecho DAY346
- **#219, `fix/d346-auditoria-hallazgos`** (`bc3c56a51`; merge `c3da99c9d`), 12 commits. Empezó por la lente G de
  DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 y, al medirla, salió que `make audit` apenas auditaba (ver Medido).
  Decisión de Alonso DAY346: revisar los hallazgos de todo el repo, ampliar las reglas y analizar todo el pipeline, no
  un fichero con un par de reglas; un PR para los 11 hallazgos y un solo EMECAS.
  - `safe_exec.hpp` de `firewall-acl-agent/src/core/` a `common/include/argus/` (`git mv`; decisión de Alonso DAY346: sin
    copias), con sus includes, los dos fuzzers y sus `-I` del `Makefile` [SAFE-EXEC-COMMON-D346].
  - `argus-network-isolate` sin shell [IRP-SIN-SHELL-D346]: `run_cmd` (`popen`, sh -c, casi siempre con sudo) →
    `ejecutar` con `safe_exec_with_output`; el snapshot con `safe_exec_with_file_out`. Cada campo de `isolate.json`
    validado al cargarlo, con `[CONFIG]` o `[CONFIG-DEFAULT]` en el log; `--interface` y `--backup`
    (`<backup_dir>/argus-backup-<dígitos>.nft`) comprobados antes de ejecutar nada; el rollback programado recibe
    `--config`. `isolate.json`: `sudo_path`, `systemctl_path`, `systemd_run_path`, `ip_path` (antes, el PATH de la
    shell) y `_formato`. `rollback_timeout_sec` en [30, 3600]; un elemento malo de una lista se descarta y se avisa.
  - `ntp_health_check` sin `popen`: `safe_exec_with_output({"/usr/bin/chronyc", "tracking"})` [NTP-SIN-SHELL-D346].
  - Loader de host con sentencias preparadas [HOST-CYPHER-PREPARADO-D346]: `KuzuHostWriter`
    (`host-engine/include/host_engine/kuzu_host_writer.hpp`, `src/kuzu_host_writer.cpp`, biblioteca `host_kuzu_writer`),
    las mismas dos sentencias MERGE de antes con parámetros, preparadas una vez; fail-closed si no preparan. Fuera `cy()`.
  - `kuzu_query.cpp`: `nosemgrep` con su motivo (ejecuta el Cypher que le pasa el operador; es su trabajo).
  - Código muerto fuera: `firewall-acl-agent/test_simple.cpp` (y su línea de `.gitignore`), `ddos_agg_test_run.c` (arnés
    manual de DAY273) y el binario `firewall-acl-agent/fuzz/fuzz_validate_chain` del índice (estaba en `.gitignore`
    desde DAY130; entró en `f5994c4a`). Decisión de Alonso DAY346: lo que no se compila no se usa.
  - `test_integ_sign.cpp`: `openssl` por `safe_exec`. Las 7 líneas de `test-sign` y `plugin-integ-test` pierden el
    `|| echo … FAILED`, que salía con 0 aunque la prueba fallara o no compilara (decisión de Alonso DAY346: AND, no OR).
  - `gf_clonar_commit` en `lib_git_fijado.sh` [TERCEROS-GIT-COMMIT-D346]: un commit sin tag, por su SHA-1
    (`git fetch --depth 1`), HEAD comprobado; mismos reintentos que `gf_clonar`.
  - Lente G [SEMGREP-REGLAS-D346]: `provisioning/semgrep-reglas/COMMIT` (`a5ad1714f00c9f7fde980cab0ea1d6dc6d414fd2` de
    `semgrep/semgrep-rules`) y `scripts/terceros/semgrep_reglas_instalar.sh` a `/opt/argus/semgrep-reglas` (clona aparte
    y solo si trae reglas en `c/` sustituye al anterior); lo llama `make audit-semgrep`.
  - `audit-taint` [AUDIT-TAINT-D346]: copia los ficheros trackeados (`git ls-files -z | tar`, con los cambios sin
    commitear) a `/tmp/argus-audit-copia` del defender y pasa semgrep `--metrics off --error` sobre todo el repo con
    `argus-taint.yml` y con `$(SEMGREP_REGLAS)/c`. Fuera `p/c` y la nota de cuarentena; `AUDIT_DIRS`, solo para cppcheck.
  - Tests: `test_isolate_config` 9 → 32; `test_kuzu_host_writer` (nuevo, 27, en `host-engine-test`);
    `test-lib-git-fijado` 28 → 44 (23 rechazos); `test-semgrep-reglas-instalar` (nuevo, 28, 6 rechazos, paso del EMECAS).
- **EMECAS+++ production desde cero sobre `bc3c56a51`: VERDE en 4h25m** (`emecas_20261204_073925.log`, de 07:39 a
  12:04 hora de Madrid). En el log: 18 `TEST-INTEG … PASSED` y ningún `FAILED`, `test_kuzu_host_writer` y
  `test_isolate_config` `Passed`, «44/44 casos» y «28/28 casos». `git diff --stat bc3c56a51 main` tras el merge, vacío.
- Rama `fix/d346-auditoria-hallazgos` borrada en local. Archivo: `archivo/parcheadores-d346`
  (`d346_safe_exec_common.py`, piezas 1-7 y 9-11, y `d346_comparar_loader_host.sh`).

### Medido DAY346
- **`p/c` eran 2 reglas** («Rules run: 2», semgrep 1.187.0, también con `curl` y con el agente del CLI):
  `insecure-use-gets-fn` y `random-fd-exhaustion`, iguales a las de `semgrep-rules` en `a5ad1714` salvo 5 campos de
  `metadata`. Sobre `AUDIT_DIRS` analizaban 3 ficheros (`sniffer.bpf.c` y dos cabeceras). `semgrep-rules` no tiene
  ninguna regla de C++ ni ningún tag; su carpeta `c/` trae 16 ficheros de reglas. GitHub sirve el commit por su SHA en
  0,8 s.
- **El repo tiene 466 ficheros C/C++** trackeados fuera de `third_party`, `dist` y `experiments`; `AUDIT_DIRS`
  abarcaba 118. `argus-taint.yml` sobre todo el repo: **11 hallazgos** (`isolate.cpp:78`; el loader de host `:218` y
  `:236`; `kuzu_query.cpp:33`; `test_simple.cpp`, 4; `test_integ_sign.cpp`, 3). Después, 0; con las 16 reglas de `c/`,
  1 (`ddos_agg_test_run.c:23`, `insecure-use-memset`, falso positivo), y 0 al borrarlo.
- **semgrep sobre `/vagrant` no terminó en 900 s** (`con_limite.pl` lo cortó; ningún proceso semgrep en la VM al
  mirar); **sobre una copia en `/tmp` del defender, 10,5 s** (318 ficheros, 0 hallazgos, `real 0m10,502s`). Es la
  misma causa que DEBT-AUDIT-VBOXSF-IO-001 (DAY190) y, con mucha probabilidad, la de DEBT-SEMGREP-CPP-HANG-001
  (DAY181, también medido sobre `/vagrant`). `make audit-taint` en el defender: salida 0, las dos pasadas limpias.
- **El escape `cy()` del loader de host no era inyectable** (Kuzu 0.11.3 de su release, sha256 `e99f9671…`, schema
  real, 14 valores: comilla, cierre de comilla con otra cláusula, barras, `'`, saltos de línea, `}`…: 0 nodos
  inyectados), pero **una fila con UTF-8 inválido fallaba entera** y el evento no entraba; con sentencia preparada se
  guarda. Con el oro de DAY245 (`wazuh-2026-08-02-002636.parquet`, 533 filas), el loader anterior y el nuevo dejan el
  mismo grafo en los 7 volcados (Host 1, HostEvent 533, Rule 14, MitreTechnique 3, ON_HOST 533, MATCHED 533, MAPS_TO
  5). Unas 215 filas/s frente a unas 195 con `cy()` (5000 filas, entorno de Claude).
- **`isolate.cpp` no era explotable desde la red**: el firewall lo lanza con `execv` y valores de su configuración
  (`batch_processor.cpp:690`). Sí lo era un JSON o un argumento con `; | $` `` ` ``. Contra el código anterior, el test
  nuevo falla exactamente en los 12 casos nuevos con la API de antes. En el defender, el dry-run real pasa (snapshot con
  `sudo nft`, `nft -c` exit 0); las seis rutas existen (`/usr/sbin/ip` es enlace a `/bin/ip`).
- `ntp_health_check` en el defender, 3/3 (offset 8,9·10⁻⁵ s, el mismo que `chronyc tracking`). Ningún test del EMECAS
  lo ejecuta (ver Deudas).
- **Ningún FAILED oculto en las pruebas de plugins**: 0 en los 53 logs de EMECAS guardados.
- Paso 3, primera medida en el entorno de Claude (cppcheck 2.13, flawfinder 2.0.19; en el defender, cppcheck 2.10 y
  sin clang-tidy): cppcheck con los flags de hoy, `AUDIT_DIRS` 40 s y 2 `performance`; todo el repo, 50 s, **16
  `[error]`** (casi todos de configuración: cabeceras `.h` como C, el `.pb.h` generado, un carácter UTF-8, una macro de
  libbpf; `plugin_test_message.cpp:64`, falso positivo), 9 `warning` y 6 `performance`; con `style`, 1101 más (901
  `unusedStructMember`). flawfinder: 614 avisos en 1,2 s, léxico (marca los `execv` de `safe_exec.hpp`).

### Deudas
- **DEBT-AUDIT-VBOXSF-IO-001 — CERRADA**: `audit-taint` analiza una copia en el disco del defender (la mitigación que
  proponía la deuda), 10,5 s.
- **DEBT-SEMGREP-CPP-HANG-001 — CERRADA**: medido DAY346 con semgrep 1.187.0, todo el repo sobre una copia local, sin
  colgarse. El «cuelgue» de DAY181 se midió sobre `/vagrant`.
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: avanza. **Lente G hecha** (#219). Sigue ABIERTA con **E** (reglas de
  `suricata-update`) y **F** (caja de Vagrant sin `box_download_checksum`). README línea 87: fuera `p/c` de las
  excepciones.
- **DEBT-AUTONOMY-REACTOR-SAFEEXEC-002**: sigue ABIERTA, ya sin el «post-FEDER» (no hay vía FEDER) y con `safe_exec.hpp`
  en `common/`. `std::system()` en `autonomy_reactor.cpp:18`, en el firewall (root), tapado con `nosemgrep` desde
  DAY190; el CIDR se valida al cargar. Su propio PR (decisión de Alonso DAY346).
- **DEBT-AUDIT-CPPCHECK-TODO-REPO-001 — ABIERTA (nueva DAY346)**: cppcheck sobre todo el repo da 16 `[error]` (ver
  Medido). Decisión de Alonso DAY346: analizar antes lo que cuesta arreglarlos (puede ser poca cosa o un épico), en su
  PR. Probar `--language=c++` y excluir los `.pb.*` generados; medir con la versión del defender.
- **DEBT-AUDIT-CLANG-TIDY-001 — ABIERTA (nueva DAY346)**: medir clang-tidy (`bugprone-*`, `cert-*`,
  `clang-analyzer-*`) en el defender, con el `compile_commands.json` de cada componente (hoy solo lo exporta
  ml-detector); no está instalado y `apt-cache policy` no dio candidata (sin medir por qué).
- **DEBT-AUDIT-EN-EMECAS-001 — ABIERTA (nueva DAY346)**: `make audit` dentro del EMECAS, después de las dos anteriores.
- **DEBT-COMMON-CTEST-SIN-LANZAR-001 — ABIERTA (nueva DAY346, menor)**: los tests de `common/` (entre ellos
  `test_ntp_health_check`) se compilan en `common/build` pero ningún paso lanza su `ctest`; y el rótulo «test_ntp_gate»
  de `correlation-engine-test` es solo un `echo` (debajo, el `ctest` de correlation-engine, sin tests de NTP).
- **DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 — ABIERTA (nueva DAY346, menor)**: en `isolate.hpp`, `auto_isolate` tiene
  defecto `true`; `isolate.json` trae `false` (el firewall lo exige, DEBT-IRP-AUTOISO-FALSE-001). La herramienta no lo
  usa para decidir, pero el defecto del código debe ser el valor del fichero.
- flawfinder: no se adopta (ruido; nada que no vean semgrep y cppcheck).

### Lecciones DAY346
- **Un «cuelgue» medido sobre `/vagrant` puede ser vboxsf**: repetir sobre una copia en el disco de la VM antes de
  culpar a la herramienta (semgrep: más de 900 s frente a 10,5 s).
- **`con_limite.pl` mata en silencio y sale con 142**: si falta el `echo "salida $?"` final, se cortó; `ps` en la VM y
  en el anfitrión lo confirma.
- **`&& echo PASSED || echo FAILED` sale siempre con 0**: en el `Makefile`, una prueba se encadena solo con `&&`.
- **Un recuento con `grep` se prueba antes contra una línea conocida** (DAY346: `[A-Z0-9]+` no casaba con «4a»).
- **Un test en rojo contra el código anterior: un caso que haga lanzar al código viejo deja pasar a los demás sin
  probar nada** (cargaba los defectos): separar el caso de tipo erróneo. Y un test que usa la plantilla legítima no
  puede buscar `;` (nft la lleva).
- **Un `nosemgrep` esconde lo que sigue ahí**: al auditar, revisar la lista de `nosemgrep` (DAY346: `std::system()` en
  el firewall desde DAY190).
- **`ctest` no enseña la salida del test**: se busca `Test #N: <nombre> … Passed`.
- **Un ancla con `\n` no existe en la última línea de un fichero sin salto final** (`host-engine/CMakeLists.txt`).
- **`gh pr create` con `Post "…/graphql": EOF`** es un corte: `gh auth status` y `gh api rate_limit` lo descartan;
  `gh pr view` confirma que no hay PR, y se repite.

## DAY347-348 — el reactor sin `system()`, el antispoof determinista y el R3 por contadores [SAFEEXEC-002-D347]

### Hecho DAY347-348 (tres PR, cada uno con su EMECAS, en orden; decisión de Alonso DAY347)
- **#221** `fix/d347-antispoof-diag` (merge `9a91ed8f0`), **#222** `fix/d347-veredicto-r3` (`cf2a05415`, merge
  `4e331e025`) y **#223** `fix/d347-reactor-safeexec` (`abc2520da` + merge de main `5741fa012`; merge `f34018ef1`). Las
  tres ramas, con `git diff --stat <punta> main` vacío tras su merge.
- **#223, el reactor**: DEBT-AUTONOMY-REACTOR-SAFEEXEC-002.
  `IptablesExecutor` recibe el argv (`std::function<int(const std::vector<std::string>&)>`); el ejecutor por defecto,
  `ejecutar_sin_shell`, usa `safe_exec_with_output` de `common/` con `/usr/sbin/iptables` (la ruta de
  `iptables_wrapper.cpp`) y, si la orden sale con rc != 0, deja en el log la orden, el código y su salida (decisión de
  Alonso DAY347: no se pierde la salida del comando; con `system()` iba al stderr del agente). Fuera el `std::system` y
  su `nosemgrep`. Los comentarios de iptables van sin comillas (sin shell nadie las quita). El DRY-RUN escribe la orden
  unida con espacios (ahora con `/usr/sbin/iptables`). `test_auto_isolate` 12 → 16 (T13 argv sin comillas, T14 un CIDR
  con `;` y espacio llega como un solo argumento, T15 sin shell y con la salida en el log, T16 rc=0 sin log). Sin `-w`
  (cambiaría lo que hacen los comandos: otro PR). Comentarios de `ip_cidr_validator.hpp`, `config_loader.cpp` y
  `test_parse_autonomy_cidr_injection.cpp` al día.
- **#221, el antispoof** (3 commits: `1f449beb8`, `9f23a610c`, `079ae8227`):
  DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001. Diagnóstico [ANTISPOOF-DIAG-D347]: un `CHECK_CONTADOR` por contador con
  el esperado, el leído, una relectura tras 1 s y el volcado de los tres contadores; A5 y A6 por separado; cada bloque
  con su base. Arreglo [ANTISPOOF-TESTNET-D347]: las direcciones del test pasan de 192.168.100.20-23 (.21 y .22 son
  control-2 y control-3) a TEST-NET-2, 198.51.100.20-23 (RFC 5737); .20 por una interfaz `dummy` propia (`as2`). El
  antispoof no cambia: fallaba el test. Corrección de A10 (`079ae8227`): `sh()` añade `2>&1` y el `2>/dev/null` de
  dentro no servía; ahora busca `" as2:"`.
- **#222, el R3** (`d347_veredicto_r3.py`, sha256 `dca0c501e344d4175d3405984fc1e5d8e7dbed3ee236eba99099c0719a045406`):
  DEBT-REINICIO-R3-DETALLE-TOPADO-001 (nueva DAY347). R3 del veredicto del reinicio (modo antes) por los contadores del
  firewall [REINICIO-R3-CONTADOR-D347]; `d300_reinicio_e2e.sh` espera `ESPERA_CORTE_S` (15) con el sniffer parado
  antes de marcar el corte (`marca corte`) [REINICIO-CORTE-D347]; `test_d303_veredicto_r3.sh` (9 casos, logs fabricados);
  `make test-veredicto-reinicio` (en el defender) y su paso del EMECAS, tras `test-vigilancia-disco`.

### Medido DAY347-348
- **Los tres EMECAS+++ de DAY348, VERDES** (production, desde cero):
  - #221 sobre `079ae8227`: **4h35m** (`emecas_20261206_063939.log`); antispoof 23/23; R3 de `antes` con 0 marcas tras
    el reinicio.
  - #222 sobre `cf2a05415`: **4h33m** (`emecas_20261206_150158.log`); `test_d303_veredicto_r3: 9/9 casos`; ningún
    `AVISO: sin marca corte`; espera con el sniffer parado, **20,3 s** (15 de `sleep` más las llamadas a la VM).
  - #223 sobre `5741fa012`: **4h32m** (`emecas_20261207_055153.log`); `test_auto_isolate`, `test_autonomy_subscriber` y
    `test_autonomy_e2e` `Passed`; R3 de `antes` con **6 marcas** tras el reinicio, todas explicadas por los contadores
    (frontera `alertas=13`, última 19). El EMECAS tiene ahora **56 pasos** (`test-veredicto-reinicio`).
  - Razón de las marcas después/antes (dato, no decide; banda de DAY300 1,15-1,40): `ordenada` 1,147 y 1,231, `kill9`
    1,222 y 1,163 (#222 y #223). Varía entre corridas; no se ve un efecto de la espera de 15 s.
- **EMECAS+++ de `abc2520da`, dos corridas, dos fallos ajenos al reactor**:
  - `emecas_20261205_085546.log`: FALLA en `test-firewall-e2e` a las 2h01m, `test_protegidos_antispoof_root`, `FALLA
    linea 158` (A8).
  - `emecas_20261205_124317.log`: `test-firewall-e2e` PASA; FALLA en `lab-e2e-reinicio-antes` a las 2h27m, R3.
  - En el log del firewall de la segunda, **0 líneas `autonomy_reactor`**: el código del PR no se ejecutó.
- **En el defender, con la rama del reactor** (antes de los EMECAS): `make pipeline-build` (production) salida 0;
  `test-firewall` y `test-components` 95/95; `test_auto_isolate` 16/16. En el entorno de Claude (g++ 13.3, `-O3
  -DNDEBUG -UNDEBUG`): 12/12 y 9/9 antes, 16/16 y 9/9 después; tres rojos a propósito (comentarios con comillas: cae
  T13; ejecutor por `popen`: cae T15 y el `touch` se ejecuta; la orden partida por espacios: cae T14). semgrep 1.188.0
  con `argus-taint.yml` y `--disable-nosem` sobre `autonomy_reactor.cpp`: 1 hallazgo antes, 0 después.
- **R3 (segunda corrida), con las copias de `logs/lab/day303/lab_reinicio_antes/`**: R1 8511+84 = 8595 = 8595. Tras el
  reinicio, 84 marcas del ml-detector, todas de origen protegido (192.168.100.12, el manager de Wazuh, → .1 por TCP),
  **28 por periodo, una vez por minuto**; el firewall detalló 10 `ALERTA_PROTEGIDO` por periodo (el tope,
  `anomalias_detalle_max`) y el R3 de DAY327 contaba esas líneas: 30. Contadores `[SOMBRA-DDOS] protegidos:` por
  periodo: 1-2 antes del corte (todas detalladas), 28/28/28 después (10/10/10 detalladas). Frontera: el primer resumen
  tras `linea_fw_parado` (641), línea 646, `alertas=9`, `drop_pendientes_fuera=0`, `drop_pendientes_episodio=8502`.
  Balance exacto: antes 8502 (FIN del ataque) + 9 + 0 = 8511; después 93 − 9 = 84 + 0 aislados. El veredicto actual
  sobre las copias reproduce el FALLA; el nuevo, PASA con esos números. `test_d303_veredicto_r3.sh`: 9/9 con el nuevo,
  2/9 con el actual (mawk 1.3.4, el awk del defender).
- **El corte del ml-detector salió bien por los datos, no por diseño**: último `[DDOS-V2]` antes del corte a las
  14:05:16.620 UTC; `sniffer_parado` a las 14:05:20.9 UTC; el periodo siguiente (hasta 14:05:26.6) no tuvo marcas. Los
  resúmenes del ml-detector van por temporizador cada 10 s (`kSummaryInterval`, `zmq_handler.cpp:213`); los del
  firewall, al llegar un evento si han pasado `resumen_s`, y antes de sumar ese evento.
- **Histórico del R3**: 36 corridas lo evaluaron, 2 FALLA (15-nov, la que llevó a `c8e21b4b`, y hoy); con el R3 de
  DAY327, 25 corridas y 1 FALLA.
- **Antispoof, de la hipótesis a la causa**:
  - Histórico: `FALLA linea` en 4 de 29 logs con el test (158 tres veces; 146 y 149 juntas el 1-dic). Ninguna de
    esas 4 corridas llegó al R3 (el EMECAS para en el primer fallo; `test-firewall-e2e` va antes que `lab-e2e`).
  - En aislado, con el test de siempre: 20/20 bien (y 20/20 en DAY343).
  - Con el diagnóstico, 200 corridas sin carga: **2 fallos**, los dos **un paquete de más** en `SPOOF-IF` (11 donde
    se esperaban 10; la relectura tras 1 s, igual). No es carga ni paquetes contados tarde (las dos hipótesis de antes).
  - `chronyc clients` en el defender: .21 y .22 consultan NTP (intervalos 2^8 y 2^7 s). Captura de 600 s en `eth2`, de
    .21/.22/.23 al defender: **5 paquetes, todos NTP** (3 de .22, 2 de .21).
  - Provocado: con un ping de control-2 al defender cada 0,2 s, **20 de 20 fallan** (en `SPOOF-IF`, de A2 a A8) y el
    ping pierde el **88 %** (el test enruta .21 por su veth); con el ping del client (.50), **0 de 20** y 0 % perdido.
  - Con el arreglo: `test-firewall-e2e` PASA (23/23); con el ping de control-2, **0 de 20** y **0 %** perdido; 200
    corridas sin carga, **0 de 200**.
- Un `tcpdump -i any` en el defender ve el tráfico etcd entre los nodos de control (`P`, para otro host): `eth2` está
  en modo promiscuo. Esos paquetes no llegan a `PREROUTING` (dato del kernel, no medido aquí).
- Mac: `AutoLogOutDelay` = 3600 (cierre de sesión tras 1 h sin teclado ni ratón; `caffeinate` no lo evita):
  desactivado por Alonso DAY347. `brew upgrade` del 4-dic: `python3` es el 3.15.2 de Homebrew.

### Deudas
- **DEBT-AUTONOMY-REACTOR-SAFEEXEC-002 — CERRADA** (#223): sin `system()` ni `nosemgrep` en el firewall.
- **DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 — CERRADA** (#221): causa medida (el test usaba IPs reales del lab) y
  arreglada en el test; el antispoof no cambia.
- **DEBT-REINICIO-R3-DETALLE-TOPADO-001 — CERRADA** (#222; nueva DAY347): el R3 contaba líneas de detalle topadas por
  periodo; ahora, los contadores.
- **DEBT-ML-RESUMEN-INTERVALO-JSON-001 — ABIERTA (nueva DAY347, menor)**: `kSummaryInterval` (10 s) del ml-detector
  está fijado en `zmq_handler.cpp:213`, fuera del JSON.
- **DEBT-REINICIO-R1-COLA-001 — ABIERTA (nueva DAY347, menor)**: R1 suma los `DROP=` de los resúmenes del firewall; un
  DROP después del último resumen no entra (con logs fabricados, 3 de cola dan diferencia 3). R1 no ha fallado nunca
  en los EMECAS guardados.
- **DEBT-TEST-IPS-REALES-LAB-001 — ABIERTA (nueva DAY347, menor)**: revisar los demás tests con root y los E2E que
  usen direcciones del lab como «de prueba» (lo que hacía el del antispoof).
- Dato (no deuda): tras el reinicio en frío, .12 → .1 dio 28 alertas protegidas por minuto el 5-dic; 0 y 6 en total
  en los EMECAS del 6 y el 7-dic; antes del corte, 1-2 por periodo. Sin medir por qué.

### Lecciones DAY347-348
- **En este repo `core.fileMode` es `false`**: git no ve el bit de ejecución, un fichero nuevo entra como `100644`
  aunque en el disco sea `-rwxr-xr-x`, y un `git diff --summary` vacío no demuestra que un parcheador conserve el modo
  (lo conserva en el disco): para eso, `ls -l` antes y después. Los 112 de `scripts/timebase/` son `100644` y se lanzan
  con `bash`.
- **Una rama con su EMECAS caído por causas ajenas**: arreglar esas causas en sus PR, mergearlos y traer main a la rama
  (`git merge main`, sin reescribir) antes de repetir su EMECAS (DAY348: tres EMECAS seguidos, verdes).
- **Un intermitente se provoca**: forzar la causa sospechada (ping de control-2: 20 de 20) con un control (el client:
  0 de 20). Repetir el EMECAS no dice nada nuevo.
- **Un test que toma direcciones reales del lab como «de prueba» recibe tráfico real**: TEST-NET (RFC 5737) o
  direcciones que no existan, e interfaces propias del test.
- **Un veredicto que cuenta líneas de detalle topadas falla en cuanto hay más que el tope**: contar con los contadores.
- **Un corte entre «antes» y «después» tiene que caer donde los dos logs lo permiten**: resúmenes por temporizador
  (ml-detector) y por evento (firewall); esperar más que los dos periodos con la fuente parada.
- **El diagnóstico antes que el arreglo**: partir los CHECK compuestos y escribir el esperado, el leído y una relectura
  convirtió «un fallo en la 158» en «un paquete de más, y no tarde».
- **`sh()` de un test puede añadir `2>&1`**: un `2>/dev/null` dentro no sirve; probar la comprobación con el mismo
  `sh()`.
- **Un filtro de `tcpdump` en una interfaz promiscua capta tráfico para otros hosts**: `-Q in` y el destino.
- **El EMECAS para en el primer fallo**: dos fallos en pasos distintos no pueden coincidir en los logs; su independencia
  no se mide así.
- **`timeout` sale con 124** al vencer; no es un error de la orden.
- **Un pie de fichero también lleva números**: un sha256 escrito sin calcular en el pie de un fichero (de Claude,
  DAY347) se corrigió en el mensaje; el sha256 se pega del cálculo, también ahí.
- **macOS cierra la sesión por inactividad aunque `caffeinate` impida dormir** (`AutoLogOutDelay`).

## DAY349 — cppcheck sobre todo el repo en `make audit-static` (#225) [CPPCHECK-TODO-REPO-D349]

### Hecho DAY349
- **#225** `fix/d349-cppcheck-todo-repo` (3 commits: `fe7b036ae`, `4afeae23b`, `79a215b86`; merge `362e7dfc7`):
  DEBT-AUDIT-CPPCHECK-TODO-REPO-001. `make audit-static` pasa cppcheck por **todo el repo**, sobre una copia de los
  ficheros trackeados en el disco del defender (`/tmp/argus-cppcheck-copia`, como `audit-taint`), con `CPPCHECK_FLAGS`
  en `contrib/audit/audit.mk`: `--library=googletest`, `--library=contrib/audit/argus.cfg` (nuevo: declara
  `bpf_object__for_each_program` de libbpf), `-i protobuf` (generado), `-i sniffer/src/kernel` (eBPF), `-j 2`. Fuera
  `AUDIT_DIRS`. Fuera dos ficheros muertos: `etcd-client/src/etcd_client_simple.cpp` (un script de bash con extensión
  `.cpp`, DAY57) y `ml-detector/tests/integration/test_ransomware_detector_integration.cpp` (no compilaba; su bloque del
  CMake, con `AND FALSE`, y su línea del resumen). `plugin_test_message.cpp` copia la anotación con `snprintf`.
  `contrib/audit/test_audit_static.sh` (14 casos) y `make test-audit-static` en el defender, paso del EMECAS (57 pasos).

### Medido DAY349
- **Antes, sobre todo el repo con los flags de siempre**: cppcheck 2.10 (defender), **7 `[error]` en 30 s**, 12 avisos;
  cppcheck 2.13 (entorno de Claude), 8 `[error]` en 28 s (el octavo, `protobuf/network_security.pb.h`: la 2.13 evalúa
  la comprobación de versión de protoc sin sus macros). Ninguno de código de producción: los dos ficheros muertos, tres
  `syntaxError` de `TEST_F` (tests de ipset del firewall), un `unknownMacro` de libbpf (`test_ddos_kernel_agg.cpp`) y
  un falso positivo `arrayIndexOutOfBounds` (`plugin_test_message.cpp`: el bucle se para en el `'\0'` de una cadena de
  13). El «16 `[error]`» de DAY346 no se reproduce: no quedó apuntado su comando.
- **Después**: `make audit-static` en el defender, **0 `[error]`**, 11 avisos (6 `assertWithSideEffect` en tests de
  `common/`, 5 `useInitializationList` en tests); con 2.13, 0 `[error]` en 48 s. `test_audit_static.sh`: 14/14 en el
  defender (2.10) y en el entorno de Claude (2.13); 4/14 contra main.
- **Cada configuración hace falta y basta**, medido en las dos direcciones: sin `argus.cfg`, `unknownMacro`; con él,
  no. Sin `--library=googletest`, `syntaxError`; con ella, no. Un `.cfg` que no existe hace fallar a cppcheck (rc 1,
  «Failed to load library configuration file»). Sin `-i protobuf`, la 2.13 vuelve a dar el `[error]` del `.pb.h`.
- **Los ficheros fabricados del test reproducen el error solo con la forma del real**: la macro de libbpf con una
  llamada detrás en la misma sentencia; `TEST_F` dentro de un namespace (los tres tests de ipset lo tienen en uno
  anónimo). Con una forma más simple, cppcheck no da error y el test no probaba nada (visto en la primera versión).
- En el defender: build production, `test-components` (9, 24, 13, 9 y 95), `make sign-plugins` y `plugin-integ-test`
  (TEST-INTEG-4a a 4e y TEST-INTEG-SIGN) en verde. Sin volver a firmar, TEST-INTEG-SIGN aborta (`Ed25519 INVALID`).
- **EMECAS+++** sobre `79a215b86`: **VERDE en 4h31m** (`emecas_20261207_122838.log`), 57 pasos;
  `test_audit_static: 14/14 casos`.

### Deudas
- **DEBT-AUDIT-CPPCHECK-TODO-REPO-001 — CERRADA** (#225).
- **DEBT-REPO-RESIDUOS-001**: fuera `etcd-client/src/etcd_client_simple.cpp` (#225).
- **DEBT-COMMON-CTEST-SIN-LANZAR-001 — ampliada DAY349**: 6 `assertWithSideEffect` en tests de `common/` (p. ej.
  `assert(recv_two(...))`): con `-DNDEBUG` la llamada desaparece con el `assert`. Arreglarlo con la deuda.
- **DEBT-AUDIT-EN-EMECAS-001 — ampliada DAY349**: `audit-static` (solo cppcheck) exige semgrep a través de
  `audit-tools`; decidirlo al meter `make audit` en el EMECAS.
- **DEBT-TEST-INTEG-SIGN-ABORTA-001 — ABIERTA (nueva DAY349, menor)**: con una firma que no corresponde al plugin,
  `test_integ_sign` aborta (`terminate called without an active exception`, rc 134) en vez de decir FAIL.

### Lecciones DAY349
- **La salida de `vagrant ssh -c` guardada desde una terminal lleva colores ANSI y `\r`**: `ctest` colorea al ver la
  terminal (`… failed\033[0;0m out of 9\r\n`) y un `grep` de varias palabras no la encuentra. Antes de buscar:
  `sed 's/\x1b\[[0-9;]*m//g'`. El log del EMECAS (con `nohup`) sale sin colores.
- **Compilar a mano un plugin invalida su `.sig`**: `make sign-plugins` antes de `plugin-integ-test` (el bootstrap
  del EMECAS firma tras compilar).
- **Un fichero fabricado tiene que reproducir el error sin la configuración**: medirlo antes de dar el test por bueno.
- **Un recuento se apunta con su comando**: el «16» de DAY346 no se pudo reproducir.
- **En el pie de un fichero, ningún sha256**: dos veces (DAY347 y DAY348) se escribió uno sin copiarlo del cálculo;
  el sha256 va solo en el mensaje, pegado de la salida.

## DAY350 — clang-tidy medido en los 12 componentes; dos fallos de tests que destapó: #227 y #228 [CLANG-TIDY-D350]

### Hecho DAY350 (dos PR, cada uno con su EMECAS; el tercero, el de clang-tidy, a medias)
- **#227** `fix/d350-safe-exec-nulo` (`7332c927a`; merge `e28e92cbb`) [SAFE-EXEC-NULO-D350]:
  `firewall-acl-agent/tests/unit/test_safe_exec.cpp`, `RejectsNullByteInArgument`: `"chain\x00evil"` →
  `"chain\0evil"` y dos `ASSERT` del dato (nulo en la posición 5, `evil` detrás). `\x00e` es un solo carácter, 0x0E:
  el único nulo era el terminador del literal, al final; el test no probaba el nulo interno que dice. Fallo del dato
  del test, no de `safe_exec`: el test viejo sí detectaba un `safe_exec` sin `is_safe_for_exec` (por el nulo final).
  La línea 48 (`"chain\x00null"`) está bien: `n` no es hexadecimal.
- **#228** `fix/d350-assert-crypto` (`8507e39c7`; merge `44f26caa5`) [ASSERT-CRYPTO-D350]: regla DAY144 en
  crypto-transport. `-UNDEBUG` en la macro `add_crypto_transport_test`; `#ifdef NDEBUG` → `#error` en `test_crypto`,
  `test_compression` y `test_integration`; en `test-libs`, `$(MAKE) crypto-transport-test` en vez de
  `ctest || echo "known LZ4 issues"` (tapaba cualquier fallo).
- **DEBT-AUDIT-CLANG-TIDY-001, en curso**: rama `fix/d350-clang-tidy` (local, sin subir), dos commits:
  `cce7aaa93` (clang-tidy opcional como semgrep: `make audit-clang-tidy-instalar`, `instalar_fijado` con las versiones
  de `provisioning/clang-tidy/PAQUETES`, en hold; `test-clang-tidy-instalar`, 20 casos, en el EMECAS) y `d4082bce7`
  (`set(CMAKE_EXPORT_COMPILE_COMMANDS ON)` en las 22 `CMakeLists.txt` de componente; ml-detector ya lo tenía).
  Preparado, sin aplicar: `d350_clang_tidy_target.py` (sha256 `8f24927d689317d883475d6255a4b5e6441869ddd53ee48e2ae815d9f67280bf`;
  para la rama con `git merge main` ya hecho): `.clang-tidy` en la raíz (`clang-analyzer-*`, `clang-diagnostic-*`,
  `bugprone-*` sin narrowing-conversions, branch-clone, reserved-identifier ni easily-swappable-parameters;
  `WarningsAsErrors: 'clang-analyzer-*'`, decisión de Alonso DAY350), `contrib/audit/clang-tidy-componentes` (12),
  `contrib/audit/clang_tidy_auditar.sh` (copia en el defender; fuera lo generado: unidades dentro de un build y
  `protobuf/`; falla con el analyzer o con una unidad caída sin diagnóstico), `test_clang_tidy_auditar.sh` (34 casos),
  `audit-clang-tidy` en `make audit`, `test-clang-tidy-auditar` en el EMECAS (59 pasos) y `PcapBackend final`. Más
  `git rm ml-detector/.clang-tidy` (vacío: con él, ml-detector ignoraría el de la raíz). Después: `make
  pipeline-build`, `make audit-clang-tidy-instalar`, `make audit-clang-tidy` (predicción: sin avisos del analyzer),
  commit y EMECAS.

### Medido DAY350
- **clang-tidy en el defender**: el snapshot 20261115 trae `clang-tidy 1:14.0-55.7~deb12u1`; instalarlo baja 3 paquetes
  (`clang-tools-14`, `clang-tidy-14`, `clang-tidy`), 7.981 kB, 39,2 MB en disco (`libllvm14` y `libclang-cpp14` ya
  estaban). Antes, solo ml-detector tenía `compile_commands.json`; con `d4082bce7` y `make pipeline-build`, los 12.
- **Qué da, 12 componentes, J=6 (el defender tiene 6 hilos)**: con los checks por defecto (112 del analyzer), **34
  avisos** fuera de lo generado: 3 del analyzer (2 `DeadStores` en tests de crypto-transport, 1 `VirtualCall` en
  `pcap_backend.cpp:27`) y 31 `clang-diagnostic-*` (código muerto, moves `= default` que quedan borrados,
  `,##__VA_ARGS__`). Con `bugprone-*`, **220 en nuestro código** (444 con lo generado de `protobuf/`): ruido masivo
  (narrowing 140, branch-clone 125, reserved-identifier 69, swappable 68, con lo generado) y **un fallo real**: el de #227.
- **Cuánto cuesta**: checks por defecto, 825 s de reloj en los 12 (507 s sin `tools`, donde `protobuf/network_security.pb.cc`
  se lleva 318 s; el de ml-detector, más de 612 s sin terminar); `bugprone-*`, 334 s. ml-detector: 248 s de CPU.
- **Los `DeadStores` eran los `assert` muertos de #228**: antes, flags `-DNDEBUG` (Release) y **0** textos de `assert`
  en los binarios de los tres tests (48 `assert` en el fuente); recompilados aparte con `-UNDEBUG`, los tres pasaban.
  Después: `-DNDEBUG -UNDEBUG`, textos presentes, `ctest` 5/5. Inventario del repo (por componente): el resto de tests
  con `assert` ya tenían su `-UNDEBUG`.
- **#227**: bytes del literal viejo `63 68 61 69 6e 0e 76 69 6c 00`. Con gtest fuera del lab: el test nuevo pasa; falla
  con un `is_safe_for_exec` que lo acepta todo y con el dato viejo. En el defender, `firewall_tests` 82/82.
- **`final` quita el `VirtualCall`** (clang-tidy 18, fuera del lab: 1 → 0); con el 14, pendiente de la corrida.
- **EMECAS+++**: `7332c927a` (#227) VERDE en 4h26m (`emecas_20261208_070506.log`); `8507e39c7` (#228) VERDE en 4h30m
  (`emecas_20261208_131418.log`), con `test_crypto`, `test_compression` y `test_integration` en `Passed` dentro de
  `test-libs`.

### Deudas
- **DEBT-AUDIT-CLANG-TIDY-001 — EN CURSO** (rama `fix/d350-clang-tidy`; ver arriba).
- **DEBT-CODIGO-AVISOS-CLANG-TIDY-001 — ABIERTA (nueva DAY350, menor)**: lo que señaló clang-tidy y no es un fallo
  (decisión de Alonso DAY350: solo apuntarlo). Código muerto: `benign_prob` (`internal_trees_inline.hpp:1586`),
  `internet_prob` (`traffic_trees_inline.hpp:1660`), `m_initialized` (`ransomware_detector.hpp:80`), tres miembros de
  `ransomware_feature_extractor.hpp` (185-187), `string_to_bytes`/`bytes_to_string` (`zmq_subscriber.cpp:26,30`).
  Moves `= default` que quedan borrados con un comentario que dice lo contrario (`zmq_pool_manager.hpp:42-43`,
  `ransomware_feature_extractor.hpp:67-68`). `staleness_timeout_sec_` (`autonomy_subscriber.hpp:89`) sin leer: la
  comprobación está en `main.cpp:867-875` con su copia del valor (dos sitios). `bugprone-exception-escape` en
  `config_loader.hpp` (probable falso positivo de clang-tidy 14 con nlohmann, sin medir).
- **DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 — ABIERTA (nueva DAY350, menor)**: en git hay artefactos de compilación:
  `plugin-loader/build-enterprise/` (`libplugin_loader.so.1`, `.so.1.0.0`, `Makefile`, `cmake_install.cmake`) y
  `ml-detector/build_detector_test/test_unit`.

### Lecciones DAY350
- **`\x` en un literal se come todos los dígitos hexadecimales que le siguen**: `"\x00e"` es 0x0E. Para un nulo, `\0`;
  y un test comprueba su dato antes de usarlo.
- **Un build Release de CMake añade `-DNDEBUG`**: los `assert` de un test desaparecen sin aviso. Se mide con
  `strings` del binario (un `assert` vivo guarda su expresión) y se blinda con `#ifdef NDEBUG` / `#error`.
- **clang-tidy hace `chdir` al `directory` de cada entrada de `compile_commands.json`**: una copia del build tiene que
  crear esos directorios («Cannot chdir», rc 134).
- **Un inventario por nombre de fichero choca entre componentes** (dos `test_compression`): buscar dentro de cada uno.
- **`grep -w` toma el `-` como separador**: `audit-clang-tidy` casa dentro de `audit-clang-tidy-instalar`.
- **El código de salida de una tubería es el del último**: `apt-get --assume-no … | tail` salió con 0.
- **Un comodín `/vagrant/*/*` recorre por vboxsf cada directorio** (`logs/correlation`): `con_limite` lo cortó (142).
- **No relanzar una medida que escribe en las mismas rutas con la anterior viva** (antes, «clang-tidy vivos: 0»).
- **Complejidad lineal también en las herramientas propias**: un `difflib.SequenceMatcher` sobre el `Makefile` no terminó.

## DAY351 — clang-tidy en `make audit` (#230): DEBT-AUDIT-CLANG-TIDY-001 CERRADA [CLANG-TIDY-D351]

### Hecho DAY351 (un PR, con su EMECAS)
- **#230** `fix/d350-clang-tidy` (punta `c29c4d9dd`; merge `1d4407afe`) [CLANG-TIDY-D350]: los dos commits de DAY350
  (`cce7aaa93`, `d4082bce7`), `git merge main` (`a7ac294a0`, sin conflictos) y tres más:
  - `e9c902f91`: `class PcapBackend final` (`sniffer/include/pcap_backend.hpp`); quita el `optin.cplusplus.VirtualCall`
    de `~PcapBackend()` (llama a `close()`, virtual). Nadie hereda de `PcapBackend` (`git grep`: solo comentarios y
    tres tests que lo usan).
  - `a0dbe3f88` (de `d350_clang_tidy_target.py`): `.clang-tidy` único en la raíz (`clang-analyzer-*`,
    `clang-diagnostic-*`, `bugprone-*` sin narrowing-conversions, branch-clone, reserved-identifier ni
    easily-swappable-parameters; `WarningsAsErrors: 'clang-analyzer-*'`), `contrib/audit/clang-tidy-componentes` (12),
    `contrib/audit/clang_tidy_auditar.sh`, `contrib/audit/test_clang_tidy_auditar.sh` (34 casos),
    `audit-clang-tidy` en `make audit` (`audit: audit-static audit-taint audit-clang-tidy`), `test-clang-tidy-auditar`
    en el EMECAS y `git rm ml-detector/.clang-tidy`. Los dos `.sh` entran como `100644`: se llaman con `bash`, como
    `test_audit_static.sh`.
  - `c29c4d9dd` (de `d351_deadstore_integration.py`): fuera `size_t original_size = data.size();` de
    `test_conditional_compression` (`crypto-transport/tests/test_integration.cpp:201`), que nadie leía.
- **EMECAS+++ de `c29c4d9dd`: VERDE en 4h26m** (`emecas_20261209_073038.log`): 59 pasos terminados
  (`grep -c '^\[EMECAS-PROGRESO\] ✅'`), `test-clang-tidy-auditar` con `34/34 casos`. `git diff --stat c29c4d9dd
  origin/fix/d350-clang-tidy`, vacío.
- Parcheadores: `archivo/parcheadores-d351` (`d350_clang_tidy_target.py`, `d351_deadstore_integration.py` y el de
  esta documentación).

### Medido DAY351
- **`make audit-clang-tidy-instalar`** sobre el defender de DAY350 (`vagrant halt` y `up`): bajó 1 paquete,
  `clang-tidy` 1:14.0-55.7~deb12u1, 5028 B; `clang-tools-14` y `clang-tidy-14` ya estaban (no se ha medido por qué).
  Debian LLVM 14.0.6, en hold.
- **1.ª corrida de `make audit-clang-tidy`** (J=6, `make pipeline-build` antes): **71 diagnósticos, 1 del analyzer**:
  `clang-analyzer-deadcode.DeadStores` en `test_integration.cpp:201` (`original_size`), `salida 2`, 710 s. El
  `VirtualCall` ya no sale con el `final` también con clang-tidy 14 (antes, medido con el 18).
- **Con el arreglo: 70 diagnósticos, 0 del analyzer**, `✅ sin avisos del analyzer`, `salida 0`, 686 s. Por check:
  14 `bugprone-macro-parentheses`, 13 `clang-diagnostic-gnu-zero-variadic-macro-arguments`, 12
  `bugprone-implicit-widening-of-multiplication-result`, 12 `bugprone-exception-escape`, 5
  `clang-diagnostic-unused-private-field`, 4 `clang-diagnostic-defaulted-function-deleted`, 3
  `clang-diagnostic-unused-result`, 2 `clang-diagnostic-unused-lambda-capture`, 2 `clang-diagnostic-unused-function`, 2
  `clang-diagnostic-unused-but-set-variable`, 1 `bugprone-suspicious-memory-comparison`. Por componente, lo más largo:
  etcd-server (20 unidades, 156 s), firewall-acl-agent (46, 139 s), sniffer (50, 129 s).
- **Corrección de DAY350**: «los `DeadStores` eran los `assert` muertos de #228» era cierto para uno solo. El otro,
  `original_size` sin leer, sigue con `-UNDEBUG` (no depende de `assert`).
- **Revisados, sin fallo**: los 3 `unused-result` (`test_crypto_transport.cpp:165` y `:173`,
  `test_integ_contexts.cpp:205`) son `decrypt` dentro de `EXPECT_THROW`; el `suspicious-memory-comparison`
  (`sniffer/tests/test_ddos_flow_snap.cpp:30`) es `mismos_bits()`, un `memcmp` de dos `float` a propósito (exige los
  mismos bits: distingue `-0` de `+0` y un NaN de otro).
- `make crypto-transport-test`: 5/5 `Passed` (`test_integration` incluido). `make test-components`: 95/95, pero no
  corre los de crypto-transport.
- El watch del EMECAS mostró `paso 42/57` en `test-clang-tidy-auditar` con 59 pasos en la corrida. Hipótesis, sin
  medir: el total sale de la corrida de referencia anterior (DEBT-EMECAS-PROGRESO-REFERENCIA-001).

### Deudas
- **DEBT-AUDIT-CLANG-TIDY-001 — CERRADA DAY351 (#230)**: `make audit-clang-tidy` en `make audit`; el analyzer, como
  error; `test-clang-tidy-auditar` en el EMECAS.
- **DEBT-CODIGO-AVISOS-CLANG-TIDY-001 — ampliada DAY351**: hoy, 70 diagnósticos con el `.clang-tidy` de la raíz
  (desglose arriba). Revisados y descartados como fallo: los 3 `unused-result` y el `suspicious-memory-comparison`.
  Quedan sin revisar uno por uno: `macro-parentheses`, `implicit-widening-of-multiplication-result`,
  `exception-escape` y los `clang-diagnostic-*` (los de DAY350 siguen apuntados ahí).
- **DEBT-AUDIT-EN-EMECAS-001 — la siguiente**: `make audit` en el EMECAS. Hoy pide semgrep (`audit-tools`, DAY349) y,
  desde #230, `make audit-clang-tidy-instalar` y `make pipeline-build` antes; `audit-clang-tidy` tardó 686 s.
- **DEBT-EMECAS-PROGRESO-REFERENCIA-001 — ampliada DAY351**: `/57` en el progreso con 59 pasos (ver arriba).

### Lecciones DAY351
- **Un test que lee el índice (`git ls-files`) se pasa después del `git add`**: antes falla aunque el disco esté bien
  (`raiz_unica`: el `.clang-tidy` nuevo sin trackear y el viejo con su `git rm`).
- **`make test-components` no corre los tests de crypto-transport**: van en `test-libs` (`make
  crypto-transport-test`); se busca `Test #N: <nombre> … Passed`, no el nombre en el build.
- **Un recuento atribuido a una causa se comprueba aviso por aviso** (DAY350: dos `DeadStores` dados por `assert`
  muertos; uno era una variable sin leer).
- **`git commit -m … -- <ruta>` confirma solo esa ruta**: el `git rm` que estaba en el índice siguió ahí para el
  commit siguiente.

## DAY352 — `make audit` en el EMECAS (#233) y la línea partida del sniffer (#232): DEBT-AUDIT-EN-EMECAS-001 y DEBT-SNIFFER-LOG-LINEA-PARTIDA-001 CERRADAS [AUDIT-EMECAS-D352] [DDOS-LINEA-ENTERA-D352]

### Hecho DAY352 (dos PR apilados, un EMECAS)
- **#233** `fix/d352-audit-emecas` (merge `e13b2dfc9`) [AUDIT-EMECAS-D352], decisiones de Alonso DAY352: la auditoría,
  pasos propios del EMECAS justo tras `test-all` (`audit-semgrep`, `audit-clang-tidy-instalar`, `audit`) y
  `test-audit-limites`; las herramientas, en el defender de cada corrida (siguen fuera de la provisión base); en
  `contrib/audit/audit.mk`, toda llamada al defender con su nombre y con límite.
  - `6fb3e6e5f`: `argus_audit_llamada_limite_s` en `all.yml` (entero [60, 7200]), validado por `lab_comun.rb
    audit-limite` (deja en la salida el valor aplicado y su origen); `test_lab_comun.rb` de 23 a 32 casos.
  - `1b0c4e6a2`: las 13 llamadas de `audit.mk` por `$(EN_DEFENDER)` (largas) o `$(EN_DEFENDER_CORTA)` (las 4 cortas,
    con `argus_lab_llamada_vm_limite_s`): `perl scripts/emecas/con_limite.pl <límite> vagrant ssh defender -c`. Antes,
    `vagrant ssh -c` sin VM (iba a la `primary`) y sin límite. Los cuatro pasos en el EMECAS (59 → 63);
    `contrib/audit/test_audit_limites.sh` (26 casos, Mac, sin VMs: cableado; un vagrant falso colgado, cortado por el
    límite; uno que contesta, pasa; el orden en el EMECAS; cada comprobación contra un fichero roto a propósito); los
    dos tests de semgrep, con la línea nueva de `audit-semgrep`.
  - `416e8e416`: el límite, de 1800 a 3600 (ver Medido).
  - `e715b6f83`: `git merge` de `fix/d352-sniffer-linea-entera` en esta rama (la pila).
- **#232** `fix/d352-sniffer-linea-entera` (`50d42322a`; merge `71717932f`) [DDOS-LINEA-ENTERA-D352]:
  `escribir_linea(os, linea)` en `sniffer/include/ddos_victim_board.hpp` (la línea con su `\n`, en un solo
  `os.write`: un `sputn`, un `fwrite` con el `FILE` bloqueado; el sniffer no llama a `sync_with_stdio`); las cinco
  líneas `[DDOS-ESTADO]` (tres a `cout`, dos a `cerr`), compuestas en un `std::ostringstream` y escritas con ella.
  `test_ddos_victim_board.cpp`, bloque 16 (5 casos: cuenta las escrituras en el `streambuf` de `cout` y `cerr`).
- **EMECAS+++ de `e715b6f83` (la punta de la pila): VERDE en 5h06m** (`emecas_20261210_133702.log`). Después, #232
  contra main y mergeado; #233, abierto después, contra main y mergeado. `git diff --stat e715b6f83 main`, vacío.
- Parcheadores: `archivo/parcheadores-d352` (`d352_audit_en_emecas.py`, `d352_audit_limite_3600.py`,
  `d352_sniffer_linea_entera.py` y el de esta documentación).

### Medido DAY352
- **Antes de tocar nada**, en el defender del EMECAS de `c29c4d9dd` (recién encendido; predicción escrita y cumplida:
  sin semgrep, sin sus reglas y sin clang-tidy; cppcheck, sí). Desde el Mac, con `time`: `make audit-semgrep` desde
  cero 42,7 s (67 paquetes; la rueda de semgrep, 74,7 MB de PyPI), `make audit-clang-tidy-instalar` 11,8 s,
  `make audit-static` 48,0 s, `make audit-taint` 43,8 s.
- **`make audit` con el cableado nuevo, fuera del EMECAS** (pipeline parado): salida 0 en 12m23,9s; clang-tidy 70
  diagnósticos, 0 del analyzer, 679 s (DAY351: 686 s).
- **1.er EMECAS+++ (`1b0c4e6a2`, límite 1800): FALLA en 3h06m**, paso 55 `lab-e2e` (`emecas_20261210_063934.log`).
  Antes, en verde: `audit-semgrep` 1m02s, `audit-clang-tidy-instalar` 18s, `audit` 23m48s (clang-tidy 1320 s, con el
  pipeline arrancado: 1,94 veces lo de fuera), `test-audit-limites` 13s.
  - Cayó en `lab-e2e-reinicio-ordenada`: **R2** (restauración) `restauradas=1 (1_bajo_presion=0)` con un volcado de
    parada de 1 bajo presión. R1 y R3 pasaron. En `logs/lab/day303/lab_reinicio_ordenada/sniffer.log`, líneas 615-616:
    `[DDOS-ESTADO] restauradas ✅ [etcd-client] Config uploaded successfully!` y, en la siguiente, `10 victimas (1 bajo
    presion) de …, volcado de hace 45 s`: la línea del sniffer, partida por la de etcd-client
    (`etcd-client/src/etcd_client.cpp:393`). La restauración fue bien; el veredicto lee la línea.
  - En los 63 logs del EMECAS guardados, 3 con `RESULTADO FALLA (reinicio`: este (R2, ordenada) y los del 15-nov y del
    5-dic (R3, reinicio antes): primera vez de R2. Predije R1 o R3: fallé.
- **Provocado** (fuera del repo, en el entorno de Claude: dos hilos sobre el `stdout` real, 200 000 líneas): con varios
  `<<`, el R2 no reconocería 24 559 (12,3 %); con `escribir_linea`, las 200 000. etcd-client sigue escribiendo su línea
  en dos trozos (texto y `std::endl`): la del sniffer puede salir detrás de su texto, entera (23 642 de 200 000 en el
  experimento); el veredicto la reconoce (no ancla al principio).
- `test_ddos_victim_board` contra el código anterior: fallan exactamente los 5 casos nuevos (10, 4, 4, 7 y 3 escrituras
  por línea); con el cambio, OK, 98 comprobaciones, sin avisos con `-Wall -Wextra`.
- `test_audit_limites.sh` contra el código de main: 16 fallos; pasan solo los rechazos de ficheros rotos y «el vagrant
  que contesta pasa» (cierto también con el código viejo); el vagrant colgado, sin límite, tardó 90 s (3 llamadas de
  30 s).
- **2.º EMECAS+++ (`e715b6f83`, límite 3600): VERDE en 5h06m.** `audit-semgrep` 1m08s, `audit-clang-tidy-instalar`
  19s, `audit` 25m52s (clang-tidy 1437 s: 2,51 veces de margen con 3600; con 1800 habría sido 1,25; 70 diagnósticos, 0
  del analyzer; cppcheck sin `[error]`, 11 avisos; semgrep limpio), `test-audit-limites` 14s: la auditoría, 27m33s.
  Los tres reinicios, `RESULTADO PASA`; R2 en el ordenado, `restauradas=1 (1_bajo_presion=1)`, y la línea 614 de
  `sniffer.log`, entera. Otros pasos: `vagrant-up` 26m55s, `vagrant-provision` 40m09s, `bootstrap` 30m10s,
  `test-all` 16m07s, `lab-e2e` 1h53m, `mitre-check` 11m56s.
- 5h06m frente a los 4h26m de DAY351: 40 min; 27m33s son la auditoría; el resto, repartido en pasos que el PR no toca
  (sin comparar paso a paso).
- Sin explicar, apuntado: clang-tidy contó 23 unidades en `common` fuera del EMECAS (sobre los builds de
  `c29c4d9dd`) y 21 en el 1.er EMECAS (builds desde cero); 70 diagnósticos en las tres corridas.
- Mac: `test-audit-limites` en verde también con el make 3.81 y el sed y grep BSD (el entorno de Claude tiene GNU make
  4.3).

### Deudas
- **DEBT-AUDIT-EN-EMECAS-001 — CERRADA DAY352 (#233)**: `make audit` en el EMECAS, con sus instalaciones y con límite
  en cada llamada al defender.
- **DEBT-SNIFFER-LOG-LINEA-PARTIDA-001 — abierta y CERRADA DAY352 (#232)**: las cinco líneas `[DDOS-ESTADO]` del
  sniffer, en una sola escritura. Fuera de esta deuda, sin medir: otras líneas del pipeline que se escriben con varios
  `<<` desde hilos distintos (la de etcd-client, por ejemplo); solo importan si algo las lee.

### Lecciones DAY352
- **Una duración medida fuera del EMECAS no vale para dentro**: clang-tidy, 679 s con el pipeline parado y 1320-1437 s
  dentro del EMECAS, con el pipeline arrancado. Un límite se fija con la medida del sitio donde va a correr.
- **Una línea de log escrita con varios `<<` la parte otro hilo**: se compone entera y se escribe de una vez; para
  verlo, se provoca con dos hilos y se cuenta.
- **Un test que busca un texto en la salida de `make` lo encuentra también en la orden que make imprime** (receta sin
  `@`): anclar al principio de la línea.
- **Comprobar un paso por su nombre no ve la orden que lanza** (un `audit` que lanzara `audit-static` pasaba): comparar
  la línea entera.
- **Una pila de dos PR sin reescribir nada** (DAY352, bien): la rama B incorpora A con `git merge`; EMECAS sobre la
  punta; A contra main y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.

## DAY353 — Lente E de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001: reglas ET Open de Suricata, del fabricante y comprobadas (#236) [SURICATA-REGLAS-D353]

### Hecho DAY353
- **#236** `fix/d353-lente-e-reglas-suricata` (`9c23e23d8`; merge `aa3906869`) [SURICATA-REGLAS-D353], decisión de
  Alonso DAY353: por defecto, las ET Open más recientes del fabricante (Proofpoint), sin imponer un conjunto propio; el
  admin elige qué activa con `/etc/suricata/{enable,disable,modify}.conf`.
  - `scripts/terceros/suricata_reglas_instalar.sh` (VM suricata, aprovisionador `install-suricata`; sustituye al bucle
    de `suricata-update` de DAY323), en un directorio temporal: tarball y `.md5` del fabricante por HTTPS (`wget
    --https-only`), el md5 del tarball tiene que ser el publicado (descarga y `.md5` juntos, 3 intentos: ET puede
    publicar entre una y otra); el tarball, en la caché de `suricata-update` con su nombre (md5 de la URL + nombre del
    fichero); `suricata-update --offline --no-test` (exige «Using latest cached version»); `suricata -T -S`; solo
    entonces, `suricata.rules` y `classification.config` a `/var/lib/suricata/rules/`, y una línea en
    `/var/log/suricata/argus-reglas.log` (fecha, URL, md5, sha256, bytes, líneas, activas).
  - `provisioning/suricata-reglas/URL`: la plantilla (`https://rules.emergingthreats.net/open/suricata-%VERSION%/
    emerging.rules.tar.gz`, la `DEFAULT_ETOPEN_URL` de suricata-update 1.2.7); solo ese dominio, un `%VERSION%` (de
    `suricata -V`), `.tar.gz`.
  - `scripts/terceros/test_suricata_reglas_instalar.sh` y `make test-suricata-reglas-instalar` (Mac, sin VMs ni red),
    paso del EMECAS tras `test-semgrep-reglas-instalar` (uno más que DAY352): 34 casos (URL, versión, nombre en la caché
    medido, md5 publicado, descarga con un `wget` de juguete: md5 distinto, ET publicando entre tarball y `.md5`, sin
    `.md5`, `.md5` con el nombre del fichero detrás, tarball vacío, `http://`; el cableado en el `Vagrantfile`); los 22
    rechazos, también contra funciones que lo aceptan todo.
- **EMECAS+++ de `9c23e23d8`: VERDE en 4h49m09s** (`emecas_20261211_080839.log`, 28/28 hitos).
- Parcheadores y medidas: `archivo/parcheadores-d353` (`d353_medir_reglas_offline.sh`, `d353_medir_test_rota.sh`,
  `d353_lente_e_parcheador.py` y el de esta documentación).

### Medido DAY353
- **Antes**, en el EMECAS verde de DAY352 (`emecas_20261210_133702.log`): un `Fetching https://rules.emergingthreats.net/
  open/suricata-7.0.10/emerging.rules.tar.gz` y ningún `Checking …md5`: las reglas entraban sin comprobar. Leído en
  `fetch()` de suricata-update (tag `1.2.7`, la de la VM): el `.md5` solo se consulta si ya hay copia en la caché, para
  decidir si se vuelve a bajar; una descarga nueva no se compara con nada.
- **VM suricata** (`apt-cache policy`): Suricata 1:7.0.10-1~bpo12+1 de `bookworm-backports` (la única versión en la
  tabla del snapshot `20261115T000000Z`: por eso entra sin `-t`; predije 6.0.x de main y fallé), suricata-update
  1.2.7-1+deb12u1 de `bookworm-security` (la 1.3.4 de backports, sin usar), libhtp2 0.5.50 de backports.
  `suricata-update list-enabled-sources`: ninguna (et/open por defecto). Caché: `f625293e2432dbf07497d06349de6f0b-
  emerging.rules.tar.gz`, el md5 de la URL (calculado).
- **Lo que publica Proofpoint** en `open/suricata-7.0.10/`: los tarball y zip, cada uno con su `.md5`; ningún `.sig`,
  `.asc` ni `.gpg`. El md5 viaja por el mismo HTTPS: detecta una descarga truncada o corrupta, no una manipulación; de
  quién viene lo dice solo el TLS de `rules.emergingthreats.net`.
- **ET cambia a diario**: md5 publicado el 11-dic `a68294f7…`; el de la caché del 10-dic, `343ebac0…`. Dos EMECAS no
  prueban las mismas reglas (aceptado: decisión de Alonso).
- **El flujo, en un directorio propio de la VM** (`d353_medir_reglas_offline.sh`): md5 igual al publicado al primer
  intento, sha256 `c39c70be1e15f95ed85c6d6327490d4c7d62ae6c84e69d9f3127a1916992219d` (5 694 818 bytes); `--offline`:
  «Using latest cached version», sin `Fetching` ni `Checking`; 69 658 líneas, 53 680 activas; `suricata -T` 0.
- **`suricata -T` rechaza** (`d353_medir_test_rota.sh`): con una regla con una palabra clave inexistente, salida 1 y
  `unknown rule keyword` con su línea; sin ella, 0 y «53680 rules successfully loaded, 0 rules failed».
- `test_suricata_reglas_instalar.sh` contra el `Vagrantfile` de main: 31/34, fallan exactamente los 3 del cableado;
  con el parche, 34/34 (también en el Mac: bash, LibreSSL, sed y grep BSD).
- **En el EMECAS**: 4 líneas `[SURICATA-REGLAS]` (md5 `a68294f7…` el publicado, sha256 `c39c70be…`, 69 658 líneas,
  53 680 activas, `suricata -T` sin fallos); la URL de ET, solo en esas líneas; `test-suricata-reglas-instalar` en 2 s.
  Arranque: «53680 rules successfully loaded» y **53 685** *signatures processed*: predije que coincidirían y no; la
  diferencia, las 5 reglas activas bidireccionales (`<>`), que Suricata cuenta como dos firmas internas (medido:
  `rule-files` solo con `suricata.rules`; 5 activas con `<>`).
- 4h49m09s frente a los 5h06m de DAY352 (sin comparar paso a paso; el PR añade un paso de 2 s).

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: lente E **hecha** (#236). Queda la F (caja de Vagrant sin
  `box_download_checksum`).

### Lecciones DAY353
- **Que una herramienta baje un `.md5` no quiere decir que lo compruebe**: se lee en su código para qué lo usa
  (suricata-update: solo para su caché) y se mira en el log qué hizo de verdad.
- **Antes de fiarse de la salida 0 de un validador, hacerle fallar a propósito** (`suricata -T` con una regla rota: 1).
- **Un recuento propio y el de la herramienta pueden contar cosas distintas**: Suricata cuenta dos firmas por cada regla
  `<>`; se mide la diferencia antes de dar uno por bueno.
- **apt sin `-t` instala de backports si es la única versión de la tabla** (`apt-cache policy` antes de predecir).
- **Un ayudante de test que compara la salida de `$(…)` exige también su código de salida**: vacío contra `''` pasaba
  (dos casos de rechazo en verde por error, vistos al correr el test antes de entregarlo).

---

## DAY354 — Lente F de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001: la caja de Vagrant no tiene hash del fabricante; excepción documentada [CAJA-VAGRANT-D354]

### Hecho DAY354
- Medida la lente F (en el entorno de Claude, sobre main `0a2ef61`): Debian no publica ningún hash de la caja
  `debian/bookworm64`, así que el plan de DAY340 («`box_download_checksum` con el hash que publica Debian») no tiene
  hash que comprobar.
- **Decisión de Alonso DAY354**: no se fija un hash propio de la caja. Un hash calculado por aRGus no es la garantía
  del fabricante, y ponerlo junto a los verificados se leería como si lo fuera. La caja queda como **excepción
  documentada** en el README (línea 87), con la razón; la salida es construir la caja desde la imagen oficial de
  Debian (DEBT-LAB-CAJA-PROPIA-DEBIAN-001, nueva).
- PR solo de documentación (README y BACKLOG), sin EMECAS.

### Medido DAY354
- **Dónde se declara**: `Vagrantfile` raíz, 6 veces (`box = "debian/bookworm64"`, `box_version = "12.20240905.1"`, líneas
  258, 1118, 1196, 1304, 1393 y 1507), sin checksum. Ningún fichero trackeado usa `vagrant box` ni `VAGRANT_HOME`:
  `vagrant destroy` no borra la caja de `~/.vagrant.d`, así que un `box_download_checksum` solo actuaría al bajarla en
  un anfitrión nuevo, no en cada EMECAS.
- **El metadato** (`vagrantcloud.com/api/v2/vagrant/debian/bookworm64`): la 12.20240905.1 trae, en sus dos proveedores
  (virtualbox y libvirt), `checksum: ""` y `checksum_type: "none"`. De las 12 versiones publicadas, solo la entrada
  libvirt de `12.20260519.1` lleva checksum (sha256); ninguna de virtualbox.
- **De dónde sale**: `vagrantcloud.com` redirige dos veces (302) hasta `api.cloud.hashicorp.com/vagrant-archivist`. La
  caja la aloja HashiCorp, no Debian.
- **La caja, bajada en el entorno de Claude**: 347 929 473 bytes (12,8 s), sha256 `631bd358…`; dentro, `Vagrantfile`,
  `box.ovf`, `box.vmdk` (1 320 878 080 bytes, `abe945cf…`) y `metadata.json` (`{"provider": "virtualbox"}`). Solo
  como registro de la medida: no se fija ni se usa para verificar.
- **Debian**: el wiki del equipo cloud (`Teams/Cloud/VagrantBaseBoxes`) lo presenta como trabajo en curso; quien
  mantenía las cajas lo dejó en 2025 (#1104105, abril; lista debian-cloud, agosto: los problemas al subir a HashiCorp
  Cloud Platform) y no hay `trixie64`.
- **La imagen oficial** (`cloud.debian.org/images/cloud/bookworm/latest/`, 85 enlaces): `SHA512SUMS` del fabricante
  junto a `debian-12-genericcloud-amd64` y `debian-12-nocloud-amd64` (`.qcow2`, `.raw`, `.tar.xz` y su `.json`). Ningún
  `.sign`, `.asc` ni `gpg` en el listado. Sin medir: si hay directorios con fecha para fijar una imagen y si el
  `SHA512SUMS` va firmado en otro sitio.

### Deudas
- **DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001**: lente F **medida**: no hay hash del fabricante; la caja queda
  como excepción documentada (README línea 87). Sigue ABIERTA solo por la caja, hasta DEBT-LAB-CAJA-PROPIA-DEBIAN-001.
- **DEBT-LAB-CAJA-PROPIA-DEBIAN-001 — ABIERTA (nueva DAY354, épica)**: la caja base del lab, construida desde la
  imagen cloud oficial de Debian, comprobada contra su `SHA512SUMS` y fijada por fecha; convertida a VirtualBox en el
  lab. Reproducir lo que trae la caja de hoy (usuario `vagrant` y su acceso, Guest Additions, el `grub` de DAY330) y
  medir la diferencia; cambia la base de las 8 VMs; su EMECAS. Va con la migración a Debian 13 (trixie), para la que
  Debian no publica caja; antes, medir si hay firma del `SHA512SUMS` y directorios con fecha. No antes de estabilizar
  (decisión de Alonso DAY353).

### Lecciones DAY354
- **Una lente que pide «el hash del fabricante» empieza midiendo si el fabricante lo publica** (aquí, `checksum_type:
  none` en el metadato): el plan de DAY340 lo daba por hecho.
- **Un hash propio no sustituye al del fabricante** (decisión de Alonso DAY354): fijado junto a los verificados, se lee
  como verificación oficial. Si no hay hash del mantenedor, se dice y se documenta la excepción.
- **`vagrant destroy` no vuelve a bajar la caja**: un checksum de descarga solo actúa en un anfitrión nuevo.

---

## DAY354 (continuación) — la web con lock, limpieza del repo, SECURITY.md y dos menores con su EMECAS [DOCS-CI-LOCK-D354] [LIMPIEZA-REPO-D354] [SECURITY-MD-D354] [APT-TMP-D354] [IRP-AUTOISO-D354]

### Hecho DAY354 (después del #238)
- **#239**: DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 **CERRADA**. Borrados seis ficheros que no llamaba nadie (`git grep` por
  nombre, vacío fuera de `docs/` y `site/`): `scripts/vagrant-provision.sh`, `scripts/install-ml-detector-deps.sh`,
  `scripts/install-sniffer-deps.sh` y su marca `sniffer/.deps-installed`, `setup_zeek_experiment.py` y
  `ml-training/scripts/Vagrantfile_optimized`.
- **#240**: DEBT-CI-DOCS-PIP-SIN-VERSION-001 **CERRADA**. `.github/workflows/docs.yml`: mkdocs-material desde
  `provisioning/mkdocs/requirements.txt` (cierre de 9.8.2, 29 wheels con sha256 para CPython 3.12 manylinux x86_64,
  medidos por pip download en Python 3.12 sobre Ubuntu 24.04 y por la API JSON de PyPI, 29 de 29 iguales),
  `--require-hashes --no-deps --only-binary=:all:` y `pip check`; Python 3.12; `actions/checkout` y
  `actions/setup-python` por commit (`11d5960a…`, v4.4.0; `a26af69b…`, v5.6.0).
- **#241** y **#244**: DEBT-REPO-PARCHEADORES-EN-MAIN-001 avanza: fuera de la raíz y de `tools/` 54 parcheadores ya
  aplicados (entre ellos `tools/fix_vagrantfile_day160.py` y `fix_firewall_odr.py`) y 4 scripts de un solo uso
  (`build-hostfile.sh`, `verify_host_gold.py`, `validate_correlation_v1_scaffold.py`,
  `tools/audit_config_boundaries.py`). Copia íntegra en `archivo/parcheadores-main-d354` (main en `91e829d`).
- **#243**: DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 avanza: fuera `ml-detector/build_detector_test/test_unit`, un
  ejecutable Mach-O compilado en el Mac (ya lo ignora `.gitignore:118`, `**/*_test`).
- **#242** (desde la web, Alonso) puso la plantilla de GitHub de `SECURITY.md`; **#245** la sustituye por la política
  real: solo `main`, reporte privado por GitHub con el arreglo dentro del aviso, acuse en 7 días, divulgación a 90,
  alcance y exclusiones; sin correo (decisión de Alonso DAY354: el contacto, por la plataforma). Private vulnerability
  reporting, **activado** (Settings, Advanced Security).
- **#246**: DEBT-TEST-APT-DEB-FIJADO-TMP-001 **CERRADA**. `limpio()` y el `trap` de salida de
  `test_apt_deb_fijado.sh` borran el `AO_DEB_TMP` del modo directo; caso nuevo `directo_sin_restos`.
- **#247**: DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 **CERRADA**. `isolate.hpp`: `auto_isolate` por defecto
  `false`, el valor de `config/isolate.json`; TEST-2a exigía `true` (el defecto equivocado) y ahora `false`; TEST-2e/2f
  leen el JSON del repo (`ARGUS_ISOLATE_JSON` por `target_compile_definitions`) y exigen que el defecto sea su valor.
- Los dos últimos, apilados (B incorpora A con `git merge`), con un solo EMECAS+++ **VERDE en 4h40m** sobre
  `681e9fbc1`.

### Medido DAY354
- **Qué está vivo en la raíz y en `tools/`** (main `91e829d`): 126 candidatos (`.py`/`.sh`/`.rb` de la raíz y el primer
  nivel de `tools/`); cierre transitivo de quién nombra a quién en los ficheros trackeados (sin `docs/`, `site/` ni
  `*.md`): 23 vivos y 103 muertos; de los muertos, 54 parcheadores por su nombre. Ningún glob los llama. Con los 54
  borrados, ningún fichero restante los nombra (0); con los 4, tampoco.
- **Los 45 muertos que se quedan**: 44 son la procedencia de la cabeza DDoS v2 y de las cifras de
  `docs/ml-heads/paper_apoyo_ddos_v2.md` (DAY270-294: `day287_*` a `day292_*`, `join_flood_escalation*.py`,
  `profile_flood_pcap.py`, `ddos_signature_l1.py`, `snap_ddos.sh`, `snap_delta.py`, `check_mldetector_backlog.sh`);
  `day292_consolidar.py` genera el consolidado `f3d6b261…` que declara `ddos_v2_forest_inline.hpp`. Y
  `tools/scaffold_adapter.py`, que citan los README de los adapters. Los scripts solos no reproducen: leen
  `logs/lab/day28x-29x/`, fuera del repo.
- **Entre los 23 «vivos» hay falsos**: los nombra un `scripts/<tema>/dNNN_*` probablemente muerto (`d303_cierre.py`,
  `d307_backlog.py`…), y `tools/provision.sh` sale vivo porque «provision» aparece en `provisioning/mkdocs`.
- **La web**: la ejecución 48953141476 del workflow (merge del #240): 29 `Collecting`, los 29 instalados idénticos al
  lock (`diff` vacío), `pip check` sin rotos, `success`. Al pasar el workflow por el parser de YAML: `- run: pip install
  … --only-binary=:all: -r …` sin comillas es un mapeo (`: ` dentro del escalar); va entre comillas.
- **`test-apt-deb-fijado`**: en el entorno de Claude, 2 temporales por corrida en `$TMPDIR` (69/69 casos). La primera
  versión del arreglo ponía `TMPDIR` dentro del temporal del test y falló en el Mac: **el `mktemp -d` de macOS no
  respeta `TMPDIR`** (con `TMPDIR=/tmp/x354` creó `/var/folders/…/T/tmp.…`). La segunda no depende de dónde nace el
  temporal: 70/70; en el Mac, `getconf DARWIN_USER_TEMP_DIR` con 1 `tmp.*` antes y 1 después; rota a propósito (sin el
  `rm` de `limpio()` ni el del `trap`): falla el caso nuevo y quedan 3 temporales.
- **`test_isolate_config`** (en el entorno de Claude, g++ con `-Wall -Wextra -Wpedantic`, spdlog y nlohmann): 32/32
  antes; 34/34 con el arreglo y 0 avisos; con el defecto en `true` a propósito, fallan TEST-2a y TEST-2f (2 de 34).
- **Otros defectos de `isolate.hpp` que no son los de `isolate.json`** (sin tocar): `isolate_interface` `eth0` frente a
  `eth1`; `whitelist_ips`, `whitelist_ports` y `auto_isolate_event_types`, vacías en el código y con valores en el JSON.

### Deudas
- **DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 — CERRADA** (#239).
- **DEBT-CI-DOCS-PIP-SIN-VERSION-001 — CERRADA** (#240).
- **DEBT-TEST-APT-DEB-FIJADO-TMP-001 — CERRADA** (#246).
- **DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 — CERRADA** (#247).
- **DEBT-REPO-PARCHEADORES-EN-MAIN-001**: avanza (raíz y `tools/`, #241 y #244). Quedan los ~185 `dNNN_*` de `scripts/`
  (calcular el cierre de las vivas incluyéndolos como candidatos) y los 44 de la evidencia DDoS v2, que no se borran.
- **DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001**: avanza (#243). Queda `plugin-loader/build-enterprise/`:
  `make test-dual-compilation` (`Makefile:1901`, fuera del EMECAS) hace `cd` a ese directorio y usa el Vault de
  desarrollo del defender (`127.0.0.1:8200`, `argus-dev-token`); medir antes si ese target sigue funcionando.
- **DEBT-PAPER-EVIDENCIA-DDOS-V2-001 — ABIERTA (nueva DAY354, menor)**. Decisión de Alonso DAY354: los 44 scripts de
  la raíz que sostienen la cabeza DDoS v2 y las cifras de `docs/ml-heads/paper_apoyo_ddos_v2.md` se llevan a un sitio
  propio, con sus targets en el Makefile y, como en `paper-artifacts/`, decidiendo qué datos pequeños se suben (hoy
  leen `logs/lab/day28x-29x/`, fuera del repo). Las rutas entre ellos (`day292_post.sh` → `day292_medir.py`…), medidas
  antes de mover.
- Pendiente de decisión de Alonso: los otros defectos de `isolate.hpp` distintos de `isolate.json` (ver Medido; una
  lista blanca vacía por defecto puede ser lo prudente o dejar sin SSH). `ml-detector/compile_test.sh` tampoco lo llama
  nadie.

### Lecciones DAY354
- **El `mktemp -d` de macOS no respeta `TMPDIR`** (crea en `/var/folders/…/T/`): un test que corre en el Mac no puede
  apoyarse en `TMPDIR` para encerrar los temporales; se comprueba que el temporal existe y que se borra, esté donde
  esté. Y en el Mac los temporales se cuentan en `getconf DARWIN_USER_TEMP_DIR`, no en `/tmp`.
- **En YAML, `: ` dentro de un escalar sin comillas lo parte**: un `run:` con `--only-binary=:all: -r` se pasa por el
  parser antes de entregarlo.
- **Antes de borrar un script muerto, mirar si es la procedencia de un dato publicado o por publicar**: «nadie lo
  llama» no basta (DAY354: 44 de 49 sostenían cifras de la cabeza DDoS v2).
- **«Nadie lo nombra» por subcadena da falsos vivos** (`provision` en `provisioning/`): sirve para no borrar de más, no
  para decidir que algo está vivo.
- **Un merge desde la web entre dos `git pull` (#242) trae cambios que no son de la sesión**: se leen en el stat del
  fast-forward antes de seguir.

## DAY355 — `build-enterprise` fuera del índice (#250) y lectura única de `isolate.json`, con `test-dual-compilation` fuera del repo (#251) [DUAL-COMP-D355] [IRP-CARGADOR-D355]

### Hecho DAY355
- **#250** (sin EMECAS; `test-dual-compilation` no está en él): DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 **CERRADA**.
  Fuera del índice los 4 ficheros de `plugin-loader/build-enterprise/` (trackeados desde `e87ae12c`, DAY162) y la
  línea `plugin-loader/build-enterprise/` en `.gitignore`; en `test-dual-compilation`, `set -o pipefail` (antes, el
  código de salida de `make … | tail -2` era el de `tail`), `vagrant ssh defender -c` y `mkdir -p` del directorio; y
  `make test-dual-compilation-receta` (Mac, sin VMs). Commits `58e688c28` y `cccfc0e78`; merge `7137e6a2f`.
- **#251** (un PR con cuatro deudas y un EMECAS, decisión de Alonso DAY355): commits `784b2aef8`, `b287ac5e4`,
  `567be9904` y `137de5e47`; merge `3f2ff2691`. EMECAS+++ desde cero sobre `137de5e47`: **VERDE en 5h03m**, 28 de 28
  hitos (`emecas_20261213_091947.log`); `git diff --stat 137de5e47 main`, vacío.
  - **DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001** (abierta y **CERRADA** DAY355). `common/include/argus/irp_config.hpp`
    (como `safe_exec.hpp`): `IsolateConfig`, sus validadores, `from_file` (lanza, para los tests), `cargar` (no lanza
    nunca), `avisos()` y `decidir()`. Lo usan `argus-network-isolate` y el `parse_irp` del firewall (antes, jsoncpp
    sin validar ni log). Decisiones de Alonso DAY355: defectos propios para los campos con datos del lab
    (`campos_con_defecto_propio()`): `isolate_interface` `""` (sin interfaz: el firewall no lanza el aislamiento, cuenta
    y avisa; `argus-network-isolate` sigue exigiendo `--interface`), `whitelist_ips`, `whitelist_ports` y
    `auto_isolate_event_types` `[]`; los demás, el valor del JSON (DAY308), comprobado por test. El firewall arranca sin
    `isolate.json` o con él roto (regla DAY291, antes no arrancaba: decisión DAY144) con `auto_isolate=false` y
    `[IRP-AVISO]` al arrancar y cada `protegidos.aviso_sec`. `config/isolate.json`: los valores del lab como ejemplo
    vivo y un `_comment_<campo>` por campo (formato, qué poner en una instalación, defecto).
  - **test-dual-compilation**: cada paso en `scripts/testing/dual_compilation.sh`, en el defender con `$(EN_DEFENDER)`
    (`con_limite.pl`, el límite largo de `all.yml`, 3600 s); compila en `/tmp/argus-dual-compilation/<paso>` del
    defender, vaciado al empezar, fuera del repo y de los build del pipeline; el `nproc` del defender; si `cmake` falla,
    enseña su salida.
  - **clean-host-builds**: también `plugin-loader/build-*`.
  - Arreglo durante la prueba (`137de5e47`): `lista()` y `avisos()` sin `const char* + std::string`.

### Medido DAY355
- **`test_isolate_config`** (entorno de Claude, g++ 13 con `-Wall -Wextra -Wpedantic -Werror`): 34 → 53 casos; contra
  10 variantes rotas a propósito (interfaz `eth0`, sin `SIN_INTERFAZ`, umbral con `<=`, avisos sin la interfaz, listas
  sin marcar descartes, rollback 301, `cargar` con `leido=true`, JSON sin un `_comment_`, sin `whitelist_ports` o con
  otra `table_name`), cada una falla donde le toca.
- **`test_irp_config_firewall`** (nuevo, GTest, 9 casos): desde DAY154 (`f27f3f9c`, la reescritura de
  `test_auto_isolate.cpp`) ningún test nombraba `parse_irp`, `should_auto_isolate` ni `check_auto_isolate`. Contra 6
  variantes rotas (`parse_irp` con `from_file`, sin contar `SIN_INTERFAZ`, `INTERNAL_THREAT` como `c2_beacon`, sin
  copiar la interfaz, sin avisos, umbral − 0,01), las 6 se ven. Una interfaz maliciosa (`eth1;reboot`) ya no llega al
  `execv` (antes, el firewall la pasaba sin mirar).
- **`test-dual-compilation-receta`**: 21 casos en #250 (contra main, 11 fallos: con `make` roto en cualquiera de los 4
  pasos, salida 0); 36 en #251 (contra la receta de #250, 15 fallos).
- **El build del defender**: GCC 12.2 con `-O3 -march=native -flto -Werror` (perfil production) daba
  `stringop-overflow` en `lista()` (`irp_config.hpp:128`, `(i ? "," : "") + std::to_string(v[i])`) y no enlazaban
  `firewall-acl-agent`, `firewall_tests` ni `test_irp_config_firewall`. En el entorno de Claude no se reprodujo: ni
  g++ 13 ni el g++ 12.4 de Ubuntu con los mismos flags. Con dos `+=`: `make pipeline-build` 0, `make test-components`
  96/96, `test_isolate_config` y `test_irp_config_firewall` `Passed`.
- **`argus-network-isolate` con `-O3 -flto -Werror`** (g++ 12.4, entorno de Claude): otro `stringop-overflow`
  (`__builtin_memmove`, `stl_algobase.h:434`), también con el código anterior a DAY355. No afecta: el Makefile lo
  compila en Debug con `-O0`.
- **`test-dual-compilation` en el lab** (defender del `vagrant up` de DAY355, con el Vault de desarrollo): salida 0,
  los 4 pasos OK; `git status` sin cambios; en `/tmp/argus-dual-compilation`, `common-off`, `common-on`,
  `plugin-loader-off` y `plugin-loader-on`, con `ARGUS_VAULT_ENABLED` OFF, ON, OFF y ON (en el plugin-loader,
  `UNINITIALIZED`: su CMake no lo declara con `option()`); `common/build` del pipeline, `OFF`.
- **En el EMECAS de #251**: `[CLEAN-HOST] PASA` (1); `test_irp_config_firewall` y `test_isolate_config` `Passed`; en
  `logs/lab/firewall-agent.log`, 32 `[IRP] [CONFIG]` (16 campos, dos arranques), 0 `[IRP] [CONFIG-DEFAULT]` y 0
  `[IRP-AVISO]`.
- **clang-tidy 18** (entorno de Claude, `.clang-tidy` del repo) sobre lo tocado: 0 del analyzer; un
  `bugprone-exception-escape` nuevo en el `main` de `test_isolate_config` (cuenta, no falla); los tres `empty-catch`
  de `argus-network-isolate` ya estaban.
- **El Mac tiene `nproc`** (`/usr/local/bin/nproc`): los pasos 1, 3 y 4 de la receta anterior, con `$$(nproc)` entre
  comillas dobles, compilaban en el defender con el número de hilos del Mac.

### Deudas
- **DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 — CERRADA** (#250).
- **DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001 — abierta y CERRADA DAY355** (#251). Cierra también lo pendiente de DAY354:
  los otros defectos de `isolate.hpp`.
- Lo que quedaba de `test-dual-compilation` (sin límite, `common/build` en ON tras los pasos 3 y 4, el `nproc` del
  Mac) y `clean-host-builds` sin `build-enterprise`: **hecho** en #251.
- El `stringop-overflow` de `argus-network-isolate` con `-O3 -flto`: no es deuda (ver DAY355, tarde).

### Lecciones DAY355
- **Probar con los flags y el compilador del perfil que va al EMECAS**: un test enlazado a mano sin `-O3 -flto` no ve
  los avisos que `-Werror` convierte en error; el `make pipeline-build` del defender, antes del EMECAS, lo cazó (la
  lección de DAY339, otra vez).
- **GCC 12.2 con `-O3 -flto` da `stringop-overflow` en `const char* + std::string`**: se escribe con `+=`. Ni g++ 13 ni
  g++ 12.4 lo reproducen: manda el compilador del defender.
- **`$(…)` entre comillas dobles en un `vagrant ssh -c "…"` se expande en el Mac**, no en la VM; lo que tenga que
  ejecutarse en la VM, en un script de la VM o entre comillas simples.
- **El log del EMECAS no dice sobre qué commit corrió**: se ata con el push antes de lanzar y `git diff --stat <commit>
  main` vacío al mergear.
- **Un parcheador que se niega porque el sha256 ya es el de llegada**: el cambio ya está en el disco; se comprueban los
  sha256 de llegada de todos los ficheros (`shasum -a 256 -c`) antes de commitear.
- **En `CMakeCache.txt`, una variable que el CMake no declara con `option()` sale como `UNINITIALIZED`**: el valor vale,
  el tipo no.
- **En un `git worktree`, `.git` es un fichero**: un parcheador que comprueba la raíz con `isdir(".git")` falla ahí.

## DAY355 (tarde) — el `stringop-overflow` de `argus-network-isolate` era del entorno de Claude; DEBT-LAB-RUNTIME-STANDARD-001, recuperada [RUNTIME-STANDARD-D355]

### Medido DAY355 (tarde)
- **El aviso no es nuestro ni existe en el defender**: en el entorno de Claude (g++ 12.4 de Ubuntu) la cadena entera
  está en `fmt` (`fmt/format.h:2792`, `assign` → `resize` → `grow` → `std::uninitialized_copy`). En el defender, con los
  flags del perfil production (`-O3 -march=native -DNDEBUG -flto -Werror`), `argus-network-isolate` compila: `make`
  sale con 0 (libfmt-dev 9.1.0+ds1-2, libspdlog-dev 1:1.10.0+ds-0.4). Decisión de Alonso DAY355: sin deuda propia.
- **Por qué compila en Debug**: el `-DCMAKE_BUILD_TYPE=Debug … -g -O0` de `argus-network-isolate-build` entró con el
  primer commit del binario (`6480e234`, 5-may, «ADR-042 IRP sesión 1/3»), sin motivo en el mensaje ni en los ADR-042.
  `argus-network-isolate-install` copia ese binario a `/usr/local/bin`: el que el firewall ejecuta como root.
- **DEBT-LAB-RUNTIME-STANDARD-001** (abierta DAY296, línea única del BACKLOG, nunca en el prompt): repaso de sus puntos
  sobre main `15455b30`, leyendo el código:
  - `argus-network-isolate` en Debug fijo: **sigue**; con los flags de production compila en el defender (arriba).
  - `build-debug` escrito a mano en el Makefile: **hecho** (0 apariciones).
  - `logging.level` de sniffer y ml-detector (hipótesis DEBUG): hoy `INFO` en los dos y `info` en el firewall.
  - Aviso periódico de `[CONFIG-DEFAULT]`: **hecho para el IRP** (#251, `[IRP-AVISO]`); en los demás, sin medir.
  - `firewall-acl-agent/include/crash_diagnostics.hpp.broken` y `firewall_observability_logger.hpp.broken`: **siguen**
    trackeados; nadie los nombra fuera de `docs/`.
  - PROFILE frente a `build-active` (DEBT-PROFILE-COHERENCE-001), la config del firewall por enlace en
    `/etc/ml-defender`, el doble vaciado por línea del logger del firewall y el `Permission denied` de `/vagrant/*.sh` en
    el client: sin medir.

### Deudas
- **DEBT-LAB-RUNTIME-STANDARD-001 — ABIERTA** (DAY296, recuperada DAY355; decisión de Alonso DAY355): entra en la lista
  de menores del prompt. Antes de programarla, medir los cuatro puntos sin medir.

### Lecciones DAY355 (tarde)
- **Una deuda que solo vive en una línea del BACKLOG se pierde** (DEBT-LAB-RUNTIME-STANDARD-001: de DAY296 a DAY355 sin
  nombrarse): al abrir una deuda, va también a la lista de «Lo siguiente» del prompt.
- **Al revés que por la mañana: un aviso del compilador de mi entorno puede no existir en el defender**: antes de
  abrir una deuda por un aviso, se mide con el compilador y las bibliotecas del defender.

## DAY355 (noche) — trabajo relacionado (Malcolm, Security Onion) y dos investigaciones [RELACIONADOS-D355]

### Decidido DAY355 (noche), en el PR de documentación de DAY356
- **README, «Related open-source work»** (antes de «Limitations»): Malcolm (cisagov; desarrollado en el Idaho
  National Laboratory; Apache 2.0) y Security Onion (Security Onion Solutions), solo con lo que dicen sus propios
  repositorios, y en qué se diferencia aRGus, sin competir. De Security Onion no se nombra la licencia: su README
  remite al fichero LICENSE sin nombrarla. Ninguno de los dos README describe bloqueo ni respuesta activa (no prueba que
  no lo tengan).
- **Fusión de lentes para decidir: no.** Ellos funden las señales para un analista que investiga después; en aRGus, el
  veredicto y la respuesta siguen saliendo del sensor propio y sus cabezas (latencia, dependencia de otra lente, medir
  cada lente por separado; fundir para decidir es hacerlas votar).
- **Exigir corroboración antes de aislar (IRP): descartado** por Alonso. Zeek no da veredicto (ve el 99,9 % del Neris,
  14 178 de 14 188, pero solo describe) y Suricata vio el 1,5 % (206 de 14 188, solo anomalías de protocolo): la
  corroboración casi nunca llegaría, justo en los ataques sin firma pública. Queda como pregunta abierta para la v2 de
  ransomware (prompt, punto 5).

### Investigaciones
- **RESEARCH-FIREWALL-LIBERACION-ASINCRONA-001 — ABIERTA** (decisión de Alonso DAY355; prompt, punto 11): soltar antes
  de tiempo del ipset de drop una IP inocente según lo que observen otras lentes, sobre todo Zeek. Caso que la motiva:
  componentes internos certificados que consultan el NTP y salían como falso positivo. Orden: medir la latencia de
  Zeek hasta poder consultarse y el primer escalón del castigo; definir el perfil inocente por componente certificado,
  empezando por el NTP; diseñar con límites (solo acorta el castigo, nunca lista blanca, nunca a reincidentes, queda
  en el log, la escalada sigue).
- **Consola de operación** (DAY296; prompt, punto 12): propia; antes de diseñarla, estudiar los paneles de Malcolm y
  Security Onion con preguntas concretas, no para copiarlos. Después del núcleo y de REA en Jenkins.

## DAY356 — DEBT-LAB-RUNTIME-STANDARD-001: partes a, b y c1 [RUNTIME-STANDARD-D356]

### PR
- **#254** (docs, sin EMECAS): ver la sección DAY355 (noche).
- **#255** (`fix/d356-runtime-standard`), EMECAS+++ **VERDE en 5h16m** sobre `858adb974` (`emecas_20261214_101058.log`,
  64 pasos; `git diff --stat 858adb974 main`, vacío):
  - **a** (`1d5432f26`): el logger de observabilidad del firewall vaciaba dos veces por línea (`std::endl` y `flush()`).
    Medido antes de tocarlo: 1000 líneas = 1000 `write` en los dos casos (el segundo vaciado no tenía nada que escribir);
    el cambio es de claridad. La cabecera no compilaba sola (le faltaban `<iostream>`, `<memory>` y `<stdexcept>`): el
    test la incluye la primera. `test_observability_logger` nuevo (12 comprobaciones: cada línea en el disco al volver
    `log()` con el logger vivo, formato, nivel, modo añadir, ruta imposible), probado contra variantes rotas (sin vaciado,
    4 fallos; sin filtro, 3; truncando, 1; sin clave=valor, 1; sin lanzar, 1; sin `<iostream>`, no compila; quitar
    `<stdexcept>` no lo ve: llega por otro `#include` de libstdc++). Fuera `crash_diagnostics.hpp.broken` y
    `firewall_observability_logger.hpp.broken` (nadie los incluía).
  - **b** (`0af6224fe`, `858adb974`): `argus-network-isolate-build` con `$(CMAKE_FLAGS)` (production por defecto; antes
    Debug `-O0` fijo desde `6480e234`); deja `CMAKE_BUILD_TYPE` y `CMAKE_CXX_FLAGS` del CMakeCache en el log. Sin `assert`
    en `argus-network-isolate` ni en sus cabeceras (el `-DNDEBUG` no deja nada sin comprobar). `make
    test-argus-network-isolate-perfil` (Mac, `make -n`, sin `--eval` por el make 3.81 del Mac) y su paso en el EMECAS,
    probado contra 5 Makefiles rotos. El 1.er EMECAS (`0af6224fe`) cayó en ese paso a las 2h24m: el `make -n` interior
    heredaba `PROFILE=production` del make del EMECAS por `MAKEFLAGS` y la variante `defecto_debug` salía buena; a mano
    pasaba. Arreglo: el make interior con `env -u MAKEFLAGS -u MFLAGS -u MAKELEVEL -u MAKEOVERRIDES -u PROFILE`.
  - Aviso de cmake al compilar `argus-network-isolate`: «Manually-specified variables were not used: CMAKE_C_FLAGS»
    (proyecto solo C++; inocuo).
- **#256** (`fix/d356-ruta-config-firewall`, `632b8e567` y `11d18b588`), EMECAS+++ **VERDE en 4h55m** sobre `11d18b588`
  (`emecas_20261214_184916.log`, 65 pasos; `git diff --stat 11d18b588 main`, vacío; el 1.er intento cayó por VirtualBox,
  ver abajo): **c1**, el firewall arranca con el JSON de `-c` y nada lo contradice.
  - Medido leyendo el código: cada componente leía su JSON por dos o más caminos (el `-c` y rutas `/etc/ml-defender/…`
    escritas en el SeedClient, el cliente etcd, `isolate.json` y las alertas del firewall). En el lab coincidían por los
    enlaces de `tools/provision.sh:1044`; con otro `-c`, un mismo proceso habría leído dos JSON sin avisar.
  - `alerting` del firewall: código muerto. `main.cpp` lo leía en silencio (`catch (...) {}`) de una ruta fija y después
    de construir el `BatchProcessor`; nadie leía `alerting_json` (`alert_client` se retiró: DEBT-ALERTING-VAULT-001).
    Fuera; si el bloque llega en el JSON, `[CONFIG-OBSOLETO] … motivo=sin_uso` (decisión de Alonso: opción b, retirar en
    un mantenimiento, DEBT-CONFIG-OBSOLETOS-RETIRAR-001).
  - El firewall ya exige su JSON bajo `/etc/ml-defender/` (`safe_path::resolve_config`, Consejo DAY125); el sniffer y
    ml-detector, no (c2). Por eso cuatro arranques del firewall no podían funcionar: `make run-firewall` (`/vagrant/…`),
    la unidad `ml-defender-firewall-acl-agent.service`, el alias del `Vagrantfile` y `scripts/run_lab_dev.sh`
    (`../config/…`); la unidad de producción (`/opt`) apuntaba a `/etc/ml-defender/firewall.json`, otro fichero. Los seis,
    con `-c /etc/ml-defender/firewall-acl-agent/firewall.json`.
  - Una ruta: absoluta y normalizada en `main.cpp`, con `[CONFIG] … campo=fichero … origen=-c|defecto`; la reciben el
    cargador, el plugin-loader, `EtcdClient` (nuevo parámetro; su semilla) y `ZMQSubscriber::Config::ruta_config` (el
    SeedClient del cifrado ML→firewall). Defectos en un único sitio: `kRutaConfigDefecto`, `kRutaIsolateDefecto`,
    `kPrefijoConfig` (`firewall/config_loader.hpp`). El SeedClient no deduce la semilla de la ruta del JSON
    (`identity.keys_dir`): pasarle el `-c` no mueve las claves.
  - `irp.isolate_json` (nuevo, con `_comment_isolate_json`): cadena no vacía bajo `/etc/ml-defender/`, normalizada; si
    falta, no es cadena, está vacía o sale del prefijo, el defecto con `[CONFIG-DEFAULT]` y `motivo=ausente|tipo|vacio|
    prefijo`, y el firewall arranca (regla DAY291).
  - `common/include/argus/config_log.hpp`: la línea clave=valor (claves y códigos fijos en español, `msg` siempre entre
    comillas, escapes para que una línea sea una línea, escrita de una vez).
  - Tests: `test_config_log` (16; 7 variantes rotas de la cabecera caen), `RutaIsolate` en `test_irp_config_firewall`
    (4; 7 cargadores rotos caen, entre ellos `/etc/ml-defender/../shadow` y `/etc/ml-defenderX/…`), `make
    test-firewall-ruta-config` (Mac; 8 copias rotas caen, una esconde un arranque con `--config=`) y su paso en el EMECAS.
    En el defender, antes del EMECAS: `pipeline-build` 0; `test-firewall` 98/98. En el EMECAS verde, el firewall dejó
    `[CONFIG] … campo=fichero … origen=-c`, `[CONFIG] … campo=irp.isolate_json … origen=json` y `[CONFIG-OBSOLETO] …
    campo=alerting motivo=sin_uso` (2 veces cada una en los logs leídos).
  - El 1.er `test-firewall-ruta-config` en el Mac falló en el repo: leía con `grep -rn` el disco, y en el Mac hay
    ficheros ignorados (`main.cpp.orig`, `zmq_subscriber.cpp.backup`…) con las rutas viejas; las ocho variantes caían
    por ellos y no por lo suyo. Ahora mira solo los trackeados (`git ls-files`).

### Caída de VirtualBox en el 1.er EMECAS de c1 (no es de c1)
- EMECAS de `11d18b588` lanzado a las 17:22: FALLA a las 18:01 en el paso 7 (`vagrant-provision`): `❌ [LAB-NTP]
  argus-wazuh: sin sincronizar con 192.168.100.1 en 30 s` (`Reach 0`). Primer `[LAB-NTP]` en 70 logs de EMECAS.
- Medido: el defender (192.168.100.1, el que sirve la hora) estaba en `poweroff`, como client, suricata y zeek. Los cuatro
  arrancaron bien en el paso 6 (`vagrant reload --no-provision`, «Machine booted and ready!») y se apagaron a la vez a
  las 17:55:28-29 (los `VBox.log`: defender abierto 17:52:13 + 3m16s, client 17:53:01 + 2m28s; apagado limpio,
  `PDMR3PowerOff`, `POWERING_OFF → OFF → DESTROYING → TERMINATED`; estado `poweroff`, no `aborted`).
- Causa: **`VBoxSVC` se cayó** a las 17:55:09 (`~/Library/Logs/DiagnosticReports/VBoxSVC-2026-12-14-175509.ips`:
  `EXC_BAD_ACCESS (SIGSEGV) KERN_INVALID_ADDRESS at 0x0`, hilo VBoxSVC → VBoxXPCOM → VBoxXPCOMIPCC → VBoxRT, sin
  símbolos). En ese momento Vagrant hacía la parada ACPI de `wazuh` dentro del reload, consultándola con `VBoxManage`
  cada segundo; `VBoxSVC.log.1` acaba, sin «Log closed», guardando `argus-wazuh.vbox`. Al perder su servidor, los seis
  `VBoxHeadless` en marcha se apagaron (17:55:28-29); un `VBoxSVC` nuevo arrancó a las 17:55:30 y el reload siguió con
  `wazuh` y los tres `control`. `vagrant reload` salió con 0 con cuatro VMs apagadas.
- Anfitrión: VirtualBox 7.2.10 r174163 (cask, desde el 17-jun), Vagrant 2.4.9 (desde sep-2025; plugins
  vagrant-disksize 0.1.3 y vagrant-reload 0.0.1), macOS 15.8.3, i9-9980HK, 32 GB. El `brew upgrade` reciente no tocó
  ni VirtualBox ni Vagrant. Único informe de caída de `VBoxSVC` entre los que conserva macOS. En las notas de la 7.2.12
  no hay nada de VBoxSVC, XPCOM ni macOS. Pruebas guardadas en `logs/lab/emecas/20261214T172159_emecas+++/` (`.ips`,
  `VBoxSVC.log.1`, `vbox_version.txt`).
- Decisión de Alonso: relanzar el EMECAS tal cual (18:48; VERDE en 4h55m, sin otro `.ips` de VBoxSVC); si se repite, abrir un issue en
  `github.com/VirtualBox/virtualbox/issues` (borrador redactado DAY356: versiones, secuencia de horas, pila, adjuntos).
- **DEBT-EMECAS-RELOAD-ESTADO-001** (nueva, menor): tras `vagrant-reload`, comprobar que todas las VMs de `EMECAS_VMS`
  están `running`; si no, fallar en ese paso diciendo cuáles y si `VBoxSVC` se reinició (hora de su `Log opened`, informe
  en DiagnosticReports). Hoy el fallo apareció cuatro minutos después, como uno de NTP.

### Decisiones de Alonso (DAY356)
- Unidades systemd: se quedan, instaladas y desactivadas. Prueba futura: arrancar el pipeline con ellas, parar uno y
  volverlo a arrancar (prompt, punto 13).
- El criterio de la ruta: cada proceso arranca con el JSON que recibe (el que generen Jenkins/Jinja/Ansible para cada
  instalación); el defecto solo si no llega. «JSON es la ley» (pidió una camiseta con el logo).
- `isolate.json`, por campo del JSON; ruta canónica `/etc/ml-defender/…` también en el lab; c partido al menos en c1
  (firewall), c2 (sniffer y ml-detector) y c3 (etcd-server), con tests y nada en silencio.
- Formato clave=valor para las líneas de configuración, pensando en un recolector tipo Kibana para muchas instalaciones
  (DEBT-LOG-ARQUITECTURA-001). Claves y códigos fijos y **en español** («mi español es tan importante o más que el
  inglés»); solo `msg` se traducirá, con un catálogo por `id` (DEBT-LOG-I18N-001, nueva; `log.idioma` con defecto `es_ES`;
  los logs y algún día la documentación oficial; las notas de desarrollo y del consejo, no). Las ~110 líneas existentes,
  al formato en la parte d.
- Bloques obsoletos del JSON: avisados (`[CONFIG-OBSOLETO]`) y retirados en un mantenimiento
  (DEBT-CONFIG-OBSOLETOS-RETIRAR-001, nueva: `alerting` del firewall, `rag_logger` y `scoring` de ml-detector).

### Nuevas
- **DEBT-CONFIG-OBSOLETOS-RETIRAR-001** (menor): retirar de los JSON y de las plantillas los bloques que ya no se aplican.
- **DEBT-EMECAS-RELOAD-ESTADO-001** (menor): ver «Caída de VirtualBox» arriba.
- **DEBT-LOG-I18N-001** (menor, sin prisa): catálogo de textos `msg` por `id` (gettext o JSON por idioma), `log.idioma`.
- Tarea del Mac: 28 ficheros ignorados `.orig`/`.backup`/`.bak` en `firewall-acl-agent` (copias viejas de fuentes;
  `git status --ignored --short firewall-acl-agent common`); inventario del repo entero y borrado por Alonso.

## DAY357 — DEBT-LAB-RUNTIME-STANDARD-001, parte c2 (#258), y fuera el cron de 72 h (#259) [RUTA-CONFIG-D357]

Dos PR apilados con un EMECAS+++ **VERDE en 4h56m34s** sobre `0cb6d4740` (66 pasos, `emecas_20261215_105858.log`);
`git diff --stat 0cb6d4740 main`, vacío tras los dos merges (`f51fe6bbd` y `4cc61da8f`). El primer intento
(`emecas_20261215_074702.log`) cayó a las 2h44m en `falco-silencio`, ajeno a los PR: ver abajo.

### Hecho DAY357
- **#258, c2: sniffer (eBPF y libpcap) y ml-detector arrancan con el JSON de `-c` y nada lo contradice.**
  - Antes: cargaban la configuración por una ruta y la semilla por otra, fija en el código; ml-detector arrancaba sin
    `-c` en tmux y en su unidad (`../config/…`, según el directorio de trabajo); las unidades de `/opt` apuntaban a
    `/etc/ml-defender/<fichero>` sin la carpeta del componente; el target de TSAN, a un `detector.json` que no existe.
  - `common/include/argus/ruta_config.hpp`, la regla común (también del firewall): con `-c`, ese JSON; sin `-c`, el de
    defecto con `[CONFIG-DEFAULT] … motivo=ausente`; `-c` vacío o fuera de `/etc/ml-defender/`, `[CONFIG-ERROR]` (nivel
    nuevo de `config_log.hpp`) y no arranca. La ruta resuelta llega al cargador, plugins, etcd y SeedClient.
  - Los inyectores de `tools/`, con la ruta de la misma cabecera. Fuera `CommandLineArgs` del sniffer (sin uso) y
    `scripts/run_sniffer_with_iface.sh` (nadie lo nombraba). `run-detector` y `run-lab-dev`, con sudo para ml-detector.
  - Tests: `test_ruta_config` (33 comprobaciones; 8 cabeceras rotas, caen) y `make test-ruta-config`, paso nuevo del
    EMECAS: busca los arranques en todos los ficheros trackeados (25), no en una lista, y prueba 16 variantes rotas.
- **#259: fuera el cron de 72 h** que reiniciaba ml-detector (`restart_ml_defender.sh`, DAY30). Desde DAY128
  (`33c54d61`) ml-detector corre como root y el cron corría como `vagrant`: ni lo paraba ni podía leer `seed.bin`. Sus
  «✅» no probaban un reinicio: solo miraba que hubiera algún `ml-detector` vivo.

### Medido DAY357
- Los tres JSON de `/etc/ml-defender/` son enlaces a los de `/vagrant` (`-ef`); `seed.bin`, 0400 de root.
- En el defender: `test-firewall` 99/99 (antes, 98); los tres procesos, con `origen=-c` en su log; en el lab nuevo,
  `no crontab for vagrant`.
- El 1.er `pipeline-build` cayó: ml-detector compila con `-Wsign-conversion` y `config_log.hpp` (de c1) convertía `char`
  a `unsigned char` sin decirlo. Ahora es explícito y `test_ruta_config` compila con esos avisos.

### DEBT-FALCO-FIM-COMO-SYSTEMD-001 (nueva, menor, ABIERTA)
- Falco 0.43.1 puede atribuir a `systemd` las lecturas de `wazuh-syscheckd` (el FIM de Wazuh) justo después de recargarse
  el agente: 12 CRITICAL falsos de `argus_lab_clave_leida_ajeno` en 4,3 ms (15-dic, 07:56:06 UTC) y `falco-silencio` en
  rojo. La regla reconoce al FIM por su ejecutable, y Falco le puso el de otro proceso.
- Medido: 1 de 41 corridas; Falco llevaba 22 min en marcha; 0 eventos perdidos en las 6 CPU (`counter_maps`, 13 425 514
  eventos); sin reproducir (600 procesos demonio, 300 con carga, todos bien). Pruebas: `logs/lab/day357` (en el Mac).
- Causa probable, leída en el código de Falco y no demostrada: en el informe a sus mantenedores. Aquí, sin detalle hasta
  que respondan.
- Falco no para el pipeline: solo avisa, y nada del repo actúa a partir de sus alertas.
- La regla no se toca mientras no se sepa reproducir. Si se repite, antes de destruir el lab: `journalctl` de
  `falco-modern-bpf` y `wazuh-agent`, `bpftool map dump name counter_maps` y comparar.

### Corrección a DAY356
- **El bloque `scoring` de ml-detector NO es obsoleto**: `zmq_handler.cpp` usa `divergence_warn_threshold` y
  `malicious_threshold`, y el cargador los exige; sin el bloque, ml-detector no arranca. Lo obsoleto son dos campos de
  dentro (`divergence_high_threshold`, `requires_rag_threshold`) y `rag_logger`, y ninguno está ya en los JSON del repo.
  De DEBT-CONFIG-OBSOLETOS-RETIRAR-001 solo queda `alerting` del firewall.

### Decisiones de Alonso (DAY357)
- Todos los componentes arrancan con su JSON, el que fabrica Jenkins para cada instalación, desde que nacen. Arrancar sin
  `-c` es solo para una prueba rápida: un admin no arranca sin el JSON de su entorno.
- Ninguna acción automática (matar, aislar, bloquear) se basa solo en una alerta de Falco.
- Avisar a los mantenedores de Falco.

### Nuevas
- **DEBT-FALCO-FIM-COMO-SYSTEMD-001** (menor): arriba.
- **DEBT-TSAN-INTEGRACION-SIN-SUDO-001** (menor): el paso de integración de TSAN del `Makefile` lanza sniffer y
  ml-detector sin sudo y con `|| true`; con `seed.bin` 0400 de root no deberían poder arrancar (leído, sin medir).

### Lecciones DAY357
- **Comprobar un `.cpp` con los avisos de SU CMake** (`target_compile_options`), además de los del perfil: una cabecera
  común se prueba con los más estrictos de quienes la incluyen.
- **Una lista de sitios hecha con un `grep` del patrón bueno no ve los malos** (los arranques sin `-c`): buscar el binario
  en posición de orden, y que el test lo busque en todo el repo.
- **Si Falco da un CRITICAL, mirar `proc.cmdline` además de `proc.exepath`**, y leer la regla antes de culpar al PR.
- **Antes de destruir un lab con un fallo raro, los contadores del kernel**: desaparecen con él.

## DAY357 (noche) y DAY358 — DEBT-LAB-RUNTIME-STANDARD-001, parte c3 (#262), y el R2 del reinicio (#261) [REINICIO-R2-VICTIMA-D357]

Dos PR apilados con un EMECAS+++ **VERDE en 5h05m35s** sobre `cddb31c00` (16-dic, de 04:25:26 a 09:31:01,
`emecas_20261216_042526.log`). El primer intento de c3 (`emecas_20261215_191025.log`) cayó tras 3h19m en
`lab-e2e-reinicio-ordenada`, por un criterio del veredicto y no por c3: ver #261.

### Hecho DAY357 (noche)
- **#262, c3: etcd-server con la regla común de ruta de config** (`argus/ruta_config.hpp`): `-c` manda; sin `-c`, defecto
  con `[CONFIG-DEFAULT]`; vacío o fuera de `/etc/ml-defender/`, `[CONFIG-ERROR]` y no arranca. `--check-config` acepta
  cualquier ruta, porque Ansible valida un temporal.
  - Su identidad Ed25519 sale del mismo fichero que `-c`. Antes, `component_config_path` era un directorio al que se le
    añadía `<componente>.json`, e ignoraba `-c`.
  - Todos los arranques del repo, con su `-c`; el JSON del smoke enterprise, en `/etc/ml-defender/smoke-enterprise/` solo
    mientras dura la prueba. Tests: `test_etcd_server_ruta` (12), `test_uses_the_given_file`, y `test-ruta-config` cubre
    etcd-server.
  - Con c3, los cuatro componentes (firewall, sniffer, ml-detector, etcd-server) cumplen la regla. De la deuda quedan d y e.
- **#261, el R2 del reinicio** (`d303_veredicto_reinicio.sh`, `ordenada` y `kill9`): exigía «1 bajo presion» a secas,
  suponiendo que en el lab solo lo estaría la víctima del ataque. Ahora `d300_reinicio_e2e.sh` copia el CSV de estado con
  el sniffer parado (`ddos_victim_estado_parada.csv`) y el R2 exige que se restauren las mismas cifras de la copia y que
  la víctima del ataque (192.168.100.1 proto 17) esté bajo presión en ella. Otra víctima bajo presión sale como dato, con
  su IP. `test_d303_veredicto_r2.sh` (17 casos; con el código anterior pasan 4), dentro de `test-veredicto-reinicio`.

### Medido DAY357 (noche) y DAY358
- La corrida caída: volcado de parada 11 víctimas (2 bajo presión) y restauradas 11 (2 bajo presión); R1 18633 = 18633;
  R3 razón 1,162. El sniffer hizo lo correcto.
- El R2 en los EMECAS guardados, hasta esa corrida: `ordenada`, 47 PASA y 2 FALLA (esta, y otra que perdió la cifra al
  restaurar, como la línea partida de DAY352); `kill9`, 47 PASA.
- **Sin saber: quién era la segunda víctima.** Se predijo .12 -> .1 TCP y no se confirmó: sus alertas son de unos 40 s
  después del reinicio. No se ha repetido en las dos corridas sueltas ni en el EMECAS.
- Con el R2 nuevo, en el EMECAS: `ordenada` 11/1 (volcado, csv y restauradas); `kill9` 10/1 (csv y restauradas).
- Una corrida suelta de `ordenada` dio en el R3 razón 1,088, por debajo de la banda orientativa de DAY300 (1,15-1,40, no
  decide; el criterio es 0,5).
- La huella de identidad del etcd-server de control-1, la misma antes y después de desplegar c3.

### DEBT-VAULT-SMOKE-SIN-VAULT-001 (nueva; CERRADA DAY359, #264 y #265)
- `test-e2e-vault` (Acto I) y `vault-fault-inject` (Acto III) salen verdes **sin usar Vault**: el etcd-server de
  `build-vault` carga la `libcrypto_provider` community de `/usr/local/lib`; su huella es la de la semilla local en dos
  corridas con semillas distintas en Vault; y la fase 4 de `vault-fault-inject` acaba en `; true`. Anterior a c3.
- Por partes:
  1. que los pasos fallen si no es Vault de verdad: exigir `[VaultProvider]`, huella distinta de la local y la fase 4 sin
     `; true`. Tienen que caer con el código de hoy;
  2. que el binario cargue la biblioteca con Vault sin instalarla encima de la normal;
  3. medir si la identidad sale de Vault y si aguanta su caída.

### DEBT-EMECAS-RUN-DOBLE-001 (nueva, menor; CERRADA DAY359, #266)
- `emecas_run.sh` impide lanzar dos corridas a la vez mirando solo si vive el lanzador, no el `make`. El 16-dic el
  lanzador de una corrida (04:10:04) había muerto con su `make` vivo, y a las 04:20:25 se lanzó otra: cayó en
  `vagrant-destroy` porque Vagrant tenía bloqueada `zeek`. Además la segunda se quedó con el registro de la primera
  (`emecas_progreso.txt`). Por qué murió el lanzador, sin medir.
- Arreglo: no lanzar si hay un `make emecas` vivo, y que `emecas_watch.sh` lo diga (con `nohup … > /dev/null`, el aviso
  del lanzador no se ve). Con su test.

### Otras nuevas
- **DEBT-TEST-PLANO-CONTROL-ROJO-001** (menor): `make test-plano-control` falla también en main limpio, por dos líneas de
  `scripts/terceros/etcd_instalar.sh` (14 y 91), falso positivo aparente. No está en el EMECAS.

### Lecciones DAY357-358
- **Un criterio de E2E comprueba lo que debe cumplirse siempre, no lo que suele pasar** («lo restaurado es lo guardado, y
  la víctima del ataque está ahí», no «hay una»). Así tolera el ruido del lab y además es más estricto.
- **«Es indeterminismo» solo vale después de mirar los datos**; no se relanza hasta que salga verde.
- **Antes de lanzar un EMECAS**: `ps -axo pid,ppid,pgid,lstart,command | grep '[m]ake emecas'` vacío.

## DAY358 (tarde) y DAY359 — DEBT-VAULT-SMOKE-SIN-VAULT-001 (#264, #265) y DEBT-EMECAS-RUN-DOBLE-001 (#266), CERRADAS [VAULT-VIGIA-D358]

Tres PR apilados con un EMECAS+++ **VERDE en 5h47m47s** sobre `ea8862f78` (del 16-dic 19:57:59 al 17-dic 01:45:46, 70 pasos,
`emecas_20261216_195759.log`). El primer intento (`emecas_20261216_135530.log`) cayó tras 3h04m51s en `test-vault-acto3`,
por un defecto del propio script: ver #265.

### Hecho
- **#264, Acto I de verdad** (`scripts/testing/vault_acto1.sh`, I1-I5): la `libcrypto_provider` con Vault se compila en
  `/tmp/argus-vault-smoke`, sin instalarla, y se carga con `LD_LIBRARY_PATH`. Se exige `[VaultProvider]`, huella distinta
  de la local, que cambie con otra semilla en Vault y que vuelva con la primera. `test-vault-acto1` (16 casos).
- **#265, el etcd-server ve caer y volver a Vault.**
  - Antes nadie llamaba a `refresh()` en producción: el bucle miraba `is_healthy()`, que solo cambia con `refresh()`. Y con
    la caché válida, `refresh()` daba sano. Una caída de Vault no se veía nunca.
  - Ahora pregunta cada `autonomy.vault_check_seconds` (30, [5, 3600]): NORMAL -> AUTONOMOUS con Vault caído aunque la caché
    valga, lo guarda en disco, repite el aviso cada `autonomy.notice_seconds` (300, [10, 3600]) y vuelve a NORMAL. La
    decisión, en una función pura (`etcd_server/vigia_vault.hpp`).
  - Publica DEGRADED si falla la derivación de claves (antes no). Probado solo con tests unitarios, no en el lab.
  - `started_with_cache` dice la verdad, y un AUTONOMOUS guardado en disco se deja en cuanto Vault responde.
  - El firewall, en AUTONOMOUS, avisa y no corta conexiones.
  - Acto III (`scripts/testing/vault_acto3.sh`, F1-F6): Vault colgado, de vuelta, token revocado, reinicio desde la caché
    con la misma huella, y sin caché no arranca. `test-vault-acto3` (14 casos).
- **#266**: `emecas_run.sh` no lanza con otro `make emecas` vivo aunque su lanzador haya muerto, y `emecas_watch.sh` lo dice.
  `test-emecas-run` (12 casos; con el código anterior pasan 5).

### Decisiones de Alonso DAY358
- Con Vault caído y caché válida: detectar, avisar y guardar el estado; el firewall no corta nada. DEGRADED sigue cortando.
- Un valor a cero o fuera de rango en `autonomy`: aviso en el log y el valor por defecto.

### Medido
- El `rc=141` del primer intento: SIGPIPE. El `printf` de bash hace una escritura por línea, y el servidor falso cerraba tras
  leer la primera. Con la carga no tenía que ver: 5 de 3000 veces sin carga. Ahora la petición va en una sola escritura y
  con SIGPIPE ignorada; el caso `salud_corta` fuerza el corte (el script anterior cae 3 de 3).
- Con Vault de verdad, la huella tras reiniciar desde la caché es la misma (`f3815b8854cf2c79`, 16-dic).
- El EMECAS tardó 42m12s más que el de `cddb31c00`. Los pasos con el firewall y el etcd-server en marcha, +6,4 %; el resto,
  +18,6 %; los tres tests nuevos, 93 s. No viene del cambio; por qué el Mac fue más lento, sin medir.

### Límites conocidos
- Una semilla nueva en Vault no cambia la identidad en uso hasta reiniciar el etcd-server.
- El aviso de autonomía al firewall va por un socket local, y en el lab el etcd-server está en control-N y el firewall en el
  defender: leído en el código, sin medir. **DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001** (nueva, ABIERTA): medir si llega y, si no,
  decidir por dónde.
- ADR-047, fila D (token expirado con Vault caído), dice «firewall defensivo»; la decisión de DAY358 es no cortar. El ADR,
  por poner al día.

### Lecciones DAY358-359
- **Un `rc` mayor que 128 es una señal (rc - 128)**: se mira antes de sospechar de los tiempos. Sospeché de una espera corta
  por la carga, y era SIGPIPE.
- **Un caso de test nuevo se prueba también contra el código de antes**: `salud_corta`, en su primera versión, pasaba con el
  script roto.
- **Para saber si un cambio frena, se compara con los pasos que no lo usan**, no solo con la corrida anterior.
- **Lo que nadie llama no protege**: la máquina de autonomía tenía sus tests en verde y en producción no se movía.

## DAY358 (noche) — dos líneas de investigación aparcadas para después del núcleo [INVESTIGACION-POSTNUCLEO-D358]

- **BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001 — APARCADA, prioridad MÍNIMA (pedida por Alonso DAY358)**: que la nube
  de aRGus una en el tiempo los casos que envían los agentes, reconozca variantes nuevas de una infección y separe las
  que no se parecen a nada. Trabajo asíncrono, nunca en los agentes. Es la fase que ADR-043 dejó fuera (`Campaign`).
  Disparo: núcleo estable y, en todo caso, después de julio de 2027. Ficha en
  `docs/backlog/BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001.md`.
- **BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001 — APARCADA, prioridad MÍNIMA (pedida por Alonso DAY358)**: comprobar si
  entrenar las cabezas con variantes que funcionan de ataques confirmados, ejecutadas como tráfico real en el lab, mejora
  la detección de ataques no vistos. Posible segundo paper. Depende de la anterior; mismo disparo. Ficha en
  `docs/backlog/BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001.md`.

## DAY359 — las 8 alertas de Dependabot sobre el lock de semgrep, revisadas [SEMGREP-DEPENDABOT-D359]

- **DEBT-AUDIT-SEMGREP-DEPENDABOT-001 — sigue ABIERTA, sin urgencia (revisada DAY359)**. Son las mismas 8 de DAY340
  (mcp 5, una de ellas alta; opentelemetry-api 2; wcmatch 1), todas en `provisioning/semgrep/requirements.txt`. No están
  en el pipeline: son de semgrep, que solo corre en `make audit` como `semgrep scan --metrics off`.
  - Medido en PyPI (17-dic-2026): la última es semgrep 1.189.0 (9-dic). Desde la 1.188.0 pide
    `opentelemetry-api~=1.45.2`, que corrige 2 de las 8. Las otras 6 siguen sin arreglo: aún fija `mcp==1.29.0` (hace
    falta 1.30.0) y `wcmatch~=8.3` (hace falta 11.2).
  - La alta es del cliente OAuth de mcp; nunca se ejecuta `semgrep mcp`.
  - Qué hacer: no mergear los PR de Dependabot sobre este lock (romperían la versión exacta que pide semgrep y los hashes
    medidos); dejar las alertas abiertas; subir semgrep cuando haya un EMECAS que compartir o cuando suelte `mcp`, con los
    hashes medidos otra vez por los tres caminos.
  - Al subirlo, corregir la cabecera del lock: dice «opcional, fuera del EMECAS», pero `audit-semgrep` es un paso del
    EMECAS desde DAY352.

## DAY359 (madrugada) — semgrep 1.189.0 (#270) y `/vagrant` igual en todas las VMs (#271) [MONTAJE-VAGRANT-D359]

Dos PR apilados con un EMECAS+++ **VERDE en 5h19m50s** sobre `3225ee7b0` (17-dic, de 03:36:19 a 08:56:09, 72 pasos,
`emecas_20261217_033618.log`). El anterior, de 70 pasos, tardó 5h47m47s.

### Hecho
- **#270, DEBT-AUDIT-SEMGREP-DEPENDABOT-001, sigue ABIERTA** [SEMGREP-1189-D359]: semgrep 1.187.0 -> 1.189.0 y
  opentelemetry 1.37.0 -> 1.45.3. Corrige 2 de las 8 alertas; quedan 6 (5 de `mcp`, 1 de `wcmatch`), porque semgrep aún fija
  esas versiones. El resto del lock sigue en las versiones de DAY340; salen `importlib-metadata`, `zipp` y
  `ruamel-yaml-clib`. La cabecera del lock ya dice que `audit-semgrep` es un paso del EMECAS.
- **#271, DEBT-LAB-RUNTIME-STANDARD-001, parte e, HECHA**: el `client` era la única VM sin `mount_options` en su
  `synced_folder`. Ahora monta `/vagrant` como las demás (`dmode=775,fmode=775,exec`).
  - `montaje-vagrant`, en el EMECAS tras `kernel-homogeneo` (30 s): en las 8 VMs lanza por su ruta un `.sh` que en git va en
    644, y exige 775 en él y en su directorio.
  - `test-montaje-vagrant` (Mac, 15 casos, 15 s): el `Vagrantfile` lo declara igual en todas, y la comprobación con un vagrant
    falso. Cae con el `Vagrantfile` anterior.

### Medido
- En el `client`, `scripts/fetch_neris.sh` se veía en 644 y no se podía ejecutar; en `suricata`, en 775. Los dos, `vboxsf`.
- `make montaje-vagrant` en el lab: el `client` en rojo y 7 en verde; tras el cambio y `vagrant reload client`, las 8 en verde.
- `audit-taint` con semgrep 1.187.0 y 1.189.0, fuera del lab: lo mismo con los dos (0 hallazgos con `argus-taint.yml` y con las
  reglas de C), y los dos cazan un fichero malo puesto a propósito. Con 1.189.0, limpio también en el defender.
- Los 67 hashes del lock, iguales a los de la API de PyPI. Ninguno retirado.

### Lecciones DAY359
- **Un lock se sube con el anterior como restricción** (`pip download -c`): resolver desde cero subía además paquetes que
  semgrep no pedía cambiar.
- **El cierre se resuelve con el Python de destino**: con un Python 3.13 y `--python-version 3.11` salió otra versión de
  `bracex` que con un Python 3.11.
- **Un montaje se comprueba ejecutando algo en él**, no leyendo el `Vagrantfile`.

## DAY359 — DEBT-LAB-RUNTIME-STANDARD-001, parte d: la configuración, en clave=valor y con resumen [CONFIG-REGISTRO-D359]

Seis PR apilados (#273-#278) con un EMECAS+++ **VERDE en 5h44m38s** sobre `bedc7dbbe` (17-dic, de 15:59:35 a 21:44:13, 74 pasos,
`emecas_20261217_155934.log`). El anterior, de 72 pasos, tardó 5h19m50s; los dos pasos nuevos son `test-nombre-proceso` y
`emecas-config-resumen` (6m48s).

### Hecho
- **La regla del JSON, una sola vez**: `common/include/argus/config_registro.hpp`, con un lector para nlohmann y otro para
  jsoncpp. Cada campo se dice una vez, con su origen: `[CONFIG] origen=json`, `[CONFIG-DEFAULT] origen=defecto motivo=...` o,
  si no hay defecto posible, `[CONFIG-AVISO] origen=ninguno` (decisión de Alonso DAY359). Mientras quede algo por arreglar, una
  línea `[CONFIG-RESUMEN]` al arrancar y cada `config_avisos.repetir_segundos` (defecto 3600, en [60, 86400]).
- **Campos dichos con el JSON del lab** (`make test-config-resumen`): ml-detector 18, sniffer 36, firewall 56 y etcd-server 40.
  En los tres primeros, 8 son del bloque `etcd`; en el firewall, 16 son de `isolate.json` (`isolate.*`).
- **etcd-server**: los campos que fija cada despliegue siguen siendo fatales; `--check-config` rechaza también los avisos.
- **Dos defectos de operación, arreglados**: `status-lab` buscaba `firewall-acl-agent` con un nombre de más de 15 caracteres, y
  había patrones que se encontraban a sí mismos (`test-nombre-proceso`, en el EMECAS); la sección DDOS-PROTEGIDOS de la guía.
- **EMECAS**: paso nuevo `emecas-config-resumen`, antes de `mitre-check`. Y `test-libs` lanza los 5 tests de `etcd-client`:
  hasta hoy solo `test_hmac_client`; el transporte mTLS y el lector del bloque `etcd` quedaban fuera.

### Abierto
- **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 — ABIERTA, GRAVE (nueva DAY359, decisión de Alonso)**: hay campos que, si faltan, no
  dejan arrancar, contra la regla de DAY291, y muchos no parecen usarse. ml-detector tiene 182 obligatorios; 116 no aparecen
  por nombre en ningún otro fichero (recuento por nombre, por confirmar uno a uno). Firewall y sniffer, sin contar. En orden:
  1. Recuento en ml-detector, firewall y sniffer: qué campos, cuáles se usan, y si tienen defecto, rango y aviso.
  2. Los que no usa nadie desaparecen del código y de los JSON.
  3. Los que quedan, con defecto, rango y aviso; en las plantillas conservan sus valores actuales.
  4. `autonomy.whitelist_cidrs`: por defecto, las tres redes privadas, con esas máquinas bien vigiladas.
- **Valores optimizados según el hardware — SIN ADR; después de la anterior (decisión de Alonso DAY359)**: los calculan
  Jenkins/Jinja/Ansible, no el código. Ningún ADR trata ese plan. Piezas que debe juntar: ADR-041 (aceptación de hardware),
  ADR-034 (topología declarativa), ADR-006 (umbrales al JSON), BACKLOG-BENCHMARK-CAPACITY-001, la calculadora de despliegue y
  el barrido de `flow_table` por instalación. Por ahora solo hay un hardware medido: el laboratorio.
- **DEBT-VAULT-ENTERPRISE-SMOKE-VM-001**: el etcd-server `build-vault` de los Actos I y III provoca CRITICAL de Falco después
  del paso `falco-silencio`, así que el EMECAS no los ve. Se mira con esa deuda.

### Lecciones DAY359 (tarde)
- **Seis PR abiertos a la vez contra main y mergeados en orden** (#273-#278): bien; al mergear uno, el siguiente
  muestra solo lo suyo. Al final, el árbol de main es el del commit del EMECAS.
- **Comparar siempre el `--stat` del commit con el esperado**: el commit del sniffer faltaba y lo delató el del firewall.
- **Tener un test no es pasarlo**: los de `etcd-client` existían y el EMECAS no los lanzaba.

## DAY360 — DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en ml-detector: fuera lo que no se usa y ningún campo impide arrancar [CONFIG-RETIRADOS-D360]

Seis PR apilados (ramas `fix/d360-retirados-1` a `-6`) con un EMECAS+++ **VERDE en 5h30m53s** sobre `c27240046` (18-dic, de
15:57 a 21:28, 74 pasos, carpeta `logs/lab/emecas/20261218T155710_emecas+++`): 13m45s menos que el de DAY359.

### La regla (decisiones de Alonso DAY360)
- Lo que usa el código y está en el JSON, se queda. Lo que está en el JSON y no usa el código, sale del JSON; si un JSON
  antiguo lo trae, `[CONFIG-OBSOLETO]` dice que es candidato inmediato a borrarse y ruega abrir una PR contra la plantilla de
  la que sale. Salir solo en el log o en el banner no cuenta como uso.
- Si el valor del JSON falta o no vale (tipo, rango, formato), se aplica el defecto del código (el mismo valor que trae el
  JSON de referencia) con `[CONFIG-DEFAULT]`, y el proceso arranca igual. En el log, cada campo con el valor que se aplica.
- **La única excepción, las cabezas**: o están en el JSON con todo lo suyo (enabled, threshold y, en level1, rutas e
  inferencia) o no están. Sin bloque no se configura, no se le aplica ningún defecto y no participa en la inferencia: una
  instalación puede llevar DDoS y ransomware, y otra internal y web. Una ruta de modelo no tiene defecto: `enabled: true` sin
  ruta válida es como `enabled: false`, y se avisa.
- Los rangos del código son límites de cordura, provisionales («valores naive»). El valor de cada instalación, y que la
  combinación funcione, lo eligen y comprueban la provisión (Jenkins/Jinja/Ansible) y, antes, la experimentación.
- ZeroMQ se queda como funciona en el lab, y esos son los defectos: entrada PULL `connect` a `tcp://127.0.0.1:5571`,
  salida PUB `bind` en `tcp://0.0.0.0:5572`, HWM 1000, linger 100 ms. El tipo de socket lo fija el código.
- Booleanos y `logging.level`: lo que acepten la librería de configuración y la de log (mayúsculas o minúsculas).

### Hecho
- **Medido con el compilador**: los miembros de la configuración, marcados `[[deprecated]]`: 0 usos de 116 fuera del
  cargador (control: 892 avisos; `main.cpp.o`, `zmq_handler.cpp.o` y `config_loader.cpp.o` recompilados).
- **Retirados del JSON** (ramas 1-5): `print_config`; 34 campos de `zmq`, `transport` y `threading`; los metadatos de las
  cabezas embebidas (volverán con su v2); `processing`, `backpressure` y la mayor parte de `monitoring`; `profiles`,
  `logging` sobrante, `protobuf`, `security`, `performance`, `onnx_runtime_version`, las copias de la raíz (`inference`,
  `feature_extraction`, `degraded_mode`, con valores distintos de los de `ml`) y tres rutas de `identity`;
  `scripts/apply_detector_config_corrected.sh`. El banner ya no imprime valores del JSON que nadie usa: dice PULL/PUB,
  ChaCha20-Poly1305 + LZ4 siempre (CryptoTransport, ADR-013) y las cabezas embebidas como tales. `kRetiradosD360`: 87
  entradas, cada una con su `[CONFIG-OBSOLETO]`.
- **Cada cabeza en su bloque** (rama 6): el umbral entra en el bloque de su cabeza; `models_base_dir` e `inference`, en
  `ml.level1`. Los campos en el sitio antiguo (8, en `campos_movidos()`) salen con `[CONFIG-OBSOLETO]` y de ahí no se leen.
  `ml.level1.features_count` sale del JSON: el número de rasgos lo dice el modelo ONNX (`get_num_features()`).
  `[CONFIG] … id=CFG_NO_CONFIGURADO` para una cabeza sin bloque; `[CONFIG-AVISO] motivo=sin_cabezas` si no queda ninguna.
  `Registro::no_configurado()` es nuevo en `config_registro.hpp` (solo añade).
- **Fuera `get_required` y `get_optional`** (rama 6): los 17 campos que, si faltaban, no dejaban arrancar siguen la regla
  común, con su formato, rango y defecto documentados en el `_doc` de su bloque. `ddos_dataset_writer` ya no se lee en
  silencio. Con el JSON del lab, ml-detector dice 35 campos con `[CONFIG] origen=json` (DAY359: 18) y 0 defectos.
- **Dos fallos escondidos, arreglados**: un `mode` distinto de `connect` hacía `bind` sin avisar («Connect», «conect»); y
  `logging.level: "INFO"` caía en silencio al defecto, así que un `"DEBUG"` no habría hecho nada.
- **Tests**: `test_config_retirados` (186 casos), `test_config_cabezas` (58) y `test_config_campos` (96), con GCC y clang;
  cuatro mutaciones a propósito, las cuatro detectadas. La suite de ml-detector pasa de 15 a 17.

### Abierto
- **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 — ABIERTA, GRAVE**: ml-detector, HECHO. Quedan el firewall y el sniffer, con el mismo
  método. En el firewall no hay `get_required`: sus paradas son `autonomy`/`whitelist_cidrs` y las 5 comprobaciones de
  `validate_config`. `autonomy.whitelist_cidrs`, por defecto las tres redes privadas, con esas máquinas bien vigiladas.
  Por mirar: `identity.public_key`, `private_key` y `seed_bin`, probablemente también en los JSON de los otros componentes.
- **DEBT-ZMQ-TOPOLOGIA-DISTRIBUIDA-001 — NUEVA DAY360 (decisión de Alonso), cuando haya un lab con máquinas reales**: solo
  se ha probado el modo pseudodistribuido (VMs en el mismo hardware). Para el distribuido de verdad (1:N, N:M): construir el
  endpoint con tres campos (transporte, IP y puerto), con el endpoint completo como prioridad si viene; tipos de socket
  configurables (SUB o PULL de entrada, PUB o PUSH de salida); `ipc://`, que dio problemas en su día, sin saber bien por qué;
  y los valores dulces de cada combinación. Se averigua experimentando; la combinación la elige y comprueba la provisión.
- **Rangos provisionales**: los de los JSON son de cordura. Los buenos saldrán de experimentar en un lab mayor; van con el
  ADR de los valores optimizados por hardware, que sigue sin existir y va después de esta deuda.
- **Un fichero que no es JSON impide arrancar** (decisión de Alonso DAY360: se queda así). Validarlo, con reglas, es cosa
  del despliegue: va con DEBT-CONFIG-CHECK-001 (`--check-config`) y DEBT-CONFIG-JINJA2-PIPELINE-001.
- **DEBT-ML-SIN-CONTRAPRESION-001 — NUEVA DAY360**: el JSON prometía `backpressure` (cortacircuitos, reintentos) y
  `security.input_validation`, pero el código no tiene nada de eso; se quitaron del JSON. ml-detector no tiene hoy
  contrapresión, cortacircuitos ni validación de entrada configurable. Hermana de DEBT-SNIFFER-UNBOUNDED-QUEUES-001.
- **Cabezas embebidas sin certificar**: ransomware, traffic (web) e internal van compiladas en el binario; del JSON solo
  leen `enabled` y `threshold`. Sus metadatos estaban mal y se quitaron; los necesarios se decidirán con su v2.
- **DEBT-SNIFFER-VALIDACION-MUERTA-001 — NUEVA DAY360**: `validate_config`, `validate()` e `is_valid()` del sniffer no los
  llama nadie. Se mira con el recuento del sniffer.

### Lecciones DAY360
- **El compilador mide el uso mejor que un grep**: `[[deprecated]]` en cada miembro y contar los avisos, con un control
  que demuestre que el aviso salta. Un grep por nombre se equivoca con nombres repetidos y con lo que solo sale en el log.
- **Un nombre retirado puede volver con otro significado**: `ml.level2.ransomware.threshold` era un umbral falso (rama 2) y
  ahora es el de verdad; si se hubiera quedado en la lista de retirados, habría avisado de un campo bueno.
- **Un test se prueba rompiendo el código**: cada test nuevo, con una mutación que debe detectar.
- **«Si no es A, es B» es un defecto silencioso**: el modo de ZeroMQ y el nivel de log lo tenían.

## DAY361 — DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en el firewall: fuera lo que no se usa, ninguna lectura en silencio y ningún campo impide arrancar [CONFIG-RETIRADOS-D361] [CONFIG-CAMPOS-D361] [CONFIG-ARRANQUE-D361]

Cuatro PR apilados (#287-#290, ramas `fix/d361-fw-retirados-1` a `-4`) con un EMECAS+++ **VERDE en 6h02m55s** sobre
`8d998a4fe` (19-dic, de 11:33:53 a 17:36:48, 74 pasos, carpeta `logs/lab/emecas/20261219T113353_emecas+++`); main en
`48813adea`, `git diff --stat 8d998a4fe main` vacío. Las mismas reglas que en ml-detector (sección DAY360).

### Decisiones de Alonso (DAY361)
- `autonomy.whitelist_cidrs`: si falta, no es una lista, está vacía o UN solo elemento no es un CIDR, la lista entera
  toma el defecto (las tres redes privadas) con `[CONFIG-DEFAULT]`; nunca se aplica a medias ni con el valor malo.
- `ipsets.blacklist` ausente: defecto con aviso (los valores del JSON del lab), no `return 1`.
- `ipsets.*.comment` pasa a booleano: el texto no se escribía en ningún sitio; solo encendía la extensión de comentarios.
- `alerting` sale ya del JSON (volverá con Jenkins si hace falta) y el alias `permanent_after_strikes`, también: un alias
  en la configuración induce a error.
- Cada componente lleva su propio EMECAS (no se junta el del firewall con el del sniffer).
- La variante libpcap del sniffer lleva su propia deuda (DEBT-SNIFFER-LIBPCAP-CAMPOS-001, abajo).

### Hecho
- **Medido con el compilador** (método de DAY360): 118 miembros de la configuración marcados `[[deprecated]]`, compiladas
  las 11 fuentes del binario (control: 0 avisos sin marcas); 38 sin ningún uso fuera del cargador. Una segunda pasada,
  marcando los structs a los que `main.cpp` copia (`ZMQSubscriber::Config`, `IPSetConfig`, `FirewallConfig`,
  `BatchProcessorConfig`, `RecidivismConfig`), encontró tres más: `iptables.rate_limit_connections` (se copiaba y nadie
  lo leía), `iptables.enable_rate_limiting` (solo avisaba de que no se crea nada) y los dos `transport.*.algorithm` (solo
  salían en el log).
- **Rama 1** (#287): fuera del JSON y del código los campos sin uso, con `[CONFIG-OBSOLETO]` si un JSON antiguo los trae
  (`kRetiradosD361`, revisado antes de leer nada; `ipsets.*` vale para cualquier ipset): los bloques `component`,
  `validation`, `metrics`, `health_check`, `performance`, `security`, `debug`, `testing` y `alerting`, y los campos sueltos.
  `firewall.json` pasa de 340 líneas a 156 con `wc -l` (163 con los `_doc` de las ramas 3 y 4; el fichero no acaba en
  salto de línea, así que son una más de las que cuenta `wc`). `config_resumen_vm.sh`: «C1 ningún
  campo obsoleto» en el firewall.
- **Rama 2** (#288): fuera el bloque `ipset` en singular (el JSON no lo trae desde DAY52; el cargador lo seguía leyendo).
  `validate_config` comprobaba el nombre del set en ese bloque muerto y siempre pasaba; con `"set_name": "x;y"` en
  `ipsets.blacklist` el firewall cargaba. Desde aquí se valida en cada ipset de `ipsets`. La lista de retirados, 53.
- **Rama 3** (#289): los 26 campos que se leían en silencio (`get_optional`) pasan a la regla común, con formato, rango y
  defecto en el `_doc` de su bloque (rangos de cordura, provisionales). Tres defectos del código no eran los del JSON:
  `zmq.topic` (`"BlockRequest"` en el código, `""` en el JSON: sin el campo, el firewall se habría suscrito solo a ese
  prefijo), `logging.file` y `transport.*.enabled` (`false` en el código, `true` en el JSON). Igualados al JSON.
- **Rama 4** (#290): ningún campo impide arrancar. `autonomy` y `whitelist_cidrs` (decisión de arriba), `ipsets.blacklist`
  existe siempre, `set_name` y `chain_name` con su defecto (otro ipset sin nombre válido no se crea, con
  `[CONFIG-AVISO]`), `comment` booleano. Fuera `validate_config`, `fail_fast`, `get_required` (0 llamadas),
  `get_optional`, `parse_string_array` y los `is_valid()`/`validate()` que devolvían siempre verdadero. Solo impide
  arrancar el fichero que no se abre, no es JSON o está fuera de `/etc/ml-defender/`. En el log, `whitelist_cidrs` sale como
  `[a,b,c]` sin comillas (con comillas, el registro las escapaba y la línea no se leía).
- **Tests**: `test_config_retirados` (75), `test_config_campos` (69) y `test_config_arranque` (21), nuevos;
  `test_config_firewall` (288), `test_config_loader_setname` (8) y `test_parse_autonomy_cidr_injection` (5), reescritos
  (los ataques siguen: el valor malo nunca se aplica); `test_irp_config_firewall` (13). Con GCC y clang (los de gtest, con
  GCC). 13 mutaciones a propósito, las 13 detectadas.
- **En el EMECAS**: `emecas-config-resumen`, el firewall con su JSON de verdad: 88 líneas `[CONFIG] origen=json` (64 del
  cargador, 8 de `etcd`, 16 de `isolate.json`), 0 defectos, 0 avisos, 0 obsoletos; C2, RESULTADO PASA.
- **1.er intento del EMECAS, caído por VirtualBox** (no por la pila): paso 7 `vagrant-provision`, rc 1, a las 11:01.
  `VBoxSVC` se cayó a las 10:58:06 (`VBoxSVC-2026-12-19-105806.ips`, copia en `logs/lab/day361/` del Mac), después de que el
  reload volviera a arrancar defender, client y suricata (`VMStateChangeTime` 10:55:58, 10:56:37 y 10:57:19, en
  `poweroff`); el reload salió con 0. Es la segunda vez (DAY356): según la decisión de Alonso de DAY356, toca abrir el issue
  en `github.com/VirtualBox/virtualbox/issues` (borrador de DAY356) y sigue DEBT-EMECAS-RELOAD-ESTADO-001.
- Duración: 32 min más que DAY360, en `bootstrap` (+12m00s), `audit` (+6m53s), `lab-e2e` (+4m15s) y `vagrant-provision`
  (+2m19s); sin investigar.

### Abierto
- **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 — ABIERTA, GRAVE**: ml-detector (DAY360) y firewall (DAY361), HECHOS. Queda el
  sniffer. Primera pasada del recuento, medida DAY361 en la copia de Claude (420 miembros marcados en
  `StrictSnifferConfig`, `SnifferConfig`, `FastDetectorConfig` y los parámetros; 24 fuentes, 0 avisos sin marcas):
  - La configuración se copia tres veces: JSON → `SnifferConfig` (`config_manager.cpp`) → `g_config` (`config_types.cpp`)
    → otro `SnifferConfig`, `FastDetectorConfig` y `ThreadingConfig` (`main.cpp`), que son los que usan `RingBufferConsumer`
    y `ThreadManager`. Además, `capture.filter` lo lee `main.cpp`, `deployment` `DualNICManager` y `fast_detector`
    `config_types.cpp`, cada uno por su cuenta.
  - De 166 miembros de `g_config`, 78 sin uso fuera de la copia; de 77 valores que copia `main.cpp`, 41 van a miembros
    que nadie lee. Sin uso: `processing`, `auto_tuner`, `protobuf`, `logging`, `security`, `backpressure`,
    `sniffer_time_windows`, `transport` (la compresión y el cifrado van siempre), casi todo `monitoring`, `kernel_space`,
    `capture`, `zmq` y `deployment`, y `component`.
  - Se pisan: el perfil activo sobrescribe `capture.interface`, `threading.total_worker_threads` y
    `threading.cpu_affinity.enabled`. `network.output_socket.high_water_mark` y `socket_type` no se usan (manda
    `zmq.connection_settings.sndhwm`; el tipo lo fija el código).
  - Impiden arrancar: el fichero; `capture.filter` (`mode` o `default_action` fuera de lista, `whitelist` sin
    `included_ports`); `RingBufferConsumer::validate_configuration` (`ring_consumer_threads` ≤ 0,
    `batch_processing_size` = 0, `push_sockets` ≤ 0); `ebpf_program` si no carga; `identity` sin `component_id` o
    `keys_dir`. Predicción sin medir: un tipo equivocado en cualquiera de los unos 179 `.get(...).asX()` lanza y el
    sniffer no arranca.
  - Falta antes de la tabla final: el recuento campo a campo con script, los usos que solo salen en el log, y medir la
    predicción del tipo equivocado con un test.
- **DEBT-SNIFFER-LIBPCAP-CAMPOS-001 — NUEVA DAY361 (decisión de Alonso: deuda propia)**: `sniffer-libpcap`
  (`main_libpcap.cpp`) lee su `sniffer-libpcap.json` por su cuenta con nlohmann: de 68 campos usa 7
  (`capture.interface`, `timeout_ms`, `buffer_size_mb`, dirección y puerto de salida,
  `monitoring.alerts.max_drop_rate_percent`; `logging.file` solo se imprime). Sin `[CONFIG]`, en silencio, y un tipo
  equivocado lanza y no arranca. El EMECAS ni la compila ni la arranca (solo `bootstrap-x86-libpcap`,
  `pipeline-start-x86-libpcap` y `test-replay-neris-x86-libpcap`). Hermana de DEBT-VARIANT-B-CONFIG-001 (DAY141, cerrada:
  le dio su JSON propio). Mismo método, con su propio EMECAS.
- **DEBT-CONFIG-ENDPOINT-TCP-COMUN-001 — NUEVA DAY361, menor**: la comprobación `tcp://host:puerto` está copiada en el
  firewall (`endpoint_tcp`) y en ml-detector (`endpoint_tcp_valido`); a `common/`, cuando se toque ml-detector.
- **DEBT-PAPER-EVIDENCIA-DDOS-V2-001** (DAY354), decisiones de Alonso DAY360: después del firewall y del sniffer, y con un
  README que explique cada script «para la posteridad» (de dónde salen, qué mide cada uno, qué lee, cómo se encadenan y qué
  cifra del paper sostiene). Medido DAY360: 45 ficheros `day287_*` a `day294_*` (32 `.sh`, 13 `.py`); el EMECAS no usa
  ninguno; `scripts/timebase/lab_corrida.sh` y `lab_frio.sh` llaman por su ruta en la raíz a `day288_esperar_estable.sh` y
  `day289_dataset_writer.py` (irían a `scripts/timebase/`). Destino sin decidir: `paper-artifacts/ddos-v2/` o
  `scripts/ddos_v2/`. Propuesta de Claude, sin decidir: juntarla en un EMECAS con los otros ficheros sueltos de la raíz y
  los 62 parcheadores `d312`-`d322` de `scripts/etcd_ha/`, cada una en su PR.
- **DEBT-EMECAS-RELOAD-ESTADO-001**: segunda caída (arriba).

### Lecciones DAY361
- **Una configuración que se copia de struct en struct se mide marcando también los destinos**: un uso en una copia no es
  un uso. En el firewall, la segunda pasada dio tres campos más; en el sniffer, 41 de 77 copias van a nadie.
- **En ERE, `\|` es alternancia, no una barra**: un filtro de grep con `\|` como separador de columnas casaba de más; para
  la barra, `[|]`.
- **Un recuento de un comodín se cuenta por cada sitio donde casa**: predije 53 líneas `[CONFIG-OBSOLETO]` y eran 55 (los
  3 campos de `ipsets.*`, en dos ipsets). El fallo era de la predicción.
- **Antes de comprobar una línea de log, mirar cómo escribe el registro sus valores**: los textos salen sin comillas, y
  una lista con comillas sale escapada.
- **Un defecto del código distinto del valor del JSON no se ve con el JSON del lab**: `zmq.topic` lo destapó la regla
  DAY308 al leer los defectos uno a uno.
