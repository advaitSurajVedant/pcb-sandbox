"""E098 dry measure (system python, pcbnew for pad boxes). Reads runs/builder/e098/<board>/w<w>/core.kicad_pcb, writes
runs/builder/e098/dry.json. Per board and w: bus nets laid, our bus copper mm, share on the designer's layer, same-layer
overlap with designer copper of other nets (mm), identical-to-stored-arm3 check for w=0.
D003 (measure only): for each newly open net of E096 arm 3 crossed by core copper (as scripts/e097_measure.py), shift the
crossing bus (core nets whose same-layer segments run within 2 pitches of the crossing segment, transitively) as a block
perpendicular to the crossing segment by 1 or 2 pitches, away from the net's copper; count the nets whose crossing is
cleared and where the shifted segments stay legal (clearance to pads, other copper outside the block, and the board
edge-free box). Segments touching a pad box of their own net stay fixed (not shifted)."""
import collections
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
R = ROOT + "/runs/builder/e077/e096run/"
D = ROOT + "/runs/builder/e077/run/"
E97 = ROOT + "/runs/builder/e097/"
O = ROOT + "/runs/builder/e098/"
BOARDS = ["bobc_matrix_clock", "clock_cb2", "kitspace_120-channel-test-board"]
CLR = 0.15


def parse(path):
    t = open(path).read()
    nets = {int(m.group(1)): m.group(2) for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', t)}
    segs = []
    for m in re.finditer(r'\(segment\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)\s*\(net (\d+)\)', t):
        x1, y1, x2, y2, w, ly, n = m.groups()
        segs.append((float(x1), float(y1), float(x2), float(y2), float(w), ly, nets.get(int(n), "?")))
    return segs


def key(s):
    return tuple(round(v, 3) if isinstance(v, float) else v for v in s)


def L(s):
    return math.hypot(s[2] - s[0], s[3] - s[1])


def pd(px, py, s):
    x1, y1, x2, y2 = s[:4]
    dx, dy = x2 - x1, y2 - y1
    d2 = dx * dx + dy * dy
    t = 0 if d2 == 0 else max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / d2))
    return math.hypot(px - x1 - t * dx, py - y1 - t * dy)


def sd(a, b):
    def o(ax, ay, bx, by, cx, cy):
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    d1, d2 = o(*a[:4], *b[:2]), o(*a[:4], *b[2:4])
    d3, d4 = o(*b[:4], *a[:2]), o(*b[:4], *a[2:4])
    if d1 * d2 < 0 and d3 * d4 < 0:
        return 0
    return min(pd(a[0], a[1], b), pd(a[2], a[3], b), pd(b[0], b[1], a), pd(b[2], b[3], a))


def seg_box(s, bx):
    """distance from segment to an axis-aligned box (x0,y0,x1,y1): 0 if they touch."""
    x0, y0, x1, y1 = bx
    if x0 <= s[0] <= x1 and y0 <= s[1] <= y1 or x0 <= s[2] <= x1 and y0 <= s[3] <= y1:
        return 0.0
    edges = [(x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)]
    return min(sd(s, e) for e in edges)


def pads(path):
    import pcbnew
    b = pcbnew.LoadBoard(path)
    out = []
    for fp in b.GetFootprints():
        for pd_ in fp.Pads():
            bb = pd_.GetBoundingBox()
            two = pd_.GetLayerSet().Contains(pcbnew.F_Cu) and pd_.GetLayerSet().Contains(pcbnew.B_Cu)
            lay = {pcbnew.F_Cu: "F.Cu", pcbnew.B_Cu: "B.Cu"}
            ls = [lay[x] for x in lay if pd_.GetLayerSet().Contains(x)]
            out.append((bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6, pd_.GetNetname(), ls, two))
    return out


def autnets(path):
    c = collections.Counter()
    for ln in open(path):
        m = re.match(r"\s+(free|via|wires|walled)\s+(\S.*?)\s{2,}[\d.]+ mm", ln)
        if m:
            c[m.group(2)] += 1
    return c


def new_segs(core, inp):
    k = collections.Counter(key(s) for s in inp)
    out = []
    for s in core:
        if k[key(s)] > 0:
            k[key(s)] -= 1
        else:
            out.append(s)
    return out


def measure(b, w, inp, des):
    core = parse(f"{O}{b}/w{w}/core.kicad_pcb")
    new = new_segs(core, inp)
    nets = sorted({s[6] for s in new})
    dl = collections.defaultdict(lambda: collections.defaultdict(float))
    for s in des:
        dl[s[6]][s[5]] += L(s)
    ol = collections.defaultdict(lambda: collections.defaultdict(float))
    for s in new:
        ol[s[6]][s[5]] += L(s)
    tot = same = 0.0
    for n in nets:
        o = sum(ol[n].values())
        tot += o
        if sum(dl[n].values()) > 0:
            same += sum(min(ol[n][ly], dl[n].get(ly, 0)) for ly in ol[n])
    ov = 0.0
    for s in new:
        for c in des:
            if c[6] != s[6] and c[5] == s[5] and sd(s, c) < (s[4] + c[4]) / 2 + CLR:
                ov += min(L(s), L(c))
    return dict(nets_laid=len(nets), our_mm=round(tot, 1), on_designer_layer=round(same / max(tot, 1e-9), 3),
                overlap_mm=round(ov, 2), segs=len(new))


