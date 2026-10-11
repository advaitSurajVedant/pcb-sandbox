"""pcb-ll1p: list 3 first-pass track-vs-pad mask bridges of a G route with the DRC's description. usage: BOARD"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import drc, metrics  # noqa: E402

d = ROOT / "runs/builder/fr-clearance-trial/dev-v2" / sys.argv[1] / "G1"
o = d / "firstpass/out.kicad_pcb"
r = drc.run(o, rules_from=d / "fr-work/input.kicad_pcb", severity_overrides=metrics.POLICY, return_report=True)
n = 0
for v in r["report"].get("violations") or []:
    if v.get("type") == "solder_mask_bridge" and v.get("severity") == "error":
        ds = [(i.get("description") or "") for i in v.get("items") or []]
        if any("track" in x.lower() for x in ds):
            n += 1
            if n <= 3:
                print(json.dumps([v.get("description"), ds, v.get("pos") or v.get("items")[0].get("pos")])[:420])
print("total", n)
