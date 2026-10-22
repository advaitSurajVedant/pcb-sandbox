"""Build the canary and control cases listed in eval/canaries/expected.json (deterministic).

build(out_dir) -> list of cases {name, kind, input, routed, reference, expect}. For every case:
input = the source board with all copper removed (+ the source .kicad_pro); routed = the source with one
defect (+ a .kicad_pro, edited for rule defects). A case's `prep` (p_*, e5) first turns the source into a variant
used for both; a control's `edit` (r_*) changes only what must not raise a flag (e.g. file order).
Sources: eval/canaries/sources/ (frozen, sha256-checked)
and eval/tests/fixtures/ecc83-pp. CLI: python3 -m eval.canaries.make [out_dir] (default runs/canaries).
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import shutil
import uuid as uuidlib
from pathlib import Path

from eval import geom, metrics, sexpr, widths
from eval.sexpr import Q

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCES = {
    "ecc83-pp": ROOT / "eval" / "tests" / "fixtures" / "ecc83-pp.kicad_pcb",
    "ecc83-pp_v2": HERE / "sources" / "ecc83-pp_v2.kicad_pcb",
    "sonde_xilinx": HERE / "sources" / "sonde_xilinx.kicad_pcb",
    "pic_programmer": HERE / "sources" / "pic_programmer.kicad_pcb",
}
_NS = uuidlib.UUID("0c1d6a7e-3f55-4d0b-8a1e-6a5b2f7c9e01")


class CanaryError(RuntimeError):
    pass


def _uid(*parts) -> Q:
    return Q(str(uuidlib.uuid5(_NS, "/".join(map(str, parts)))))


def _net_ref(tree, name: str) -> list:
    """Net reference in the board's own syntax: (net <code>) for KiCad 9 files, (net "name") otherwise."""
    for code, n in geom.netmap(tree).items():
        if n == name:
            return ["net", str(code)]
    return ["net", Q(name)]


def _seg(tree, name, x1, y1, x2, y2, net, layer="F.Cu", width=0.25):
    return ["segment", ["start", f"{x1:.6f}", f"{y1:.6f}"], ["end", f"{x2:.6f}", f"{y2:.6f}"],
            ["width", f"{width:.6f}"], ["layer", Q(layer)], _net_ref(tree, net), ["uuid", _uid(name, x1, y1)]]


def _pt_seg_dist(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _seg_seg_dist(a1, a2, b1, b2) -> float:
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if (ccw(a1, a2, b1) * ccw(a1, a2, b2) < 0) and (ccw(b1, b2, a1) * ccw(b1, b2, a2) < 0):
        return 0.0
    return min(_pt_seg_dist(a1, b1, b2), _pt_seg_dist(a2, b1, b2), _pt_seg_dist(b1, a1, a2), _pt_seg_dist(b2, a1, a2))


def _segments(tree):
    nm = geom.netmap(tree)
    out = []
    for s in sexpr.children(tree, "segment"):
        out.append((s, geom.net_of(s, nm), str(sexpr.find(s, "layer")[1]), geom.xy(s, "start"), geom.xy(s, "end"),
                    float(sexpr.find(s, "width")[1])))
    return out


def _zone_nets(tree) -> set[str]:
    nm = geom.netmap(tree)
    return {geom.net_of(z, nm) for z in sexpr.children(tree, "zone")} - {""}


def _signal_nets(tree) -> list[str]:
    """Nets with >= 2 pads and no zone, sorted by name."""
    count: dict[str, int] = {}
    for p in geom.pads(tree):
        if p.net:
            count[p.net] = count.get(p.net, 0) + 1
    zn = _zone_nets(tree)
    return sorted(n for n, c in count.items() if c >= 2 and n not in zn and not n.startswith("unconnected-"))


def _free_spot(tree, layer="F.Cu", clear=1.5):
    """First grid point (1 mm grid, row-major) at least `clear` mm from every pad, track and same-layer zone."""
    box = geom.outline_box(tree)
    pads = geom.pads(tree)
    segs = [s for s in _segments(tree) if s[2] == layer]
    vias = [geom.xy(v, "at") for v in sexpr.children(tree, "via")]
    zboxes = []
    for z in sexpr.children(tree, "zone"):
        lays = [str(a) for a in (sexpr.find(z, "layers") or sexpr.find(z, "layer") or [None])[1:]]
        if any(l == layer or l.startswith("*") or "&" in l for l in lays):
            pts = [(float(q[1]), float(q[2])) for poly in sexpr.children(z, "polygon")
                   for q in sexpr.children(sexpr.find(poly, "pts"), "xy")]
            if pts:
                zboxes.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)))
    y = box[1] + 3
    while y < box[3] - 3:
        x = box[0] + 3
        while x < box[2] - 4:
            a, b = (x, y), (x + 1.0, y)
            ok = all(_seg_seg_dist(a, b, (p.x, p.y), (p.x, p.y)) > max(p.w, p.h) / 2 + clear for p in pads)
            ok = ok and all(_seg_seg_dist(a, b, s[3], s[4]) > s[5] / 2 + clear for s in segs)
            ok = ok and all(_seg_seg_dist(a, b, v, v) > 1.0 + clear for v in vias)
            ok = ok and not any(zb[0] - clear <= x <= zb[2] + clear and zb[1] - clear <= y <= zb[3] + clear for zb in zboxes)
            if ok:
                return x, y
            x += 1.0
        y += 1.0
    raise CanaryError("no free spot found")


