"""E085 step 1: collect rows.jsonl + the stored run's DRC errors into runs/builder/e085/s1.json."""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

rows = {}
for line in open("runs/builder/e085/rows.jsonl"):
    r = json.loads(line)
    rows[(r["board"], r["run"])] = r
out = []
for (b, run), r in sorted(rows.items()):
    base = "runs/eval/fr-keepout@v34-e9-%s/dev-v2-rs/%s/s0/" % (run, b)
    tmp = tempfile.mkdtemp(dir=os.environ.get("TMPDIR"))
    for f in Path("eval/suites/rs/dev-v2-rs", b).glob("input.*"):
        shutil.copy(f, tmp)
    for f in ("input.kicad_pcb", "routed.kicad_pcb", "routed.kicad_pro", "routed.kicad_dru"):
        if os.path.exists(base + f):
            shutil.copy(base + f, tmp)
    o = metrics.tiers(tmp + "/input.kicad_pcb", tmp + "/routed.kicad_pcb")
    r["stored_drc_errors"] = o.get("T3_drc_errors")
    r["stored_shorts"] = o.get("T1_shorts")
    r["stored_error_types"] = (o.get("detail") or {}).get("error_types")
    r["clean"] = bool(r["opens_after"] == 0 and r["shorts"] == 0 and r["drc_errors"] == 0)
    out.append(r)
json.dump({"rows": out, "note": "stored Router v40; arm path; informational"}, open("runs/builder/e085/s1.json", "w"), indent=1, default=str)
for r in out:
    print(r["board"][9:28], r["opens_before"], r["opens_after"], "drc", r["stored_drc_errors"], "->", r["drc_errors"], "clean", r["clean"])
