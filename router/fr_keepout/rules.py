"""E082: tell Freerouting the board's own rules (what the DSN export leaves out).

(a) pad-local clearance: a pad whose own (clearance X) beats the DSN's default clearance becomes a keepout box
    (pad bbox + X) on its copper layers. Only for pads without a net: a keepout would also block the pad's own net.
(b) via padstacks: KiCad reads size and drill back from the padstack NAME ("Via[0-1]_D:d_um"), so rename each to a
    legal pair: drill rounded UP to a whole um and >= min through-hole, D >= max(min via dia, drill + 2 x annular).
(c) board edge: pull the DSN boundary in by (copper-to-edge clearance - DSN clearance) when that is positive.
DSN units are um, y flipped.
"""
from __future__ import annotations

import math
import re

from eval import geom, sexpr

_NUM = re.compile(r"^-?[\d.]+$")


def default_clearance_um(text: str) -> float:
    m = re.search(r"\(rule\b[^()]*(?:\([^()]*\)[^()]*)*?\(clearance\s+([\d.]+)", text)
    return float(m.group(1)) if m else 0.0


def pad_clearance_items(tree, default_um: float, lmap: dict[str, str], min_excess_um: float = 0.0) -> tuple[list[dict], dict]:
    """(keepout items for keepout.keepout_lines, stats). Item: {layer, box:(x0,y0,x1,y1) mm}."""
    nm = geom.netmap(tree)
    items, stats = [], {"pads_with_local_clearance": 0, "keepouts": 0, "skipped_netted": 0}
    cu = [k for k in lmap]
    for fp in sexpr.children(tree, "footprint") + sexpr.children(tree, "module"):
        fcl = sexpr.find(fp, "clearance")
        fcl = float(fcl[1]) if fcl is not None and len(fcl) > 1 and _NUM.match(str(fcl[1])) else None
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) and _NUM.match(str(at[3])) else 0.0
        for p in sexpr.children(fp, "pad"):
            c = sexpr.find(p, "clearance")
            x = float(c[1]) if c is not None and len(c) > 1 and _NUM.match(str(c[1])) else fcl
            if x is None or x * 1000 <= default_um + 1e-6 + min_excess_um:
                continue
            stats["pads_with_local_clearance"] += 1
            if geom.net_of(p, nm):
                stats["skipped_netted"] += 1
                continue
            pat = sexpr.find(p, "at")
            px, py = geom.transform(fx, fy, fa, float(pat[1]), float(pat[2]))
            pa = float(pat[3]) if len(pat) > 3 and _NUM.match(str(pat[3])) else 0.0
            size = sexpr.find(p, "size")
            w, h = (float(size[1]), float(size[2])) if size is not None else (0.0, 0.0)
            a = math.radians(pa)
            hx = (abs(w * math.cos(a)) + abs(h * math.sin(a))) / 2
            hy = (abs(w * math.sin(a)) + abs(h * math.cos(a))) / 2
            lay = sexpr.find(p, "layers")
            specs = [str(s) for s in lay[1:]] if lay is not None else []
            on = [k for k in cu if any(geom._layer_match(s, k) for s in specs)]
            for k in on:
                items.append({"layer": k, "box": (px - hx - x, py - hy - x, px + hx + x, py + hy + x)})
                stats["keepouts"] += 1
    return items, stats


def _fmt(v: float) -> str:
    return str(int(v)) if abs(v - round(v)) < 1e-9 else f"{v:g}"


def legal_via_padstacks(text: str, minima: dict) -> tuple[str, list[dict]]:
    """Rename/resize every 'Via[..]_D:d_um' padstack to a legal (D, d). Returns (text, [{old,new,...}])."""
    min_d = minima.get("min_via_diameter", 0) * 1000
    min_drill = minima.get("min_through_hole_diameter", 0) * 1000
    ann = minima.get("min_via_annular_width", 0) * 1000
    names = list(dict.fromkeys(re.findall(r'"(Via\[[^"\]]*\]_[\d.]+:[\d.]+_um)"', text)))
    changes, mapping = [], {}
    for old in names:
        m = re.match(r'Via(\[[^\]]*\])_([\d.]+):([\d.]+)_um$', old)
        dia, drill = float(m.group(2)), float(m.group(3))
        nd = max(math.ceil(drill - 1e-6), math.ceil(min_drill - 1e-6))
        ndia = max(dia, min_d, nd + 2 * ann)
        if ndia > dia + 1e-6:  # raised: whole um, up
            ndia = math.ceil(ndia - 1e-6)
        new = f"Via{m.group(1)}_{_fmt(ndia)}:{_fmt(nd)}_um"
        mapping[old] = new
        changes.append({"old": old, "new": new, "dia": ndia, "drill": nd, "annular": (ndia - nd) / 2,
                        "changed": old != new})
    if not any(c["changed"] for c in changes):
        return text, changes
    # resize circles inside each padstack definition first (by old name), then rename everywhere
    for c in changes:
        pat = re.compile(r'\(padstack\s+"' + re.escape(c["old"]) + r'"(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)')
        text = pat.sub(lambda mm: re.sub(r"\(circle\s+(\S+)\s+[\d.]+",
                                         lambda q: f"(circle {q.group(1)} {_fmt(c['dia'])}", mm.group(0)), text)
    # protected existing vias keep their position; only the name changes
    for old, new in mapping.items():
        text = text.replace(f'"{old}"', f'"{new}"')
    # drop duplicate padstack definitions and duplicate names in (via ...) / use_via lists
    seen = set()

    def dedupe_def(mm):
        if mm.group(1) in seen:
            return ""
        seen.add(mm.group(1))
        return mm.group(0)

    text = re.sub(r'[ \t]*\(padstack\s+"(Via\[[^"]*)"(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)[ \t]*\n?', dedupe_def, text)

    def dedupe_list(mm):
        toks = list(dict.fromkeys(re.findall(r'"[^"]*"', mm.group(2))))
        return mm.group(1) + " ".join(toks) + ")"

    text = re.sub(r'(\(via\s+)((?:"Via\[[^"]*"\s*)+)\)', dedupe_list, text)
    return text, changes


