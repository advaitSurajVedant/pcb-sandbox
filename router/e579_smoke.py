"""E579 step 4 smoke (informational): v75 on PSLab (dev-v2-rs2 case), PCB_STAGES=1, budget 6 s x required (600..14400).
usage: e579_smoke.py [--budget S]. Out runs/e579/smoke/{input.*,routed.kicad_pcb,stdout.txt,stderr.txt,row.json}"""
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SRC = ROOT / "runs/referee/pcb-9v24/cases/pcbench__kitspace_PSLab"
FLAGS = json.load(open(ROOT / "router/candidates/fr-keepout-v75.json"))["command"][7:]
ap = argparse.ArgumentParser(); ap.add_argument("--budget", type=float, default=0); a = ap.parse_args()
out = ROOT / "runs/e579/smoke"; out.mkdir(parents=True, exist_ok=True)
for f in ("input.kicad_pcb", "input.kicad_pro", "input.kicad_dru"):
    shutil.copyfile(SRC / f, out / f)
req = json.load(open(SRC / "input.required.json"))["counts"]
n = req.get("required_all", 0)
bud = a.budget or min(max(6 * n, 600), 14400)
env = dict(os.environ, PCB_STAGES="1"); env.pop("PCB_E143_VIA", None)
t = time.time()
with open(out / "stdout.txt", "w") as f, open(out / "stderr.txt", "w") as e:
    rc = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout.v75", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"), str(bud), "0"] + FLAGS, cwd=ROOT, env=env, stdout=f, stderr=e).returncode
row = dict(rc=rc, budget_s=bud, runtime_s=round(time.time() - t, 1))
from router.fr_keepout import two_arm
row.update(two_arm.score_arm(str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"), tag="e579") or {})
r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", str(out / "routed.kicad_pcb"), "--input", str(out / "input.kicad_pcb")], cwd=ROOT, capture_output=True, text=True)
try:
    ap_, _ = json.JSONDecoder().raw_decode(r.stdout.lstrip()); row["causes"] = ap_["classes"]; row["vias"] = ap_.get("vias")
except Exception as ex:
    row["autopsy_err"] = repr(ex)[:100]
(out / "row.json").write_text(json.dumps(row)); print(json.dumps(row))
