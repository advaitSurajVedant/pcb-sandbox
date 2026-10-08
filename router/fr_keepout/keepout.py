"""Netless copper on the board -> Specctra keepouts (so Freerouting cannot route through it) + the DSN patch.

Netless copper = board-level gr_* graphics and gr_text on a copper layer: they carry no net, KiCad's DSN export
omits them and Freerouting routes through them (a T1 short). Each becomes a keepout polygon over its bounding
box grown by `margin` mm on its own layer. Footprint-level copper graphics are not handled (they may overlap
their own pads; a keepout there could block pad escapes).
DSN units: um, y axis flipped (dsn_y = -y_mm * 1000).
"""
from __future__ import annotations

import re

from eval import geom, sexpr

DEFAULT_MARGIN = 0.35  # mm: clearance (0.25 in KiCad exports) + half a typical track width, rounded up


def _text_box(t):
    at = sexpr.find(t, "at")
    if at is None:
        return None
    x, y = float(at[1]), float(at[2])
    a = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
    eff = sexpr.find(t, "effects")
    font = sexpr.find(eff, "font") if eff is not None else None
    size = sexpr.find(font, "size") if font is not None else None
    h = float(size[1]) if size is not None else 1.0
    th = sexpr.find(font, "thickness") if font is not None else None
    th = float(th[1]) if th is not None else 0.15
    lines = str(t[1]).split("\n")
    tw = max(len(s) for s in lines) * h + th      # glyph advance <= 1.0 x size in KiCad's stroke font
    tl = len(lines) * h * 1.5 + th
    jn = sexpr.find(eff, "justify") if eff is not None else None
    just = [str(j) for j in jn[1:]] if jn is not None else []
    x0, x1, y0, y1 = -tw / 2, tw / 2, -tl / 2, tl / 2
    mirror = "mirror" in just
    if "left" in just:
        x0, x1 = (-tw, 0) if mirror else (0, tw)
    if "right" in just:
        x0, x1 = (0, tw) if mirror else (-tw, 0)
    if "top" in just:
        y0, y1 = 0, tl
    if "bottom" in just:
        y0, y1 = -tl, 0
    corners = [geom.transform(x, y, a, cx, cy) for cx in (x0, x1) for cy in (y0, y1)]
    xs, ys = [c[0] for c in corners], [c[1] for c in corners]
    return min(xs), min(ys), max(xs), max(ys)


def netless_items(tree, margin: float = DEFAULT_MARGIN) -> list[dict]:
    """[{layer, kind, uuid, box:(x0,y0,x1,y1) mm incl. margin}] for board-level copper text and graphics."""
    out = []
    for c in tree[1:]:
        h = sexpr.head(c) or ""
        if not h.startswith("gr_"):
            continue
        lay = sexpr.find(c, "layer")
        if lay is None or not str(lay[1]).endswith(".Cu"):
            continue
        half = 0.0
        if h == "gr_text":
            box = _text_box(c)
        else:
            pts = geom._graphic_points(c)
            if not pts:
                continue
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            box = (min(xs), min(ys), max(xs), max(ys))
            st = sexpr.find(c, "stroke")
            w = sexpr.find(st, "width") if st is not None else sexpr.find(c, "width")
            half = float(w[1]) / 2 if w is not None else 0.0
        if box is None:
            continue
        g = margin + half
        out.append({"layer": str(lay[1]), "kind": h, "uuid": geom.uuid_of(c),
                    "box": (box[0] - g, box[1] - g, box[2] + g, box[3] + g)})
    return out


def dsn_copper_layers(text: str) -> list[str]:
    """Names of the (structure) signal layers in DSN order (= KiCad copper order, top to bottom)."""
    s = text.index("(structure")
    r = text.find("(rule", s)
    block = text[s: r if r > 0 else len(text)]
    out = []
    for m in re.finditer(r'\(layer\s+("[^"]*"|[^\s()]+)\s*\(type\s+(\w+)\)', block):
        if m.group(2) == "signal":
            out.append(m.group(1).strip('"'))
    return out


def layer_map(dsn_layers: list[str]) -> dict[str, str]:
    """KiCad copper name -> DSN layer name: F.Cu first, In1..Inn, B.Cu last (zip with the DSN order)."""
    n = len(dsn_layers)
    if n == 0:
        return {}
    names = ["F.Cu"] + [f"In{i}.Cu" for i in range(1, n - 1)] + ["B.Cu"] if n > 1 else ["F.Cu"]
    return dict(zip(names, dsn_layers))


def keepout_lines(items, indent: str = "    ", lmap: dict[str, str] | None = None) -> str:
    lines = []
    for it in items:
        lay = (lmap or {}).get(it["layer"], it["layer"])
        if lmap is not None and it["layer"] not in lmap:
            continue  # layer absent from the DSN: Freerouting would crash on it
        x0, y0, x1, y1 = (round(v * 1000) for v in it["box"])
        pts = [(x0, -y0), (x1, -y0), (x1, -y1), (x0, -y1)]
        coords = " ".join(f"{x} {y}" for x, y in pts)
        lines.append(f'{indent}(keepout "" (polygon {lay if " " not in lay else chr(34) + lay + chr(34)} 0 {coords}))')
    return "\n".join(lines) + ("\n" if lines else "")


def patch_dsn(text: str, items) -> str:
    """Insert keepouts into the (structure ...) block, before its first '(rule'. No items: text unchanged."""
    if not items:
        return text
    s = text.index("(structure")
    r = text.index("\n    (rule", s)
    return text[: r + 1] + keepout_lines(items, lmap=layer_map(dsn_copper_layers(text))) + text[r + 1:]
