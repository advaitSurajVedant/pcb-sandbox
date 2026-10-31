"""E274 s2: run karabas and srambo 'on' in parallel."""
import subprocess, sys
from pathlib import Path
d = Path(__file__).resolve().parent
ps = [subprocess.Popen([sys.executable, str(d / "e274_run.py"), b, "on", "360"]) for b in ("karabas", "srambo")]
for p in ps: p.wait()
