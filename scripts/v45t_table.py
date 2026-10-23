import json
from pathlib import Path

R = Path("runs/builder/fr-keepout-v45-trim")
out = ["| arm | run | clean | T1-T3 | runtime_s | dangling/fallback log |", "|---|---|---|---|---|---|"]
for t in ("ON",):
    for r in ("h1", "h2", "w1", "s1"):
        p = next((R / t / r).glob("*/row.json"), None)
        if not p:
            out.append(f"| {t} | {r} | NO ROW | | | |")
            continue
        j = json.loads(p.read_text())
        tt = {k: v for k, v in j.get("tiers", {}).items() if k[:2] in ("T1", "T2", "T3")}
        lg = " ; ".join(x[:110] for x in j.get("log", [])[-4:])
        out.append(f"| {t} | {r} | {j['clean']} | {tt} | {j['runtime_s']} | {lg} |")
(R / "table.md").write_text("\n".join(out) + "\n")
print("\n".join(o[:400] for o in out))