def d003(b, w, inp, pads_, out0):
    """see module doc. -> counts."""
    core = parse(f"{O}{b}/w{w}/core.kicad_pcb")
    new = new_segs(core, inp)
    o0 = autnets(E97 + f"aut_{b}_0.json")
    o3 = autnets(E97 + f"aut_{b}_3.json")
    newly = {n for n in o3 if o3[n] > o0.get(n, 0)}
    res = dict(newly_open=len(newly), crossed=0, shift1_clears=0, shift2_clears=0, shift1_legal=0, shift2_legal=0)
    for n in sorted(newly):
        mine = [s for s in out0 if s[6] == n]
        hit = [c for s in mine for c in new if c[6] != n and c[5] == s[5] and sd(s, c) < (s[4] + c[4]) / 2 + CLR]
        if not hit:
            continue
        res["crossed"] += 1
        # the crossing bus block: core segments (same layer) within 2 pitches of a hit segment, transitively
        pitch = 0.3
        block = set(id(c) for c in hit)
        layerset = {c[5] for c in hit}
        pool = [c for c in new if c[5] in layerset]
        grew = True
        while grew:
            grew = False
            for c in pool:
                if id(c) in block:
                    continue
                if any(id(h) in block and sd(c, h) < 2 * pitch for h in pool):
                    block.add(id(c))
                    grew = True
        blk = [c for c in pool if id(c) in block]
        for k, name in ((1, "shift1"), (2, "shift2")):
            # shift each block segment perpendicular, away from the net's nearest copper
            moved, fixed_ok = [], True
            for c in blk:
                touches = any(p[4] == c[6] and seg_box(c, p[:4]) < 1e-6 for p in pads_)
                if touches:
                    moved.append(c)
                    continue
                dx, dy = c[2] - c[0], c[3] - c[1]
                ln = math.hypot(dx, dy) or 1.0
                nx, ny = -dy / ln, dx / ln
                near = min(mine, key=lambda s: sd(c, s))
                mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
                px, py = (near[0] + near[2]) / 2, (near[1] + near[3]) / 2
                sgn = -1.0 if (px - mx) * nx + (py - my) * ny > 0 else 1.0
                o = sgn * k * pitch
                moved.append((c[0] + nx * o, c[1] + ny * o, c[2] + nx * o, c[3] + ny * o, c[4], c[5], c[6]))
            clears = all(sd(s, m) >= (s[4] + m[4]) / 2 + CLR for s in mine for m in moved if m[5] == s[5] and m[6] != n)
            others = [c for c in new if id(c) not in block] + list(inp)
            legal = True
            for m in moved:
                if any(o_[6] != m[6] and o_[5] == m[5] and sd(m, o_) < (m[4] + o_[4]) / 2 + CLR for o_ in others):
                    legal = False
                    break
                if any(p[4] != m[6] and (m[5] in p[5]) and seg_box(m, p[:4]) < m[4] / 2 + CLR - 1e-6 for p in pads_):
                    legal = False
                    break
            res[name + "_clears"] += clears
            res[name + "_legal"] += clears and legal
    return res


def main():
    ws = ["0", "0.3", "1", "3", "10", "30"]
    out = {}
    for b in BOARDS:
        inp = parse(f"{R}{b}/arm0/input.kicad_pcb")
        des = parse(f"{D}{b}/arm1/input.kicad_pcb")
        r = {}
        for w in ws:
            if os.path.isfile(f"{O}{b}/w{w}/core.kicad_pcb"):
                r["w" + w] = measure(b, w, inp, des)
        stored = parse(f"{R}{b}/arm3/core.kicad_pcb")
        mine0 = parse(f"{O}{b}/w0/core.kicad_pcb")
        r["off_identical_to_stored_arm3"] = sorted(map(key, stored)) == sorted(map(key, mine0))
        out[b] = r
    pads_ = {}
    for b in ("kitspace_120-channel-test-board", "bobc_matrix_clock"):
        pads_[b] = pads(f"{R}{b}/arm0/input.kicad_pcb")
    wd = sys.argv[1] if len(sys.argv) > 1 else "1"
    d3 = {}
    for b in pads_:
        inp = parse(f"{R}{b}/arm0/input.kicad_pcb")
        out0 = parse(f"{R}{b}/arm0/out.kicad_pcb")
        d3[b] = d003(b, "0", inp, pads_[b], out0)
    out["D003_on_arm3_core_copper"] = d3
    json.dump(out, open(O + "dry.json", "w"), indent=1)
    print(json.dumps(out)[:1800])


if __name__ == "__main__":
    main()
