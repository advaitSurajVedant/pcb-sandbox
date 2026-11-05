"""v9 (pcb-bcv): second Freerouting pass on the cleaned board.

The first pass loses connections to clear_starved / legalize. Here the cleaned board is exported again (KiCad
writes surviving tracks as `(wire ... (type route))`, which Freerouting keeps and may improve), keepouts mark where
copper was deleted so the same errors are not recreated, Freerouting routes what is missing, and the session is
imported into the unrouted base board. The caller keeps the result only if DRC says it is not worse.
"""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

from eval import drc, kicad_py, metrics, sexpr
from eval.baselines import freerouting as base
from router.fr_keepout import keepout, legalize


def _window() -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW


def _stalled(t_gain, clock=time.monotonic) -> bool:
    from router.fr_keepout import shares
    return shares.WINDOW and clock() - t_gain > shares.WINDOW_S


MIN_S = 60.0       # skip the pass when less budget than this remains
RESERVE_S = 60.0   # kept for import-ses + legalize + clear_starved after Freerouting
MAX_ROUNDS = 3
SCOPE_NETS = None  # E249: set of net names; if set, other nets add no connection to the DSN
DRY = False  # E249: stop after writing the DSN
PROTECT = True  # existing wires become (type protect): Freerouting may only add routes
EARLY_AT_S = 0.0   # v32 (pcb-vfti): `--reroute-early`: >0 = elapsed second (of the route) by which the stage ends when over EARLY_OPEN open
EARLY_OPEN = 8
EARLY_T0 = None    # monotonic start of the route, set by __main__
EXTRA_FR_ARGS: list[str] = []  # tidy-small: extra Freerouting options for every run (set by `--fr-via-cost N`); empty = champion
MAX_FR_S = 120.0  # cap on the second Freerouting run (E099: a share of the budget under --time-shares)
PROGRESS_LOOP = False  # E099: rounds go on while they lower the score; stop after 2 without gain
NET_WIDTH = False  # v25 (pcb-qckl): `--reroute-net-width` widens the second pass's wires to their class width
KEEPOUT_SCALE = 1.0 #  starved-pad keepout half-size = scale * the radius used to delete copper there


def _score(path, input_board, work: Path | None = None) -> tuple:
    """(shorts, unconnected, errors): smaller is better, compared lexicographically (T2 before T3, v12: fewer
    unconnected wins even if it adds errors; errors only break ties).
    v11: kicad-cli caps unconnected at 499; at the cap use metrics.unconnected (exact, partitioned by net group)."""
    r = drc.run(path, rules_from=input_board, severity_overrides=metrics.POLICY, return_report=True)
    u = r["unconnected"]
    if u >= metrics.UNCONNECTED_CAP and work is not None:
        try:
            u = metrics.unconnected(sexpr.parse_file(path), Path(input_board), work, "score")["unconnected"]
        except drc.DRCError:
            pass
    return gate_score(r, u)


# v13 (pcb-ee6): error types for which the evaluator strips a whole zone fill (or prunes much copper), so the
# unpruned unconnected count under-reports the loss. A round that leaves one is never accepted.
STRIPPED_TYPES = ("starved_thermal",)
REJECT_U = 10 ** 9
LAYER_PLAN: dict | None = None  # E362: set by __main__ when PCB_LAYER_PLAN=1


def gate_score(r: dict, u: int) -> tuple:
    bad = sum(sum(r.get("by_type", {}).get(t, {}).get(k, 0) for k in ("error", "errors")) for t in STRIPPED_TYPES)
    return (r["shorts"], REJECT_U if bad else u, r["errors"])


def _shrink(s: dict) -> dict:
    x0, y0, x1, y1 = s["box"]
    cx, cy, k = (x0 + x1) / 2, (y0 + y1) / 2, KEEPOUT_SCALE
    return {"layer": s["layer"], "box": (cx + (x0 - cx) * k, cy + (y0 - cy) * k, cx + (x1 - cx) * k, cy + (y1 - cy) * k)}


