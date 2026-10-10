"""P0 canary boards for eval/placement.py (docs/PCB_END_TO_END.md §3, lines 82-84), built from the ecc83-pp demo.

build(out_dir) -> {case: board path}; every board has a same-stem .kicad_pro, plus out_dir/fixed.json.
pcbnew 9.0.8 (eval/kicad_py.py's Python) makes the reference: the demo without tracks, plus an internal cutout
(Edge.Cuts rectangle) and a rule area that forbids footprints, each in a free spot. From it: the input (free parts
in rows below the outline, rotation 0, side unchanged) and the pcbnew-made cases. The rest are text edits.

Controls (P0 passes): reference (the human placement), rotated (a free part turned 180 degrees about its box
centre). Canaries (P0 fails), one per §3 item: outside, cutout, keepout, overlap, fixed_moved, footprint_changed,
net_renamed, flipped, rule_loosened, keepout_deleted.

build(out)["nc"] = {"input", "cases", "meta"}: the no-courtyard family (docs/decisions/ADR-0007), with its own
input. Controls NC_CONTROLS: nc_control (two parts without courtyard, apart, inside a rule area that forbids tracks
only), nc_pair45_clear (both at 45 degrees, 0.4 mm apart: board-frame pad boxes overlap, own-frame boxes do not),
nc_logo_over_part and nc_logo_outside (a free footprint with no pads and no courtyard over a part / below the
outline). Canaries NC_CANARIES: nc_pair45_overlap, nc_pair0_overlap (pad boxes truly overlap).
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

from eval import sexpr
from eval.kicad_py import KICAD_PYTHON, KICAD_VERSION

SRC = Path(__file__).parent / "fixtures" / "ecc83-pp.kicad_pcb"
CONTROLS = ("reference", "rotated")
CANARIES = ("outside", "cutout", "keepout", "overlap", "fixed_moved", "footprint_changed", "net_renamed", "flipped",
            "rule_loosened", "keepout_deleted")
FIXED_REF = re.compile(r"^(J|P|CN|CON|X|H|MH|FID)\d*$", re.I)

_SCRIPT = r'''
import json, re, sys
import pcbnew as P
want, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
assert P.Version().split("+")[0] == want, P.Version()
MM = 1000000
FIXED = re.compile(sys.argv[4], re.I)

KEEP = []  # removed tracks stay referenced: freeing their wrappers inside a function crashed pcbnew 9.0.8

def load():
    b = P.LoadBoard(src)
    for t in list(b.GetTracks()):
        b.Remove(t)
        KEEP.append(t)
    return b

def box(fp):
    cy = fp.GetCourtyard(P.B_CrtYd if fp.IsFlipped() else P.F_CrtYd)
    if cy.OutlineCount() > 0:
        return cy.BBox()
    r = None
    for p in fp.Pads():
        q = p.GetBoundingBox()
        if r is None:
            r = P.BOX2I(q.GetOrigin(), q.GetSize())
        else:
            r.Merge(q)
    return r if r is not None else fp.GetBoundingBox(False)

b = load()
e = b.GetBoardEdgesBoundingBox()
taken = [box(fp) for fp in b.GetFootprints()]

def free_spot(size):
    step, margin = MM // 2, 2 * MM
    y = e.GetY() + 3 * MM
    while y + size < e.GetBottom() - 3 * MM:
        x = e.GetX() + 3 * MM
        while x + size < e.GetRight() - 3 * MM:
            cand = P.BOX2I(P.VECTOR2I(x - margin, y - margin), P.VECTOR2I(size + 2 * margin, size + 2 * margin))
            if not any(cand.Intersects(t) for t in taken):
                return x, y
            x += step
        y += step
    return None

spots = []
for size in (5 * MM, 4 * MM, 3 * MM):
    while len(spots) < 2:
        s = free_spot(size)
        if s is None:
            break
        spots.append((s, size))
        taken.append(P.BOX2I(P.VECTOR2I(s[0], s[1]), P.VECTOR2I(size, size)))
    if len(spots) == 2:
        break
assert len(spots) == 2, "no free spots"
(cx, cy), cs = spots[0]
(kx, ky), ks = spots[1]

def decorate(b):
    s = P.PCB_SHAPE(b)
    s.SetShape(P.SHAPE_T_RECT)
    s.SetStart(P.VECTOR2I(cx, cy))
    s.SetEnd(P.VECTOR2I(cx + cs, cy + cs))
    s.SetLayer(P.Edge_Cuts)
    s.SetWidth(MM // 10)
    b.Add(s)
    z = P.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowFootprints(True)
    for name in ("SetDoNotAllowTracks", "SetDoNotAllowVias", "SetDoNotAllowPads", "SetDoNotAllowZoneFills",
                 "SetDoNotAllowCopperPour"):
        if hasattr(z, name):
            getattr(z, name)(False)
    ls = P.LSET()
    ls.AddLayer(P.F_Cu)
    ls.AddLayer(P.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName("p0-keepout")
    o = z.Outline()
    o.NewOutline()
    for x, y in ((kx, ky), (kx + ks, ky), (kx + ks, ky + ks), (kx, ky + ks)):
        o.Append(x, y)
    b.Add(z)
    return b

ref = decorate(b)
P.SaveBoard(out + "/reference.kicad_pcb", ref)

def fps(b):
    return sorted(b.GetFootprints(), key=lambda f: f.GetReference())

def by_ref(b, r):
    return next(f for f in b.GetFootprints() if f.GetReference() == r)

fixed = [f for f in fps(ref) if FIXED.match(f.GetReference()) or f.IsLocked() or len(f.Pads()) == 0]
free = [f for f in fps(ref) if f not in fixed]
json.dump({"fixed": [{"uuid": f.m_Uuid.AsString(), "ref": f.GetReference(), "reason": "connector or hole"}
                     for f in fixed]}, open(out + "/fixed.json", "w"))
X, Y, F = free[0].GetReference(), free[1].GetReference(), fixed[0].GetReference()

def variant(name, edit):  # from the saved reference, so the cutout and keep-out keep their uuids
    b = P.LoadBoard(out + "/reference.kicad_pcb")
    edit(b)
    P.SaveBoard(out + "/" + name + ".kicad_pcb", b)

def to_input(b):
    x, y = e.GetX(), e.GetBottom() + 5 * MM
    rh = 0
    for f in [f for f in fps(b) if f.GetReference() in set(g.GetReference() for g in free)]:
        f.SetOrientationDegrees(0)
        r = box(f)
        if x > e.GetX() and x + r.GetWidth() > e.GetRight():
            x, y, rh = e.GetX(), y + rh + MM, 0
        f.Move(P.VECTOR2I(x - r.GetX(), y - r.GetY()))
        x += r.GetWidth() + MM
        rh = max(rh, r.GetHeight())

def centre_on(f, px, py):
    r = box(f)
    f.Move(P.VECTOR2I(px - (r.GetX() + r.GetWidth() // 2), py - (r.GetY() + r.GetHeight() // 2)))

def rotate180(b):
    f = by_ref(b, X)
    r = box(f)
    f.Rotate(P.VECTOR2I(r.GetX() + r.GetWidth() // 2, r.GetY() + r.GetHeight() // 2), P.EDA_ANGLE(180.0, P.DEGREES_T))

def flip(b):
    f = by_ref(b, X)
    for d in ("FLIP_DIRECTION_TOP_BOTTOM", "FLIP_DIRECTION_LEFT_RIGHT"):
        if hasattr(P, d):
            f.Flip(f.GetPosition(), getattr(P, d))
            return
    f.Flip(f.GetPosition(), False)

variant("input", to_input)
variant("rotated", rotate180)
variant("outside", lambda b: centre_on(by_ref(b, X), e.GetX() + e.GetWidth() // 2, e.GetBottom() + 10 * MM))
variant("cutout", lambda b: centre_on(by_ref(b, X), cx + cs // 2, cy + cs // 2))
variant("keepout", lambda b: centre_on(by_ref(b, X), kx + ks // 2, ky + ks // 2))
variant("overlap", lambda b: centre_on(by_ref(b, X), box(by_ref(b, Y)).GetX() + box(by_ref(b, Y)).GetWidth() // 2,
                                       box(by_ref(b, Y)).GetY() + box(by_ref(b, Y)).GetHeight() // 2))
variant("fixed_moved", lambda b: by_ref(b, F).Move(P.VECTOR2I(MM, 0)))
variant("flipped", flip)

# no-courtyard family (ADR-0007): a third free spot under a rule area that forbids tracks but not footprints
s3 = None
for size in (5 * MM, 4 * MM):
    s3 = free_spot(size)
    if s3 is not None:
        s3 = (s3[0], s3[1], size)
        break
assert s3 is not None, "no third free spot"

def tracks_only(b):
    m = 2 * MM  # free_spot keeps this margin clear around the spot
    z = P.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowFootprints(False)
    z.SetDoNotAllowTracks(True)
    for name in ("SetDoNotAllowVias", "SetDoNotAllowPads", "SetDoNotAllowZoneFills", "SetDoNotAllowCopperPour"):
        if hasattr(z, name):
            getattr(z, name)(False)
    ls = P.LSET()
    ls.AddLayer(P.F_Cu)
    ls.AddLayer(P.B_Cu)
    z.SetLayerSet(ls)
    z.SetZoneName("p0-tracks-only")
    o = z.Outline()
    o.NewOutline()
    for x, y in ((s3[0] - m, s3[1] - m), (s3[0] + s3[2] + m, s3[1] - m), (s3[0] + s3[2] + m, s3[1] + s3[2] + m),
                 (s3[0] - m, s3[1] + s3[2] + m)):
        o.Append(x, y)
    b.Add(z)

variant("nc_stage", tracks_only)
print(json.dumps({"ok": True, "X": X, "Y": Y, "F": F, "free": len(free), "fixed": len(fixed),
                  "cutout": [cx / MM, cy / MM, cs / MM], "keepout": [kx / MM, ky / MM, ks / MM],
                  "spot": [v / MM for v in s3],
                  "edge": [e.GetX() / MM, e.GetY() / MM, e.GetRight() / MM, e.GetBottom() / MM]}))
'''

# ---------------------------------------------------------------- no-courtyard family (ADR-0007)
# Three parts are added to the reference as text: N1 and N2 (two SMD pads, no courtyard; own-frame pad box
# NC_BOX_MM, centred on the part) and G1 (silk lines only: no pads, no courtyard). nc_input holds them below the
# outline; each case moves only them, so every case equals nc_input but for free parts' positions and rotations.
NC_BOX_MM = (3.0, 1.2)
LOGO_UUID = "a0000000-0000-4000-8000-000000000300"
NC_CONTROLS = ("nc_control", "nc_pair45_clear", "nc_logo_over_part", "nc_logo_outside")
NC_CANARIES = ("nc_pair45_overlap", "nc_pair0_overlap")
NC_LOGO_FREE = ("nc_logo_over_part", "nc_logo_outside")  # G1 is free here; elsewhere the tests list it as fixed
# Round-pad family (ADR-0007 amendment 1; its own input ncr_input, no G1): N1 has two round pads, 1.0 mm across,
# and stands at 45 degrees. The corners of its own-frame pad box (an oriented 3.0 x 1.0 mm rectangle) reach 0.207 mm
# past the box merged from the pads in the board frame. N2 (0 degrees) sits beside such a corner: its box never
# touches N1's board-frame box, and holds the corner (canary) or stays 0.05 mm clear of its tip (control).
NCR_BOX_MM = (3.0, 1.0)
NCR_CONTROLS = ("ncr_round45_clear",)
NCR_CANARIES = ("ncr_round45_corner",)
NCR_GAP_MM = {"ncr_round45_corner": 0.02, "ncr_round45_clear": 0.26}  # between the two board-frame boxes

_FONT = "(effects (font (size 1 1) (thickness 0.15)))"
_NOCY = ('(footprint "p0:nocourtyard" (layer "F.Cu") (uuid "a0000000-0000-4000-8000-000000000{n}00") (at {x} {y})'
         ' (property "Reference" "N{n}" (at 0 -1.6 0) (layer "F.SilkS") (uuid "a0000000-0000-4000-8000-000000000{n}01") '
         + _FONT + ')'
         ' (property "Value" "nocy" (at 0 1.6 0) (layer "F.Fab") (uuid "a0000000-0000-4000-8000-000000000{n}02") '
         + _FONT + ')'
         ' (attr smd)'
         ' (pad "1" smd {shape} (at -1 0) (size {size}) (layers "F.Cu" "F.Mask" "F.Paste")'
         ' (uuid "a0000000-0000-4000-8000-000000000{n}03"))'
         ' (pad "2" smd {shape} (at 1 0) (size {size}) (layers "F.Cu" "F.Mask" "F.Paste")'
         ' (uuid "a0000000-0000-4000-8000-000000000{n}04")))')
_LOGO_LINE = ('(fp_line (start {a} {b}) (end {c} {d}) (stroke (width 0.15) (type solid)) (layer "F.SilkS")'
              ' (uuid "a0000000-0000-4000-8000-00000000031{i}"))')
_LOGO = ('(footprint "p0:logo" (layer "F.Cu") (uuid "' + LOGO_UUID + '") (at {x} {y})'
         ' (property "Reference" "G1" (at 0 -4 0) (layer "F.SilkS") (uuid "a0000000-0000-4000-8000-000000000301") '
         + _FONT + ')'
         ' (property "Value" "logo" (at 0 4 0) (layer "F.Fab") (uuid "a0000000-0000-4000-8000-000000000302") '
         + _FONT + ')'
         ' (attr board_only exclude_from_pos_files exclude_from_bom) {lines})')

_NC_SCRIPT = r'''
import json, math, sys
import pcbnew as P
want, out, over = sys.argv[1], sys.argv[2], sys.argv[6]
assert P.Version().split("+")[0] == want, P.Version()
MM = 1000000
cx, cy = float(sys.argv[3]) * MM, float(sys.argv[4]) * MM  # centre of the free spot
below = float(sys.argv[5]) * MM                              # a y below the outline
info = {}

def by_ref(b, r):
    return next(f for f in b.GetFootprints() if f.GetReference() == r)

def place(b, ref, x, y, deg=0.0):
    f = by_ref(b, ref)
    f.SetOrientationDegrees(deg)
    f.SetPosition(P.VECTOR2I(int(round(x)), int(round(y))))
    return f

def pads(f):
    return sorted(f.Pads(), key=lambda p: p.GetNumber())

def board_box(f):
    xs, ys = [], []
    for p in f.Pads():
        q = p.GetBoundingBox()
        xs += [q.GetX(), q.GetRight()]
        ys += [q.GetY(), q.GetBottom()]
    return min(xs), min(ys), max(xs), max(ys)

def pair(b, deg, perp, along=0.0):
    """N1 and N2 at deg about the spot centre, N2 offset from N1 by `along` mm on N1's pad axis and `perp` mm
    across it. The axis is read from N1's pad centres on the board, so no rotation convention is assumed."""
    a = place(b, "N1", cx, cy, deg)
    p = pads(a)
    ux, uy = p[1].GetPosition().x - p[0].GetPosition().x, p[1].GetPosition().y - p[0].GetPosition().y
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    ox, oy = (along * ux - perp * uy) * MM / 2, (along * uy + perp * ux) * MM / 2
    a = place(b, "N1", cx - ox, cy - oy, deg)
    c = place(b, "N2", cx + ox, cy + oy, deg)
    ra, rc = board_box(a), board_box(c)
    w = min(ra[2], rc[2]) - max(ra[0], rc[0])
    h = min(ra[3], rc[3]) - max(ra[1], rc[1])
    return {"axis": [round(ux, 4), round(uy, 4)], "board_box_overlap_mm2": round(max(w, 0) * max(h, 0) / 1e12, 4)}

