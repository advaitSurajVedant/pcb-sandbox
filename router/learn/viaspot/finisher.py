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
    return {"ripped_nets": len(rn), "ripped_items": len(uu), "vias_added": n_via}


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
    info["sites"] = len(sites)
    cand = work / "cand.kicad_pcb"
    info.update(make_candidate(routed, sites, arm != "N", cand))
    before, _, bt0 = last_pass._score(routed, inp)
    reroute.MAX_FR_S = float(job_s)
    reroute.RESERVE_S = 60.0
    r = reroute.reroute(cand, base_board, inp, inp, work, [], job_s + 70.0, True, rounds=1)
    info["reroute"] = {k: r.get(k) for k in ("before", "after", "stopped", "skipped")}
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
