"""E274: run e274_run.py for karabas, srambo (on, off) and Control (off; on is identical, no class b) in parallel, foreground."""
import subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
budget = sys.argv[1] if len(sys.argv) > 1 else "400"
jobs = [("karabas", "on"), ("karabas", "off"), ("srambo", "on"), ("srambo", "off"), ("Control", "off")]
ps = [subprocess.Popen(["python3", str(here / "e274_run.py"), b, t, budget]) for b, t in jobs]
for p in ps:
    p.wait()
