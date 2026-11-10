"""E498 s2: kicad-cli DRC (errors) on the seeded boards D, R and the unseeded input; prints type counts and the
number of NEW errors by type (seed minus base). Writes runs/builder/e498/plan/drc_summary.json. Run with python3."""
import json, subprocess, shutil, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "runs/builder/e498/plan"
SRC = ROOT / "runs/eval/fr-keepout@v65-e14-c3/dev-v2-rs2/pcbench__kitspace_120-channel-test-board/s0"
shutil.copy(SRC / "input.kicad_pcb", P / "base.kicad_pcb")
for ext in (".kicad_pro", ".kicad_dru"):
    if (SRC / ("input" + ext)).exists():
        for n in ("base", "D_seed", "R_seed"):
            shutil.copy(SRC / ("input" + ext), P / (n + ext))
out = {}
for n in ("base", "D_seed", "R_seed"):
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "-o", str(P / ("drc_%s.json" % n)), str(P / (n + ".kicad_pcb"))], capture_output=True)
    d = json.load(open(P / ("drc_%s.json" % n)))
    out[n] = dict(collections.Counter(v["type"] for v in d["violations"]))
    out[n + "_unconnected"] = len(d.get("unconnected_items", []))
for n in ("D_seed", "R_seed"):
    out[n + "_new"] = {k: v - out["base"].get(k, 0) for k, v in out[n].items() if v != out["base"].get(k, 0)}
json.dump(out, open(P / "drc_summary.json", "w"), indent=1)
print(json.dumps(out))
