"""E297 step 2 (launch after E296): route the model's pick, the wire-length pick and placement 0 three times each on
the 8 E292 boards, same router and budget as e292_launch.py, to measure how much one layout's opens vary.
Reads runs/builder/e297/picks.json (scripts/e297_s1.py). Placed files come from runs/builder/e292/full/<board>/<i>/.
Rows -> runs/builder/e297/noise/rows.jsonl; per run dir <board>/<kind>-<i>/r<k>/. --dry-run lists jobs, routes nothing."""
import argparse
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e292_launch as L  # noqa: E402

SRC = L.ROOT / "runs/builder/e292/full"
OUT = L.ROOT / "runs/builder/e297/noise"


def jobs(picks, reps):
    seen, out = set(), []
    for k in range(reps):
        for b, p in picks.items():
            for kind in ("model", "wl", "p0"):
                i = p[kind]
                out.append((b, kind, i, k))
    for j in out:
        seen.add((j[0], j[2]))
    return out


def one(job):
    b, kind, i, k = job
    s = SRC / b / str(i)
    d = OUT / b / ("%s-%d" % (kind, i)) / ("r%d" % k)
    d.mkdir(parents=True, exist_ok=True)
    for f in s.iterdir():
        if f.name.startswith("placed.") or f.name == "fixed.json":
            shutil.copy(f, d / f.name)
    row = {"board": b, "kind": kind, "i": i, "rep": k, "status": None}
    placed, routed = d / "placed.kicad_pcb", d / "routed.kicad_pcb"
    cmd = [a.replace("{i}", str(placed)).replace("{o}", str(routed)).replace("{b}", "%g" % L.BUDGET_S) for a in L.ROUTER]
    st, secs = L.run(cmd, d / "router.log", L.BUDGET_S + 300)
    row["route_s"] = secs
    if st != "ok" or not routed.is_file():
        row["status"] = "route " + st
    else:
        for ext in L.SIDE:
            if (d / ("placed" + ext)).exists() and not (d / ("routed" + ext)).exists():
                shutil.copy(d / ("placed" + ext), d / ("routed" + ext))
        try:
            row.update(L.label(placed, routed))
            row["status"] = "ok"
        except Exception as e:
            row["status"] = "label failed: %s" % str(e)[:120]
    (d / "row.json").write_text(json.dumps(row))
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--reps", type=int, default=3)
    a = ap.parse_args()
    picks = json.load(open(L.ROOT / "runs/builder/e297/picks.json"))
    js = jobs(picks, a.reps)
    if a.dry_run:
        miss = [j for j in js if not (SRC / j[0] / str(j[2]) / "placed.kicad_pcb").is_file()]
        print(json.dumps({"jobs": len(js), "missing_placed": len(miss), "first": js[:3]}))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=a.jobs) as ex, open(OUT / "rows.jsonl", "w") as f:
        for r in ex.map(one, js):
            f.write(json.dumps(r) + "\n")
            f.flush()


if __name__ == "__main__":
    main()
