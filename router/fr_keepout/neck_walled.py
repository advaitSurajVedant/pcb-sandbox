"""E231 (default off, PCB_NECK_WALLED=1): give the Power-class nets that a fine-pitch pad walls in the board's narrowest
class width instead of the Power class width.

A pad row at pitch p leaves a wire leaving a pad a free width of 2*(s - clearance), s = the distance from the pad's
centre line to the nearest edge of a side neighbour's pad. A net with a pad where that is below its class width cannot
leave that pad at the class width (walled). Such a net moves into a copy of its class named <class>_e231 with
(rule (width <narrow>)); everything else (via, clearance, other nets) stays. narrow = max(board min track width,
narrowest class width in the DSN) = the board's own signal width (the designer's 0.254 on ExG, 0.25 on pwm).
SES import: widen_ses_to_class reads the final DSN, so these nets widen only to the narrow width, never back to Power.
"""
from __future__ import annotations

import math
import os
import re

from eval import geom, sexpr
from router.fr_keepout import e142_layers as _cls

_TOK = re.compile(r'"[^"]*"|[^\s()"]+')


def enabled() -> bool:
    return os.environ.get("PCB_NECK_WALLED") in ("1", "scoped")


def scoped_nets(inp) -> set | None:
    """E413 (PCB_NECK_WALLED=scoped): the committed net list (data/neck_walled_pins.json) for the board at path inp;
    empty set when the board is not listed (nothing changes); None when the switch is not 'scoped' (E231 behaviour)."""
    if os.environ.get("PCB_NECK_WALLED") != "scoped":
        return None
    import json
    from pathlib import Path
    lst = json.loads((Path(__file__).resolve().parents[2] / "data/neck_walled_pins.json").read_text())
    t = sexpr.parse_file(inp)
    nn = len(sexpr.children(t, "net"))
    nf = len([x for x in t if isinstance(x, list) and sexpr.head(x) in ("footprint", "module")])
    for key, v in lst.items():
        if not key.startswith("_") and (v["n_nets"], v["n_footprints"]) == (nn, nf):
            return set(v["nets"])
    return set()


def _half(p) -> tuple[float, float]:
    a = math.radians(p.angle)
    return ((abs(p.w * math.cos(a)) + abs(p.h * math.sin(a))) / 2, (abs(p.w * math.sin(a)) + abs(p.h * math.cos(a))) / 2)


def free_width(p, others, clr: float) -> float:
    """widest wire that leaves pad p along its long axis past the side neighbours' pads (inf: none beside it)."""
    hx, hy = _half(p)
    cx, cy = p.centre()
    along_x = hx >= hy
    best = math.inf
    for q in others:
        qx, qy = q.centre()
        qhx, qhy = _half(q)
        if along_x:
            if abs(qx - cx) - qhx - hx >= 0:   # no overlap along the exit axis: not beside the wire
                continue
            s = abs(qy - cy) - qhy
        else:
            if abs(qy - cy) - qhy - hy >= 0:
                continue
            s = abs(qx - cx) - qhx
        best = min(best, 2 * (s - clr))
    return best


def walled_nets(tree, class_w: dict, class_clr: dict, copper: tuple[str, ...] = ("F.Cu", "B.Cu")) -> dict:
    """{net: smallest free width over its SMD pads} for nets whose class width exceeds that free width."""
    tree = [tree[0]] + [(['footprint'] + n[1:]) if isinstance(n, list) and sexpr.head(n) == 'module' else n for n in tree[1:]]
    nm = {}
    for n in sexpr.children(tree, 'net'):
        if len(n) > 2 and not isinstance(n[1], list):
            try:
                nm[int(float(n[1]))] = str(n[2])
            except ValueError:
                pass
    pads = geom.pads(tree, nm)
    out = {}
    for p in pads:
        w = class_w.get(p.net)
        if not p.net or w is None:
            continue
        if any(l.startswith("*") for l in p.layers):   # through-hole: a pin with a hole, not a fine-pitch SMD exit
            continue
        for lay in [l for l in p.layers if not re.search(r"Paste|Mask|Silk|Adhes|Crt|Fab|Edge|User", l)]:
            near = [q for q in pads if q is not p and q.net != p.net and q.on_layer(lay)
                    and abs(q.x - p.x) < 4 and abs(q.y - p.y) < 4]
            fw = free_width(p, near, class_clr.get(p.net, 0.0))
            if fw < w - 1e-6:
                out[p.net] = min(out.get(p.net, math.inf), fw)
    return out


