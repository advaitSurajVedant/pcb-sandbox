"""E449 (b): rebuild the 120-channel stage-1 DSN (intra nets only) and rerun Freerouting alone, variants.
usage: e449_stage1.py <variant> [secs]   variants: intra | all | intra_c15 (clearance 150)"""
import re, sys, subprocess, json, pathlib, time
sys.path.insert(0, "/home/advait/pcb-sandbox")
from router.fr_keepout import blockfirst, staged

W = pathlib.Path("/home/advait/pcb-sandbox/runs/builder/e439/c1/work/bf-kitspace_120-channel-test-board")
var = sys.argv[1]
secs = int(sys.argv[2]) if len(sys.argv) > 2 else 120
out = pathlib.Path("/home/advait/pcb-sandbox/runs/builder/e449/s1_" + var)
out.mkdir(parents=True, exist_ok=True)
text = (W / "fr-work/board.dsn").read_text()
text = "\n".join(l for l in text.splitlines() if not l.lstrip().startswith("(wire "))
tok = staged.net_tokens(text)
bf = blockfirst.load(str(W / "input.kicad_pcb"))
keep = {n for n in bf["intra"] if n in tok}
if var.startswith("intra"):
    text = staged.only_nets(text, keep)
if var.endswith("c15"):
    text = text.replace("(clearance 264", "(clearance 150")
(out / "stage1.dsn").write_text(text)
cmd = ["/home/advait/pcb-sandbox/tools/freerouting", "-de", str(out / "stage1.dsn"), "-do", str(out / "stage1.ses"),
       "-mt", "1", f"--router.job_timeout=00:{secs // 60:02d}:{secs % 60:02d}", "--router.fanout.enabled=false"]
t = time.time()
with open(out / "fr.log", "w") as lg:
    subprocess.run(cmd, stdout=lg, stderr=subprocess.STDOUT, timeout=secs + 120, cwd=out)
log = (out / "fr.log").read_text(errors="replace")
sc = re.findall(r"\((\d+) unrouted and (\d+) violations\)", log)
print(json.dumps({"variant": var, "nets": len(keep), "s": round(time.time() - t), "passes": len(sc), "last": sc[-1] if sc else None}))
