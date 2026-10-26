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


rows = [json.loads(line) for line in open("runs/builder/e145/table.jsonl")]
trb = {r["board"] for r in rows if r["split"] == "train"}
evb = {r["board"] for r in rows if r["split"] == "eval"}
ev = [r for r in rows if r["split"] == "eval"]
pe = np.array([P(r) for r in ev])
lab = np.array([r["label_one_layer"] for r in ev])
thr = float(np.quantile(pe, 1 - 0.63))
res = {"train_boards": len(trb), "eval_boards": len(evb), "eval_rows": len(ev), "eval_label_rate": round(float(lab.mean()), 4),
       "threshold": round(thr, 4), "eval_pred_yes_share": round(float((pe >= thr).mean()), 4),
       "eval_tpr": round(float((pe[lab] >= thr).mean()), 3), "eval_tnr": round(float((pe[~lab] < thr).mean()), 3)}
boards = ["kitspace_PSLab", "kitspace_120-channel-test-board", "karabas-nano_karabas-nano-revB",
          "OpenHardwareExG_Shield_OpenHardwareExG_Shield"]
res["boards"] = {}
for n in boards:
    g["part"][n] = "eval"
    rs = g["board_rows"](n)
    pr = {r["net"]: round(P(r), 4) for r in rs}
    (OUT / ("p_" + n + ".json")).write_text(json.dumps(pr))
    res["boards"][n] = {"in_train": n in trb, "nets": len(pr),
                        "share_ge_thr": round(sum(v >= thr for v in pr.values()) / max(len(pr), 1), 3)}
(OUT / "thr.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
