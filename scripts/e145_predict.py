"""E145 step 2: per-net predictions (one layer yes/no, layer) for the use-test boards, from model_logistic.json."""
import json, math, sys
from pathlib import Path
import numpy as np
src = open("scripts/e145_table.py").read().split("def bal(")[0]
sys.path.insert(0, "scripts")
g = {"__name__": "e145_fns", "__file__": str(Path("scripts/e145_table.py").resolve())}
exec(compile(src, "e145_table_fns", "exec"), g)
OUT = Path("runs/builder/e145")
M = json.load(open(OUT / "model_logistic.json"))
mu, sd, w, pw = map(np.array, (M["mu"], M["sd"], M["w"], M["pick_w"]))
sig = lambda z: 1 / (1 + math.exp(-z))
tdef = open("scripts/e145_train.py").read()
ns = {"math": math}
exec(tdef[tdef.index("def fx"):tdef.index("X = np.array")], ns)
out = {}
for name in ("karabas-nano_karabas-nano-revB", "OpenHardwareExG_Shield_OpenHardwareExG_Shield"):
    g["part"][name] = "eval"
    rows = g["board_rows"](name)
    preds = {}
    for r in rows:
        x = (np.array(ns["fx"](r), dtype=np.float64) - mu) / sd
        p = sig(float(x @ w + M["b"])); lp = sig(float(x @ pw + M["pick_b"]))
        preds[r["net"]] = {"one_layer": p > 0.5, "p": round(p, 3), "layer": "top" if lp > 0.5 else "bottom"}
    (OUT / f"pred_{name}.json").write_text(json.dumps(preds, indent=0))
    out[name] = {"nets": len(preds), "yes": sum(v["one_layer"] for v in preds.values()),
                 "label_yes": sum(r["label_one_layer"] for r in rows)}
print(json.dumps(out))
