"""P0 placement check (docs/PCB_END_TO_END.md §3): is a placed board a legal placement of its input?

check(input_board, placed_board, fixed) -> {"ok", "reasons", "parsed", "geometry", "overlap", "free", ...}

P0 passes only if all three parts pass:
1. parsed: the placed board equals the input (parsed and canonicalized as in eval/integrity.py) except the free
   parts' positions and rotations. A free footprint is compared in its own frame: its (at x y angle) is dropped,
   the angles that KiCad stores in board terms inside it (pads, texts) are made relative to the footprint, and the
   outlines of zones inside it are moved into its frame. Everything else must match: outline, stackup, rules (plus
   the same-stem .kicad_pro and .kicad_dru), zones and keep-outs (fills ignored), tracks and vias, fixed parts in
   full, and every footprint's pads, nets, side, graphics and properties. Free = every footprint whose uuid is not
   in fixed.json ("fixed": [{"uuid", "ref", "reason"}, ...]).
2. geometry (pcbnew 9.0.8 in a subprocess, as eval/kicad_py.py): every free part's courtyard on its own side
   (a part without one: its pads' bounding box) lies inside the board area (outline minus internal cutouts) and
   outside every rule area that forbids footprints on that side (board-level, or inside another footprint). A
   residue under AREA_TOL_MM2 counts as touching, not as overlap. Pairs on one side with a free part and a part
   without a courtyard are checked here by the same boxes, because KiCad DRC only compares courtyards.
   Readings of docs/decisions/ADR-0007 (the lead's, for this draft; the human confirms them at the release): the
   pad box is taken in the part's own frame (the footprint at rotation 0) and turns and moves with the part; a
   footprint with no courtyard and no pads has no extent, so the outside, keep-out and pair checks skip it and
   the result names it under "no_extent". The parsed comparison (1) still covers it.
3. overlap: KiCad DRC (tools/kicad-cli, rules of the input board, courtyards_overlap forced to error) on the placed
   board; a courtyards_overlap item counts when one of its footprints is free. A report capped at
   eval.drc's per-type cap fails closed (the free pairs may have been cut off).
A board that fails P0 scores T2 = 0 and counts as a T0 failure (end-to-end scoring, eval/metrics.py callers).
Units: mm. Not part of release e5 (e6 material, pcb-n03).
"""
from __future__ import annotations

import json
import math
import subprocess
from collections import Counter
from pathlib import Path

from . import drc, integrity, sexpr
from .kicad_py import KICAD_PYTHON, KICAD_VERSION

AREA_TOL_MM2 = 1e-3
ANGLE_DIGITS = 4
ZONE_DIGITS = 4
ANGLED_KIDS = {"pad", "property", "fp_text", "fp_text_box", "textbox"}
DRC_CAP = 199
MAX_DIFFS = 200


class PlacementError(RuntimeError):
    pass


# ---------------------------------------------------------------- free / fixed

def load_fixed(fixed) -> set[str]:
    """uuids of the fixed footprints from fixed.json (path or dict) or an iterable of uuids."""
    if isinstance(fixed, (str, Path)):
        fixed = json.loads(Path(fixed).read_text())
    if isinstance(fixed, dict):
        return {str(f["uuid"]) for f in fixed.get("fixed", [])}
    return {str(u) for u in fixed}


def footprints(tree) -> list[list]:
    return sexpr.children(tree, "footprint")


def fp_uuid(fp) -> str | None:
    return integrity._uuid_of(fp)


def fp_at(fp) -> tuple[float, float, float]:
    at = sexpr.find(fp, "at")
    if at is None:
        return 0.0, 0.0, 0.0
    v = [float(a) for a in at[1:4] if not isinstance(a, list) and a not in ("unlocked",)]
    return v[0], v[1], (v[2] if len(v) > 2 else 0.0)


# ---------------------------------------------------------------- parsed comparison

def _num(v: float, digits: int) -> str:
    r = round(v, digits)
    return f"{0.0 if r == 0 else r:.{digits}f}"


