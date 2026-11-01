"""E303 (E303_ROOM=1, default off): before lanes are fixed, find signal pads of non-lane nets within NEAR mm of planned lane copper
that have no via spot left (ring of candidate spots around the pad, clear of lane copper and other-net pads); the lanes within NEAR
of such a pad are dropped from the fixed set (Freerouting then routes that net whole). Needs pcbnew (run with /usr/bin/python3)."""
from __future__ import annotations

import json
import math
import sys

NEAR = 1.2
VIA_R = 0.3


def _sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _lane_d(p, ln):
    pts = ln["pts"]
    return min(_sd(p, a, b) for a, b in zip(pts, pts[1:])) - ln["w"] / 2


def check(board_path, lanes, via_r=VIA_R, near=NEAR, ribbon=None) -> dict:
    import pcbnew
    b = pcbnew.LoadBoard(str(board_path))
    lane_nets = {l["net"] for l in lanes}
    # lanes.json holds the lane's middle only; the stretch into each pad is laid later, so extend straight to the pad centres
    lanes = [dict(l) for l in lanes]
    for l in lanes:
        ends = []
        for k in ("near", "far"):
            r, n = l[k].rsplit("-", 1)
            c = b.FindFootprintByReference(r).FindPadByNumber(n).GetPosition()
            ends.append([c.x / 1e6, c.y / 1e6])
        l["pts"] = [ends[0]] + list(l["pts"]) + [ends[1]]
    orig = lanes
    if ribbon:  # real lane copper: the tracks of the planner's ribbon board, one pseudo-lane per segment
        rb = pcbnew.LoadBoard(str(ribbon))
        clr = {l["net"]: l["clr"] for l in orig}
        lanes = [dict(net=t.GetNetname(), pts=[[t.GetStart().x / 1e6, t.GetStart().y / 1e6], [t.GetEnd().x / 1e6, t.GetEnd().y / 1e6]],
                      w=t.GetWidth() / 1e6, clr=clr.get(t.GetNetname(), 0.2))
                 for t in rb.GetTracks() if t.GetClass() != "PCB_VIA" and t.GetNetname() in clr]
    pads = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            c, sz = p.GetPosition(), p.GetSize()
            pads.append(dict(ref="%s-%s" % (fp.GetReference(), p.GetNumber()), net=p.GetNetname(), x=c.x / 1e6, y=c.y / 1e6,
                             r=max(sz.x, sz.y) / 2e6, th=p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)))
    cnt = {}
    for p in pads:
        cnt[p["net"]] = cnt.get(p["net"], 0) + 1
    walled, dropped = [], set()
    for p in pads:
        n = p["net"]
        if not n or cnt[n] < 2 or n in lane_nets:
            continue
        pc = (p["x"], p["y"])
        blk = [i for i, l in enumerate(lanes) if l["net"] != n and _lane_d(pc, l) - p["r"] <= near]
        if not blk:
            continue
        ok = False
        for rad in [p["r"] + via_r + 0.2 + 0.1 * k for k in range(9)]:
            for a in range(24):
                s = (pc[0] + rad * math.cos(a * math.pi / 12), pc[1] + rad * math.sin(a * math.pi / 12))
                # the spot, and the way from the pad edge to it (a 0.2 mm wire), must clear every other-net lane
                way = [(pc[0] + (s[0] - pc[0]) * f, pc[1] + (s[1] - pc[1]) * f) for f in (p["r"] / rad, 0.5 + p["r"] / rad / 2, 1.0)]
                if any(_lane_d(s, l) < via_r + l["clr"] or any(_lane_d(w, l) < 0.1 + l["clr"] for w in way)
                       for l in lanes if l["net"] != n):
                    continue
                if any(math.hypot(s[0] - q["x"], s[1] - q["y"]) < q["r"] + via_r + 0.2 for q in pads if q["net"] != n and q is not p):
                    continue
                ok = True
                break
            if ok:
                break
        if not ok:
            walled.append(dict(pad=p["ref"], net=n, blocking=[lanes[i]["net"] for i in blk]))
            dropped.update(blk)
    dn = {lanes[i]["net"] for i in dropped}
    di = [i for i, l in enumerate(orig) if l["net"] in dn]
    return dict(walled=walled, dropped=di, dropped_nets=sorted(dn), lanes=len(orig), segments=len(lanes))


def drop(lanes, rep) -> list:
    d = set(rep["dropped"])
    return [l for i, l in enumerate(lanes) if i not in d]


if __name__ == "__main__":
    board, lanes_p, out = sys.argv[1:4]
    rib = sys.argv[4] if len(sys.argv) > 4 else None
    lanes = json.load(open(lanes_p))
    r = check(board, lanes, ribbon=rib)
    json.dump(r, open(out, "w"), indent=1)
    print(json.dumps(dict(walled=len(r["walled"]), dropped=len(r["dropped"]), of=r["lanes"],
                          pads=[w["pad"] + ":" + w["net"] for w in r["walled"]][:12], dn=r["dropped_nets"][:10])))
