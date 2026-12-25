#!/usr/bin/env bash
# d367_falco_evidencia.sh — [AVISO-ADMIN-D367] pruebas de los CRITICAL de Falco del defender (DEBT-FALCO-FIM-COMO-SYSTEMD-001),
# antes de que un EMECAS destruya la VM. EN el defender, como root. Lee eventos.json (y rotados) y los journales de Falco y del
# agente de Wazuh; solo escribe en /vagrant/logs/lab/day367/falco/ (fuera del repo) y enseña una línea por evento.
set -u
LC_ALL=C; export LC_ALL
O=${1:-/vagrant/logs/lab/day367/falco}
D=${2:-/var/log/falco}
mkdir -p "$O" || exit 1
python3 -I - "$D" "$O/criticos.jsonl" <<'PY'
import glob, gzip, json, sys
d, sal = sys.argv[1:3]
ev, malas = [], 0
for r in sorted(glob.glob(d + "/eventos.json*")):
    with (gzip.open if r.endswith(".gz") else open)(r, "rt", encoding="utf-8", errors="replace") as f:
        for l in f:
            try:
                e = json.loads(l)
                if e["priority"] in ("Critical", "Alert", "Emergency"):
                    ev.append((e["time"], l.rstrip("\n"), e))
            except (ValueError, KeyError, TypeError):
                malas += 1
ev.sort(key=lambda x: x[0])
with open(sal, "w", encoding="utf-8") as f:
    f.writelines(l + "\n" for _, l, _ in ev)
print(f"CRITICOS {len(ev)}  lineas_malas {malas}")
for t, _, e in ev:
    print(t, e.get("rule"), "|", e.get("output", "")[:400])
PY
for u in falco-modern-bpf wazuh-agent; do
  journalctl -u "$u" -o short-iso-precise --no-pager > "$O/journal_$u.txt" 2>&1
  echo "journal $u: $(wc -l < "$O/journal_$u.txt") lineas"
done
ls -l "$O"
