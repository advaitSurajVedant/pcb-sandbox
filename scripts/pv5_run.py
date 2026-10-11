"""placement-v5 builder check (informational): placer + p1 P0 check + KiCad DRC edge items. Placer and DRC only.
usage: python scripts/pv5_run.py OUTDIR SWITCH(0|1) [BOARD ...]   (all 34 place-v1 boards when none named)
Pins itself to CPUs 8-15,24-31; 4 boards at a time. One JSON line per board to OUTDIR/rows.jsonl."""
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402

V4 = R / "runs/eval/placement-v4-place-v1-p1/place-v1"
out = Path(sys.argv[1])
sw = sys.argv[2] == "1"
boards = sys.argv[3:] or sorted(p.name for p in V4.iterdir() if (p / "place/input.kicad_pcb").exists())
EDGE = re.compile(r'"type": ?"copper_edge_clearance"')


def one(b):
    d = out / b
    d.mkdir(parents=True, exist_ok=True)
    pl = V4 / b / "place"
    row = {"board": b, "switch": sw}
    t = time.time()
    cmd = [sys.executable, "-m", "router.place.placer", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "300", "--channel", "1", "--spread", "2"]
    if sw:
        cmd.append("--copper-edge")
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=590)
    row["placer_s"] = round(time.time() - t, 1)
    try:
        row["summary"] = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        row["summary"] = {"error": (p.stdout + p.stderr)[-200:]}
    if p.returncode != 0:
        row["P0_ok"] = False
        return row
    c = placement.check(pl / "input.kicad_pcb", d / "placed.kicad_pcb", pl / "fixed.json",
                        keep_drc_json=d / "p0_drc.json")
    row["P0_ok"], row["reasons"] = c["P0_ok"], c["reasons"][:2]
    f = d / "p0_drc.json"
    row["edge_items"] = len(EDGE.findall(f.read_text())) if f.exists() else None
    v4d = V4 / b / "p0_drc.json"
    row["edge_items_v4"] = len(EDGE.findall(v4d.read_text())) if v4d.exists() else None
    return row


with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, boards))
with open(out / "rows.jsonl", "a") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(json.dumps({"n": len(rows), "P0": sum(bool(r.get("P0_ok")) for r in rows),
                  "edge": {r["board"][:20]: [r.get("edge_items_v4"), r.get("edge_items")]
                           for r in rows if r.get("edge_items") or r.get("edge_items_v4")}}))
