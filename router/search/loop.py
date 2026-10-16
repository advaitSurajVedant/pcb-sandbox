"""joint-search v1 (pcb-aji): frozen fr-keepout v21 as state 0, then rip-up + route moves, keep only better states.

CLI: python -m router.search <input.kicad_pcb> <output.kicad_pcb> <budget_s> <seed>
Route move = router.fr_keepout.reroute.reroute (pass 2 of the frozen pipeline: existing copper becomes
(type protect), Freerouting adds the missing routes, session imported into the unrouted base board), 1 round.
Value of a state = (shorts, unconnected after the evaluator's prune loop, DRC errors before pruning); smaller wins.
Not the scorer. Place moves are off. Nothing under router/fr_keepout/ is edited.
"""
from __future__ import annotations

import copy
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

from eval import drc, geom, integrity, metrics, sexpr
from router.fr_keepout import fallback, reroute

MARGIN_S = 25.0        # kept at the end (copy, integrity check)
VALUE_EST_S = 20.0     # value() of a state: DRC + prune rounds (re-estimated from the first one)
MOVE_MIN_S = 90.0      # reroute needs >= 60 s (MIN_S) and gives Freerouting left-60: below this no move
MOVE_MAX_S = 200.0
PRUNE_ROUNDS = 30
CROSS_BOX_MM = 2.0
MAX_MOVES = 12


def value(path: Path, inp: Path, work: Path, deadline: float) -> dict:
    """Replay of the evaluator's prune loop (eval/metrics.py tiers), capped by rounds and `deadline`."""
    t0 = time.monotonic()
    tree = sexpr.parse_file(path)
    metrics._normalize_uuids(tree)
    floor, old = metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp))
    first = None
    legal = copy.deepcopy(tree)
    rounds, deleted = 0, 0
    cur = metrics._write(legal, work / "v0.kicad_pcb")
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), cur.with_suffix(ext))
    r = drc.run(cur, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    shorts = metrics.count_shorts(r["report"], metrics.item_nets(tree))[0]
    while True:
        own = metrics.own_checks(legal, floor, old)
        bad = metrics._bad_uuids(r["report"]) | {o["uuid"] for o in own if o["uuid"]}
        n_err, _ = metrics._error_count(r)
        if first is None:
            first = n_err + len(own)
        cu = {geom.uuid_of(c) for c in geom.copper(legal)}
        zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone")
                 if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
        bad_cu, bad_zones = bad & cu, bad & zones
        if not bad_cu and not bad_zones:
            break
        if rounds >= PRUNE_ROUNDS or time.monotonic() > deadline:
            break
        rounds += 1
        legal[:] = [c for c in legal if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in bad_cu)]
        for z in sexpr.children(legal, "zone"):
            if geom.uuid_of(z) in bad_zones:
                z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
        deleted += len(bad_cu)
        p = metrics._write(legal, work / f"v{rounds}.kicad_pcb")
        cur = p
        for ext in (".kicad_pro", ".kicad_dru"):
            if inp.with_suffix(ext).exists():
                shutil.copyfile(inp.with_suffix(ext), p.with_suffix(ext))
        r = drc.run(p, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    if rounds == 0 and r["unconnected"] < metrics.UNCONNECTED_CAP:
        u = r["unconnected"]
    else:
        u = metrics.unconnected(legal, inp, work, "val")["unconnected"]
    return {"v": (shorts, u, first), "shorts": shorts, "unconnected": u, "errors": first, "deleted": deleted,
            "rounds": rounds, "report": r["report"], "tree": tree, "legal_path": str(cur), "s": round(time.monotonic() - t0, 1)}


def rip_sets_per_item(val: dict, k: int) -> list[list[str]]:
    """--rip-k K > 1: one set per unconnected item: its own net(s) plus up to K other nets with the most copper
    inside the item's corridor (the box of its two ends grown by CROSS_BOX_MM). Fewest nets first, then fewest
    ripped copper items; each set once; nets with fixed copper are dropped later by rip()."""
    tree, rep = val["tree"], val["report"]
    nets = metrics.item_nets(tree)
    per_net: dict[str, int] = {}
    cu = [(c, nets.get(geom.uuid_of(c), "")) for c in geom.copper(tree)]
    for _, n in cu:
        if n:
            per_net[n] = per_net.get(n, 0) + 1
    seen: dict[tuple, int] = {}
    for v in rep.get("unconnected_items") or []:
        its = v.get("items") or []
        own = sorted({nets.get(i.get("uuid"), "") for i in its} - {""})
        pts = [(i["pos"]["x"], i["pos"]["y"]) for i in its if isinstance(i.get("pos"), dict)]
        if not own or not pts:
            continue
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        b = (min(xs) - CROSS_BOX_MM, min(ys) - CROSS_BOX_MM, max(xs) + CROSS_BOX_MM, max(ys) + CROSS_BOX_MM)
        count: dict[str, int] = {}
        for c, n in cu:
            if n and n not in own and any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for x, y in geom.copper_points(c)):
                count[n] = count.get(n, 0) + 1
        top = [n for n, _ in sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]
        for m in range(len(top) + 1):  # own nets alone, then growing by the densest corridor net
            ns = tuple(sorted(own + top[:m]))
            seen.setdefault(ns, sum(per_net.get(n, 0) for n in ns))
    return [list(ns) for ns, _ in sorted(seen.items(), key=lambda kv: (len(kv[0]), kv[1], kv[0]))]


