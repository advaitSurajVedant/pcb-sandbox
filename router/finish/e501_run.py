"""E501 s1: own finisher alone on v63 stored Aleste boards. usage: e501_finish.py cN"""
import sys, json, shutil, time, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from router.finish import own_finisher as of

c = sys.argv[1]
src = Path(f"runs/eval/fr-keepout@v63-e14-{c}/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0")
w = Path(f"runs/builder/e501/{c}")
w.mkdir(parents=True, exist_ok=True)
routed, inp = w / "routed.kicad_pcb", w / "input.kicad_pcb"
shutil.copyfile(src / "routed.kicad_pcb", routed)
shutil.copyfile(src / "input.kicad_pcb", inp)
for e in (".kicad_pro", ".kicad_dru"):
    for n in ("input", "routed"):
        if (src / (n + e)).exists():
            shutil.copyfile(src / (n + e), w / (n + e))


def cnt(L):
    return dict(collections.Counter(o["class"] for o in L))


ob = of._opens(routed, inp)
t = time.time()
res = of.finish(routed, inp, w / "work", rounds=1, budget_s=420.0, opens=ob)
res["seconds_total"] = round(time.time() - t)
fin = Path(res["final"])
oa = of._opens(fin, inp) if fin.resolve() != routed.resolve() else ob
res["causes_before"], res["causes_after"] = cnt(ob), cnt(oa)
res["via_closed_kept"] = res["causes_before"].get("via", 0) - res["causes_after"].get("via", 0)
res["n_before"], res["n_after"] = len(ob), len(oa)
json.dump(res, open(w / "result.json", "w"), indent=1)
print(json.dumps(res))
