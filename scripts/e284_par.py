import subprocess, sys
ps = [subprocess.Popen(["uv", "run", "python", "scripts/e284_run.py", b, t, n]) for b, t, n in
      (("srambo", "gated", "400"), ("karabas", "gated", "300"))]
[p.wait() for p in ps]
