import json
from pathlib import Path
des, our = {}, {}
for ln in Path("runs/builder/pcb-7rus/metrics.jsonl").read_text().splitlines():
    r = json.loads(ln)
    (des if r["side"] == "designer" else our)[r["board"]] = r["m3_bends_per_10mm"]
cl = {}
for i in (1, 2, 3):
    for ln in Path(f"runs/eval/fr-keepout@v37-e10-r{i}/dev-v2-rs2/results.jsonl").read_text().splitlines():
        r = json.loads(ln)
        cl[r["board"]] = cl.get(r["board"], 0) + bool(r["tiers"].get("clean_pass"))
rows = sorted(((our[b] / max(des[b], .01), b) for b in our if cl.get(b) == 3), reverse=True)[:5]
print(rows)
