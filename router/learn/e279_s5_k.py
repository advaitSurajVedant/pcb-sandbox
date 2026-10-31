"""E279 s5: karabas lanes off and on, 400 s, in parallel (for tools/gpu-run)."""
import subprocess, sys
ps = [subprocess.Popen([sys.executable, "scripts/e279_run2.py", "karabas", t, "400"],
                       stdout=open(f"runs/builder/e279/d/k_{t}.out", "w"), stderr=subprocess.STDOUT) for t in ("off", "on")]
for p in ps:
    p.wait()
