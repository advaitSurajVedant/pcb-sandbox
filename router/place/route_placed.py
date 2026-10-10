"""pcb-g6o step 2c: route the placed boards (placer v1 output) with fr-keepout v19 (6263c98), informational.

usage: python router/place/route_placed.py [--budget 300] [--jobs 8] [--limit N] [BOARD ...]
Reads runs/builder/placement-v1/eval_p0.jsonl (P0_ok boards); router input is the placed board copied to
runs/builder/placement-v1/routed/BOARD/input.kicad_pcb (+ .kicad_pro); output out.kicad_pcb there.
One row per board appended to runs/builder/placement-v1/route.jsonl (board, wall_s, T0..T3 or error);
boards already there are skipped, so a rerun resumes. Run under taskset -c 8-15,24-31.
Internal mode: --one BOARD routes one board and prints its row (used by the pool).
"""
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / os.environ.get("ROUTE_OUT", "runs/builder/placement-v3")  # v2 rows: runs/builder/placement-v2 (change here to rerun v2)
V19 = ROOT / "runs/builder/v19"


def route_one(b, budget):
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(V19))
    from eval import metrics
    from router import fr_keepout  # noqa: F401
    from router.fr_keepout.__main__ import route
    dst = OUT / "routed" / b
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(OUT / b / "placed.kicad_pcb", dst / "input.kicad_pcb")
    shutil.copyfile(OUT / b / "placed.kicad_pro", dst / "input.kicad_pro")
    t0 = time.monotonic()
    rec = {"board": b}
    try:
        route(dst / "input.kicad_pcb", dst / "out.kicad_pcb", budget, 0)
        wall = time.monotonic() - t0
        t = metrics.tiers(dst / "input.kicad_pcb", dst / "out.kicad_pcb", wall)
        rec.update(wall_s=round(wall, 1), T0=t["T0_integrity_ok"], T1=t["T1_shorts"],
                   T2=t["T2_legal_completion"], T3=t["T3_drc_errors"])
        if not t["T0_integrity_ok"]:
            rec["T0_diffs"] = t["detail"].get("integrity", {}).get("first_diffs", [])[:2]
    except Exception as e:  # noqa: BLE001
        rec.update(error=str(e)[:200], wall_s=round(time.monotonic() - t0, 1))
    return rec


def main(argv):
    import os
    os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))  # referee A/A owns 0-7,16-23
    budget = float(argv[argv.index("--budget") + 1]) if "--budget" in argv else 300.0
    if "--one" in argv:
        print("ROW " + json.dumps(route_one(argv[argv.index("--one") + 1], budget)))
        return
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 8
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else 10**6
    named = [a for i, a in enumerate(argv) if not a.startswith("--") and (i == 0 or argv[i - 1] not in
             ("--budget", "--jobs", "--limit", "--one"))]
    if not V19.joinpath("router/fr_keepout").exists():
        V19.mkdir(parents=True, exist_ok=True)
        subprocess.run(f"git -C {ROOT} archive 6263c98 router | tar -x -C {V19}", shell=True, check=True)
    ok = [json.loads(x) for x in open(OUT / "eval_p0.jsonl")]
    boards = [r["board"] for r in ok if r["P0_ok"] and (not named or r["board"] in named)]
    rf = OUT / "route.jsonl"
    done = {json.loads(x)["board"] for x in open(rf)} if rf.exists() else set()
    todo = [b for b in boards if b not in done][:limit]

    def run(b):
        p = subprocess.run([sys.executable, __file__, "--one", b, "--budget", str(budget)],
                           capture_output=True, text=True, cwd=ROOT)
        ln = [x[4:] for x in p.stdout.splitlines() if x.startswith("ROW ")]
        rec = json.loads(ln[-1]) if ln else {"board": b, "error": "noout: " + p.stderr[-150:]}
        with open(rf, "a") as f:
            f.write(json.dumps(rec) + "\n")
        return rec

    with ThreadPoolExecutor(jobs) as ex:
        rows = list(ex.map(run, todo))
    print(json.dumps({"boards": len(boards), "ran": len(rows), "errors": sum("error" in r for r in rows)}))


if __name__ == "__main__":
    main(sys.argv[1:])
