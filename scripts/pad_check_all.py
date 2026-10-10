"""Run pad_check on every placed board of a run dir; rows to DIR/pad_check.jsonl; prints counts.
usage: uv run python scripts/pad_check_all.py runs/builder/placement-v1 [BOARD ...]"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "scripts"))
from pad_check import pad_check  # noqa: E402

d = Path(sys.argv[1])
boards = sys.argv[2:] or sorted(p.parent.name for p in d.glob("*/placed.kicad_pcb"))


def one(b):
    pl = R / "runs/builder/pl" / b
    try:
        r = pad_check(d / b / "placed.kicad_pcb", pl / "fixed.json", pl / "input.kicad_pcb")
    except Exception as e:  # noqa: BLE001
        r = {"error": str(e)[:200], "conflicts": -1, "input_errors": -1, "pairs": [], "input_error_pairs": []}
    r["board"] = b
    return r


with ThreadPoolExecutor(6) as ex:
    rows = list(ex.map(one, boards))
with open(d / "pad_check.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(json.dumps({"boards": len(rows), "zero": sum(r["conflicts"] == 0 for r in rows), "errors": sum(r["conflicts"] < 0 for r in rows),
                  "conflicts": sum(max(r["conflicts"], 0) for r in rows), "input_errors": sum(max(r["input_errors"], 0) for r in rows)}))
