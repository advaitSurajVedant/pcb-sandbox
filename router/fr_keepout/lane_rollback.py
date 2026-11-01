"""E298 (E298_ROLLBACK=1, off by default): per-lane rollback after the Freerouting import and legalize.
A lane (tight bus ribbon wire, work/lanes.json) is JOINED when same-net copper connects its near pad to its far pad.
For each lane that is not joined, every track and via of its net is deleted from the board; the second Freerouting
pass (reroute.reroute, existing wires protected) then routes only those nets.
`joined` / `plan` are pure Python (toy-tested); `rollback` runs in KiCad's python (pcbnew): /usr/bin/python3 -m
router.fr_keepout.lane_rollback <board> <lanes.json> <report.json>."""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

TOL = 0.02


def _sd(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def joined(tracks, vias, pad_a, pad_b) -> bool:
    """tracks: [((x1,y1),(x2,y2),layer,width)]; vias: [(x,y)]; pad_*: (x, y, radius). Same-net copper only."""
    n = len(tracks)
    par = list(range(n))

    def f(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x
    for i in range(n):
        a1, a2, la, _ = tracks[i]
        for j in range(i + 1, n):
            b1, b2, lb, _ = tracks[j]
            if la != lb:
                continue
            if min(math.dist(p, q) for p in (a1, a2) for q in (b1, b2)) <= TOL:
                par[f(i)] = f(j)
    for v in vias:
        on = [i for i in range(n) if min(math.dist(v, tracks[i][0]), math.dist(v, tracks[i][1])) <= TOL]
        for i in on[1:]:
            par[f(i)] = f(on[0])

    def touching(pad):
        return {f(i) for i in range(n) if _sd(pad[:2], tracks[i][0], tracks[i][1]) <= pad[2] + tracks[i][3] / 2 + 1e-6}
    return bool(touching(pad_a) & touching(pad_b))


def plan(lanes, tracks_by_net, vias_by_net, pads) -> dict:
    """lanes: lanes.json list; pads[k] = (pad_a, pad_b). -> {"joined": [k], "rolled": [k], "nets": [net names]}"""
    ok, bad, nets = [], [], []
    for k, ln in enumerate(lanes):
        t, v = tracks_by_net.get(ln["net"], []), vias_by_net.get(ln["net"], [])
        pa, pb = pads[k]
        if joined(t, v, pa, pb):
            ok.append(k)
        else:
            bad.append(k)
            if ln["net"] not in nets:
                nets.append(ln["net"])
    return {"joined": ok, "rolled": bad, "nets": nets}


def widen(lanes, res) -> dict:
    """E298 round 2: add, for each lane not joined, its ribbon neighbours (one each side, same group, list order)."""
    take = set(res["rolled"])
    for k in res["rolled"]:
        for j in (k - 1, k + 1):
            if 0 <= j < len(lanes) and lanes[j].get("group") == lanes[k].get("group"):
                take.add(j)
    nets = []
    for k in sorted(take):
        if lanes[k]["net"] not in nets:
            nets.append(lanes[k]["net"])
    return dict(res, rolled=sorted(take), nets=nets, open_n=len(res["rolled"]))


def escalate(lanes, res, pads, tracks_by_net, margin=0.2) -> dict:
    """E299 round 3: every lane of each bus (group) that still has a lane not joined goes out, plus every other net with
    copper within `margin` + half width of the straight pad-to-pad corridor of those lanes. pads[k] = (pad_a, pad_b)."""
    groups = {lanes[k].get("group") for k in res["rolled"]}
    take = {k for k, ln in enumerate(lanes) if ln.get("group") in groups}
    nets = []
    for k in sorted(take):
        if lanes[k]["net"] not in nets:
            nets.append(lanes[k]["net"])
    cross = []
    for k in sorted(take):
        a, b = pads[k][0][:2], pads[k][1][:2]
        for net, tl in tracks_by_net.items():
            if net in nets or net in cross or not net:
                continue
            if any(_sd(t[0], a, b) <= margin + t[3] / 2 or _sd(t[1], a, b) <= margin + t[3] / 2 or _segx(t[0], t[1], a, b)
                   for t in tl):
                cross.append(net)
    return dict(res, rolled=sorted(take), nets=nets + cross, open_n=len(res["rolled"]), crossing=cross)


def _segx(p1, p2, q1, q2) -> bool:
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p1, p2, q1) * o(p1, p2, q2) < 0 and o(q1, q2, p1) * o(q1, q2, p2) < 0


def site_nets(lanes, nets_done, tr, sites, r=1.5, margin=0.3) -> list:
    """E299 step 5: lane nets with copper within `r` of an open connection's pad, or within `margin` of the straight line
    between its two pads (sites = [[(x, y), (x, y)]]), that are not out yet. These lanes may be what walls a via in."""
    lane_nets = {ln["net"] for ln in lanes}
    out = []
    for net in sorted(lane_nets):
        if net in nets_done or net in out:
            continue
        for t in tr.get(net, []):
            w = t[3] / 2
            if any(_sd(a, t[0], t[1]) - w <= r or _sd(b, t[0], t[1]) - w <= r
                   or _sd(t[0], a, b) - w <= margin or _sd(t[1], a, b) - w <= margin or _segx(t[0], t[1], a, b)
                   for a, b in sites):
                out.append(net)
                break
    return out


def rollback(board_path, lanes_path, report_path=None, neighbours=False, whole_bus=False, sites_path=None) -> dict:
    import pcbnew
    b = pcbnew.LoadBoard(str(board_path))
    lanes = json.load(open(lanes_path))
    tr, vi, objs = {}, {}, {}
    for t in b.GetTracks():
        name = t.GetNetname()
        objs.setdefault(name, []).append(t)
        if t.GetClass() == "PCB_VIA":
            p = t.GetPosition()
            vi.setdefault(name, []).append((p.x / 1e6, p.y / 1e6))
        else:
            s, e = t.GetStart(), t.GetEnd()
            tr.setdefault(name, []).append(((s.x / 1e6, s.y / 1e6), (e.x / 1e6, e.y / 1e6), t.GetLayerName(), t.GetWidth() / 1e6))

    def pad(ref):
        r, n = ref.rsplit("-", 1)
        p = b.FindFootprintByReference(r).FindPadByNumber(n)
        c, sz = p.GetPosition(), p.GetSize()
        return (c.x / 1e6, c.y / 1e6, min(sz.x, sz.y) / 2e6)
    pads = [(pad(ln["near"]), pad(ln["far"])) for ln in lanes]
    res = plan(lanes, tr, vi, pads)
    if whole_bus:
        res = escalate(lanes, res, pads, tr)
    elif neighbours:
        res = widen(lanes, res)
    if sites_path and whole_bus:
        sites = [[tuple(a), tuple(c)] for a, c in json.load(open(sites_path))]
        extra = site_nets(lanes, set(res["nets"]), tr, sites)
        res["site_nets"] = extra
        res["nets"] = list(res["nets"]) + extra
    removed = 0
    for net in res["nets"]:
        for o in objs.get(net, []):
            b.Remove(o)
            removed += 1
    if removed:
        b.Save(str(board_path))
    res.update(lanes=len(lanes), joined_n=len(res["joined"]), rolled_n=len(res["rolled"]), removed_items=removed)
    if report_path:
        Path(report_path).write_text(json.dumps(res))
    return res


def run(board, work, neighbours=False, whole_bus=False, sites=None) -> dict:
    """Called from the router (any python): does the rollback in KiCad's python; returns the report."""
    work = Path(work)
    root = Path(__file__).resolve().parents[2]
    rep = work / "rollback.json"
    if sites:
        (work / "sites.json").write_text(json.dumps(sites))
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.lane_rollback", str(board), str(work / "lanes.json"), str(rep)] + (["--neighbours"] if neighbours else []) + (["--whole-bus"] if whole_bus else []) + (["--sites", str(work / "sites.json")] if sites else []),
                       cwd=root, capture_output=True, text=True, timeout=600)
    try:
        d = json.loads(rep.read_text())
        d.pop("joined", None)
        d["crossing_n"] = len(d.get("crossing", []))
        return d
    except Exception:  # noqa: BLE001
        return {"error": (r.stderr or r.stdout)[-200:]}


if __name__ == "__main__":
    import os
    out = rollback(sys.argv[1], sys.argv[2], sys.argv[3], "--neighbours" in sys.argv, "--whole-bus" in sys.argv,
                   sys.argv[sys.argv.index("--sites") + 1] if "--sites" in sys.argv else None)
    sys.stdout.write("\n" + json.dumps({k: v for k, v in out.items() if k in ("lanes", "joined_n", "rolled_n", "removed_items")}) + "\n")
    sys.stdout.flush()
    os._exit(0)
