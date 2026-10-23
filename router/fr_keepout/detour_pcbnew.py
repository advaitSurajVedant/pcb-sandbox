"""pcbnew helper for detour.py (system python, KiCad 9; pcb-r0xj, v47).
  plan <pcb> <budget_s>          -> {"items": [{"net","width","path"}], "checked": n}: connections of the non-ground nets
                                    whose class width has no clear F.Cu path but whose minimum track width has.
  reserve <in> <out> <spec.json> -> adds rule areas (no tracks, no vias, F.Cu) named detour_reserve along each item
  strip <in> <out>               -> removes the detour_reserve rule areas
  zones <in> <out> <spec.json>   -> adds one zone per item (net, F.Cu, priority 50+i, pad connection FULL)
spec = [{"net","width","path"}]. Prints one JSON line."""
import json
import math
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pcbnew  # noqa: E402

NM = 1e6
MARK = "detour_reserve"
GROUND = re.compile(r"^[/]?(.*/)?(A|D|P)?GND[A-Z0-9_]*$|^VSS[A-Z0-9_]*$", re.I)
MAX_LEN_MM = 15.0
N = lambda v: int(round(v * NM))  # noqa: E731


def rect(x1, y1, x2, y2, w):
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1e-9
    ux, uy = dx / L, dy / L
    h = w / 2
    px, py = -uy * h, ux * h
    pts = [(x1 - ux * h + px, y1 - uy * h + py), (x2 + ux * h + px, y2 + uy * h + py),
           (x2 + ux * h - px, y2 + uy * h - py), (x1 - ux * h - px, y1 - uy * h - py)]
    ps = pcbnew.SHAPE_POLY_SET()
    ps.NewOutline()
    for x, y in pts:
        ps.Append(N(x), N(y))
    return ps


def area_of(item):
    area = pcbnew.SHAPE_POLY_SET()
    p = item["path"]
    for a, b in zip(p, p[1:]):
        area.BooleanAdd(rect(a[0], a[1], b[0], b[1], item["width"]))
    area.Simplify()
    return area


def plan(board, budget_s):
    from router.bundle_core import core, model, stubs
    from router.fr_keepout import plan_input
    t0 = time.monotonic()
    d = plan_input.load(board)
    core.canon_layers(d, board)
    ck = model.Checker(d)
    pro = {}
    try:
        pro = json.load(open(str(board).replace(".kicad_pcb", ".kicad_pro"))).get("board", {}).get("design_settings", {}).get("rules", {})
    except Exception:
        pass
    nw = max(float(pro.get("min_track_width", 0.2)), 0.1)
    nc = max(float(pro.get("min_clearance", 0.15)), 0.1)
    ix = stubs.Index(ck)
    items, checked = [], 0
    walled = {}

    def is_walled(net, P, w, cl):
        """True when no wire of width w leaves the pad at P for any of 8 points 1.2 mm away (F.Cu)."""
        k = (net, P)
        if k not in walled:
            ck.w, ck.c = w, max(cl, d["clearance"])
            ck.gap = max(ck.c, 0.3) + w / 2
            ok = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (.7, -.7), (-.7, .7), (-.7, -.7)):
                T = (P[0] + 1.2 * dx, P[1] + 1.2 * dy)
                if stubs.stub(ck, ix, "F.Cu", net, P, T, [P], step=0.1, max_exp=800):
                    ok = True
                    break
            walled[k] = not ok
        return walled[k]

    done = set()
    for c in sorted(d["conns"], key=lambda c: math.dist(c["a"], c["b"])):
        net = c["net"]
        if GROUND.match(net):
            continue
        w, cl = d["netcls"].get(net, (d["width"], d["clearance"]))
        if w <= nw + 1e-6:
            continue
        if time.monotonic() - t0 > budget_s or len(items) >= 40:
            break
        P, Q = tuple(c["a"]), tuple(c["b"])
        if math.dist(P, Q) > MAX_LEN_MM:
            continue
        ends = [e for e in (P, Q) if (net, e) not in done and is_walled(net, e, w, cl)]
        if not ends:
            continue
        checked += 1
        ck.w, ck.c = nw, nc
        ck.gap = max(ck.c, 0.3) + nw / 2
        path = stubs.stub(ck, ix, "F.Cu", net, P, Q, [P, Q], step=0.05, max_exp=6000)
        if path and sum(math.dist(a, b) for a, b in zip(path, path[1:])) <= MAX_LEN_MM:
            items.append({"net": net, "width": nw, "path": [list(p) for p in path]})
            done.update((net, e) for e in ends)
    return {"items": items, "checked": checked, "walled": sum(walled.values())}


def main():
    cmd = sys.argv[1]
    if cmd == "plan":
        print(json.dumps(plan(sys.argv[2], float(sys.argv[3]))))
        return
    b = pcbnew.LoadBoard(sys.argv[2])
    out = sys.argv[3]
    if cmd == "strip":
        n = 0
        for z in list(b.Zones()):
            if z.GetIsRuleArea() and z.GetZoneName() == MARK:
                b.Remove(z)
                n += 1
        pcbnew.SaveBoard(out, b)
        print(json.dumps({"removed": n}))
        return
    spec = json.load(open(sys.argv[4]))
    if cmd == "reserve":
        for it in spec:
            z = pcbnew.ZONE(b)
            z.SetIsRuleArea(True)
            z.SetZoneName(MARK)
            z.SetLayer(pcbnew.F_Cu)
            z.SetDoNotAllowTracks(True)
            z.SetDoNotAllowVias(True)
            z.SetDoNotAllowCopperPour(False)
            z.SetDoNotAllowPads(False)
            z.SetDoNotAllowFootprints(False)
            z.Outline().Append(area_of(it))
            b.Add(z)
    elif cmd == "zones":
        pro = {}
        try:
            pro = json.load(open(sys.argv[2].replace(".kicad_pcb", ".kicad_pro"))).get("board", {}).get("design_settings", {}).get("rules", {})
        except Exception:
            pass
        cl = max(float(pro.get("min_clearance", 0.2)), 0.1)
        for i, it in enumerate(spec):
            ni = b.FindNet(it["net"])
            if ni is None:
                continue
            z = pcbnew.ZONE(b)
            z.SetLayer(pcbnew.F_Cu)
            z.SetNetCode(ni.GetNetCode())
            z.SetIsFilled(False)
            z.SetAssignedPriority(50 + i)
            z.SetLocalClearance(N(cl))
            z.SetMinThickness(N(0.1))
            z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_NEVER)
            z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
            z.Outline().Append(area_of(it))
            b.Add(z)
    pcbnew.SaveBoard(out, b)
    print(json.dumps({"added": len(spec)}))


main()
