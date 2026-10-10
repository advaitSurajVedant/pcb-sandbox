"""pcb-3yu step 1 item 5: apply fallback.drop_named_own to a copy of the kept v20 board, report, score (informational).

usage: python3 scripts/v21_apply.py <routed> <input> <origin> <outdir>
No pre-fallback board is kept, so `before` = fingerprints of <origin> (the last Freerouting import, 148 of 952
items): own copper is over-counted (it includes Freerouting copper not in <origin>). Same cleanup code, over-wide set.
"""
import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))

from eval import drc, metrics  # noqa: E402
from router.fr_keepout import fallback  # noqa: E402

routed, inp, origin, outdir = sys.argv[1:5]
out = Path(outdir)
out.mkdir(parents=True, exist_ok=True)
cleaned = out / "cleaned.kicad_pcb"
shutil.copy(routed, cleaned)
shutil.copy(Path(routed).with_suffix(".kicad_pro"), cleaned.with_suffix(".kicad_pro"))


def run_drc(p):
    return drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)["report"]


t0 = time.monotonic()
info = fallback.drop_named_own(cleaned, fallback.copper_fps(origin), run_drc, time.monotonic() + 480)
info["s"] = round(time.monotonic() - t0, 1)
res = metrics.tiers(inp, str(cleaned))
keep = {k: res.get(k) for k in ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "flags",
                                 "clean_pass")}
keep["prune_rounds"] = res["detail"].get("prune_rounds")
keep["deleted_copper"] = res["detail"].get("deleted_copper")
keep["error"] = res["detail"].get("error")
(out / "score.json").write_text(json.dumps({"cleanup": info, "score": res}, default=str))
print(json.dumps({"cleanup": info, "score": keep}, default=str))
