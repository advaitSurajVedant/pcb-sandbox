"""Per-board rule sets and the designer's own errors (e9; program.md Goal contract "Clean" and "Rule sets", approved
by the human 2026-10-14; task pcb-mrxc). Generator half: runs once per suite board, at suite-build time.

FAB LIMITS (written once; every value below is in mm)
  standard  track 0.15, gap 0.15, via drill 0.3 with a 0.6 via pad, annular ring 0.13, copper to board edge 0.3:
            program.md, Goal contract "Rule sets" (the human's example of a common fab's standard process); the same
            numbers for 2 and 4 copper layers. Hole to copper and hole to hole 0.25: program.md names none; this is
            the KiCad board-setup default every suite board already carries.
  advanced  track 0.10, gap 0.10: JLCPCB's published minimum trace/space for 1-2 layer boards
            (jlcpcb.com/capabilities/pcb-capabilities; quoted from the Referee's knowledge, not fetched: no network
            source was added). Used only inside the courtyard of a part whose own pads need it.

RULES (one rule set a board, from the input's project file and pads; no designer copper exists in dev-v2 or
place-v2: both suites' reference boards are the designers' placed boards without tracks)
  board     design_settings.rules: min_track_width, min_clearance, min_via_diameter, min_through_hole_diameter,
            min_via_annular_width, min_copper_edge_clearance, min_hole_clearance, min_hole_to_hole =
            max(standard, the board's own value): "fab standard" or "board's own stricter rule". A value counts as
            the board's own only if the designer's own file sets it (designer_sets: a KiCad 4/5 file's setup holds
            trace_min, via_min_size, via_min_drill, hole_to_hole_min; from KiCad 6 on, its .kicad_pro); else the
            fab standard (2b-0a, lead ruling R1: the conversion's KiCad defaults, e.g. edge 0.5, are not the
            designer's).
  classes   the designer's net classes, names and net patterns unchanged; per class track_width >= board min track,
            clearance >= board min clearance, via_drill >= min drill, via_diameter >= max(min via pad,
            drill + 2 x annular ring), rounded up to 0.01. Power and ground keep their wider widths.
  width     .kicad_dru: every net whose effective class width (eval.widths.classes_of order, as KiCad 9.0.8 reads
            the project file) is above the board's min track gets track_width min = that width, one rule per width
            naming its nets (A.NetName), not its class: a class name can differ from the class that gives the width
            when Default outranks it. KiCad 9.0.8 checks no class width by itself (verified,
            runs/referee/pcb-mrxc/exp.py). A net is routed at its class width.
  parts     .kicad_dru, after the width rules (a later rule wins in KiCad 9.0.8, verified): for a footprint whose
            copper pads (one with a net, the other of another net or netless, on a shared copper layer) are closer
            than their class clearance, a clearance rule at its smallest pad gap, never below the advanced gap
            ("fine pitch"); for a fine-pitch footprint (pin pitch, see pitch(), at most FINE_PITCH 0.65 mm: the
            0.65 mm TSSOP/SSOP boundary; IPC's fine-pitch technology starts near 0.635 mm, 25 mil, quoted from the
            Referee's knowledge) the advanced gap at its pins whatever its pad gaps (R6 of REVIEW c20261014-232323:
            the designer's boards route at 0.10 mm next to 0.65 mm pins); for a footprint where a track of its net's
            class width (necks are worked out without R6's loosening), entering a pad along the pad's
            long side, would come closer than that clearance to a neighbouring pad, a track_width rule (the neck)
            at the board's min track, or at the pad's narrow side (never below the advanced track) when the pad is
            narrower. Clearance condition (R8, part_clearance_condition): one item is the part's (its pads) and
            neither is a zone, so zone fill and a track's far end keep the board's gaps. Neck condition:
            intersectsCourtyard(ref) (per track segment); a footprint without a courtyard (listed under
            "no_courtyard" when it needs a neck): the neck by the nets that need it (along their whole wires).
  gap       pad shapes as polygons (circle and oval 16 points, others their rectangle), rotated by the pad's angle;
            the gap is the smallest distance between the two outlines, negative when they overlap.
  designer  the reference board, its zones refilled under the rule set (eval/refill.py, as the scorer refills a
            routed board's), checked once with the rule set by eval.drc.run with metrics.POLICY: every
            error-level or excluded violation except metrics.ENV_TYPES, as {type, items (uuids), severity, desc};
            unconnected items are not listed; with each named item's footprint (owner) and where that footprint
            stood (at). eval.metrics.split_errors leaves out a routed board's error whose type and item uuid set
            equal one of these, on no drawn copper, its footprints where they stood.

    uv run python -m eval.rulesets build <dev-v2|place-v2> <out_dir>   rule sets + designer lists, one JSON line
    uv run python -m eval.rulesets freeze <dev-v2|place-v2>            the rs suite eval/suites/rs/<suite>-rs/
                                                                       (eval/rs_cases.py), one JSON line
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from eval import drc, geom, sexpr, widths

ROOT = Path(__file__).resolve().parent.parent
STD = {"min_track_width": 0.15, "min_clearance": 0.15, "min_via_diameter": 0.6, "min_through_hole_diameter": 0.3,
       "min_via_annular_width": 0.13, "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.25,
       "min_hole_to_hole": 0.25}
ADV_TRACK, ADV_GAP = 0.10, 0.10
FINE_PITCH = 0.65  # R6: a part whose pin pitch is at most this is fine pitch (the 0.65 mm TSSOP/SSOP boundary)
EPS = 1e-4
PRO, DRU, REC, DES = "input.kicad_pro", "input.kicad_dru", "input.rules.json", "input.designer.json"
COPPER_TYPES = ("smd", "thru_hole", "connect")
BANDS = ((120, "small"), (250, "medium"), (10 ** 9, "large"))


def band(pads: int) -> str:
    return next(name for top, name in BANDS if pads <= top)


def floor3(v: float) -> float:
    return math.floor(v * 1000 + 1e-6) / 1000


def ceil2(v: float) -> float:
    return math.ceil(v * 100 - 1e-6) / 100


def mm(v: float) -> str:
    return f"{v:.4f}".rstrip("0").rstrip(".") + "mm"


# ---------------------------------------------------------------- pads


class P:
    __slots__ = ("ref", "fp_uuid", "number", "net", "poly", "cx", "cy", "r", "minor", "cu")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def _outline(shape, w, h, cx, cy, ang):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    if shape == "circle":
        pts = [(w / 2 * math.cos(2 * math.pi * i / 16), w / 2 * math.sin(2 * math.pi * i / 16)) for i in range(16)]
    elif shape == "oval":
        r = min(w, h) / 2
        if w >= h:  # two half circles: left one from 90 to 270 degrees, right one from -90 to 90
            arcs = (((-(w / 2 - r), 0.0), math.pi / 2), ((w / 2 - r, 0.0), -math.pi / 2))
        else:  # top one (y < 0) from 180 to 360, bottom one from 0 to 180
            arcs = (((0.0, -(h / 2 - r)), math.pi), ((0.0, h / 2 - r), 0.0))
        pts = [(ox + r * math.cos(t0 + math.pi * i / 8), oy + r * math.sin(t0 + math.pi * i / 8))
               for (ox, oy), t0 in arcs for i in range(9)]
    else:
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return [(cx + c * x + s * y, cy - s * x + c * y) for x, y in pts]


def _seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def _inside(p, poly):
    x, y = p
    n, ins = len(poly), False
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def gap(a: P, b: P) -> float:
    if any(_inside(q, b.poly) for q in a.poly) or any(_inside(q, a.poly) for q in b.poly):
        return -1.0
    na, nb = len(a.poly), len(b.poly)
    d = min(_seg_dist(q, b.poly[i], b.poly[(i + 1) % nb]) for q in a.poly for i in range(nb))
    return min(d, min(_seg_dist(q, a.poly[i], a.poly[(i + 1) % na]) for q in b.poly for i in range(na)))


def pitch(ps) -> float | None:
    """A part's pin pitch: the smallest centre distance of two of its copper pads with different pad numbers on a
    shared copper layer (copies of one pad, e.g. an exposed pad's vias, do not count)."""
    best = None
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            a, b = ps[i], ps[j]
            if a.cu & b.cu and a.number and b.number and a.number != b.number:
                d = math.hypot(a.cx - b.cx, a.cy - b.cy)
                if d > EPS and (best is None or d < best):
                    best = d
    return best


def _cu_set(layers, n_inner: int) -> frozenset:
    allcu = {"F.Cu", "B.Cu"} | {f"In{i}.Cu" for i in range(1, n_inner + 1)}
    out = set()
    for s in layers:
        if s in ("*.Cu", "F&B.Cu"):
            out |= allcu if s == "*.Cu" else {"F.Cu", "B.Cu"}
        elif s.endswith(".Cu"):
            out.add(s)
    return frozenset(out)


def copper_layers(tree) -> int:
    lay = sexpr.find(tree, "layers")
    return sum(1 for L in lay[1:] if isinstance(L, list) and len(L) > 1 and str(L[1]).endswith(".Cu"))


def read_pads(tree):
    """(pads with copper, footprints {ref: {uuid, courtyard}}, pads without uuid)."""
    nm = geom.netmap(tree)
    n_inner = max(0, copper_layers(tree) - 2)
    pads, fps, no_uuid = [], {}, 0
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
        ref = geom.ref_of(fp)
        crt = any(sexpr.head(g) in ("fp_line", "fp_rect", "fp_poly", "fp_circle", "fp_arc")
                  and str((sexpr.find(g, "layer") or [None, ""])[1]) in ("F.CrtYd", "B.CrtYd") for g in fp)
        fps.setdefault(ref, {"uuid": geom.uuid_of(fp), "courtyard": crt, "count": 0})
        fps[ref]["count"] += 1
        for p in sexpr.children(fp, "pad"):
            if len(p) < 4 or str(p[2]) not in COPPER_TYPES:
                continue
            if geom.uuid_of(p) is None:
                no_uuid += 1
            pat = sexpr.find(p, "at")
            px, py = float(pat[1]), float(pat[2])
            pa = float(pat[3]) if len(pat) > 3 and not isinstance(pat[3], list) else 0.0
            size = sexpr.find(p, "size")
            if size is None:
                continue
            w, h = float(size[1]), float(size[2])
            lay = sexpr.find(p, "layers")
            cu = _cu_set([str(a) for a in lay[1:]] if lay is not None else [], n_inner)
            if not cu or w <= 0 or h <= 0:
                continue
            x, y = geom.transform(fx, fy, fa, px, py)
            drill = sexpr.find(p, "drill")
            off = sexpr.find(drill, "offset") if drill is not None else None
            if off is not None and len(off) > 2:
                x, y = geom.transform(x, y, pa, float(off[1]), float(off[2]))
            pads.append(P(ref=ref, fp_uuid=fps[ref]["uuid"], number=str(p[1]), net=geom.net_of(p, nm),
                          poly=_outline(str(p[3]), w, h, x, y, pa), cx=x, cy=y, r=math.hypot(w, h) / 2,
                          minor=min(w, h), cu=cu))
    return pads, fps, no_uuid


# ---------------------------------------------------------------- rule values


def _num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


# 2b-0a (lead ruling R1, REVIEW c20261014-223635): a value the designer's own file does not set is not "the board's
# own stricter rule" (the conversion to KiCad 9 writes KiCad's defaults, e.g. copper to edge 0.5, for settings a
# KiCad 4/5 file cannot hold). The board-rule settings a KiCad 4/5 file's (setup) can hold, by their KiCad 9 names:
OLD_SETUP = {"trace_min": "min_track_width", "via_min_size": "min_via_diameter",
             "via_min_drill": "min_through_hole_diameter", "hole_to_hole_min": "min_hole_to_hole"}
KICAD6_FORMAT = 20200000  # board file versions from KiCad 6 on are dates from 2020 on (KiCad 4/5: 3, 4, 2016-2017)


def designer_sets(raw_pcb) -> frozenset:
    """The STD keys the designer's own board file (and, from KiCad 6 on, its project file) sets."""
    raw = Path(raw_pcb)
    tree = sexpr.parse(raw.read_text(errors="replace"))
    ver = sexpr.find(tree, "version")
    if ver is None or len(ver) < 2:
        raise ValueError(f"{raw}: no file version")
    if int(str(ver[1])) >= KICAD6_FORMAT:
        pros = sorted(raw.parent.glob("*.kicad_pro"))
        if not pros:
            return frozenset()
        rules = json.loads(pros[0].read_text())["board"]["design_settings"].get("rules", {})
        return frozenset(k for k in STD if k in rules)
    setup = sexpr.find(tree, "setup") or []
    return frozenset(OLD_SETUP[sexpr.head(c)] for c in setup[1:]
                     if isinstance(c, list) and sexpr.head(c) in OLD_SETUP)


def board_rules(pro: dict, own_keys=None) -> dict:
    """max(fab standard, the board's own value) per STD key. own_keys: the keys the designer's own file sets
    (designer_sets); a key outside it is the fab standard whatever the input project says. None: every key of the
    project counts as the designer's (boards made here, tests)."""
    rules = pro["board"]["design_settings"]["rules"]
    out = {}
    for k, std in STD.items():
        own = _num(rules.get(k)) or 0.0
        theirs = own_keys is None or k in own_keys
        if theirs and own > std + EPS:
            out[k] = {"value": round(own, 4), "own": own, "reason": "board's own stricter rule"}
        else:
            out[k] = {"value": std, "own": own, "reason": "fab standard"}
        if own_keys is not None:
            out[k]["designer_file_sets"] = k in own_keys
    return out


def class_values(c: dict, br: dict) -> dict:
    W0, C0 = br["min_track_width"]["value"], br["min_clearance"]["value"]
    D0, V0, A0 = (br["min_through_hole_diameter"]["value"], br["min_via_diameter"]["value"],
                  br["min_via_annular_width"]["value"])
    out = {}
    for key, floor, what in (("track_width", W0, "board min track"), ("clearance", C0, "board min clearance"),
                             ("via_drill", D0, "min drill")):
        own = _num(c.get(key))
        if own is None or own < floor - EPS:
            out[key] = {"value": floor, "own": own, "reason": f"raised to the {what}"}
        else:
            out[key] = {"value": round(own, 4), "own": own, "reason": "designer's class"}
    drill = out["via_drill"]["value"]
    need = ceil2(max(V0, drill + 2 * A0))
    own = _num(c.get("via_diameter"))
    if own is None or own < need - EPS:
        out["via_diameter"] = {"value": need, "own": own, "reason": "raised to max(min via pad, drill + 2 x ring)"}
    else:
        out["via_diameter"] = {"value": round(own, 4), "own": own, "reason": "designer's class"}
    return out


def _class_param(pro: dict, net: str, key: str) -> float | None:
    for c in widths.classes_of(pro, net or "\0no-net"):
        v = _num(c.get(key))
        if v is not None:
            return v
    return None


def part_clearance_condition(ref: str) -> str:
    """A part's loosened clearance applies between the part's own items (its pads) and any other item that is not a
    zone (R8 of REVIEW c20261015-001936): zone fill keeps the board's gaps, and a track crossing the courtyard keeps
    them away from the part's pads. KiCad 9.0.8 reads 'Zone' as the copper zone type (s2bi/r8_probe.py)."""
    return (f"(A.memberOfFootprint('{ref}') || B.memberOfFootprint('{ref}')) "
            f"&& A.Type != 'Zone' && B.Type != 'Zone'")


def make(input_pcb, input_pro, own_keys=None) -> tuple[dict, str, dict]:
    """(rule-set project dict, .kicad_dru text, record with every value and its reason). own_keys: board_rules."""
    tree = sexpr.parse(Path(input_pcb).read_text())
    pro = json.loads(Path(input_pro).read_text())
    out = copy.deepcopy(pro)
    br = board_rules(pro, own_keys)
    rules = out["board"]["design_settings"]["rules"]
    for k, v in br.items():
        rules[k] = v["value"]
    classes = []
    for c in out.get("net_settings", {}).get("classes", []):
        if not isinstance(c, dict):
            continue
        cv = class_values(c, br)
        for k, v in cv.items():
            c[k] = v["value"]
        classes.append({"name": c.get("name"), **cv})
    W0 = br["min_track_width"]["value"]
    dru = ["(version 1)", "# e9 rule set (eval/rulesets.py): class widths, then part exceptions (a later rule wins)"]
    width_rules, skipped = [], []
    groups: dict[float, list] = {}
    for net in sorted(set(geom.netmap(tree).values())):
        if not net:
            continue
        w = _class_param(out, net, "track_width") or W0
        if w > W0 + EPS:
            if "'" in net or '"' in net:
                skipped.append({"net": net, "why": "quote in the net name"})
                continue
            groups.setdefault(round(w, 4), []).append(net)
    for w, nets in sorted(groups.items()):
        frm = sorted({next((str(c.get("name")) for c in widths.classes_of(out, n)
                            if _num(c.get("track_width")) is not None), "?") for n in nets})
        cond = " || ".join(f"A.NetName == '{n}'" for n in nets)
        dru.append(f"(rule \"e9 width {mm(w)} ({', '.join(frm)})\" (condition \"{cond}\") "
                   f"(constraint track_width (min {mm(w)})))")
        width_rules.append({"min": w, "classes": frm, "nets": len(nets)})
    pads, fps, no_uuid = read_pads(tree)
    by_fp: dict[str, list] = {}
    for p in pads:
        by_fp.setdefault(p.ref, []).append(p)
    cache_c, cache_w = {}, {}

    def cl(net):
        if net not in cache_c:
            cache_c[net] = _class_param(out, net, "clearance") or br["min_clearance"]["value"]
        return cache_c[net]

    def wd(net):
        if net not in cache_w:
            cache_w[net] = _class_param(out, net, "track_width") or W0
        return cache_w[net]

    parts, no_crt = [], []
    for ref, ps in sorted(by_fp.items()):
        if ref in ("", "?", "REF**") or fps[ref]["count"] > 1 or "'" in ref or '"' in ref:
            continue
        pairs = []
        for i in range(len(ps)):
            for j in range(i + 1, len(ps)):
                a, b = ps[i], ps[j]
                if not (a.cu & b.cu) or (a.net == b.net) or (not a.net and not b.net):
                    continue
                if math.hypot(a.cx - b.cx, a.cy - b.cy) - a.r - b.r > 1.5:
                    continue
                pairs.append((a, b, gap(a, b), max(cl(a.net), cl(b.net))))
        if not pairs:
            continue
        tight = [(a, b, g) for a, b, g, c in pairs if g < c - EPS]
        c_fp = None
        if tight:
            c_fp = max(ADV_GAP, floor3(max(min(t[2] for t in tight), 0.0)))
        neck, neck_nets = None, set()
        for a, b, g, c in pairs:
            c_eff = min(c, c_fp) if c_fp is not None else c
            for p, q in ((a, b), (b, a)):
                if not p.net:
                    continue
                o = max(0.0, (wd(p.net) - p.minor) / 2)
                if o > 0 and g - o < c_eff - EPS:
                    v = W0 if p.minor >= W0 - EPS else max(ADV_TRACK, floor3(p.minor))
                    neck = v if neck is None else min(neck, v)
                    neck_nets.add(p.net)
        p_fp = pitch(ps)  # R6: a fine-pitch part's pins get the fab's advanced gap (the neck above is unchanged)
        c_r6 = ADV_GAP if (p_fp is not None and p_fp <= FINE_PITCH + EPS
                           and (c_fp is None or c_fp > ADV_GAP + EPS)) else None
        if c_fp is None and neck is None and c_r6 is None:
            continue
        crt = fps[ref]["courtyard"]
        rec = {"ref": ref, "uuid": fps[ref]["uuid"], "courtyard": crt, "min_pad_gap": round(min(t[2] for t in pairs), 4)}
        if p_fp is not None and p_fp <= FINE_PITCH + EPS:
            rec["pitch"] = round(p_fp, 4)
        clear_nets = sorted({p.net for a, b, _g in tight for p in (a, b) if p.net})
        if any("'" in n or '"' in n for n in clear_nets) or any("'" in n or '"' in n for n in neck_nets):
            skipped.append({"part": ref, "why": "quote in a net name"})
            continue
        if c_fp is not None or c_r6 is not None:
            c_out = c_r6 if c_r6 is not None else c_fp
            cond = part_clearance_condition(ref)
            dru.append(f"(rule \"e9 fine pitch {ref}\" (condition \"{cond}\") (constraint clearance (min {mm(c_out)})))")
            rec["clearance"] = c_out
            low = min(t[2] for t in tight) if tight else None
            rec["clearance_reason"] = ((f"fine pitch: pin pitch {mm(p_fp)} <= {mm(FINE_PITCH)}, fab advanced gap at "
                                        "its pins" if c_r6 is not None else
                                        "fine pitch: pad gap below the standard gap, fab advanced limit"
                                        if c_fp < STD["min_clearance"] - EPS else
                                        "fine pitch: pad gap below the class clearance")
                                       + ("; pads closer than the advanced gap stay the designer's errors"
                                          if low is not None and low < ADV_GAP - EPS else ""))
        if neck is not None:
            if crt:
                cond = f"A.intersectsCourtyard('{ref}')"
            else:  # no courtyard: the nets that need the neck, along their whole wires
                cond = " || ".join(f"A.NetName == '{n}'" for n in sorted(neck_nets))
                rec["neck_nets"] = sorted(neck_nets)
                no_crt.append(ref)
            dru.append(f"(rule \"e9 neck {ref}\" (condition \"{cond}\") (constraint track_width (min {mm(neck)})))")
            rec["neck"] = neck
            rec["neck_reason"] = ("neck: class width does not fit between the pads"
                                  + ("" if neck >= W0 - EPS else "; pad narrower than the min track")
                                  + ("" if crt else "; no courtyard, so by net"))
        parts.append(rec)
    n_pads = sum(1 for _ in pads)
    record = {"layers": copper_layers(tree), "pads": n_pads, "band": band(n_pads), "board_rules": br,
              "classes": classes, "class_width_rules": width_rules, "parts": parts, "no_courtyard": no_crt,
              "skipped": skipped, "pads_without_uuid": no_uuid}
    return out, "\n".join(dru) + "\n", record


# ---------------------------------------------------------------- designer list


def designer_list(reference_pcb, rules_dir) -> dict:
    """2b-0a (R2): the reference's zones are refilled under the rule set on a working copy first (eval/refill.py),
    as the scorer refills a routed board's, so a spoke or fill error the refill brings is the designer's own."""
    import tempfile

    from eval import metrics, refill  # late: metrics imports this module's readers in e9

    rules_from = Path(rules_dir) / "input.kicad_pcb"
    ref_tree = sexpr.parse(Path(reference_pcb).read_text())
    with tempfile.TemporaryDirectory(prefix="rsdes-") as tds:
        fill = refill.refill_tree(ref_tree, rules_from, tds)
        work = Path(reference_pcb)
        if fill["zones"]:
            work = Path(tds) / "reference.kicad_pcb"
            work.write_text(sexpr.dump(ref_tree) + "\n")
        r = drc.run(work, rules_from=rules_from, severity_overrides=metrics.POLICY, return_report=True)
        errs = _counted(r)
        # a type counts as capped only if it holds counted errors (warning-only types never reach T3)
        capped = sorted(t for t, sev in r["by_type"].items()
                        if any(e["type"] == t for e in errs) and sum(sev.values()) >= metrics.VIOLATION_CAP)
        completed = {}
        if capped:  # R9: KiCad stopped at 199 of a type; finish it on tiles of the same (refilled) board
            comp = complete_capped(ref_tree, rules_from, capped, Path(tds) / "tiles")
            errs = [e for e in errs if e["type"] not in capped] + comp["errors"]
            completed, capped = comp["record"], []
    refill.check_version(fill, r["kicad_version"])
    errs.sort(key=lambda e: (e["type"], e["items"]))
    by = {}
    for e in errs:
        by[e["type"]] = by.get(e["type"], 0) + 1
    # where each named footprint stood (itself or through a pad): metrics.split_errors leaves an error out only when
    # its footprints stand there on the scored board
    owner, at = metrics.placement_of(sexpr.parse(Path(reference_pcb).read_text()))
    d_owner = {u: owner[u] for e in errs for u in e["items"] if u in owner}
    out = {"kicad_version": r["kicad_version"], "errors": errs, "by_type": by, "capped_types": capped,
           "owner": dict(sorted(d_owner.items())), "at": {f: at[f] for f in sorted(set(d_owner.values()))},
           "reference_sha256": drc._sha256(Path(reference_pcb)),
           "rules_files": {k: v["sha256"] for k, v in r["rules_files"].items()},
           "zone_refill": {k: fill[k] for k in ("zones", "refilled", "pcbnew")}}
    if completed:  # only boards whose list was capped carry the key (the other 88 files keep their bytes)
        out["completed_types"] = completed
    return out


def _counted(r, raw: bool = False) -> list:
    """The violations of a drc.run report that a designer list keeps (errors and exclusions, no ENV_TYPES);
    raw: (entry, KiCad's violation) pairs."""
    errs = []
    for v in r["report"].get("violations") or []:
        if v.get("type") in _metrics().ENV_TYPES:
            continue
        if v.get("severity") in ("error", "exclusion") or v.get("excluded"):
            e = {"type": v.get("type"), "severity": v.get("severity"),
                 "items": sorted(it.get("uuid") or "" for it in v.get("items") or []),
                 "desc": [it.get("description", "")[:80] for it in v.get("items") or []]}
            errs.append((e, v) if raw else e)
    return errs


def _metrics():
    from eval import metrics  # late: metrics imports this module's readers in e9

    return metrics


# ---------------------------------------------------------------- capped designer lists (R9)

TILE_MARGIN = 1.0  # mm between pad edges, past any mask expansion + web: a tile keeps every footprint this close
TILE_START = 2  # the first split is TILE_START x TILE_START cells; a cell that reports >= the cap splits in 4
TILE_MAX_DEPTH = 6


def pad_spots(tree):
    """({pad or footprint uuid: (x, y)}, [(footprint node, [(x, y, half diagonal)])]): absolute pad centres."""
    spots, fps = {}, []
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
        mine = []
        for p in sexpr.children(fp, "pad"):
            pat, size = sexpr.find(p, "at"), sexpr.find(p, "size")
            x, y = geom.transform(fx, fy, fa, float(pat[1]), float(pat[2]))
            mine.append((x, y, math.hypot(float(size[1]), float(size[2])) / 2 if size is not None else 0.0))
            if geom.uuid_of(p):
                spots[geom.uuid_of(p)] = (x, y)
        if geom.uuid_of(fp):
            spots.setdefault(geom.uuid_of(fp), (fx, fy))
        fps.append((fp, mine or [(fx, fy, 0.0)]))
    return spots, fps


def split_cell(cell, n: int) -> list:
    x0, y0, x1, y1 = cell
    w, h = (x1 - x0) / n, (y1 - y0) / n
    return [(x0 + i * w, y0 + j * h, x0 + (i + 1) * w, y0 + (j + 1) * h) for i in range(n) for j in range(n)]


def in_cell(cell, x, y) -> bool:  # half-open, so every spot of the board falls in exactly one cell
    return cell[0] <= x < cell[2] and cell[1] <= y < cell[3]


def complete_capped(tree, rules_from, types, workdir, start: int = TILE_START) -> dict:
    """R9 (comms/reviews/2026-10-15-review-c1-005223.md): every error of each capped type, by KiCad's own check on
    tiles of `tree` (already refilled; no new geometry). A tile is the board with only the footprints that have a
    pad within TILE_MARGIN of its cell (every other item kept whole); an error belongs to the cell holding its first
    item (sorted uuids), so each error is taken from exactly one tile, where every item near it is present. A tile
    that reports a type at the cap splits in 4. Raises if an error's first item is not a pad or footprint."""
    m = _metrics()
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    spots, fps = pad_spots(tree)
    xs, ys = [s[0] for s in spots.values()], [s[1] for s in spots.values()]
    board = (min(xs) - 1.0, min(ys) - 1.0, max(xs) + 1.0, max(ys) + 1.0)
    queue = [(c, 0) for c in split_cell(board, start)]
    got, raw, loose, tiles, splits = [], [], {}, [], 0
    while queue:
        cell, depth = queue.pop(0)
        if not any(in_cell(cell, *s) for s in spots.values()):
            continue
        # a cell's pad reaches its half diagonal past the cell; a neighbour counts if its edge comes within the margin
        ext = TILE_MARGIN + max((r for _fp, ps in fps for x, y, r in ps if in_cell(cell, x, y)), default=0.0)
        keep = {id(fp) for fp, ps in fps
                if any(cell[0] - ext - r <= x <= cell[2] + ext + r
                       and cell[1] - ext - r <= y <= cell[3] + ext + r for x, y, r in ps)}
        sub = [c for c in tree if not (isinstance(c, list) and sexpr.head(c) == "footprint" and id(c) not in keep)]
        p = workdir / f"tile{len(tiles) + splits}.kicad_pcb"
        p.write_text(sexpr.dump(sub) + "\n")
        r = drc.run(p, rules_from=rules_from, severity_overrides=m.POLICY, return_report=True)
        rep = {t: sum(r["by_type"].get(t, {}).values()) for t in types}
        if any(n >= m.VIOLATION_CAP for n in rep.values()):
            if depth >= TILE_MAX_DEPTH:
                raise RuntimeError(f"tile {cell} still reports {rep} at depth {depth}")
            splits += 1
            queue += [(c, depth + 1) for c in split_cell(cell, 2)]
            continue
        mine = 0
        for e, v in _counted(r, raw=True):
            if e["type"] not in types:
                continue
            placed = [u for u in e["items"] if u in spots]
            if not placed:  # no pad or footprint (track, via, zone): every tile keeps those whole; take it once
                k = (e["type"], tuple(e["items"]))
                if k not in loose:
                    loose[k] = (e, v)
            elif in_cell(cell, *spots[placed[0]]):
                got.append(e)
                raw.append(v)
                mine += 1
        tiles.append({"cell": [round(v, 4) for v in cell], "footprints": len(keep), "reported": rep, "kept": mine})
    got += [e for e, _v in loose.values()]
    raw += [v for _e, v in loose.values()]
    rec = {t: {"method": "tiles", "start": start, "margin_mm": TILE_MARGIN, "tiles": len(tiles), "splits": splits,
               "errors": sum(1 for e in got if e["type"] == t),
               "max_tile_report": max((x["reported"][t] for x in tiles), default=0)} for t in types}
    return {"errors": got, "violations": raw, "record": rec, "tiles": tiles}


# ---------------------------------------------------------------- types at KiCad's limit on routed boards (R11)

FP_GRAPHICS = ("fp_line", "fp_rect", "fp_arc", "fp_poly", "fp_circle")
# Types a tile reports exactly where its items are all kept: each error names items near one spot and depends on
# nothing else. Connectivity types (track_dangling, via_dangling, unconnected_items, starved thermals, isolated
# copper) are left out: a tile cuts wires, so a kept wire can dangle there and not on the board (seen on 74Logic's
# prune rounds: 541 false track_dangling entries).
TILE_TYPES = frozenset({"clearance", "hole_clearance", "copper_edge_clearance", "shorting_items", "tracks_crossing",
                        "track_width", "via_diameter", "annular_width", "drill_out_of_range",
                        "microvia_drill_out_of_range", "hole_to_hole", "items_not_allowed",
                        "item_on_disabled_layer", "zones_intersect", "solder_mask_bridge", "courtyards_overlap"})
TILE_MAX_RUNS = 256  # KiCad checks of one completion (a failure ends in minutes, not the 432 s seen at depth 6)


def _box(pts, r=0.0):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs) - r, min(ys) - r, max(xs) + r, max(ys) + r


