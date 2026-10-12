"""placement-v6 diagnostic: netless copper-layer items the placer sees on a place-v2 board.
usage: python scripts/pv6_items.py BOARD"""
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import pcb_ops  # noqa: E402

pl = R / f"runs/eval/placement-v4-place-v2-e7-r2/place-v2/{sys.argv[1]}/place"
d = pcb_ops.dump(pl / "input.kicad_pcb", pl / "fixed.json", netless=True)
print("board items", len(d["nlb"]), d["nlb"][:6])
for p in d["parts"]:
    its = p.get("nlc") or [t for v in p.get("var", []) for t in v.get("nlc", [])[:0]] or (p["var"][0].get("nlc") if "var" in p else [])
    if its:
        print(p["ref"], "free" if p["free"] else "fixed", len(its), [[round(x, 1) for x in t] for t in its[:3]])
