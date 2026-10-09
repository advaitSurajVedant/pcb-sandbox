"""pcb-512 step 2: route the P0-passing human references with fr-keepout (informational T2 screen).

usage: tools/gpu-run place512 uv run python router/place/route_refs.py [--budget 300]
Reads runs/builder/pl/p0.jsonl and runs/builder/place_cands.json; one JSON line per board appended to
runs/builder/pl/route.jsonl (boards already there are skipped, so a rerun resumes).
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
V19 = ROOT / "runs/builder/v19"  # fr-keepout v19 (6263c98) router package, extracted from git at start
if not (V19 / "router/fr_keepout").exists():
    V19.mkdir(parents=True, exist_ok=True)
    subprocess.run(f"git -C {ROOT} archive 6263c98 router | tar -x -C {V19}", shell=True, check=True)
sys.path.insert(0, str(V19))

from eval import metrics  # noqa: E402
from router import fr_keepout  # noqa: E402,F401
from router.fr_keepout.__main__ import route  # noqa: E402

PL = ROOT / "runs/builder/pl"


def main(argv):
    budget = float(argv[argv.index("--budget") + 1]) if "--budget" in argv else 300.0
    cands = set(c["board"] for c in json.load(open(ROOT / "runs/builder/place_cands.json"))["candidates"])
    p0 = [json.loads(ln) for ln in open(PL / "p0.jsonl")]
    boards = [r["board"] for r in p0 if r["pass"] and r["board"] in cands]
    done = set()
    if (PL / "route.jsonl").exists():
        done = set(json.loads(ln)["board"] for ln in open(PL / "route.jsonl"))
    for b in boards:
        if b in done:
            continue
        src = PL / b
        dst = PL / "routed" / b
        dst.mkdir(parents=True, exist_ok=True)
        # the router input is the reference placement, unrouted
        shutil.copyfile(src / "reference.kicad_pcb", dst / "input.kicad_pcb")
        for ext in (".kicad_pro", ".kicad_dru"):
            if (src / f"reference{ext}").exists():
                shutil.copyfile(src / f"reference{ext}", dst / f"input{ext}")
        t0 = time.monotonic()
        rec = {"board": b}
        try:
            route(dst / "input.kicad_pcb", dst / "out.kicad_pcb", budget, 0)
            wall = time.monotonic() - t0
            t = metrics.tiers(dst / "input.kicad_pcb", dst / "out.kicad_pcb", wall, src / "reference.kicad_pcb")
            rec.update(wall_s=round(wall, 1), T0=t["T0_integrity_ok"], T1=t["T1_shorts"],
                       T2=t["T2_legal_completion"], T3=t["T3_drc_errors"])
        except Exception as e:  # noqa: BLE001
            rec.update(error=str(e)[:200], wall_s=round(time.monotonic() - t0, 1))
        with open(PL / "route.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
    print(json.dumps({"boards": len(boards), "done": len(boards)}))


if __name__ == "__main__":
    main(sys.argv[1:])
