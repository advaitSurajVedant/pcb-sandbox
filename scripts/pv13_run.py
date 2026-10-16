"""placement-v13 step 1 (informational, no routing): placer with/without --group-lineup + P0 check.
usage: python scripts/pv13_run.py OUTDIR SWITCH(0|1) [BOARD ...]   (all 35 place-v2 boards when none named)
Pins itself to CPUs 0-7,16-23; 4 boards at a time. One JSON line per board to OUTDIR/rows.jsonl.
Baseline = the stored placement-v4 Referee run (e9 r1): placed.kicad_pcb byte for byte."""
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from eval import placement  # noqa: E402

V4 = R / "runs/eval/placement-v4-place-v2-rs-e9-r1/place-v2-rs"
out = Path(sys.argv[1])
sw = sys.argv[2] == "1"
boards = sys.argv[3:] or sorted(p.name for p in V4.iterdir() if (p / "place/input.kicad_pcb").exists())


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()[:16]


def one(b):
    d = out / b
    d.mkdir(parents=True, exist_ok=True)
    pl = V4 / b / "place"
    row = {"board": b, "switch": sw}
    t = time.time()
    cmd = [sys.executable, "-m", "router.place.placer", str(pl / "input.kicad_pcb"), str(pl / "fixed.json"),
           str(d / "placed.kicad_pcb"), "--budget-s", "300", "--channel", "1", "--spread", "2"]
    if sw:
        cmd += ["--group-lineup", "--required", str(pl / "input.required.json")]
    row["argv"] = cmd[2:]
    p = subprocess.run(cmd, cwd=R, capture_output=True, text=True, timeout=590)
    row["placer_s"] = round(time.time() - t, 1)
    try:
        row["summary"] = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        row["summary"] = {"error": (p.stdout + p.stderr)[-300:]}
    if p.returncode != 0:
        row["P0_ok"] = False
        return row
    row["sha"] = sha(d / "placed.kicad_pcb")
    row["sha_v4"] = sha(V4 / b / "place/placed.kicad_pcb")
    row["same_as_v4"] = row["sha"] == row["sha_v4"]
    import shutil
    shutil.copyfile(pl / "input.kicad_dru", d / "placed.kicad_dru")
    c = placement.check(pl / "input.kicad_pcb", d / "placed.kicad_pcb", pl / "fixed.json")
    row["P0_ok"], row["reasons"] = c["P0_ok"], c["reasons"][:2]
    return row


with ThreadPoolExecutor(4) as ex:
    rows = list(ex.map(one, boards))
with open(out / "rows.jsonl", "a") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(json.dumps({"n": len(rows), "P0": sum(bool(r.get("P0_ok")) for r in rows),
                  "same_as_v4": sum(bool(r.get("same_as_v4")) for r in rows),
                  "moved": sum(bool((r.get("summary") or {}).get("lineup", {}).get("moves")) for r in rows),
                  "errors": [r["board"][:20] for r in rows if "error" in r.get("summary", {})][:5]}))
