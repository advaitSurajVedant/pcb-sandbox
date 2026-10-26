"""E149 dry: the via-free plan stage then the learned take-back (arm L), no Freerouting. informational.
usage: e149_dry.py <board name> <plan budget s>; out runs/builder/e149/dry_<board>.json (work files in runs/builder/e149/dry/<board>/)."""
import importlib, json, os, shutil, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
name, bud = sys.argv[1], float(sys.argv[2])
m = importlib.import_module("router.fr_keepout.__main__")
w = root / "runs/builder/e149/dry" / name
w.mkdir(parents=True, exist_ok=True)
src = Path.home() / "pcb-data/pcbench" / name
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / ("unrouted" + ext)).exists():
        shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
os.environ["PCB_E149_P"] = str(root / "runs/builder/e149" / ("p_" + name + ".json"))
thr = json.load(open(root / "runs/builder/e149/thr.json"))["threshold"]
os.environ["PCB_E149_THR"] = str(thr)
t0 = time.time()
inp, st = m._e136_plan(str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"), bud)
res = {"board": name, "threshold": thr, "plan": st, "plan_s": round(time.time() - t0)}
if "error" not in st:
    tk = m._e140_take(inp, "L", str(w / "input.kicad_pcb"))
    planned = st["connections"] - st["left"]
    res["take"] = tk
    res["kept_share_nets"] = round(1 - tk["sel_nets"] / max(tk["planned_nets"], 1), 3)
    res["taken_back_conn_share"] = round(tk["planned_connections_removed"] / max(planned, 1), 3)
    res["planned_connections"] = planned
(root / "runs/builder/e149" / ("dry_" + name + ".json")).write_text(json.dumps(res, indent=1))
print(json.dumps({k: v for k, v in res.items() if k != "plan"})[:900])
os._exit(0)
