"""E115: per board, the corridor network's per-net maps for the v40 input board -> runs/builder/e115/<short>.npz
usage: python3 scripts/e115_pens.py   (runs extract with system python, netpens with uv python)"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
NAMES = {"PSLab": "kitspace_PSLab", "karabas-nano": "karabas-nano_karabas-nano-revB", "P8000": "P8000_WDC_Emulator_P8000_WDC_Emulator"}
os.makedirs("runs/builder/e115", exist_ok=True)
for short, name in NAMES.items():
    inp = "runs/eval/fr-keepout@v40-e11-r2/dev-v2-rs2/pcbench__%s/s0/input.kicad_pcb" % name
    mj = "runs/builder/e115/%s.m.json" % short
    npz = "runs/builder/e115/%s.npz" % short
    if os.path.exists(npz):
        continue
    for cmd in (["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract", inp, mj],
                ["uv", "run", "python", "-m", "router.learn.corridor.pencache", "netpens", mj, "runs/builder/e076/train/t1/model.pt", npz]):
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(short, cmd[3] if len(cmd) > 3 else "", r.returncode, r.stdout.strip()[-80:], r.stderr.strip()[-200:])
        if r.returncode:
            sys.exit(1)
