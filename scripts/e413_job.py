"""E413 check: route ExG, pwm, mppt with v63 flags + PCB_NECK_WALLED=scoped (arm on) or 0 (off); DRC + autopsy.
usage: e413_job.py [--arms on,off] [--out runs/builder/e413]  (reuses router/e231_job.one with BOARDS extended)"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "router"))
import e231_job as J
J.BOARDS["mppt"] = "mppt-2420-hc_mppt-2420-hc"
import os
_orig = os.environ.copy
a = sys.argv[1:]
arms = a[a.index("--arms") + 1].split(",") if "--arms" in a else ["on"]
out = Path(a[a.index("--out") + 1]) if "--out" in a else ROOT / "runs/builder/e413"
from concurrent.futures import ThreadPoolExecutor
src = Path(J.__file__).read_text().replace('"1" if arm == "on" else "0"', '"scoped" if arm == "on" else "0"').replace(
    'min(14400.0, max(600.0, 6.0 * budget.for_board("dev-v2-rs2", bid)["required"]))', "420.0")
ns = {"__name__": "e231x", "__file__": J.__file__}
exec(compile(src, J.__file__, "exec"), ns)
ns["BOARDS"]["mppt"] = "mppt-2420-hc_mppt-2420-hc"
todo = [(w, arm) for w in ns["BOARDS"] for arm in arms]
res = []
with ThreadPoolExecutor(len(todo)) as ex:
    for r in ex.map(lambda t: ns["one"](*t, out), todo):
        res.append(r); print(json.dumps(r), flush=True)
(out / "summary.json").write_text(json.dumps(res, indent=1))
