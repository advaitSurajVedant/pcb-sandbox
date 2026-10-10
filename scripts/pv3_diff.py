"""Count placed boards of runs/builder/placement-v3 that differ from placement-v2 (byte compare), list channel used."""
import filecmp
import json
from pathlib import Path

a, b = Path("runs/builder/placement-v2"), Path("runs/builder/placement-v3")
names = sorted(p.parent.name for p in b.glob("*/placed.kicad_pcb"))
diff = [n for n in names if not filecmp.cmp(a / n / "placed.kicad_pcb", b / n / "placed.kicad_pcb", shallow=False)]
print("boards", len(names), "differ", len(diff))
rows = [json.loads(ln) for ln in open(b / "p0.jsonl")]
print(sorted(rows[0]))
print("seconds max", max(r.get("seconds") or 0 for r in rows), "hpwl v3/v2 median:")
h2 = {json.loads(ln)["board"]: json.loads(ln).get("hpwl") for ln in open(a / "p0.jsonl")}
rat = sorted(round(r["hpwl"] / h2[r["board"]], 2) for r in rows if h2.get(r["board"]))
print(rat)