def _near(a, b, ext=0.0) -> bool:  # boxes (x0, y0, x1, y1) within ext of each other
    return a[0] <= b[2] + ext and b[0] <= a[2] + ext and a[1] <= b[3] + ext and b[1] <= a[3] + ext


def copper_box(item):
    """Box of a segment, arc (its whole circle: an arc can bulge past its 3 points) or via, widened by half its
    width or size."""
    pts, h = geom.copper_points(item), sexpr.head(item)
    if h == "arc" and len(pts) == 3 and (c := geom._circle(*pts)) is not None:
        pts = pts + [(c[0] - c[2], c[1] - c[2]), (c[0] + c[2], c[1] + c[2])]
    w = sexpr.find(item, "size" if h == "via" else "width")
    return _box(pts, float(w[1]) / 2 if w is not None and len(w) > 1 else 0.0)


def footprint_box(fp, pads):
    """Box of a footprint's pads (centre +- half diagonal) and of its own drawings (courtyard included)."""
    at = sexpr.find(fp, "at")
    fx, fy = float(at[1]), float(at[2])
    fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
    pts = [(x - r, y - r) for x, y, r in pads] + [(x + r, y + r) for x, y, r in pads]
    for g in fp:
        if not (isinstance(g, list) and sexpr.head(g) in FP_GRAPHICS):
            continue
        local = [geom.xy(g, k) for k in ("start", "mid", "end", "center")]
        pp = sexpr.find(g, "pts")
        local += [(float(p[1]), float(p[2])) for p in (pp or [])[1:] if isinstance(p, list) and sexpr.head(p) == "xy"]
        local = [p for p in local if p is not None]
        if sexpr.head(g) == "fp_circle" and geom.xy(g, "center") and geom.xy(g, "end"):
            (cx, cy), (ex, ey) = geom.xy(g, "center"), geom.xy(g, "end")
            rad = math.hypot(ex - cx, ey - cy)
            local += [(cx - rad, cy - rad), (cx + rad, cy + rad)]
        pts += [geom.transform(fx, fy, fa, x, y) for x, y in local]
    return _box(pts)


