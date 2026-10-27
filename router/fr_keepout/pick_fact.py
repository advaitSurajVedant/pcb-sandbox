"""E159: the one board-fact function shared by the router's pick and the check table. Reads the raw input with pcbnew
(/usr/bin/python3), so KiCad 5 and 9 files give the same numbers (tools/autopsy.parse_board read only 72 of PSLab's 479 pads
on its KiCad 5 file, hence E155's 162.8). conn = sum(distinct pads - 1) per net; area = Edge.Cuts bbox in mm2."""
import json
import subprocess
import sys

THRESHOLD = 16.0   # mm2 per connection
MIN_CONN = 150     # size floor: fewer connections stay on Router v40 (fixed in runs/builder/e159/s1.json)

_SCRIPT = r'''
import json, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
nets = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        n = p.GetNetname()
        if n:
            nets.setdefault(n, set()).add((fp.GetReference(), p.GetNumber()))
conn = sum(len(v) - 1 for v in nets.values() if len(v) > 1)
bb = b.GetBoardEdgesBoundingBox()
w, h = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
print(json.dumps({"conn": conn, "area_mm2": w * h, "layers": b.GetCopperLayerCount()}))
'''


def facts(inp) -> dict:
    r = subprocess.run(["/usr/bin/python3", "-c", _SCRIPT, str(inp)], capture_output=True, text=True, timeout=120)
    d = json.loads(r.stdout.strip().splitlines()[-1])
    d["area_per_conn"] = d["area_mm2"] / max(d["conn"], 1)
    return d


def is_plan_board(inp) -> bool:
    d = facts(inp)
    return d["area_per_conn"] <= THRESHOLD and d["conn"] >= MIN_CONN


if __name__ == "__main__":
    print(json.dumps(facts(sys.argv[1])))
