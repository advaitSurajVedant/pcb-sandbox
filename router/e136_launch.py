"""E136 s2: whole Router v40 with PCB_E136=1 (plan stage first) on PSLab and karabas-nano, one run each, then autopsy.
Run: tools/gpu-run e136-s2 uv run python router/e136_launch.py run      (from the repo root; dry = print + 5 s plan check)
Output: runs/builder/e136/run/<short>/{routed.kicad_pcb, stages/, autopsy.txt, partial.txt, info.json}; one JSON line."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "karabas": "pcbench__karabas-nano_karabas-nano-revB"}
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]   # = router.bundle_core.__main__.V40
BUDGET = "900"   # per board; the plan stage gets at most a quarter of it
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
res = {}
for short, bid in BOARDS.items():
    inp = ROOT / "data/boards" / bid / "input.kicad_pcb"
    d = ROOT / "runs/builder/e136" / ("dry" if mode == "dry" else "run") / short
    d.mkdir(parents=True, exist_ok=True)
    work = d / "in"
    work.mkdir(exist_ok=True)
    src = work / "input.kicad_pcb"
    shutil.copyfile(inp, src)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), src.with_suffix(ext))
    out = d / "routed.kicad_pcb"
    env = dict(os.environ, PCB_E136="1", PCB_STAGES="1")
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(src), str(out), BUDGET if mode != "dry" else "20", "0"] + V40
    if mode == "dry":
        print("CMD " + " ".join(cmd))
        r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e136", str(src), str(d / "plan.kicad_pcb"), "-", "5"],
                           cwd=ROOT, capture_output=True, text=True)
        res[short] = {"inputs_ok": inp.exists(), "plan_5s": (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:200]}
        continue
    t = time.time()
    subprocess.run(cmd, env=env, timeout=int(BUDGET) + 900)
    info = {"route_s": round(time.time() - t)}
    for name, args in (("autopsy", ["board", str(out), "--input", str(inp)]), ("partial", ["partial", str(out), "--input", str(inp)])):
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py"] + args, capture_output=True, text=True)
        (d / (name + ".txt")).write_text(r.stdout)
        if name == "partial":
            info["partial"] = r.stdout.strip()[-300:]
    (d / "info.json").write_text(json.dumps(info))
    res[short] = info
print(json.dumps(res))