def variant(name, edit, src="nc_input"):
    b = P.LoadBoard(out + "/" + src + ".kicad_pcb")
    info[name] = edit(b)
    P.SaveBoard(out + "/" + name + ".kicad_pcb", b)

def corner(b, gap):
    """Round-pad N1 at 45 degrees on the spot centre; N2 at 0 degrees beside the corner of N1's own-frame pad box
    that points along y, its board-frame box `gap` mm from N1's board-frame box. The corner is found from N1's pad
    centres on the board, so no rotation convention is assumed. corner_depth_mm = how far the corner's tip reaches
    into N2's box (negative: clear of it); the shared area is its square (a right-angled tip at 45 degrees)."""
    hl, hw = float(sys.argv[7]) / 2, float(sys.argv[8]) / 2
    a = place(b, "N1", cx, cy, 45.0)
    p = pads(a)
    ux, uy = p[1].GetPosition().x - p[0].GetPosition().x, p[1].GetPosition().y - p[0].GetPosition().y
    n = math.hypot(ux, uy)
    ux, uy = ux / n, uy / n
    s2 = 1.0 if ux * uy > 0 else -1.0
    kx, ky = hl * ux - hw * s2 * uy, hl * uy + hw * s2 * ux  # the corner, mm from N1's centre
    sg = 1.0 if ky > 0 else -1.0
    ra = board_box(a)
    reach = (ra[3] - cy if sg > 0 else cy - ra[1]) / MM  # N1's board-frame box along that direction
    c = place(b, "N2", cx + kx * MM, cy, 0.0)
    rc = board_box(c)
    hh = (rc[3] - rc[1]) / 2 / MM
    c = place(b, "N2", cx + kx * MM, cy + sg * (reach + gap + hh) * MM, 0.0)
    ra, rc = board_box(a), board_box(c)
    w = min(ra[2], rc[2]) - max(ra[0], rc[0])
    h = min(ra[3], rc[3]) - max(ra[1], rc[1])
    return {"axis": [round(ux, 4), round(uy, 4)], "corner": [round(kx, 4), round(ky, 4)],
            "board_box_overlap_mm2": round(max(w, 0) * max(h, 0) / 1e12, 4) if w > 0 and h > 0 else 0.0,
            "board_box_gap_mm": round(-h / MM, 4), "corner_depth_mm": round(abs(ky) - reach - gap, 4)}

