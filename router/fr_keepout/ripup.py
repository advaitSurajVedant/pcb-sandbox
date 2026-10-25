"""v28 (pcb-ykr5): rip up the copper in the way of a missing connection (stage of repair.py, flag repair.RIPUP).

For each missing connection: delete the tracks and vias (never pads or zones) of the <= 3 least-copper other nets
inside the box spanned by the pair's items grown by 1 mm, re-route with the grid A* (fallback.fallback routes the
missing pair and what the deletion broke), score, keep only if strictly better, else the board is left untouched.
"""
from __future__ import annotations

import shutil
import time
from pathlib import Path

from eval import drc, geom, metrics, sexpr
from router.fr_keepout import fallback

RIP_BOX_MM = 1.0
RIP_MAX_NETS = 3
RIP_MIN_S = 25.0
TRY_S = 90.0
PROGRESS_LOOP = False  # E099: past max_targets, go on while one of the last 2 targets was kept


def item_xy(tree, uuid: str):
    """(x, y) of a pad, track or via by uuid, or None."""
    for fp in sexpr.children(tree, "footprint"):
        for p in sexpr.children(fp, "pad"):
            if geom.uuid_of(p) == uuid:
                at = sexpr.find(fp, "at")
                fa = float(at[3]) if len(at) > 3 and not isinstance(at[3], list) else 0.0
                pat = sexpr.find(p, "at")
                return geom.transform(float(at[1]), float(at[2]), fa, float(pat[1]), float(pat[2]))
    for c in geom.copper(tree):
        if geom.uuid_of(c) == uuid:
            pts = geom.copper_points(c)
            return pts[0] if pts else None
    return None


def rip_plan(tree, net: str, ua: str, ub: str, box_mm: float = RIP_BOX_MM, max_nets: int = RIP_MAX_NETS):
    """(box, [(net, [uuid], copper_mm)] least copper first, at most max_nets); other nets' tracks and vias only."""
    pa, pb = item_xy(tree, ua), item_xy(tree, ub)
    if pa is None or pb is None:
        return None, []
    box = (min(pa[0], pb[0]) - box_mm, min(pa[1], pb[1]) - box_mm,
           max(pa[0], pb[0]) + box_mm, max(pa[1], pb[1]) + box_mm)
    nets = metrics.item_nets(tree)
    per: dict = {}
    for c in geom.copper(tree):
        if sexpr.head(c) not in ("segment", "arc", "via"):
            continue
        u = geom.uuid_of(c)
        n = nets.get(u, "")
        if not n or n == net:
            continue
        pts = geom.copper_points(c)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        if max(xs) < box[0] or min(xs) > box[2] or max(ys) < box[1] or min(ys) > box[3]:
            continue
        d = per.setdefault(n, [[], 0.0])
        d[0].append(u)
        d[1] += geom.length(c)
    order = sorted(per.items(), key=lambda kv: kv[1][1])[:max_nets]
    return box, [(n, v[0], round(v[1], 2)) for n, v in order]


def delete_items(board: Path, uuids: set) -> int:
    tree = sexpr.parse_file(board)
    metrics._normalize_uuids(tree)
    k = len(tree)
    tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in uuids)]
    metrics._write(tree, board)
    return k - len(tree)


def _more(info: dict, seen: set, max_targets: int, reset: bool = False) -> bool:
    """Loop condition: v40's target count; E099 progress; E102 window (kept something in the last WINDOW_S)."""
    from router.fr_keepout import shares
    if shares.WINDOW:
        now = time.monotonic()
        if reset or "_tg" not in info or info["kept"] != info.get("_k"):
            info["_k"], info["_tg"] = info["kept"], now
        return now - info["_tg"] <= shares.WINDOW_S
    return len(seen) < max_targets or (PROGRESS_LOOP and _recent_kept(info))


def _recent_kept(info: dict) -> bool:
    """E099: did one of the last two targets get a kept try."""
    return any(a.get("kept") or any(isinstance(x, dict) and x.get("kept") for x in a.get("tries", []))
               for a in info["attempts"][-2:])


