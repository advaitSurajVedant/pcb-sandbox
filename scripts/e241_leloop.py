import os, subprocess, sys
for L in sys.argv[2:]:
    env = dict(os.environ, E241_DE_LE=L)
    r = subprocess.run([sys.executable, "scripts/e241_setup.py", sys.argv[1]], env=env, capture_output=True, text=True)
    print("L", L, [l[:110] for l in open("runs/builder/e241DE.log").read().splitlines() if "spine" in l])
