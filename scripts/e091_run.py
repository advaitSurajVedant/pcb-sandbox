"""E091: run the funnel on the 3 bus boards with the fan-out fix on (PCB_E091=1), one board per process."""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = dict(os.environ, PCB_E091=os.environ.get("PCB_E091", "1"))
boards = sys.argv[1:] or ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]
for b in boards:
    r = subprocess.run(["/usr/bin/python3", "scripts/e091_funnel.py", b], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=500)
    print((r.stdout.strip().splitlines() or [""])[-1][:300], (r.stderr.strip().splitlines() or [""])[-1][:200])
