"""E271: run e271_run.py for the given board prefixes in parallel, foreground. usage: python3 scripts/e271_all.py karabas srambo Control"""
import subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
ps = [subprocess.Popen(["python3", str(here / "e271_run.py"), b, "540"]) for b in sys.argv[1:]]
for p in ps:
    p.wait()
