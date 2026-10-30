"""E245 runner for the via-spot finisher (moved from scripts/e242_run.py).
One arm:  uv run python router/learn/viaspot/run_finisher.py --board aleste --arm M --fr-seconds 989 --out DIR
Plan:     ... --plan aleste --out DIR  (arms M@989, M@1978, N@989, R@989 in parallel, pool <= --jobs, writes DIR/summary.json)
--fr-seconds 0 = E242 setting (min(10% of budget, 400 s))."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

AUT = ROOT / "runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2"
EV = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
NAMES = {"pslab": "pcbench__kitspace_PSLab", "120": "pcbench__kitspace_120-channel-test-board",
         "aleste": "pcbench__Aleste-520EX_aleste"}
PLAN = {"aleste": [("M", 989), ("M", 1978), ("N", 989), ("R", 989)]}


def fr_log(work):
    """Freerouting log facts: passes done, unrouted after each pass, whether a result was written."""
    passes = []
    for lg in sorted(Path(work).glob("freerouting*.log")):
        for ln in lg.read_text(errors="replace").splitlines():
            m = re.search(r"pass #(\d+).*?\((\d+) unrouted", ln)
            if m:
                passes.append(int(m.group(2)))
    wrote = any(Path(work).glob("*.ses"))
    return {"passes_done": len(passes), "unrouted_after_pass": passes, "wrote_result": wrote}


def run_one(board, arm, fr_s, out, scope=False, dry=False):
    from router.learn.viaspot import finisher as F
    F.SCOPE = scope
    F.DRY = dry
    F.NO_RIP = True
    F.PRUNE = True
    bid = NAMES[board]
    d = json.load(open(AUT / (bid + ".json")))
    budget = d["runtime_s"]
    job = float(fr_s) if fr_s else min(0.10 * budget, 400.0)
    s0 = EV / bid / "s0"
    work = Path(out).resolve()
    info = F.finish(s0 / "routed.kicad_pcb", s0 / "fr-work/input.kicad_pcb", s0 / "fr-work/board.kicad_pcb", work, arm, job, 0, None)
    info.update(board=board, budget_s=round(budget), job_s=round(job), opens_total_before=d["opens"], fr=fr_log(work))
    (work / "info.json").write_text(json.dumps(info, indent=1, default=str))
    return info


def run_plan(board, out, jobs, scope=False, dry=False):
    if os.getloadavg()[0] >= 24:
        sys.exit("load >= 24: not launching")
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    procs = []
    arms = [x for x in PLAN[board] if not (scope and x[1] != 989)] if scope else PLAN[board]
    for arm, s in arms[:max(1, min(jobs, 4))]:
        tag = "%s-%s-%d" % (board, arm, s)
        w = out / tag
        procs.append((arm, s, w, subprocess.Popen(
            [sys.executable, __file__, "--board", board, "--arm", arm, "--fr-seconds", str(s), "--out", str(w)] + (["--scope"] if scope else []) + (["--dry"] if dry else []),
            stdout=open(out / (tag + ".out"), "w"), stderr=subprocess.STDOUT)))
    rows = []
    for arm, s, w, p in procs:
        rc = p.wait()
        try:
            i = json.load(open(w / "info.json"))
        except Exception:  # noqa: BLE001
            rows.append({"arm": arm, "fr_s": s, "error": "rc=%s, no info.json" % rc})
        else:
            rows.append({"arm": arm, "fr_s": s,
                         "via_nets_connected": "%s of %s" % (i.get("via_nets_fully_connected"), i.get("via_nets_before")),
                         "via_opens_closed_kept": i.get("via_net_opens_closed") if i.get("kept") else 0,
                         "via_opens_closed_raw": i.get("via_net_opens_closed"), "kept": i.get("kept"),
                         "opens_before_after": [i["score_before"][1], i["score_after"][1]] if "score_after" in i else None,
                         "new_shorts": i.get("new_shorts"), "new_errors": i.get("new_errors"),
                         "new_types": i.get("new_types"), "fr": i.get("fr"), "s": i.get("s")})
        (out / "summary.json").write_text(json.dumps(rows, indent=1, default=str))
    print(json.dumps(rows, default=str)[:1500])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--board", default="aleste")
    ap.add_argument("--arm", default="M", choices=list("MRN"))
    ap.add_argument("--fr-seconds", type=float, default=0)
    ap.add_argument("--out", default="runs/builder/e245/run")
    ap.add_argument("--plan", default="")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--scope", action="store_true", help="E249: hand Freerouting only the open connections")
    ap.add_argument("--dry", action="store_true", help="E249: build the DSN and count, no route")
    a = ap.parse_args()
    if a.plan:
        run_plan(a.plan, a.out, a.jobs, a.scope, a.dry)
    else:
        print(json.dumps(run_one(a.board, a.arm, a.fr_seconds, a.out, a.scope, a.dry), default=str)[:1500])


if __name__ == "__main__":
    main()
