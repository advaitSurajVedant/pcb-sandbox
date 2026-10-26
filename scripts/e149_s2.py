"""E149 step 1: overlap check, threshold (held-out predicted-yes share = 0.63), per-net probabilities on the 4 boards.
Writes runs/builder/e149/p_<board>.json ({net: p}) and thr.json."""
import json, math, sys
from pathlib import Path
import numpy as np
src = open("scripts/e145_table.py").read().split("def bal(")[0]
sys.path.insert(0, "scripts")
g = {"__name__": "e145_fns", "__file__": str(Path("scripts/e145_table.py").resolve())}
UP = Path("runs/builder/e149/up")   # the 4 boards re-saved in the current format (2 are KiCad 2017 files the parser reads as empty)
src = src.replace('inp = root / name / "unrouted.kicad_pcb"', 'inp = UP / name / "unrouted.kicad_pcb"')
src = src.replace('raw = Path("runs/fixtures") / name / "raw.kicad_pcb"', 'raw = UP / name / "raw.kicad_pcb"')
g["UP"] = UP
exec(compile(src, "e145_table_fns", "exec"), g)
OUT = Path("runs/builder/e149")
OUT.mkdir(parents=True, exist_ok=True)
M = json.load(open("runs/builder/e145/model_logistic.json"))
mu, sd, w = map(np.array, (M["mu"], M["sd"], M["w"]))
tdef = open("scripts/e145_train.py").read()
ns = {"math": math}
exec(tdef[tdef.index("def fx"):tdef.index("X = np.array")], ns)


def P(r):
    x = (np.array(ns["fx"](r), dtype=np.float64) - mu) / sd
    return 1 / (1 + math.exp(-float(x @ w + M["b"])))



thr = json.load(open(OUT/"thr.json"))["threshold"]
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB", "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]
res = []
for n in boards:
    g["part"][n] = "eval"
    rs = g["board_rows"](n)
    y = np.array([bool(r["label_one_layer"]) for r in rs]); pr = np.array([P(r) for r in rs]); yes = pr >= thr
    nv = sum(r["label_vias"] for r in rs)
    res.append({"board": n, "labelled_nets": len(rs), "designer_vias_on_labelled": nv, "designer_one_layer_share": round(float(y.mean()), 3),
      "model_yes_share": round(float(yes.mean()), 3), "acc": round(float((yes == y).mean()), 3),
      "tpr": round(float(yes[y].mean()), 3) if y.any() else None, "tnr": round(float((~yes[~y]).mean()), 3) if (~y).any() else None,
      "mean_pads": round(float(np.mean([r["pads"] for r in rs])), 2), "layers": rs[0]["layers"] if rs else None,
      "median_span": float(np.median([r["span_mm"] for r in rs])), "median_th_share": float(np.median([r["th_share"] for r in rs]))})
    print(json.dumps(res[-1]))
(OUT/"s2.json").write_text(json.dumps(res, indent=1))