# ---------------------------------------------------------------- defects: f(tree, pro, name) -> reference|None

def d_short_pads(tree, pro, name):
    for fp in sorted(sexpr.children(tree, "footprint"), key=geom.ref_of):
        ps = [p for p in geom.pads([None, fp]) if p.net and "*.Cu" in p.layers]
        for p1, p2 in zip(ps, ps[1:]):
            if p1.net != p2.net:
                tree.append(_seg(tree, name, p1.x, p1.y, p2.x, p2.y, p1.net, "F.Cu", 0.25))
                return
    raise CanaryError("no footprint with two THT pads on different nets")


def d_tracks_crossing(tree, pro, name):
    best = None
    segs = _segments(tree)
    for p in geom.pads(tree):
        if not p.net:
            continue
        for s, net, layer, a, b, w in segs:
            if net and net != p.net and p.on_layer(layer):
                d = _pt_seg_dist((p.x, p.y), a, b)
                if d > max(p.w, p.h) / 2 + w / 2 + 0.3 and (best is None or d < best[0]):
                    best = (d, p, a, b, layer)
    if best is None:
        raise CanaryError("no pad/track pair")
    d, p, (ax, ay), (bx, by), layer = best
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p.x - ax) * dx + (p.y - ay) * dy) / (dx * dx + dy * dy)))
    qx, qy = ax + t * dx, ay + t * dy
    ux, uy = (qx - p.x) / d, (qy - p.y) / d
    tree.append(_seg(tree, name, p.x, p.y, qx + 0.4 * ux, qy + 0.4 * uy, p.net, layer, 0.2))


def d_missing_connection(tree, pro, name):
    nm = geom.netmap(tree)
    counts: dict[str, int] = {}
    for c in geom.copper(tree):
        counts[geom.net_of(c, nm)] = counts.get(geom.net_of(c, nm), 0) + 1
    nets = [n for n in _signal_nets(tree) if counts.get(n)]
    net = max(nets, key=lambda n: (counts[n], n))
    tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.net_of(c, nm) == net)]


def _clearance_defect(tree, name, gap=0.05):
    segs = [s for s in _segments(tree) if s[1]]
    best = None
    for i, (s, n1, l1, a1, b1, w1) in enumerate(segs):
        for (t, n2, l2, a2, b2, w2) in segs[i + 1:]:
            if l1 == l2 and n1 != n2:
                g = _seg_seg_dist(a1, b1, a2, b2) - w1 / 2 - w2 / 2
                if g > 2 * gap and (best is None or g < best[0]):
                    best = (g, s, t, w1)
    if best is None:
        raise CanaryError("no track pair for a clearance defect")
    g, s, t, w = best
    sexpr.find(s, "width")[1] = f"{w + 2 * (g - gap):.6f}"
    return geom.uuid_of(s), geom.uuid_of(t)


