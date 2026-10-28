"""E185 smoke: smallest plan board x 2 costs at 120 s, pinned; prints the Freerouting args and the dsn/rules files of each."""
import json, os, subprocess
from pathlib import Path
root = Path(__file__).resolve().parents[1]
env = dict(os.environ, E185_PIN="1")
B = "Biscay_Blueeye_sipm-fpga"
ps = [subprocess.Popen(["uv", "run", "python", "scripts/e185_viacost.py", "one", B, c, "120"], cwd=root, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for c in ("default", "25")]
for p in ps:
    print(p.communicate(timeout=500)[0][-400:])
for c in ("default", "25"):
    w = root / "runs/builder/e185/work" / B / c
    print(c, sorted(x.name for x in w.glob("input.*")), sorted(x.name for x in w.glob("*.dsn"))[:3])
    for f in w.glob("*.dsn"):
        t = f.read_text(errors="replace")
        i = t.find("via_costs")
        print("  ", f.name, "via_costs in dsn:", t[i:i + 20] if i >= 0 else None)
