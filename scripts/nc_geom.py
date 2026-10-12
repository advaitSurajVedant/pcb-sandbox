"""pcb-6nsn item 3 worker, /usr/bin/python3 (pcbnew, read-only). Usage: nc_geom.py <out.json>
Per near-clean board (run r1; r2 has the same placed board): for every pad of every open net, in placed.kicad_pcb,
24 rays from the pad centre per copper layer: open if a track of the router's minimum width plus the board's default
clearance can run 2.5 mm beyond the pad's own edge without touching another net's pad, track, via or the board edge.
Blockers named with ref and FIXED/FREE. Also: for each open pair, the nets of routed copper (final routed board)
that cross the straight segment between the two items, per layer."""
import json
import math
import sys
from pathlib import Path

import pcbnew

R = Path("/home/advait/pcb-sandbox")
MM = 1e6
isl = json.load(open(R / "runs/builder/near-clean/islands.json"))
tab = [l.rstrip("\n").split("\t") for l in open(R / "runs/builder/near-clean/table.tsv")][1:]
EXTRA = 2.5
ANG = 24


def pt(x, y):
    return pcbnew.VECTOR2I(int(x * MM), int(y * MM))


def seg_cross(p, q, a, b):
    def o(u, v, w):
        return (v[0] - u[0]) * (w[1] - u[1]) - (v[1] - u[1]) * (w[0] - u[0])
    return o(p, q, a) * o(p, q, b) < 0 and o(a, b, p) * o(a, b, q) < 0


def main():
    out = {}
    boards = sorted({r[0] for r in tab})
    for b in boards:
        d = R / ("runs/eval/placement-v4-place-v2-e7-r1/place-v2/%s" % b)
        fx = json.load(open(R / ("data/boards/placement/%s/fixed.json" % b)))
        fixed = {f["ref"] for f in fx["fixed"]}
        pro = json.load(open(d / "placed.kicad_pro"))
        cls = [c for c in pro.get("net_settings", {}).get("classes", []) if c.get("name") == "Default"]
        clr = float(cls[0].get("clearance", 0.2)) if cls else 0.2
        minw = json.loads((d / "router.log").read_text().split("\n")[0])["minima"]["min_track_width"]
        hw = minw / 2 + clr
        bd = pcbnew.LoadBoard(str(d / "placed.kicad_pcb"))
        pads = list(bd.GetPads())
        trks = list(bd.Tracks())
        edge = [s for s in bd.GetDrawings() if s.GetLayer() == pcbnew.Edge_Cuts]
        layers = [pcbnew.F_Cu, pcbnew.B_Cu]
        names = {pcbnew.F_Cu: "F.Cu", pcbnew.B_Cu: "B.Cu"}
        nets = sorted({k.split("|")[2] for k in isl if k.startswith(b + "|")})
        brec = {"clearance": clr, "min_width": minw, "n_tracks_placed": len(trks), "pads": {}, "cross": []}
        for n in nets:
            for p in pads:
                if p.GetNetname() != n:
                    continue
                ref = "%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber())
                c = p.GetPosition()
                cx, cy = c.x / MM, c.y / MM
                lres = {}
                for L in layers:
                    if not p.IsOnLayer(L):
                        continue
                    openr, blockers = 0, {}
                    for k in range(ANG):
                        a = 2 * math.pi * k / ANG
                        left = None
                        blk = None
                        s = 0.0
                        while s < 12 and blk is None:
                            q = pt(cx + s * math.cos(a), cy + s * math.sin(a))
                            if left is None:
                                if not p.HitTest(q, 0):
                                    left = s
                            else:
                                if s - left > EXTRA:
                                    break
                                for o in pads:
                                    if o is p or o.GetNetname() == n or not o.IsOnLayer(L):
                                        continue
                                    if o.HitTest(q, int(hw * MM)):
                                        blk = o.GetParentFootprint().GetReference()
                                        break
                                if blk is None:
                                    for t in trks:
                                        if t.GetNetname() != n and (t.GetLayer() == L or t.Type() == pcbnew.PCB_VIA_T) \
                                                and t.HitTest(q, int(hw * MM)):
                                            blk = "track:" + t.GetNetname()
                                            break
                                if blk is None:
                                    for e in edge:
                                        if e.HitTest(q, int((hw + 0.3) * MM)):
                                            blk = "EDGE"
                                            break
                            s += 0.05
                        if blk is None:
                            openr += 1
                        else:
                            blockers[blk] = blockers.get(blk, 0) + 1
                    lres[names[L]] = {"open_rays": openr, "blockers": blockers}
                brec["pads"][n + "|" + ref] = {"layers": lres, "fixed_part": p.GetParentFootprint().GetReference() in fixed}
        brec["fixed_refs_blocking"] = sorted(fixed)
        # crossing of routed copper along each open pair
        rb = pcbnew.LoadBoard(str(d / "routed.kicad_pcb"))
        for r in tab:
            if r[0] != b or r[1] != "r1":
                continue
            pa = [float(v) for v in r[13].split(",")]
            pb = [float(v) for v in r[14].split(",")]
            cr = {}
            for t in rb.Tracks():
                if t.GetNetname() == r[2] or t.Type() == pcbnew.PCB_VIA_T:
                    continue
                s0, s1 = t.GetStart(), t.GetEnd()
                if seg_cross(pa, pb, (s0.x / MM, s0.y / MM), (s1.x / MM, s1.y / MM)):
                    cr.setdefault(t.GetLayerName(), set()).add(t.GetNetname())
            brec["cross"].append({"net": r[2], "a": r[3], "b": r[5], "dist": r[7],
                                  "crossed": {k: sorted(v) for k, v in cr.items()}})
        out[b] = brec
    json.dump(out, open(sys.argv[1], "w"), indent=1)
    for b, v in out.items():
        print(b[:20], "clr", v["clearance"], "w", v["min_width"], "tracks_placed", v["n_tracks_placed"],
              "pads", len(v["pads"]))


main()
