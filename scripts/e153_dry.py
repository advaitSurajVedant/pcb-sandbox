"""E153 dry: plan stage once, then take-back by crossing rank (K<pct>) and model rank (M<pct>) on that plan, no Freerouting. informational.
usage: e153_dry.py <board name> <pct> <plan budget s>; out runs/builder/e153/dry_<board>.json"""
import importlib, json, os, shutil, sys, time
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
name, pct, bud = sys.argv[1], sys.argv[2], float(sys.argv[3])
m = importlib.import_module("router.fr_keepout.__main__")
w = root / "runs/builder/e153/dry" / name
w.mkdir(parents=True, exist_ok=True)
src = Path.home() / "pcb-data/pcbench" / name
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / ("unrouted" + ext)).exists():
        shutil.copyfile(src / ("unrouted" + ext), w / ("input" + ext))
os.environ["PCB_E149_P"] = str(root / "runs/builder/e149" / ("p_" + name + ".json"))
os.environ["PCB_PLAN_MARGIN_MM"] = "0"
t0 = time.time()
if len(sys.argv) > 4:   # reuse an existing plan board (karabas: E149's, margin 0.05; a ranking comparison needs no new plan)
    inp, st = sys.argv[4], {"connections": 0, "left": 0}
else:
    inp, st = m._e136_plan(str(w / "input.kicad_pcb"), str(w / "routed.kicad_pcb"), bud)
res = {"board": name, "pct": pct, "plan_s": round(time.time() - t0)}
if "error" in st:
    res["error"] = st["error"]
else:
    import subprocess
    names = {}
    for tag in ("K", "M"):
        r = subprocess.run(["/usr/bin/python3", "-c", "import sys,json,os;from router.fr_keepout.e140_take import take;"
                            "r=take(sys.argv[1],sys.argv[2],sys.argv[3],dry=True);sys.stdout.write(chr(10)+json.dumps(r)+chr(10));sys.stdout.flush();os._exit(0)",
                            str(inp), tag + pct, str(w / "input.kicad_pcb")], cwd=root, capture_output=True, text=True)
        tk = json.loads([ln for ln in r.stdout.splitlines() if ln.startswith("{")][-1])
        names[tag] = set(tk["nets_all"])
        res[tag] = {"sel_nets": tk["sel_nets"], "planned_nets": tk["planned_nets"],
                    "share": round(tk["planned_connections_removed"] / max(tk["K_planned_total"], 1), 3), "unscored": tk.get("M_unscored")}
    res["overlap_nets"] = len(names["K"] & names["M"])
(root / "runs/builder/e153").mkdir(parents=True, exist_ok=True)
(root / "runs/builder/e153" / ("dry_" + name + ".json")).write_text(json.dumps(res, indent=1))
print(json.dumps(res)[:900])
os._exit(0)
