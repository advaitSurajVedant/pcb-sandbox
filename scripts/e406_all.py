import subprocess, sys
for i in range(3):
    r = subprocess.run(["/usr/bin/python3", "scripts/e406_run.py", "Nunchuk", str(i), "300"], capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-300:], flush=True)
