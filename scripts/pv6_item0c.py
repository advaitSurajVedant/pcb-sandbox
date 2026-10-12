"""placement-v6 item 0(c): the human-placed place-v1 boards' KiCad DRC entries with a netless copper item vs v4's.
usage: python scripts/pv6_item0c.py  -> runs/builder/placement-v6/item0c.json (+ 5-line print)"""
import json
import subprocess
from collections import Counter
from pathlib import Path

R = Path(__file__).resolve().parent.parent
D = R / "runs/builder/placement-v6"
V4 = R / "runs/eval/placement-v4-place-v1-p1-e7/place-v1"
res = {}
for b in ("74Logic_SA_ADC_SA-ADC", "motor-3xdrv8833-hw_ver1", "rgb-led_rgb-led-v2", "PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V"):
    ref = R / "data/boards/placement" / b / "reference.kicad_pcb"
    out = D / f"human_{b}.json"
    subprocess.run([str(R / "tools/kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all",
                    "--schematic-parity" if False else "--units", "mm", "-o", str(out), str(ref)],
                   capture_output=True, text=True, timeout=300)

    def cnt(p):
        v = json.loads(Path(p).read_text()).get("violations", [])
        return dict(Counter(x["type"] for x in v if x["type"] not in ("lib_footprint_issues", "silk_over_copper",
                                                                       "silk_overlap", "silk_edge_clearance")
                            and any("<no net>" in i.get("description", "") for i in x.get("items", []))))
    res[b] = {"human": cnt(out), "v4": cnt(V4 / b / "p0_drc.json")}
(D / "item0c.json").write_text(json.dumps(res, indent=1))
for b, v in res.items():
    print(b[:28], v)