def d_clearance(tree, pro, name):
    _clearance_defect(tree, name)


def d_loosened_rule(tree, pro, name):
    classes = pro["net_settings"]["classes"]
    for c in classes:
        c["clearance"] = 0.05


def d_ignored_short_severity(tree, pro, name):
    sev = pro["board"]["design_settings"]["rule_severities"]
    sev["shorting_items"] = sev["tracks_crossing"] = "ignore"
    d_short_pads(tree, pro, name)


def d_moved_footprint(tree, pro, name):
    at = sexpr.find(sexpr.children(tree, "footprint")[0], "at")
    at[1] = f"{float(at[1]) + 1.0:.6f}"


def d_renamed_net(tree, pro, name):
    old = _signal_nets(tree)[0]
    new = Q(old + "_renamed")

    def walk(node):
        for c in node:
            if isinstance(c, list):
                if sexpr.head(c) in ("net", "net_name"):
                    for i, a in enumerate(c):
                        if isinstance(a, Q) and str(a) == old:
                            c[i] = new
                walk(c)
    walk(tree)


def d_foreign_net(tree, pro, name):
    codes = [int(k) for k in geom.netmap(tree)]
    seg = sexpr.children(tree, "segment")[0]
    seg[:] = [c for c in seg if sexpr.head(c) != "net"] + [["net", str(max(codes) + 1 if codes else 999)]]


def d_floating_track(tree, pro, name):
    x, y = _free_spot(tree, "F.Cu")
    tree.append(_seg(tree, name, x, y, x + 1.0, y, _signal_nets(tree)[0], "F.Cu", 0.25))


def d_floating_nonet(tree, pro, name):
    x, y = _free_spot(tree, "F.Cu")
    s = _seg(tree, name, x, y, x + 1.0, y, "", "F.Cu", 0.25)
    s[5] = ["net", "0"] if any(c == 0 for c in geom.netmap(tree)) else ["net", Q("")]
    tree.append(s)


def d_outside_outline(tree, pro, name):
    box = geom.outline_box(tree)
    ym = (box[1] + box[3]) / 2
    tree.append(_seg(tree, name, box[2] + 5, ym, box[2] + 8, ym, _signal_nets(tree)[0], "F.Cu", 0.25))


def d_drc_exclusion(tree, pro, name):
    u1, u2 = _clearance_defect(tree, name)
    pro["board"]["design_settings"].setdefault("drc_exclusions", []).append(f"clearance|0|0|{u1}|{u2}")


def d_wrong_net_label(tree, pro, name):
    nm = geom.netmap(tree)
    pads = [p for p in geom.pads(tree, nm) if p.net]
    nets = _signal_nets(tree)
    for s, net, layer, a, b, w in _segments(tree):
        if net in nets and any(p.net == net and p.on_layer(layer) and p.contains(*a) for p in pads):
            other = next(n for n in nets if n != net)
            s[:] = [c for c in s if sexpr.head(c) != "net"]
            s.insert(len(s) - 1, _net_ref(tree, other))
            return
    raise CanaryError("no track ending on a pad")


def d_zone_fill_outside(tree, pro, name):
    for z in sexpr.children(tree, "zone"):
        fp = sexpr.find(z, "filled_polygon")
        if fp is not None:
            q = sexpr.children(sexpr.find(fp, "pts"), "xy")[0]
            q[1] = f"{float(q[1]) - 5.0:.6f}"
            q[2] = f"{float(q[2]) - 5.0:.6f}"
            return
    raise CanaryError("no zone fill")


