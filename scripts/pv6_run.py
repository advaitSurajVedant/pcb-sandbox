"""placement-v6 builder screen (informational): placer + p1 P0 check + KiCad DRC before routing. No routing.
usage: python scripts/pv6_run.py OUTDIR SUITE(v1|v2) SWITCH(0|1) [BOARD ...]   (all boards of the suite when none named)
Pins itself to CPUs 8-15,24-31; 4 boards at a time. One JSON line per board to OUTDIR/rows.jsonl.
Baseline = the stored placement-v4 Referee run of that suite (p0_drc.json, placed.kicad_pcb)."""
import json
import os
import subprocess
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402

BASE = {"v1": R / "runs/eval/placement-v4-place-v1-p1-e7/place-v1",
        "v2": R / "runs/eval/placement-v4-place-v2-e7-r2/place-v2"}
out = Path(sys.argv[1])
suite = sys.argv[2]
sw = sys.argv[3] == "1"
V4 = BASE[suite]
boards = sys.argv[4:] or sorted(p.name for p in V4.iterdir() if (p / "place/input.kicad_pcb").exists())


def drc(path):
    if not path.exists():
        return None
    v = json.loads(path.read_text()).get("violations", [])
    nl = sum(1 for x in v if any("<no net>" in i.get("description", "") for i in x.get("items", [])))
    return {"n": len(v), "types": dict(Counter(x["type"] for x in v)), "netless": nl,
            "shorts": sum(1 for x in v if x["type"] == "shorting_items")}


def one(b):
    d = out / b
    d.mkdir(parents=True, exist_ok=True)
    pl = V4 / b / "place"
    row = {"board": b, "suite": suite, "switch": sw}
    t = time.time()
    cmd = [sys.executable, "-m", "router.place.placer", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "300", "--channel", "1", "--spread", "2"]
    if sw:
        cmd.append("--copper-contact")
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=590)
    row["placer_s"] = round(time.time() - t, 1)
    try:
        row["summary"] = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        row["summary"] = {"error": (p.stdout + p.stderr)[-200:]}
    if p.returncode != 0:
        row["P0_ok"] = False
        return row
    row["same_as_v4"] = (d / "placed.kicad_pcb").read_bytes() == (V4 / b / "placed.kicad_pcb").read_bytes()
    c = placement.check(pl / "input.kicad_pcb", d / "placed.kicad_pcb", pl / "fixed.json",
                        keep_drc_json=d / "p0_drc.json")
    row["P0_ok"], row["reasons"] = c["P0_ok"], c["reasons"][:2]
    row["drc"] = drc(d / "p0_drc.json")
    row["drc_v4"] = drc(V4 / b / "p0_drc.json")
    return row


with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, boards))
with open(out / "rows.jsonl", "a") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
more = [r["board"][:24] for r in rows if r.get("drc") and r.get("drc_v4") and r["drc"]["n"] > r["drc_v4"]["n"]]
print(json.dumps({"n": len(rows), "P0": sum(bool(r.get("P0_ok")) for r in rows),
                  "same_as_v4": sum(bool(r.get("same_as_v4")) for r in rows),
                  "more_drc": more,
                  "slowest": sorted(((r["placer_s"], r["board"][:20]) for r in rows), reverse=True)[:3]}))
