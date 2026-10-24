"""E072 step 1: bundle finisher on unclean routed boards of stored place-v2 runs. Informational.
uv run python scripts/e072_finish_place.py [--runs DIR ...] [--budget 90] [--jobs 3]
Output runs/builder/e072/finish.json (per run, board: opens/clean before and after, seconds)."""
import argparse
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--runs", nargs="*", default=["runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/place-v2-rs2"])
ap.add_argument("--budget", type=float, default=90)
ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--shard", default="0/1", help="k/n: board i goes to shard i mod n")
ap.add_argument("--score-timeout", type=float, default=240)
a = ap.parse_args()
OUT = Path("runs/builder/e072")
OUT.mkdir(parents=True, exist_ok=True)


_sx = ThreadPoolExecutor(8)


def score(inp, routed):
    t = _sx.submit(metrics.tiers, inp, routed, runtime_s=None).result(timeout=a.score_timeout)
    return dict(clean=bool(t["clean_pass"]), shorts=t["T1_shorts"], open=1 - t["T2_legal_completion"],
                drc=t["T3_drc_errors"], left=t["detail"].get("unconnected_legal"))


def one(job):
    run, row = job
    d = Path(run) / row["board"]
    inp = d / "place" / "placed.kicad_pcb"
    src = d / "routed.kicad_pcb"
    dst = OUT / Path(run).parent.name / row["board"] / "routed.kicad_pcb"
    dst.parent.mkdir(parents=True, exist_ok=True)
    res = dict(run=Path(run).parent.name, board=row["board"])
    try:
        res["before"] = score(str(inp), str(src))
        t0 = time.monotonic()
        p = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_finish", str(src), str(dst), str(a.budget)],
                           capture_output=True, text=True, timeout=a.budget + 300)
        res["s"] = round(time.monotonic() - t0, 1)
        lines = [x for x in p.stdout.splitlines() if x.startswith("{")]
        res["fin"] = json.loads(lines[-1]) if lines else p.stderr[-200:]
        if dst.exists():
            res["after"] = score(str(inp), str(dst))
    except Exception as e:  # noqa: BLE001
        res["error"] = repr(e)[:200]
    return res


jobs = []
for run in a.runs:
    for l in open(Path(run) / "rows.jsonl"):
        r = json.loads(l)
        if not r["tiers"].get("clean_pass") and (Path(run) / r["board"] / "routed.kicad_pcb").exists():
            jobs.append((run, r))
k, n = map(int, a.shard.split("/"))
jobs = [j for i, j in enumerate(jobs) if i % n == k]
OUT_F = OUT / ("finish.json" if n == 1 else f"finish_shard{k}of{n}.json")
with ThreadPoolExecutor(a.jobs) as ex:
    results = list(ex.map(one, jobs))
json.dump(results, open(OUT_F, "w"), indent=1)
newly = [r for r in results if r.get("after", {}).get("clean")]
bad = [r["board"] for r in results if r.get("after") and r["before"] and
       (r["after"]["shorts"] > r["before"]["shorts"] or r["after"]["drc"] > r["before"]["drc"])]
print(json.dumps(dict(n=len(results), newly_clean=[r["board"] for r in newly], worse=bad,
                      errors=sum(1 for r in results if "error" in r))))
