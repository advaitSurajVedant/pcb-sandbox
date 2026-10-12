"""pcb-uzgx item 0b: name the S and I placed boards of the 7 BETTER CORE boards and their sha256."""
import json
import hashlib
from pathlib import Path

R = Path("runs/builder")
T = [l.split("\t") for l in open(R / "pool-search/table.tsv").read().splitlines()]
h = T[0]
rows = [dict(zip(h, r)) for r in T[1:]]
sel = [r for r in rows if r["set"] == "CORE" and r["class"] == "BETTER"]
out = {"n": len(sel), "boards": {}}


def sha(p):
    p = Path(p)
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


for r in sel:
    b = r["board"]
    d = R / "pool-search" / b
    rec = json.load(open(d / "record.json"))
    e = {"S": str(d / "placed.ps-work/s0/placed.kicad_pcb"), "I": str(d / "placed.ps-work/icm4/placed.kicad_pcb")}
    e["S_sha"] = sha(e["S"])
    e["I_sha"] = sha(e["I"])
    e["ret_sha"] = sha(d / "placed.kicad_pcb")
    e["out_sha"] = rec["out_sha"]
    e["I_ok"] = e["I_sha"] == rec["out_sha"]
    e["open_a"], e["open_b"] = r["open_a"], r["open_b"]
    e["s0"], e["best"] = r["s0_unconnected"], r["best_unconnected"]
    out["boards"][b] = e
Path(R / "pool-confirm2").mkdir(exist_ok=True)
json.dump(out, open(R / "pool-confirm2/item0.json", "w"), indent=1)
print(len(sel), [(b[:12], v["S_sha"] is not None, v["I_ok"]) for b, v in out["boards"].items()])
