"""Step 2 helper for pcb-2zca: for a board/side print the rule values Freerouting got (board.dsn) beside the
mask/clearance values KiCad's DRC uses (input.kicad_pcb setup, input.kicad_pro). Prints <= 20 lines."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIDES = {"H": "runs/eval/place-v1-reference-v21-e6/place-v1", "P": "runs/eval/placement-v4-place-v1-p1/place-v1"}
side, board = sys.argv[1], sys.argv[2]
w = ROOT / SIDES[side] / board / "fr-work"
pcb = (w / "input.kicad_pcb").read_text(errors="replace")
setup = re.search(r"\(setup\b(.{0,1500})", pcb, re.S)
for k in ("pad_to_mask_clearance", "solder_mask_min_width", "pad_to_paste_clearance"):
    m = re.search(rf"\({k} ([-\d.]+)\)", pcb)
    print("pcb", k, m.group(1) if m else "-")
pro = json.loads((w / "input.kicad_pro").read_text())
ds = pro.get("board", {}).get("design_settings", {})
r = ds.get("rules", {})
print("pro rules", {k: v for k, v in r.items() if "mask" in k or k in ("min_clearance", "min_track_width")})
nc = (pro.get("net_settings") or {}).get("classes") or [{}]
print("pro default class clearance/track", nc[0].get("clearance"), nc[0].get("track_width"))
print("pro mask-bridge severity", (ds.get("rule_severities") or {}).get("solder_mask_bridge"))
dsn = (w / "board.dsn").read_text(errors="replace")
print("dsn resolution", re.findall(r"\(resolution [^)]*\)", dsn)[:1])
rules = re.findall(r"\(rule \(width [\d.]+\)(?: \(clearance [\d.]+(?: \(type \w+\))?\))+\)", dsn)
print("dsn n rule blocks", len(rules))
for x in rules[:1]:
    print("dsn first rule", x[:300])
cl = re.findall(r"\(clearance ([\d.]+)(?: \(type ([^)]*)\))?\)", dsn)
from collections import Counter
print("dsn clearance values", Counter(cl).most_common(8))
fp = re.findall(r"\(pad_to_mask_clearance ([-\d.]+)\)", pcb)
print("footprint-level mask margins n", len(re.findall(r"\(solder_mask_margin ([-\d.]+)\)", pcb)))