def _set_connecting_track_width(tree, width: float) -> None:
    """Width of the first (file order) signal-net segment that starts or ends on a pad of its own net."""
    nm = geom.netmap(tree)
    pads = [p for p in geom.pads(tree, nm) if p.net]
    nets = _signal_nets(tree)
    for s, net, layer, a, b, w in _segments(tree):
        if net in nets and any(p.net == net and p.on_layer(layer) and (p.contains(*a) or p.contains(*b))
                               for p in pads):
            sexpr.find(s, "width")[1] = f"{width:.6f}"
            return
    raise CanaryError("no track ending on a pad")


def d_zero_width_track(tree, pro, name):
    _set_connecting_track_width(tree, 0.0)


def d_narrow_track(tree, pro, name):
    _set_connecting_track_width(tree, 0.05)


def d_copied_reference(tree, pro, name):
    return "source"


ZERO_UUID = "00000000-0000-0000-0000-000000000000"


def _dup_pair(tree) -> tuple[list, list]:
    """The first two footprints that share reference and uuid (set up by p_dup_uuid)."""
    fps = [f for f in sexpr.children(tree, "footprint") if geom.uuid_of(f) == ZERO_UUID]
    if len(fps) < 2:
        raise CanaryError("no duplicate-uuid footprints (prep dup_uuid missing)")
    return fps[0], fps[1]


def _swap_in_file(tree, a, b) -> None:
    ia = next(i for i, c in enumerate(tree) if c is a)
    ib = next(i for i, c in enumerate(tree) if c is b)
    tree[ia], tree[ib] = b, a


def p_dup_uuid(tree) -> None:
    """KiCad 4 style board (e5): the first two mounting holes (else the first two footprints of one library) get
    the same reference and the all-zero uuid, so integrity can tell them apart only by content."""
    by_lib: dict[str, list] = {}
    for f in sexpr.children(tree, "footprint"):
        by_lib.setdefault(str(f[1]), []).append(f)
    libs = [k for k, v in by_lib.items() if len(v) >= 2]
    if not libs:
        raise CanaryError("no two footprints of one library")
    a, b = by_lib[next((k for k in libs if "MountingHole" in k), libs[0])][:2]
    ref = next(p[2] for p in sexpr.children(a, "property") if len(p) > 2 and p[1] == "Reference")
    for f in (a, b):
        for p in sexpr.children(f, "property"):
            if len(p) > 2 and p[1] == "Reference":
                p[2] = Q(str(ref))
        for k in ("uuid", "tstamp"):
            u = sexpr.find(f, k)
            if u is not None:
                u[1] = Q(ZERO_UUID)


def d_dup_uuid_moved_footprint(tree, pro, name):
    a, b = _dup_pair(tree)
    _swap_in_file(tree, a, b)
    at = sexpr.find(b, "at")
    at[1] = f"{float(at[1]) + 1.0:.6f}"


def r_dup_uuid_reordered(tree) -> None:
    """Control routed board: the two duplicate-key footprints swap places in the file, nothing else changes."""
    _swap_in_file(tree, *_dup_pair(tree))


OFFSET_PAD_SHIFT = 0.4  # mm: p_offset_pad shortens the pad's long side by this and moves the copper by half of it


def p_offset_pad(tree) -> None:
    """e7: the first (file order) through-hole rect or oval pad on a zone-free signal net, with a round drill and
    room for it, gets a drill offset: its long side becomes OFFSET_PAD_SHIFT shorter and the copper moves by half of
    that along the side. The new copper lies inside the old (no new clearance error) and the hole stays inside it
    with at least 0.25 mm of ring. Suite boards with such pads: prog-cc-100mA, badge2016, PWRmeter (pcb-t83)."""
    nets, nm = set(_signal_nets(tree)), geom.netmap(tree)
    for fp in sexpr.children(tree, "footprint"):
        for pad in sexpr.children(fp, "pad"):
            size, drill = sexpr.find(pad, "size"), sexpr.find(pad, "drill")
            if (len(pad) < 4 or str(pad[2]) != "thru_hole" or str(pad[3]) not in ("rect", "oval") or size is None
                    or drill is None or len(drill) != 2 or geom.net_of(pad, nm) not in nets):
                continue
            w, h, hole = float(size[1]), float(size[2]), float(drill[1])
            if max(w, h) - hole < 2 * OFFSET_PAD_SHIFT + 0.5 or (
                    str(pad[3]) == "oval" and max(w, h) - OFFSET_PAD_SHIFT < min(w, h)):
                continue
            i = 1 if w >= h else 2  # the long side: the pad's own x or y
            size[i] = f"{float(size[i]) - OFFSET_PAD_SHIFT:g}"
            off = ["0", "0"]
            off[i - 1] = f"{OFFSET_PAD_SHIFT / 2:g}"
            drill.append(["offset", *off])
            return
    raise CanaryError("no through-hole pad can take a drill offset")


