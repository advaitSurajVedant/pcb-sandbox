"""E574 step 2 launcher (DRY-RUN ONLY: --go is refused until the lead rules). Per E292 board: the 3 best legal E292
layouts (runs/e574/band.json) + the kept layout (e12 placed), each routed twice with fr-keepout-v73 at its e14 time plan,
PCB_STAGES off, --parallel 2, rows -> runs/e574/out/rows.jsonl, resumable (a done job id is skipped).
usage: python3 scripts/e574_launch.py [--parallel 2]   (prints the job list size and the ETA)"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
E292 = ROOT / "runs/builder/e292/full"
KEPT = ROOT / "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2"
OUT = ROOT / "runs/e574/out"
BUDGET_S = 260.0   # e14 inner route budget per board (as E292); per-board e14 plan to be read from router.log at launch
OVERHEAD_S = 60.0  # keepout/DRC/label per route, estimate


def jobs():
    band = json.load(open(ROOT / "runs/e574/band.json"))
    done = set()
    if (OUT / "rows.jsonl").is_file():
        done = {json.loads(line)["job"] for line in open(OUT / "rows.jsonl")}
    out = []
    for b, r in band.items():
        lay = [("e292-%d" % i, E292 / b / str(i) / "placed.kicad_pcb") for i, _, _ in r["best3"]]
        lay.append(("kept", KEPT / b / "placed.kicad_pcb"))
        for name, p in lay:
            for rep in (1, 2):
                jid = "%s/%s/r%d" % (b, name, rep)
                if jid not in done:
                    out.append({"job": jid, "placed": str(p), "exists": p.is_file()})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--parallel", type=int, default=2)
    ap.add_argument("--go", action="store_true")
    a = ap.parse_args()
    js = jobs()
    eta = len(js) * (BUDGET_S + OVERHEAD_S) / a.parallel / 3600
    print(json.dumps({"jobs": len(js), "missing_files": sum(not j["exists"] for j in js), "parallel": a.parallel,
                      "eta_h": round(eta, 2)}))
    if a.go:
        raise SystemExit("dry-run only until the lead rules on E574 step 2")


main()
