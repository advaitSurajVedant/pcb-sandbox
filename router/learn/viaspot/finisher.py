"""E242: the local via-spot finisher. Default off: nothing imports it but its launcher (scripts/e242_run.py).
On a finished board: each via-cause open gets a spot (arm M = the model's top spot; R = a random legal spot in the open's
pin box grown 3 mm, seeded; N = none, the window is centred on the open's midpoint). Nets with copper within RIP_MM of the
spot or of the pin-to-spot lines are ripped (tracks and vias; never pads or zones); the spot becomes a via of the open's net;
everything else stays as (type protect); one Freerouting run (reroute.reroute, one round, job = share of the board's budget)
lays ripped + open nets. Kept only if shorts and errors do not rise, no new DRC type, unconnected falls."""
from __future__ import annotations

import math
import random
import re
import shutil
import time
import uuid
from pathlib import Path

from eval import metrics, sexpr, geom

RIP_MM = 3.0
WHOLE_NET = True
NO_RIP = False  # E242 step 2: rip nothing, all copper stays locked
SCOPE = False  # E249: hand Freerouting only the open connections
DRY = False  # E249: build the DSN and count, no route
PRUNE = False  # E242 step 4: hole-to-hole-safe spots, delete new dangling vias/stubs after the import
H2H_MM = 0.25  # hole-to-hole clearance assumed when the board states none


def apply_e339(win=None):
    """E339: window mode. Only the tracks/vias within win mm of the spot and of the pin-to-spot lines are unlocked (not whole
    nets); spots shifted for hole-to-hole, dangling new copper pruned. Env E339_WIN=<mm> turns it on; unset = unchanged."""
    import os
    global RIP_MM, WHOLE_NET, NO_RIP, PRUNE
    w = win if win is not None else os.environ.get("E339_WIN")
    if not w:
        return False
    RIP_MM, WHOLE_NET, NO_RIP, PRUNE = float(w), False, False, True
    return True


