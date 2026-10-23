import json
from pathlib import Path

R = Path("runs/builder/fr-keepout-v46")
out = ["| run | clean | opens | counted | runtime_s | log (retry/guard/trim) |", "|---|---|---|---|---|---|"]
for r in ("h1", "h2", "h3", "w1", "s1"):
    p = next((R / "ON" / r).glob("*/row.json"), None) or (R / "ON" / r / "row.json")
    if not p.exists():
        out.append(f"| {r} | NO ROW | | | | |")
        continue
    j = json.loads(p.read_text())
    lg = " ; ".join(x[:120] for x in j.get("log", [])[-8:])
    out.append(f"| {r} | {j['clean']} | {j.get('opens')} | {j.get('counted')} | {j['runtime_s']} | {lg} |")
(R / "table.md").write_text("\n".join(out) + "\n")
print("\n".join(o[:300] for o in out))
