import subprocess, sys
from pathlib import Path
d = Path(__file__).resolve().parent
ps = [subprocess.Popen([sys.executable, str(d / "e276_run.py"), b, "forced", "360"]) for b in ("karabas", "srambo")]
for p in ps:
    p.wait()