def complete_types(tree, rules_from, types, workdir, start: int = TILE_START) -> dict:
    """R11 (comms/reviews/2026-10-15-review-c1-014951.md): every violation of each type in `types` (any severity) on
    a routed board `tree` (as checked: refilled or pruned), by KiCad's own check on tiles, counted or excused alike.
    A tile is the board with only the tracks, arcs and vias whose box comes within TILE_MARGIN of its cell and the
    footprints whose box (pads and drawings, so its courtyard) comes that close; when track_width is completed, also
    every footprint whose box touches a kept copper item's box (a width rule's intersectsCourtyard then reads as on
    the whole board; not otherwise: a long wire would pull a fine-pitch part's own errors into every tile, seen on
    karabas-nano). Zones, drawings and the rest stay whole. Only TILE_TYPES (raises on another type); raises past
    TILE_MAX_RUNS KiCad runs. An error lies at a spot of one of its items, so the cell holding that spot keeps every
    item of the error (each comes within its clearance, under the margin). Tiles overlap, so a violation's key
    (type, sorted item uuids) is taken as many times as the tile reporting it most often reports it (the full
    board's count when the tile is complete). A tile reporting a type at VIOLATION_CAP splits in 4; deeper than
    TILE_MAX_DEPTH raises. Returns {"violations": sorted by (key, description), "record", "tiles"}."""
    m = _metrics()
    if set(types) - TILE_TYPES:
        raise RuntimeError(f"not tile types: {sorted(set(types) - TILE_TYPES)}")
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    _spots, fps = pad_spots(tree)
    cu = [(c, copper_box(c)) for c in tree if isinstance(c, list) and sexpr.head(c) in geom.COPPER_KINDS]
    fpb = [(fp, footprint_box(fp, ps)) for fp, ps in fps]
    boxes = [b for _c, b in cu] + [fb for _fp, fb in fpb]
    if not boxes:
        raise RuntimeError("no copper or pads to tile")
    x0, y0, x1, y1 = _box([(b[0], b[1]) for b in boxes] + [(b[2], b[3]) for b in boxes], 1.0)
    queue = [(c, 0) for c in split_cell((x0, y0, x1, y1), start)]
    best: dict = {}  # key -> list of KiCad violations from the tile reporting the key most often
    tiles, splits = [], 0
    while queue:
        cell, depth = queue.pop(0)
        if not any(_near(b, cell) for b in boxes):
            continue
        kc = [c for c, b in cu if _near(b, cell, TILE_MARGIN)]
        kboxes = [b for c, b in cu if _near(b, cell, TILE_MARGIN)]
        keep = {id(fp) for fp, fb in fpb if _near(fb, cell, TILE_MARGIN)
                or ("track_width" in types and any(_near(fb, b, TILE_MARGIN) for b in kboxes))}
        if len(tiles) + splits >= TILE_MAX_RUNS:
            raise RuntimeError(f"more than {TILE_MAX_RUNS} tile checks")
        kept_cu = {id(c) for c in kc}
        sub = [c for c in tree if not (isinstance(c, list) and (
            (sexpr.head(c) == "footprint" and id(c) not in keep)
            or (sexpr.head(c) in geom.COPPER_KINDS and id(c) not in kept_cu)))]
        p = workdir / f"tile{len(tiles) + splits}.kicad_pcb"
        p.write_text(sexpr.dump(sub) + "\n")
        r = drc.run(p, rules_from=rules_from, severity_overrides=m.POLICY, return_report=True)
        rep = {t: sum(r["by_type"].get(t, {}).values()) for t in types}
        if any(n >= m.VIOLATION_CAP for n in rep.values()):
            if depth >= TILE_MAX_DEPTH:
                raise RuntimeError(f"tile {cell} still reports {rep} at depth {depth}")
            splits += 1
            queue += [(c, depth + 1) for c in split_cell(cell, 2)]
            continue
        mine: dict = {}
        for v in r["report"].get("violations") or []:
            if v.get("type") in types:
                mine.setdefault(m._vkey(v), []).append(v)
        for k, vs in mine.items():
            if len(vs) > len(best.get(k, [])):
                best[k] = vs
        tiles.append({"cell": [round(v, 4) for v in cell], "footprints": len(keep), "copper": len(kc),
                      "reported": rep})
    out = sorted((v for vs in best.values() for v in vs), key=vsort)
    rec = {t: {"method": "tiles-copper", "start": start, "margin_mm": TILE_MARGIN, "tiles": len(tiles),
               "splits": splits, "violations": sum(1 for v in out if v.get("type") == t),
               "max_tile_report": max((x["reported"][t] for x in tiles), default=0)} for t in types}
    return {"violations": out, "record": rec, "tiles": tiles}


