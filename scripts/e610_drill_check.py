"""E610: does fix_via_drill clear bobc's 47 drill_out_of_range errors on the stored v75 board?"""
import pathlib
import sys
from collections import Counter
R = pathlib.Path("/home/advait/pcb-sandbox")
sys.path.insert(0, str(R))
sys.path.insert(0, str(R / "scripts"))
from router.e610_fanout_pick import fix_via_drill
from e607_drc import run

src = R / "runs/e579/dev/bobc_r1_v75/routed.kicad_pcb"
inp = [l for l in open(R / "runs/e579/dev/dev_rows.jsonl") if '"bobc"' in l or "__bobc" in l][0]
import json
inp = json.loads(inp)["input"]
out = R / "runs/e610/bobc_r1_v75_drillfix.kicad_pcb"
t, n = fix_via_drill(src.read_text(), 0.3048)
out.write_text(t)
r = run(str(out), inp, "bobc_r1_v75_drillfix")
e = [x for x in r.get("violations", []) if x.get("severity") == "error"]
print("vias fixed", n, "errors", len(e), dict(Counter(x["type"] for x in e)))