def _classes(text: str):
    """[(name, [net tokens], width_mm, clearance_mm, span)] of the DSN's classes."""
    n0 = text.find("(network")
    out = []
    for m in re.finditer(r"\(class\s", text[n0:]):
        s = n0 + m.start()
        e = _cls._match(text, s)
        body = text[s:e]
        h_end = _cls._open(body)
        toks = _TOK.findall(body[len("(class"):h_end])
        w = re.search(r"\(rule\s*\(width\s+([\d.]+)", body)
        c = re.search(r"\(clearance\s+([\d.]+)", body)
        if not toks or not w:
            continue
        out.append((toks[0], toks[1:], float(w.group(1)) / 1000.0, float(c.group(1)) / 1000.0 if c else 0.0, (s, e)))
    return out


def apply(text: str, tree, min_track_mm: float = 0.0, only: set | None = None, force: dict | None = None) -> tuple[str, dict]:
    """-> (DSN text with the walled nets moved to narrow copies of their class, info)."""
    info = {"nets": {}, "narrow_mm": None}
    if "(resolution um" not in text:
        return text, info
    cls = _classes(text)
    if not cls:
        return text, info
    narrow = max(min_track_mm, min(c[2] for c in cls))
    if force:   # E555: the widths come from the board's own .kicad_dru; no walled-pad test, no floor
        narrow = min(force.values())
    info["narrow_mm"] = narrow
    unq = lambda t: t[1:-1] if t.startswith('"') else t
    class_w, class_clr = {}, {}
    dflt = re.search(r"\(rule\b[^()]*(?:\([^()]*\)[^()]*)*?\(clearance\s+([\d.]+)", text)
    dclr = float(dflt.group(1)) / 1000.0 if dflt else 0.0
    for name, nets, w, c, _ in cls:
        if w > narrow + 1e-6:
            for t in nets:
                class_w[unq(t)] = w
                class_clr[unq(t)] = max(c, dclr)
    # the board parser's names: KiCad keeps "~{M1}" in the DSN and "~M1" in the board
    flat = {n.replace("{", "").replace("}", ""): n for n in class_w}
    if force:
        wn = {n: force[n] for n in flat if n in force and force[n] < class_w[flat[n]] - 1e-6}
    else:
        wn = walled_nets(tree, {k.replace("{", "").replace("}", ""): v for k, v in class_w.items()},
                         {k.replace("{", "").replace("}", ""): v for k, v in class_clr.items()})
    hit = {flat[n] for n in wn if n in flat}
    if only is not None:   # E413: only the committed nets
        hit = {n for n in hit if n in only}
    if not hit:
        return text, info
    for n in hit:
        info["nets"][n] = {"class_mm": class_w[n], "free_mm": round(wn[n.replace("{", "").replace("}", "")], 4), "narrow_mm": narrow}
    pieces = []
    for name, nets, w, c, (s, e) in cls:
        mv = [t for t in nets if unq(t) in hit]
        if not mv:
            continue
        body = text[s:e]
        h_end = _cls._open(body)
        tail = body[h_end:-1]
        keep = [t for t in nets if unq(t) not in hit]
        new = ["(class %s %s\n%s)" % (name, " ".join(keep), tail)] if keep else []
        t2 = re.sub(r"(\(rule\s*\(width\s+)[\d.]+", lambda m: m.group(1) + ("%g" % (narrow * 1000.0)), tail, count=1)
        new.append("(class %s_e231 %s\n%s)" % (name.strip('"'), " ".join(mv), t2))
        pieces.append((s, e, "\n    ".join(new)))
    out = text
    for s, e, rep in reversed(pieces):
        out = out[:s] + rep + out[e:]
    return out, info

