"""P0 canary boards for eval/placement.py (docs/PCB_END_TO_END.md §3, lines 82-84), built from the ecc83-pp demo.

build(out_dir) -> {case: board path}; every board has a same-stem .kicad_pro, plus out_dir/fixed.json.
pcbnew 9.0.8 (eval/kicad_py.py's Python) makes the reference: the demo without tracks, plus an internal cutout
(Edge.Cuts rectangle) and a rule area that forbids footprints, each in a free spot. From it: the input (free parts
in rows below the outline, rotation 0, side unchanged) and the pcbnew-made cases. The rest are text edits.

Controls (P0 passes): reference (the human placement), rotated (a free part turned 180 degrees about its box
centre). Canaries (P0 fails), one per §3 item: outside, cutout, keepout, overlap, fixed_moved, footprint_changed,
net_renamed, flipped, rule_loosened, keepout_deleted.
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
print(json.dumps({"ok": True, "X": X, "Y": Y, "F": F, "free": len(free), "fixed": len(fixed),
                  "cutout": [cx / MM, cy / MM, cs / MM], "keepout": [kx / MM, ky / MM, ks / MM]}))
'''


def _pcbnew(out: Path) -> dict:
    p = subprocess.run([KICAD_PYTHON, "-c", _SCRIPT, KICAD_VERSION, str(SRC), str(out), FIXED_REF.pattern],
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
    return {"cases": cases, "fixed": out / "fixed.json", "meta": meta}