def _rel_angle(node, rot: float, period: float = 360.0):
    """Copy of node whose direct (at x y a) child holds a - rot (mod period) instead of the board-frame angle.
    Texts use period 180: KiCad keeps them upright, so turning a part by 180 degrees leaves their angle as it was."""
    out = []
    for c in node:
        if sexpr.head(c) == "at":
            nums = [a for a in c[1:] if not isinstance(a, list)]
            rest = [a for a in c[1:] if isinstance(a, list)]
            a = float(nums[2]) if len(nums) > 2 and nums[2] not in ("unlocked",) else 0.0
            flags = [x for x in nums[2:] if x in ("unlocked",)] if len(nums) > 2 else []
            rel = (a - rot) % period
            rel = 0.0 if abs(rel - period) < 10 ** -ANGLE_DIGITS else rel
            c = ["at", nums[0], nums[1], _num(rel, ANGLE_DIGITS), *flags, *rest]
        out.append(c)
    return out


def _to_local(x: float, y: float, fx: float, fy: float, fa: float) -> tuple[float, float]:
    """Inverse of eval.geom.transform: board point -> footprint frame."""
    a = math.radians(fa)
    c, s = math.cos(a), math.sin(a)
    dx, dy = x - fx, y - fy
    return dx * c - dy * s, dx * s + dy * c


def _zone_local(z, fx: float, fy: float, fa: float):
    def walk(n):
        if not isinstance(n, list):
            return n
        if sexpr.head(n) == "xy" and len(n) >= 3:
            lx, ly = _to_local(float(n[1]), float(n[2]), fx, fy, fa)
            return ["xy", _num(lx, ZONE_DIGITS), _num(ly, ZONE_DIGITS)]
        return [walk(c) for c in n]
    return walk(z)


def localize(fp):
    """A free footprint without its placement: no (at), angles and inner zones in its own frame."""
    fx, fy, fa = fp_at(fp)
    out = []
    for c in fp:
        h = sexpr.head(c)
        if h == "at":
            continue
        if h in ANGLED_KIDS:
            c = _rel_angle(c, fa, 360.0 if h == "pad" else 180.0)
        elif h == "zone":
            c = _zone_local(c, fx, fy, fa)
        out.append(c)
    return out


FP_CHILD_KINDS = {"fp_line", "fp_arc", "fp_circle", "fp_rect", "fp_poly", "fp_curve", "fp_text", "fp_text_box",
                  "textbox", "pad", "property", "zone", "model", "dimension", "image", "group"}
_UUID_KINDS = {"uuid", "tstamp"}


def _sort_key(c) -> str:
    def s(x):
        if not isinstance(x, tuple):
            return str(x)
        if integrity._is_atom(x):
            return f"{x[1]:.4f}" if x[0] == "n" else f"{x[0]}:{x[1]}"
        return "(" + " ".join(s(y) for y in x) + ")"
    return s(c)


def unordered_footprint(c):
    """Canonical footprint whose children (pads, graphics, texts, zones, models) compare as a multiset without
    their own uuids: pcbnew re-sorts them by board position when a part moves or turns, and an input saved from a
    file that had none gets fresh ones on every load. The footprint's own uuid, reference and side still count."""
    head, kids = [], []
    for x in c:
        if isinstance(x, tuple) and x and integrity._is_atom(x[0]) and x[0][1] in FP_CHILD_KINDS:
            kids.append(tuple(y for y in x if not (isinstance(y, tuple) and y and integrity._is_atom(y[0])
                                                    and y[0][1] in _UUID_KINDS)))
        else:
            head.append(x)
    return tuple(head) + tuple(sorted(kids, key=_sort_key))


