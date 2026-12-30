# Guía de operaciones de aRGus NDR

Para el administrador de una instalación. Cada aviso que aRGus escribe en sus logs para el
administrador tiene aquí una sección con el mismo nombre: qué significa, qué impacto tiene,
cómo se diagnostica y qué hacer. Si un aviso de los logs no está en esta guía, es un fallo de la
guía: abrir una incidencia.

Convenciones:
- `[ETIQUETA]` al principio de la línea del log es el nombre de la sección.
- Las rutas de ejemplo son las del laboratorio (`/vagrant/...`). En una instalación real, las del
  despliegue.
- Ningún aviso de esta guía detiene el pipeline: aRGus sigue protegiendo con lo que funciona
  mientras el administrador actúa.

---

## DDOS-V2-ANOMALIA

### El mensaje

En `ml-detector.log`, cada 10 s mientras dure:

    [DDOS-V2-ANOMALIA] estado_victima_ausente=N en los últimos 10 s: eventos sin victim_state ...

### Qué significa

La cabeza DDoS recibe del sniffer, en cada evento, el estado de la víctima (frío, normal, bajo
presión). Ese estado lo calcula el agregador por víctima del kernel. N eventos llegaron **sin**
ese estado.

### Impacto

**La cabeza DDoS no puede marcar ataques en esos eventos.** Si el aviso es continuo, la
instalación está sin detección DDoS. El resto del pipeline sigue funcionando.

No es normal en ningún arranque. Durante los primeros segundos (el plazo de arranque,
`ddos_victim_arranque_ventanas`) el sniffer marca las víctimas como frías y este aviso no salta.

### Diagnóstico y acción, en orden

Primero, buscar en `sniffer.log` las líneas `[DDOS-ARRANQUE]`, `[DDOS-HYST]` y `[WARNING]` del
último arranque.

1. **Agregador apagado en la configuración.**
   - Síntoma: `sniffer.log` dice `[DDOS-ARRANQUE] AVISO agregador del kernel desactivado`.
   - Comprobar: `kernel_space.ddos_kernel_agg_enabled` en `sniffer.json`.
   - Acción: ponerlo a `true` y reiniciar el sniffer.
