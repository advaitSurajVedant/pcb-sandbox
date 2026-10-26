"""E115 launcher for tools/gpu-run: runs scripts/e115_run.py (pcbnew, system python) for 3 boards x 2 arms in parallel.
usage: tools/gpu-run e115-arms uv run python router/e115_launch.py <budget_s> [arm ...]"""
import subprocess
import sys

budget = sys.argv[1]
arms = sys.argv[2:] or ["plain", "corridor"]
ps = []
for arm in arms:
    for b in ("PSLab", "karabas-nano", "P8000"):
        log = open("runs/builder/e115/%s_%s.log" % (arm, b), "w")
        ps.append(subprocess.Popen(["/usr/bin/python3", "scripts/e115_run.py", b, arm, budget], stdout=log, stderr=subprocess.STDOUT))
for p in ps:
    p.wait()
print("done", [p.returncode for p in ps])