def zone_nets(tree, nets: dict[str, str]) -> set[str]:
    return {nets.get(geom.uuid_of(z), "") for z in sexpr.children(tree, "zone")} - {""}


def rule_one_sets(val: dict) -> tuple[list[list[str]], list[dict]]:
    """--rip-rule one: per open connection, one set per corridor net = its own net(s) + that ONE net.
    Corridor = box of the item's ends grown by CROSS_BOX_MM. Added nets with the fewest copper items first
    (global order: fewest ripped items); a net with a zone, or with more copper items than a tenth of the board's
    copper items, is never added (left out, with the reason, in the 2nd result). v1's base set last."""
    tree, rep = val["tree"], val["report"]
    nets = metrics.item_nets(tree)
    cu = [(c, nets.get(geom.uuid_of(c), "")) for c in geom.copper(tree)]
    per_net: dict[str, int] = {}
    for _, n in cu:
        if n:
            per_net[n] = per_net.get(n, 0) + 1
    zn, big = zone_nets(tree, nets), len(cu) / 10.0
    seen: dict[tuple, int] = {}
    left: list[dict] = []
    for v in rep.get("unconnected_items") or []:
        its = v.get("items") or []
        own = sorted({nets.get(i.get("uuid"), "") for i in its} - {""})
        pts = [(i["pos"]["x"], i["pos"]["y"]) for i in its if isinstance(i.get("pos"), dict)]
        if not own or not pts:
            continue
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        b = (min(xs) - CROSS_BOX_MM, min(ys) - CROSS_BOX_MM, max(xs) + CROSS_BOX_MM, max(ys) + CROSS_BOX_MM)
        corr = {n for c, n in cu if n and n not in own
                and any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for x, y in geom.copper_points(c))}
        out = {}
        for n in sorted(corr):
            if n in zn:
                out[n] = "zone"
            elif per_net.get(n, 0) > big:
                out[n] = "size"
            else:
                ns = tuple(sorted(own + [n]))
                seen.setdefault(ns, sum(per_net.get(m, 0) for m in ns))
        left.append({"own": own, "left_out": out})
    sets = [list(ns) for ns, _ in sorted(seen.items(), key=lambda kv: (len(kv[0]), kv[1], kv[0]))]
    base = rip_sets(val, 1)[:1]  # v1's base set only
    return sets + [b for b in base if b not in sets], left


def rip_sets(val: dict, k: int = 1, rule: str | None = None) -> list[list[str]]:
    """Net sets, tried once each: the nets of the unconnected items; then those plus one crossing net, most
    copper inside the unconnected items' boxes first. k > 1: rip_sets_per_item (corridor sets).
    rule "one": rule_one_sets; rule "none": MAX_MOVES empty sets (the control: route move only)."""
    if rule == "none":
        return [[] for _ in range(MAX_MOVES)] if (val["report"].get("unconnected_items")) else []
    if rule == "one":
        return rule_one_sets(val)[0]
    if k > 1:
        return rip_sets_per_item(val, k)
    tree, rep = val["tree"], val["report"]
    nets = metrics.item_nets(tree)
    unc, boxes = [], []
    for v in rep.get("unconnected_items") or []:
        its = v.get("items") or []
        ns = {nets.get(i.get("uuid"), "") for i in its} - {""}
        unc += sorted(ns)
        pts = [(i["pos"]["x"], i["pos"]["y"]) for i in its if isinstance(i.get("pos"), dict)]
        if pts:
            xs, ys = [q[0] for q in pts], [q[1] for q in pts]
            boxes.append((min(xs) - CROSS_BOX_MM, min(ys) - CROSS_BOX_MM,
                          max(xs) + CROSS_BOX_MM, max(ys) + CROSS_BOX_MM))
    base = sorted(set(unc))
    if not base:
        return []
    count: dict[str, int] = {}
    for c in geom.copper(tree):
        n = nets.get(geom.uuid_of(c), "")
        if not n or n in base:
            continue
        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] for x, y in geom.copper_points(c) for b in boxes):
            count[n] = count.get(n, 0) + 1
    return [base] + [base + [n] for n, _ in sorted(count.items(), key=lambda kv: (-kv[1], kv[0]))]


def rip(src: Path, dst: Path, netset: list[str], inp: Path) -> int:
    tree = sexpr.parse_file(src)
    metrics._normalize_uuids(tree)
    nets, fixed = metrics.item_nets(tree), fallback.copper_fps(inp)
    s = set(netset)
    before = len(tree)
    tree[:] = [c for c in tree if not (sexpr.head(c) in geom.COPPER_KINDS and nets.get(geom.uuid_of(c)) in s
                                       and fallback._fp(c) not in fixed)]
    metrics._write(tree, dst)
    for ext in (".kicad_pro", ".kicad_dru"):
        if inp.with_suffix(ext).exists():
            shutil.copyfile(inp.with_suffix(ext), dst.with_suffix(ext))
    return before - len(tree)


