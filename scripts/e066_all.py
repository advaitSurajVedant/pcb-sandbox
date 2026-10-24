import subprocess
import sys

for b in ["Horticulture", "OpenHardwareExG", "P8000", "ponchoedu", "pwm-2420", "Balthazar", "karabas", "120-channel",
          "PSLab", "Aleste"]:
    try:
        r = subprocess.run(["python3", "scripts/e066_part0b.py", b, "20"], capture_output=True, text=True, timeout=1500)
        print((r.stdout.strip().splitlines() or [b + " no output " + r.stderr[-200:]])[-1], flush=True)
    except subprocess.TimeoutExpired:
        print(b, "timeout", flush=True)
sys.exit(0)