def compare_parsed(input_board, placed_board, free: set[str]) -> dict:
    """{"ok", "diffs", "n_diffs", "info", "free_seen"}: the placed board equals the input but for free parts' (at)."""
    inp, plc = Path(input_board), Path(placed_board)
    diffs: list[dict] = []
    info: list[str] = []
    try:
        A, B = integrity.Board(inp), integrity.Board(plc)
    except (OSError, ValueError) as e:
        return {"ok": False, "diffs": [{"section": "parse", "what": str(e)}], "n_diffs": 1, "info": [],
                "free_seen": 0}
    for k in sorted(set(A.header) | set(B.header)):
        if A.header.get(k) != B.header.get(k):
            info.append(f"{k}: {A.header.get(k)} -> {B.header.get(k)}")
    if A.nets_declared is not None and B.nets_declared is not None and A.nets_declared != B.nets_declared:
        diffs.append({"section": "nets", "what": "declared nets differ",
                      "missing": sorted(A.nets_declared - B.nets_declared)[:20],
                      "added": sorted(B.nets_declared - A.nets_declared)[:20]})
    if A.nets_used != B.nets_used:
        diffs.append({"section": "nets", "what": "nets used by pads/zones differ",
                      "missing": sorted(A.nets_used - B.nets_used)[:20],
                      "added": sorted(B.nets_used - A.nets_used)[:20]})

    def items(board):
        out, seen = {}, 0
        for k, c in board.items.items():
            is_fp = sexpr.head(c) == "footprint"
            if is_fp and fp_uuid(c) in free:
                c = localize(c)
                seen += 1
            t = integrity.canon(c, board.netmap)
            out[k] = unordered_footprint(t) if is_fp else t
        return out, seen

    (ca, seen_a), (cb, _) = items(A), items(B)
    cb, b_items, repaired = integrity._pair_duplicates(A, B, ca, cb)
    if repaired:
        info.append(f"{repaired} items that share kind, reference and uuid paired by content, not file order")
    for k in sorted(set(ca) | set(cb)):
        if k not in cb:
            diffs.append({"section": integrity._section(k, A.items[k]), "key": k, "what": "missing in placed"})
        elif k not in ca:
            diffs.append({"section": integrity._section(k, b_items[k]), "key": k, "what": "added in placed"})
        elif not integrity._eq(ca[k], cb[k]):
            sub: list = []
            integrity._diff_nodes(ca[k], cb[k], k.split()[0], sub)
            diffs += [{"section": integrity._section(k, A.items[k]), "key": k, **d} for d in sub]

    ta = Counter(integrity.canon(t, A.netmap) for t in A.tracks)
    tb = Counter(integrity.canon(t, B.netmap) for t in B.tracks)
    if ta != tb:
        diffs.append({"section": "tracks", "what": "tracks or vias differ",
                      "missing": sum((ta - tb).values()), "added": sum((tb - ta).values())})
    integrity._compare_project(inp, plc, diffs)
    for d in diffs:
        if "routed" in d:
            d["placed"] = d.pop("routed")
        if d.get("what") in ("missing in routed", "added in routed"):
            d["what"] = d["what"].replace("routed", "placed")
    return {"ok": not diffs, "diffs": diffs[:MAX_DIFFS], "n_diffs": len(diffs), "info": info, "free_seen": seen_a}


# ---------------------------------------------------------------- geometry (pcbnew)

