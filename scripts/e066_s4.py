"""uv run python scripts/e066_s4.py <board-part> <run> <v40_total_s>: pipeline's finish_after on a copy of a stored v40 end board."""
import glob
import json
import shutil
import sys
import time

sys.path.insert(0, ".")
from pathlib import Path  # noqa: E402

from router.fr_keepout import bundle_step as bs  # noqa: E402

part, run, used = sys.argv[1], sys.argv[2], float(sys.argv[3])
src = Path(glob.glob(f"runs/eval/fr-keepout@v40-e11-r{run}/dev-v2-rs2/pcbench__{part}*/s0")[0])
dst = Path(f"runs/builder/e066/s4_{part}_r{run}")
if dst.exists():
    shutil.rmtree(dst)
shutil.copytree(src, dst)
out, inp = dst / "routed.kicad_pcb", dst / "input.kicad_pcb"
b = out.read_bytes()
t = time.monotonic()
info = bs.finish_after(out, inp, t - used, 560)   # router start = `used` s ago
print(json.dumps(dict(board=part, run=run, deadline_left_s=round(560 - 10 - used), changed=out.read_bytes() != b, **info)))
