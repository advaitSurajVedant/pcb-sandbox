"""pcb-512 step 2: informational P0 check of runs/builder/pl/BOARD/{reference,input,fixed.json}.

usage: python3 scripts/place_p0.py   (runs kicad python once per board; results runs/builder/pl/p0.jsonl; prints counts)
Checks: input vs reference (fixed parts, pads, nets, side unchanged; free parts wholly below the outline box),
reference (free courtyards inside outline minus cutouts, outside footprint keep-outs, no overlap with another courtyard).
"""
import json
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place.make_input import KICAD_PYTHON, KICAD_VERSION  # noqa: E402

SCRIPT = r"""
import json, sys
import pcbnew
P = pcbnew
assert P.Version().split("+")[0] == sys.argv[1]
d = sys.argv[2]
fixed = set(f["uuid"] for f in json.load(open(d + "/fixed.json"))["fixed"])
ref = P.LoadBoard(d + "/reference.kicad_pcb")
inp = P.LoadBoard(d + "/input.kicad_pcb")

def poly(fp):
    s = P.SHAPE_POLY_SET()
    cy = fp.GetCourtyard(P.B_CrtYd if fp.IsFlipped() else P.F_CrtYd)
    if cy.OutlineCount() > 0:
        s.Append(cy)
        return s
    # ADR-0007: a part without courtyard counts by its pads' box in its own frame (footprint at rotation 0),
    # rotated and moved with the part; a part without courtyard and pads has no extent.
    if fp.GetPadCount() == 0:
        return s
    ang = fp.GetOrientation()
    c = P.FOOTPRINT(fp)
    c.SetOrientation(P.EDA_ANGLE(0, P.DEGREES_T))
    r = None
    for p in c.Pads():
        q = p.GetBoundingBox()
        if r is None:
            r = P.BOX2I(q.GetOrigin(), q.GetSize())
        else:
            r.Merge(q)
    s.NewOutline()
    for x, y in ((r.GetX(), r.GetY()), (r.GetRight(), r.GetY()), (r.GetRight(), r.GetBottom()), (r.GetX(), r.GetBottom())):
        s.Append(x, y)
    s.Rotate(ang, fp.GetPosition())
    return s

fails = []
def sig(fp):
    return (fp.IsFlipped(), sorted((p.GetNumber(), p.GetNetname()) for p in fp.Pads()), str(fp.GetFPID().GetUniStringLibId()))
RR = dict((fp.m_Uuid.AsString(), fp) for fp in ref.GetFootprints())
II = dict((fp.m_Uuid.AsString(), fp) for fp in inp.GetFootprints())
if set(RR) != set(II):
    fails.append("set footprints differ")
for u in RR:
    if u not in II:
        continue
    a, b = RR[u], II[u]
    if sig(a) != sig(b):
        fails.append("sig " + a.GetReference())
    if u in fixed and ((a.GetX(), a.GetY(), a.GetOrientation().AsDegrees()) != (b.GetX(), b.GetY(), b.GetOrientation().AsDegrees())):
        fails.append("fixedmoved " + a.GetReference())
if len(ref.GetTracks()) != len(inp.GetTracks()) or len(ref.Zones()) != len(inp.Zones()):
    fails.append("trackszones differ")
eb = inp.GetBoardEdgesBoundingBox()
free = [u for u in RR if u not in fixed]
for u in free:
    pl = poly(II[u])
    if pl.OutlineCount() == 0:
        continue
    bb = pl.BBox()
    if bb.GetY() < eb.GetBottom():
        fails.append("notbelow " + II[u].GetReference())
area = P.SHAPE_POLY_SET()
ok = ref.GetBoardPolygonOutlines(area)
if (not ok) or area.OutlineCount() == 0:
    fails.append("noarea board")
keeps = [z for z in ref.Zones() if z.GetIsRuleArea() and z.GetDoNotAllowFootprints()]
polys = dict((u, poly(RR[u])) for u in RR)
causes = set()
for u in free:
    c = polys[u]
    t = P.SHAPE_POLY_SET()
    t.Append(c)
    t.BooleanSubtract(area)
    if t.OutlineCount() > 0:
        causes.add("outside_area")
    for z in keeps:
        if not z.IsOnLayer(RR[u].GetLayer()):
            continue
        t = P.SHAPE_POLY_SET()
        t.Append(c)
        t.BooleanIntersection(z.Outline())
        if t.OutlineCount() > 0:
            causes.add("keepout")
    for v in RR:
        if v == u or (v in free and v < u):
            continue
        if RR[v].GetLayer() != RR[u].GetLayer():
            continue
        if not c.BBox().Intersects(polys[v].BBox()):
            continue
        t = P.SHAPE_POLY_SET()
        t.Append(c)
        t.BooleanIntersection(polys[v])
        if t.OutlineCount() > 0 and t.Area() > 1000:
            causes.add("overlap")
print(json.dumps({"ok": True, "fails": fails, "causes": sorted(causes), "free": len(free), "keepouts": len(keeps)}))
"""


def one(d):
    try:
        p = subprocess.run([KICAD_PYTHON, "-c", SCRIPT, KICAD_VERSION, str(d)], capture_output=True, text=True, timeout=300)
        ln = [x for x in p.stdout.splitlines() if x.startswith("{")]
        r = json.loads(ln[-1]) if ln else {"ok": False, "error": (p.stderr or "")[-200:]}
    except Exception as e:  # noqa: BLE001
        r = {"ok": False, "error": str(e)[:200]}
    r["board"] = d.name
    r["pass"] = bool(r.get("ok")) and not r.get("fails") and not r.get("causes")
    return r


def main():
    root = R / "runs/builder/pl"
    dirs = sorted(d for d in root.iterdir() if (d / "fixed.json").exists())
    if len(sys.argv) > 1:
        dirs = [root / b for b in sys.argv[1:]]
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, dirs))
    if len(sys.argv) > 1:
        print(json.dumps(res)[:1500])
        return
    with open(root / "p0.jsonl", "w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    c = Counter()
    for r in res:
        if r["pass"]:
            c["pass"] += 1
        elif not r.get("ok"):
            c["error"] += 1
        else:
            for x in r["fails"]:
                c["fail:" + x.split(" ")[0]] += 1
            for x in r["causes"]:
                c[x] += 1
    print(json.dumps({"n": len(res), **c}))


if __name__ == "__main__":
    main()
