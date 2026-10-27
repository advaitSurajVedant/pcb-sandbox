"""E166: run Freerouting 2.4.1 on a saved first-pass DSN with one switch, import the SES v40's way, count under eval.drc.
usage: e166_arm.py <ExG|P8000> <A|B|C>   A as now (fan-out already off in v40), B + optimizer off, C fan-out on."""
import importlib.util, json, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, ".")
from eval import kicad_py, drc, metrics
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, legalize as L
R = Path("runs")
SRC = {"ExG": (R/"e143/e161/pcbench__OpenHardwareExG_Shield_OpenHardwareExG_Shield", 753),
       "P8000": (R/"e143/e161/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", 713)}
board, arm = sys.argv[1], sys.argv[2]
src, jt = SRC[board]
out = (R/"builder/e166").resolve()/f"{board}-{arm}"
out.mkdir(parents=True, exist_ok=True)
w = out/"work"; w.mkdir(exist_ok=True)
for f in ("board.dsn", "board.kicad_pcb"):
    shutil.copy(src/"fr-work"/f, w/f)
inp = out/"input.kicad_pcb"
for f in src.glob("input.*"):
    shutil.copy(f, out/f.name)
ses = w/"board.ses"
cmd = [str(base.FREEROUTING), "-de", str(w/"board.dsn"), "-do", str(ses), "-mt", str(base.THREADS),
       f"--router.job_timeout={base._hms(jt)}"]
if arm in ("A", "B"):
    cmd.append("--router.fanout.enabled=false")
if arm == "B":
    cmd.append("--router.optimizer.enabled=false")
t = time.time()
with open(w/"freerouting.log", "w") as lg:
    subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, timeout=jt + 300, cwd=w)
fr_s = round(time.time() - t)
txt, n = keepout.clamp_ses(ses.read_text(), 0.0)
txt, n2 = keepout.widen_ses_to_class(txt, (w/"board.dsn").read_text())
ses.write_text(txt)
rt = out/"routed.kicad_pcb"
kicad_py.run("import-ses", w/"board.kicad_pcb", ses, rt)
for ext in (".kicad_pro", ".kicad_dru"):
    if (out/("input"+ext)).exists():
        shutil.copy(out/("input"+ext), out/("routed"+ext))
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
r = drc.run(rt, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
a = A.autopsy(str(rt), str(inp))
res = {"board": board, "arm": arm, "fr_s": fr_s, "errors": r["errors"], "shorts": r["shorts"],
       "conns": a.get("connections"), "done": a.get("done"), "opens": (a.get("connections") or 0) - (a.get("done") or 0)}
log = (w/"freerouting.log").read_text(errors="replace")
res["optimizer_stage"] = "Optimization stage started" in log
res["fanout_mentioned"] = "anout" in log
(out/"res.json").write_text(json.dumps(res))
print(json.dumps(res))
