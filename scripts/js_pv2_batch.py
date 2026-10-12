"""Run js_pv2_run.py for the given board:run pairs one after the other (max 4 per call).
usage: python3 scripts/js_pv2_batch.py <a|b> <outroot> <board>:<A|B> ...   prints one summary line per run"""
import os
import subprocess
import sys

route, root = sys.argv[1], sys.argv[2]
print("load1", os.getloadavg()[0], flush=True)
for spec in sys.argv[3:]:
    b, r = spec.rsplit(":", 1)
    p = subprocess.run([sys.executable, "scripts/js_pv2_run.py", b, route, r, root], capture_output=True, text=True)
    print((p.stdout.strip().splitlines() or [f"ERR {b} {r}: {p.stderr[-200:]}"])[-1], flush=True)
