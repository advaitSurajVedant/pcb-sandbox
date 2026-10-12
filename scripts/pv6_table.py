"""placement-v6 screen table (informational): reads runs/builder/placement-v6/{v1,v2}/rows.jsonl, writes table.md.
Prints changed boards and rule readings R1-R4 (one JSON summary)."""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / "runs/builder/placement-v6"
rows = []
for s in ("v2", "v1"):
    for line in (D / s / "rows.jsonl").read_text().splitlines():
        rows.append(json.loads(line))
out = ["| suite | board | P0 | differs | netless entries v4 -> v6 | shorting v4 -> v6 | total DRC v4 -> v6 | types up | fallback | placer s |",
       "|---|---|---|---|---|---|---|---|---|---|"]
changed, up_total, up_type = [], [], []
for r in rows:
    d, d4 = r["drc"], r["drc_v4"]
    up = {t: (d4["types"].get(t, 0), n) for t, n in d["types"].items() if n > d4["types"].get(t, 0)}
    if not r["same_as_v4"]:
        changed.append((r["suite"], r["board"], d4["netless"]))
    if d["n"] > d4["n"]:
        up_total.append(r["board"])
    if up:
        up_type.append((r["board"][:24], up))
    out.append(f"| {r['suite']} | {r['board']} | {'ok' if r['P0_ok'] else 'FAIL'} | {'no' if r['same_as_v4'] else 'yes'} | "
               f"{d4['netless']} -> {d['netless']} | {d4['shorts']} -> {d['shorts']} | {d4['n']} -> {d['n']} | "
               f"{up or ''} | {r['summary'].get('contact_fallback')} | {r['placer_s']} |")
slow = sorted(((r["placer_s"], r["board"][:24]) for r in rows), reverse=True)[:5]
(D / "table.md").write_text("\n".join(out) + "\n")
print(json.dumps({"rows": len(rows), "P0_fail": [r["board"] for r in rows if not r["P0_ok"]],
                  "changed": changed, "R3_total_up": up_total, "R3_type_up": up_type, "slowest": slow,
                  "fallback_total": sum(r["summary"].get("contact_fallback") or 0 for r in rows)}))
