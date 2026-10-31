"""E276: run forced and off on karabas, srambo and the Control board in parallel (360 s each). usage: python3 scripts/e276_all.py"""
import subprocess, sys
from pathlib import Path
d = Path(__file__).resolve().parent
ps = [subprocess.Popen([sys.executable, str(d / "e276_run.py"), b, t, "360"]) for b in ("karabas", "srambo") for t in ("forced", "off")]
for p in ps:
    p.wait()
