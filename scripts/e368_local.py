"""E368 local test: PICK lay on 2 small lay boards, 2 procs, output runs/builder/e368/local; prints the e368 pick log lines."""
import ast, json, os, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
ast.parse((ROOT / "router/e368_launch34.py").read_text())
env = dict(os.environ, E360_OUT="runs/builder/e368/local", E368_PROCS="2",
           E368_BOARDS=sys.argv[1] if len(sys.argv) > 1 else "SMDBreakouts_smd_breakout,sweet-sixteen_sweet-sixteen")
r = subprocess.run([sys.executable, "router/e368_launch34.py"], cwd=ROOT, env=env, capture_output=True, text=True, timeout=560)
print(r.returncode, r.stderr[-400:])
n = 0
for f in (ROOT / "runs/builder/e368/local").rglob("*.json*"):
    for line in f.read_text().splitlines():
        if '"e368"' in line:
            n += 1
            if n <= 6:
                i = line.index('"e368"')
                print(f.name, line[i:i + 260])
print("e368 lines", n)
