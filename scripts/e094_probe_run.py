"""E094 step 1: Freerouting on Aleste's stage-2 DSN with the power nets removed, v40 settings (1 thread, 380 s job)."""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.getcwd())
from router.fr_keepout import netorder, staged

src = sys.argv[1]
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
text = open(src).read()
power = set(json.load(open(sys.argv[3])))
n0 = text.find("(network")
c0 = text.find("(class", n0)
names = {nm for _, _, nm in netorder._blocks(text, n0, c0)}
sig = names - power
dsn = os.path.join(out, "sig.dsn")
open(dsn, "w").write(staged.only_nets(text, sig))
t0 = time.time()
cmd = ["tools/freerouting", "-de", dsn, "-do", os.path.join(out, "sig.ses"), "-mt", "1", "--router.job_timeout=00:06:20"]
with open(os.path.join(out, "fr.log"), "w") as log:
    try:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, timeout=540, cwd=out and os.getcwd())
    except subprocess.TimeoutExpired:
        print("killed")
log = open(os.path.join(out, "fr.log"), errors="replace").read()
print("elapsed", round(time.time() - t0, 1), "signal nets", len(sig), "power removed", len(names & power))
for l in log.splitlines():
    if "Auto-routing" in l and ("started" in l or "completed" in l):
        print(re.sub(r"board '[0-9a-f]+'", "board", l)[24:230])
