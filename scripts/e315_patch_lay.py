import re
from pathlib import Path
p = Path("router/fr_keepout/lane_ribbon_lay.py")
t = p.read_text()
helper = '''
ROWS_FILE = __import__("os").environ.get("E315_ROWS", "")   # E315: viarows.json; a group that matches a row changes layer through a via row
ROWS_INFO = []


def row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid_fn, lay, other, accepted):
    """one via row for a laid group: widen the lane pitch to pr around the row, stagger the vias along the track, lanes go on
    `other` after their via. -> (first_parts, second_parts, vias, info) or (None, None, None, why)."""
    R = vd / 2 + w / 2 + clr
    pr = max(pe, R + 0.03)
    f = pr / pe
    vc = vd + clr
    m = max(1, math.ceil(vc / pr - 1e-9))
    dl = math.sqrt(max(vc * vc - pr * pr, 0.0)) if m > 1 or pr < vc else 0.0
    if m > 1 and dl == 0.0:
        dl = 0.1
    tot = [0.0]
    for a_, b_ in zip(P_, P_[1:]):
        tot.append(tot[-1] + math.hypot(b_[0] - a_[0], b_[1] - a_[1]))
    best = None
    for s in range(len(P_) - 1):
        A0, B0 = P_[s], P_[s + 1]
        L0 = math.hypot(B0[0] - A0[0], B0[1] - A0[1])
        if L0 < 1.5:
            continue
        d0 = ((B0[0] - A0[0]) / L0, (B0[1] - A0[1]) / L0); n0 = (-d0[1], d0[0])
        lat = [(pl[s][0] - A0[0]) * n0[0] + (pl[s][1] - A0[1]) * n0[1] for pl in polys]
        shift = [(f - 1) * l_ for l_ in lat]
        ramp = max(abs(x) for x in shift) + 0.1
        h = ramp + (m - 1) * dl / 2 + vd / 2 + 0.15
        Lmin = min((pl[s + 1][0] - pl[s][0]) * d0[0] + (pl[s + 1][1] - pl[s][1]) * d0[1] for pl in polys)
        if Lmin < 2 * h + 0.8:
            continue
        # zone centre as near the segment middle as the pin-field margin (1.5 mm) allows
        lo, hi = h + 0.4, Lmin - h - 0.4
        lo_p = max(lo, 1.5 - tot[s] + h) if s == 0 or tot[s] < 1.5 + h else lo
        hi_p = min(hi, tot[-1] - 1.5 - tot[s] - h)
        if lo_p > hi_p:
            continue
        uc = min(max(Lmin / 2, lo_p), hi_p)
        score = abs(tot[s] + uc - tot[-1] / 2)
        if best is None or score < best[0]:
            best = (score, s, d0, n0, shift, ramp, h, uc)
    if best is None:
        return None, None, None, "no_straight"
    _, s, d0, n0, shift, ramp, h, uc = best
    first, second, vias = [], [], []
    for k, pl in enumerate(polys):
        Ak = pl[s]
        pt = lambda u, r: (Ak[0] + d0[0] * u + n0[0] * shift[k] * r, Ak[1] + d0[1] * u + n0[1] * shift[k] * r)
        uv = uc + ((k % m) - (m - 1) / 2) * dl
        v = pt(uv, 1)
        vias.append(v)
        first.append(list(pl[:s + 1]) + [pt(uc - h, 0), pt(uc - h + ramp, 1), v])
        second.append([v, pt(uc + h - ramp, 1), pt(uc + h, 0)] + list(pl[s + 1:]))
    m_ = vd / 2 + clr - 0.03
    for pd in allpads:
        if pd.GetNetCode() in skip:
            continue
        bb = pd.GetBoundingBox()
        l_, r_, t_, b2 = tomm(bb.GetLeft()) - m_, tomm(bb.GetRight()) + m_, tomm(bb.GetTop()) - m_, tomm(bb.GetBottom()) + m_
        if any(l_ < x < r_ and t_ < y < b2 for x, y in vias):
            return None, None, None, "via_pad"
    if not valid_fn(first, lay, skip, w, clr, accepted):
        return None, None, None, "first_half"
    if not valid_fn(second, other, skip, w, clr, accepted):
        return None, None, None, "second_half"
    frac = (tot[s] + uc) / tot[-1]
    return first, second, vias, dict(seg=s, pr=round(pr, 3), phases=m, step=round(dl, 3), frac=round(frac, 3))

'''
t = t.replace("\ndef main():", helper + "\ndef main():", 1)
old = "        for (i, j), d in zip(path, ds):\n            paint(laid_masks[lay], i, j, d, Wr + 2 * clr)\n        accepted.setdefault(lay, []).extend(polys)\n"
new = '''        other = pcbnew.B_Cu if lay == pcbnew.F_Cu else pcbnew.F_Cu
        rowmatch = None
        if ROWS_FILE:
            gparts = {S} | fparts
            rowmatch = [r_ for r_ in json.load(open(ROWS_FILE))["rows"] if r_["a"] in gparts and r_["b"] in gparts]
        first = second = vias = None
        if rowmatch:
            vd = tomm(nc.GetViaDiameter()) if nc else 0.6
            vdrill = tomm(nc.GetViaDrill()) if nc else 0.3
            first, second, vias, rinfo = row_split(polys, P_, n, pe, w, clr, vd, allpads, skip, valid, lay, other, accepted)
            ROWS_INFO.append(dict(group=len(groups_out), parts=sorted(gparts), rows=len(rowmatch), wires=n, ok=first is not None,
                                  info=rinfo if first is not None else dict(why=rinfo)))
        if first is not None:
            idx = int(rinfo["frac"] * len(path))
            for (i, j), d in list(zip(path, ds))[:idx + 2]:
                paint(laid_masks[lay], i, j, d, Wr + 2 * clr)
            for (i, j), d in list(zip(path, ds))[max(idx - 2, 0):]:
                paint(laid_masks[other], i, j, d, Wr + 2 * clr)
            accepted.setdefault(lay, []).extend(first); accepted.setdefault(other, []).extend(second)
        else:
            for (i, j), d in zip(path, ds):
                paint(laid_masks[lay], i, j, d, Wr + 2 * clr)
            accepted.setdefault(lay, []).extend(polys)
'''
assert old in t
t = t.replace(old, new, 1)
old2 = t[t.index("        for k, (ne, fe, p, q) in enumerate(uw):\n            pts = polys[k]"):t.index("        rec.update(laid=True")]
new2 = '''        for k, (ne, fe, p, q) in enumerate(uw):
            pts = first[k] if first is not None else polys[k]
            ent = dict(net=p.GetNetname(), near=p.GetParentFootprint().GetReference() + "-" + p.GetNumber(),
                       far=q.GetParentFootprint().GetReference() + "-" + q.GetNumber(), w=w, clr=clr,
                       layer="F.Cu" if lay == pcbnew.F_Cu else "B.Cu", pts=[[round(x, 3), round(y, 3)] for x, y in pts],
                       group=len(groups_out))
            segs_ = [(pts, lay)]
            if first is not None:
                ent.update(layer2="F.Cu" if other == pcbnew.F_Cu else "B.Cu", pts2=[[round(x, 3), round(y, 3)] for x, y in second[k]],
                           via=[round(vias[k][0], 3), round(vias[k][1], 3)], vd=vd, vdrill=vdrill)
                segs_.append((second[k], other))
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(mm(vias[k][0]), mm(vias[k][1]))); v.SetWidth(mm(vd)); v.SetDrill(mm(vdrill))
                v.SetNetCode(p.GetNetCode()); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                board.Add(v)
            lanes_out.append(ent)
            for sp, sl in segs_:
                for (x1, y1), (x2, y2) in zip(sp, sp[1:]):
                    if math.hypot(x2 - x1, y2 - y1) < 1e-4:
                        continue
                    t = pcbnew.PCB_TRACK(board)
                    t.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); t.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
                    t.SetWidth(mm(w)); t.SetLayer(sl); t.SetNetCode(p.GetNetCode())
                    board.Add(t)
'''
t = t.replace(old2, new2, 1)
t = t.replace("print(json.dumps(dict(dbg=DBG[:60],", "print(json.dumps(dict(rows=ROWS_INFO, dbg=DBG[:60],", 1)
p.write_text(t)