def _seg_d(px, py, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _item_d(it, px, py):
    pts = geom.copper_points(it)
    if len(pts) == 1:
        return math.hypot(px - pts[0][0], py - pts[0][1])
    return min(_seg_d(px, py, pts[i], pts[i + 1]) for i in range(len(pts) - 1))


def sample_line(a, b, step=0.5):
    n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


def rip_set(tree, wins):
    """wins: [(net, [points])]. Returns (uuids of tracks/vias of other nets within RIP_MM of any point, nets ripped)."""
    nets = metrics.item_nets(tree)
    items = [(c, nets.get(geom.uuid_of(c), "")) for c in geom.copper(tree) if sexpr.head(c) in ("segment", "arc", "via")]
    uu, rn = set(), set()
    for net, pts in wins:
        for c, n in items:
            if not n or n == net:
                continue
            if any(_item_d(c, x, y) <= RIP_MM for x, y in pts):
                uu.add(geom.uuid_of(c))
                rn.add(n)
    if WHOLE_NET:  # a ripped net loses all its tracks and vias: no dangling remnants
        uu = {geom.uuid_of(c) for c, n in items if n in rn} | uu
    return uu, rn


def random_sites(routed, inp, opens, seed=0):
    """Arm R: per via-cause open a random legal spot in the pin box grown 3 mm (first legal of 60 draws)."""
    from router.fr_keepout import e204_vias as V
    from router.learn.viaspot import stage as S
    A = S._autopsy()
    b = A.parse_board(str(routed))
    rules = A.board_rules(str(inp), None, routed=b)
    clr = max(float(rules["clearance"]), 0.25) + 0.02
    edge = float(rules.get("edge_clearance", 0.3))
    import collections
    cnt = collections.Counter((v[2], v[3]) for v in b["vias"])
    size, drill = cnt.most_common(1)[0][0] if cnt else (0.8, 0.4)
    rng = random.Random(seed)
    V.EDGES[:] = []
    out = []
    for o in opens:
        (ax, ay), (bx, by) = o["a"], o["b"]
        x0, x1, y0, y1 = min(ax, bx) - 3, max(ax, bx) + 3, min(ay, by) - 3, max(ay, by) + 3
        for _ in range(60):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if V._legal(x, y, size / 2, o["net"], b["pads"], b["nets"], [], clr, b["bbox"], edge):
                out.append(dict(net=o["net"], x=round(x, 4), y=round(y, 4), size=size, drill=drill, open_a=o["a"], open_b=o["b"]))
                break
    return out


def mid_sites(opens):
    return [dict(net=o["net"], x=(o["a"][0] + o["b"][0]) / 2, y=(o["a"][1] + o["b"][1]) / 2, open_a=o["a"], open_b=o["b"]) for o in opens]


def make_candidate(routed, sites, with_via, dst, drop_min=0.0):
    """Copy routed to dst, delete the ripped nets' tracks/vias, add the spot vias. Returns info."""
    tree = sexpr.parse_file(routed)
    wins = []
    for s in sites:
        pts = [(s["x"], s["y"])] + sample_line(tuple(s["open_a"]), (s["x"], s["y"])) + sample_line((s["x"], s["y"]), tuple(s["open_b"]))
        wins.append((s["net"], pts))
    uu, rn = (set(), set()) if NO_RIP else rip_set(tree, wins)
    per_open = [] if NO_RIP else [len(rip_set(tree, [w])[1]) for w in wins]
    shutil.copyfile(routed, dst)
    p = Path(routed)
    for ext in (".kicad_pro", ".kicad_dru"):
        if p.with_suffix(ext).exists():
            shutil.copyfile(p.with_suffix(ext), Path(dst).with_suffix(ext))
    if uu:
        from router.fr_keepout import ripup
        ripup.delete_items(Path(dst), uu)
    n_via = 0
    if with_via:
        txt = Path(dst).read_text()
        ids = {nm: int(i) for i, nm in re.findall(r'^\s*\(net (\d+) "([^"]*)"\)', txt, re.M)}
        lines = []
        for s in sites:
            if s["net"] in ids and "size" in s:
                lines.append('\t(via (at %.4f %.4f) (size %s) (drill %s) (layers "F.Cu" "B.Cu") (net %d) (uuid "%s"))\n'
                             % (s["x"], s["y"], s["size"], s["drill"], ids[s["net"]], uuid.uuid4()))
        i = txt.rstrip().rfind(")")
        Path(dst).write_text(txt[:i].rstrip("\n") + "\n" + "".join(lines) + ")\n")
        n_via = len(lines)
    return {"ripped_nets": len(rn), "ripped_items": len(uu), "vias_added": n_via, "unlocked_per_open": per_open}


def _key(c):
    pts = tuple((round(x, 3), round(y, 3)) for x, y in geom.end_points(c))
    lay = sexpr.find(c, "layer")
    return (sexpr.head(c), pts if sexpr.head(c) == "via" else tuple(sorted(pts)), str(lay[1]) if lay is not None else "")


def drills(tree):
    """[(x, y, drill_diameter)] of every via and drilled pad."""
    out = []
    for c in geom.copper(tree):
        if sexpr.head(c) == "via":
            d = sexpr.find(c, "drill")
            x, y = geom.xy(c, "at")
            out.append((x, y, float(d[1]) if d is not None else 0.4))
    for fp in sexpr.children(tree, "footprint"):
        at = sexpr.find(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
        for p in sexpr.children(fp, "pad"):
            d = sexpr.find(p, "drill")
            if d is None:
                continue
            nums = [float(v) for v in d[1:] if not isinstance(v, list) and re.match(r"^-?[\d.]+$", str(v))]
            if not nums:
                continue
            pat = sexpr.find(p, "at")
            x, y = geom.transform(fx, fy, fa, float(pat[1]), float(pat[2]))
            out.append((x, y, max(nums)))
    return out


def shift_sites(routed, sites, h2h=H2H_MM):
    """Move a spot to the nearest point (rings of 0.1 mm up to 1.2 mm) whose drill keeps h2h from every other drill."""
    dr = drills(sexpr.parse_file(routed))
    out, moved, dropped = [], 0, 0
    for s in sites:
        r = float(s.get("drill", 0.4)) / 2

        def ok(x, y):
            return all(math.hypot(x - a, y - b) >= r + d / 2 + h2h for a, b, d in dr)
        if ok(s["x"], s["y"]):
            out.append(s)
            continue
        found = None
        for ring in range(1, 13):
            for k in range(8 * ring):
                th = 2 * math.pi * k / (8 * ring)
                x, y = s["x"] + 0.1 * ring * math.cos(th), s["y"] + 0.1 * ring * math.sin(th)
                if ok(x, y):
                    found = (x, y)
                    break
            if found:
                break
        if found:
            out.append(dict(s, x=round(found[0], 4), y=round(found[1], 4)))
            moved += 1
        else:
            dropped += 1
    return out, moved, dropped


def prune_dangling(cand, orig):
    """Delete new copper (not in orig) left dangling: a via touching fewer than two layers of its net's copper, a
    track with an end touching nothing of its net. Repeats until stable. Returns (vias removed, tracks removed)."""
    old = {_key(c) for c in geom.copper(sexpr.parse_file(orig))}
    tree = sexpr.parse_file(cand)
    metrics._normalize_uuids(tree)
    nets = metrics.item_nets(tree)
    pads = geom.pads(tree)
    nv = nt = 0
    while True:
        items = [c for c in geom.copper(tree) if sexpr.head(c) in ("segment", "arc", "via")]
        new = [c for c in items if _key(c) not in old]
        dead = set()
        for c in new:
            n = nets.get(geom.uuid_of(c), "")
            same = [d for d in items if d is not c and id(d) not in dead and nets.get(geom.uuid_of(d), "") == n]
            pn = [p for p in pads if p.net == n]
            if sexpr.head(c) == "via":
                x, y = geom.xy(c, "at")
                lays = set()
                for d in same:
                    if sexpr.head(d) != "via" and any(math.hypot(x - a, y - b) < 0.02 for a, b in geom.end_points(d)):
                        lays.update(geom.layers_of(d))
                for p in pn:
                    if math.hypot(x - p.x, y - p.y) <= min(p.w, p.h) / 2:
                        lays.update(["F.Cu", "B.Cu"] if any("*" in l for l in p.layers) else [l for l in p.layers if l.endswith(".Cu")])
                if len(lays) < 2:
                    dead.add(id(c))
            else:
                lay = geom.layers_of(c)[0]
                for a, b in geom.end_points(c):
                    hit = False
                    for d in same:
                        if sexpr.head(d) == "via":
                            vx, vy = geom.xy(d, "at")
                            hit = math.hypot(a - vx, b - vy) < 0.02
                        elif lay in geom.layers_of(d):
                            hit = any(math.hypot(a - u, b - v) < 0.02 for u, v in geom.end_points(d))
                        if hit:
                            break
                    if not hit:
                        for p in pn:
                            if math.hypot(a - p.x, b - p.y) <= min(p.w, p.h) / 2 + 0.01 and (lay in p.layers or any("*" in l for l in p.layers)):
                                hit = True
                                break
                    if not hit:
                        dead.add(id(c))
                        break
        if not dead:
            break
        nv += sum(1 for c in new if id(c) in dead and sexpr.head(c) == "via")
        nt += sum(1 for c in new if id(c) in dead and sexpr.head(c) != "via")
        tree[:] = [c for c in tree if id(c) not in dead]
    metrics._write(tree, Path(cand))
    return nv, nt


def finish(routed, inp, base_board, work, arm, job_s, seed=0, only=None):
    """arm: M, R or N. job_s: the Freerouting job seconds. only: restrict to these open indices (list of via opens)."""
    from router.fr_keepout import last_pass, reroute
    from router.learn.viaspot import stage as S
    t0 = time.monotonic()
    routed, inp, work, base_board = Path(routed).resolve(), Path(inp).resolve(), Path(work).resolve(), Path(base_board).resolve()
    work.mkdir(parents=True, exist_ok=True)
    opens = [o for o in S.via_opens(routed, inp) if o["class"] == "via"]
    if only is not None:
        opens = only(opens)
    info = {"arm": arm, "via_opens_before": len(opens)}
    if arm == "M":
        sites = S.model_sites(routed, inp, opens)
    elif arm == "R":
        sites = random_sites(routed, inp, opens, seed)
    else:
        sites = mid_sites(opens)
    if PRUNE and sites:
        sites, mv, dr = shift_sites(routed, sites)
        info.update(sites_moved=mv, sites_dropped_h2h=dr)
    info["sites"] = len(sites)
    cand = work / "cand.kicad_pcb"
    info.update(make_candidate(routed, sites, arm != "N", cand))
    before, _, bt0 = last_pass._score(routed, inp)
    if SCOPE or DRY:  # E249: only nets with open connections get a ratsnest; their copper and all others' stays fixed
        allop = S.via_opens(cand, inp)
        reroute.SCOPE_NETS = {o["net"] for o in allop}
        info["scope_connections"] = len(allop)
        info["scope_nets"] = len(reroute.SCOPE_NETS)
    reroute.DRY = DRY
    reroute.MAX_FR_S = float(job_s)
    reroute.RESERVE_S = 60.0
    r = reroute.reroute(cand, base_board, inp, inp, work, [], job_s + 70.0, True, rounds=1)
    info["reroute"] = {k: r.get(k) for k in ("before", "after", "stopped", "skipped")}
    if DRY:
        info["scope_dsn"] = (r.get("rounds") or [{}])[0].get("scope")
        info["s"] = round(time.monotonic() - t0, 1)
        return info
    if PRUNE:
        info["pruned_vias_tracks"] = prune_dangling(cand, routed)
    after, _, bt1 = last_pass._score(cand, inp)
    new_types = sorted(t for t, n in bt1.items() if n > bt0.get(t, 0))
    info.update(score_before=list(before), score_after=list(after), new_types=new_types,
                new_shorts=max(0, after[0] - before[0]), new_errors=max(0, after[2] - before[2]))
    info["kept"] = bool(after[0] <= before[0] and after[2] <= before[2] and after[1] < before[1] and not new_types)
    if info["kept"]:
        shutil.copyfile(cand, work / "kept.kicad_pcb")
    # via-cause opens after
    try:
        al = S.via_opens(cand, inp)
        info["via_opens_after"] = sum(1 for o in al if o["class"] == "via")
        nb, na = {}, {}
        for o in opens:
            nb[o["net"]] = nb.get(o["net"], 0) + 1
        for o in al:
            na[o["net"]] = na.get(o["net"], 0) + 1
        info["via_nets_before"] = len(nb)
        info["via_nets_fully_connected"] = sum(1 for n in nb if na.get(n, 0) == 0)
        info["via_net_opens_closed"] = sum(max(0, nb[n] - na.get(n, 0)) for n in nb)
    except Exception as e:  # noqa: BLE001
        info["via_opens_after"] = f"err {type(e).__name__}"
    info["s"] = round(time.monotonic() - t0, 1)
    return info
