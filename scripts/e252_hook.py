"""E252 step 2 (informational): the __main__ hook _own_finish on a saved v40 e14-c2 routed board (copy). usage: e252_hook.py <board substr>"""
import json, shutil, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import __main__ as M  # noqa: E402
SRC = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
b = [d.name for d in SRC.iterdir() if sys.argv[1] in d.name][0]
w = ROOT / "runs/builder/e252" / ("hook-" + b[9:])
w.mkdir(parents=True, exist_ok=True)
for e in (".kicad_pro", ".kicad_dru"):
    for n in ("input", "routed"):
        if (SRC / b / "s0" / (n + e)).exists():
            shutil.copyfile(SRC / b / "s0" / (n + e), w / (n + e))
shutil.copyfile(SRC / b / "s0/input.kicad_pcb", w / "input.kicad_pcb")
shutil.copyfile(SRC / b / "s0/routed.kicad_pcb", w / "routed.kicad_pcb")
t = time.time()
r = M._own_finish(w / "routed.kicad_pcb", w / "input.kicad_pcb", 1200)
r["wall_s"] = round(time.time() - t)
identical = (w / "routed.kicad_pcb").read_bytes() == (SRC / b / "s0/routed.kicad_pcb").read_bytes()
print(json.dumps({"board": b[9:], "identical_to_v40": identical, **{k: r.get(k) for k in ("applied", "skipped", "error", "kept", "opens_before", "opens_after", "new_shorts", "new_drc", "wall_s")}}))
