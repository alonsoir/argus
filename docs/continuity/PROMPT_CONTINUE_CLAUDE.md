# aRGus NDR — prompt de continuidad DAY375 (sigue de DAY374)

Responde siempre en español. Alonso es el único desarrollador de aRGus NDR (C++20, NDR para infraestructura crítica,
arXiv:2604.04952). Principio: «medir, no votar». El repo es SOLO LECTURA para Claude: Alonso hace commits, push y PR.
Claude no ejecuta en el repo ningún `git` que escriba, ni siquiera `fetch` (DAY333 dejó un `.lock`), ni nada en el Mac.
Excepción (DAY363): para vigilar un EMECAS, Claude lee, en solo lectura, el log de la corrida (`logs/lab/emecas`,
conectada en solo lectura; `emecas_actual.log` es un enlace al `emecas_<fecha>.log`), sin ejecutar nada; con lecturas
programadas en la conversación si Alonso las pide.
Raíz del repo en el Mac: `~/CLionProjects/test-zeromq-docker` (remoto `github.com/alonsoir/argus`, público: Claude
puede clonarlo en su entorno para leer y probar, nunca en el Mac).

**Ningún número inventado, jamás** (DAY337): todo sha256, conteo, duración o cifra que se presente como medida sale de
una herramienta ejecutada en la sesión sobre los mismos bytes que se entregan. Si no se ha calculado, se dice («sin
sha256: no lo he calculado»). Un script escrito directamente en el mensaje se guarda y se mide antes de dar su sha256.
**También las cuentas** (DAY339: una resta hecha de cabeza salió 2 millones mal): se ejecutan, no se calculan a ojo.

## Dónde estamos
- **DAY374** (detalle en `docs/BACKLOG.md`, sección DAY374): main en el merge del PR de docs. Tres PR apilados con un EMECAS+++ **VERDE en 5h57m** sobre
  `389259000` (93 pasos).
  - `fix/d374-halt-seguro`: **`make halt` ya es seguro** para apagar el lab: desde dentro y de una en una. `make up` para levantarlo.
  - `fix/d374-gtest-debian`: GoogleTest solo de Debian. `feat/d374-freno-termico`: el `resumen.md` lleva la velocidad del procesador.
  - Archivo: `archivo/parcheadores-d374`. Lab: el del EMECAS verde de `389259000`; tras él, `make aviso-webhook`.
