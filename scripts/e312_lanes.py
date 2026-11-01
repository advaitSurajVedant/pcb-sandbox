"""E312 step 1 (no routing): drop set for the karabas lanes from E308 run B's stage-02 snapshot.
Drop a lane net if it blocks any open at stage 02 (blockers in B_02-import.json) or is itself open there.
Out: runs/builder/e312/lanes_kept.json (kept/dropped nets with reason, mm), gate.json (one group per lane net,
format of e284 gate.json, for --lane-gate), table.json."""
import glob
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/e312"
OUT.mkdir(parents=True, exist_ok=True)
lp = glob.glob(str(ROOT / "runs/builder/e308/B/karabas/**/lanes.json"), recursive=True)
lanes = json.loads(Path(lp[0]).read_text())
imp = json.loads((ROOT / "runs/builder/e310/B_02-import.json").read_text())
sys.path.insert(0, str(ROOT))
from eval import geom, sexpr  # noqa: E402
B = ROOT / "runs/builder/e308/B/karabas"
base = {geom.uuid_of(c) for c in geom.copper(sexpr.parse_file(B / "input.kicad_pcb")) if geom.uuid_of(c)}
t = sexpr.parse_file(B / "stages/01-ribbons.kicad_pcb")
nm = geom.netmap(t)
mm = {}
for c in geom.copper(t):
    if geom.uuid_of(c) and geom.uuid_of(c) not in base:
        n = geom.net_of(c, nm)
        mm[n] = mm.get(n, 0) + geom.length(c)
lane_nets = sorted(mm)
blockers, opens = {}, set()
for o in imp["list"]:
    opens.add(o["net"])
    for b in o.get("blockers") or []:
        blockers.setdefault(b, []).append(o["net"])
kept, dropped = [], {}
for n in lane_nets:
    why = []
    if n in blockers:
        why.append("blocker of %d opens" % len(blockers[n]))
    if n in opens:
        why.append("open")
    if why:
        dropped[n] = ", ".join(why)
    else:
        kept.append(n)
res = {"lane_nets": len(lane_nets), "kept_n": len(kept), "dropped_n": len(dropped), "kept": kept, "dropped": dropped,
       "kept_mm": round(sum(mm[n] for n in kept), 1), "all_mm": round(sum(mm.values()), 1),
       "stop_line_lt8": len(kept) < 8}
(OUT / "lanes_kept.json").write_text(json.dumps(res, indent=1))
(OUT / "gate.json").write_text(json.dumps({"n:" + n: {"weave_mm": 0, "marked": n in kept, "lanes": 1, "nets": [n]}
                                          for n in lane_nets}))
print(json.dumps({k: res[k] for k in ("lane_nets", "kept_n", "dropped_n", "kept_mm", "all_mm", "stop_line_lt8")}))
print("dropped:", json.dumps(dropped)[:900])
