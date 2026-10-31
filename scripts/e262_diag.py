"""E262: per-open outcome of own-finisher v1 leftovers. Usage: e262_diag.py <board-stem-substring> -> runs/builder/e262/<stem>.json
Part A: for each free/via open on the finished board: alone-search at finisher settings, then big settings, then a batch (all opens) with DRC filter.
Part B: DRC unconnected count vs autopsy opens."""
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402
from router.finish import own_finisher as OF  # noqa: E402
from router.fr_keepout import last_pass  # noqa: E402

AD = ROOT / "runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2"
f = [p for p in sorted(AD.glob("*.json")) if sys.argv[1] in p.name][0]
d = json.load(open(f))
routed, inp = d["routed"] if "routed" in d else None, None
routed = Path(d["opens_routed"]) if False else None
EV = ROOT / "runs/eval/own-finisher@v1-e14-c1/dev-v2-rs2"
stem = f.stem
routed = EV / stem / "s0/routed.kicad_pcb"
inp = EV / stem / "s0/input.kicad_pcb"
if not routed.exists():
    print("missing", routed)
    sys.exit(1)
ops = [o for o in d["list"] if o["class"] in ("free", "via")]
res = {"board": stem, "n_opens": len(d["list"]), "n_target": len(ops), "rows": []}
F = MF.Finisher(routed, inp)
alone_ok = []
for o in ops:
    row = {"net": o["net"], "class": o["class"], "len": o["length"], "w": o["width"]}
    t = time.time()
    try:
        r = F.lay(o, None)
    except Exception as e:  # noqa: BLE001
        r, row["err"] = None, str(e)[:60]
    row["alone"] = bool(r)
    if not r:
        old = (MF.MAX_EXPAND, MF.MARGINS)
        MF.MAX_EXPAND, MF.MARGINS = 3000000, (8.0, 20.0, 40.0)
        try:
            r2 = F.lay(o, None)
        except Exception:  # noqa: BLE001
            r2 = None
        MF.MAX_EXPAND, MF.MARGINS = old
        row["big"] = bool(r2)
    else:
        row["vias"] = len(r["vias"])
        alone_ok.append(o)
    row["s"] = round(time.time() - t, 1)
    res["rows"].append(row)
# batch the alone-found ones with DRC filter
before0, _, bt0 = last_pass._score(routed, inp)
res["drc_unconnected"] = before0[1]
out = ROOT / "runs/builder/e262" / ("w_" + stem[-20:])
if alone_ok:
    cand, kept, found = OF._batch(routed, inp, sorted(alone_ok, key=lambda o: o["length"]), out, bt0, before0, time.time() + 900)
    res["batch_laid"], res["batch_kept"] = found, len(kept)
    kk = {OF._key(o) for o in kept}
    for o, row in zip(ops, res["rows"]):
        if row["alone"]:
            row["kept"] = OF._key(o) in kk
(ROOT / "runs/builder/e262").mkdir(parents=True, exist_ok=True)
(ROOT / "runs/builder/e262" / (stem + ".json")).write_text(json.dumps(res))
print(json.dumps({k: v for k, v in res.items() if k != "rows"}))
