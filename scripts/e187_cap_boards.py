"""E187: dev-v2 boards of the e14 run 1 whose fallback tried >= 60 connections (only those can change)."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2"
out = {}
for d in sorted(RUN.glob("pcbench__*")):
    log = d / "s0/candidate.log"
    if not log.exists():
        continue
    for ln in log.read_text().splitlines():
        if ln.startswith("{") and '"fallback"' in ln:
            try:
                fb = json.loads(ln).get("fallback") or {}
            except Exception:
                continue
            if fb.get("tried", 0) >= 60:
                out[d.name] = {"tried": fb["tried"], "added": fb.get("added"), "before": fb.get("before"),
                               "after": fb.get("after"), "end_left_s": fb.get("end_left_s"),
                               "stopped": fb.get("stopped")}
(ROOT / "runs/e187/cap_boards.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
