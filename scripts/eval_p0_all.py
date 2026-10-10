"""pcb-g6o step 2a: Referee's P0 (eval.placement) on the placed boards. Writes runs/builder/placement-v1/eval_p0.jsonl.
usage: python3 scripts/eval_p0_all.py [BOARD ...]   (prints counts only)"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
S = R / "data/boards/placement"
O = R / os.environ.get("PLACE_OUT", "runs/builder/placement-v2")
boards = sys.argv[1:] or sorted(json.loads(x)["board"] for x in open(O / "p0.jsonl"))


def one(b):
    p = subprocess.run(["taskset", "-c", "8-15,24-31", "uv", "run", "python", "-m", "eval.placement",
                        str(S / b / "input.kicad_pcb"), str(O / b / "placed.kicad_pcb"), str(S / b / "fixed.json")],
                       capture_output=True, text=True, cwd=R, timeout=600)
    ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
    d = json.loads(ln[-1]) if ln else {"P0_ok": False, "reasons": ["noout: " + p.stderr[-200:]]}
    return {"board": b, "P0_ok": d.get("P0_ok"), "reasons": d.get("reasons"), "free": d.get("free")}


with ThreadPoolExecutor(6) as ex:
    rows = list(ex.map(one, boards))
f = O / "eval_p0.jsonl"
old = {}
if f.exists():
    old = {json.loads(x)["board"]: json.loads(x) for x in open(f)}
for r in rows:
    old[r["board"]] = r
open(f, "w").write("".join(json.dumps(r) + "\n" for r in old.values()))
print(json.dumps({"n": len(old), "ok": sum(bool(r["P0_ok"]) for r in old.values()),
                  "fails": [r["board"] for r in old.values() if not r["P0_ok"]]}))