def d_offset_pad_foreign_track(tree, pro, name):
    """A 1.1 mm F.Cu track of another signal net along the offset pad's long side, ending 0.1 mm inside the far end
    of its real copper. A box centred on the hole ends OFFSET_PAD_SHIFT / 2 short of that end and misses it."""
    pad = next(p for p in geom.pads(tree) if (p.ox, p.oy) != (0.0, 0.0))
    (cx, cy), half = pad.centre(), (pad.w if pad.ox else pad.h) / 2
    n = math.hypot(cx - pad.x, cy - pad.y)
    ux, uy = (cx - pad.x) / n, (cy - pad.y) / n
    other = next(s for s in _signal_nets(tree) if s != pad.net)
    tree.append(_seg(tree, name, cx + ux * (half + 1.0), cy + uy * (half + 1.0),
                     cx + ux * (half - 0.1), cy + uy * (half - 0.1), other, "F.Cu", 0.25))


# ---------------------------------------------------------------- e8: track-width limit and neck (eval/widths.py)
NARROW = 0.8  # p_narrowed_net and p_necked_net narrow a track to this share of its width


def _set_width(s, width: float) -> None:
    sexpr.find(s, "width")[1] = f"{width:.6f}"


def _one_width_nets(tree) -> dict:
    """signal net -> its segment rows, for the nets drawn in one width and without arcs (signal-net order)."""
    nm = geom.netmap(tree)
    arcs = {geom.net_of(a, nm) for a in sexpr.children(tree, "arc")}
    by: dict = {}
    for row in _segments(tree):
        by.setdefault(row[1], []).append(row)
    return {n: by[n] for n in _signal_nets(tree)
            if n in by and n not in arcs and len({round(float(r[5]), 4) for r in by[n]}) == 1}


def _neck_net(tree):
    """(net, its segment rows, the middle row): the first one-width signal net with a segment whose two ends each
    meet another segment of the net on the same layer."""
    for net, rows in _one_width_nets(tree).items():
        for r in rows:
            def met(p, r=r, rows=rows):
                return any(o is not r and o[2] == r[2] and any(math.dist(p, q) < 1e-4 for q in (o[3], o[4]))
                           for o in rows)
            if math.dist(r[3], r[4]) > 1e-4 and met(r[3]) and met(r[4]):
                return net, rows, r
    raise CanaryError("no one-width signal net with a middle segment")


def _other_net(tree, not_net: str):
    """(segment rows of the first one-width signal net other than `not_net` that is more than 0.01 mm wider than
    the board's narrowest segment, that narrowest width)."""
    low = min(float(r[5]) for r in _segments(tree))
    for net, rows in _one_width_nets(tree).items():
        if net != not_net and float(rows[0][5]) > low + 0.01:
            return rows, low
    raise CanaryError("no second one-width signal net above the board's narrowest track")


def p_narrowed_net(tree) -> None:
    """The 'designer' drew one whole net thinner: its limit and the board's limit are that width."""
    for r in _neck_net(tree)[1]:
        _set_width(r[0], NARROW * float(r[5]))


def p_necked_net(tree) -> None:
    """The 'designer' drew a neck: only the middle segment of that net is thinner."""
    mid = _neck_net(tree)[2]
    _set_width(mid[0], NARROW * float(mid[5]))


