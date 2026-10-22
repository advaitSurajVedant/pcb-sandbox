"""pcb-ldt0 step 5 (c): OFF/ON group-source check on 2 val boards: bundles.compute vs compute(same_part), then the
open-connection order. Prints one JSON line. Pinned to CPUs 0-7,16-23. Run: /usr/bin/python3 scripts/ldt0_step5_check.py"""
import json
import os
import sys
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router.fr_keepout import bundles  # noqa: E402

res = {}
for bid in ["deskbot_breakout", "kitspace_PIS"]:
    b = ROOT / "runs/fixtures" / bid / "raw.kicad_pcb"
    off, on = bundles.compute(str(b)), bundles.compute(str(b), "same_part")
    todo = [(c["net"], c["id"], "", tuple(c["a"]), tuple(c["b"])) for c in off["conns"]]
    o_off, n_off = bundles.order_open(todo, off)
    o_on, n_on = bundles.order_open(todo, on)
    res[bid] = dict(conns=len(todo), bundles_off=len(off["bundles"]), bundles_on=len(on["bundles"]),
                    bundled_off=n_off, bundled_on=n_on, order_differs=o_off != o_on,
                    max_bundle_on=max([len(g["conns"]) for g in on["bundles"]] or [0]))
print(json.dumps(res))
