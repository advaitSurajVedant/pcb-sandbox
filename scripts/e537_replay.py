"""E537: own finisher (rounds=1, r4) alone on stored Aleste v70 t2 board. informational."""
import sys, json, time, shutil, collections, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.sched_setaffinity(0, set(range(12, 24)) | set(range(28, 32)))
from router.finish import own_finisher as of  # noqa: E402
S = ROOT / "runs/builder/e536/replay"
W = ROOT / "runs/builder/e537"
W.mkdir(parents=True, exist_ok=True)
for n in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru", "routed.kicad_pcb", "routed.kicad_pro"):
    if (S / n).exists():
        shutil.copyfile(S / n, W / n)
routed, inp = W / "routed.kicad_pcb", W / "input.kicad_pcb"


def cnt(L):
    return dict(collections.Counter(o["class"] for o in L))


ob = of._opens(routed, inp)
t = time.time()
r = of.finish(routed, inp, W / "work", rounds=1, budget_s=1200.0, opens=ob, r4=True)
fin = Path(r["final"])
oa = of._opens(fin, inp) if fin.resolve() != routed.resolve() else ob
if fin.resolve() != routed.resolve():
    shutil.copyfile(fin, W / "final.kicad_pcb")
r.update(before=len(ob), after=len(oa), causes_before=cnt(ob), causes_after=cnt(oa), secs=round(time.time() - t))
json.dump(r, open(W / "result.json", "w"), default=str)
print(json.dumps({k: r[k] for k in ("before", "after", "causes_before", "causes_after", "secs")}))