2. **Objeto eBPF sin el mapa del agregador.**
   - Síntoma: `sniffer.log` dice que el mapa no está disponible ("objeto eBPF anterior al
     parche; lector DDoS desactivado").
   - Acción: el binario y el objeto eBPF no son de la misma versión. Reinstalar la versión
     completa del pipeline (en el laboratorio, `make pipeline-build PROFILE=production`) y
     reiniciar.
3. **El lector del agregador no arrancó.**
   - Síntoma: `[WARNING] no se pudo arrancar el lector DDoS; sigo sin el`.
   - Causa habitual: no se puede abrir el fichero `ddos_kernel_agg_csv_path` (permisos, disco
     lleno, directorio inexistente).
   - Acción: corregirlo, o dejar la ruta vacía si no se necesita el CSV, y reiniciar el sniffer.
4. **El lector arrancó pero no entregó ninguna foto en el plazo.**
   - Síntoma: `[DDOS-ARRANQUE] ERROR sin foto del agregador tras el plazo de arranque`.
   - Si la máquina va muy cargada al arrancar, el plazo puede quedarse corto. Comparar con la
     línea `[DDOS-ARRANQUE] primera foto ... a X ms` de arranques anteriores. Si X se acerca al
     plazo, subir `ddos_victim_arranque_ventanas` en `sniffer.json` (rango 2-60).
   - Si no hay foto nunca: el lector está bloqueado. Reiniciar el sniffer y, si se repite, abrir
     incidencia con el `sniffer.log` completo.
5. **Sniffer de versión anterior al ml-detector.**
   - Síntoma: no hay ningún problema en `sniffer.log`, pero el aviso sigue.
   - Causa: el sniffer no envía el campo `victim_state` (versión anterior a DAY298).
   - Acción: desplegar sniffer y ml-detector de la misma versión.

### Cuándo deja de ser urgente

Si aparece una sola vez justo después de un arranque, con N pequeño, y no se repite, el plazo
de arranque es algo corto para esa máquina. No hay pérdida sostenida de detección. Aplicar el
punto 4 con calma.

### Referencias

DEBT-DDOS-ESTADO-ARRANQUE-001 (docs/BACKLOG.md); docs/ml-heads/day298_etapa1_resultados.md.

---

## DDOS-ARRANQUE

Líneas de `sniffer.log` sobre el arranque de la cabeza DDoS.

- `[DDOS-ARRANQUE] primera foto del agregador a X ms del arranque (Y ventanas ...); eventos sellados FRIO sin foto: N`.
  Informativa, una por arranque. X es lo que tarda el agregador del kernel en dar su primera tasa (en el
  laboratorio, ~1,0 s). Durante ese tiempo la cabeza DDoS no puede ver un ataque: es la ceguera física de
  arranque, que ninguna configuración elimina. N cuenta los eventos del sniffer de ese intervalo, fast alerts
  incluidas (a 300 pps, unos 2 por paquete). Si X se acerca a `ddos_victim_arranque_ventanas` ×
  `ddos_kernel_agg_interval_ms`, subir `ddos_victim_arranque_ventanas`.
- `[DDOS-ARRANQUE] AVISO agregador del kernel desactivado ...`. La configuración apaga el agregador: ver
  DDOS-V2-ANOMALIA, punto 1.
- `[DDOS-ARRANQUE] ERROR sin foto del agregador tras el plazo de arranque ...`. Ver DDOS-V2-ANOMALIA, punto 4.

---

## DDOS-NIVELES

Cuando el tráfico de una víctima crece mucho y se queda ahí (una copia de seguridad, un servicio nuevo), sigue bajo
presión hasta que alguien decide. El sniffer lo apunta por hora local en `ddos_victim_presion_ruta`. Lo que el
administrador acepta está en `ddos_victim_niveles_ruta`: a esa hora (y en la de antes y la de después), y mientras no pase
de `ddos_victim_niveles_margen` veces lo aceptado, la víctima se sigue mirando pero no se actúa. Nada se acepta solo, y
lo aceptado caduca tras `ddos_victim_niveles_caducidad_dias` días sin usarse.

### Qué hacer

En la máquina del sniffer:

1. `sudo argus-ddos estado`: qué máquinas esperan una decisión, con la orden exacta para cada una, y qué está aceptado.
2. `sudo argus-ddos mirar IP`: a qué horas pasa, cuánto tráfico recibe, quién se lo envía y con qué servicio, qué parte da
   aRGus por ataque, un consejo y lo que hay que comprobar. No cambia nada. El consejo nunca es aceptar: aRGus puede ver que
   algo parece un ataque, no que sea legítimo. Las horas son las de esa máquina; la pantalla dice cuál es su zona horaria.
3. `sudo argus-ddos revisar IP`: enseña lo mismo, pregunta ACEPTAR o RECHAZAR y pide teclear otra vez la IP. Hasta entonces
   no cambia nada; con Intro se deja para más tarde.
   - **ACEPTAR**, solo si se reconoce a quien lo envía y tiene sentido (una copia de seguridad, un servicio nuevo).
   - **RECHAZAR**, si no se reconoce o hay dudas: todo sigue vigilado como hasta ahora y vuelve a salir al día siguiente.
4. `sudo argus-ddos retirar IP`: deshace lo aceptado.

No hace falta mirarlo cada día: `argus-ddos-avisar.timer` lo comprueba cada 5 minutos y, si algo espera, llega un aviso por
Discord con la IP y la orden exacta. Se repite cada `avisar_cada_h` horas (24) hasta que alguien decida, con un máximo de
`max_avisos_hora` avisos por hora (10): el resto está en `argus-ddos estado`. Cada decisión también llega por Discord, con quién
la ha tomado: **si no has sido tú, averigua quién ha entrado en esa máquina** y, si se ha aceptado algo, retíralo.

Los picos sueltos no aparecen: hacen falta `min_ventanas_dia` ventanas al día en una misma hora
(`/etc/argus-ddos/config.json`). Cada decisión queda en `/var/lib/argus/ddos/decisiones.jsonl`: qué, cuándo y quién.
`estado` y `mirar` admiten `--json`, para un programa; decidir, solo una persona en un terminal.

Líneas de `sniffer.log`:

- `[DDOS-NIVELES] niveles aceptados de N victimas ...`: normal, al arrancar y cada vez que cambia el fichero.
- `[DDOS-NIVELES] AVISO fichero de niveles rechazado (motivo)`: no se acepta ninguno y todo sigue vigilado. Si nadie lo ha
  tocado, **guardar una copia para investigarlo**.
- `[DDOS-NIVELES] AVISO lo apuntado para el administrador se descarta`: el fichero está dañado; se empieza de cero.
- `[DDOS-NIVELES] AVISO N niveles aceptados han caducado`: ese tráfico no se veía desde hacía tiempo y ha vuelto. Cuenta
  otra vez como presión: revisar quién lo envía antes de volver a aceptarlo.
- `[DDOS-NIVELES] AVISO no se puede guardar ...`: permisos o disco lleno.
- `[DDOS-NIVELES] AVISO mas victimas bajo presion de las que se pueden apuntar`: muchas a la vez. Mirar primero si es un
  ataque; si es una red grande, subir `ddos_victim_niveles_max`.

En el log del ml-detector:

- `[DDOS-V2-ACEPTADA] eventos=N el_modelo_ve_ataque=M ...`: tráfico aceptado a esta hora. No se actúa. Con M mayor que 0, el
  modelo cree que es un ataque: revisar los orígenes y, si no se reconocen, retirar lo aceptado.

## DDOS-ESTADO

El sniffer guarda el estado de cada víctima de la cabeza DDoS (su tráfico de base, cuántas ventanas lleva
vista y si está bajo presión) en `ddos_victim_estado_ruta` (por defecto
`/var/lib/argus/sniffer/ddos_victim_estado.csv`): cada `ddos_victim_estado_volcado_ventanas` ventanas y
al parar. Al arrancar lo restaura, para que un reinicio en mitad de un ataque no lo olvide. Sin ese
estado, todas las víctimas arrancan en frío y un ataque por debajo de `ddos_victim_ewma_abs_pps` se
aprendería como tráfico normal.

Una víctima ya conocida se recuerda aunque esté apagada (`ddos_victim_memoria_ventanas`, 35 días por defecto); una que
apenas se ha visto, una hora. El tiempo con el sniffer parado también cuenta.

Líneas de `sniffer.log`:

- `[DDOS-ESTADO] restauradas N víctimas (M bajo presión) ..., volcado de hace X s`: normal.
- `[DDOS-ESTADO] sin estado previo ...`: normal en la primera ejecución. Si aparece en un reinicio
  normal, el volcado no está funcionando: buscar el AVISO de volcado.
- `[DDOS-ESTADO] primer volcado: ...` y `volcado de parada: ...`: normales.
- `[DDOS-ESTADO] AVISO no se pudo volcar ...`: se repite en cada intento fallido. Causas: permisos o disco
  lleno en el directorio de `ddos_victim_estado_ruta`. Corregirlo; el sniffer sigue protegiendo, pero un
  reinicio dejaría las víctimas en frío.
- `[DDOS-ESTADO] AVISO tabla de victimas llena: olvidadas N ...`: hay más víctimas que `ddos_victim_memoria_max`. Se
  olvidan primero las que apenas se han visto y después las que más tiempo llevan sin tráfico. Si la red es
  grande, subir el tope. Si no lo es, alguien está enviando tráfico a muchas direcciones distintas: investigarlo.
- `[DDOS-ESTADO] AVISO estado previo descartado (motivo)`: el sniffer arranca en frío. Según el motivo:
  - `caducado`: el sniffer estuvo parado más de `ddos_victim_estado_max_edad_ventanas`. Normal tras una
    parada larga.
  - `fecha del volcado en el futuro`: el reloj de la máquina va atrasado. Revisar la sincronización
    horaria (chrony; en el laboratorio, `make lab-clock-step`).
  - `interval_ms del volcado distinto del actual`: se cambió `ddos_kernel_agg_interval_ms`. Esperado una
    vez tras el cambio.
  - `cabecera desconocida`: normal una sola vez, al actualizar desde una versión anterior a DAY371. Si no es
    ese caso, como el siguiente.
  - `columnas desconocidas`, `fila N mal formada`, `filas leídas distintas`: el
    fichero está dañado o lo ha modificado alguien. **Guardar una copia para investigarlo** y abrir
    incidencia: un fichero manipulado podría intentar cegar la detección (la firma del fichero está
    pendiente, DEBT-DDOS-STATE-HMAC-001). El sniffer ya lo ha descartado y sigue en frío.

El fichero queda con permisos 600 (solo su dueño lo lee y escribe).


## DDOS-PROTEGIDOS [PROTEGIDOS-MANIFIESTO-D318]

Los rangos que aRGus no bloquea nunca (el plano de control, la intranet, la DMZ y los externos críticos) salen **solo del
manifiesto firmado del hospital** (ADR-060). En `firewall.json` no hay rangos: solo qué hospital y qué planta es este firewall
(`protegidos.hospital_id` y `protegidos.despliegue_id`).

> **El bloque `ddos_protegidos` de `firewall.json` ya no se lee.** Los rangos escritos ahí **no protegen nada**, y tampoco hay
> ya unos rangos privados protegidos por defecto: sin manifiesto verificado no hay ninguno. Si el bloque sigue en el JSON, el
> firewall lo dice al arrancar con `[CONFIG-OBSOLETO] ... campo=ddos_protegidos`. Pasar esos rangos al manifiesto y quitarlo.

**Ver y cambiar los rangos.** Con `argus-infra`, en un nodo de control (en el laboratorio, `vagrant ssh control-1`). Cada cambio
es una versión nueva firmada en Vault; los firewalls la recogen solos en `protegidos.consulta_sec` segundos (defecto 30), sin
reiniciar.

```
sudo argus-infra list
sudo argus-infra add --planta <despliegue_id> --categoria intranet --cidr 10.20.30.0/24 --interfaz <interfaz> \
     --motivo-entrada "<qué es>" --motivo "<por qué se cambia>"
sudo argus-infra del --planta <despliegue_id> --cidr 10.20.30.0/24 --interfaz <interfaz> --motivo "<por qué>"
sudo argus-infra diff
sudo argus-infra deshacer <versión> --motivo "<por qué>"
```

`--comun` en lugar de `--planta` pone la entrada en todas las plantas. `--interfaz` es aquella del firewall por la que entra ese
origen. Categorías: `infraestructura` (solo hosts), `intranet`, `dmz` y `externos_criticos`. El rango más amplio que se puede firmar
en cada una lo fija `limites` en `/etc/argus-infra/argus-infra.json`; en IPv6, solo /128.

**Comprobar que protege:** `[SOMBRA-DDOS] protegidos: ... manifiesto=version N` en el log del firewall, con la N de
`argus-infra list`.

| Línea en el log del firewall | Qué significa | Qué hacer |
|---|---|---|
| `[PROTEGIDOS-MANIFIESTO] verificado version=N ... entradas=...` | Manifiesto verificado y aplicado, con sus entradas por categoría | Comprobar que son las de esta instalación |
| `[SOMBRA-DDOS] rangos protegidos (manifiesto version N): ...` | Rangos activos al arrancar | Lo mismo |
| `[INFRA-CAMBIO] version A -> B firmante=... motivo=...` | Alguien ha cambiado los rangos | Confirmar que el cambio es legítimo. Si no lo es, `argus-infra deshacer A` e investigar el firmante |
| `[PROTEGIDOS-SIN-MANIFIESTO] ...` al arrancar y cada `protegidos.aviso_sec` | **Ningún rango protegido.** La mitigación real de la cabeza DDoS queda bloqueada (candado) | Urgente. Si faltan `hospital_id` o `despliegue_id` (`[CONFIG-AVISO]`), ponerlos. Si no hay manifiesto publicado, firmar el primero con `argus-infra init` |
| `[PROTEGIDOS-MANIFIESTO-RECHAZADO] motivo=...` | Ha llegado un manifiesto que no vale: `formato`, `firma`, `version` (más antiguo que el aplicado), `hospital`, `planta` o `limite`. Se conserva lo que había | `firma` o `version` pueden ser un ataque: investigar quién lo ha publicado. En los demás, `argus-infra verificar` y firmar una versión correcta |
| `[PROTEGIDOS-CONSULTA] ... (fallidas=N; se conserva lo vigente)` | El etcd-server no responde o no tiene manifiesto. Los rangos vigentes siguen protegiendo | Mirar el etcd-server: `make pipeline-status` |
| `[PROTEGIDOS-CACHE] la caché ya no verifica ...` | La copia en disco del manifiesto está dañada o la han tocado. En memoria sigue la buena | Investigar quién ha escrito en el fichero antes de reiniciar el firewall |
| `[PROTEGIDOS-INFRA-INCOMPLETA] ...` | El manifiesto no cubre los nodos de control de `etcd.endpoints`: un DDoS podría acabar bloqueándolos | Añadirlos con `--categoria infraestructura` |
| `[PROTEGIDOS-RUTA] <red>: ...` | La interfaz de esa entrada no es por la que llega esa red | Corregir la interfaz en el manifiesto |
| `[PROTEGIDOS-SPOOFING] origen protegido falsificado: ...` | Llegan paquetes que se hacen pasar por un host protegido | Ataque o red mal configurada. Evidencia: `journalctl -k \| grep ARGUS-SPOOF` |
| `[SOMBRA-DDOS] ALERTA_PROTEGIDO origen=... categoria=...` | Un host protegido se comporta como origen de un ataque, según la cabeza DDoS. No se bloquea | Investigar ese host con el evento y la víctima: comprometido (bot interno, posible movimiento lateral), reflector legítimo mal configurado (DNS/NTP propio o de un proveedor crítico) o error del modelo. Si es un externo crítico, avisar al proveedor |
| `[SOMBRA-DDOS] protegidos: alertas=N dmz=.. intranet=.. externos_criticos=.. infraestructura=.. manifiesto=...` | Contadores acumulados y versión vigente, en cada resumen | `manifiesto=ninguno`: como `[PROTEGIDOS-SIN-MANIFIESTO]`. Una cifra que crece de forma sostenida merece investigación aunque no haya bloqueo |

El detalle `ALERTA_PROTEGIDO` se limita a `ddos_shadow.anomalias_detalle_max` líneas por periodo de resumen; el resto se cuenta
en la línea `protegidos:`.

## CONFIG-RESUMEN [CONFIG-REGISTRO-D359]

Cada componente aplica los valores de su JSON. Si un campo falta, es de otro tipo o está fuera de rango, aplica un valor por
defecto y **arranca igual**: la instalación sigue protegida, pero con un valor que nadie ha elegido para ella. Lo cumplen el
ml-detector, el sniffer, el firewall, el etcd-server y argus-network-isolate (este lo dice en su propio log cada vez que se
ejecuta; no repite nada). Se comprueba con `make test-config-resumen`, con el pipeline parado.
Los campos `etcd.*` de cada componente entran en su resumen; si falta uno sin defecto (direcciones o certificados), el
componente sigue, sin etcd, y lo dice con `[CONFIG-AVISO]`. Los de `isolate.json` salen en el log del firewall como
`isolate.*`; si el fichero no se puede leer, `campo=isolate.fichero`, y no hay aislamiento automático. El etcd-server tiene
además campos que fija cada despliegue (direcciones, certificados y prefijo): sin ellos **no arranca** y lo dice con
`[ETCD-ALMACEN-FATAL]` o `[ETCD-VAULT-FATAL]`.

| Línea en el log | Qué significa | Qué hacer |
|---|---|---|
| `[CONFIG] comp=... campo=... valor=... origen=json` | Valor aplicado, del JSON | Nada |
| `[CONFIG-DEFAULT] ... origen=defecto motivo=ausente\|tipo\|rango\|formato\|regla\|vacio\|prefijo` | Al arrancar: se aplica el valor por defecto. `msg` dice qué había, el formato y los límites. `regla`: el valor vale por sí solo, pero no con otro campo, y van al defecto los dos | Corregir ese campo en el JSON de la instalación y reiniciar el componente |
| `[CONFIG-DEFAULT] ... origen=json motivo=formato id=CFG_LISTA_PARCIAL` | Una lista del JSON trae elementos que no valen: `valor` son los que se aplican; `msg` dice los descartados | Corregir esos elementos y reiniciar |
| `[CONFIG-AVISO] ... origen=ninguno` | Falta algo que no tiene valor por defecto posible: el componente sigue sin ello | Corregirlo cuanto antes: hay algo que no está funcionando |
| `[CONFIG-AVISO] ... origen=json` | El valor es del JSON, pero conviene revisarlo: un castigo de pruebas (`CFG_AVISO_CASTIGO_CORTO`) o algo que se pide y no se hace (`CFG_AVISO_RATE_LIMITING`). No entra en el resumen | Confirmar que es lo que se quiere |
| `[CONFIG-RESUMEN] comp=... defectos=N avisos=M campos=...` | Al arrancar y cada `config_avisos.repetir_segundos` (defecto 3600), mientras quede algo de lo anterior | Buscar en el log, desde el último arranque, la línea de cada campo de la lista y corregirlo. Con todo bien, esta línea no sale |
| `[CONFIG-OBSOLETO] ... motivo=sin_uso` | El JSON trae un campo que ningún código usa; el proceso arranca igual | Quitarlo del JSON y abrir una PR para que desaparezca también de la plantilla de la que sale |
