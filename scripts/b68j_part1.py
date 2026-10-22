"""pcb-b68j PART 1: finisher (paths only) on 4 near-clean v34 e10 r1 routes, one at a time, CPUs 0-7,16-23.
    python3 scripts/b68j_part1.py -> runs/builder/pcb-b68j/part1.json"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2"
OUT = ROOT / "runs/builder/pcb-b68j"
B = ["wavegen_waveform-generator", "nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot", "hm-mod-rpi-rtc"]
rows = []
OUT.mkdir(parents=True, exist_ok=True)
for b in B:
    cands = sorted(SRC.glob("pcbench__*" + b + "*"))
    if not cands:
        rows.append({"board": b, "error": "no folder"})
        continue
    d = cands[0]
    ind = OUT / d.name / "in"
    if not ind.exists():
        ind.mkdir(parents=True)
        for f in d.joinpath("s0").iterdir():
            if f.is_file():
                shutil.copy(f, ind)
    out = OUT / d.name / "out"
    t = time.time()
    p = subprocess.run(["taskset", "-c", "0-7,16-23", sys.executable, "-m", "router.fr_keepout.finisher",
                        str(ind), str(out), "--budget-s", "240"], capture_output=True, text=True, cwd=ROOT, timeout=480)
    r = {"board": d.name, "rc": p.returncode, "wall_s": round(time.time() - t)}
    f = out / "finisher.json"
    if f.exists():
        j = json.loads(f.read_text())
        r.update(before=j.get("before"), after=j.get("after"), line=j.get("line"), s=j.get("s"), keys=list(j)[:20])
    else:
        r["error"] = (p.stderr or p.stdout)[-300:]
    rows.append(r)
    (OUT / "part1.json").write_text(json.dumps(rows, indent=1, default=str))
for r in rows:
    print(r["board"][9:30], r.get("before"), r.get("after"), r.get("line"), r.get("wall_s"), r.get("error"))