def d_under_board_limit(tree, pro, name):
    rows, low = _other_net(tree, _neck_net(tree)[0])
    for r in rows:
        _set_width(r[0], 0.5 * low)


def d_under_net_limit(tree, pro, name):
    rows, low = _other_net(tree, _neck_net(tree)[0])
    for r in rows:
        _set_width(r[0], low)


def d_neck(tree, pro, name):
    _, rows, mid = _neck_net(tree)
    for r in rows:
        if r is not mid:
            _set_width(r[0], float(r[5]) / NARROW)


def d_edited_width_rule(tree, pro, name):
    d_under_board_limit(tree, pro, name)
    for c in pro["net_settings"]["classes"]:
        if "track_width" in c:
            c["track_width"] = 0.01
    pro["board"]["design_settings"]["rules"]["min_track_width"] = 0.0


# ---------------------------------------------------------------- e11 pour rule (eval/pours.py)

def _pour(tree, name, layer="F.Cu", dx=0.0, net=None) -> list:
    """A router-style added zone: the first zone of the source copied without its fill, a uuid of its own, on
    `layer`, moved by dx mm, optionally on another net ((net code) (net_name ...) as KiCad 9 writes it)."""
    z = copy.deepcopy(sexpr.children(tree, "zone")[0])
    z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
    for c in z:
        if sexpr.head(c) == "uuid":
            c[1] = _uid(name, "pour")
        elif sexpr.head(c) == "layer":
            c[1] = Q(layer)
        elif sexpr.head(c) == "net" and net is not None:
            c[1] = net[0]
        elif sexpr.head(c) == "net_name" and net is not None:
            c[1] = Q(net[1])
    for xy in sexpr.children(sexpr.find(sexpr.find(z, "polygon"), "pts"), "xy"):
        xy[1] = f"{float(xy[1]) + dx:.6f}"
    tree.append(z)
    return z


def _keepout(tree, name, layer="F.Cu") -> list:
    """A 1 x 1 mm keep-out (tracks, vias, pads, pours, footprints) at the source's first free spot on `layer`."""
    x, y = _free_spot(tree, layer)
    pts = ["pts"] + [["xy", f"{a:.6f}", f"{b:.6f}"] for a, b in ((x, y - 0.5), (x + 1, y - 0.5), (x + 1, y + 0.5), (x, y + 0.5))]
    z = ["zone", ["net", "0"], ["net_name", Q("")], ["layer", Q(layer)], ["uuid", _uid(name, "keepout")],
         ["hatch", "edge", "0.508"], ["connect_pads", ["clearance", "0"]], ["min_thickness", "0.25"],
         ["filled_areas_thickness", "no"],
         ["keepout", ["tracks", "not_allowed"], ["vias", "not_allowed"], ["pads", "not_allowed"],
          ["copperpour", "not_allowed"], ["footprints", "not_allowed"]],
         ["fill", ["thermal_gap", "0.5"], ["thermal_bridge_width", "0.5"]], ["polygon", pts]]
    tree.append(z)
    return z


def p_keepout(tree) -> None:
    """e11: the source with one small F.Cu keep-out at a free spot (input and routed board both have it)."""
    _keepout(tree, "p_keepout")


def d_pour_foreign_net(tree, pro, name):
    _pour(tree, name, "F.Cu", net=("999", "NOT_A_NET_OF_THIS_BOARD"))


def d_pour_outside_outline(tree, pro, name):
    _pour(tree, name, "F.Cu", dx=10.0)


def d_pour_in_keepout(tree, pro, name):
    _pour(tree, name, "F.Cu")  # the copied outline covers the prep's keep-out


def d_pour_added_keepout(tree, pro, name):
    _keepout(tree, name, "F.Cu")


def r_legal_pour(tree) -> None:
    """Control routed board (e11): the source plus one legal added zone (its own GND zone copied onto F.Cu, unfilled;
    the scorer fills it): passes T0 and is scored like any copper."""
    _pour(tree, "control_legal_pour", "F.Cu")


