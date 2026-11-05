"""E381 step 1b: corridor arm on 4 boards at full budget, in parallel."""
import subprocess, os
os.makedirs("runs/builder/e381", exist_ok=True)
ps = []
for b in ["aleste", "karabas", "p8000", "pslab"]:
    f = open(f"runs/builder/e381/{b}.log", "w")
    ps.append(subprocess.Popen(["uv", "run", "python", "router/e381_corridor.py", "--board", b,
                                "--out", f"runs/builder/e381/{b}"], stdout=f, stderr=subprocess.STDOUT))
for p in ps:
    p.wait()
