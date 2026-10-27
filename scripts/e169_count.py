"""E169: per board, wires the v40 class-width widen touched (upper bound on necked wires: includes < 10 um ones).
Reads ses_class_widened from candidate.log of the three v40 e13 runs on dev-v2-rs2. Adds to runs/builder/e169/replay.json."""
import json, re
from pathlib import Path
rows = {}
for run in ("c1", "c2", "c3"):
    for log in Path(f"runs/eval/fr-keepout@v40-e13-{run}/dev-v2-rs2").glob("*/s*/candidate.log"):
        m = re.findall(r"ses_class_widened\D{1,5}(\d+)", log.read_text(errors="replace"))
        if m:
            rows.setdefault(log.parts[-3].split("__", 1)[-1], []).append(max(map(int, m)))
touched = {b: max(v) for b, v in rows.items() if max(v) > 0}
p = Path("runs/builder/e169/replay.json")
d = json.loads(p.read_text())
d["v40_class_widened_upper_bound"] = {"boards_with_log": len(rows), "boards_touched": len(touched),
                                      "top": dict(sorted(touched.items(), key=lambda kv: -kv[1])[:12])}
d["raw_sessions_note"] = "stored board.ses files are written after the widen, so only the 6 E168 raw.ses sessions can be counted exactly: ExG 56 wires > 10 um under class width, P8000 0"
p.write_text(json.dumps(d, indent=1))
print(json.dumps(d["v40_class_widened_upper_bound"])[:600])
