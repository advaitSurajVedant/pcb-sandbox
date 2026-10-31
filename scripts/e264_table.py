import json
from pathlib import Path
R = Path(__file__).resolve().parents[1] / "runs/builder/e264"
for t in ["srambo_1_srambo_1", "kitspace_Control_20Board"]:
    f = R / t / "rows.jsonl"
    if not f.exists():
        continue
    for l in f.read_text().splitlines():
        r = json.loads(l)
        print(t[:6], r["bundle"], r["wires"], r["D"], "rip", r["ripped_nets"], r["result"][:40], r.get("fr"), r.get("ripped_rerouted"), r.get("delta_mm"), r.get("drc"), r.get("opens"))
