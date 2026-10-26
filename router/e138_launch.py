"""E138: whole Router v40 behind the E136 plan stage, with PCB_E138_ARM = A or B (Freerouting keeps v40's full clock on top of the plan's time;
B also removes plan copper that has a DRC error). Default off: without PCB_E138_ARM the router behaves as in E136.
Run: tools/gpu-run e138-A uv run python router/e138_launch.py run A [PSLab karabas]     (from the repo root)
Dry (short budget, shows both arms start): uv run python router/e138_launch.py dry A|B [short ...]
Output: runs/builder/e138/run/<arm>-<short>/{routed.kicad_pcb, stages/, autopsy.txt, partial.txt, info.json}; one JSON line."""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
BOARDS = {"PSLab": "pcbench__kitspace_PSLab", "karabas": "pcbench__karabas-nano_karabas-nano-revB",
          "120ch": "pcbench__kitspace_120-channel-test-board"}
V40 = ["--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup", "--grid-legal",
       "--dangling-clean", "--power-pour-after", "--retry-left"]   # = router.bundle_core.__main__.V40
mode = sys.argv[1] if len(sys.argv) > 1 else "dry"
ARMS = (sys.argv[2] if len(sys.argv) > 2 else "A").split(",")   # e.g. T,U: one job, both arms
ONLY = sys.argv[3:]
BUDGET = "900" if mode != "dry" else "20"   # per board; the plan stage gets at most a quarter of it
TAKE = ("T", "U", "N", "K", "K15")   # E140 take-back arms (N: one lane per left connection; K/K15: top crossers to 25%/15%)
res = {}
for ARM, (short, bid) in [(a_, kv) for a_ in ARMS for kv in BOARDS.items()]:
    if ONLY and short not in ONLY:
        continue
    inp = ROOT / "data/boards" / bid / "input.kicad_pcb"
    d = ROOT / "runs/builder/e138" / ("dry" if mode == "dry" else "run") / (ARM + "-" + short)
    d.mkdir(parents=True, exist_ok=True)
    work = d / "in"
    work.mkdir(exist_ok=True)
    src = work / "input.kicad_pcb"
    shutil.copyfile(inp, src)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), src.with_suffix(ext))
    out = d / "routed.kicad_pcb"
    env = dict(os.environ, PCB_E136="1", PCB_E138_ARM="A" if ARM in TAKE else ARM, PCB_STAGES="1")
    if ARM in TAKE:   # E140: take-back arm T or U (arm A's clock)
        env["PCB_E140_ARM"] = ARM
    cmd = ["uv", "run", "python", "-m", "router.fr_keepout", str(src), str(out), BUDGET, "0"] + V40
    t = time.time()
    if mode == "dry":
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=400)
        lg = [ln[:170] for ln in (r.stderr + r.stdout).splitlines() if "e138" in ln or "e136:" in ln or "e140" in ln or "Error" in ln][:5]
        res[ARM + "-" + short] = {"rc": r.returncode, "s": round(time.time() - t), "log": lg}
        continue
    subprocess.run(cmd, env=env, timeout=3 * int(BUDGET) + 1800)   # E140: the old 900 s margin killed U-karabas inside power-pour (plan + Freerouting + pour)
    info = {"route_s": round(time.time() - t)}
    for name, args in (("autopsy", ["board", str(out), "--input", str(inp)]), ("partial", ["partial", str(out), "--input", str(inp)])):
        r = subprocess.run(["uv", "run", "python", "tools/autopsy.py"] + args, capture_output=True, text=True)
        (d / (name + ".txt")).write_text(r.stdout)
        if name == "partial":
            info["partial"] = r.stdout.strip()[-300:]
    (d / "info.json").write_text(json.dumps(info))
    res[ARM + "-" + short] = info
print(json.dumps(res))
