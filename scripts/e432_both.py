import subprocess
ps = [subprocess.Popen(["uv", "run", "python", "scripts/e432_run.py", f, "400"]) for f in ("0.23", "0")]
for p in ps: p.wait()
