import os, subprocess, sys
os.environ["PCB_E394_DOGLEG"] = "1"
os.makedirs("runs/builder/e394/s4", exist_ok=True)
for b in ("karabas", "aleste"):
    print(b, flush=True)
    r = subprocess.run(["uv", "run", "python", "scripts/e394_fan_run.py", "runs/builder/e392/%s-with.dsn" % b,
                        "runs/builder/e394/s4/%s-" % b], capture_output=True, text=True)
    print("\n".join((r.stdout + r.stderr).splitlines()[-3:])[:600])
