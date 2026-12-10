"""E614 step 3 part 3: own path back. Same harness (keeppins, classban) but the net's stored wires stay in as type route.
uv run python scripts/e614_s3_own.py   -> rows in runs/e614/own_<board>.jsonl (resumable, serial)"""
from __future__ import annotations

import json
import re
import sys
import time

sys.argv += ["--keeppins", "--classban", "--own"]
import e614_relay as R  # noqa: E402

E, OUT = R.E, R.OUT
SHORT = {"P8000": "P8000_WDC", "srambo": "srambo_1", "tiny-8088": "tiny-8088"}
JOB = 30
T_END = time.time() + 520

for sub in SHORT:
    rows = [json.loads(l) for l in (OUT / f"rows_{sub}.jsonl").open()]
    own_p = OUT / f"own_{sub}.jsonl"
    done = {json.loads(l)["net"] for l in own_p.open()} if own_p.exists() else set()
    for name, r, i, d in E.boards():
        if sub not in name:
            continue
        for row in rows:
            n = row["net"]
            if n in done or time.time() > T_END:
                continue
            w = OUT / "work_own" / (sub + "_" + re.sub(r"\W", "_", n))
            try:
                res = R.relay_net(r, i, n, w, JOB)
            except Exception as ex:  # noqa: BLE001
                res = {"net": n, "error": repr(ex)[:200]}
            res["step1_found"] = row["found"]
            res["kind"] = row.get("kind")
            with own_p.open("a") as f:
                f.write(json.dumps(res) + "\n")
        break
print("done")
