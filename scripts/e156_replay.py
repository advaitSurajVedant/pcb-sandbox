"""E156 replay: legalize off vs PCB_LEGALIZE_SEGMENTS=1 on a saved post-Freerouting snapshot (01-import)."""
import importlib.util, json, shutil, sys, time
from pathlib import Path
R = Path("runs")
B = {"ExG": R/"e143/e161/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield",
     "P8000": R/"e143/e161/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator",
     "Aleste": R/"referee/tp8m/run/pcbench__Aleste-520EX_aleste/s0"}
board, arm = sys.argv[1], sys.argv[2]
src = B[board]; out = R/"builder/e156r"/f"{board}-{arm}"
out.mkdir(parents=True, exist_ok=True)
for f in src.glob("input.*"):
    shutil.copy(f, out/f.name)
snap = src/"stages/01-import.kicad_pcb"
w = out/"routed.kicad_pcb"; shutil.copy(snap, w)
for ext in (".kicad_pro", ".kicad_dru"):
    if (out/("input"+ext)).exists(): shutil.copy(out/("input"+ext), out/("routed"+ext))
sys.path.insert(0, ".")
from router.fr_keepout import legalize as L
from eval import drc, metrics
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
inp = out/"input.kicad_pcb"
def meas(p):
    r = drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    a = A.autopsy(str(p), str(inp))
    return {"errors": r["errors"], "shorts": r["shorts"], "done": a.get("done"), "conns": a.get("connections"), "live": a.get("live")}
res = {"board": board, "arm": arm, "before": meas(w)}
t = time.time()
res["leg"] = {k: v for k, v in L.legalize(w, inp).items() if k != "spots"}
res["leg_s"] = round(time.time() - t)
res["after"] = meas(w)
(out/"res.json").write_text(json.dumps(res))
print(json.dumps(res)[:900])
