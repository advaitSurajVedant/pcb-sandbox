"""E412 s2: on each E411 output board, lay the unlaid +BATT/NRF_CSN/NRF_SCK connections.
Arm A box = E411 box, arm B whole board. usage: python3 scripts/e412_boxarms.py <wi>
-> runs/builder/e412/s2_w<wi>.json. Scratch only."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
wi = int(sys.argv[1])
src = (ROOT / "scripts/e411_section.py").read_text()
pre = src.split("r0 = A.autopsy(str(START)")[0]
old = 'START = OUT / ("lifted2_w%d.kicad_pcb" % wi)\nNCUT = cut_nets(lifted, START, BOX, set(NB))'
assert old in pre
pre = pre.replace(old, 'START = OUT / ("w%d_out.kicad_pcb" % wi)\nNCUT = None')
g = {"__name__": "x", "__file__": str(ROOT / "scripts/e411_section.py")}
sys.argv = ["x", str(wi)]
exec(pre, g)
START, inp = g["START"], g["inp"]
NETS = {"+BATT", "NRF_CSN", "NRF_SCK"}
r0 = g["A"].autopsy(str(START), str(inp))
todo = [o for o in r0["list"] if o["net"] in NETS]
BOX0 = list(g["BOX"])
import numpy as np
from collections import Counter
from scipy import ndimage


def frontier(Fn, o):
    k = Fn.idx.get(o["net"])
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"])
    pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    gr = Fn.grid(round(max(o["width"], type(Fn).lay.__globals__["MINW"]), 4))  # same width key as BoxFinisher.lay
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    inv = {v: n for n, v in Fn.idx.items()}
    res = {"start_cells": len(sa), "goal_cells": len(sb)}
    ok = [(gr.full[L] == 0) | (gr.full[L] == k) for L in range(Fn.nl)]
    vok = (gr.vfull == 0) | (gr.vfull == k)
    seen = np.zeros((Fn.nl,) + ok[0].shape, bool)
    for L, y, x in sa:
        seen[L, y, x] = True
    st = ndimage.generate_binary_structure(2, 1)  # 4-connected = exactly what the A* can reach
    for _ in range(2000):
        prev = int(seen.sum())
        for L in range(Fn.nl):
            seen[L] |= ndimage.binary_dilation(seen[L], structure=st, iterations=-1, mask=ok[L])
        sw = seen.any(axis=0) & vok
        for L in range(Fn.nl):
            seen[L] |= sw & ok[L]
        if int(seen.sum()) == prev:
            break
    res["grid_hw"] = [int(gr.H), int(gr.W)]
    res["cell_box"] = [list(map(int, gr.cell(WH[0], WH[1]))), list(map(int, gr.cell(WH[2], WH[3])))]
    res["start"] = sorted(sa)[:2]
    res["goal"] = sorted(sb)[:2]
    pf = _ast([a.tolist() for a in ok], vok.tolist(), Fn.nl, set(sa), set(sb), 10.0)
    res["astar_full_grid_path"] = None if pf is None else len(pf)
    res["reached_cells"] = int(seen.sum())
    res["goal_reached"] = any(bool(seen[L, y, x]) for L, y, x in sb)
    top = {}
    for L in range(Fn.nl):
        bd = ndimage.binary_dilation(seen[L], structure=st) & ~seen[L]
        c = Counter(int(v) for v in gr.full[L][bd] if v not in (0, k))
        top[L] = [(inv.get(n, n), m) for n, m in c.most_common(3)]
    res["border_top3_by_layer"] = top
    return res


out = {"sq": wi, "box": BOX0, "arms": {}}
_ast = g["MF"].astar
TR = []


def _wrap(*a, **k):
    p = _ast(*a, **k)
    TR.append(None if p is None else len(p))
    return p


g["MF"].astar = _wrap
_e = g["edge"]  # board outline; a box past the grid would shift lay()'s slice offsets, so stay inside it
WH = [min(min(e[0], e[2]) for e in _e), min(min(e[1], e[3]) for e in _e),
      max(max(e[0], e[2]) for e in _e), max(max(e[1], e[3]) for e in _e)]
for arm, box in (("A", BOX0), ("B", WH), ("C", WH)):
    g["MF"].MAX_EXPAND = 10 ** 9 if arm == "C" else 400000
    g["BOX"][:] = box
    Fn = g["Fin"](str(START), str(inp))
    rows = []
    for o in sorted(todo, key=lambda o: -o["length"]):
        res = Fn.lay(o)
        row = {"net": o["net"], "a": o["a"], "b": o["b"], "found": bool(res), "astar_path_cells": TR[-1] if TR else "not called"}
        TR.clear()
        if res:
            row["len"] = round(sum(((s[0] - s[2]) ** 2 + (s[1] - s[3]) ** 2) ** .5 for s in res["segs"]), 2)
            row["vias"] = len(res["vias"])
        if not res and arm == "C":
            row["frontier"] = frontier(Fn, o)
        rows.append(row)
    out["arms"][arm] = rows
json.dump(out, open(ROOT / ("runs/builder/e412/s2_w%d.json" % wi), "w"), indent=1)
print(json.dumps({a: [(r["net"], r["found"]) for r in v] for a, v in out["arms"].items()}))
