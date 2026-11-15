"""E554 s1: DRC on stages/01-import with input rules; table of conflict violations (actual v required gap).
usage: e554_drc.py <s0 dir> <tag>"""
import collections
import json
import os
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402

D = pathlib.Path(sys.argv[1])
tag = sys.argv[2]
w = pathlib.Path(os.environ.get("TMPDIR", "/tmp")) / f"e554_{tag}"
shutil.rmtree(w, ignore_errors=True)
w.mkdir(parents=True)
shutil.copyfile(D / "stages/01-import.kicad_pcb", w / "01-import.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    shutil.copyfile(D / f"input{ext}", w / f"01-import{ext}")
    shutil.copyfile(D / f"input{ext}", w / f"input{ext}")
shutil.copyfile(D / "input.kicad_pcb", w / "input.kicad_pcb")
r = drc.run(w / "01-import.kicad_pcb", rules_from=w / "input.kicad_pcb",
            severity_overrides=metrics.POLICY, return_report=True)
rep = r["report"]
out = []
for v in rep.get("violations", []):
    d = v.get("description", "")
    req = re.search(r"min ([\d.]+) ?mm", d)
    act = re.search(r"actual ([\d.]+) ?mm", d)
    out.append({"type": v.get("type"), "req": req and float(req.group(1)), "act": act and float(act.group(1)),
                "items": [i.get("description") for i in v.get("items", [])], "pos": [i.get("pos") for i in v.get("items", [])], "uuid": [i.get("uuid") for i in v.get("items", [])], "desc": d})
json.dump(out, open(ROOT / f"runs/builder/e554/drc_{tag}.json", "w"), indent=1)
print(dict(collections.Counter(o["type"] for o in out)))
print(collections.Counter((o["req"], o["act"]) for o in out if o["type"] == "clearance").most_common(12))