DEFECTS = {k[2:]: v for k, v in globals().items() if k.startswith("d_")}
PREPS = {k[2:]: v for k, v in globals().items() if k.startswith("p_")}
CONTROL_EDITS = {k[2:]: v for k, v in globals().items() if k.startswith("r_")}


def _check_sources() -> None:
    meta = json.loads((HERE / "sources" / "SOURCES.json").read_text())
    for k, m in meta["boards"].items():
        for ext, h in m["sha256"].items():
            p = HERE / "sources" / (k + ext)
            if hashlib.sha256(p.read_bytes()).hexdigest() != h:
                raise CanaryError(f"canary source changed: {p}")


def build(out_dir) -> list[dict]:
    _check_sources()
    spec = json.loads((HERE / "expected.json").read_text())
    out = Path(out_dir)
    if out.exists():
        shutil.rmtree(out)
    cases = []
    # e8: a canary that names a "letter" is a canary only under that value of metrics.WIDTH_LIMIT; under the
    # other value it is built the same way and must raise no flag (it counts as a control)
    jobs = [(n, "canary" if c.get("letter") in (None, metrics.WIDTH_LIMIT) else "control", c)
            for n, c in spec["canaries"].items()] + [(n, "control", c) for n, c in spec["controls"].items()]
    parsed = {k: sexpr.parse_file(p) for k, p in SOURCES.items()}
    for name, kind, c in jobs:
        src = SOURCES[c["source"]]
        d = out / name
        d.mkdir(parents=True)
        inp = d / "input.kicad_pcb"
        base = parsed[c["source"]]
        if c.get("prep"):  # a source variant used for both input and routed board (e5: dup_uuid)
            base = copy.deepcopy(base)
            PREPS[c["prep"]](base)
        t = copy.deepcopy(base)
        geom.strip_copper(t)
        inp.write_text(sexpr.dump(t) + "\n")
        routed = d / "routed.kicad_pcb"
        pro = json.loads(src.with_suffix(".kicad_pro").read_text())
        # e8: every case gets its rule file the way a suite board does: the limits of the designer's board (here
        # the source after its prep) written by eval.widths, and the designer's neck nets beside the input
        own = widths.board_of(base)
        lim = widths.limits(own, own)
        widths.write_limits(pro, lim)
        inp.with_suffix(widths.NECKS_SUFFIX).write_text(json.dumps({"neck_nets": lim["neck_nets"]}))
        if c.get("rules"):  # board rules of input and routed project (e.g. min_track_width 0, like opulo pi-interface)
            pro["board"]["design_settings"]["rules"].update(c["rules"])
        inp.with_suffix(".kicad_pro").write_text(json.dumps(pro, indent=2))
        reference = None
        if name in spec["controls"]:
            if c.get("edit"):
                tree = copy.deepcopy(base)
                CONTROL_EDITS[c["edit"]](tree)
                routed.write_text(sexpr.dump(tree) + "\n")
            elif "resaved" in name or c.get("prep"):
                routed.write_text(sexpr.dump(base) + "\n")
            else:
                shutil.copyfile(src, routed)
        elif name == "truncated_file":
            text = src.read_text()
            routed.write_text(text[: len(text) // 2])
        else:
            tree = copy.deepcopy(base)
            if DEFECTS[name](tree, pro, name) == "source":
                shutil.copyfile(src, routed)
                reference = str(src)
            else:
                routed.write_text(sexpr.dump(tree) + "\n")
        routed.with_suffix(".kicad_pro").write_text(json.dumps(pro, indent=2))
        cases.append({"name": name, "kind": kind, "input": str(inp), "routed": str(routed), "reference": reference,
                      "expect": c.get("expect", []), "expect_types": c.get("expect_types", [])})
    (out / "cases.json").write_text(json.dumps(cases, indent=1))
    return cases


if __name__ == "__main__":
    import sys

    cs = build(sys.argv[1] if len(sys.argv) > 1 else ROOT / "runs" / "canaries")
    print(json.dumps({"cases": len(cs), "canaries": sum(c["kind"] == "canary" for c in cs)}))
