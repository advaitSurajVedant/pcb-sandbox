"""E225: v40 baseline per chosen board with the same DRC/autopsy/bundles calls as e225_job.py -> runs/builder/e225/<b>/base.json"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVR = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"
for short in sys.argv[1:]:
    bid = "pcbench__" + short
    W = ROOT / "runs/builder/e225" / bid
    B = W / "base"
    B.mkdir(parents=True, exist_ok=True)
    routed = EVR / bid / "s0/routed.kicad_pcb"
    plain = W / "plain_input.kicad_pcb"
    subprocess.run([str(ROOT / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-error", "--output",
                    str(B / "drc.json"), str(routed)], cwd=ROOT, capture_output=True, timeout=900)
    dj = json.load(open(B / "drc.json"))
    types = {}
    for v in dj.get("violations", []):
        types[v["type"]] = types.get(v["type"], 0) + 1
    bj = json.load(open(ROOT / "runs/builder/e225/survey" / bid / "bundles.json"))
    r = dict(board=bid, drc_viol=len(dj.get("violations", [])), types=types,
             unconnected=len(dj.get("unconnected_items", [])),
             **{k: bj[k] for k in ("bundles", "ours_mm", "designer_mm", "kept_mm", "score", "ours_vias",
                                   "ours_vias_grouped", "designer_vias") if k in bj})
    (B / "base.json").write_text(json.dumps(r))
    print(json.dumps(r)[:300])
