"""E344: baseline shares from rows.jsonl, optionally per split (train/val by splits.json). Prints one JSON line per group."""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
rows = [json.loads(l) for l in open(R / "runs/builder/e344/rows.jsonl")]
sp = json.load(open(R / "runs/builder/e076/splits.json"))
KEYS = ("D_pass", "R_pass", "R_close", "S_found", "S_pass", "S_close")
for name, sel in (("all", None), ("train", set(sp["train"])), ("val", set(sp["val"]))):
    rs = [r for r in rows if sel is None or r["board"] in sel]
    n = len(rs)
    if n:
        print(json.dumps({"group": name, "windows": n, "boards": len({r["board"] for r in rs}),
                          **{k: round(sum(1 for r in rs if r[k]) / n, 3) for k in KEYS}}))
