import subprocess, sys
S = "pcbench__Aleste-520EX_aleste"
for c in sys.argv[1].split(","):
    r = subprocess.run(["uv", "run", "python", "scripts/e251_step3.py", S, c, "via", "runs/builder/e251/b/" + c],
                       capture_output=True, text=True)
    print((r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1][:420], flush=True)
