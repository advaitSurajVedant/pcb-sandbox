"""E197 escape-stub maker (run with /usr/bin/python3: needs pcbnew).
Finds rows of 8+ pads (one footprint, collinear on x or y, same pitch), and lays one straight stub per pad, perpendicular to
the row, pointing away from the part, on the pad's layer (through-hole pads: the layer the designer's wires leave that row on
most, else F.Cu), width = the net's track width, 3 mm shortened in 0.25 mm steps to 1 mm until legal under the board's own
rules (net class clearance, copper-to-edge, hole clearance); a pin is dropped if 1 mm does not fit. Via spots (not laid):
at the stub end, alternate pins one via pitch (via diameter + clearance) further out; counted if the via fits.
usage: python3 router/escape/e197_stubs.py <in.kicad_pcb> <out.kicad_pcb> <stubs.json> [--ref designer.kicad_pcb]
Out: out.kicad_pcb = input + stubs as copper (rules files copied beside it if present beside the input); stubs.json = rows."""
import json
import math
import re
import shutil
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pcbnew

MM = 1e6
MIN_ROW = 8
LENGTHS = [3.0 - 0.25 * i for i in range(9)]  # 3.0 .. 1.0
EDGE = pcbnew.Edge_Cuts


def fpref(p):
    return pcbnew.Cast_to_FOOTPRINT(p.GetParent()).GetReference()


def v(x, y):
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def mm(p):
    return (p.x / MM, p.y / MM)


def net_widths(pcb_path, default):
    """net name -> track width from the board's .kicad_dru width rules (conditions on A.NetName); default = net class."""
    dru = Path(pcb_path).with_suffix(".kicad_dru")
    out = {}
    if not dru.is_file():
        return out
    for blk in re.split(r"\(rule ", dru.read_text())[1:]:
        m = re.search(r"track_width \(min ([0-9.]+)mm\)", blk)
        w = re.search(r'^"[^"]*?width ([0-9.]+)mm', blk)
        if not (m or w):
            continue
        width = float((w or m).group(1))
        for n in re.findall(r"A\.NetName == '((?:[^'\\]|\\.)*)'", blk):
            out[n] = width
    return out


class Ctx:
    def __init__(self, path, ref=None):
        self.b = pcbnew.LoadBoard(str(path))
        ds = self.b.GetDesignSettings()
        nc = ds.m_NetSettings.GetDefaultNetclass()
        self.clr = max(nc.GetClearance(), ds.m_MinClearance)
        self.edge_clr = max(ds.m_CopperEdgeClearance, self.clr)
        self.hole_clr = max(ds.m_HoleClearance, self.clr)
        self.width0 = nc.GetTrackWidth()
        self.minw = ds.m_TrackMinWidth
        self.via_d = nc.GetViaDiameter()
        self.widths = net_widths(path, self.width0 / MM)
        self.edges = [d.GetEffectiveShape() for d in self.b.GetDrawings() if d.GetLayer() == EDGE and d.GetClass() != "PCB_TARGET"]
        self.pads = list(self.b.GetPads())
        self.ref = pcbnew.LoadBoard(str(ref)) if ref else None
        self.cu = [pcbnew.F_Cu, pcbnew.B_Cu]
        self.shape_cache = {}

    def pad_shape(self, p, layer):
        k = (id(p), layer)
        if k not in self.shape_cache:
            self.shape_cache[k] = p.GetEffectiveShape(layer)
        return self.shape_cache[k]

    def width_of(self, name):
        return int(round(self.widths.get(name, self.width0 / MM) * MM))


