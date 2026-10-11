"""pcb-r6xi PART A step 1: route the stored RX5808 placed board twice (v21 command), keep pre_fallback boards, compare."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "runs/builder/route-repeat"
SRC = ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1/RX5808_diversityModule"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


rows = []
for i in (1, 2):
    d = B / f"rx{i}"
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / "placed.kicad_pcb", d / "in.kicad_pcb")
    shutil.copyfile(SRC / "placed.kicad_pro", d / "in.kicad_pro")
    env = dict(os.environ, FR_KEEPOUT_KEEP=str(d / "keep"))
    with open(d / "run.log", "w") as f:
        p = subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(d / "in.kicad_pcb"),
                            str(d / "out.kicad_pcb"), "300", "0"], cwd=ROOT, env=env, stdout=f, stderr=subprocess.STDOUT)
    pre = d / "keep/pre_fallback.kicad_pcb"
    log = (d / "run.log").read_text().splitlines()
    last = next((ln for ln in reversed(log) if ln.startswith("{")), "{}")
    try:
        j = json.loads(last)
    except Exception:
        j = {}
    rows.append({"run": i, "exit": p.returncode, "in": sha(d / "in.kicad_pcb")[:12],
                 "pre": sha(pre)[:12] if pre.exists() else None,
                 "fr_unrouted": j.get("fr_final", {}).get("unrouted"),
                 "fb": j.get("fallback", {}).get("batches"), "total_s": j.get("total_s")})
print(json.dumps(rows))
(B / "a1.json").write_text(json.dumps(rows, indent=1))
