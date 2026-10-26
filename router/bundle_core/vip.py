"""E119 (default off, PCB_E119=1): leave a sealed pad by a via INSIDE the pad's own copper, then the other layer.
via_in_pad(ck, ix, d, c, layers) -> (runs, vias, kind) or None, same shape as exits.exit_route.
A pad is sealed when its coarse region (exits.region) is under SEALED cells. The via goes at the designer's offset
(PCB_E119_DES = a designer board; its same-net via within 0.3 mm of the pad centre) else centred, else on a 0.05 mm grid
inside the pad rect nearest the centre; size = the board's via (d['via']). It is kept only if it clears every foreign
pad, edge, keep-out, kept copper and via (stubs._via_ok minus this net's own pad). Then stubs.route2 runs from the via on
the pad's other layer. No via fits / no path -> None (the caller falls back to E118)."""
import math
import os

from router.fr_keepout import lanes as L
from . import exits, stubs
from .model import exempt_hit

ON = os.environ.get("PCB_E119", "0") == "1"
STATS = {}
_DES = {}


def _designer_vias():
    f = os.environ.get("PCB_E119_DES")
    if not f:
        return {}
    if f not in _DES:
        import pcbnew
        b = pcbnew.LoadBoard(f)
        out = {}
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                p = t.GetPosition()
                out.setdefault(t.GetNetname(), []).append((p.x / 1e6, p.y / 1e6, t.GetWidth(t.GetLayer()) / 1e6 if False else t.GetWidth() / 1e6))
        _DES[f] = out
    return _DES[f]


def _via_ok_in_pad(ck, ix, p, net, via, exempt):
    """stubs._via_ok, except pads of this net / the end pads are not obstacles (the via sits in them)."""
    dia = via[0]
    x0, y0, x1, y1 = ck.bbox
    g = ck.gap + (dia - ck.w) / 2
    if not (x0 + g <= p[0] <= x1 - g and y0 + g <= p[1] <= y1 - g):
        return "edge"
    r = dia / 2 + ck.cv
    for i in ix.near(p):
        rect, _ly = ck.pads[i]
        if exempt_hit(rect, exempt) or (getattr(ck, "padnet", None) and ck.padnet[i] == net):
            continue
        if stubs.pt_rect(p, rect) < r:
            return "pad"
    saved = ck.pads
    # remaining checks (keep-outs, edges, kept copper, vias) are those of _via_ok with the pad loop emptied
    try:
        ck.pads = [(( 1e9, 1e9, 1e9, 1e9), ())] * len(saved)
        ok = stubs._via_ok(ck, ix, p, net, via)
    finally:
        ck.pads = saved
    return None if ok else "other"


def _own_rect(ck, ix, P, net):
    best = None
    for i in ix.near(P):
        rect, _ly = ck.pads[i]
        if rect[0] - 1e-6 <= P[0] <= rect[2] + 1e-6 and rect[1] - 1e-6 <= P[1] <= rect[3] + 1e-6:
            a = (rect[2] - rect[0]) * (rect[3] - rect[1])
            if best is None or a < best[0]:
                best = (a, rect)
    return best[1] if best else None


def _cands(ck, ix, P, net, dia):
    out = []
    dv = [v for v in _designer_vias().get(net, ()) if math.dist(v[:2], P) < 0.3]
    for v in sorted(dv, key=lambda v: math.dist(v[:2], P)):
        out.append(("designer", (v[0], v[1])))
    out.append(("centre", P))
    rect = _own_rect(ck, ix, P, net)
    if rect:
        h = dia / 2 * 0.5  # at least half the via ring stays on the pad
        pts = []
        nx = int((rect[2] - rect[0]) / 0.05)
        ny = int((rect[3] - rect[1]) / 0.05)
        for i in range(nx + 1):
            for j in range(ny + 1):
                q = (rect[0] + i * 0.05, rect[1] + j * 0.05)
                if q[0] <= rect[2] and q[1] <= rect[3]:
                    pts.append(q)
        pts.sort(key=lambda q: math.dist(q, P))
        out += [("offset", q) for q in pts[:400]]
    return out


