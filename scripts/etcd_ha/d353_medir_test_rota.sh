#!/usr/bin/env bash
# scripts/etcd_ha/d353_medir_test_rota.sh DIR — DAY353, lente E. Medida, no código del lab. Root en la VM suricata,
# sobre el directorio que dejó d353_medir_reglas_offline.sh. Mide si `suricata -T` rechaza un conjunto con una
# regla mal formada (salida distinta de 0) o la descarta y sale con 0; y cuántas firmas carga cada conjunto (-v).
# Al final borra DIR.
set -u
export LC_ALL=C
D=${1:?uso: d353_medir_test_rota.sh DIR}
case "$D" in /tmp/d353-reglas.*) ;; *) echo "FALLA: DIR debe ser /tmp/d353-reglas.*"; exit 1 ;; esac
R="$D/rules/suricata.rules"
[ -s "$R" ] || { echo "FALLA: sin $R"; exit 1; }
mkdir -p "$D/log"

cp "$R" "$D/rota.rules"
echo 'alert tcp any any -> any any (msg:"d353 regla rota a proposito"; palabra_inexistente_d353:1; sid:9353001; rev:1;)' >> "$D/rota.rules"
echo "[D353] buena: $(wc -l < "$R") líneas; rota: $(wc -l < "$D/rota.rules") líneas"

suricata -T -v -c /etc/suricata/suricata.yaml -S "$R" -l "$D/log" > "$D/buena.log" 2>&1
echo "[D353] buena: suricata -T salida $?"
grep -e 'rules successfully loaded' -e 'rules failed' "$D/buena.log" | sed -n '1,3p'

suricata -T -v -c /etc/suricata/suricata.yaml -S "$D/rota.rules" -l "$D/log" > "$D/rota.log" 2>&1
echo "[D353] rota: suricata -T salida $?"
grep -e 'rules successfully loaded' -e 'rules failed' -e 'palabra_inexistente_d353' -e '9353001' "$D/rota.log" | sed -n '1,6p'

rm -rf "$D" && echo "[D353] borrado $D"