def vsort(v: dict) -> tuple:
    """A fixed order for violations: type, sorted item uuids, then KiCad's own text (R11 (2))."""
    return (v.get("type") or "", tuple(sorted(it.get("uuid") or "" for it in v.get("items") or [])),
            v.get("severity") or "", v.get("description") or "",
            tuple(it.get("description") or "" for it in v.get("items") or []))


# ---------------------------------------------------------------- suites


def suite_cases(suite: str) -> list[tuple[str, Path, Path]]:
    """(id, input.kicad_pcb, reference.kicad_pcb) of every board, hash-checked."""
    from eval.suites import build

    if suite == "dev-v2":
        return [(c["id"], Path(c["input"]), Path(c["input"]).parent / "reference.kicad_pcb")
                for c in build.materialize("dev-v2")]
    if suite == "place-v2":
        man = json.loads((ROOT / "eval/suites/place-v2.json").read_text())
        root = ROOT / man.get("boards_root", "data/boards/placement")
        out = []
        for b in man["boards"]:
            d = root / b["id"]
            for f in ("input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb"):
                if build.sha256(d / f) != b["sha256"][f]:
                    raise RuntimeError(f"{b['id']}/{f}: not the place-v2 sha256")
            out.append((b["id"], d / "input.kicad_pcb", d / "reference.kicad_pcb"))
        return out
    raise ValueError(f"no rule sets for suite {suite}")


