"""E414: on E411 output w<wi>, lift other nets' copper (control: all; arms: one net), lay the 3 nets, whole board, cap lifted.
usage: python3 scripts/e414_lift.py <wi> -> runs/builder/e414/w<wi>.json. Scratch only."""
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
import numpy as np
from collections import Counter
from scipy import ndimage
BASE, inp = g["START"], g["inp"]
pcbnew, MF, F, A = g["pcbnew"], g["MF"], g["F"], g["A"]
NETS = {"+BATT", "NRF_CSN", "NRF_SCK"}
D = ROOT / "runs/builder/e414"
D.mkdir(parents=True, exist_ok=True)
MF.MAX_EXPAND = 10 ** 9
_e = g["edge"]
WH = [min(min(e[0], e[2]) for e in _e), min(min(e[1], e[3]) for e in _e),
      max(max(e[0], e[2]) for e in _e), max(max(e[1], e[3]) for e in _e)]
g["BOX"][:] = WH


def make(arm, lift):
    dst = D / ("w%d_%s.kicad_pcb" % (wi, arm))
    bd = pcbnew.LoadBoard(str(BASE))
    n = 0
    for t in list(bd.GetTracks()):
        nm = t.GetNetname()
        if nm in NETS:
            continue
        if lift is None or nm in lift:
            bd.RemoveNative(t)
            n += 1
    pcbnew.SaveBoard(str(dst), bd)
    F._sidecars(BASE, dst)
    return dst, n


def border(Fn, o):
    """flood from start (4-connected, ok cells of net k), return border counts per net and layer, by net name."""
    k = Fn.idx.get(o["net"])
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"])
    pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    gr = Fn.grid(round(max(o["width"], Fn.lay.__globals__["MINW"]), 4))
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    inv = {v: n for n, v in Fn.idx.items()}
    ok = [(gr.full[L] == 0) | (gr.full[L] == k) for L in range(Fn.nl)]
    vok = (gr.vfull == 0) | (gr.vfull == k)
    seen = np.zeros((Fn.nl,) + ok[0].shape, bool)
    for L, y, x in sa:
        seen[L, y, x] = True
    st = ndimage.generate_binary_structure(2, 1)
    for _ in range(3000):
        prev = int(seen.sum())
        for L in range(Fn.nl):
            seen[L] |= ndimage.binary_dilation(seen[L], structure=st, iterations=-1, mask=ok[L])
        sw = seen.any(axis=0) & vok
        for L in range(Fn.nl):
            seen[L] |= sw & ok[L]
        if int(seen.sum()) == prev:
            break
    c = Counter()
    for L in range(Fn.nl):
        bd = ndimage.binary_dilation(seen[L], structure=st) & ~seen[L]
        for v, m in Counter(int(v) for v in gr.full[L][bd]).items():
            c[inv.get(v, v) if v not in (0, -1) else ("free" if v == 0 else -1)] += m
    own = {n: c.get(n, 0) for n in NETS}
    return {"reached": int(seen.sum()), "goal_reached": any(bool(seen[L, y, x]) for L, y, x in sb),
            "own3_border": own, "top": [(str(a), b) for a, b in c.most_common(4)]}


arms = [("ctl", None)] + [(n, {n}) for n in ("GND", "VCC", "CHUK_P1_C", "CHUK_P_GND", "RESET")]
out = {"sq": wi, "arms": {}}
for arm, lift in arms:
    dst, n = make(arm, lift)
    Fn = g["Fin"](str(dst), str(inp))
    r0 = A.autopsy(str(dst), str(inp))
    todo = [o for o in r0["list"] if o["net"] in NETS]
    rows = []
    for o in sorted(todo, key=lambda o: -o["length"]):
        res = Fn.lay(o)
        row = {"net": o["net"], "a": o["a"], "b": o["b"], "found": bool(res)}
        if res:
            row["vias"] = len(res["vias"])
        elif arm == "ctl" or True:
            row["border"] = border(Fn, o)
        rows.append(row)
    out["arms"][arm] = {"lifted_items": n, "rows": rows}
    print(arm, wi, n, [(r["net"], r["found"]) for r in rows], flush=True)
    json.dump(out, open(D / ("w%d.json" % wi), "w"), indent=1)
    if arm == "ctl" and sum(r["found"] for r in rows) < len(rows):
        print("control < all; stopping arms", flush=True)
        break
