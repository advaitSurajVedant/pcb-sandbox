"""Build the canaries and controls (eval/canaries/make.py), score each with eval.metrics, check expectations.

Prints one JSON line {evaluator, total, flagged, missed, controls, false_positives, runtime_s}; per-case results
go to <out>/results.jsonl. Exit code 0 only if every canary is flagged for its expected reason(s) and no control
raises any flag. CLI: python3 -m eval.run_canaries [out_dir] (default runs/canaries).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from eval import metrics
from eval.canaries import make


def run(out_dir) -> dict:
    t0 = time.monotonic()
    out = Path(out_dir)
    cases = make.build(out)
    missed, fps, flagged = [], [], 0
    with open(out / "results.jsonl", "w") as f:
        for c in cases:
            r = metrics.tiers(c["input"], c["routed"], reference=c["reference"])
            got = set(r["flags"])
            if c["kind"] == "canary":
                types = set(r["detail"].get("error_types") or {})
                ok = set(c["expect"]) <= got and set(c.get("expect_types") or []) <= types
                flagged += ok
                if not ok:
                    missed.append({"name": c["name"], "expect": c["expect"], "got": sorted(got),
                                   "expect_types": c.get("expect_types") or [], "got_types": sorted(types)})
            elif got:
                fps.append({"name": c["name"], "got": sorted(got)})
            f.write(json.dumps({"case": c, "result": r}) + "\n")
    total = sum(c["kind"] == "canary" for c in cases)
    return {"evaluator": metrics.EVALUATOR, "total": total, "flagged": flagged, "missed": missed,
            "controls": sum(c["kind"] == "control" for c in cases), "false_positives": fps,
            "runtime_s": round(time.monotonic() - t0, 1)}


if __name__ == "__main__":
    res = run(sys.argv[1] if len(sys.argv) > 1 else make.ROOT / "runs" / "canaries")
    print(json.dumps(res))
    sys.exit(0 if res["flagged"] == res["total"] and not res["false_positives"] else 1)