_GEOM_HEAD = r'''
import json, sys
import pcbnew as P
want, board, free_path, tol = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
if P.Version().split("+")[0] != want:
    print(json.dumps({"ok": False, "error": "pcbnew version " + P.Version()})); sys.exit(2)
NM2 = 1e12
b = P.LoadBoard(board)
free = set(json.load(open(free_path)))

def pad_box(fp):
    r = None
    for p in fp.Pads():
        q = p.GetBoundingBox()
        if r is None:
            r = P.BOX2I(q.GetOrigin(), q.GetSize())
        else:
            r.Merge(q)
    return r

def shape(fp):
    """(poly, kind) by ADR-0007. "courtyard": the courtyard of the footprint's own side. "pad box": no courtyard, so
    the pads' bounding box taken in the part's own frame (the footprint at rotation 0), turned and moved with the
    part: an oriented rectangle. (None, "none"): no courtyard and no pads, so no extent in P0."""
    s = P.SHAPE_POLY_SET()
    cy = fp.GetCourtyard(P.B_CrtYd if fp.IsFlipped() else P.F_CrtYd)
    if cy.OutlineCount() > 0:
        s.Append(cy)
        return s, "courtyard"
    if len(fp.Pads()) == 0:
        return None, "none"
    ang = fp.GetOrientation()
    fp.SetOrientation(P.EDA_ANGLE(0, P.DEGREES_T))
    r = pad_box(fp)
    fp.SetOrientation(ang)
    s.NewOutline()
    for x, y in ((r.GetX(), r.GetY()), (r.GetRight(), r.GetY()), (r.GetRight(), r.GetBottom()), (r.GetX(), r.GetBottom())):
        s.Append(x, y)
    s.Rotate(ang, fp.GetPosition())
    # guard on the rotation sense: the turned box must hold every pad centre of the part as it stands on the board
    if not all(s.Contains(p.GetPosition(), -1, 1000) for p in fp.Pads()):
        print(json.dumps({"ok": False, "error": "pad box of " + fp.GetReference() + " misses a pad centre"}))
        sys.exit(3)
    return s, "pad box"

def inter(a, c):
    t = P.SHAPE_POLY_SET()
    t.Append(a)
    t.BooleanIntersection(c)
    return t.Area() / NM2 if t.OutlineCount() else 0.0
'''
# _GEOM_HEAD (argv: pcbnew version, board, free uuids json, tolerance; defines b, free, shape, inter) is shared with
# eval/grid_pack.py, so the grid-packing baseline packs the same extents P0 judges.
_GEOM = _GEOM_HEAD + r'''
fps = list(b.GetFootprints())
uids = [fp.m_Uuid.AsString() for fp in fps]
shapes = dict((u, shape(fp)) for u, fp in zip(uids, fps))
area = P.SHAPE_POLY_SET()
area_ok = bool(b.GetBoardPolygonOutlines(area)) and area.OutlineCount() > 0
keeps = []
for z in b.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowFootprints():
        keeps.append((None, z))
for u, fp in zip(uids, fps):
    for z in fp.Zones():
        if z.GetIsRuleArea() and z.GetDoNotAllowFootprints():
            keeps.append((u, z))
parts, pairs = [], []
none = [{"uuid": u, "ref": fp.GetReference(), "free": u in free} for u, fp in zip(uids, fps) if shapes[u][0] is None]
for u, fp in zip(uids, fps):
    if u not in free:
        continue
    poly, kind = shapes[u]
    rec = {"uuid": u, "ref": fp.GetReference(), "side": "B" if fp.IsFlipped() else "F",
           "courtyard": kind == "courtyard", "extent": kind, "outside_mm2": None, "keepouts": []}
    if poly is None:  # no courtyard and no pads: nothing to hold inside the board area or out of a keep-out
        parts.append(rec)
        continue
    if area_ok:
        t = P.SHAPE_POLY_SET()
        t.Append(poly)
        t.BooleanSubtract(area)
        rec["outside_mm2"] = round(t.Area() / NM2, 6) if t.OutlineCount() else 0.0
    for owner, z in keeps:
        if owner == u or not z.IsOnLayer(fp.GetLayer()):
            continue
        a = inter(poly, z.Outline())
        if a > tol:
            rec["keepouts"].append({"zone": z.m_Uuid.AsString(), "name": z.GetZoneName(), "owner": owner,
                                    "mm2": round(a, 6)})
    parts.append(rec)
for i, fa in enumerate(fps):
    for j in range(i + 1, len(fps)):
        fb, ua, ub = fps[j], uids[i], uids[j]
        if ua not in free and ub not in free:
            continue
        if fa.IsFlipped() != fb.IsFlipped():
            continue
        (pa, ka), (pb, kb) = shapes[ua], shapes[ub]
        if pa is None or pb is None:
            continue
        if ka == "courtyard" and kb == "courtyard":
            continue
        if not pa.BBox().Intersects(pb.BBox()):
            continue
        a = inter(pa, pb)
        if a > tol:
            pairs.append({"a": fa.GetReference(), "b": fb.GetReference(), "uuids": [ua, ub], "mm2": round(a, 6)})
print(json.dumps({"ok": True, "area_ok": area_ok, "keepouts": len(keeps), "parts": parts, "box_overlaps": pairs,
                  "no_extent": none}))
'''


def geometry(placed_board, free: set[str], workdir: Path, timeout: float = 300.0) -> dict:
    fp = Path(workdir) / "free_uuids.json"
    fp.write_text(json.dumps(sorted(free)))
    cmd = [KICAD_PYTHON, "-c", _GEOM, KICAD_VERSION, str(placed_board), str(fp), repr(AREA_TOL_MM2)]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        raise PlacementError(f"geometry: timeout after {timeout} s") from e
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    res = json.loads(lines[-1]) if lines else {"ok": False, "error": (p.stderr or "no output")[-300:]}
    if p.returncode != 0 or not res.get("ok"):
        raise PlacementError(f"geometry: {res.get('error', p.returncode)}")
    bad = []
    if not res["area_ok"]:
        bad.append("no board area (outline does not close)")
    for r in res["parts"]:
        if r["outside_mm2"] is not None and r["outside_mm2"] > AREA_TOL_MM2:
            bad.append(f"{r['ref']} outside the board area ({r['outside_mm2']:.3f} mm2)")
        for k in r["keepouts"]:
            bad.append(f"{r['ref']} in keep-out {k['name'] or k['zone']} ({k['mm2']:.3f} mm2)")
    for q in res["box_overlaps"]:
        bad.append(f"{q['a']} overlaps {q['b']} (no courtyard: pad box, {q['mm2']:.3f} mm2)")
    res["problems"] = bad
    res["ok"] = not bad
    return res


