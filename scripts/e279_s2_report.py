"""E279 s2 report: fr_final, open halves, lanes skipped, per arm."""
import json, re, subprocess
from pathlib import Path
R = Path("/home/advait/pcb-sandbox/runs/builder/e279/c/srambo")
for t in ("off", "nowires", "on"):
    log = (R / t / "run.log").read_text()
    m = re.search(r'"fr_final": (\{[^}]*\})', log)
    print(t, "fr_final", m and m.group(1))
    w = R / t / "fr-work"
    if t != "off" and (w / "lanes.json").exists():
        L = json.load(open(w / "lanes.json"))
        print(t, "lanes", len(L))
        r = subprocess.run(["python3", "scripts/e279_open.py", str(w)], capture_output=True, text=True, cwd="/home/advait/pcb-sandbox")
        print(t, "open", r.stdout.strip(), r.stderr[-200:])
        dsn = (w / "board.dsn").read_text()
        print(t, "stand-in A pads placed", len(set(re.findall(r"RS(\d+)A", dsn))))
