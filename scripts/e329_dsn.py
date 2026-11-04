"""usage: e329_dsn.py <short> <e329 0|1> <outdir>  -> runs the router until its first fr-work/*.dsn exists, kills it, prints sha + wire count."""
import hashlib, os, shutil, signal, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
short, on, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve()
src = {"pslab": "kitspace_PSLab", "aleste": "Aleste-520EX_aleste", "adc": "74Logic_SA_ADC_SA-ADC"}[short]
inp = ROOT / "runs/eval/fr-keepout@v57-e14-c2/dev-v2-rs2" / ("pcbench__" + src) / "s0/input.kicad_pcb"
out.mkdir(parents=True, exist_ok=True)
shutil.copy(inp, out / "input.kicad_pcb")
for e in (".kicad_pro", ".kicad_dru"):
    if (inp.parent / ("input" + e)).exists():
        shutil.copy(inp.parent / ("input" + e), out / ("input" + e))
env = dict(os.environ, PCB_E190="1", PCB_WITH_RULES="1")
env.pop("PCB_E329", None)
if on == "1":
    env["PCB_E329"] = "1"
flags = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
         "--dangling-clean", "--power-pour-after", "--retry-left"]
cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(out / "input.kicad_pcb"), str(out / "routed.kicad_pcb"), "600", "0"] + flags
t0 = time.time()
lo = open(out / "log.txt", "w")
p = subprocess.Popen(cmd, cwd=sys.argv[4] if len(sys.argv) > 4 else ROOT, env=env, stdout=lo, stderr=subprocess.STDOUT, start_new_session=True)
dsn = None
while time.time() - t0 < 600 and p.poll() is None:
    c = list((out / "fr-work").glob("*.dsn")) if (out / "fr-work").exists() else []
    if c and c[0].stat().st_size > 0:
        time.sleep(4)
        dsn = c[0]
        break
    time.sleep(1)
if dsn:
    b = dsn.read_bytes()
    (out / "first.dsn").write_bytes(b)
    print(short, on, "sha", hashlib.sha1(b).hexdigest()[:12], "wires", b.count(b"(wire "), "secs", round(time.time() - t0))
else:
    print(short, on, "no dsn", p.poll())
try:
    os.killpg(p.pid, signal.SIGKILL)
except Exception:
    pass
print(open(out / "log.txt").read().count("E329 trunk plan"), "plan-lines;", [l for l in open(out / "log.txt") if "E329" in l][:1])
