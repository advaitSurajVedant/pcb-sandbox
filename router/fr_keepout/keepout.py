"""Netless copper on the board -> Specctra keepouts (so Freerouting cannot route through it) + the DSN patch.

Netless copper = board-level gr_* graphics and gr_text on a copper layer: they carry no net, KiCad's DSN export
omits them and Freerouting routes through them (a T1 short). Each becomes a keepout polygon over its bounding
box grown by `margin` mm on its own layer. Footprint-level copper graphics are not handled (they may overlap
their own pads; a keepout there could block pad escapes).
DSN units: um, y axis flipped (dsn_y = -y_mm * 1000).
"""
from __future__ import annotations

import math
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


def board_minima(pro_path) -> dict:
    """{min_track_width, min_clearance, min_via_diameter} in mm from a .kicad_pro (missing file/keys -> 0)."""
    import json
    from pathlib import Path
    try:
        r = json.loads(Path(pro_path).read_text())["board"]["design_settings"]["rules"]
    except (OSError, ValueError, KeyError):
        r = {}
    return {k: float(r.get(k) or 0) for k in ("min_track_width", "min_clearance", "min_via_diameter", "min_copper_edge_clearance",
                                          "min_through_hole_diameter", "min_via_annular_width")}


def clamp_dsn(text: str, minima: dict) -> str:
    """Raise every (rule (width w)) / (clearance c ...) in the DSN to the board minima, and via padstack
    circles to min_via_diameter. DSN units are um (resolution um 10)."""
    mw = minima.get("min_track_width", 0) * 1000
    mc = minima.get("min_clearance", 0) * 1000
    mv = minima.get("min_via_diameter", 0) * 1000

    def num(v):
        return str(int(v)) if float(v) == int(v) else f"{v:g}"

    def fix_rule(m):
        body = m.group(0)
        body = re.sub(r"\(width\s+([\d.]+)\)", lambda w: f"(width {num(max(float(w.group(1)), mw))})", body)
        return re.sub(r"\(clearance\s+([\d.]+)", lambda c: f"(clearance {num(max(float(c.group(1)), mc))}", body)

    # a rule block holds no nested parens beyond (type x) clauses: match one level of nesting
    text = re.sub(r"\(rule\b(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)", fix_rule, text)

    def fix_via(m):
        return re.sub(r"\(circle\s+(\S+)\s+([\d.]+)", lambda c: f"(circle {c.group(1)} {num(max(float(c.group(2)), mv))}", m.group(0))

    pad = r'\(padstack\s+"Via\[[^"]*"(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)'
    return re.sub(pad, fix_via, text) if mv else text


def pad_to_mask_mm(pcb_path) -> float:
    """v22: the board's pad_to_mask_clearance in mm (the .kicad_pcb setup block); missing = 0."""
    try:
        with open(pcb_path, errors="replace") as f:
            head = f.read(400000)
    except OSError:
        return 0.0
    m = re.search(r"\(pad_to_mask_clearance\s+([-\d.]+)\)", head)
    return float(m.group(1)) if m else 0.0


def smallest_untyped_clearance(text: str) -> float | None:
    """v22: the smallest untyped '(clearance N)' rule of a DSN, in mm (None when there is none)."""
    v = [float(x) for x in re.findall(r"\(clearance\s+([\d.]+)\s*\)", text)]
    return min(v) / 1000 if v else None


def mask_clearance_floor(text: str, mask_mm: float) -> float:
    """v22 (--mask-clearance): the min_clearance floor in mm for this run, 0 when the run stays v21.
    Strict class only: mask margin above the DSN's smallest untyped clearance; the floor is margin + 0.01 mm."""
    c = smallest_untyped_clearance(text)
    if c is None or not mask_mm > c + 0.0005:
        return 0.0
    return mask_mm + 0.01


def own_rule_floor(text: str, mask_mm: float, pro_path) -> float:
    """E464 (env PCB_E464=1, default off): the floor from the board's own rule instead of mask margin + 0.01 mm.
    Own rule = the larger of the DSN's smallest untyped clearance (net class, already clamped to min_clearance) and
    the project's solder_mask_min_width. Used only when it is below the v22 floor; else the v22 floor stays. 0 when v22 gives 0."""
    import json
    from pathlib import Path
    f = mask_clearance_floor(text, mask_mm)
    if not f:
        return 0.0
    c = smallest_untyped_clearance(text) or 0.0
    try:
        smw = float(json.loads(Path(pro_path).read_text())["board"]["design_settings"]["rules"].get("solder_mask_min_width") or 0)
    except (OSError, ValueError, KeyError):
        smw = 0.0
    own = max(c, smw)
    return round(own, 4) if own < f else f


