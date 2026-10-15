"""pcb-fpxu window 5: usage fpxu_w5.py prep | run <board>:<A|B> ... (parallel, 3 workers, pinned)."""
import os, sys, subprocess, json
from concurrent.futures import ThreadPoolExecutor
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
T = "router/fr_keepout/lanes_trial.py"
BOARDS = ["kitspace_Control_20Board", "pwm-2420-lus_pwm-2420-lus", "mini-whip_mini-whip",
          "prog-cc-100mA_prog-cc-100mA", "mppt-2420-hc_mppt-2420-hc"]
def sh(py, *a):
    return subprocess.run([py, T, *a], capture_output=True, text=True)
if sys.argv[1] == "prep":
    for b in BOARDS:
        for m in ("strip", "plan", "add"):
            p = sh("/usr/bin/python3", m, b)
            print(b, m, p.returncode, p.stdout.strip()[-80:], p.stderr.strip()[-120:])
else:
    def job(x):
        b, s = x.split(":")
        p = sh(os.path.abspath(".venv/bin/python"), "route", b, "300", s)
        return b, s, p.returncode, p.stderr.strip()[-150:]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(job, sys.argv[2:]):
            print(r)
