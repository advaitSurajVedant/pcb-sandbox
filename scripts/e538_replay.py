"""E538: own finisher (r1+r4) alone on stored v70 t1-3 boards; eval tiers before/after. informational.
usage: e538_replay.py <board dir name> <t1|t2|t3>"""
import sys, os, json, time, shutil, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
os.sched_setaffinity(0, set(range(12, 24)) | set(range(28, 32)))
from router.finish import own_finisher as of  # noqa: E402
from eval import metrics  # noqa: E402

bd, t = sys.argv[1], sys.argv[2]
src = R / "runs/eval" / ("fr-keepout@v70-e14-" + t) / "dev-v2-rs2" / bd / "s0"
W = R / "runs/builder/e538" / (bd.split("__")[1][:12] + "-" + t)
W.mkdir(parents=True, exist_ok=True)
for n in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "routed.kicad_pcb", "routed.kicad_pro", "routed.kicad_dru"):
    if (src / n).exists():
        shutil.copyfile(src / n, W / n)
for f in (R / "runs/wt/e14-v70/runs/suites/dev-v2-rs2" / bd).glob("input.*"):
    shutil.copyfile(f, W / f.name)
routed, inp = W / "routed.kicad_pcb", W / "input.kicad_pcb"


def cnt(L):
    return dict(collections.Counter(o["class"] for o in L))


def tier(p):
    r = metrics.tiers(str(inp), str(p))
    d = r.get("detail") or {}
    tr = r.get("tiers", r)
    d = d or (tr.get("detail") or {})
    return {"err": d.get("error"), "unc": d.get("unconnected_legal"), "T1": tr.get("T1_shorts"), "T3": tr.get("T3_drc_errors"), "types": d.get("error_types")}


ob = of._opens(routed, inp)
tb = tier(routed)
t0 = time.time()
r = of.finish(routed, inp, W / "work", rounds=1, budget_s=1200.0, opens=ob, r4=True)
secs = round(time.time() - t0)
shutil.copyfile(r["final"], W / "final.kicad_pcb")
shutil.copyfile(W / "routed.kicad_pro", W / "final.kicad_pro")
if (W / "routed.kicad_dru").exists():
    shutil.copyfile(W / "routed.kicad_dru", W / "final.kicad_dru")
oa = of._opens(W / "final.kicad_pcb", inp)
ta = tier(W / "final.kicad_pcb")
out = dict(board=bd, run=t, secs=secs, before=tb, after=ta, causes_before=cnt(ob), causes_after=cnt(oa), kept=r.get("kept"))
json.dump(out, open(W / "result.json", "w"), default=str)
print(json.dumps(out, default=str))
