"""E200 ribbon maker (run with /usr/bin/python3: needs pcbnew). Default off: nothing imports it but its launcher.
For each row of 8+ pads (E197's row finder), take for each pin the far end of its net (nearest pad of the same net on another
footprint). Walking the row in pin order, a pin joins the previous pin's group while both far ends lie ahead of the row
(>= 3 mm along the outward direction) and the far ends keep the pins' order (lateral position along the row does not cross
back by more than 0.5 mm) and their headings differ by < 50 degrees. A group of 3+ pins is a ribbon: one straight wire per pin,
perpendicular to the row, outward, on the pad's layer (through-hole: layer the designer's wires leave the row on most, else
F.Cu; the designer is read only to pick that layer in the plan check, pass --ref only for measurement), at the net's width, as
long as is legal under the board's own rules (net class clearance, copper-to-edge, hole clearance, other ribbons): the longest
of 12 mm .. 1 mm (0.5 mm steps) at which the whole group fits, the same length for the whole group (side by side, flush ends).
Only starter-board data (pads, rules) is used. usage: e200_ribbons.py <in.kicad_pcb> <out.kicad_pcb> <ribbons.json> [--ref d.kicad_pcb]
Out: out.kicad_pcb = input + ribbon wires (rules files copied beside it); ribbons.json = rows, groups, wires."""
import json
import math
import shutil
import sys
from collections import Counter
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
import e197_stubs as S  # noqa: E402

MM = S.MM
LENS = [12.0 - 0.5 * i for i in range(23)]  # 12 .. 1
AHEAD = 3.0
BACK = 0.5
ANGLE = 50.0


def far_end(c, p, row_ids):
    best, bd = None, 1e18
    pos = S.mm(p.GetPosition())
    for q in c.pads:
        if q is p or q.GetNetCode() != p.GetNetCode() or S.fpref(q) == S.fpref(p):
            continue
        qp = S.mm(q.GetPosition())
        d = math.hypot(qp[0] - pos[0], qp[1] - pos[1])
        if d < bd:
            best, bd = qp, d
    return best


def groups_of(c, ref, axis, row, both):
    """-> (direction d, list of groups (lists of pads in row order))"""
    ax = 0 if axis == "x" else 1
    fpads = [p for p in c.pads if S.fpref(p) == ref and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
    pts = [S.mm(p.GetPosition()) for p in fpads]
    ctr = ((min(x for x, _ in pts) + max(x for x, _ in pts)) / 2, (min(y for _, y in pts) + max(y for _, y in pts)) / 2)
    r0 = S.mm(row[0].GetPosition())
    off = (r0[1] - ctr[1]) if axis == "x" else (r0[0] - ctr[0])
    far = [far_end(c, p, None) for p in row]
    if abs(off) > 0.1:
        sgn = 1 if off > 0 else -1
    else:  # row through the part's middle: the side most far ends lie on
        sgn = 1 if sum(((f[1 - ax] - S.mm(p.GetPosition())[1 - ax]) if f else 0) for f, p in zip(far, row)) >= 0 else -1
    d = (0, sgn) if axis == "x" else (sgn, 0)
    fw = 1 - ax  # coordinate index along the outward direction
    info = []
    for p, f in zip(row, far):
        if f is None or both[id(p)] > 1:
            info.append(None)
            continue
        pp = S.mm(p.GetPosition())
        a = (f[fw] - pp[fw]) * sgn  # ahead
        lat = f[ax] - pp[ax]
        info.append((a, f[ax], math.degrees(math.atan2(lat, max(a, 1e-6))) if a > 0 else 999.0))
    out, cur = [], []
    for p, i in zip(row, info):
        ok = i is not None and i[0] >= AHEAD
        if not ok:
            if len(cur) >= 3:
                out.append(cur)
            cur = []
            continue
        if cur:
            pi = info[row.index(cur[-1])]
            fwd = 1 if (S.mm(p.GetPosition())[ax] - S.mm(cur[-1].GetPosition())[ax]) > 0 else -1
            if (i[1] - pi[1]) * fwd < -BACK or abs(i[2] - pi[2]) > ANGLE:
                if len(cur) >= 3:
                    out.append(cur)
                cur = []
        cur.append(p)
    if len(cur) >= 3:
        out.append(cur)
    return d, out


def make(c):
    rows = S.find_rows(c)
    both = Counter(id(p) for _, _, r in rows for p in r)
    accepted, laid, report = [], [], []
    for ref, axis, row in rows:
        th = row[0].GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        rl = S.ref_layer(c, row) if th else None
        d, groups = groups_of(c, ref, axis, row, both)
        rep = dict(footprint=ref, axis=axis, pins=len(row), dir=list(d), groups=[])
        for g in groups:
            lay = {}
            for p in g:
                ly = rl if th and rl is not None else (pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
                if not p.IsOnLayer(ly):
                    ly = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
                lay[id(p)] = ly
            got = None
            for L in LENS:
                trial, ok = [], True
                for p in g:
                    pos = p.GetPosition()
                    e = S.v(pos.x / MM + d[0] * L, pos.y / MM + d[1] * L)
                    w = c.width_of(p.GetNetname())
                    if not S.legal_stub(c, p, pos, e, w, lay[id(p)], accepted + trial):
                        ok = False
                        break
                    trial.append((S.seg_shape(pos, e, w), p.GetNetCode(), lay[id(p)]))
                if ok:
                    got = (L, trial)
                    break
            if got is None:
                rep["groups"].append(dict(nets=[p.GetNetname() for p in g], laid=0, why="no length fits"))
                continue
            L, trial = got
            accepted += trial
            for p in g:
                pos = p.GetPosition()
                laid.append((p, pos, S.v(pos.x / MM + d[0] * L, pos.y / MM + d[1] * L), c.width_of(p.GetNetname()), lay[id(p)]))
            rep["groups"].append(dict(nets=[p.GetNetname() for p in g], laid=len(g), length_mm=L,
                                      layer=pcbnew.BOARD().GetLayerName(lay[id(g[0])])))
        report.append(rep)
    return report, laid


def main():
    a = sys.argv[1:]
    ref = None
    if "--ref" in a:
        i = a.index("--ref")
        ref = a[i + 1]
        del a[i:i + 2]
    src, dst, js = Path(a[0]), Path(a[1]), Path(a[2])
    c = S.Ctx(src, ref)
    report, laid = make(c)
    for p, s, e, w, layer in laid:
        t = pcbnew.PCB_TRACK(c.b)
        t.SetStart(s)
        t.SetEnd(e)
        t.SetWidth(w)
        t.SetLayer(layer)
        t.SetNetCode(p.GetNetCode())
        c.b.Add(t)
    dst.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(dst), c.b)
    for ext in (".kicad_pro", ".kicad_dru"):
        if src.with_suffix(ext).exists() and src.with_suffix(ext).resolve() != dst.with_suffix(ext).resolve():
            shutil.copyfile(src.with_suffix(ext), dst.with_suffix(ext))
    ng = sum(len(r["groups"]) for r in report)
    nl = sum(1 for r in report for g in r["groups"] if g["laid"])
    nets = sorted({p.GetNetname() for p, *_ in laid})
    js.write_text(json.dumps(dict(rows=report, wires=len(laid), nets=nets), indent=1))
    print(json.dumps(dict(rows=len(report), groups_found=ng, groups_laid=nl, wires=len(laid))))


if __name__ == "__main__":
    main()
