"""Publish a baseline suite run to scoreboard/baselines/<candidate>-<suite_version>.json (PROTOCOL §7).

The status says whether the numbers count: "e1" only if eval/VERSION exists, names the evaluator of the run,
the run's eval commit is clean, and the canary gate ran; otherwise "informational (<reason>)".
CLI: python3 -m eval.baselines.publish runs/eval/<id>/<suite>/summary.json   prints one JSON line
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from eval.suites import build

ROOT = Path(__file__).resolve().parent.parent.parent
OUT = ROOT / "scoreboard" / "baselines"


def status(meta: dict) -> str:
    v = ROOT / "eval" / "VERSION"
    if not v.exists():
        return "informational (no evaluator release: eval/VERSION missing)"
    if not v.read_text().split() or v.read_text().split()[0] != meta.get("evaluator"):
        return "informational (evaluator differs from eval/VERSION)"
    if str(meta.get("eval_commit", "")).endswith("+dirty"):
        return "informational (eval/ had uncommitted changes)"
    if not isinstance(meta.get("canary_gate"), dict) or meta.get("subset"):
        return "informational (canary gate skipped or board subset)"
    return meta["evaluator"]


def publish(summary_path, out_dir=OUT) -> Path:
    s = json.loads(Path(summary_path).read_text())
    m = s["meta"]
    rows = [{k: r[k] for k in ("board", "seed", "status", "runtime_s", "input_sha256", "routed_sha256")}
            | {"tiers": {k: v for k, v in r["tiers"].items() if k != "detail"},
               "detail": r["tiers"].get("detail", {}), "candidate_info": r.get("candidate_info")}
            for r in s["rows"]]
    rep = {"id": f"{m['candidate']}-{m['suite_version']}", "status": status(m),
           "summary_sha256": build.sha256(Path(summary_path)), "meta": m, "aggregate": s["aggregate"], "boards": rows}
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    out = Path(out_dir) / f"{rep['id']}.json"
    out.write_text(json.dumps(rep, indent=1) + "\n")
    return out


if __name__ == "__main__":
    o = publish(sys.argv[1])
    r = json.loads(o.read_text())
    print(json.dumps({"published": str(o.relative_to(ROOT)), "status": r["status"], "aggregate": r["aggregate"]}))