def inset_boundary(text: str, edge_clearance_mm: float) -> tuple[str, float]:
    """Pull the (boundary (path pcb 0 ...)) in by (edge - DSN clearance) um. Rectilinear/convex outlines only:
    each vertex moves along the sum of its adjacent inward normals (miter). Returns (text, inset um; 0 = unchanged)."""
    extra = edge_clearance_mm * 1000 - default_clearance_um(text)
    if extra <= 1e-6:
        return text, 0.0
    m = re.search(r"(\(boundary\s*\(path\s+\S+\s+0\s+)([^)]*)(\))", text)
    if not m:
        return text, 0.0
    v = [float(t) for t in m.group(2).split()]
    pts = list(zip(v[0::2], v[1::2]))
    if len(pts) > 2 and pts[0] == pts[-1]:
        pts = pts[:-1]
    # drop collinear/duplicate points
    clean = []
    for p in pts:
        if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    pts = clean
    n = len(pts)
    if n < 3:
        return text, 0.0
    area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)) / 2
    sgn = 1.0 if area > 0 else -1.0  # ccw (in DSN frame) -> inside is left of each edge

    def normal(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        return (-dy / L * sgn, dx / L * sgn)

    out = []
    for i in range(n):
        n1, n2 = normal(pts[i - 1], pts[i]), normal(pts[i], pts[(i + 1) % n])
        # miter: solve for the offset point that is `extra` from both edges
        cross = n1[0] * n2[1] - n1[1] * n2[0]
        dot = n1[0] * n2[0] + n1[1] * n2[1]
        if abs(1 + dot) < 1e-6:
            return text, 0.0
        k = extra / (1 + dot)
        out.append((pts[i][0] + (n1[0] + n2[0]) * k, pts[i][1] + (n1[1] + n2[1]) * k))
    out.append(out[0])
    body = "  ".join(f"{_fmt(round(x, 1))} {_fmt(round(y, 1))}" for x, y in out)
    return text[: m.start(2)] + body + text[m.end(2):], extra


ENABLED = False  # set by `--board-rules`


def apply_board_rules(text: str, tree, minima: dict) -> tuple[str, dict]:
    """(a)+(b)+(c) on a DSN text; returns (text, info). Identity when not ENABLED."""
    if not ENABLED:
        return text, {}
    from router.fr_keepout import keepout
    lmap = keepout.layer_map(keepout.dsn_copper_layers(text))
    items, info = pad_clearance_items(tree, default_clearance_um(text), lmap)
    if items:
        text = keepout.patch_dsn(text, items)
    text, vias = legal_via_padstacks(text, minima)
    info["via_padstacks"] = vias
    text, info["boundary_inset_um"] = inset_boundary(text, minima.get("min_copper_edge_clearance", 0))
    return text, info


def margin_dsn(text: str, margin_mm: float) -> str:
    """E506 (a): add margin_mm to every clearance value in the DSN rules (um units)."""
    m = margin_mm * 1000
    return re.sub(r"\(clearance\s+([\d.]+)", lambda c: f"(clearance {_fmt(round(float(c.group(1)) + m, 3))}", text)


def scoped_pad_rules(text: str, tree, excess_mm: float = 0.3) -> tuple[str, dict]:
    """E506 (b): pad-local clearance as keepout rings, only unnetted pads whose own clearance beats the DSN default
    by more than excess_mm (P8000 slots 4.25 mm, ExG 0.77 mm pads). Everything else in the DSN stays."""
    from router.fr_keepout import keepout
    lmap = keepout.layer_map(keepout.dsn_copper_layers(text))
    items, info = pad_clearance_items(tree, default_clearance_um(text), lmap, excess_mm * 1000)
    return (keepout.patch_dsn(text, items) if items else text), info


def e508_scoped(text: str, tree, margin_mm: float = 0.005, excess_mm: float = 0.3) -> tuple[str, dict]:
    """E508: E506 arm B (pad rings + margin) only where the ring check fires (some pad's own clearance beats the DSN
    default by > excess_mm); else the DSN is returned unchanged (byte-identical to plain). Decided from the board itself."""
    new, info = scoped_pad_rules(text, tree, excess_mm)
    n = info.get("pads_with_local_clearance", 0)
    if not n:
        return text, {"fired": False, "pads_with_local_clearance": 0}
    if not margin_mm:  # E513: rings only, no margin
        return new, {"fired": True, "margin_mm": 0.0, **info}
    return margin_dsn(new, margin_mm), {"fired": True, "margin_mm": margin_mm, **info}
