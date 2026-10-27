import sys, json
from collections import Counter
sys.path.insert(0, ".")
from pathlib import Path
from eval import drc, metrics
o = Path("runs/builder/e175/fixed")
import shutil
# re-import without legalize: reuse before-state by re-running import
from eval import kicad_py
S = Path("runs/e143/e161/pcbench__kitspace_120-channel-test-board/e161-plan/fr-work")
rt = o / "pre.kicad_pcb"
kicad_py.run("import-ses", S / "board.kicad_pcb", o / "board.ses", rt)
for e in (".kicad_pro", ".kicad_dru"):
    if (o / ("input" + e)).exists(): shutil.copy(o / ("input" + e), o / ("pre" + e))
r = drc.run(rt, rules_from=o / "input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
c = Counter(); d = []
for v in r["report"]["violations"]:
    if v["severity"] == "error":
        c[tuple(sorted(i["description"].split()[0] for i in v["items"]))] += 1
        d.append(v["description"])
print(dict(c)); print(Counter(d).most_common(3))
