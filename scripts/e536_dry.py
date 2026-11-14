"""E536 dry run (print only): stage deadlines, plain v70 vs PCB_CEIL_SPLIT=1, from v70 Aleste's measured stage lengths."""
import json
import sys

sys.path.insert(0, ".")
from eval.baselines import freerouting as fr
from router.fr_keepout import ceil_split as c

B = 9872.0
base_job = fr.plan(B, 0.0)[1]
FR_EXTRA = 6712 - base_job   # setup before FR in v70 (job_timeout_s was 6712 at the real elapsed)
rows = {}
for arm in ("plain", "split"):
    on = arm == "split"
    job = c.fr_job_s(B, 6712) if on else 6712
    t = 0.0
    setup = 6712 - base_job
    t += 140.0                      # setup before FR (informational)
    fr_end = t + job
    legal = fr_end + 70.0           # legalize etc.
    rr = 0.0 if on else 531.0
    fb = 977.0
    pour_dl = B - 3 - (c.e190_reserve_s(B, 6712) if on else 595.0)
    pour_start = legal + rr + fb
    rows[arm] = {"fr_job_s": job, "fr_end": round(fr_end), "reroute_s": rr, "fallback_s": fb,
                 "pour_start": round(pour_start), "pour_deadline": round(pour_dl),
                 "e190_s": round(B - 3 - pour_dl), "env": {"PCB_CEIL_SPLIT": "1"} if on else {}}
print(json.dumps(rows))
