"""Why 37 are not found alone: search cap, or no path? Retry with a larger cap and smaller via cost; also check pad cells."""
import json, sys, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import router.learn.viaspot.maze_finisher as MF  # noqa: E402

nv = json.load(open("runs/builder/e251/parta.json"))["never_list"]
d = json.load(open(MF.AUT))
byk = {(o["net"], tuple(o["a"]), tuple(o["b"])): o for o in d["list"]}
F = MF.Finisher(MF.EV / "routed.kicad_pcb", MF.EV / "fr-work/input.kicad_pcb")
print("lens", sorted(round(x["len"]) for x in nv))
nocell, found_cap, nopath = [], [], []
MF.MAX_EXPAND = 3000000
MF.MARGINS = (8.0, 20.0, 40.0)
for x in nv:
    o = byk[(x["net"], tuple(x["a"]), tuple(x["b"]))]
    k = F.idx[o["net"]]
    pa = F.A._pad_at(F.pads_of.get(k, ()), *o["a"])
    pb = F.A._pad_at(F.pads_of.get(k, ()), *o["b"])
    gr = F.grid(round(o["width"], 3))
    ca = F._cells(gr, pa, k) if pa else set()
    cb = F._cells(gr, pb, k) if pb else set()
    if not ca or not cb:
        nocell.append((o["net"], o["a"] if not ca else o["b"], o["width"]))
        continue
    r = F.lay(o)
    (found_cap if r else nopath).append(o["net"])
print("no start/goal cell (pad boxed in by clearance at this width):", len(nocell), nocell[:3])
print("found with 3M cap/40mm margin:", len(found_cap), " still none:", len(nopath))
import collections
print("widths of never-alone", collections.Counter(x["w"] for x in nv))
thin = 0
for x in nv:
    if x["net"] not in nopath:
        continue
    o = dict(byk[(x["net"], tuple(x["a"]), tuple(x["b"]))])
    o["width"] = 0.2
    if F.lay(o):
        thin += 1
print("of the 20 still none, found at 0.2 mm width:", thin)