def ripup(out, input_board, work, deadline: float, score_fn, max_targets: int = 6, open_first: bool = False) -> dict:
    """Edit `out` in place; never returns a worse board (a rejected attempt leaves it byte-identical).
    open_first (pcb-bcw0 step 4, opt-in): the open's own net is re-routed before the ripped wires (net_order), and a
    try rips at most 2 nets: each of the 2 least-copper nets alone, then both."""
    out, input_board, work = Path(out), Path(input_board), Path(work)
    info: dict = {"attempts": [], "kept": 0}
    best = score_fn(out)
    info["before"] = best
    cand = work / "rip-cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if out.with_suffix(ext).exists():
            shutil.copyfile(out.with_suffix(ext), cand.with_suffix(ext))
    seen: set = set()
    while best[1] > 0 and _more(info, seen, max_targets) and deadline - time.monotonic() > RIP_MIN_S:
        r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
        todo = [t for t in fallback.connections(r["report"]) if (t[1], t[2]) not in seen]
        if not todo:
            break
        net, ua, ub = todo[0]
        seen.add((ua, ub))
        box, plan = rip_plan(sexpr.parse_file(out), net, ua, ub)
        att: dict = {"net": net, "box": box and [round(v, 2) for v in box],
                     "plan": [(n, len(u), mm) for n, u, mm in plan], "tries": []}
        info["attempts"].append(att)
        if not plan:
            att["result"] = "nothing_to_rip"
            continue
        variants = [plan] + ([[p] for p in plan] if len(plan) > 1 else [])
        if open_first:
            two = plan[:2]
            variants = [[p] for p in two] + ([two] if len(two) > 1 else [])
        for var in variants:
            if deadline - time.monotonic() < RIP_MIN_S:
                att["tries"].append("time")
                break
            shutil.copyfile(out, cand)
            ripped = {u for _n, us, _mm in var for u in us}
            delete_items(cand, ripped)
            t0 = time.monotonic()
            try:
                fb = fallback.fallback(cand, input_board, min(deadline - 5, time.monotonic() + TRY_S),
                                       net_order=[net] if open_first else None)
            except Exception as e:  # noqa: BLE001
                fb = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
            sc = score_fn(cand)
            tr = {"nets": [n for n, _u, _m in var], "ripped": len(ripped), "added": fb.get("added"),
                  "score": sc, "s": round(time.monotonic() - t0, 1)}
            att["tries"].append(tr)
            if sc < best:
                shutil.copyfile(cand, out)
                best = sc
                info["kept"] += 1
                tr["kept"] = True
                break
    for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru", ".kicad_prl"):
        cand.with_suffix(ext).unlink(missing_ok=True)
    info["after"] = best
    return info


FR_MIN_S = 30.0  # v29: skip a Freerouting re-route with less time than this left
FR_TRY_S = 120.0


def ripup_fr(out, input_board, work, deadline: float, score_fn, no_fanout: bool = True, max_targets: int = 6) -> dict:
    """v29 (pcb-gq13): like ripup(), but the re-route of the deleted region is Freerouting's second pass
    (reroute.reroute, surviving wires protected), not the grid A*. Kept only if score_fn is strictly better."""
    from router.fr_keepout import reroute
    out, input_board, work = Path(out), Path(input_board), Path(work)
    info: dict = {"attempts": [], "kept": 0}
    best = score_fn(out)
    info["before"] = best
    cand = work / "rip-cand.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        if out.with_suffix(ext).exists():
            shutil.copyfile(out.with_suffix(ext), cand.with_suffix(ext))
    seen: set = set()
    old_min = reroute.MIN_S
    reroute.MIN_S = FR_MIN_S
    try:
        while best[1] > 0 and _more(info, seen, max_targets) and deadline - time.monotonic() > FR_MIN_S:
            r = drc.run(out, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
            todo = [t for t in fallback.connections(r["report"]) if (t[1], t[2]) not in seen]
            if not todo:
                break
            net, ua, ub = todo[0]
            seen.add((ua, ub))
            box, plan = rip_plan(sexpr.parse_file(out), net, ua, ub)
            att: dict = {"net": net, "box": box and [round(v, 2) for v in box],
                         "plan": [(n, len(u), mm) for n, u, mm in plan]}
            info["attempts"].append(att)
            if not plan:
                att["result"] = "nothing_to_rip"
                continue
            left = deadline - time.monotonic()
            if left < FR_MIN_S:
                att["result"] = "time"
                break
            shutil.copyfile(out, cand)
            ripped = {u for _n, us, _mm in plan for u in us}
            delete_items(cand, ripped)
            t0 = time.monotonic()
            try:
                ri = reroute.reroute(cand, input_board, input_board, input_board, work, [],
                                     min(left, FR_TRY_S), no_fanout, rounds=1)
            except Exception as e:  # noqa: BLE001
                ri = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
            sc = score_fn(cand)
            att.update({"ripped": len(ripped),
                        "fr": {k: ri.get(k) for k in ("before", "after", "rounds", "error", "skipped")},
                        "score": sc, "s": round(time.monotonic() - t0, 1)})
            if sc < best:
                shutil.copyfile(cand, out)
                best = sc
                info["kept"] += 1
                att["kept"] = True
    finally:
        reroute.MIN_S = old_min
        for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru", ".kicad_prl"):
            cand.with_suffix(ext).unlink(missing_ok=True)
    info["after"] = best
    return info
