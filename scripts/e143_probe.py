"""E143 probe: does Freerouting 2.4.1 take --router.scoring.via_costs / a .rules file? usage: e143_probe.py <dsn> [secs]
Prints per arm: final score line and number of vias in the session."""
import re, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
dsn = Path(sys.argv[1]).resolve()
secs = int(sys.argv[2]) if len(sys.argv) > 2 else 20
w = root / "runs/builder/e143/p"
w.mkdir(parents=True, exist_ok=True)
arms = {"base": [], "cli400": ["--router.scoring.via_costs=400"], "cli1": ["--router.scoring.via_costs=1"]}
for name, extra in arms.items():
    ses = w / f"{name}.ses"
    ses.unlink(missing_ok=True)
    cmd = [str(root / "tools/freerouting"), "-de", str(dsn), "-do", str(ses), "-mt", "1",
           f"--router.job_timeout=00:00:{secs:02d}"] + extra
    with open(w / f"{name}.log", "w") as lo:
        subprocess.run(cmd, stdout=lo, stderr=subprocess.STDOUT, cwd=w, timeout=secs * 4 + 60)
    log = (w / f"{name}.log").read_text(errors="replace")
    sc = re.findall(r"final score: [^\n]*", log)
    nv = len(re.findall(r"\(via ", ses.read_text())) if ses.exists() else -1
    print(name, sc[-1:] , "vias", nv)