def search(inp, out, budget_s: float, seed: int = 0, rip_k: int = 1, state0: str | None = None,
           state0_s: float = 0.0, rip_rule: str | None = None) -> dict:
    t0 = time.monotonic()
    if state0:
        t0 -= state0_s  # the pin's time was spent elsewhere; it counts against the budget
    inp, out = Path(inp).resolve(), Path(out).resolve()
    wd = out.parent / "js-work"
    if wd.exists():
        shutil.rmtree(wd)
    (wd / "s0").mkdir(parents=True)
    log = out.with_name(out.stem + ".moves.jsonl")
    log.write_text("")
    s0 = wd / "s0" / "out.kicad_pcb"
    info: dict = {"router": "joint-search", "version": 1, "budget_s": budget_s, "seed": seed, "rip_k": rip_k, "moves": []}
    if state0:
        sp = Path(state0).resolve()
        shutil.copyfile(sp, s0)
        shutil.copytree(sp.parent / "fr-work", s0.parent / "fr-work")
        for ext in (".kicad_pro", ".kicad_dru"):
            if sp.with_suffix(ext).exists():
                shutil.copyfile(sp.with_suffix(ext), s0.with_suffix(ext))
        info.update(state0_sha256=hashlib.sha256(sp.read_bytes()).hexdigest(), rip_rule=rip_rule)
        p = subprocess.CompletedProcess([], 0, "{}", "")
    else:
        p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(inp), str(s0), str(budget_s), str(seed)],
                           capture_output=True, text=True)
        if rip_rule:
            info["rip_rule"] = rip_rule
    if p.returncode != 0 or not s0.exists():
        print(json.dumps({**info, "error": "state 0 failed", "stderr": p.stderr[-300:], "stdout": p.stdout[-300:]}))
        sys.exit(2)
    try:
        info["state0"] = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        info["state0"] = {}
    info["state0_s"] = state0_s if state0 else round(time.monotonic() - t0, 1)
    fw = wd / "s0" / "fr-work"
    base_b, in_b = fw / "board.kicad_pcb", fw / "input.kicad_pcb"
    end = t0 + budget_s - MARGIN_S
    best_path, best_val = s0, None
    can_move = base_b.exists() and in_b.exists()
    vwork = wd / "val"
    vwork.mkdir()
    if end - time.monotonic() >= MOVE_MIN_S + VALUE_EST_S and can_move:
        best_val = value(s0, inp, vwork, end)
        info["state0_value"] = {k: best_val[k] for k in ("shorts", "unconnected", "errors", "deleted", "rounds", "s")}
        est = max(VALUE_EST_S, 1.5 * best_val["s"])
        if best_val["unconnected"] > 0 and rip_rule == "one":
            sets, info["rip_left_out"] = rule_one_sets(best_val)
        else:
            sets = rip_sets(best_val, rip_k, rip_rule) if best_val["unconnected"] > 0 else []
        info["sets_planned"] = len(sets)
        for k, ns in enumerate(sets[:MAX_MOVES]):
            left = end - time.monotonic() - est
            if left < MOVE_MIN_S:
                break
            tm = time.monotonic()
            mw = wd / f"m{k}"
            mw.mkdir()
            start = mw / "state.kicad_pcb"
            n_rip = rip(best_path, start, ns, inp)
            rr = reroute.reroute(start, base_b, in_b, inp, mw, [], min(MOVE_MAX_S, left), True, rounds=1)
            nv = value(start, inp, mw, end)
            kept = bool(nv["v"] < best_val["v"] and nv["shorts"] == 0 and integrity.compare(inp, start)["ok"])
            rec = {"move": k, "nets": ns[:12], "n_nets": len(ns), "ripped": n_rip, "s": round(time.monotonic() - tm, 1),
                   "before": list(best_val["v"]), "after": list(nv["v"]), "kept": kept,
                   "reroute": {x: rr.get(x) for x in ("skipped", "stopped", "after")}}
            with open(log, "a") as f:
                f.write(json.dumps(rec) + "\n")
            info["moves"].append({x: rec[x] for x in ("move", "s", "before", "after", "kept")})
            if kept:
                best_path, best_val = start, nv
    shutil.copyfile(best_path, out)
    for src in (best_path, s0):
        if src.with_suffix(".kicad_pro").exists():
            shutil.copyfile(src.with_suffix(".kicad_pro"), out.with_suffix(".kicad_pro"))
            break
    out.with_suffix(".kicad_prl").unlink(missing_ok=True)
    info["kept_moves"] = sum(1 for m in info["moves"] if m["kept"])
    info["final_is_state0"] = best_path == s0
    info["final_unconnected"] = best_val["unconnected"] if best_val else None
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info
