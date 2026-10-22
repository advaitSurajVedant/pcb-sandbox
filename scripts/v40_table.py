"""pcb-n5fn: table of the v40 fast-loop rows -> runs/builder/fr-keepout-v40/table.md"""
import json
from pathlib import Path

root = Path("runs/builder/fr-keepout-v40")
lines = ["| run | board | clean | runtime s | tiers | retry/pour log |", "|---|---|---|---|---|---|"]
for p in sorted(root.glob("r*/*/row.json")):
    r = json.loads(p.read_text())
    t = r.get("tiers", {})
    lines.append("| %s | %s | %s | %s | %s | %s |" % (p.parts[-3], r["board"][:28], r["clean"], r["runtime_s"],
                 {k[:2]: v for k, v in t.items() if k[:2] in ("T0", "T1", "T2", "T3")}, " ; ".join(r["log"])[:400]))
(root / "table.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines)[:2500])
