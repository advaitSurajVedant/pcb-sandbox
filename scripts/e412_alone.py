"""E412: on NunchukRF lift every net, lay +BATT/NRF_CSN/NRF_SCK each alone (whole-board box), log stop; read designer copper.
usage: /usr/bin/python3 scripts/e412_alone.py -> runs/builder/e412/s1.json"""
import json, sys, math, re
from collections import deque
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "tools"))
import section_route3 as R3  # noqa: E402
from router.bundle_finish import finish as F  # noqa: E402
from router.learn.viaspot import maze_finisher as MF  # noqa: E402
import pcbnew  # noqa: E402

NETS = ["+BATT", "NRF_CSN", "NRF_SCK"]
name, rd, d, bundles, clear, wins = R3.prep("Nunchuk")
w = ROOT / "runs/builder/e406/Nunchuk/w1_t300"
lifted = w / "lifted.kicad_pcb"
inp = rd / "input.kicad_pcb"
OUT = ROOT / "runs/builder/e412"
OUT.mkdir(parents=True, exist_ok=True)
START = OUT / "empty.kicad_pcb"
bd = pcbnew.LoadBoard(str(lifted))
n0 = 0
for t in list(bd.GetTracks()):
    bd.RemoveNative(t)
    n0 += 1
pcbnew.SaveBoard(str(START), bd)
F._sidecars(lifted, START)
Fn = MF.Finisher(str(START), str(inp))
r = Fn.A.autopsy(str(START), str(inp))
mm = pcbnew.ToMM
pads = [(mm(p.GetPosition().x), mm(p.GetPosition().y), p.GetNetname()) for p in bd.GetPads()]
MINW = mm(bd.GetDesignSettings().m_TrackMinWidth) + 0.0001
rows = []
for o in r["list"]:
    if o["net"] not in NETS:
        continue
    k = Fn.idx.get(o["net"])
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"])
    pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    row = {"net": o["net"], "a": o["a"], "b": o["b"], "len": round(o["length"], 2), "width": o["width"]}
    wd = round(max(o["width"], MINW), 4)
    gr = Fn.grid(wd)
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    row["start_cells"], row["goal_cells"] = len(sa), len(sb)
    ok = [((gr.full[L] == 0) | (gr.full[L] == k)).tolist() for L in range(Fn.nl)]
    vok = ((gr.vfull == 0) | (gr.vfull == k)).tolist()
    row["grid"] = [gr.H, gr.W, gr.g]
    st, gl = set(sa), set(sb)
    path = MF.astar(ok, vok, Fn.nl, st, gl, MF.VIA_COST) if st and gl else None
    if path:
        res = Fn._convert(gr, path, 0, 0, pa, pb, wd)
        row["laid"] = bool(res)
        row["vias"] = len(res["vias"]) if res else None
        row["stop"] = "ok" if res else "convert failed"
    else:
        row["laid"] = False
        row["vias"] = None
        if not st or not gl:
            row["stop"] = "no start cells" if not st else "no goal cells"
        else:
            H, W = gr.H, gr.W
            seen = set(st)
            dq = deque(st)
            while dq:
                L, y, x = dq.popleft()
                for y2, x2 in ((y+1, x), (y-1, x), (y, x+1), (y, x-1), (y+1, x+1), (y-1, x-1), (y+1, x-1), (y-1, x+1)):
                    if 0 <= y2 < H and 0 <= x2 < W and (L, y2, x2) not in seen and ok[L][y2][x2]:
                        seen.add((L, y2, x2))
                        dq.append((L, y2, x2))
                if vok[y][x]:
                    for L2 in range(Fn.nl):
                        if L2 != L and (L2, y, x) not in seen and ok[L2][y][x]:
                            seen.add((L2, y, x))
                            dq.append((L2, y, x))
            gx = sum(c[2] for c in gl) / len(gl)
            gy = sum(c[1] for c in gl) / len(gl)
            best = min(seen, key=lambda c: (c[2] - gx) ** 2 + (c[1] - gy) ** 2)
            bx, by = gr.x0 + best[2] * gr.g, gr.y0 + best[1] * gr.g
            row["reached_cells"] = len(seen)
            row["stop_xy"] = [round(bx, 3), round(by, 3)]
            row["stop_to_goal_pad_mm"] = round(math.hypot(bx - o["b"][0], by - o["b"][1]), 3)
            row["stop_to_nearest_pad_mm"] = round(min(math.hypot(bx - px, by - py) for px, py, _ in pads), 3)
            row["stop_to_nearest_other_pad_mm"] = round(min(math.hypot(bx - px, by - py) for px, py, n in pads if n != o["net"]), 3)
            row["stop"] = "no path: flood from start exhausted"
    rows.append(row)

names = d["nets"]


def inside(x, y, wn):
    return wn[0] <= x <= wn[2] and wn[1] <= y <= wn[3]


des = []
for n in NETS:
    i = names.index(n)
    tr = [t for t in d["tracks"] if t[6] == i]
    vi = [v for v in d["vias"] if v[4] == i]
    L = sum(math.hypot(t[2] - t[0], t[3] - t[1]) for t in tr)
    cross = []
    for wi_, wn in enumerate(wins[:3]):
        cross.append({"w": wi_, "seg_ends_in": sum(1 for t in tr if inside(t[0], t[1], wn) or inside(t[2], t[3], wn)),
                      "vias_in": sum(1 for v in vi if inside(v[0], v[1], wn))})
    des.append({"net": n, "tracks": len(tr), "length_mm": round(L, 2), "layers": sorted({t[5] for t in tr}),
                "vias": len(vi), "squares": cross})
json.dump({"removed_tracks": n0, "rows": rows, "designer": des}, open(OUT / "s1.json", "w"), indent=1)
print(json.dumps(rows)[:1800])
print(json.dumps(des)[:1200])
