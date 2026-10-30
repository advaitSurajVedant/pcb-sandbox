"""E229 step 5: copy-DRC of H and Z (new vs the plain input), prints one JSON line. Run: python3 scripts/e229_split_check.py"""
import ast
import collections
import json
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parents[1]
ast.parse((R / "router/e229_job.py").read_text())
for k in "HZ":
    d = R / f"runs/builder/e229s/{k}"
    (d / "tmp_in.kicad_pcb").unlink(missing_ok=True)
    if k == "H":
        subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                        str(d / "drc_copy.json"), str(d / "input.kicad_pcb")], capture_output=True, timeout=500)
    j = json.load(open(d / "drc_copy.json"))
    b = json.load(open(R / "runs/builder/e229/drc_base.json"))
    c = collections.Counter(v["type"] for v in j["violations"])
    new = {t: c[t] - b.get(t, 0) for t in c if c[t] - b.get(t, 0)}
    (d / "drc_new.json").write_text(json.dumps(new))
    print(k, new)