def via_in_pad(ck, ix, d, c, layers, rec=None, max_exp=48000):
    a, b = c["a"], c["b"]
    net = c["net"]
    cs = ck.w + ck.c
    via = d.get("via")
    rec = rec if rec is not None else {}
    if not via:
        rec["refused"] = "no_via_size"
        return None
    ex = (a, b)
    for layer in layers:
        if not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
            continue
        reg = {id(p): exits.region(ck, ix, layer, net, p, ex, cs) for p in (a, b)}
        sealed = [p for p in (a, b) if reg[id(p)] < exits.SEALED]
        if not sealed:
            continue
        P = sealed[0]
        O = b if P is a else a
        other = "B.Cu" if layer == "F.Cu" else "F.Cu"
        why = {}
        tried = 0
        for kind, V in _cands(ck, ix, P, net, via[0]):
            r = _via_ok_in_pad(ck, ix, V, net, via, ex)
            if r:
                why[r] = why.get(r, 0) + 1
                continue
            tried += 1
            if tried > 8:
                break
            res = stubs.route2(ck, ix, net, V, O, via, step=cs, max_exp=max_exp, start_layers=(other,))
            if res:
                runs2, vs2 = res
                rec.update(kind=kind, via=[round(V[0], 3), round(V[1], 3)], off=round(math.dist(V, P), 3))
                return list(runs2), [V] + list(vs2), "vip_" + kind
            why["no_path"] = why.get("no_path", 0) + 1
            rec["placed_no_path"] = True
        rec["refused"] = why
    return None


ON121 = os.environ.get("PCB_E121", "0") == "1"


class _NoPads:
    """ck view with no pads (the via sits inside its own pad; foreign pads were checked by _via_ok_in_pad)."""
    def __init__(self, ck):
        self._ck = ck
        self.pads = [((1e9, 1e9, 1e9, 1e9), ())] * len(ck.pads)

    def __getattr__(self, k):
        return getattr(self._ck, k)


def preplace(ck, ix, d, conns, layers_of, rec_out):
    """E121 (PCB_E121=1 with PCB_E119=1): one pass over the connections BEFORE any track: for each whose pad is sealed
    (coarse region under SEALED cells) place the in-pad via (candidates and exact checks of via_in_pad, against the
    board and the vias placed so far in this pass; other spots on a conflict). Placed vias go into ck.vias, so they are
    obstacles for every later track. Returns {conn id: (P, O, V, kind, other layer)}; rec_out: one dict per sealed conn."""
    via = d.get("via")
    pre = {}
    if not via:
        return pre
    cs = ck.w + ck.c
    for c in conns:
        a, b, net = c["a"], c["b"], c["net"]
        ex = (a, b)
        for layer in layers_of(net):
            if not (L._pad_on_layer(ck, a, layer) and L._pad_on_layer(ck, b, layer)):
                continue
            reg = {id(p): exits.region(ck, ix, layer, net, p, ex, cs) for p in (a, b)}
            sealed = [p for p in (a, b) if reg[id(p)] < exits.SEALED]
            if not sealed:
                continue
            P = sealed[0]
            O = b if P is a else a
            why = {}
            got = None
            for kind, V in _cands(ck, ix, P, net, via[0]):
                r = _via_ok_in_pad(ck, ix, V, net, via, ex)
                if r:
                    why[r] = why.get(r, 0) + 1
                    continue
                got = (kind, V)
                break
            rec = {"conn": c["id"], "net": net, "sealed_cells": reg[id(P)], "refused": why}
            if got:
                kind, V = got
                ck.vias.append((V, net))
                pre[c["id"]] = (P, O, V, kind, "B.Cu" if layer == "F.Cu" else "F.Cu")
                rec.update(placed=True, kind=kind, via=[round(V[0], 3), round(V[1], 3)])
            else:
                rec["placed"] = False
            rec_out.append(rec)
            break
    return pre


def log(c, rec):
    import json
    f = os.environ.get("PCB_E119_LOG")
    if f:
        with open(f, "a") as fh:
            fh.write(json.dumps(dict(rec, net=c["net"], conn=c["id"])) + "\n")