def reroute(out, base_board, input_board, inp, work: Path, spots, remaining_s: float, no_fanout: bool = True,
            rounds: int = MAX_ROUNDS, clr_floor: float = 0.0) -> dict:
    """Edit `out` in place with the best of up to `rounds` second-pass results (DRC score never worse than
    the input board's). Starved spots found in a round are keepouts for the next. Returns info."""
    t0 = time.monotonic()
    info: dict = {"remaining_s": round(remaining_s, 1), "rounds": []}
    if remaining_s < MIN_S:
        info["skipped"] = "time"
        return info
    out, work = Path(out), Path(work)
    best = _score(out, input_board, work)
    info["before"] = best
    if EARLY_AT_S and EARLY_T0 is not None:
        cap = EARLY_T0 + EARLY_AT_S - time.monotonic()
        info["early"] = {"open": best[1], "cap_s": round(cap, 1), "fired": False}
        if best[1] > EARLY_OPEN and MIN_S <= cap < remaining_s:
            remaining_s = cap
            info["remaining_s"] = round(remaining_s, 1)
            info["early"]["fired"] = True
    tree = sexpr.parse_file(inp)
    minima = keepout.board_minima(Path(inp).with_suffix(".kicad_pro"))
    if clr_floor:  # v22: same raised clearance as the first pass
        minima = {**minima, "min_clearance": max(minima.get("min_clearance", 0), clr_floor)}
    items = keepout.netless_items(tree)
    spots = list(spots)
    cur = out
    stall = 0
    t_gain = time.monotonic()
    if PROGRESS_LOOP and rounds == MAX_ROUNDS:
        rounds = 40
    for n in range(rounds):
        left = remaining_s - (time.monotonic() - t0)
        if left < MIN_S:
            info["stopped"] = "time"
            break
        rd = {"spots": len(spots)}
        info["rounds"].append(rd)
        dsn, ses = work / f"p2-{n}.dsn", work / f"p2-{n}.ses"
        kicad_py.run("export-dsn", cur, dsn)
        text, _ = keepout.strip_permissive_keepouts(dsn.read_text(), keepout.permissive_zone_polygons(tree))
        text, _ = keepout.power_layers_to_signal(text)
        extra = [_shrink(s) for s in spots]
        if PROTECT:  # keep the cleaned layout: Freerouting may only add wires
            text = text.replace("(type route)", "(type protect)")
        text = keepout.clamp_dsn(keepout.patch_dsn(text, items + extra), minima)
        text = keepout.inflate_edge_keepouts(text, minima.get("min_copper_edge_clearance", 0))[0]
        from router.fr_keepout import rules
        text = rules.apply_board_rules(text, tree, minima)[0]
        if SCOPE_NETS is not None:  # E249 (default off)
            from router.learn.viaspot import scope
            text, rd["scope"] = scope.limit_nets(text, SCOPE_NETS)
        if LAYER_PLAN:  # E362: the held-net class rule goes into every DSN Freerouting reads
            from router.fr_keepout import e142_layers
            text, rd["layer_hold"] = e142_layers.apply(text, LAYER_PLAN)
        dsn.write_text(text)
        if DRY:  # E249: build the DSN, do not route
            rd["dry"] = True
            break
        job = int(max(5, min(MAX_FR_S, left - RESERVE_S)))
        cmd = [str(base.FREEROUTING), "-de", str(dsn), "-do", str(ses), "-mt", str(base.THREADS),
               f"--router.job_timeout={base._hms(job)}"]
        if no_fanout:
            cmd.append("--router.fanout.enabled=false")
        cmd += EXTRA_FR_ARGS
        from router.fr_keepout import e143_settings  # E143 (default off)
        if e143_settings.enabled():
            cmd += e143_settings.args(work, text, tree)
        log = work / f"freerouting2-{n}.log"
        with open(log, "w") as lf:
            try:
                subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, timeout=job + 15, cwd=work)
            except subprocess.TimeoutExpired:
                rd["killed"] = True
        sc = base._SCORE.findall(log.read_text(errors="replace"))
        if sc:
            rd["fr_unrouted"] = int(sc[-1][1])
        if not (ses.exists() and ses.stat().st_size > 0):
            rd["skipped"] = "no session"
            break
        txt, _ = keepout.clamp_ses(ses.read_text(), minima["min_track_width"])
        if NET_WIDTH:  # v25 (pcb-qckl): wires at the DSN class width, never the few um narrower Freerouting wrote
            txt, rd["ses_class_widened"] = keepout.widen_ses_to_class(txt, dsn.read_text())
        ses.write_text(txt)
        cand = work / f"p2-out-{n}.kicad_pcb"
        kicad_py.run("import-ses", base_board, ses, cand)
        legalize.legalize(cand, input_board)
        st = legalize.clear_starved(cand, base_board, ses, input_board)
        spots += st.pop("spots", [])
        if st["deleted"]:
            legalize.legalize(cand, input_board)
        sc2 = _score(cand, input_board, work)
        if sc2[2] > best[2]:  # the round added DRC errors: delete only the items in error (legalize), re-score
            legalize.legalize(cand, input_board)
            sc2 = _score(cand, input_board, work)
            rd["cleaned"] = True
        rd["score"] = sc2
        cur = cand
        if sc2 < best:  # v12: lexicographic (shorts, unconnected, errors); no whole-round revert for errors
            best = sc2
            out.write_text(cand.read_text())
            rd["accepted"] = True
            stall = 0
            t_gain = time.monotonic()
        else:
            stall += 1
            if _stalled(t_gain):
                info["stopped"] = "no progress (window)"
                break
            if PROGRESS_LOOP and not _window() and stall >= 2:
                info["stopped"] = "no progress"
                break
            if not st["deleted"] and sc2 == best:
                break
    info["after"] = best
    info["s"] = round(time.monotonic() - t0, 1)
    return info