_ALL_LAYER_KEEPOUT = re.compile(r'(\(keepout\s+"[^"]*"\s+\(polygon\s+signal\s+\S+\s+)([^()]*)(\))')


def inflate_edge_keepouts(text: str, edge_clearance_mm: float) -> tuple[str, int]:
    """v14 (pcb-oke): KiCad exports Edge.Cuts holes/slots as all-layer keepouts ('polygon signal') with no edge
    margin, so Freerouting keeps only the DSN clearance (often 0.2) from them while the project requires
    min_copper_edge_clearance (0.5): a copper_edge_clearance error, legalize deletes the track and the connection
    is lost. Grow each convex all-layer polygon outward from its centroid by (edge - DSN default clearance).
    Returns (text, polygons grown)."""
    m = re.search(r"\(rule\b[^()]*(?:\([^()]*\)[^()]*)*?\(clearance\s+([\d.]+)", text)
    clr = float(m.group(1)) if m else 0.0
    extra = edge_clearance_mm * 1000 - clr
    if extra <= 0:
        return text, 0
    n = 0

    def grow(mt):
        nonlocal n
        v = [float(x) for x in mt.group(2).split()]
        pts = list(zip(v[0::2], v[1::2]))
        if len(pts) < 3 or not _convex(pts):
            return mt.group(0)
        cx, cy = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        out = []
        for x, y in pts:
            d = math.hypot(x - cx, y - cy) or 1.0
            out += [round(x + (x - cx) / d * extra, 1), round(y + (y - cy) / d * extra, 1)]
        n += 1
        return mt.group(1) + " ".join(f"{o:g}" for o in out) + mt.group(3)

    return _ALL_LAYER_KEEPOUT.sub(grow, text), n


def _convex(pts) -> bool:
    sgn = 0
    for i in range(len(pts)):
        a, b, c = pts[i], pts[(i + 1) % len(pts)], pts[(i + 2) % len(pts)]
        z = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if abs(z) > 1e-9:
            s = 1 if z > 0 else -1
            if sgn and s != sgn:
                return False
            sgn = s
    return True


def clamp_ses(text: str, min_track_width_mm: float) -> tuple[str, int]:
    """Widen every wire (path <layer> <w> ...) narrower than the board minimum (Freerouting necks traces down
    at fine-pitch pads: stickhub wrote 112.4 um for a 150 um class). SES unit: 'resolution um 10' = 0.1 um.
    Returns (text, number of wires widened). Clearance fallout is left to the legalize pass."""
    m = re.search(r"\(resolution\s+um\s+(\d+)\)", text)
    if not m or min_track_width_mm <= 0:
        return text, 0
    lo = min_track_width_mm * 1000 * int(m.group(1))
    n = 0

    def fix(p):
        nonlocal n
        w = float(p.group(2))
        if w < lo - 1e-6:
            n += 1
            return f"{p.group(1)}{lo:g}"
        return p.group(0)

    return re.sub(r"(\(path\s+(?:\"[^\"]*\"|\S+)\s+)([\d.]+)", fix, text), n


def dsn_class_widths(dsn_text: str) -> dict:
    """{net name: class width in mm} from the DSN's (class NAME net... (circuit ..) (rule (width W) ..)) blocks.
    DSN unit 'resolution um 10': widths are written in um."""
    res = re.search(r"\(resolution\s+um\s+(\d+)\)", dsn_text)
    if not res:
        return {}
    out = {}
    tok = r"\"[^\"]*\"|[^\s()]+"
    for m in re.finditer(r"\(class\s+(?:" + tok + r")((?:\s+(?:" + tok + r"))*)\s*(\(.*?\)\s*\)\s*)\)", dsn_text, re.S):
        w = re.search(r"\(rule\s*\(width\s+([\d.]+)", m.group(2))
        if not w:
            continue
        for n in re.findall(tok, m.group(1)):
            out[n.strip('"')] = float(w.group(1)) / 1000.0
    return out