# ---------------------------------------------------------------- courtyard overlap (KiCad DRC)

def overlap(placed_board, free: set[str], rules_from=None, keep_json=None) -> dict:
    res = drc.run(placed_board, rules_from=rules_from, keep_json=keep_json,
                  severity_overrides={"courtyards_overlap": "error"}, return_report=True)
    items = [v for v in res["report"].get("violations") or [] if v.get("type") == "courtyards_overlap"]
    hits = []
    for v in items:
        uu = [str(i.get("uuid")) for i in v.get("items") or []]
        if any(u in free for u in uu):
            hits.append({"items": [i.get("description", "")[:80] for i in v.get("items") or []], "uuids": uu})
    capped = len(items) >= DRC_CAP
    problems = [f"courtyards overlap: {' / '.join(h['items'])}" for h in hits]
    if capped:
        problems.append(f"courtyards_overlap report capped at {len(items)} items (fails closed)")
    return {"ok": not problems, "courtyards_overlap": len(items), "free_pairs": len(hits), "capped": capped,
            "hits": hits[:50], "problems": problems, "kicad_version": res.get("kicad_version")}


# ---------------------------------------------------------------- P0

def check(input_board, placed_board, fixed, workdir=None, keep_drc_json=None) -> dict:
    """P0 of placed_board against input_board; fixed = fixed.json path/dict or iterable of fixed uuids."""
    import tempfile

    fixed_u = load_fixed(fixed)
    tree = sexpr.parse_file(input_board)
    all_u = [fp_uuid(fp) for fp in footprints(tree)]
    free = {u for u in all_u if u and u not in fixed_u}
    dup = [u for u, n in Counter(all_u).items() if n > 1]
    out = {"P0_ok": False, "free": len(free), "fixed": len(fixed_u), "reasons": []}
    if dup or None in all_u:
        out["reasons"].append("input footprints without unique uuids: P0 pairs parts by uuid")
        return out
    unknown = fixed_u - set(all_u)
    if unknown:
        out["reasons"].append(f"fixed.json names {len(unknown)} uuids not in the input")
        return out
    out["parsed"] = compare_parsed(input_board, placed_board, free)
    if not out["parsed"]["ok"]:
        d = out["parsed"]["diffs"][0]
        out["reasons"].append(f"placed board differs from input beyond free placement ({out['parsed']['n_diffs']} "
                              f"diffs; first: {d.get('section')} {d.get('key', '')} {d.get('path', d.get('what', ''))})")
    with tempfile.TemporaryDirectory(prefix="p0-", dir=workdir) as td:
        try:
            out["geometry"] = geometry(placed_board, free, Path(td))
            out["reasons"] += out["geometry"]["problems"]
            # footprints with no courtyard and no pads: no extent in P0 (ADR-0007), named so a report can count them
            out["no_extent"] = sorted(r["ref"] for r in out["geometry"].get("no_extent", []))
        except PlacementError as e:
            out["geometry"] = {"ok": False, "error": str(e)}
            out["reasons"].append(str(e))
    try:
        out["overlap"] = overlap(placed_board, free, rules_from=input_board, keep_json=keep_drc_json)
        out["reasons"] += out["overlap"]["problems"]
    except drc.DRCError as e:
        out["overlap"] = {"ok": False, "error": str(e)}
        out["reasons"].append(f"DRC failed: {e}")
    out["P0_ok"] = not out["reasons"]
    return out


if __name__ == "__main__":  # python3 -m eval.placement <input> <placed> <fixed.json>
    import sys

    r = check(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps({"P0_ok": r["P0_ok"], "free": r["free"], "reasons": r["reasons"][:10]})[:2000])
