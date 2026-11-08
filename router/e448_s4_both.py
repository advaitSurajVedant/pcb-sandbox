"""run e448_s4.py with PCB_E448=0 then 1 for one board. usage: python3 scripts/e448_s4_both.py <board>"""
import os, subprocess, sys
for f in ("0", "1"):
    env = dict(os.environ, PCB_E448=f)
    subprocess.run(["/usr/bin/python3", "scripts/e448_s4.py", sys.argv[1]], env=env)