def widen_ses_to_class(ses_text: str, dsn_text: str, legacy: bool = True) -> tuple[str, int]:
    """v25 (pcb-qckl): Freerouting writes some wires a few um narrower than the net's class width (0.2498 for 0.254).
    v41 (E169): a wire within 10 um of the class width goes to it; a thinner one (Freerouting necked it to fit between
    pins) is widened only as far as the board clearance to other nets' wires, vias and pads allows (widen_gap).
    E208: the default is the v25 rule again (legacy=True), as in v40; the E169 gap rule needs legacy=False.
    legacy=True: the v25 rule, every wire to the class width. Returns (text, wires widened)."""
    cw = dsn_class_widths(dsn_text)
    m = re.search(r"\(resolution\s+um\s+(\d+)\)", ses_text)
    if not cw or not m:
        return ses_text, 0
    if not legacy:
        from router.fr_keepout import widen_gap
        txt, st = widen_gap.widen_necked(ses_text, dsn_text, cw)
        return txt, st["full"] + st["partial"]
    unit = int(m.group(1)) * 1000
    n = 0
    parts = re.split(r"(?=\(net\s)", ses_text)
    for i, p in enumerate(parts):
        h = re.match(r"\(net\s+(\"[^\"]*\"|[^\s()]+)", p)
        if not h or h.group(1).strip('"') not in cw:
            continue
        lo = cw[h.group(1).strip('"')] * unit

        def fix(q, lo=lo):
            nonlocal n
            if float(q.group(2)) < lo - 1e-6:
                n += 1
                return f"{q.group(1)}{lo:g}"
            return q.group(0)

        parts[i] = re.sub(r"(\(path\s+(?:\"[^\"]*\"|\S+)\s+)([\d.]+)", fix, p)
    return "".join(parts), n


def patch_dsn(text: str, items) -> str:
    """Insert keepouts into the (structure ...) block, before its first '(rule'. No items: text unchanged."""
    if not items:
        return text
    s = text.index("(structure")
    r = text.index("\n    (rule", s)
    return text[: r + 1] + keepout_lines(items, lmap=layer_map(dsn_copper_layers(text))) + text[r + 1:]


def permissive_zone_polygons(tree) -> list[frozenset]:
    """Point sets (DSN um, y flipped) of rule-area zones that allow tracks and vias (e.g. KiCad placement areas).
    KiCad's DSN export turns them into full keepouts anyway, which blocks all routing inside (v4, pcb-234)."""
    out = []
    for z in tree[1:]:
        if sexpr.head(z) != "zone":
            continue
        ko = sexpr.find(z, "keepout")
        if ko is None:
            continue
        flags = dict((sexpr.head(f), str(f[1])) for f in ko[1:] if isinstance(f, list) and len(f) > 1)
        if flags.get("tracks") != "allowed" or flags.get("vias") != "allowed":
            continue
        poly = sexpr.find(z, "polygon")
        pts = sexpr.find(poly, "pts") if poly is not None else None
        if pts is None:
            continue
        out.append(frozenset((round(float(p[1]) * 1000), -round(float(p[2]) * 1000))
                             for p in pts[1:] if isinstance(p, list) and sexpr.head(p) == "xy"))
    return out


def strip_permissive_keepouts(text: str, polys) -> tuple[str, int]:
    """Remove DSN (keepout "" (polygon ...)) entries whose points equal a permissive zone polygon."""
    if not polys:
        return text, 0
    n = 0

    def fix(m):
        nonlocal n
        nums = [int(float(v)) for v in m.group(1).split()]
        pts = frozenset(zip(nums[0::2], nums[1::2]))
        if any(pts == p for p in polys):
            n += 1
            return ""
        return m.group(0)

    pat = r'[ \t]*\(keepout\s+"[^"]*"\s*\(polygon\s+(?:"[^"]*"|\S+)\s+\d+\s+([-\d.\s]+)\)\s*\)[ \t]*\n?'
    return re.sub(pat, fix, text), n


def power_layers_to_signal(text: str) -> tuple[str, int]:
    """KiCad exports a copper layer typed "power" in the .kicad_pcb as (type power); Freerouting then treats it as
    a plane and never routes on it (complex_hierarchy: F.Cu unused, 36 connections open). Make it a signal layer
    unless the DSN really assigns a (plane ...) to it. Returns (text, layers changed)."""
    import re
    n = 0

    def fix(m):
        nonlocal n
        if re.search(r"\(plane\s+\S+\s+\(polygon\s+" + re.escape(m.group(1)) + r"\s", text):
            return m.group(0)
        n += 1
        return m.group(0).replace("(type power)", "(type signal)")
    return re.sub(r"\(layer\s+(\S+)\s+\(type power\)", fix, text), n