- **DAY373** (detalle en `docs/BACKLOG.md`, sección DAY373): `f306f74a` (merge del #346). Tres PR apilados con un EMECAS+++ **VERDE en 5h44m**
  sobre `49511266f` (91 pasos).
  - **#344**: DEBT-VIGILANCIA-SIN-WEBHOOK-001 **CERRADA**: sin destino, alerta y cartel; si tocan el webhook, último mensaje y alerta.
  - **#345**: DEBT-CAPTURA-ANUNCIOS-ROUTER-001, abierta y **CERRADA**: `accept_ra=0` en las tarjetas de captura, desde el despliegue.
  - **#346**: PKI y claves de sesión con P-521. La PKI es nueva (`~/argus-pki`, 31-dic). Quedan DEBT-GRPC-CURVA-P256-001 y
    DEBT-FIRMAS-ED25519-001. Archivo: `archivo/parcheadores-d373`.
- **DAY372** (detalle en `docs/BACKLOG.md`, sección DAY372): main en el merge del PR de docs; antes, `1b7e345cc` (merge del #342). Siete PR
  apilados con un EMECAS+++ **VERDE en 7h05m** sobre `a98266f36` (91 pasos), con VirtualBox 7.2.24.
  - **#336, #338, #339 y #341**: DEBT-DDOS-PRESION-SIN-SALIDA-001, abierta y **CERRADA**. El administrador acepta o rechaza con `argus-ddos`
    el tráfico que se queda bajo presión; le avisa Discord con la IP y la orden exacta.
  - **#337**: DEBT-EMECAS-RELOAD-VBOXSVC-001 **CERRADA**. Para apagar el lab a mano, tampoco `vagrant halt`: desde dentro y de una en una.
  - **#340**: el R3 del reinicio cuenta solo el ataque. **#342**: `lab-e2e-aceptado`, en el EMECAS.
  - Nuevas: DEBT-VIGILANCIA-SIN-WEBHOOK-001 y DEBT-LAB-BRONCE-ACUMULADO-001. Por medir: por qué el EMECAS fue 75 min más lento.
  - Archivo: `archivo/parcheadores-d372`. Lab: el del EMECAS verde de `a98266f36`; tras él, `make aviso-webhook`.
- **DAY371** (detalle en `docs/BACKLOG.md`, sección DAY371): main en el merge del PR de docs; antes, `dd63a6202` (merge del #334). Tres PR
  apilados con un EMECAS+++ **VERDE en 5h48m** sobre `f49a2aebf` (89 pasos).
  - **#332**: DEBT-DDOS-BASE-SILENCIO-001, abierta y **CERRADA**. Sin tráfico, la base de una víctima no cambia. Probado con un corte real.
  - **#333**: DEBT-IPV6-REENVIO-001, abierta y **CERRADA**. aRGus no activa el reenvío IPv6.
  - **#334**: DEBT-DDOS-MEMORIA-VICTIMA-001, abierta y **CERRADA**. 35 días de memoria por víctima; estado en formato v2.
  - Nueva: DEBT-EMECAS-RELOAD-VBOXSVC-001 (tercera caída de `VBoxSVC`; issue #1078 de VirtualBox).
  - Ramas mergeadas (ya borradas): `fix/d370-ddos-silencio`, `fix/d371-ipv6-reenvio` y `fix/d371-ddos-memoria`. Archivo:
    `archivo/parcheadores-d371`. Lab: el del EMECAS verde de `f49a2aebf`.
- **DAY370** (detalle en `docs/BACKLOG.md`, sección DAY370): main en el merge del PR de docs; antes, `f57c22f2` (merge del #329). Tres PR
  apilados con un EMECAS+++ **VERDE en 5h51m21s** sobre `77a07fedb` (88 pasos).
  - **#327 y #328**: DEBT-SNIFFER-TRAMAS-001, abierta y **CERRADA**. El sensor ve las tramas con VLAN; lo que no analiza, `[SIN-ANALIZAR]`.
  - **#329**: DEBT-SNIFFER-PROMISCUO-001, abierta y **CERRADA**. El modo promiscuo lo pone el sniffer.
  - DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001: diseño acordado y simulado (queda el 9,69 % de las filas); falta programarlo.
  - Nuevas: DEBT-LOG-HORA-001 y BACKLOG-RESEARCH-HERRAMIENTAS-INCIDENTE-001 (baja).
  - Ramas mergeadas (borrar en local): `fix/d369-sniffer-tramas`, `fix/d369-sniffer-sin-analizar` y `fix/d370-sniffer-promiscuo`. Archivo:
    `archivo/parcheadores-d370`. Lab: el del EMECAS verde de `77a07fedb`.
- **DAY369** (detalle en `docs/BACKLOG.md`, sección DAY369): main en el merge del PR de docs; antes, `61fcc0e5` (merge del #325). Cinco PR en dos
  pilas, con dos EMECAS+++ **VERDES**: 5h22m36s sobre `7b31872c` (85 pasos) y **5h46m32s sobre `a8403f2b`** (87 pasos).
  - **#321 y #322**: DEBT-PLUGIN-LOADER-TESTS-SIN-COMPILAR-001 y DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001, **CERRADAS**. Un flujo, un `flow_uid`.
  - **#323**: DEBT-CONFIG-JSON-ESTRICTO-001, **CERRADA**. Clave repetida o texto detrás del cierre: aviso en el log y arranca.
  - **#324**: DEBT-TEST-PLANO-CONTROL-ROJO-001, **CERRADA**. El test, en el EMECAS.
  - **#325**: DEBT-SNIFFER-FILTRO-PUERTOS-001, abierta y **CERRADA**. Fuera `capture.filter`: el sensor mira todos los puertos.
  - Nueva: DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001 (**ALTA**): el Raft es el 91,88 % del bronce; se resume sin dejar de mirarlo.
  - **Decisiones de Alonso**: los problemas de seguridad se cierran antes de ransomware, con prioridad ALTA; mientras uno siga abierto, su
    detalle no va al repo (ni BACKLOG, ni commits, ni ramas subidas): la rama se sube con su EMECAS verde y se mergea seguido.
  - Ramas mergeadas (borrar en local): `fix/d369-json-estricto`, `-plano-control` y `-sniffer-filtro`. Archivo: `archivo/parcheadores-d369`.
    Lab: el del EMECAS verde de `a8403f2b`.
- **DAY368** (detalle en `docs/BACKLOG.md`, sección DAY368): main en el merge del PR de docs; antes, `46906385` (merge del #319). Tres PR
  apilados con un EMECAS+++ **VERDE en 5h26m03s** sobre `15f9208a` (85 pasos).
  - **#317**: DEBT-COMMON-CTEST-SIN-LANZAR-001, **CERRADA**. Los 14 tests de `common/` van en `test-libs`; `test_alert_client`, en el etcd-server.
  - **#318**: DEBT-EMECAS-RELOAD-ESTADO-001, **CERRADA**. Paso `vms-en-marcha` detrás de `vagrant-reload`.
  - **#319**: DEBT-BRONCE-SINTETICO-EN-LAB-001, **CERRADA**. El inyector del EMECAS ya no escribe en el bronce (`ARGUS_CID_MODE=none`). Borrados
    los 183 ficheros solo sintéticos; quedan 10 mezclados: al entrenar, fuera las filas con `event_id` `synthetic-*`.
  - **Rama lista, sin PR, para abrir la siguiente pila**: `fix/d368-tests-dormidos` (`96b34deb`): el test de `plugin-loader`, cuatro ficheros
    de test muertos fuera y `--no-tests=error` en los `ctest`. Probada en el lab; le falta su EMECAS (decisión de Alonso DAY368).
  - **Por decidir por Alonso**: los 1314 `.csv.tmp` antiguos del bronce (ninguno posterior al 22-dic; los cortó el #303).
  - Ramas mergeadas (borrar en local): `fix/d368-common-ctest`, `-reload-estado` y `-bronce-sintetico`. Archivo: `archivo/parcheadores-d368`.
    Lab: el del EMECAS verde de `15f9208a`, con `fix/d368-tests-dormidos` compilada encima.
- **DAY367** (detalle en `docs/BACKLOG.md`, sección DAY367): main en el merge del PR de docs; antes, `da32524b` (merge del #315). Cuatro PR apilados.
  Un EMECAS+++ **VERDE en 5h14m40s** sobre `30eb0676` (82 pasos).
  - **#312**: DEBT-AVISO-URGENTE-ADMIN-001, **CERRADA**. `argus-aviso` (VM wazuh, sin root) manda a Discord las alertas de Wazuh de nivel
    12 o más. El webhook, en un fichero de root de la VM: se pierde al rehacer el lab.
  - **#313**: Ansible entra en el defender por SSH como `argus-deploy`. Y el agente de Wazuh ya no pierde líneas del journal cuando
    este rota (`only-future-events=no`).
  - **#314**: el pipeline lee los JSON que despliega Ansible en `/etc/ml-defender` (validados, `0440`, de root, con `_despliegue`), no
    enlaces al repo. `pipeline-start` despliega antes de arrancar. Los inventarios de producción necesitan el grupo `pipeline`.
  - **#315**: Falco da CRITICAL si algo que no es `argus-aplicar-config` toca un JSON desplegado.
  - Con esto y DEBT-CONFIG-JINJA2-PIPELINE-001 cerrada, el **punto 0 (mantenimiento de `deploy-configs`) está HECHO**.
  - Decisiones de Alonso: el webhook, fuera de Vault; los EMECAS no avisan a su Discord; los JSON desplegados, de root.
  - Nuevas: DEBT-PROVISION-FULL-REPETIBLE-001 (`provision.sh full` no se puede repetir y el `Vagrantfile` no ve si falla),
    DEBT-DESPLIEGUE-CABECERA-ETCD-001 (menor) y DEBT-DESPLIEGUE-COMBINACIONES-001 (combinaciones de campos imposibles).
  - Ramas mergeadas (borrar en local): `fix/d367-aviso-admin`, `-deploy-defender`, `-json-desplegados` y `-falco-config`. Archivo:
    `archivo/parcheadores-d367`. Lab: el del
    EMECAS verde de `30eb0676`, sin webhook puesto.
- **DAY366** (detalle en `docs/BACKLOG.md`, sección DAY366): main en el merge del PR de docs; antes, `b605d71f` (merge del #309). Tres PR
  apilados con un EMECAS+++ **VERDE en 5h00m19s** sobre `c08dbf09` (80 pasos), y el #310, que deshace el #306 de Dependabot.
  - **#307 y #308**: DEBT-DESPLIEGUE-SIN-ROOT-001, **CERRADA** (punto b). `argus-aplicar-config` y `argus-etcd-nodo` son las únicas
    órdenes con sudo del despliegue; `deploy_configs.yml` y `etcd_cluster.yml`, sin `become`; fuera `NOPASSWD: ALL`.
  - **#309**: lo que dependía de macOS para lanzar el EMECAS, también en Linux (`docs/EMECAS_LINUX.md`; un EMECAS entero en Linux, sin
    medir). Una PKI nueva ya crea el certificado de `bronze-to-gold-converter`.
  - **Los PR de Dependabot sobre `provisioning/semgrep/requirements.txt` no se mergean**: semgrep (hasta la 1.190.0) exige
    `mcp==1.29.0` y `wcmatch~=8.3`, y el #306 rompía `audit-semgrep`.
  - **Decisiones de Alonso**: un mes de mantenimiento y después features. Hasta empezar la cabeza de ransomware (mediados o finales de
    enero) **no se aceptan features nuevas**: al BACKLOG con prioridad baja. Si Claude propone algo que no toca, se le recuerda.
  - Nuevas: DEBT-AVISO-URGENTE-ADMIN-001 y BACKLOG-RESEARCH-ALDERSON-001. Ampliada: DEBT-DDOS-SLOW-RAMP-001 (un ataque que crece un
    19 % por segundo llega a 100 000 pps en 44 s sin entrar en `bajo_presion`; simulado, no en el lab).
  - Ramas mergeadas (borrar en local): `fix/d366-aplicar-config`, `-argus-deploy-limitado`, `-emecas-linux` y `-deshacer-306`. Archivo:
    `archivo/parcheadores-d366`. Lab: el del EMECAS verde de `c08dbf09`.
- **DAY365 y DAY364 tarde** (detalle en `docs/BACKLOG.md`, secciones «DAY364 (tarde y noche)» y «DAY365»): main en el merge del PR de
  docs; antes, `f205b2a8` (merge del #304). Tres PR apilados con un EMECAS+++ **VERDE en 5h29m16s** sobre `afb113ce` (77 pasos):
  - **#302**: Jenkins y Ansible corren como `jenkins`, sin sudo (PR 1 de 3 de DEBT-DESPLIEGUE-SIN-ROOT-001; opción A de Alonso) y la
    carrera del test R2 de etcd-client, arreglada.
  - **#303**: el firewall y el ml-detector escriben su último resumen al parar; `pipeline-stop` usa SIGTERM y espera. Cerradas
    DEBT-REINICIO-R1-COLA-001 y DEBT-PIPELINE-STOP-GRACEFUL-001.
  - **#304**: `dist/cache-debian/` se conserva entre corridas (0 paquetes de Debian bajados). No borrarla; `make
    cache-debian-vaciar`, solo al subir `argus_debian_snapshot`.
  - Medido: un EMECAS escribe 298 002 MB en el disco del Mac, con la CPU limitada por macOS casi siempre (media 61 %). Alonso lleva
    el Mac a revisar y quiere un servidor propio para los EMECAS.
  - **Decisión de Alonso DAY365, temporal hasta tener el servidor: un EMECAS por pila** (ver «Forma de trabajar»).
  - Nuevas: DEBT-EMECAS-MAQUINA-PROPIA-001, DEBT-FW-ESTADO-PERSISTENTE-001 y DEBT-DESPLIEGUE-SSH-CERTIFICADOS-001 (tras el PR2c).
  - Ramas mergeadas (borrar en local): `fix/d364-jenkins-sin-root`, `-parada-ordenada`, `-cache-debian`. Archivo:
    `archivo/parcheadores-d365`, con `medir_mac.sh`. Lab: el del EMECAS verde de `afb113ce`.
- **DAY364, mañana** (detalle en `docs/BACKLOG.md`, sección «DAY364 — mantenimiento de `deploy-configs`, parte 2»): main en el
  merge del PR de docs; antes, `7e8782b5` (merge del #300). **#300**: `firewall-acl-agent --check-config` (con su
  `isolate.json`), fuera `--test-config`, un argumento desconocido sale con 1 y `[CONFIG-ERROR]` de fichero; C7-C10 y C12 de
  `config_resumen_vm.sh`. EMECAS+++ **VERDE en 5h15m36s** sobre `dc24bc58` (74 pasos).
  - Decisiones de Alonso: los defectos de `isolate.json` cuentan, así que va en su sitio antes de validar `firewall.json`, y
    vigilado por Falco como los demás; fuera `--test-config`.
  - Medido: sin root, el mismo JSON bueno sale con 1 (no se leen la clave PEM, `0600 root`, ni `isolate.json`, `0640
    root:vagrant`): es lo primero que hay que resolver en el punto b. Falco no vigila hoy la escritura de ningún JSON.
  - Nueva: DEBT-CONFIG-JSON-ESTRICTO-001 (menor).
  - Rama mergeada y borrada en local. Archivo: `archivo/parcheadores-d364`.
- **DAY363** (detalle en `docs/BACKLOG.md`, sección «DAY363 — mantenimiento de `deploy-configs`, parte 1»): main en el
  merge del PR de docs; antes, `c0ffb8aa` (merge del #298). Dos PR, cada uno con su EMECAS+++ verde: **#297**
  (`sniffer --check-config`, 5h37m28s sobre `a71ab01f`) y **#298** (ml-detector: modo solo captura, `--check-config` y
  `[CONFIG-ERROR]` de fichero; 5h56m47s sobre `2596fc90`). La regla y la línea `[CONFIG-CHECK]`, en
  `common/include/argus/config_check.hpp`. Casos C7-C11 de `config_resumen_vm.sh`.
  - Medido: `deploy-configs` solo escribe el JSON del etcd-server (control-1); en el lab los JSON son enlaces a `/vagrant`
    (`tools/provision.sh`, FIX DAY 107); Jenkins corre como root (`jenkins_instalar.sh` 52-56, sin motivo escrito) y
    `argus-deploy` tiene `NOPASSWD: ALL`.
  - Decisiones de Alonso: cabecera `_despliegue` dentro del JSON; ni Jenkins ni Ansible como root; ml-detector sin cabezas =
    modo solo captura (bronce con ALLOW, sin bloqueos; Suricata y Zeek siguen); permiso de lectura del log del EMECAS.
  - Nuevas: DEBT-DESPLIEGUE-SIN-ROOT-001, DEBT-COMPONENTES-SIN-ROOT-001, DEBT-EMECAS-ANFITRION-POR-PASO-001 y la
    investigación BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001 (`docs/backlog/`).
  - La corrida de la tarde tardó +21m18s en los mismos pasos: descargas a 2,05 MB/s frente a 2,96 (498 s) y unos 780 s en
    compilar y provisionar sin explicar (de ahí DEBT-EMECAS-ANFITRION-POR-PASO-001).
  - Ramas mergeadas y borradas en local. Archivo: `archivo/parcheadores-d363`. Lab: el del EMECAS verde de `2596fc90`.
- **DAY362** (detalle en `docs/BACKLOG.md`, sección «DAY362 — DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en el sniffer»): main en
  el merge del PR de docs; antes, `0aa3c1da` (merge del #295). Cuatro PR apilados (#292-#295). **DEBT-CONFIG-CAMPOS-
  OBLIGATORIOS-001, HECHA en el sniffer** (y con ello en los tres componentes): fuera lo que no se usa (`kRetiradosD362`, 85
  entradas, y los perfiles); los 44 campos leídos en directo, a la regla común; solo impiden arrancar el fichero, el eBPF,
  las claves y el bind de la salida, cada uno con una línea `[CONFIG-ERROR]`; fuera `-i` y la validación muerta
  (DEBT-SNIFFER-VALIDACION-MUERTA-001, CERRADA); el eBPF se engancha en las interfaces de `deployment` en cualquier modo.
  - EMECAS+++: pasos 1-72 en verde; el 73 falló por un conteo mal medido del test (C1, 73 en vez de 72); arreglado en la
    rama 4 y repetidos a mano `emecas-config-resumen` y `mitre-check`, los dos PASA (decisión de Alonso: es la puerta).
  - Nuevas: DEBT-SNIFFER-IP-FORWARD-001, DEBT-ZMQ-REINTENTO-COMUN-001, DEBT-SNIFFER-CONFIG-UNA-COPIA-001 y
    DEBT-CONFIG-RETIRADOS-COMUN-001.
  - Ramas mergeadas (borrar en local): `fix/d362-snf-retirados-1`, `-campos-2`, `-arranque-3`, `-validacion-4`. Archivo:
    `archivo/parcheadores-d362`. Lab: el del EMECAS de `65b050e0`, con los dos pasos repetidos.
- **DAY361** (detalle en `docs/BACKLOG.md`, sección «DAY361 — DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en el firewall»): main en
  el merge del PR de docs; antes, `48813adea` (merge del #290). Cuatro PR apilados (#287-#290) con un EMECAS+++ **VERDE en
  6h02m55s** sobre `8d998a4fe` (74 pasos). **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, HECHA en el firewall**: fuera lo que no
  usa nadie (`kRetiradosD361`, 53 entradas, `alerting` y el alias `permanent_after_strikes` incluidos); los 26 campos que se
  leían en silencio, a la regla común; ningún campo impide arrancar (`whitelist_cidrs` entera al defecto si algo no vale,
  `ipsets.blacklist` siempre, `set_name` y `chain_name` con su defecto, `comment` booleano); fuera `validate_config`, que
  miraba un bloque muerto. Defectos del código igualados al JSON (`zmq.topic` era `"BlockRequest"`).
  - El 1.er EMECAS cayó por una caída de `VBoxSVC` en el reload (segunda vez, como DAY356; `.ips` en `logs/lab/day361/`
    del Mac): toca el issue a VirtualBox (decisión DAY356) y sigue DEBT-EMECAS-RELOAD-ESTADO-001.
  - Nuevas: DEBT-SNIFFER-LIBPCAP-CAMPOS-001 (la variante libpcap, deuda propia) y DEBT-CONFIG-ENDPOINT-TCP-COMUN-001 (menor).
  - Ramas mergeadas (borrar en local): `fix/d361-fw-retirados-1` a `-4`. Archivo: `archivo/parcheadores-d361`. Lab: el del
    EMECAS verde de `8d998a4fe`.
- **DAY360** (detalle en `docs/BACKLOG.md`, sección «DAY360 — DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 en ml-detector»): main en
  el merge del PR de docs. Seis PR apilados (`fix/d360-retirados-1` a `-6`) con un EMECAS+++ **VERDE en 5h30m53s** sobre
  `c27240046` (74 pasos). **DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001, HECHA en ml-detector**: fuera del JSON lo que ningún código
  usa (medido con `[[deprecated]]`: 0 usos de 116), con `[CONFIG-OBSOLETO]` si un JSON antiguo lo trae (87 entradas); cada
  cabeza en su bloque con todo lo suyo o sin bloque (no configurada, sin defectos; una ruta de modelo no tiene defecto); fuera
  `get_required`: ningún campo impide arrancar. Arreglados el `bind` silencioso de ZeroMQ y el `logging.level` en mayúsculas.
  - Nuevas: DEBT-ZMQ-TOPOLOGIA-DISTRIBUIDA-001, DEBT-ML-SIN-CONTRAPRESION-001 y DEBT-SNIFFER-VALIDACION-MUERTA-001.
  - Ramas mergeadas (borrar en local): `fix/d360-retirados-1` a `-6`. Archivo: `archivo/parcheadores-d360`. Lab: el del
    EMECAS verde de `c27240046`.
- **DAY359, tarde** (detalle en `docs/BACKLOG.md`, sección «DAY359 — DEBT-LAB-RUNTIME-STANDARD-001, parte d»): main en el
  merge del PR de docs; antes, `9a83df0e` (merge del #278). Seis PR apilados (#273-#278) con un EMECAS+++ **VERDE en
  5h44m38s** sobre `bedc7dbbe` (74 pasos). **DEBT-LAB-RUNTIME-STANDARD-001, parte d, HECHA**: `config_registro.hpp`, la regla
  común del JSON; ml-detector, sniffer, firewall, etcd-server, el bloque `etcd` de etcd-client e `isolate.json` en
  clave=valor con su origen y `[CONFIG-RESUMEN]` periódico; `emecas-config-resumen` y los 5 tests de etcd-client, en el
  EMECAS. Arreglados `status-lab` con `firewall-acl-agent` y la guía de los rangos protegidos.
  - Nueva DEBT-CONFIG-CAMPOS-OBLIGATORIOS-001 (**grave**, punto 0) y, después, el ADR de los valores optimizados según el
    hardware, que **no existe** (punto 0).
  - Ramas mergeadas (borrar en local): `fix/d359-registro-ml`, `-registro-firewall`, `-defectos-operacion`,
    `-registro-etcd-server`, `-registro-etcd-client`, `-registro-irp`. Archivo: `archivo/parcheadores-d359-c`. Lab: el del
    EMECAS verde de `bedc7dbbe`, parado con `make halt`.
- **DAY359, madrugada** (detalle en `docs/BACKLOG.md`, sección «DAY359 (madrugada)»): main en el merge del PR de docs; antes,
  `9dd5012e0` (merge del #271). Dos PR apilados con un EMECAS+++ **VERDE en 5h19m50s** sobre `3225ee7b0` (72 pasos).
  - **#270**: semgrep 1.189.0 y opentelemetry 1.45.3; de las 8 alertas de Dependabot quedan 6 (`mcp` y `wcmatch`).
  - **#271**: DEBT-LAB-RUNTIME-STANDARD-001, parte e. El `client` monta `/vagrant` como las demás VMs; `montaje-vagrant` lo
    comprueba en las 8 dentro del EMECAS. Queda la parte **d**.
  - Sin EMECAS, solo docs: #268 (dos investigaciones para después del núcleo, no antes de agosto de 2027:
    `docs/backlog/BACKLOG-RESEARCH-VIGILANCIA-INFECCIONES-001.md` y `BACKLOG-RESEARCH-ADVERSARIAL-CORPUS-001.md`) y #269.
  - Ramas mergeadas y borradas en local. Archivo: `archivo/parcheadores-d359`. Lab: el del EMECAS verde de `3225ee7b0`.
- **DAY358 tarde y DAY359** (detalle en `docs/BACKLOG.md`, sección «DAY358 (tarde) y DAY359»): main en el merge del PR de
  docs de DAY359; antes, `d8c5c591f` (merge del #266). Tres PR apilados con un EMECAS+++ **VERDE en 5h47m47s** sobre
  `ea8862f78` (70 pasos).
  - **#264 y #265**: DEBT-VAULT-SMOKE-SIN-VAULT-001, CERRADA. Los Actos I y III usan Vault de verdad; el etcd-server pregunta
    a Vault cada `autonomy.vault_check_seconds` y pasa a AUTONOMOUS si cae. Decisión de Alonso: en AUTONOMOUS el firewall
    avisa y no corta; en DEGRADED, corta.
  - **#266**: DEBT-EMECAS-RUN-DOBLE-001, CERRADA. `emecas_watch.sh` dice «VIVA SIN LANZADOR» si el `make` sigue solo.
  - Al lanzar: `sleep 5; bash scripts/emecas/emecas_watch.sh 60`. Sin la pausa, la primera pantalla mezcla el log anterior.
  - Ramas mergeadas (borrar en local): `fix/d358-vault-acto1`, `fix/d358-vault-vigia`, `fix/d358-emecas-doble`. Archivo:
    `archivo/parcheadores-d359`. Medidas: `logs/lab/day358` (en el Mac).
- **DAY357 noche y DAY358** (detalle en `docs/BACKLOG.md`, sección «DAY357 (noche) y DAY358»): main en el merge del PR de
  docs de DAY358; antes, el merge del #262. Dos PR apilados con un EMECAS+++ **VERDE en 5h05m35s** sobre `cddb31c00`.
  - **#262**: DEBT-LAB-RUNTIME-STANDARD-001, parte c3: etcd-server con `ruta_config.hpp`, y su identidad Ed25519 del mismo
    fichero que `-c`. Los cuatro componentes cumplen ya la regla.
  - **#261**: el R2 del reinicio compara con el CSV de estado copiado con el sniffer parado y exige la víctima del ataque;
    «1 bajo presion» a secas tiró el 1.er EMECAS de c3 con el estado bien restaurado. Quién era la segunda víctima, sin
    saber: si se repite, el veredicto lo dice (`dato … otra victima bajo presion al parar`).
  - Ramas mergeadas (borrar en local): `fix/d357-veredicto-r2`, `fix/d357-ruta-config-c3`. Archivo:
    `archivo/parcheadores-d358`. Corridas: `logs/lab/day357/lab_reinicio_*` (en el Mac).
  - Lab: el del EMECAS verde de `cddb31c00`.
- **DAY357** (detalle en `docs/BACKLOG.md`, sección DAY357): main en el merge del PR de docs de DAY357; antes,
  `4cc61da8f` (merge del #259). Dos PR apilados con un EMECAS+++ **VERDE en 4h56m34s** sobre `0cb6d4740` (66 pasos); el 1.er
  intento cayó en `falco-silencio` por un falso CRITICAL de Falco, ajeno a los PR (DEBT-FALCO-FIM-COMO-SYSTEMD-001).
  - **#258**: DEBT-LAB-RUNTIME-STANDARD-001, parte c2. `common/include/argus/ruta_config.hpp`, la regla común de firewall,
    sniffer, sniffer-libpcap y ml-detector: `-c` manda; sin `-c`, defecto con `[CONFIG-DEFAULT]`; vacío o fuera de
    `/etc/ml-defender/`, `[CONFIG-ERROR]` y no arranca. Una sola ruta para cargador, plugins, etcd y SeedClient; los
    inyectores de `tools/`, también. `test_ruta_config` (33) y `test-ruta-config` (25 arranques, en el EMECAS).
  - **#259**: fuera el cron de 72 h que reiniciaba ml-detector (DAY30; no podía funcionar desde DAY128).
  - Decisiones de Alonso DAY357: todos los componentes arrancan con el JSON que fabrica Jenkins para cada instalación; sin
    `-c`, solo una prueba rápida. Ninguna acción automática se basa solo en una alerta de Falco.
  - El informe a los mantenedores de Falco se envió el 15-dic-2026 (copia en `logs/lab/day357` del Mac); a 17-dic, sin
    respuesta. Hasta que respondan, el detalle no va al repo ni a las ramas de archivo.
  - Ramas mergeadas (borrar en local): `fix/d357-ruta-config-c2`, `fix/d357-cron-reinicio`. Archivo:
    `archivo/parcheadores-d357`. Pruebas del caso de Falco: `logs/lab/day357` (en el Mac, con su script de medida).
  - Lab al cerrar DAY357: el del EMECAS verde de `0cb6d4740`.
- **DAY356** (detalle en `docs/BACKLOG.md`, secciones DAY355 noche y DAY356): main en el merge del PR de docs de DAY356; antes,
  `528a2a1db` (merge del #256).
  - **#254** (sin EMECAS): README «Related open-source work» (Malcolm, Security Onion); en el prompt, la pregunta
    abierta del IRP (punto 5), RESEARCH-FIREWALL-LIBERACION-ASINCRONA-001 (11) y la consola (12).
  - **#255** (EMECAS+++ **VERDE en 5h16m** sobre `858adb974`, 64 pasos): DEBT-LAB-RUNTIME-STANDARD-001, partes a y b.
    a: el logger del firewall con un vaciado por línea (medido: el doble no costaba ningún `write`) y su cabecera
    autosuficiente; `test_observability_logger` (12); fuera los dos `.hpp.broken`. b: `argus-network-isolate` con los
    flags del perfil (production; antes Debug `-O0` fijo); `test-argus-network-isolate-perfil` en el EMECAS. El 1.er
    EMECAS cayó en ese test (heredaba `PROFILE=production` por `MAKEFLAGS`; ver lecciones).
  - **#256** (EMECAS+++ **VERDE en 4h55m** sobre `11d18b588`, 65 pasos; el 1.er intento cayó por una caída de
    VirtualBox, ajena al PR: ver lecciones y DEBT-EMECAS-RELOAD-ESTADO-001): parte c1. El firewall arranca con el JSON de `-c`
    y nada lo contradice: una ruta única (absoluta, en el log) para cargador, etcd y SeedClient; `isolate.json` desde el
    campo nuevo `irp.isolate_json`; fuera la lectura muerta de `alerting` (`catch (...) {}` tras crear el
    `BatchProcessor`, que no la usaba) con su `[CONFIG-OBSOLETO]`; los seis arranques del firewall con
    `-c /etc/ml-defender/firewall-acl-agent/firewall.json` (cuatro no podían arrancar); `common/include/argus/config_log.hpp`
    (líneas clave=valor); tests `test_config_log`, `RutaIsolate` y `test-firewall-ruta-config` (en el EMECAS).
  - Decisiones de Alonso DAY356: unidades systemd instaladas y desactivadas, con una prueba futura (punto 13); bloques
    obsoletos avisados y retirados en un mantenimiento (DEBT-CONFIG-OBSOLETOS-RETIRAR-001); formato clave=valor con claves
    y códigos fijos **en español** y solo `msg` traducible (DEBT-LOG-I18N-001); ruta canónica `/etc/ml-defender/…`;
    `isolate.json` por campo del JSON («el JSON es la ley»).
  - Ramas mergeadas, ya borradas en local: `docs/d356-relacionados`, `fix/d356-runtime-standard`,
    `fix/d356-ruta-config-firewall`. Archivo: `archivo/parcheadores-d356`.
  - Lab al cerrar DAY356: el del EMECAS verde de `11d18b588`.
- **DAY355** (detalle en `docs/BACKLOG.md`, sección DAY355): dos PR; main en el merge del PR de docs de DAY355; antes,
  `3f2ff2691` (merge del #251).
  - **#250** (sin EMECAS): DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001 **CERRADA**: `plugin-loader/build-enterprise/`
    fuera del índice e ignorado; `test-dual-compilation` falla si falla un `make`; `make test-dual-compilation-receta`.
  - **#251** (cuatro deudas, un EMECAS+++ **VERDE en 5h03m** sobre `137de5e47`): DEBT-IRP-ISOLATE-CONFIG-UN-CARGADOR-001,
    abierta y **CERRADA**: `common/include/argus/irp_config.hpp`, lectura única de `isolate.json` para
    `argus-network-isolate` y el firewall; defectos propios (decisión de Alonso DAY355): interfaz `""` (sin ella, el
    firewall no aísla y avisa), `whitelist_*` y `auto_isolate_event_types` `[]`; el firewall arranca sin `isolate.json`
    (regla DAY291) y avisa cada `protegidos.aviso_sec`; un `_comment_<campo>` por campo en el JSON;
    `test_irp_config_firewall` nuevo (9) y `test_isolate_config` 34 → 53. Además, `test-dual-compilation` con límite,
    fuera del repo (`/tmp/argus-dual-compilation` del defender) y con el `nproc` del defender; `clean-host-builds` borra
    `plugin-loader/build-*`.
  - Por la tarde: el `stringop-overflow` de `argus-network-isolate` con `-O3 -flto` era del entorno de Claude (`fmt`);
    en el defender compila con los flags de production. Sin deuda propia (decisión de Alonso). Recuperada
    DEBT-LAB-RUNTIME-STANDARD-001 (DAY296): `argus-network-isolate` en Debug fijo desde `6480e234` sin motivo escrito.
  - Ramas mergeadas (borrar en local): `fix/d355-build-enterprise`, `fix/d355-irp-cargador`. Archivo:
    `archivo/parcheadores-d355`.
  - Lab al cerrar DAY355: el del EMECAS verde de `137de5e47`.
- **DAY354** (detalle en `docs/BACKLOG.md`, secciones DAY354 y DAY354 continuación): ocho PR sin EMECAS y dos
  apilados con uno.
  - **#238**: lente **F** medida: Debian no publica hash de la caja (`checksum_type: none`; la aloja HashiCorp; dejó
    las cajas en 2025). Decisión de Alonso DAY354: no se fija un hash propio (se leería como del fabricante); la caja
    queda como excepción documentada (README línea 87) y nueva DEBT-LAB-CAJA-PROPIA-DEBIAN-001 (épica, con trixie).
  - **#239** DEBT-LAB-PROVISION-SCRIPT-MUERTO-001 y **#240** DEBT-CI-DOCS-PIP-SIN-VERSION-001, **CERRADAS** (la web,
    con `provisioning/mkdocs/requirements.txt`, 29 wheels con hash, y las acciones por commit).
  - **#241**, **#244** (DEBT-REPO-PARCHEADORES-EN-MAIN-001) y **#243** (DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001),
    avanzan: 58 ficheros fuera de la raíz y `tools/` y el `test_unit` Mach-O. Copia en `archivo/parcheadores-main-d354`.
  - **#245**: `SECURITY.md` real (sobre la plantilla del #242); private vulnerability reporting activado; sin correo.
  - **#246** DEBT-TEST-APT-DEB-FIJADO-TMP-001 y **#247** DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001,
    **CERRADAS**, con un EMECAS+++ verde (4h40m, sobre `681e9fbc1`).
  - Ramas mergeadas (borrar en local): `docs/d354-lente-f-excepcion`, `fix/d354-scripts-muertos`,
    `fix/d354-docs-ci-lock`, `fix/d354-parcheadores-raiz-tools`, `fix/d354-artefacto-test-unit`,
    `fix/d354-scripts-sueltos`, `docs/d354-security-md`, `fix/d354-test-apt-tmp`, `fix/d354-irp-autoiso-defecto`.
    Archivo: `archivo/parcheadores-d354`.
  - Medido por la tarde (lab del EMECAS de `681e9fbc1`), para el arreglo de DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001:
    `make test-dual-compilation` sale verde, pero su verde no prueba que compile (cada paso acaba en `make … | tail
    -2`: el código de salida es el de `tail`); compila dentro de `plugin-loader/build-enterprise/` y ensucia el árbol
    (modificó el trackeado `libplugin_loader.so.1.0.0`, los otros 3 trackeados salieron idénticos, y dejó un
    `compile_commands.json` que nadie ignora); y los pasos 3 y 4 dejan `common/build` del pipeline con
    `ARGUS_VAULT_ENABLED=ON`. Árbol restaurado a mano (`git restore` y `rm`).
  - Lab al cerrar DAY354: el del EMECAS verde de `681e9fbc1`, parado con `make halt` (8 VMs en poweroff, 146 s).
- **DAY353** (detalle en `docs/BACKLOG.md`, sección DAY353): main en el merge del PR de docs de DAY353; antes,
  `aa3906869` (merge del #236). Entró, con su EMECAS+++ verde (4h49m, sobre `9c23e23d8`):
  - **#236**: lente **E** de DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001 **HECHA**. `suricata_reglas_instalar.sh`
    (VM suricata): tarball de ET Open y su `.md5` del fabricante por HTTPS, md5 igual al publicado (3 intentos), a la
    caché de `suricata-update` con su nombre (md5 de la URL), `suricata-update --offline`, `suricata -T` y solo
    entonces a `/var/lib/suricata/rules/`; cada conjunto en `/var/log/suricata/argus-reglas.log`. Plantilla de la URL
    en `provisioning/suricata-reglas/URL`. `test-suricata-reglas-instalar` (34 casos) en el EMECAS.
  - Decisión de Alonso DAY353: las ET Open más recientes del fabricante, sin conjunto propio (cambian a diario). ET Open
    no va firmado (solo `.md5`): el md5 detecta corrupción, no manipulación.
  - Rama `fix/d353-lente-e-reglas-suricata`: mergeada (borrar en local). Archivo: `archivo/parcheadores-d353`.
  - Lab al cerrar DAY353: el del EMECAS verde de `9c23e23d8`.
- **DAY352** (detalle en `docs/BACKLOG.md`, sección DAY352): main en el merge del PR de docs de DAY352; antes,
  `e13b2dfc9` (merge del #233). Entraron dos PR apilados con un solo EMECAS+++ verde (5h06m, sobre `e715b6f83`;
  `git diff --stat e715b6f83 main`, vacío):
  - **#233**: DEBT-AUDIT-EN-EMECAS-001 **CERRADA**. Tras `test-all`, `audit-semgrep`, `audit-clang-tidy-instalar` y
    `audit` (y `test-audit-limites`, 26 casos). En `audit.mk`, toda llamada al defender con su nombre y
    `con_limite.pl` (`EN_DEFENDER`, `EN_DEFENDER_CORTA`); límite largo `argus_audit_llamada_limite_s: 3600` en
    `all.yml` (`lab_comun.rb audit-limite`). La auditoría añade 27m33s al EMECAS (clang-tidy 1437 s dentro, con el
    pipeline arrancado; 679 s fuera).
  - **#232**: DEBT-SNIFFER-LOG-LINEA-PARTIDA-001, abierta y **CERRADA**. El 1.er EMECAS cayó en el R2 del reinicio
    ordenado: la línea `[DDOS-ESTADO] restauradas` salió partida por la de etcd-client. Ahora las cinco líneas
    `[DDOS-ESTADO]` salen con `escribir_linea` (un `sputn`); provocado con dos hilos: 12,3 % partidas antes, 0 ahora.
  - Ramas `fix/d352-audit-emecas` y `fix/d352-sniffer-linea-entera`: mergeadas (borrar en local). Archivo:
    `archivo/parcheadores-d352`.
  - Lab al cerrar DAY352: el del EMECAS verde de `e715b6f83`, con semgrep y clang-tidy en el defender.
- **DAY351** (detalle en `docs/BACKLOG.md`, sección DAY351): main en el merge del PR de docs de DAY351; antes,
  `1d4407afe` (merge del #230). Entró, con su EMECAS+++ verde (4h26m, 59 pasos):
  - **#230**: DEBT-AUDIT-CLANG-TIDY-001 **CERRADA**. `make audit-clang-tidy` en `make audit` (`.clang-tidy` único en
    la raíz; el analyzer, como error); `test-clang-tidy-auditar` (34 casos) en el EMECAS; `PcapBackend final`;
    fuera `original_size` sin leer en `test_integration.cpp:201` (el `DeadStores` que quedaba: no era un `assert`
    muerto, corrección de DAY350). Medido: 70 diagnósticos, 0 del analyzer, 686 s.
  - Revisados sin fallo: 3 `unused-result` (`EXPECT_THROW`) y 1 `suspicious-memory-comparison` (`memcmp` de bits a
    propósito); el resto, en DEBT-CODIGO-AVISOS-CLANG-TIDY-001.
  - Ramas: `fix/d350-clang-tidy`, mergeada y borrada en local. Archivo: `archivo/parcheadores-d351`.
  - Lab al cerrar DAY351: el del EMECAS verde de `c29c4d9dd`.
- **DAY350** (detalle en `docs/BACKLOG.md`, sección DAY350): main en el merge del PR de docs de DAY350; antes,
  `44f26caa5` (merge del #228). Entraron, cada uno con su EMECAS+++ verde (4h26m y 4h30m):
  - **#227**: el test `RejectsNullByteInArgument` de `safe_exec` no probaba un nulo interno (`"\x00e"` es 0x0E);
    ahora `"\0"` y el dato comprobado. Fallo del test, no de `safe_exec`.
  - **#228**: regla DAY144 en crypto-transport: sus tres tests con `assert` se compilaban con `-DNDEBUG` (Release) y
    los 48 `assert` no existían (medido: 0 textos en los binarios); `-UNDEBUG`, `#error` si falta y `test-libs` sin
    `|| echo`.
  - **DEBT-AUDIT-CLANG-TIDY-001**: medido en los 12 componentes (34 avisos con los checks por defecto, 3 del analyzer;
    220 de bugprone, un fallo real: el de #227). Cerrada DAY351 (#230).
  - Nuevas menores: DEBT-CODIGO-AVISOS-CLANG-TIDY-001 y DEBT-REPO-ARTEFACTOS-BUILD-TRACKEADOS-001.
  - Ramas `fix/d350-safe-exec-nulo` y `fix/d350-assert-crypto`: mergeadas (borrar en local). Archivo:
    `archivo/parcheadores-d350`.
  - Lab al cerrar DAY350: el del EMECAS verde de `8507e39c7`, apagado (`vagrant halt`); sin clang-tidy (el `destroy`
    lo quitó: `make audit-clang-tidy-instalar` en la rama).
- **DAY349** (detalle en `docs/BACKLOG.md`, sección DAY349): main en el merge del PR de docs de DAY349; antes,
  `362e7dfc7` (merge del #225).
  - **#225**: DEBT-AUDIT-CPPCHECK-TODO-REPO-001 **CERRADA**. `make audit-static` pasa cppcheck por todo el repo sobre
    una copia en el defender: de 7 `[error]` (cppcheck 2.10) a **0**, 11 avisos. Ninguno era de producción: dos
    ficheros muertos (borrados), `TEST_F` dentro de namespaces (`--library=googletest`), una macro de libbpf
    (`contrib/audit/argus.cfg`), un `.pb.h` generado (`-i protobuf`) y un falso positivo (`snprintf`).
    `test_audit_static.sh` (14 casos) y `make test-audit-static` en el EMECAS (57 pasos). EMECAS+++ verde en 4h31m.
  - Nueva menor: DEBT-TEST-INTEG-SIGN-ABORTA-001. Ampliadas: DEBT-COMMON-CTEST-SIN-LANZAR-001 (6
    `assertWithSideEffect` en tests de `common/`) y DEBT-AUDIT-EN-EMECAS-001 (`audit-static` exige semgrep).
  - En el defender, semgrep 1.187.0 y sus reglas instalados (`make audit-semgrep`); hacen falta para `make audit`.
  - Ramas: `fix/d349-cppcheck-todo-repo`, mergeada (borrar en local). Archivo: `archivo/parcheadores-d349`.
  - Lab al cerrar DAY349: el del EMECAS verde de `79a215b86`.
- **DAY347-348** (detalle en `docs/BACKLOG.md`, sección DAY347-348): main en el merge del PR de docs de DAY347-348
  (#224); antes, `f34018ef1` (merge del #223). Entraron, cada uno con su EMECAS+++ verde (4h35m, 4h33m y 4h32m):
  - **#221** (antispoof): DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 **CERRADA**. Causa medida: el test usaba
    192.168.100.20-23 y .21/.22 son control-2/3; sus consultas NTP al defender entraban en `SPOOF-IF` (2 de 200 sin
    carga; provocado con ping de control-2, 20 de 20; con el del client, 0 de 20). Ahora TEST-NET-2
    (198.51.100.20-23) y una `dummy` propia: 0 de 20 con el ping y 0 de 200. El diagnóstico por contador se queda.
  - **#222** (R3): DEBT-REINICIO-R3-DETALLE-TOPADO-001 **CERRADA**: el R3 contaba líneas `ALERTA_PROTEGIDO` topadas a
    10 por periodo (84 marcas, 30 líneas); ahora los contadores, con espera de 15 s con el sniffer parado antes del
    corte, `test_d303_veredicto_r3.sh` (9 casos) y `make test-veredicto-reinicio` en el EMECAS (56 pasos).
  - **#223** (reactor): DEBT-AUTONOMY-REACTOR-SAFEEXEC-002 **CERRADA**: `autonomy_reactor` con `safe_exec_with_output`
    y `/usr/sbin/iptables`, sin `system()` ni `nosemgrep`; la salida de una orden fallida, al log (decisión de Alonso
    DAY347). `test_auto_isolate` 12 → 16.
  - Nuevas menores: DEBT-ML-RESUMEN-INTERVALO-JSON-001, DEBT-REINICIO-R1-COLA-001, DEBT-TEST-IPS-REALES-LAB-001.
  - Mac: `AutoLogOutDelay` desactivado (cerraba la sesión tras 1 h sin teclado ni ratón); `python3` es el 3.15.2 de
    Homebrew (`brew upgrade` del 4-dic). En el repo, `core.fileMode` es `false` (ver lecciones).
  - Ramas `fix/d347-antispoof-diag`, `fix/d347-veredicto-r3` y `fix/d347-reactor-safeexec`: mergeadas; borrar en
    local con `git branch -d`. Archivo: `archivo/parcheadores-d347`.
  - Lab al cerrar DAY348: el del EMECAS verde de `5741fa012`.
- **DAY346** (detalle en `docs/BACKLOG.md`, sección DAY346): main en el merge del PR de docs de DAY346; antes,
  `c3da99c9d` (merge del #219). Entró:
  - **#219** (`fix/d346-auditoria-hallazgos`, 12 commits): al medir la lente G salió que `make audit` apenas auditaba
    (`p/c` = 2 reglas sobre 3 ficheros; semgrep solo en `AUDIT_DIRS`, 118 de 466 ficheros C/C++). `argus-taint.yml`
    sobre todo el repo daba **11 hallazgos; ahora 0**. `safe_exec.hpp` en `common/include/argus/` (firewall,
    `argus-network-isolate`, `ntp_utils`); `argus-network-isolate` sin shell y con su JSON validado; `ntp_health_check`
    sin `popen`; el loader de host con sentencias preparadas (`KuzuHostWriter`; mismo grafo que antes, medido); fuera
    `test_simple.cpp`, `ddos_agg_test_run.c` y el binario `fuzz_validate_chain`; las pruebas de plugins ya no tapan su
    fallo (`|| echo FAILED`). **Lente G hecha**: reglas de C de `semgrep/semgrep-rules` en `a5ad1714`
    (`gf_clonar_commit`, `semgrep_reglas_instalar.sh`, `make audit-semgrep`) y `audit-taint` sobre una copia local de
    todo el repo, `--metrics off`. EMECAS+++ desde cero de `bc3c56a51`, **VERDE en 4h25m**
    (`emecas_20261204_073925.log`); `git diff --stat bc3c56a51 main`, vacío.
  - Cerradas: DEBT-AUDIT-VBOXSF-IO-001 y DEBT-SEMGREP-CPP-HANG-001 (semgrep sobre `/vagrant`, más de 900 s; sobre la
    copia, 10,5 s). Nuevas: DEBT-AUDIT-CPPCHECK-TODO-REPO-001, DEBT-AUDIT-CLANG-TIDY-001, DEBT-AUDIT-EN-EMECAS-001,
    DEBT-COMMON-CTEST-SIN-LANZAR-001 (menor) y DEBT-IRP-ISOLATE-AUTOISO-DEFECTO-001 (menor).
    DEBT-AUTONOMY-REACTOR-SAFEEXEC-002, sin el «post-FEDER».
- **DAY345**: #215 (etcd a la caché por corrida; DEBT-LAB-TERCEROS-CACHE-CORRIDA-001, CERRADA). VERDE en 4h29m. Después,
  #217 fue un PR abierto desde la rama de archivo y mergeado; el #218 sacó los parcheadores de main.
- **DAY344**: #213 (DEBT-LAB-ZEEK-CLAVE-OBS-CADUCA-001, CERRADA): la clave de OBS de Zeek, de la API
  (`build.opensuse.org/projects/security:zeek/signing_keys/download?kind=gpg`). VERDE en 4h17m.
- **DAY343**: #211 (Vault, una descarga por corrida). Nuevas abiertas: DEBT-LAB-ZEEK-REPO-HTTP-001 (Zeek por `http://`
  desde un espejo de OBS; la firma, comprobada) y DEBT-CRYPTO-POSTCUANTICA-001 (baja).
  DEBT-FIREWALL-ANTISPOOF-A8-INTERMITENTE-001 se amplió al bloque A2-A7.
- **Dependabot**: del lock de semgrep quedan 6 alertas (DEBT-AUDIT-SEMGREP-DEPENDABOT-001; 1 high, 5 moderate) desde el #270.
  No mergear sus PR sobre ese lock: rompen la versión exacta que pide semgrep y los hashes medidos.
- La deuda madre de terceros (DEBT-LAB-TERCEROS-DESCARGA-SIN-VERIFICAR-001) sigue ABIERTA solo por la caja de Vagrant
  (lente **F** medida DAY354: sin hash del fabricante, excepción documentada), hasta DEBT-LAB-CAJA-PROPIA-DEBIAN-001;
  la **G**, hecha DAY346 (#219); la **E**, DAY353 (#236).
- Siguen abiertas de DAY341: DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001 y DEBT-HARDENED-FALCO-DEB-SIN-HASH-001; de
  DAY339, DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001.
- Ramas: `fix/d346-auditoria-hallazgos`, borrada en local (en GitHub, comprobar). Archivo: `archivo/parcheadores-d346`
  (`d346_safe_exec_common.py`, `d346_comparar_loader_host.sh` y el parcheador de docs de DAY346); los anteriores,
  `archivo/parcheadores-d345`, `-d344` y `-d343` (con `d343_contar_descargas.sh`).
- Lab al cerrar DAY346: el del EMECAS verde de `bc3c56a51`.
- Pendiente de Alonso (DAY336): revocar sesiones y claves en OpenAI y en el proveedor de opencode; vaciar la Papelera.

## Lo siguiente, en este orden (decisiones de Alonso DAY331, DAY336-DAY362)
-1. **Lo primero, con prioridad ALTA y antes de ransomware** (decisión de Alonso DAY369):
   a. **Lo que dice la nota privada de Alonso para DAY375** (fuera del repo; la pega él junto a este prompt). Si no la pega, pedírsela.
   b. **DEBT-SNIFFER-RUIDO-PLANO-CONTROL-001**: resumir el Raft sin dejar de verlo; diseño acordado DAY370, falta el código (en ml-detector).
      Con el bronce de DAY371 quedaría el 8,92 % de las filas.
0. **Mantenimiento de `deploy-configs` (decisión de Alonso DAY362): HECHO** (DAY363 a DAY367; puntos a, b, b2, c, d y e).
   **Por colocar en el orden** (pedido por Alonso DAY364 y DAY365): DEBT-EMECAS-MAQUINA-PROPIA-001 (el PR con lo que depende de
   macOS, hecho, #309; falta la máquina), DEBT-EMECAS-ANFITRION-POR-PASO-001 (qué escribe tanto en el disco) y
   DEBT-FW-ESTADO-PERSISTENTE-001 (guardar y recrear ipsets y reincidencia; diseño antes que código).
   **Después**: DEBT-SNIFFER-LIBPCAP-CAMPOS-001 (la variante libpcap, su propio EMECAS); la limpieza de la raíz
   (DEBT-PAPER-EVIDENCIA-DDOS-V2-001, con su README, decisión de Alonso DAY360).
1. **Auditoría y lentes E y F: HECHAS** (auditoría, #223-#233; E, #236; F, medida y documentada como excepción, #238).
   Los otros defectos de `isolate.hpp`: hechos DAY355 (#251). Nueva DEBT-PAPER-EVIDENCIA-DDOS-V2-001: los 44 scripts de la evidencia DDoS v2
   de la raíz, a un sitio propio con sus targets (decisión de Alonso DAY354).
2. Menores. **Propuesta de Claude DAY366, sin decidir por Alonso**: solo estas antes del PR2c, y el resto cuando se pueda, para llegar a
   ransomware en enero. **Hechas DAY368**: el reload, los tests de `common/` y el bronce sintético. **Hechas DAY369**: los tests de
   `plugin-loader`, el punto 3 y el JSON estricto. **Queda**, justo antes
   del PR2c, DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001 (medir; toca Vault, como el PR2c). Lista completa: DEBT-PROVISION-FULL-REPETIBLE-001 (nueva DAY367: un fallo de
   `provision.sh` no se ve en el `Vagrantfile`), DEBT-DESPLIEGUE-CABECERA-ETCD-001 (nueva DAY367), DEBT-CODIGO-AVISOS-CLANG-TIDY-001 (nueva DAY350), DEBT-LAB-RUNTIME-STANDARD-001 (DAY296; hechas a, b y c1
   DAY356, c2 y c3 DAY357, d y e DAY359: **CERRADA**), DEBT-CONFIG-OBSOLETOS-RETIRAR-001 (nueva DAY356: solo `alerting` del firewall, cuando las
   plantillas de Jenkins estén al día; `scoring` de ml-detector NO es obsoleto, corrección DAY357),
   DEBT-FALCO-FIM-COMO-SYSTEMD-001 (nueva DAY357: la regla no se toca sin reproducirlo), DEBT-TSAN-INTEGRACION-SIN-SUDO-001
   (nueva DAY357),
   DEBT-AUTONOMIA-AVISO-ENTRE-VMS-001 (nueva DAY359: medir si el aviso de autonomía llega de control-N al firewall), DEBT-LOG-I18N-001 (nueva DAY356: catálogo de
   `msg` por `id`, gettext o JSON, campo `log.idioma` con defecto `es_ES`; sin prisa), la
   limpieza de los ficheros ignorados `.orig`/`.backup`/`.bak` del Mac (28 solo en `firewall-acl-agent`, `git status --ignored`; los borra
   Alonso),
   DEBT-COMPONENTES-SIN-ROOT-001 (nueva DAY363: el sniffer necesita `CAP_BPF` y `CAP_NET_ADMIN`, no root),
   DEBT-EMECAS-ANFITRION-POR-PASO-001 (nueva DAY363: carga, swap, `pmset -g therm` y MB escritos por paso; preocupa el
   desgaste del Mac), DEBT-TEST-INTEG-SIGN-ABORTA-001 (nueva DAY349), DEBT-ML-RESUMEN-INTERVALO-JSON-001, DEBT-TEST-IPS-REALES-LAB-001 (nueva
   DAY347), DEBT-LAB-APT-DOWNLOAD-SIN-REINTENTO-001,
   DEBT-HARDENED-FALCO-DEB-SIN-HASH-001, DEBT-EMECAS-RESUMEN-APT-001, DEBT-LAB-ZEEK-REPO-HTTP-001,
   DEBT-LAB-APT-DEBIAN-UPDATE-SIN-COMPROBAR-001,
   DEBT-TERCEROS-DESCARGA-COMUN-001 (hoy `lib_cache_fichero.sh` es solo de etcd),
   DEBT-LAB-CURL-NODOS-001, DEBT-LAB-HARDENED-VAULT-CLAVE-001, DEBT-MAKE-CHECK-LIBBPF-001,
   DEBT-SNIFFER-LIBBPF-ORDEN-LDCONFIG-001 (RUNPATH o `libbpf.a`; medir con `/proc/<pid>/maps`),
   DEBT-TERCEROS-PIP-COMUN-001 (`me_*`, `pya_*`, `sg_*` a una biblioteca), DEBT-AUDIT-SEMGREP-DEPENDABOT-001 (vigilar
   cada semgrep nuevo). En DEBT-LAB-VERSIONES-TERCEROS-001, Jenkins (se
   instala la última de pkg.jenkins.io; clave por huella, versión sin fijar; medido DAY340).
3. **DEBT-SNIFFER-FLOW-UID-TCP-LARGA-001: HECHA DAY369** (#322).
4. **PR2c** (Vault en clúster Raft; se borran `disco-sin-vault.json` y `VIGILANCIA_DISCO_JSON`): épico, partido si se
   puede. Dos o tres semanas (estimación de Alonso).
5. **Cabezas** (decisión de Alonso DAY337; datos etiquetados, BACKLOG-RESEARCH-ARTEX-TRAFICO-ETIQUETADO-001, con ARTEX descartado
   DAY368, después del inventario): la siguiente es **ransomware**. Su ruta llena la ventana que lee DDoS
   (`ring_consumer.cpp`: `set_aggregator(ransomware_processor_->get_aggregator())`, el único `add_event`), así que se
   mide que DDoS v2 y ransomware funcionan bien a la par. Justo antes de empezarla, un **inventario por cabeza** (DDoS
   v2, ransomware, internal, traffic): qué features consume, de dónde sale cada una (ventana del aggregator,
   estadísticas del flujo u otro sitio) y con qué ventana; después, antes la que comparta ruta y features con las ya
   hechas. La v1 de ransomware no vale (DEBT-RANSOMWARE-ML-HEAD-INERT-001); datos reales en red (DAY195, DAY316): el lab
   no tiene VMs Windows y Atomic Red Team entra con su commit fijado (RESEARCH-MITRE-ATTACK-RANSOMWARE-001). El
   entorno, `make ml-entreno`. `new_external_ips_30s` ya sale con `is_external_ip` medido y sin multicast (DAY339). El
   bronce anterior al 24-jul tiene IPs invertidas en el texto (DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001): no usarlo
   para entrenar sin tratarlo. Después de la v2 de ransomware, investigación: CPU por etapa (captura, extracción, cada
   cabeza) a varias tasas, para decidir entre un ml-detector con todas las cabezas o varios (repartir por flujo, no por
   cabeza; las ventanas compartidas, en un único sniffer).
   **Pregunta abierta para la v2 (DAY355)**: cómo evitar que el IRP aísle por un falso positivo (un ventilador
   mecánico) sin exigir que otra lente corrobore. Esa vía, descartada por Alonso: Zeek no da veredicto y Suricata vio
   el 1,5 % del Neris (206 de 14 188, README), así que la corroboración casi nunca llegaría. Ideas sin medir:
   persistencia en varias ventanas o dos cabezas, la corroboración como información del expediente y no como
   condición, y un sí humano para los hosts que el manifiesto marque. `auto_isolate` sigue en `false` hasta entonces.
   **Después de ransomware** (decisión de Alonso DAY366): DEBT-DDOS-SLOW-RAMP-001, primero reproducida en el lab y, si se confirma, una
   segunda base de memoria larga por víctima, con sus falsos positivos medidos.
6. **Documentación** (decidida DAY326): ADR-060 sección 7 y el procedimiento de DEBT-VAULT-SELLADO-ALERTA-001, contra la
   documentación de Vault 2.2.1; ADR-048 (DAY324-329) y ADR-060; y DEBT-DOCS-XGBOOST-001 (ADR-026 Track 1,
   `docs/XGBOOST-VALIDATION.md`, `docs/xgboost/`, README).
7. Por medir: suelo del manifiesto (b) (DEBT-PROTEGIDOS-SUELO-REVAULT-001); después, borrar en el defender
   `/var/lib/ml-defender/firewall-linaje-anterior/`.
8. Otras: DEBT-REPO-PARCHEADORES-EN-MAIN-001 (hechas la raíz y `tools/`, DAY354; quedan los `dNNN_*` de `scripts/`),
   DEBT-LAB-CAJA-PROPIA-DEBIAN-001 (épica, con la migración a trixie; no antes de estabilizar),
   DEBT-LIBSODIUM-SO-VERSION-CONFLICT-001 (medir antes `/proc/<pid>/maps`), DEBT-CRYPTO-NONCE-REINICIO-001 (medir
   primero), DEBT-DDOS-COLATERAL-LEGITIMO-001 (después del PR2, antes de REA; para dar por buena la v2),
   DEBT-EMECAS-PROGRESO-REFERENCIA-001, DEBT-EMECAS-ESPERA-ANFITRION-001, DEBT-E2E-VAGRANT-SSH-RESTO-001,
   DEBT-ONNX-RUNTIME-ORIGEN-001 (seguimiento), DEBT-BRONCE-ANTERIOR-D229-IPS-INVERTIDAS-001 (marcar, apartar o
   reescribir, nunca en silencio), subir de versión etcd-cpp-apiv3 (v0.15.4) y Temurin 21
   (DEBT-LAB-VERSIONES-TERCEROS-001, cada una con su EMECAS). Ramas locales del Mac con el remoto `gone` (24 en el
   `git branch -vv` de DAY338, de DAY202 a DAY337): revisar y borrar con `git branch -d`.
9. **Subir la fecha de Debian**: un commit que cambia `argus_debian_snapshot` y su EMECAS+++. No a una fecha con el
    `6.1.0-55` mientras el #1154153 siga abierto.
10. **DEBT-CRYPTO-POSTCUANTICA-001** (baja): inventario de dónde se negocian o firman claves y plan ML-KEM/ML-DSA cuando
    OpenSSL, Vault y libsodium lo soporten bien.
11. **RESEARCH-FIREWALL-LIBERACION-ASINCRONA-001** (investigación, no deuda; decisión de Alonso DAY355, sin fecha):
    sacar antes de tiempo del ipset de drop una IP inocente según lo que vean otras lentes, sobre todo Zeek (el caso
    que la motiva: componentes internos certificados que consultan el NTP y salían como falso positivo). Al revés que
    exigir corroboración para bloquear: solo hace falta que una lente describa tráfico inocente. En este orden:
    (1) medir cuánto tarda una observación de Zeek en poder consultarse y cuánto dura el primer escalón del castigo;
    (2) definir qué perfil de tráfico cuenta como inocente para cada componente certificado, empezando por el NTP;
    (3) diseñar con límites: soltar solo acorta el castigo (nunca lista blanca), nunca a reincidentes, queda en el
    log quién la soltó y por qué, y si vuelve a disparar la escalada sigue como si no se hubiera soltado.
12. **Consola de operación** (decisión de Alonso DAY296, ratificada DAY355): propia, a la medida de aRGus (quién está
    bloqueado, por qué, cuánto y cuándo se suelta; salud del pipeline; consultas al grafo). Orden: núcleo fiable,
    después REA en Jenkins y después la consola. Antes de diseñarla, una sesión para estudiar los paneles de Malcolm y
    Security Onion con preguntas concretas (cómo presentan un incidente de principio a fin, qué decide quien mira cada
    pantalla), no para copiarlos. Los dos, en el README («Related open-source work», DAY356).

13. **Prueba del despliegue con systemd** (decisión de Alonso DAY356): arrancar el pipeline con las unidades
    `ml-defender-*.service` (hoy instaladas y desactivadas), parar un componente dejando los demás y volver a arrancarlo,
    y medir cómo reacciona. Antes, que las tres unidades usen el mismo `-c` y los mismos logs que el arranque de tmux
    (el `-c`, hecho DAY356 y DAY357; los logs, por comprobar).

**Al fondo de la cola, en este orden** (decisión de Alonso DAY367):
14. **DEBT-DESPLIEGUE-COMBINACIONES-001**: parte del despliegue, dominio de Jenkins, y proceso distinto del que forja los JSON.
    Comprueba lo forjado y, si hay una combinación de campos imposible, un rango imposible o un formato inadecuado, para el build y
    avisa al admin por Discord. Las reglas, en un DSL común para los JSON, que usaría también `--check-config`. Las comprobaciones de
    los binarios siguen mientras se afina. Un valor que no llega, o que llega mal, toma el defecto del código y el componente arranca;
    si llega mal, falta la alerta a Discord que lo diga (hoy, `[CONFIG-DEFAULT]` se queda en el log). Las combinaciones no las validan
    los componentes (DAY362).
15. **BACKLOG-DEPLOY-CALCULATOR-001**, con el ADR nuevo de los valores según el hardware (Jenkins/Jinja/Ansible, no el código):
    primero, con el hardware del laboratorio, para aprender a hacerlo. El ADR junta ADR-041, ADR-034, ADR-006,
    BACKLOG-BENCHMARK-CAPACITY-001, el barrido de `flow_table` y los rangos provisionales de DAY360 y DAY361.

## Lecciones medidas (DAY334-374)
- **Antes de dar una causa por nueva, buscarla en el BACKLOG** (DAY374, el freno del Mac).
- **Un cartel con una orden dice en qué máquina va** (DAY373).
- **Con dos decodificadores hijos en Wazuh, los dos llevan `prematch`** (DAY373): si no, el segundo no se prueba nunca.
- **Un comando que mergea lo dice antes de que se pegue** (DAY373). Alonso prefiere el que crea el PR y lo mergea de una vez, con el EMECAS verde.
- **Una predicción fallida se investiga aunque salga `PASA`** (DAY372, el R3 aprobaba sin haber visto el ataque).
- **Mirar las horas de una salida en verde** (DAY372): 40 s en una línea habrían tumbado el EMECAS cinco horas después.
- **Un test que fabrica sus datos con el mismo error que el código pasa igual** (DAY372): leer el formato del código que los escribe.
- **Las órdenes para una VM se dan enteras, para pegarlas en el Mac** (DAY372): `vagrant ssh defender -- -t "sudo …"`.
- **Al cambiar un formato, el test lee el del código; no lleva su propia copia** (DAY371, el fichero de estado v2 y el veredicto del reinicio).
- **Un número bajo no prueba un arreglo si no ha pasado lo que lo provocaba** (DAY371-372): el corte se provocó con `setlinkstate3 off`.
- **Al vigilar una corrida, mirar primero si el log crece** y si existe `emecas_actual.rc` (DAY371: 48 minutos parada sin verlo).
- **Antes de relanzar un EMECAS, sueltos los pasos que no llegaron a correr y dependen del cambio** (DAY371).
- **Una regla simulada se prueba con un ataque de verdad antes de darla por buena** (DAY370, el resumen del bronce: dos versiones fallidas).
- **Lo que hace el lab por el sniffer esconde lo que le falta en producción** (DAY370, el modo promiscuo).
- **Una medida que cambia el lab puede provocar lo que se mide después** (DAY370): apuntar la hora de cada cambio.
- **Lo que un sensor deja de mirar lo acaba eligiendo el atacante** (DAY369, `capture.filter`): una exclusión «por ruido» es un hueco.
- **Un test fuera del EMECAS se pudre** (DAY369: `test-plano-control`, en rojo desde DAY334).
- **«Menor» se dice después de leer el código**, no por el título de la deuda (DAY369, el JSON estricto).
- **El eBPF se prueba en el entorno de Claude** (DAY369): qemu con el `linux-image` de Debian 12 del lab (bajado por apt, con su firma) y
  clang 14; `test-sniffer-puertos` da allí lo mismo que en el defender. Hay que montarlo en cada sesión.
- **Un paso nuevo del EMECAS se comprueba en el `Makefile`**: `make -n emecas` se corta antes de llegar si no hay Vagrant (DAY369).
- **Un paso verde no prueba que se ejecutara un test** (DAY368, `plugin-loader`): `ctest` sin tests sale con 0; mirar cuántos ha corrido.
- **Un test dormido se lee antes de despertarlo** (DAY368): dos de tres traían un fallo propio.
- **Antes de proponer un cambio, buscar su deuda en el BACKLOG** (DAY368: `test_payload_analyzer`, abierta desde DAY309).
- **`vagrant up --no-provision` no arranca el Vault de desarrollo del defender** (DAY368): `vault: STOPPED` ahí no es un fallo.
- **`paso N/M` del EMECAS: la M es la de la última corrida verde** (DAY368: `/82` con 85 pasos).
- **«salida 0» no prueba que se ejecutara lo nuevo** (DAY367, `provision.sh`): se busca la línea que solo escribe el código nuevo.
- **Una alerta que no llega se persigue hasta la causa** (DAY367): parecía una espera corta y era el agente de Wazuh perdiendo líneas.
- **Un CRITICAL se atribuye por su hora y su proceso**, no por parecido con una deuda conocida (DAY367, los de los Actos I y III).
- **Ansible 2.14 convierte en objeto una variable con texto JSON** (DAY367): se lee con `lookup` dentro de cada expresión.
- **Un PR de Dependabot sobre un lock de cierre completo no se mergea sin instalarlo** (DAY366, #306): el bot no mira si el paquete raíz
  fija la versión.
- **El paso en curso del EMECAS se lee en el log, no se deduce del que falta** (DAY366).
- **ggshield toma por una contraseña un `NOPASSWD` seguido de una ruta** (DAY365 y DAY366): se separa el texto en dos; nunca `SKIP`.
- **Una intermitencia ya apuntada que tira el gate se arregla antes que otras menores** (DAY364: dos EMECAS caídos por deudas de
  DAY320 y DAY347).
- **Lo que cambia el primer arranque se prueba en una VM recién creada** (`control-3`) antes de gastar un EMECAS (DAY364).
- **Un límite se lee en el código antes de decir qué hace** (DAY365: el de swap del EMECAS solo se mira al arrancar).
- **El prompt se cierra al final del día** (DAY365: el de la mañana no recogía tres ramas hechas por la tarde).
- **Un binario que ignora los argumentos que no conoce convierte una errata en un arranque** (DAY364, firewall): se prueba
  con una errata.
- **Antes de añadir una opción, mirar si ya hay otra que diga hacer lo mismo** y medir si lo hace (DAY364, `--test-config`).
- **Un test que rompe el código con `sed` depende del texto de esa línea** (DAY364): al cambiar una firma, `git grep` de la
  línea también en `scripts/testing/`.
- **Las cuentas se ejecutan, también las de las predicciones** (DAY363: «9 líneas PASA» de un desglose que sumaba 8).
- **Un test que busca un texto en el log lo encuentra en el nombre del fichero de prueba** (DAY363, `sin_cabezas.json`):
  se busca la clave=valor (`motivo=sin_cabezas`).
- **Dos corridas se comparan paso a paso con las líneas `✅ <paso> en <tiempo>`** (DAY363), no por el paso en que va cada
  una a una hora; y las descargas, con la suma de los `Fetched`.
- **Un commit en un comando se nombra sin ambigüedad** (DAY363: «el commit del paso 1» podía ser dos).
- **Una configuración copiada de struct en struct se mide marcando también los destinos** (DAY361): una copia no es un uso.
- **En ERE, `\|` es alternancia** (DAY361): para casar una barra, `[|]`.
- **Un comodín se cuenta por cada sitio donde casa** (DAY361: predije 53 `[CONFIG-OBSOLETO]` y eran 55).
- **El compilador mide el uso mejor que un grep** (DAY360): `[[deprecated]]` en cada miembro, con un control que lo dispare.
- **Un test se prueba rompiendo el código** (DAY360): una mutación por test nuevo, y debe detectarla.
- **Un nombre retirado puede volver con otro significado** (DAY360): `ml.level2.ransomware.threshold`, falso y luego el bueno.
- **Comparar el `--stat` de cada commit con el esperado** (DAY359): un commit que faltaba lo delató el siguiente.
- **Tener un test no es pasarlo** (DAY359): los tests de etcd-client existían y el EMECAS no los lanzaba.
- **Un criterio de E2E comprueba lo que debe cumplirse siempre, no lo que suele pasar** (DAY357: «1 bajo presion»). «Es
  indeterminismo» solo vale después de mirar los datos; no se relanza hasta que salga verde.
- **Antes de lanzar un EMECAS, `ps -axo pid,ppid,pgid,lstart,command | grep '[m]ake emecas'` vacío** (DAY358: el lanzador
  de una corrida murió con su `make` vivo, y se lanzó otra encima).
- **Comprobar un `.cpp` con los avisos de SU CMake** (`target_compile_options`; ml-detector lleva `-Wconversion
  -Wsign-conversion`), además de `-O3 -flto -Werror` (DAY357: el 1.er build cayó por `config_log.hpp`).
- **Una lista de sitios hecha con un `grep` del patrón bueno no ve los malos** (DAY357: los arranques sin `-c`): buscar el
  binario en posición de orden, en todo el repo.
- **Un CRITICAL de Falco: mirar `proc.cmdline` además de `proc.exepath`** y leer la regla antes de culpar al PR (DAY357:
  `wazuh-syscheckd` salió como `systemd`). Antes de destruir el lab: `journalctl` de los dos servicios y
  `sudo bpftool map dump name counter_maps` (eventos perdidos por Falco).
- **Un test que llama a `make` y que el EMECAS lanza desde otro `make` hereda `PROFILE` por `MAKEFLAGS`** (DAY356: pasaba
  a mano y cayó en el EMECAS): el `make` interior, con `env -u MAKEFLAGS -u MFLAGS -u MAKELEVEL -u MAKEOVERRIDES -u
  PROFILE`; probarlo también con `make PROFILE=production <target>`.
- **Un test que lee el árbol del disco ve los ficheros ignorados** (DAY356: `main.cpp.orig` y `.backup` del Mac con las
  rutas viejas): leer solo los trackeados (`git ls-files`), con su contenido del disco.
- **Un fallo de NTP en la provisión puede ser una VM apagada** (DAY356: el defender en `poweroff` porque `VBoxSVC` se cayó
  en el reload, que salió con 0): `vagrant status`, `VBoxManage showvminfo <vm> --machinereadable` (`VMStateChangeTime`
  en UTC), el `VBox.log` de cada VM (`Log opened` y duración) y `~/Library/Logs/DiagnosticReports/VBoxSVC-*.ips` antes de
  culpar a la red. Una VM apagada por perder su `VBoxSVC` queda en `poweroff`, no en `aborted`.
- **Un `rc` mayor que 128 es una señal (rc - 128)** (DAY358: 141 era SIGPIPE, no una espera corta): se mira antes que los
  tiempos. El `printf` de bash a un socket hace una escritura por línea.
- **Un caso de test nuevo se prueba también contra el código de antes** (DAY358: el primero pasaba con el script roto).
- **Los pasos del EMECAS se cuentan en su log** (`paso N/M`), no con `grep -c` en el `Makefile` (DAY356: dije 65 y eran 64).
- **Una variante rota que «cae» puede caer por otro motivo**: mirar por qué cae cada una (DAY356: las ocho caían por
  los `.orig`).
- **Antes de declarar «se lee en silencio», mirar si alguien usa lo leído** (DAY356: `alerting_json` se asignaba después
  de construir el `BatchProcessor` y nadie lo leía: código muerto, no solo silencioso).
- **Probar con los flags y el compilador del perfil que va al EMECAS**: un test enlazado a mano sin `-O3 -flto` no ve
  los avisos que `-Werror` convierte en error; el `make pipeline-build` del defender, antes del EMECAS, lo cazó (DAY355;
  la lección de DAY339, otra vez).
- **GCC 12.2 con `-O3 -flto` da `stringop-overflow` en `const char* + std::string`**: se escribe con `+=`. Ni g++ 13 ni
  g++ 12.4 lo reproducen: manda el compilador del defender. Y al revés (DAY355, tarde): el g++ 12.4 de Claude da uno en
  `fmt` que el defender no da; antes de abrir una deuda por un aviso, se mide en el defender.
- **Una deuda que solo vive en una línea del BACKLOG se pierde** (DEBT-LAB-RUNTIME-STANDARD-001, de DAY296 a DAY355):
  al abrir una deuda, va también a «Lo siguiente».
- **`$(…)` entre comillas dobles en un `vagrant ssh -c "…"` se expande en el Mac**, no en la VM; lo que tenga que
  ejecutarse en la VM, en un script de la VM o entre comillas simples.
- **El log del EMECAS no dice sobre qué commit corrió**: se ata con el push antes de lanzar y `git diff --stat <commit>
  main` vacío al mergear.
- **Un parcheador que se niega porque el sha256 ya es el de llegada**: el cambio ya está en el disco; se comprueban los
  sha256 de llegada de todos los ficheros (`shasum -a 256 -c`) antes de commitear.
- **En `CMakeCache.txt`, una variable que el CMake no declara con `option()` sale como `UNINITIALIZED`**: el valor vale,
  el tipo no.
- **En un `git worktree`, `.git` es un fichero**: un parcheador que comprueba la raíz con `isdir(".git")` falla ahí.
- **El `mktemp -d` de macOS no respeta `TMPDIR`** (DAY354: crea en `/var/folders/…/T/`): un test del Mac comprueba
  que el temporal existe y se borra; los temporales del Mac se cuentan en `getconf DARWIN_USER_TEMP_DIR`.
- **En YAML, `: ` dentro de un escalar sin comillas lo parte** (`--only-binary=:all: -r`): pasar el fichero por el
  parser antes de entregarlo.
- **Antes de borrar un script muerto, mirar si es la procedencia de un dato publicado o por publicar** (DAY354: 44 de
  49 sostenían cifras de la cabeza DDoS v2). «Nadie lo nombra» por subcadena da falsos vivos, nunca falsos muertos.
- **Una lente que pide «el hash del fabricante» empieza midiendo si el fabricante lo publica** (DAY354: la caja,
  `checksum_type: none`); un hash propio no se presenta como del fabricante (decisión de Alonso).
- **Que una herramienta baje un `.md5` no quiere decir que lo compruebe** (DAY353, suricata-update: solo para su
  caché): leer en su código para qué lo usa y mirar en el log qué hizo.
- **Antes de fiarse de la salida 0 de un validador, hacerle fallar a propósito** (`suricata -T` con una regla rota: 1).
- **Un recuento propio y el de la herramienta pueden contar cosas distintas** (Suricata: dos firmas por regla `<>`).
- **Un ayudante de test que compara la salida de `$(…)` exige también su código de salida** (vacío contra `''` pasaba).
- **Una duración medida fuera del EMECAS no vale para dentro** (DAY352: clang-tidy, 679 s con el pipeline parado y
  1320-1437 s en el EMECAS): un límite se fija con la medida del sitio donde va a correr.
- **Una línea de log escrita con varios `<<` la parte otro hilo** (DAY352, R2 del reinicio): se compone entera y se
  escribe de una vez; se provoca con dos hilos y se cuenta.
- **Un test que busca un texto en la salida de `make` lo encuentra también en la orden impresa** (receta sin `@`):
  anclar al principio de la línea.
- **Comprobar un paso por su nombre no ve la orden que lanza**: comparar la línea entera.
- **Pila de dos PR sin reescribir** (DAY352, bien): B incorpora A con `git merge`; EMECAS sobre la punta; A contra main
  y merge; B contra main y merge; `git diff --stat <punta> main`, vacío.
- **Un test que lee el índice (`git ls-files`) se pasa después del `git add`** (DAY351): antes falla aunque el disco
  esté bien.
- **`make test-components` no corre los tests de crypto-transport** (van en `test-libs`, `make crypto-transport-test`):
  se busca `Test #N: <nombre> … Passed`, no el nombre en el build.
- **Un recuento atribuido a una causa se comprueba aviso por aviso** (DAY350: dos `DeadStores` dados por `assert`
  muertos; uno era una variable sin leer, DAY351).
- **`git commit -m … -- <ruta>` confirma solo esa ruta**: lo demás del índice sigue ahí para el siguiente commit.
- **`\x` en un literal se come todos los dígitos hexadecimales que le siguen** (DAY350: `"\x00e"` es 0x0E): para un
  nulo, `\0`; un test comprueba su dato antes de usarlo.
- **Un build Release de CMake añade `-DNDEBUG`** (DAY350, crypto-transport): un `assert` vivo deja su expresión en el
  binario (`strings`); se blinda con `#ifdef NDEBUG` / `#error`.
- **clang-tidy hace `chdir` al `directory` de cada entrada**: una copia del build crea esos directorios.
- **Un inventario por nombre de fichero choca entre componentes**: buscar dentro de cada uno.
- **`grep -w` toma el `-` como separador** (`audit-clang-tidy` casa en `audit-clang-tidy-instalar`).
- **El código de salida de una tubería es el del último** (`apt-get --assume-no … | tail`: 0).
- **Un comodín `/vagrant/*/*` recorre por vboxsf cada directorio** (`logs/correlation`): rutas explícitas.
- **No relanzar una medida que escribe en las mismas rutas con la anterior viva.**
- **Complejidad lineal también en las herramientas propias** (un `difflib.SequenceMatcher` sobre el `Makefile`).
- **La salida de `vagrant ssh -c` guardada desde una terminal lleva colores ANSI y `\r`** (DAY349): un `grep` de varias
  palabras falla en silencio; antes, `sed 's/\x1b\[[0-9;]*m//g'`. El log del EMECAS sale sin colores.
- **Compilar a mano un plugin invalida su `.sig`**: `make sign-plugins` antes de `plugin-integ-test`.
- **Un fichero fabricado tiene que reproducir el error sin la configuración** (DAY349: `TEST_F` dentro de un namespace;
  la macro de libbpf con una llamada detrás): medirlo antes de dar el test por bueno.
- **Un recuento se apunta con su comando** (el «16 `[error]`» de DAY346 no se pudo reproducir).
- **En el pie de un fichero, ningún sha256**: va solo en el mensaje, pegado de la salida del cálculo (DAY347 y DAY348).
- **Un intermitente se provoca** (DAY347): forzar la causa sospechada con un control (ping de control-2: 20 de 20;
  del client: 0 de 20). Repetir el EMECAS no dice nada nuevo; partir los CHECK compuestos con el esperado, el leído y
  una relectura, sí («un paquete de más, y no tarde»).
- **Un test que toma direcciones reales del lab como «de prueba» recibe tráfico real**: TEST-NET (RFC 5737) e
  interfaces propias del test.
- **Un veredicto que cuenta líneas de detalle topadas falla en cuanto hay más que el tope**: contar con los contadores.
- **Un corte «antes/después» entre dos logs**: resúmenes por temporizador (ml-detector) y por evento (firewall); esperar
  más que los dos periodos con la fuente parada.
- **Una rama con su EMECAS caído por causas ajenas**: arreglarlas en sus PR, mergearlos, `git merge main` en la rama y
  repetir su EMECAS (DAY348: tres seguidos, verdes).
- **En este repo `core.fileMode` es `false`**: un fichero nuevo entra como `100644` aunque sea `-rwxr-xr-x`, y un
  `git diff --summary` vacío no demuestra que un parcheador conserve el modo: `ls -l` antes y después.
- **`sh()` de un test puede añadir `2>&1`**: un `2>/dev/null` dentro no sirve; probar la comprobación con el mismo
  `sh()`.
- **Un filtro de `tcpdump` en una interfaz promiscua capta tráfico para otros hosts** (`P`): `-Q in` y el destino.
- **El EMECAS para en el primer fallo**: dos fallos en pasos distintos no coinciden nunca en los logs.
- **`timeout` sale con 124** al vencer.
- **Un pie de fichero también lleva números**: el sha256 se pega del cálculo, también ahí (DAY347, uno sin calcular).
- **macOS cierra la sesión por inactividad aunque `caffeinate` impida dormir** (`AutoLogOutDelay`; desactivado).
- **Un «cuelgue» medido sobre `/vagrant` puede ser vboxsf**: repetir sobre una copia en el disco de la VM antes de culpar
  a la herramienta (DAY346: semgrep, más de 900 s frente a 10,5 s).
- **`con_limite.pl` mata en silencio y sale con 142**: si falta el `echo "salida $?"` final, se cortó.
- **`&& echo PASSED || echo FAILED` sale siempre con 0**: en el `Makefile`, una prueba se encadena solo con `&&`.
- **Un recuento con `grep` se prueba antes contra una línea conocida** (DAY346: `[A-Z0-9]+` no casaba con «4a»).
- **Un test en rojo: un caso que haga lanzar al código viejo deja pasar a los demás sin probar nada**; separar ese caso.
- **Un `nosemgrep` esconde lo que sigue ahí**: al auditar, revisar la lista de `nosemgrep`.
- **`ctest` no enseña la salida del test**: se busca `Test #N: <nombre> … Passed`.
- **Un ancla con `\n` no existe en la última línea de un fichero sin salto final.**
- **`gh pr create` con `Post "…/graphql": EOF`** es un corte: `gh auth status`, `gh api rate_limit`, `gh pr view` y
  repetir.
- **Un test que falla solo en un entorno: leer qué hace allí la herramienta antes de tocar el código** (DAY345: el
  `tar` del entorno de Claude cambia por un fichero un enlace que sale de la carpeta; el de Debian y el del Mac, no).
- **Un parcheador por anclas: si dos cambios están cerca, sus contextos se pisan**: una sola ancla, y comprobar que,
  aplicadas en orden, dan exactamente el fichero nuevo (DAY345).
- **`date -d "… +256 minutes"` de GNU toma `+256` como zona horaria** (DAY345: 05:19 en vez de 11:30): sumar en
  segundos, con `@epoch`.
- **Una caché para una VM que no usa el producto**: el defender lo deja comprobado en la caché sin instalarlo, y solo
  con la caché encendida (DAY345, etcd).
- **Una prórroga de OBS puede estar en build.opensuse.org antes que en download.opensuse.org**: mirar las dos antes de
  decir «no prorrogada» (DAY344). Y un EMECAS anterior a una caducidad no prueba su arreglo: hace falta la medida de
  después.
- **«No commits between main and <rama>» en `gh pr create`** es un PR ya mergeado desde la web (DAY343, DAY344):
  comprobar con `git log origin/main`.
- **Un parcheador con datos en líneas largas, con los datos escapados en ASCII** (`ascii()`, no `repr()`): el Python
  3.9.6 del Mac rechazó un UTF-8 válido («Non-UTF-8 code») en una línea de miles de caracteres (DAY343).
- **Un recuento «por red» cuenta también `http://`** (DAY343: Zeek no salía en el de `https://`).
- **Un intermitente se mide también en aislado, con el lab en reposo, antes de relanzar** (DAY343: 20/20 bien frente a
  1 fallo en la corrida). Y antes de dar por hecho qué falló, leer las líneas (predije la 158; eran la 146 y la 149).
- **apt vuelve a bajar un .deb local si el repositorio del mantenedor está en las fuentes** (DAY342: en el defender,
  `apt-get install ./<deb>` bajó otra vez Falco y el agente de Wazuh, misma versión y mismo hash): una copia comprobada
  en `/var/cache/apt/archives`, con el nombre que apt espera, lo evita («0 B/13,6 MB»).
- **«Una sola descarga» se mide contando los `Get:` por red de todo el log** (DAY342: en DAY341 se miró la línea del
  paso de descarga y se escapó la del `apt-get install`).
- **Antes de predecir un recuento, leer el orden de las VMs** (DAY342: predije 7 agentes con su grupo y eran 3; los
  cuatro primeros se provisionan antes que el manager, igual que en DAY341).
- **`vagrant ssh -c` habla el idioma de la VM**: apt escribe `Des:` donde el log del EMECAS escribe `Get:`.
- **Un comando con un hueco (`FECHA`) no es un comando**: se da con el nombre real.
- **Una caché que sobrevive entre corridas esconde la descarga** (DAY341: el EMECAS «desde cero» no bajaba Falco,
  «ya presente»): «desde cero» incluye la caché; mirar en el log si el artefacto se bajó.
- **Antes de instalar desde el fichero, leer sus dependencias** (`dpkg-deb -f <deb> Depends Pre-Depends Recommends`).
- **El defecto del código, el valor del fichero** (DAY308): si cambia lo decidido, cambian los dos.
- **Un mensaje con un comando también se prueba** (DAY341: `--provision-with falco` en un mensaje; `falco` solo tiene
  `name:`).
- **Un `git rm` deja el borrado en el índice**: entra en el siguiente commit aunque el `git add` nombre otros
  ficheros; el `git rm`, justo antes del commit al que pertenece.
- **Psych (YAML 1.1) lee `yes` como `true`**: un booleano se prueba con el parser que lo lee.
- **`gh pr create` con un 504**: repetirlo y comprobar con `gh pr view` que hay un solo PR.
- **Un `pip install` sin versión: dos corridas no prueban lo mismo** (DAY340: 1.186.0 en DAY336, 1.187.0 en DAY339).
- **El cierre de un paquete incluye sus extras** (DAY340: `mcp` → `pyjwt[crypto]` → cryptography): el cierre real, el de
  `pip download` en un entorno limpio, no un recorrido de `Requires-Dist` sin extras.
- **El hash del lock, el del fichero que elige el pip de destino** (DAY340: cryptography `manylinux_2_34` en el
  defender, `manylinux2014` fuera; los dos en PyPI).
- **Un lock nuevo trae las alertas de Dependabot de su cierre**: antes de prometer un arreglo, leer en el METADATA del
  paquete raíz si fija sus dependencias (`mcp==1.29.0` en semgrep 1.187.0).
- **Inventariar descargas por canal** (apt, fichero, git, pip, reglas, cajas): `git grep -e wget -e curl` no ve
  `suricata-update`, la caja de Vagrant ni las reglas de un registro.
- **Un fallo conocido en el EMECAS**: contar `FALLA linea N` en todos los logs guardados y repetir el EMECAS entero
  (DAY340: A8, 2 de 19, siempre la 158; la repetición, verde).
- **`git pull` enseña el stat del fast-forward**: no es la salida del `git diff --stat` que va detrás.
- **Las cuentas se ejecutan** (DAY339): una resta de cabeza dio 41 430 272 donde eran 39 430 272.
- **Un criterio de «sospechoso» ancho da cifras sin significado** (DAY339: toda IP acabada en `.10` o `.127` contaba
  como «privada al revés»). Antes de contar, calcular lo que daría el azar.
- **`sort | head` con `pipefail` sale con 141** (SIGPIPE): `sed -n '1,Np'`.
- **Mirar el valor tal cual antes de agrupar**: `int(x/86400)` mete en el «día 0» vacíos, negativos y segundos desde
  el arranque. La fecha de modificación de los ficheros fecha lo que la columna no puede.
- **Un parcheador que sustituye un fichero conserva su modo** (`os.replace` dejaba `100644` un `100755`):
  `git diff --summary` vacío antes del `git add`.
- **Antes del EMECAS, `make pipeline-build` y `make test-components` en el defender**: el CMake entero con los flags de
  production; un fallo ahí no cuesta una corrida de 4 h.
- **`gh pr create` siempre con `--title` y `--body-file`**, y con la rama ya en GitHub («Head ref must be a branch» es
  que falta el push); sin `--title` entra en modo interactivo y «Continue in browser» no crea nada.
- **En el Mac, un fichero descargado con el mismo nombre sustituye al anterior** en Descargas (sin `(1)`): el nombre,
  con `shasum`, no supuesto.
- **Un test se prueba también contra el código roto a propósito** (DAY339: con la IP invertida, 9 y 13 fallos; contra
  el código anterior, exactamente los casos nuevos).
- **`/tmp` del Mac no es archivo** (DAY338: se perdieron los parcheadores de DAY336 con un reinicio): todo
  parcheador, también los de documentación, a `scripts/etcd_ha/` y desde ahí, hasta su rama de archivo.
- Un parcheador con ficheros enteros dentro (líneas de miles de caracteres) se entrega como fichero, no con
  `cat <<'EOF'`; Alonso comprueba su sha256 en el Mac antes de ejecutarlo.
- Lo que no se ha medido se dice como predicción; el EMECAS la convierte en medida (DAY338: pip como root en
  `/usr/local`, comprobado en el log).
- Antes de borrar una rama con commits propios: `git merge-base --is-ancestor <commit> main`. Un `git diff` no vacío
  puede ser main por delante (`fix/lab-terceros-vault`, DAY338).
- **Pilas de PRs** (DAY335 #184-#189, DAY336 #193, DAY337 #197: tres veces): mergear un PR cuya base no es main no lo
  lleva a main, y avisar de cambiar la base antes de pulsar no ha bastado. Método desde DAY337 (DAY339 #202+#203: bien):
  el EMECAS se corre sobre la punta de la pila; se abre y mergea el primer PR contra main; el siguiente se abre
  **después**, ya contra main. Al final, `git diff --stat <commit del EMECAS> main` vacío.
- Ningún número sin su medida (ver arriba). Un sha256 que no coincide es motivo para no ejecutar, aunque luego resulte
  que el error estaba en el número.
- Antes de quitar algo de la base, buscar quién lo usa también por debajo: `to_numpy()` de pyarrow necesita numpy
  aunque pyarrow no lo declare. Mejor quitar la dependencia que verificarla.
- `sys.modules['x'] = None` en un test prueba que el código no usa `x` aunque `x` siga instalado.
- Un EMECAS lento: sumar los `Fetched <MB> in <tiempo>` de apt por VM y paso antes de sospechar del PR (DAY337: los
  mismos MB, 3,5 veces más lento).
- En zsh, nada de `<…>` en un comando (lo toma por redirección): escribir el valor; `gh pr view|diff|edit` aceptan el
  nombre de la rama.
- Al aplicar dos piezas seguidas, commitear cada una antes de empezar la siguiente.
- `git grep -e wget -e curl` no ve los `git clone` ni los `pip install`: también son descargas.
- Antes de fijar algo, preguntar quién lo usa (Atomic Red Team, CMake y Crypto++, semgrep: solo `make audit`; el
  entorno ML: nadie del pipeline ni del EMECAS).
- Un `pip install` sin `--upgrade` da por bueno lo de apt: ver a qué fichero resuelve el `import` antes de fijar.
- `--require-hashes` pide el cierre entero: medir el árbol (`pip3 show`, `Requires:`), no solo las versiones (DAY337:
  `six`, que llegaba por apt).
- `vagrant ssh -c` corre como `vagrant`: un `pip install` sin root acaba en `~/.local`.
- `apt-get update` sale con 0 con un repositorio caído: `--error-on=any` (apt 2.6.2 la tiene).
- Un servidor intermitente no deja patrón: contar en los logs por VM y corrida antes de construir hipótesis.
- Un test que falla una vez: repetirlo y contar en los logs antiguos antes de culpar al PR (antispoof A8: 1 de 36).
- Tras destruir el lab, esperar a que la carga a 5 min baje de 6 antes de lanzar (el EMECAS mide en el paso 3).
- El sha256 de algo compilado no es una referencia (etcd-cpp-apiv3 no es reproducible): se contrasta el commit.
- Con dos alternativas de igual prioridad, `update-alternatives` mantiene la que estaba: rutas explícitas.
- Antes del EMECAS, `git status`.
- A las ramas de archivo no se les abre PR: GitHub deja mergearlas con un clic (#171 y, DAY345, #217). El «Compare &
  pull request» que ofrece tras el push, se ignora.
- Dos instaladores de lo mismo esconden cuál manda. Lo importante, en un único lugar.
- `ldd` de una biblioteca suelta no dice qué carga un proceso; para eso, `/proc/<pid>/maps`. Si un resultado
  contradice algo que funciona desde hace meses, sospechar primero de la medida.
- `pgrep -f <nombre>` dentro de `vagrant ssh -c` se encuentra a sí mismo: `pgrep -x`.
- Una clave de repositorio sin comprobar se cambia sin que nadie lo vea: huella en `provisioning/<producto>/CLAVE`,
  contrastada con el mantenedor por otro canal. Si el mantenedor no firma, su hash o el commit del tag.
- Antes de afirmar qué hace un `.deb`, abrirlo (`dpkg-deb -e`/`-c`). Antes de predecir, leer el bloque.
- En awk, nada de intervalos `{n}`; los tests del Mac, también con `mawk`.
- Tras cambiar de rama, `git log --oneline -3` antes de commitear; si los commits caen en otra rama,
  `git merge --ff-only`, sin reescribir.
- El log del EMECAS está en `logs/lab/emecas/emecas_<fecha>.log` (y `emecas_actual.log`); el resumen, en
  `logs/lab/emecas/<fecha>T<hora>_emecas+++/resumen.md` (`sed -n '/^## Falló/,$p'`), con un log por paso.
- Los `.py`/`.sh` se entregan como bloque `cat > f <<'EOF'`, con su sha256 comprobado en el sitio.
- Un programa que da a un agente el teclado de tus terminales es un shell remoto: no en el Mac del lab.

## Datos útiles
- Nodos: control-1 `192.168.100.20`, control-2 `.21`, control-3 `.22`; 1024 MB, 2 vCPU. etcd 3.6.16 (cliente 2381,
  peers 2382, mTLS, RBAC por CN). Vault 2.2.1 en control-1. Además, el defender corre un Vault de desarrollo (medido
  DAY354: `vault server -dev`, 2.2.1, `inmem`, `argus-dev-token`, `127.0.0.1:8200`) del que leen `make
  test-dual-compilation` (paso 2; desde DAY355 compila en `/tmp/argus-dual-compilation/<paso>` del defender, con
  `scripts/testing/dual_compilation.sh`) y `test-e2e-vault`. Clave transit: huella `a1b73e22cf85899a`.
- VMs en VirtualBox: `ml-defender-gateway-lab`, `ml-defender-client`, `argus-suricata`, `argus-zeek`, `argus-wazuh`,
  `argus-control-1/2/3`; en Vagrant: `defender`, `client`, `suricata`, `zeek`, `wazuh`, `control-1/2/3`. VirtualBox
  7.2.10; Guest Additions de la caja 6.0.0. Caja `debian/bookworm64` 12.20240905.1 en todas. apt 2.6.2.
- Kernels: caja `6.1.0-25-amd64` (6.1.106-3); el del lab, el de la fecha: `6.1.0-54-amd64` (6.1.190-1).
- Terceros en `provisioning/<producto>/`: Falco 0.43.1 (`SHA256` del .deb, `7b89e294…`; caché de descargas DAY341),
  Wazuh 4.14.10-1 (`SHA256` del .deb del agente, `873cfec3…`; caché de descargas DAY342),
  Zeek serie 9.0 (hoy 9.0.2-0, DAY365; clave de OBS `F9FA…85CA` desde la API, caduca el 26-ene-2029, DAY344; el espejo da la
  misma desde, al menos, el 3-dic), ONNX Runtime
  1.17.1 (NuGet, SHA512), libsodium 1.0.19 (minisign + SHA256), Vault 2.2.1-1 (clave apt `D55C0D1A…CA026560`;
  `SHA256` del .deb, `4bc5e8c3…`; caché de descargas DAY343),
  Arrow/Parquet 24.0.0-1 (las 25 claves de `downloads.apache.org/arrow/KEYS`), etcd 3.6.16 (SHA256 `c8c0d96d…`;
  caché de descargas DAY345: lo baja el defender, que no lo instala),
  libbpf 1.4.6 (commit `fdf402b3…`), cpp-httplib 0.67.0 (commit `7800c3dc…`), etcd-cpp-apiv3 0.15.3 (commit
  `e31ac4d4…`), Kuzu 0.11.3 (SHA256 `e99f9671…`), Temurin `21.0.7.0.0+6-0` (clave `3B04D753…F8F04B`), pyarrow 26.0.1
  (`provisioning/pyarrow/requirements.txt`, wheel cp311 con sha256), el entorno de entrenamiento ML
  (`provisioning/ml-entreno/requirements.txt`, 10 wheels cp311 con sha256) y semgrep 1.189.0
  (`provisioning/semgrep/requirements.txt`, 67 wheels cp311 con sha256; venv `/opt/argus/semgrep`), mkdocs-material
  9.8.2 para la web en GitHub Actions (`provisioning/mkdocs/requirements.txt`, 29 wheels cp312; DAY354) y sus reglas de C
  (`semgrep/semgrep-rules` en el commit de `provisioning/semgrep-reglas/COMMIT`, `a5ad1714`, en
  `/opt/argus/semgrep-reglas`; sin tags: `gf_clonar_commit`). Los de git, con
  `scripts/terceros/lib_git_fijado.sh`; los de apt, con `scripts/vigilancia/lib_apt_oficial.sh` (`repo_oficial`,
  `actualizar_indices`, `instalar_fijado`; usa `curl` para la clave). Esperas de apt en `provisioning/apt-oficial/`.
  Caché por corrida: los .deb, `ao_deb_obtener` (`lib_apt_oficial.sh`); los demás ficheros, `cf_fichero_obtener`
  (`scripts/terceros/lib_cache_fichero.sh`). Contar descargas por red: `d343_contar_descargas.sh LOG` (en
  `archivo/parcheadores-d343`; solo ve `https://`: Zeek va por `http://`).
- Python del defender (Python 3.11.2, `python3-venv` en el `apt-get` de Python del `Vagrantfile`): jinja2,
  cryptography, six, requests 2.28.1 y urllib3 1.26.12 de apt; de pip, en `/usr/local`, solo pyarrow 26.0.1, de la
  provisión con su hash (`pyarrow_instalar.sh`; `parquet-convert` solo comprueba), medido DAY340. protobuf no está en
  apt ni hace falta (nadie importa `network_security_pb2.py`). semgrep, solo en su venv
  `/opt/argus/semgrep` (`make audit-semgrep`, que trae también las reglas); `make audit-taint` copia los ficheros
  trackeados a `/tmp/argus-audit-copia` del defender (sobre `/vagrant`, semgrep no termina) y pasa semgrep
  `--metrics off --error` sobre todo el repo con `argus-taint.yml` y las reglas de C; `make audit-static`, cppcheck
  sobre todo el repo (copia en `/tmp/argus-cppcheck-copia`, `CPPCHECK_FLAGS` de `audit.mk`, `contrib/audit/argus.cfg`).
  Ejecutar sin shell: `common/include/argus/safe_exec.hpp` (fork+execv; nada de `system()`/`popen()`).
  numpy, pandas y scikit-learn, solo en el venv opcional `/opt/argus/ml-entreno` (`make ml-entreno`; pip 23.0.1 de
  Debian; uso: `/opt/argus/ml-entreno/bin/python3 <script>`). La v2 de DDoS se entrenó con sklearn 1.9.0
  (`ddos_v2_fact_rf@day293-f3d6b261`); su consolidado está en `logs/lab/day292/`, fuera del repo (en el Mac).
  `download.falco.org` falla de vez en cuando (503/504).
- **Config de firewall, sniffer, ml-detector y etcd-server** (DAY356-357): la ruta, con `argus/ruta_config.hpp` (defectos
  de sniffer, ml-detector y etcd-server ahí; el del firewall, `kRutaConfigDefecto` en `firewall/config_loader.hpp`), siempre bajo `/etc/ml-defender/`
  (Consejo DAY125). En el `Makefile`: `SNIFFER_CFG`, `SNIFFER_LIBPCAP_CFG`, `ML_DETECTOR_CFG`, `ETCD_SERVER_CFG`. El del firewall lleva
  `irp.isolate_json` en `firewall.json`. Líneas de config: `[CONFIG]`/`[CONFIG-DEFAULT]`/`[CONFIG-OBSOLETO]`/`[CONFIG-ERROR]` con
  `comp= campo= valor= origen=json|defecto|-c [motivo=ausente|tipo|vacio|prefijo|rango|sin_uso] id=CFG_… msg="…"`
  (`common/include/argus/config_log.hpp`; claves en español, decisión de Alonso DAY356).
- **JSON desplegados** (DAY367): el pipeline lee de `/etc/ml-defender/` los JSON de sniffer, ml-detector, firewall e isolate que escribe
  Ansible (rutas en `provisioning/aplicar-config/defender.json`). Cambiar un JSON del repo no hace nada hasta `make
  deploy-configs-pipeline` (lo hace `pipeline-start`), y un pipeline en marcha sigue con el JSON con el que arrancó. Tocarlos a mano
  da un CRITICAL de Falco. Comprobar: `make test-json-desplegados`.
- **Avisos a Discord** (DAY367): `make aviso-webhook` (lo pide sin enseñarlo), `make aviso-prueba`, `make aviso-webhook-quitar`. Registro:
  `journalctl -t argus-aviso` en la VM wazuh. Configuración y textos por regla: `provisioning/vigilancia/aviso.json`.
- IRP (DAY355): `isolate.json` lo leen `argus-network-isolate` y el firewall con `common/include/argus/irp_config.hpp`
  (`cargar` no lanza; `[IRP] [CONFIG]` por campo en el log del firewall, 16 por arranque; `[IRP-AVISO]` si falta algo);
  `campos_con_defecto_propio()`: interfaz, `whitelist_ips`, `whitelist_ports`, `auto_isolate_event_types`.
- Python del Mac: 3.15.2 de Homebrew desde el 4-dic (antes, el 3.9.6 de Apple de la lección de DAY343).
- Direcciones de prueba de los tests con root: TEST-NET-2 (198.51.100.0/24); el antispoof, 198.51.100.20-23 (DAY347).
- Suricata (VM suricata, DAY353): 7.0.10 de `bookworm-backports` (la única de la tabla; entra sin `-t`),
  suricata-update 1.2.7-1+deb12u1 de `bookworm-security`. Reglas: `suricata_reglas_instalar.sh`; registro en
  `/var/log/suricata/argus-reglas.log`. ET Open, solo con `.md5`. 53 680 activas el 11-dic (53 685 firmas internas:
  5 reglas `<>`).
- Binarios visibles desde el Mac: `ml-detector/build-production/ml-detector`, `sniffer/build-production/sniffer`.
- libsodium: bookworm trae la 1.0.18 (`.so.23`); la nuestra, 1.0.19 (`.so.26`) en `/usr/local`, marca
  `/usr/local/lib/argus-libsodium.verificado`. libbpf: bookworm trae la 1.1.2; la nuestra, 1.4.6 en `/usr/lib64`, marca
  `/usr/local/lib/argus-libbpf.commit`.
- **Orden de bytes de las IPs del sniffer** (medido DAY339): el eBPF ensambla `src_ip`/`dst_ip` como número de host
  (`a<<24|b<<16|c<<8|d`, `sniffer.bpf.c:314-315`); a texto, solo con `ip_host_to_buffer` (`sniffer/include/ip_format.hpp`,
  `htonl` + `inet_ntop`). `is_external_ip` no excluye la clase E ni los demás rangos especiales de IANA (solo RFC 1918,
  loopback, link-local, multicast y broadcast limitado).
- **Bronce del lab**: `/vagrant/logs/correlation` (en el Mac, `logs/correlation`; 38 814 ficheros en DAY339), CSV de 19
  columnas: `source_sensor` 2, `flow_start_sec` 6, `src_ip` 8, `dst_ip` 9 (contadas desde 1). Leerlo entero con perl
  tarda unos 2-3 min en el Mac.
- Llamadas del anfitrión a una VM: `perl scripts/emecas/con_limite.pl <s> vagrant ssh <vm> …`, con
  `argus_lab_llamada_vm_limite_s` (60) de `all.yml`.
- Lanzar EMECAS: con el lab encendido, `vagrant destroy -f` y esperar a que la carga a 5 min baje de 6
  (`sysctl -n vm.loadavg`); después `nohup bash scripts/emecas/emecas_run.sh emecas+++ production < /dev/null > /dev/null
  2>&1 &`. Vigilar: `bash scripts/emecas/emecas_watch.sh 60`. Parar: `ps -axo pid,ppid,pgid,command | grep 'make
  emecas'` para el pgid del `make`, y `kill -TERM -<pgid>; sleep 5; kill -KILL -<pgid>`.
- PRs con `gh` (instalado y con sesión; 2.106.0 desde DAY346): `gh pr create --base main --head <rama> --title "<t>" --body-file <f>`
  (rama ya subida), `gh pr view <rama> --json number,baseRefName,state`, `gh pr diff <rama> --name-only`; el merge lo
  hace Alonso en la web, con «Create a merge commit». CodeRabbit comenta en cada PR pero no revisa (menos de 10
  estrellas).
- clang-tidy (DAY350-352): `make audit-clang-tidy-instalar` y después `make audit-clang-tidy` (en `make audit` desde
  #230; necesita `make pipeline-build` antes; 70 diagnósticos, 0 del analyzer; 679-686 s con el pipeline parado,
  1320-1437 s dentro del EMECAS; los dos instaladores, pasos del EMECAS desde #233); versiones en
  `provisioning/clang-tidy/PAQUETES` (`clang-tools-14`/`clang-tidy-14` 1:14.0.6-12, `clang-tidy` 1:14.0-55.7~deb12u1).
  Coste medido con J=6: checks por defecto, 825 s de reloj en los 12 componentes (318 s, el `.pb.cc` de `protobuf/`,
  que queda fuera); `bugprone-*`, 334 s. El defender tiene 6 hilos.
- Duraciones EMECAS+++ (verdes): DAY374 (tres ramas) 5h57m (93 pasos); DAY373 #344+#345+#346 5h44m (91 pasos); DAY372 #336-#342 7h05m (91 pasos; 75 min más en los pasos comunes, sin explicar); DAY371 #332+#333+#334 5h48m (89 pasos); DAY370 #327+#328+#329 5h51m (88 pasos); DAY369 #323+#324+#325 5h46m (87 pasos), #321+#322 5h22m (85 pasos); DAY368 #317+#318+#319 5h26m (85 pasos); DAY367 #312+#313+#314+#315 5h14m (82 pasos); DAY366 #307+#308+#309 5h00m (80 pasos); DAY365 #302+#303+#304 5h29m (77 pasos); DAY364 #300 5h16m (74 pasos); DAY363 #297 5h37m, #298 5h57m (74 pasos); DAY361 #287-#290 6h03m (74 pasos); DAY360 `fix/d360-retirados-1` a `-6` 5h31m (74 pasos); DAY359 #273-#278 5h44m (74 pasos), #270+#271 5h20m (72 pasos); DAY358 #261+#262 5h06m; DAY357 #258+#259 4h57m (66 pasos); DAY356 #255 5h16m (64 pasos), #256 4h55m (65 pasos); DAY355 #251 5h03m; DAY354 #246+#247 4h40m; DAY353 #236 4h49m; DAY352 #232+#233 5h06m (con la auditoría: 27m33s); DAY351 #230 4h26m; DAY350 #227 4h26m, #228 4h30m; DAY349 #225 4h31m; DAY348 #221 4h35m, #222 4h33m, #223 4h32m; DAY346 #219 4h25m; DAY345 #215 4h29m; DAY344 #213 4h17m; DAY343 #211 4h33m; DAY342 #209 4h37m y
  4h39m; DAY341 #207 4h33m;
  DAY340 #205 4h41m; DAY339 #202+#203 4h16m; DAY338 #200 4h09m; DAY337 #196+#198 5h08m (red lenta:
  vagrant-up 44m20s, provision 56m23s); DAY336 A+B′ 4h27m; DAY335 siete lentes 4h30m; DAY334 etcd 4h52m, libbpf 4h33m;
  DAY333 Vault 4h25m, Arrow 4h37m; DAY332 4h29m; DAY331 4h27m. DAY336 por pasos: vagrant-up 27m, reload 6m, provision
  43m, bootstrap 29m, test-all 14m, lab-e2e 1h48m, mitre-check 10m.
- Anfitrión (MacBook Pro, 16 hilos, 32 GB): sin lab carga ~2-3, swap 0; lab sano carga 5-8, swap hasta 7,2 GB;
  `anfitrion-recursos` (perfil emecas): carga 12, swap 4096 MB.

## Forma de trabajar (siguen en vigor)
- Predicción escrita antes de cada medida; si no sale, parar y mirar. Tests que también prueban que fallan cuando
  deben (y que la herramienta no se salte la prueba). Complejidad lineal como mucho. El JSON es la ley; lo importante,
  en un único lugar (JSON, Makefile, protobuf, Ansible, Jinja2, `provisioning/<producto>/`).
- Parcheadores: sha256 de partida, cada ancla las veces exactas, nada escrito si algo falla, sha256 de llegada,
  conservan el modo; se copian a `scripts/etcd_ha/` y se ejecutan desde ahí, con su sha256 (también los de
  documentación). Lo que lleve tabuladores, por parcheador. Claude los prueba antes en su copia del repo. Al acabar, a
  la rama de archivo del día, solo con push.
- Comandos exactos, en orden, diciendo dónde se ejecutan; salida a `/tmp/…` y `; cat`; no encadenar salidas grandes.
  `git grep`, nunca `grep -rn .` en la raíz. Un commit por cambio lógico, con el mensaje propuesto y `git status`
  antes del `git add`, y `git log` después. Nunca reescribir la historia. Software de terceros solo de sus
  mantenedores, con su hash o firma. Sin usos nuevos de curl. Mientras corre un EMECAS no se aplica nada al repo ni se
  toca el lab. Toda llamada a una VM, con límite.
- Claves privadas nunca en el repo ni por /vagrant.
- **Un EMECAS por pila** (decisión de Alonso DAY365, temporal hasta tener el servidor): un tema por PR, ramas apiladas y un solo
  EMECAS+++ sobre la punta. Antes de lanzarlo, `make pipeline-build`, `make test-components` y los tests propios de cada rama.
  Propuesta de Claude: tres o cuatro ramas por pila como mucho, y lo épico, aparte. Durante la corrida, `medir_mac.sh seguir`.
- **PRs cortos** (decisión de Alonso DAY329): una deuda o un tema por PR, cada uno con su EMECAS; los gordos, solo si
  son de tipo épico. Dos PRs pueden compartir EMECAS si van apilados (y se abren uno tras otro, ver lecciones). Los de
  documentación o que no tocan ni el lab ni el pipeline, sin EMECAS. La documentación puede ir en español; el README,
  en inglés.
- **Entorno** (desde DAY329): Alonso trabaja en local con la Terminal de macOS (zsh); Claude, en su cliente de
  escritorio. En zsh, las variables siempre con llaves (`"${C}:refs/…"`), nada que empiece por `=` sin comillas, y lo
  que lleve bucles o aritmética, mejor dentro de `bash -c '…'`.