def find_rows(c):
    """rows of >= MIN_ROW pads: [(footprint ref, axis 'x'|'y' (the row runs along), [pads sorted along the row])]."""
    byfp = defaultdict(list)
    for p in c.pads:
        if p.GetAttribute() in (pcbnew.PAD_ATTRIB_NPTH,) or p.GetNetCode() <= 0:
            continue
        byfp[fpref(p)].append(p)
    rows = []
    for ref, ps in byfp.items():
        for axis in ("x", "y"):
            groups = defaultdict(list)
            for p in ps:
                pos = mm(p.GetPosition())
                key = round((pos[1] if axis == "x" else pos[0]) / 0.05)  # the row's fixed coordinate
                groups[key].append(p)
            # merge neighbouring keys (rounding edge)
            for key in sorted(groups):
                for k2 in (key + 1,):
                    if k2 in groups:
                        groups[key] += groups.pop(k2)
            for key, g in groups.items():
                i = 0 if axis == "x" else 1
                g = sorted(g, key=lambda p: mm(p.GetPosition())[i])
                pos = [mm(p.GetPosition())[i] for p in g]
                run = [0]
                for j in range(1, len(g)):
                    gap = pos[j] - pos[j - 1]
                    if gap < 0.2:
                        continue  # stacked pads
                    if len(run) == 1 or abs(gap - (pos[run[-1]] - pos[run[-2]])) < 0.03:
                        run.append(j)
                    else:
                        if len(run) >= MIN_ROW:
                            rows.append((ref, axis, [g[k] for k in run]))
                        run = [j]
                if len(run) >= MIN_ROW:
                    rows.append((ref, axis, [g[k] for k in run]))
    return rows


def ref_layer(c, row_pads):
    """layer (F.Cu/B.Cu) most used by the designer's tracks that start at the row's pads, or None."""
    if not c.ref:
        return None
    pts = [p.GetPosition() for p in row_pads]
    cnt = Counter()
    for t in c.ref.GetTracks():
        if t.GetClass() != "PCB_TRACK":
            continue
        for e in (t.GetStart(), t.GetEnd()):
            if any(abs(e.x - q.x) < 0.05 * MM and abs(e.y - q.y) < 0.05 * MM for q in pts):
                cnt[t.GetLayer()] += 1
    if not cnt:
        return None
    return cnt.most_common(1)[0][0]


def seg_shape(a, b_, w):
    s = pcbnew.PCB_TRACK(pcbnew.BOARD())
    s.SetStart(a)
    s.SetEnd(b_)
    s.SetWidth(w)
    s.SetLayer(pcbnew.F_Cu)
    return s.GetEffectiveShape()


def legal_stub(c, pad, a, b_, w, layer, others):
    """True if the stub a-b_ (width w, on layer) keeps clearance from other-net pads, holes, edge, and `others`
    (accepted stubs of other nets: list of (shape, net, layer))."""
    sh = seg_shape(a, b_, w)
    net = pad.GetNetCode()
    for p in c.pads:
        if p.GetNetCode() == net or not p.IsOnLayer(layer):
            continue
        if sh.Collide(c.pad_shape(p, layer), c.clr):
            return False
    for p in c.pads:  # holes (drilled pads), other nets
        if p.GetNetCode() == net or p.GetDrillSize().x <= 0:
            continue
        if sh.Collide(p.GetEffectiveHoleShape(), c.hole_clr):
            return False
    for e in c.edges:
        if sh.Collide(e, c.edge_clr):
            return False
    for osh, onet, olay in others:
        if onet != net and olay == layer and sh.Collide(osh, c.clr):
            return False
    return True


def via_fits(c, pt, via_d, stubs, own_net):
    sh = seg_shape(pt, pt, int(via_d))
    for p in c.pads:
        if p.GetNetCode() == own_net:
            continue
        for ly in c.cu:
            if p.IsOnLayer(ly) and sh.Collide(c.pad_shape(p, ly), c.clr):
                return False
        if p.GetDrillSize().x > 0 and sh.Collide(p.GetEffectiveHoleShape(), c.hole_clr):
            return False
    for e in c.edges:
        if sh.Collide(e, c.edge_clr):
            return False
    for osh, onet, _ in stubs:
        if onet != own_net and sh.Collide(osh, c.clr):
            return False
    return True


