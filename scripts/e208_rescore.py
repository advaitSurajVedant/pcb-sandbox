"""Re-score routed boards of an e208 arm dir set: e208_rescore.py <suffix e.g. c1> -> arms_fixed-<suffix>.json"""
import json, sys, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics
out = []
for w in sorted((ROOT / "runs/builder/e208").glob("*-" + sys.argv[1])):
    for e in (".kicad_pro", ".kicad_dru"):
        if (w / ("input" + e)).exists():
            shutil.copyfile(w / ("input" + e), w / ("routed" + e))
    d = drc.run(w / "routed.kicad_pcb", rules_from=w / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
    t = {}
    for v in d["report"].get("violations", []):
        t[v.get("type")] = t.get(v.get("type"), 0) + 1
    out.append({"board": w.name, "shorts": d["shorts"], "opens": d["unconnected"], "errors": d["errors"], "types": t})
    print(out[-1])
(ROOT / ("runs/builder/e208/arms_fixed-" + sys.argv[1] + ".json")).write_text(json.dumps(out, indent=1))
