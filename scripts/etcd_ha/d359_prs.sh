#!/usr/bin/env bash
# DAY359: abre los 6 PR apilados de la parte d de DEBT-LAB-RUNTIME-STANDARD-001, todos contra main y en orden.
# Mergear en ese orden con «Create a merge commit»: al mergear uno, el siguiente muestra solo lo suyo.
# Uso (Mac, raíz del repo): bash scripts/etcd_ha/d359_prs.sh
set -eu
D=$(mktemp -d)
E='EMECAS+++ **VERDE en 5h44m38s** sobre `bedc7dbbe` (`fix/d359-registro-irp`, la última de la pila, que contiene esta rama): 17-dic, de 15:59:35 a 21:44:13, 74 pasos, `emecas_20261217_155934.log`.'
pr() {  # rama título cuerpo
  printf '%s\n\nParte de DEBT-LAB-RUNTIME-STANDARD-001, parte d (6 PR apilados; mergear en orden).\n\n%s\n' "$3" "$E" > "$D/c.md"
  gh pr create --base main --head "$1" --title "$2" --body-file "$D/c.md"
}
pr fix/d359-registro-ml "feat(config): regla común del JSON (config_registro.hpp) y ml-detector con ella [CONFIG-REGISTRO-D359] (1/6)" \
'`common/include/argus/config_registro.hpp` con sus lectores (`config_nlohmann.hpp`, `config_jsoncpp.hpp`): cada campo se dice una sola vez, con su origen (`[CONFIG]`, `[CONFIG-DEFAULT]`, `[CONFIG-AVISO]`), y mientras quede algo por arreglar, `[CONFIG-RESUMEN]` al arrancar y cada `config_avisos.repetir_segundos` (defecto 3600, en [60, 86400]). ml-detector, el primero en usarla. `make test-config-resumen` y `scripts/testing/config_resumen_vm.sh`.'
pr fix/d359-registro-firewall "feat(firewall, sniffer): la regla común del JSON [CONFIG-REGISTRO-D359] (2/6)" \
'firewall-acl-agent (32 campos) y sniffer (28) con la regla común: clave=valor con su origen y resumen periódico. `espera_senal.hpp` en el sniffer; `ddos_kernel_agg_interval_ms` en [100, 60000]. Tests `test_config_firewall` y `test_config_sniffer`.'
pr fix/d359-defectos-operacion "fix(lab): procesos por su línea completa y guía de los rangos protegidos (3/6)" \
'`status-lab` y compañía no encontraban `firewall-acl-agent` con `pgrep -x` (nombre de más de 15 caracteres) y algunos patrones se encontraban a sí mismos: macro `en_marcha`, `test-nombre-proceso` en el EMECAS. La sección DDOS-PROTEGIDOS de la guía: los rangos salen del manifiesto firmado (ADR-060).'
pr fix/d359-registro-etcd-server "feat(etcd-server): la regla común del JSON [CONFIG-REGISTRO-D359] (4/6)" \
'40 campos en clave=valor con su origen; `hospital_id` con `[CONFIG-AVISO]`; `--check-config` rechaza también los avisos; los campos de despliegue siguen siendo fatales. `test-config-resumen` también lo arranca.'
pr fix/d359-registro-etcd-client "feat(etcd-client): el bloque etcd en el registro de cada componente [CONFIG-REGISTRO-D359] (5/6)" \
'Los 8 campos `etcd.*` en clave=valor y dentro del resumen de quien los lee; sin direcciones o certificados, `[CONFIG-AVISO]` y el componente sigue sin etcd. `clave_bronce.py`, con el mismo formato.'
pr fix/d359-registro-irp "feat(irp): isolate.json en el registro del firewall; test-config-resumen y etcd-client en el EMECAS [CONFIG-REGISTRO-D359] (6/6)" \
'Los 16 campos de `isolate.json` como `isolate.*` en el registro y el resumen del firewall; una lista con elementos que no valen, en una sola línea (`CFG_LISTA_PARCIAL`); `argus-network-isolate`, con el mismo formato. EMECAS: paso nuevo `emecas-config-resumen` (6m48s) y `test-libs` lanza los 5 tests de etcd-client, no solo `test_hmac_client` [ETCD-CLIENTE-GATE-D359].'
rm -rf "$D"
gh pr list --state open --limit 10