def build_one(bid, inp, ref, out_dir):
    d = Path(out_dir) / bid
    d.mkdir(parents=True, exist_ok=True)
    from eval import connectivity  # the designer's own file (R1: only what it sets is the board's own rule)

    raw = connectivity.raw_board(bid)
    if not raw.is_file():
        raise FileNotFoundError(f"{bid}: the designer's board {raw} is missing")
    pro, dru, rec = make(inp, inp.with_suffix(".kicad_pro"), designer_sets(raw))
    (d / PRO).write_text(json.dumps(pro, indent=2) + "\n")
    (d / DRU).write_text(dru)
    des = designer_list(ref, d)
    rec = {"id": bid, **rec, "designer_by_type": des["by_type"], "designer_capped": des["capped_types"]}
    (d / REC).write_text(json.dumps(rec, indent=1) + "\n")
    (d / DES).write_text(json.dumps(des, indent=1) + "\n")
    return rec


OLD = {"dev-v2": "eval/suites/dev-v2.json", "place-v2": "eval/suites/place-v2.json"}


def freeze(suite: str, jobs: int = 4, replace: bool = False) -> dict:
    """Write the rs suite <suite>-rs (eval/rs_cases.py): every board's rule set and designer list under
    eval/suites/rs/<suite>-rs/<id>/ and the manifest listing every file of each case by sha256. An existing manifest
    is kept unless replace (only before the rs suite's release)."""
    from eval import rs_cases
    from eval.suites import build

    name = f"{suite}-rs"
    d = rs_cases.RS / name
    man_p = d / f"{name}.json"
    if man_p.exists() and not replace:
        raise SystemExit(f"{man_p} exists: an rs suite is frozen (--replace only before its release)")
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    cases = suite_cases(suite)
    from eval import connectivity, layout

    with ThreadPoolExecutor(jobs) as ex:
        recs = list(ex.map(lambda c: build_one(*c, d), cases))
        # e9 (pcb-h325): the designer's required connections, keyed by the suite board's own pads
        reqs = list(ex.map(lambda c: connectivity.write_list(c[0], c[1], d), cases))
        # e9 (pcb-h325 2-ii): the designer's four layout numbers with the board's c and required count
        lays = list(ex.map(lambda c: layout.write_designer(c[0], d), cases))
    boards, kv = [], set()
    for (bid, inp, _ref), rec, rq in zip(cases, recs, reqs):
        files = {f.name: build.sha256(f) for f in inp.parent.iterdir() if f.is_file()}
        files.update({n: build.sha256(d / bid / n) for n in rs_cases.OVERLAY})
        kv.add(json.loads((d / bid / DES).read_text())["kicad_version"])
        boards.append({"id": bid, "pads": rec["pads"], "band": rec["band"], "sha256": dict(sorted(files.items())),
                       "required": {k: rq[k] for k in ("required_suite_nets", "required_all", "designer_open", "designer_pads_ambiguous",
                                                       "pads_minus_1")}})
    man = {"suite": name, "form": "rs", "version": 1, "evaluator": "e9",
           "successor_of": {"suite": suite, "manifest": OLD[suite], "sha256": build.sha256(ROOT / OLD[suite])},
           "generator": {"path": "eval/rulesets.py", "sha256": build.sha256(Path(__file__))},
           "required_generator": {"path": "eval/connectivity.py",
                                  "sha256": build.sha256(Path(connectivity.__file__))},
           "layout_generator": {"path": "eval/layout.py", "sha256": build.sha256(Path(layout.__file__))},
           "layout_designer": {k: round(sum(x[k] for x in lays), 4)
                               for k in ("wire_mm", "side_by_side_mm", "wasted_mm2", "vias", "via_spots")},
           "kicad_version": sorted(kv), "bands": {b: sum(x["band"] == b for x in boards) for _t, b in BANDS},
           "rule": "every old file byte for byte, except input.kicad_pro (the rule set); input.kicad_dru, "
                   "input.rules.json and input.designer.json added (eval/rulesets.py); input.required.json added "
                   "(the designer's required connections on the suite's own nets, eval/connectivity.py)",
           "required": {k: sum(b["required"][k] for b in boards)
                        for k in ("required_suite_nets", "required_all", "designer_open", "pads_minus_1",
                                  "designer_pads_ambiguous")},
           "boards": boards}
    man_p.write_text(json.dumps(man, indent=1) + "\n")
    return {"suite": name, "boards": len(boards), "bands": man["bands"], "kicad_version": man["kicad_version"],
            "required": man["required"], "zones_filled": [r["id"] for r in reqs if r["filled"]],
            "with_designer_errors": sum(1 for r in recs if r["designer_by_type"]),
            "designer_capped": {r["id"]: r["designer_capped"] for r in recs if r["designer_capped"]}}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "freeze"])
    ap.add_argument("suite")
    ap.add_argument("out_dir", nargs="?")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--replace", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "freeze":
        print(json.dumps(freeze(a.suite, a.jobs, a.replace)))
        return 0
    if not a.out_dir:
        ap.error("build needs an out_dir")
    cases = suite_cases(a.suite)
    with ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(lambda c: build_one(*c, a.out_dir), cases))
    print(json.dumps({"suite": a.suite, "boards": len(recs),
                      "with_designer_errors": sum(1 for r in recs if r["designer_by_type"]),
                      "parts_with_exceptions": sum(len(r["parts"]) for r in recs),
                      "no_courtyard": sum(len(r["no_courtyard"]) for r in recs),
                      "pads_without_uuid": sum(r["pads_without_uuid"] for r in recs)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
