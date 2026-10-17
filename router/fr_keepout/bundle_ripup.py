"""pcb-15lw (grouping-model-v1, opt-in `--bundle-ripup`): rip up the predicted bundles that block an open connection.

After the last stage, in the time left: for each open connection whose straight corridor (one track width plus 2 minimum
gaps each side) is crossed by wires of nets in a predicted bundle, delete all copper of that bundle's nets, route the
open first with the grid A*, then re-route the bundle's connections together (the bundle's net order). The attempt is
kept only if shorts and rule errors do not rise and the opens fall; else `out` is left untouched (byte-equal).
"""
from __future__ import annotations

import math
import shutil
import sys
import time
from pathlib import Path

from eval import drc, geom, metrics, sexpr
from router.fr_keepout import fallback, reroute, ripup

ENABLED = False
MAX_TARGETS = 6
MIN_S = 40.0     # least time left for one attempt
TRY_S = 100.0    # most time one attempt may take


def _seg_dist(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _seg_seg(a, b, c, d) -> float:
    def ccw(p, q, r):
        return (r[1] - p[1]) * (q[0] - p[0]) - (q[1] - p[1]) * (r[0] - p[0])
    if ccw(a, c, d) * ccw(b, c, d) < 0 and ccw(a, b, c) * ccw(a, b, d) < 0:
        return 0.0
    return min(_seg_dist(a, c, d), _seg_dist(b, c, d), _seg_dist(c, a, b), _seg_dist(d, a, b))


def blockers(tree, net: str, pa, pb, bundle_of_net: dict, track_w: float, gap: float) -> dict:
    """{bundle index: [uuid of its tracks and vias crossing the corridor of pa-pb]}; only nets in a bundle, not `net`."""
    hw = track_w / 2 + 2 * gap
    nets = metrics.item_nets(tree)
    out: dict = {}
    for c in geom.copper(tree):
        kind = sexpr.head(c)
        if kind not in geom.COPPER_KINDS:
            continue
        u = geom.uuid_of(c)
        n = nets.get(u, "")
        if not n or n == net or n not in bundle_of_net:
            continue
        pts = geom.copper_points(c)
        if kind == "via":
            sz = sexpr.find(c, "size")
            w = float(sz[1]) if sz and len(sz) > 1 else 0.6
            d = _seg_dist(pts[0], pa, pb)
        else:
            wd = sexpr.find(c, "width")
            w = float(wd[1]) if wd and len(wd) > 1 else track_w
            d = min(_seg_seg(pa, pb, pts[i], pts[i + 1]) for i in range(len(pts) - 1))
        if d < hw + w / 2:
            out.setdefault(bundle_of_net[n], []).append(u)
    return out


def _net_items(tree, nets: set) -> set:
    nm = metrics.item_nets(tree)
    return {geom.uuid_of(c) for c in geom.copper(tree)
            if sexpr.head(c) in geom.COPPER_KINDS and nm.get(geom.uuid_of(c), "") in nets}


def _log(msg: str):
    print("bundle-ripup: " + msg, file=sys.stderr, flush=True)


def bundle_ripup(out, input_board, work, deadline: float, bdata: dict | None, open_fn=None, score_fn=None,
                 fallback_fn=None, track_w: float = 0.2, gap: float = 0.15) -> dict:
    """Edit `out` in place; a rejected attempt leaves it byte-identical. bdata: bundles.compute_sub() result."""
    out, input_board, work = Path(out), Path(input_board), Path(work)
    info: dict = {"attempts": [], "kept": 0, "bundles": len((bdata or {}).get("bundles", []))}
    if not bdata or not bdata.get("bundles"):
        info["skipped"] = "no bundles"
        return info
    open_fn = open_fn or (lambda p: fallback.connections_pos(
        drc.run(p, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)["report"]))
    score_fn = score_fn or (lambda p: reroute._score(p, input_board, work))
    fallback_fn = fallback_fn or (lambda p, dl, order: fallback.fallback(p, input_board, dl, net_order=order))
    bnet = {n: k for k, b in enumerate(bdata["bundles"]) for n in b["nets"]}
    best = score_fn(out)
    info["before"] = best
    cand = work / "bripup-cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if out.with_suffix(ext).exists():
            shutil.copyfile(out.with_suffix(ext), cand.with_suffix(ext))
    seen: set = set()
    while best[1] > 0 and len(info["attempts"]) < MAX_TARGETS and deadline - time.monotonic() > MIN_S:
        todo = [t for t in open_fn(out) if (t[1], t[2]) not in seen]
        if not todo:
            break
        net, ua, ub, pa, pb = todo[0]
        seen.add((ua, ub))
        tree = sexpr.parse_file(out)
        blk = blockers(tree, net, pa, pb, bnet, track_w, gap)
        att: dict = {"net": net, "blocked_by": {str(k): len(v) for k, v in blk.items()}}
        info["attempts"].append(att)
        if not blk:
            att["result"] = "no bundle in the way"
            _log(f"open {net}: no bundle in the way")
            continue
        order = [net]
        nets = set()
        for k in sorted(blk):
            order += [n for n in bdata["bundles"][k]["nets"] if n != net]
            nets |= set(bdata["bundles"][k]["nets"])
        nets.discard(net)
        shutil.copyfile(out, cand)
        ripped = _net_items(tree, nets)
        ripup.delete_items(cand, ripped)
        t0 = time.monotonic()
        try:
            fb = fallback_fn(cand, min(deadline - 5, t0 + TRY_S), order)
        except Exception as e:  # noqa: BLE001
            fb = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
        sc = score_fn(cand)
        att.update({"ripped": len(ripped), "nets": len(nets), "added": fb.get("added"), "score": sc,
                    "s": round(time.monotonic() - t0, 1)})
        keep = sc[0] <= best[0] and sc[2] <= best[2] and sc[1] < best[1]
        att["kept"] = keep
        _log(f"open {net} bundles {sorted(blk)} ripped {len(ripped)} score {best}->{sc} kept {keep} {att['s']}s")
        if keep:
            shutil.copyfile(cand, out)
            best = sc
            info["kept"] += 1
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru", ".kicad_prl"):
        cand.with_suffix(ext).unlink(missing_ok=True)
    info["after"] = best
    return info
