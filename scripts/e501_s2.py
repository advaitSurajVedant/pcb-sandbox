"""E501 s2: own finisher v2 (rounds=1, r4) alone on every unclean board of stored v63 run cN. usage: e501_s2.py cN
Resumable: boards already in results.jsonl are skipped."""
import sys, json, time, shutil, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.finish import own_finisher as of  # noqa: E402

c = sys.argv[1]
AD = ROOT / f"runs/autopsy/fr-keepout@v63-e14-{c}/dev-v2-rs2"
EV = ROOT / f"runs/eval/fr-keepout@v63-e14-{c}/dev-v2-rs2"
W = ROOT / f"runs/builder/e501/s2/{c}"
W.mkdir(parents=True, exist_ok=True)
out = W / "results.jsonl"
done = {json.loads(l)["board"] for l in out.open()} if out.exists() else set()


def cnt(L):
    return dict(collections.Counter(o["class"] for o in L))


for f in sorted(AD.glob("*.json")):
    if f.stem in done:
        continue
    d = json.load(open(f))
    src = EV / f.stem / "s0"
    w = W / f.stem[-30:]
    w.mkdir(exist_ok=True)
    for e in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        for n in ("input", "routed"):
            if (src / (n + e)).exists():
                shutil.copyfile(src / (n + e), w / (n + e))
    routed, inp = w / "routed.kicad_pcb", w / "input.kicad_pcb"
    ob = d["list"]
    t = time.time()
    try:
        r = of.finish(routed, inp, w / "work", rounds=1, budget_s=420.0, opens=ob, r4=True)
        fin = Path(r["final"])
        oa = of._opens(fin, inp) if fin.resolve() != routed.resolve() else ob
        r["causes_before"], r["causes_after"] = cnt(ob), cnt(oa)
        r["autopsy_after"] = len(oa)
        if fin.resolve() != routed.resolve():
            shutil.copyfile(fin, w / "final.kicad_pcb")
    except Exception as ex:  # noqa: BLE001
        r = {"error": repr(ex)[:200]}
    r.update(board=f.stem, run=c, autopsy_before=len(ob), secs=round(time.time() - t))
    with out.open("a") as fh:
        fh.write(json.dumps(r) + "\n")