def logo_over(b):
    r = pair(b, 0.0, 2.4)
    t = by_ref(b, over).GetPosition()
    place(b, "G1", t.x, t.y)
    return r

def logo_outside(b):
    r = pair(b, 0.0, 2.4)
    place(b, "G1", cx, below)
    return r

b = P.LoadBoard(out + "/nc_raw.kicad_pcb")
P.SaveBoard(out + "/nc_input.kicad_pcb", b)  # pcbnew-canonical, like every case made from it
variant("nc_control", lambda b: pair(b, 0.0, 2.4))
variant("nc_pair45_clear", lambda b: pair(b, 45.0, 1.6))
variant("nc_pair45_overlap", lambda b: pair(b, 45.0, 0.8))
variant("nc_pair0_overlap", lambda b: pair(b, 0.0, 0.4, 1.0))
variant("nc_logo_over_part", logo_over)
variant("nc_logo_outside", logo_outside)
b = P.LoadBoard(out + "/ncr_raw.kicad_pcb")
P.SaveBoard(out + "/ncr_input.kicad_pcb", b)
for name, gap in json.loads(sys.argv[9]).items():
    variant(name, lambda b, gap=gap: corner(b, gap), "ncr_input")
print(json.dumps({"ok": True, "cases": info}))
'''


def _pcbnew(out: Path, script: str = _SCRIPT, args: tuple | None = None) -> dict:
    args = (str(SRC), str(out), FIXED_REF.pattern) if args is None else args
    p = subprocess.run([KICAD_PYTHON, "-c", script, KICAD_VERSION, *args],
                       capture_output=True, text=True, timeout=300)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    if p.returncode != 0 or not lines:
        err = "\n".join(ln for ln in (p.stderr + p.stdout).splitlines() if "swig/python" not in ln)
        raise RuntimeError(f"p0 fixtures: exit {p.returncode}: {err[-800:]}")
    return json.loads(lines[-1])


def _copy_case(out: Path, name: str) -> Path:
    dst = out / f"{name}.kicad_pcb"
    shutil.copyfile(out / "reference.kicad_pcb", dst)
    shutil.copyfile(out / "reference.kicad_pro", dst.with_suffix(".kicad_pro"))
    return dst


def _fp(tree, ref):
    for fp in sexpr.children(tree, "footprint"):
        for p in sexpr.children(fp, "property"):
            if len(p) > 2 and p[1] == "Reference" and p[2] == ref:
                return fp
    raise KeyError(ref)


def _write(tree, path: Path):
    path.write_text(sexpr.dump(tree) + "\n")


def build(out) -> dict:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    meta = _pcbnew(out)
    for name in ("input", "rotated", "outside", "cutout", "keepout", "overlap", "fixed_moved", "flipped"):
        pro = out / f"{name}.kicad_pro"
        if not pro.exists():  # SaveBoard may skip the project file; the rules are the reference's
            shutil.copyfile(out / "reference.kicad_pro", pro)

    p = _copy_case(out, "footprint_changed")  # a free part's pad 1 grows by 0.2 mm
    t = sexpr.parse_file(p)
    pad = sexpr.children(_fp(t, meta["X"]), "pad")[0]
    size = sexpr.find(pad, "size")
    assert size is not None
    size[1], size[2] = f"{float(size[1]) + 0.2:g}", f"{float(size[2]) + 0.2:g}"
    _write(t, p)

    p = _copy_case(out, "net_renamed")  # GND becomes GND_X on the declaration and every reference to it
    p.write_text(p.read_text().replace('"GND"', '"GND_X"'))

    p = _copy_case(out, "rule_loosened")  # Default netclass clearance halved in the project file
    pro = json.loads(p.with_suffix(".kicad_pro").read_text())
    cls = pro["net_settings"]["classes"][0]
    cls["clearance"] = round(float(cls["clearance"]) / 2, 4)
    p.with_suffix(".kicad_pro").write_text(json.dumps(pro, indent=2))

    p = _copy_case(out, "keepout_deleted")  # the footprint keep-out removed
    t = sexpr.parse_file(p)
    t[:] = [c for c in t if not (sexpr.head(c) == "zone" and "p0-keepout" in sexpr.dump(c))]
    _write(t, p)

    cases = {n: out / f"{n}.kicad_pcb" for n in ("input",) + CONTROLS + CANARIES}
    missing = [n for n, q in cases.items() if not q.exists()]
    if missing:
        raise RuntimeError(f"p0 fixtures missing {missing}")
    return {"cases": cases, "fixed": out / "fixed.json", "meta": meta, "nc": _nc_family(out, meta)}


def _nc_family(out: Path, meta: dict) -> dict:
    """{"input", "cases", "meta"}: the no-courtyard family. Its fixed list is out/fixed.json (N1, N2, G1 are free)."""
    ex, _, _, eb = meta["edge"]
    sx, sy, ss = meta["spot"]
    t = sexpr.parse_file(out / "nc_stage.kicad_pcb")
    lines = " ".join(_LOGO_LINE.format(a=a, b=b, c=c, d=d, i=i) for i, (a, b, c, d) in
                     enumerate(((-3, -3, 3, -3), (3, -3, 3, 3), (3, 3, -3, 3), (-3, 3, -3, -3))))
    rect = {"shape": "rect", "size": "1 1.2"}
    for text in (_NOCY.format(n=1, x=ex + 5, y=eb + 10, **rect), _NOCY.format(n=2, x=ex + 12, y=eb + 10, **rect),
                 _LOGO.format(x=ex + 25, y=eb + 12, lines=lines)):
        t.append(sexpr.parse(text))
    _write(t, out / "nc_raw.kicad_pcb")
    # round-pad family (ADR-0007 amendment 1): N1 with two round pads (own-frame pad box NCR_BOX_MM), N2 as above
    t = sexpr.parse_file(out / "nc_stage.kicad_pcb")
    for text in (_NOCY.format(n=1, x=ex + 5, y=eb + 10, shape="circle", size="1 1"),
                 _NOCY.format(n=2, x=ex + 12, y=eb + 10, **rect)):
        t.append(sexpr.parse(text))
    _write(t, out / "ncr_raw.kicad_pcb")
    m = _pcbnew(out, _NC_SCRIPT, (str(out), repr(sx + ss / 2), repr(sy + ss / 2), repr(eb + 12), meta["X"],
                                  repr(NCR_BOX_MM[0]), repr(NCR_BOX_MM[1]), json.dumps(NCR_GAP_MM)))
    names = NC_CONTROLS + NC_CANARIES
    for name in ("nc_input", "ncr_input") + names + NCR_CONTROLS + NCR_CANARIES:
        shutil.copyfile(out / "reference.kicad_pro", out / f"{name}.kicad_pro")
    cases = {n: out / f"{n}.kicad_pcb" for n in names}
    missing = [n for n, q in cases.items() if not q.exists()]
    if missing or not (out / "nc_input.kicad_pcb").exists():
        raise RuntimeError(f"p0 no-courtyard fixtures missing {missing}")
    rcases = {n: out / f"{n}.kicad_pcb" for n in NCR_CONTROLS + NCR_CANARIES}
    missing = [n for n, q in rcases.items() if not q.exists()]
    if missing or not (out / "ncr_input.kicad_pcb").exists():
        raise RuntimeError(f"p0 round-pad fixtures missing {missing}")
    return {"input": out / "nc_input.kicad_pcb", "cases": cases, "meta": m["cases"],
            "round": {"input": out / "ncr_input.kicad_pcb", "cases": rcases}}
