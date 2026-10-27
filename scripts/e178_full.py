"""E178: full route() on the 3 boards, v41 vs v40 import (legacy widen patched in). -> runs/builder/e178/full.json"""
import json, sys, shutil
from multiprocessing import Pool
from pathlib import Path
sys.path.insert(0, ".")
from eval import drc, metrics
SRC = Path("runs/eval/fr-keepout-v41-e13-c1/dev-v2-rs2")
BOARDS = ["pcbench__beast-phat_beast-phat", "pcbench__deskbot_breakout", "pcbench__kitspace_flypi"]
OUT = Path("runs/builder/e178/full").resolve()


def job(a):
    b, arm = a
    from router.fr_keepout import keepout, __main__ as m
    if arm == "v40":
        orig = keepout.widen_ses_to_class
        keepout.widen_ses_to_class = lambda t, d, legacy=True: orig(t, d, legacy=True)
    out = OUT / (b + "-" + arm)
    out.mkdir(parents=True, exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        if (SRC / b / "s0" / ("input" + e)).exists():
            shutil.copy(SRC / b / "s0" / ("input" + e), out / ("input" + e))
    inp = out / "input.kicad_pcb"
    rt = out / "routed.kicad_pcb"
    m.route(inp, rt, 600.0, 0)
    for e in (".kicad_pro", ".kicad_dru"):
        if (out / ("input" + e)).exists():
            shutil.copy(out / ("input" + e), out / ("routed" + e))
    r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    items = [[i.get("description", "")[:60] for i in u.get("items", [])] for u in r["report"].get("unconnected_items", [])]
    return {"board": b, "arm": arm, "opens": r["unconnected"], "shorts": r["shorts"], "errors": r["errors"], "items": items[:4]}


if __name__ == "__main__":
    jobs = [(b, a) for b in BOARDS for a in ("v40", "v41")]
    with Pool(6) as p:
        res = p.map(job, jobs)
    (OUT / "full.json").write_text(json.dumps(res, indent=1))
    for r in res:
        print(r["board"][9:20], r["arm"], r["opens"], r["shorts"], r["errors"])
