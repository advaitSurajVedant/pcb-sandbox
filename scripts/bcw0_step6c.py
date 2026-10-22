"""pcb-bcw0 step 6: dangling.clean on stored v34 e10 routes: Horticulture (should become clean) and clean boards
(must stay byte-identical). Builder numbers, informational. Usage: bcw0_step6c.py [n_clean=5]"""
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, "/home/advait/pcb-sandbox")
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from eval import metrics  # noqa: E402
from router.fr_keepout import dangling  # noqa: E402

R = Path("/home/advait/pcb-sandbox")
EV = R / "runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2"
RS = R / "eval/suites/rs/dev-v2-rs2"
OUT = R / "runs/builder/pcb-bcw0/step6c"
OUT.mkdir(parents=True, exist_ok=True)
HORT = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"


def prep(b):
    d = OUT / b
    d.mkdir(exist_ok=True)
    for f in (RS / b).glob("input.*"):
        shutil.copy(f, d / f.name)
    shutil.copy(EV / b / "s0/input.kicad_pcb", d / "input.kicad_pcb")
    shutil.copy(EV / b / "s0/routed.kicad_pcb", d / "routed.kicad_pcb")
    for e in (".kicad_dru", ".kicad_pro"):
        shutil.copy(d / ("input" + e), d / ("routed" + e))
    return d


def run(b):
    d = prep(b)
    h0 = hashlib.md5((d / "routed.kicad_pcb").read_bytes()).hexdigest()
    t = time.time()
    info = dangling.clean(d / "routed.kicad_pcb", d / "input.kicad_pcb", d / "input.kicad_pcb", time.monotonic() + 400)
    h1 = hashlib.md5((d / "routed.kicad_pcb").read_bytes()).hexdigest()
    r = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb")
    return {"board": b[9:40], "info": info, "identical": h0 == h1, "opens": r["detail"].get("unconnected_legal"),
            "errors": r["T3_drc_errors"], "clean": r["clean_pass"], "s": round(time.time() - t)}


if __name__ == "__main__":
    boards = sys.argv[1:] or [HORT]
    res = [run(b) for b in boards]
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=str))
    for x in res:
        print(json.dumps(x, default=str)[:400])
