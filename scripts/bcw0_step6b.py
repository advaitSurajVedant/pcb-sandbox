"""pcb-bcw0 step 6 part B probe: repeatedly delete the dangling own items the scorer's DRC names, re-score.
Builder numbers, informational."""
import json
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, "/home/advait/pcb-sandbox")
os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
from eval import drc, geom, metrics, sexpr  # noqa: E402

d = Path("/home/advait/pcb-sandbox/runs/builder/pcb-bcw0/step6")
for ext in (".kicad_dru", ".kicad_pro"):
    shutil.copy(d / ("input" + ext), d / ("fixed" + ext))
inp = sexpr.parse_file(d / "input.kicad_pcb")
in_uuids = {u for c in geom.copper(inp) if (u := geom.uuid_of(c))}
shutil.copy(d / "base.kicad_pcb", d / "fixed.kicad_pcb")
rounds, deleted, input_named = [], 0, 0
for i in range(15):
    rep = drc.run(d / "fixed.kicad_pcb", rules_from=d / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    names = set()
    for v in rep["report"]["violations"]:
        if v["type"] in ("track_dangling", "via_dangling"):
            names |= {it["uuid"] for it in v["items"]}
    kill = {n for n in names if n not in in_uuids}
    input_named += len(names - kill)
    rounds.append({"named": len(names), "own": len(kill)})
    if not kill:
        break
    tree = sexpr.parse_file(d / "fixed.kicad_pcb")
    tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in kill)]
    metrics._write(tree, d / "fixed.kicad_pcb")
    deleted += len(kill)
r = metrics.tiers(d / "input.kicad_pcb", d / "fixed.kicad_pcb")
det = r["detail"]
out = {"rounds": rounds, "deleted": deleted, "input_items_named": input_named, "opens": det.get("unconnected_legal"),
       "errors": r["T3_drc_errors"], "shorts": r["T1_shorts"], "integrity": r["T0_integrity_ok"], "clean": r["clean_pass"],
       "counted": det.get("counted_types"), "err": det.get("error")}
(d.parent / "step6b.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, default=str)[:1500])
