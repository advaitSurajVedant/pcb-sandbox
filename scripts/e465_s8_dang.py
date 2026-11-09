import sys, collections
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from eval import drc, metrics
W = R / "runs/builder/e465/s7/work/e465"
r = drc.run(R / "runs/builder/e465/s8/locked.kicad_pcb", rules_from=W / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
c = collections.Counter()
for v in r["report"]["violations"]:
    if v["type"] == "track_dangling":
        for i in v["items"]:
            p = i.get("pos") or {}
            c[(round(p.get("x", 0), 1), round(p.get("y", 0), 1))] += 1
print(len(c), list(c.items())[:12])
print(r["report"]["violations"][0]["items"][0].get("description"))
