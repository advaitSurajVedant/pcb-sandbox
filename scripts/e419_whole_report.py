import json
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "runs/builder/e419"
lines = []
for w in range(3):
    d = json.load(open(D / ("whole_w%d.json" % w)))
    lines.append("w%d untouched opens %s kicad_missing %s" % (w, d["untouched_opens"], d["untouched_kicad_missing"]))
    for s in d["steps"]:
        lines.append("  %s closed=%s opens_after=%s set=%s drc=%s km=%s s=%s rungs=%s delta=%s err=%s" % (
            s["net"], s.get("closed"), s.get("opens_after"), s.get("set_size"), s.get("new_drc"), s.get("kicad_missing"),
            s.get("wall_s"), [(r.get("set"), r.get("stuck"), r.get("back"), r.get("blocker")) for r in s.get("rungs", [])],
            s.get("opens_by_net_delta"), s.get("error")))
(D / "whole_table.txt").write_text("\n".join(lines))
print("\n".join(lines))
