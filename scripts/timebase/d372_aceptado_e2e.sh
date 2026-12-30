#!/usr/bin/env bash
# scripts/timebase/d372_aceptado_e2e.sh — [ACEPTADO-E2E-D372] (Mac, raíz del repo) el administrador acepta un tráfico y aRGus le
# hace caso: ataque de 60 pps; se acepta con argus-ddos y el firewall deja de actuar, aunque el modelo lo siga viendo; se retira y
# vuelve a actuar. Los criterios (A1-A6) están en d372_aceptado_defender.py. A7: el aviso y las dos decisiones llegan al manager
# de Wazuh (reglas 100571 y 100572), de donde salen hacia Discord. Lo aceptado y decidido antes en el lab se guarda y se repone.
# Necesita las VMs defender, client y wazuh. Deja el pipeline parado, como los demás. ~10 min.
# Uso: bash scripts/timebase/d372_aceptado_e2e.sh NOMBRE      rc 0 solo si todo pasa
set -u
LC_ALL=C; export LC_ALL
N=${1:?nombre de la corrida}
DIA=${DIA:-day303}
[[ "$N" =~ ^[A-Za-z0-9_]+$ ]] && [[ "$DIA" =~ ^day[0-9]{3}$ ]] || { echo "nombre o DIA mal formado"; exit 2; }
H=/vagrant/scripts/timebase/lab_corrida_defender.sh
P=/vagrant/scripts/timebase/d372_aceptado_defender.py
HW=/vagrant/scripts/vigilancia/alertas_wazuh.sh
DM=logs/lab/$DIA/$N
LIM=$(ruby scripts/emecas/lab_comun.rb limite ansible/inventory/group_vars/all.yml) || { echo "❌ no leo el límite de llamada a una VM"; exit 1; }
FALLOS=0; TOCADO=0
paso()  { echo; echo "=== [$(date +%T)] $*"; }
falla() { echo; echo "PARADA [$(date +%T)]: $*"; exit 1; }
VL()    { local l=$1 m=$2; shift 2; perl scripts/emecas/con_limite.pl "$l" vagrant ssh "$m" -c "$*" < /dev/null 2>/dev/null | tr -d '\r' | grep -v '^\[argus\]'; return "${PIPESTATUS[0]}"; }
V()     { VL "$LIM" "$@"; }
reponer() {
  [ "$TOCADO" = 1 ] || return 0
  TOCADO=0
  paso "reponer: sin tráfico, pipeline parado y argus-ddos como estaba"
  V client "sudo pkill -f '[d]300_reinicio_client.sh'; sudo pkill -x tcpreplay; true"
  make pipeline-stop > "/tmp/${N}_stop.txt" 2>&1 || { echo "❌ pipeline-stop"; FALLOS=$((FALLOS + 1)); }
  V defender "sudo python3 -I $P restaurar" || FALLOS=$((FALLOS + 1))
}
trap reponer EXIT
trap 'exit 130' INT TERM

paso "0 VMs"
for m in defender client wazuh; do V "$m" "echo vivo" | grep -qx vivo || falla "la VM $m no responde (vagrant up $m)"; done
V client "ip -4 addr show dev eth1 | grep -q 192.168.100.51" || falla "falta 192.168.100.51 en eth1 del client (make lab-e2e-prep)"
mkdir -p "$DM"
paso "1 pipeline parado, logs a cero y argus-ddos como recién instalado"
make lab-clock-step > "/tmp/${N}_clock.txt" 2>&1 || falla "relojes no alineados (/tmp/${N}_clock.txt)"
make pipeline-stop > "/tmp/${N}_stop0.txt" 2>&1 || falla "pipeline-stop (/tmp/${N}_stop0.txt)"
V defender "DIA=$DIA bash $H vivos" || falla "quedan procesos vivos"
V defender "DIA=$DIA bash $H truncar && sudo rm -f /var/lib/argus/sniffer/ddos_victim_estado.csv" || falla "logs a cero"
TOCADO=1
V defender "sudo python3 -I $P preparar" || falla "preparar"
paso "2 pipeline-start PROFILE=production"
make pipeline-start PROFILE=production > "/tmp/${N}_start.txt" 2>&1 || { tail -n 20 "/tmp/${N}_start.txt"; falla "pipeline-start"; }
if grep -E '^[[:space:]]*❌.*STOPPED' "/tmp/${N}_start.txt"; then falla "algún componente STOPPED"; fi
bash scripts/timebase/d303_esperar_estable_lab.sh || falla "esperar_estable"
paso "3 tráfico: base de 510 s y, a los 90 s, ataque de 360 s"
POS=$(V wazuh "bash $HW posicion")
DESDE=$(sed -n 's/^E2E|DESDE|//p' <<< "$POS"); INODO=$(sed -n 's/^E2E|INODO|//p' <<< "$POS")
[[ "$DESDE" =~ ^[0-9]+$ ]] && [[ "$INODO" =~ ^[0-9]+$ ]] || falla "no leo la posición de alerts.json: $POS"
V client "setsid nohup bash /vagrant/scripts/timebase/d300_reinicio_client.sh > /tmp/$N.client.txt 2>&1 < /dev/null & sleep 2; pgrep -f '^(sudo )?tcpreplay' > /dev/null" \
  || falla "el tráfico del client no está en marcha"
paso "4 aceptar, mirar, retirar y volver a mirar (hasta 20 min; lo normal, unos 6)"
perl scripts/emecas/con_limite.pl 1200 vagrant ssh defender -c "sudo python3 -I $P correr" < /dev/null 2>/dev/null | tee "$DM/salida.txt"
[ "${PIPESTATUS[0]}" = 0 ] || FALLOS=$((FALLOS + 1))
paso "5 A7: lo que ha llegado al manager de Wazuh"
for c in "100571 accion=pendiente" "100572 accion=aceptar" "100572 accion=retirar"; do
  read -r regla texto <<< "$c"
  L=$(VL 90 wazuh "bash $HW esperar $DESDE $INODO 30 defender $regla '$texto ip=192.168.100.1 proto=17 '" | grep -E '^E2E\|(OK|FALLA)\|' | tail -n 1)
  if [[ "$L" == "E2E|OK|"* ]]; then echo "[ACEPTADO] PASA  A7 $texto: regla $regla en el manager"
  else echo "[ACEPTADO] FALLA A7 $texto: ${L:-el manager no contesta}"; FALLOS=$((FALLOS + 1)); fi
done | tee -a "$DM/salida.txt"
grep -q 'FALLA A7' "$DM/salida.txt" && FALLOS=$((FALLOS + 1))
reponer
cp logs/lab/{sniffer,ml-detector,firewall-agent}.log "$DM/" || FALLOS=$((FALLOS + 1))
echo
if [ "$FALLOS" = 0 ]; then echo "[ACEPTADO] E2E PASA ($DM)"; exit 0; fi
echo "[ACEPTADO] E2E FALLA: $FALLOS paso(s) con fallos ($DM)"
exit 1
