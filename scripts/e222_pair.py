"""E222: replay the pour stage old (E222_OFF=1) and new on one board; print one JSON line each.
usage: e222_pair.py <run dir with stages/ and input.kicad_pcb> <tag>"""
import json
import os
import subprocess
import sys
from pathlib import Path

d, tag = Path(sys.argv[1]), sys.argv[2]
for mode in ("old", "new"):
    env = dict(os.environ, E222_OFF="1" if mode == "old" else "0")
    out = Path("runs/builder/e222") / f"{tag}-{mode}"
    p = subprocess.run(["uv", "run", "python", "router/e222_replay.py", str(d / "stages/09-retry.kicad_pcb"),
                        str(d / "input.kicad_pcb"), str(out)], env=env, capture_output=True, text=True)
    print(mode, (p.stdout.strip().splitlines() or [p.stderr[-200:]])[-1][:400], flush=True)