def make(c):
    """-> (rows report list, stubs list [(pad, a, b, width, layer)], via spot report)."""
    rows = find_rows(c)
    # a pad in rows of both axes is a matrix pad: skip it (stubs would cross the other rows)
    both = Counter(id(p) for _, _, r in rows for p in r)
    accepted = []  # (shape, net, layer)
    laid = []
    report = []
    via_pitch = c.via_d + c.clr
    for ref, axis, row in rows:
        fpads = [p for p in c.pads if fpref(p) == ref and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH]
        xs = [mm(p.GetPosition()) for p in fpads]
        cx = (min(x for x, _ in xs) + max(x for x, _ in xs)) / 2
        cy = (min(y for _, y in xs) + max(y for _, y in xs)) / 2
        r0 = mm(row[0].GetPosition())
        off = (r0[1] - cy) if axis == "x" else (r0[0] - cx)
        pitch = abs(mm(row[1].GetPosition())[0 if axis == "x" else 1] - mm(row[0].GetPosition())[0 if axis == "x" else 1])
        dirs = [1 if off > 0 else -1] if abs(off) > 0.1 else [1, -1]
        th = row[0].GetAttribute() == pcbnew.PAD_ATTRIB_PTH
        rl = ref_layer(c, row) if th else None
        best = None
        for sgn in dirs:
            d = (0, sgn) if axis == "x" else (sgn, 0)
            res = []
            for p in row:
                if both[id(p)] > 1:
                    res.append((p, None, "matrix pad"))
                    continue
                layer = rl if th and rl is not None else (pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu)
                if not p.IsOnLayer(layer):
                    layer = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
                w = c.width_of(p.GetNetname())
                pos = p.GetPosition()
                got, why = None, "no length fits"
                for L in LENGTHS:
                    e = v(pos.x / MM + d[0] * L, pos.y / MM + d[1] * L)
                    if legal_stub(c, p, pos, e, w, layer, accepted):
                        got = (L, pos, e, w, layer)
                        break
                res.append((p, got, why))
            score = (sum(1 for _, g, _ in res if g), sum(g[0] for _, g, _ in res if g))
            if best is None or score > best[0]:
                best = (score, sgn, d, res)
        _, sgn, d, res = best
        stubs_row, dropped = [], Counter()
        for p, g, why in res:
            if g is None:
                dropped[why] += 1
                continue
            L, pos, e, w, layer = g
            sh = seg_shape(pos, e, w)
            clash = [1 for osh, onet, olay in accepted if onet != p.GetNetCode() and olay == layer and sh.Collide(osh, c.clr)]
            if clash:
                dropped["clashes a neighbour stub"] += 1
                continue
            accepted.append((sh, p.GetNetCode(), layer))
            laid.append((p, pos, e, w, layer))
            stubs_row.append((p, L, e, layer))
        spots, fit = [], 0
        for i, (p, L, e, layer) in enumerate(stubs_row):
            pt = e if i % 2 == 0 else v(e.x / MM + d[0] * via_pitch / MM, e.y / MM + d[1] * via_pitch / MM)
            ok = via_fits(c, pt, c.via_d, accepted, p.GetNetCode())
            if ok:  # via-to-via: centre distance >= via diameter + clearance to earlier fitting spots
                ok = all(math.hypot(pt.x - q.x, pt.y - q.y) >= via_pitch - 1 for q in spots)
            if ok:
                spots.append(pt)
                fit += 1
        report.append(dict(
            footprint=ref, axis=axis, pins=len(row), pitch_mm=round(pitch, 3), dir=list(d), through_hole=th,
            layer=pcbnew.BOARD().GetLayerName(stubs_row[0][3]) if stubs_row else None,
            layer_source="designer" if th and rl is not None else ("default F.Cu" if th else "pad layer"),
            stubbed=len(stubs_row), dropped=dict(dropped),
            lengths=dict(Counter(round(L, 2) for _, L, _, _ in stubs_row)),
            via_spots_fit=fit,
            pads=[dict(pad=p.GetNumber(), net=p.GetNetname(), x=round(mm(p.GetPosition())[0], 3),
                       y=round(mm(p.GetPosition())[1], 3)) for p in row]))
    return report, laid


def main():
    a = [x for x in sys.argv[1:]]
    ref = None
    if "--ref" in a:
        i = a.index("--ref")
        ref = a[i + 1]
        del a[i:i + 2]
    src, dst, js = Path(a[0]), Path(a[1]), Path(a[2])
    c = Ctx(src, ref)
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
    rules = dict(clearance_mm=c.clr / MM, edge_clearance_mm=c.edge_clr / MM, hole_clearance_mm=c.hole_clr / MM,
                 via_d_mm=c.via_d / MM, default_width_mm=c.width0 / MM, net_width_rules=len(c.widths))
    js.write_text(json.dumps(dict(rules=rules, rows=report, stubs=len(laid)), indent=1))
    print(json.dumps(dict(rows=len(report), pins=sum(r["pins"] for r in report), stubs=len(laid),
                          via_spots_fit=sum(r["via_spots_fit"] for r in report))))


if __name__ == "__main__":
    main()
