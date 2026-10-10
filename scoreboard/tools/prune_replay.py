#!/usr/bin/env python3
"""Replay the legal-completion pruning loop of eval.metrics.tiers() with the cap as a parameter (pcb-bmg).

NOT A RESULT: no release scores with this tool. It imports eval.metrics read only and repeats, on a scratch
copy under runs/referee/prune-cap/<case>/, what tiers() does between its first DRC and "unconnected_legal"
(eval/metrics.py:337-394 at release e5): delete the copper named in any error, strip the fills of zones named
in any error, DRC again, until no copper is named. The evaluator raises after MAX_PRUNE_ROUNDS = 30 rounds;
here the cap is --max-rounds / --max-s.

  --mode item   the evaluator's rule; only the cap differs.
  --mode chain  the same, and an item named by a track_dangling error takes the rest of its dangling run with
                it in that round: from its free end through joints of exactly two same-net tracks, up to a pad,
                a via, a zone fill or a joint of three or more. Geometry here stops when in doubt (a track end
                on another track's body, another net, anything it cannot read), so chain can only need more
                rounds than an exact rule, never delete copper KiCad would have kept connected at a joint it
                could see. Whether it ends with the same board as mode item is measured, not assumed.

  uv run python scoreboard/tools/prune_replay.py --case S1 --mode item --max-rounds 30
  uv run python scoreboard/tools/prune_replay.py --batch check|main     (one process per board, pinned cores)
  uv run python scoreboard/tools/prune_replay.py --report               (table + report json)
Per round one JSON line in runs/referee/prune-cap/<case>/<mode>.jsonl; stdout is one JSON line per case.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import statistics
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eval import drc, geom, metrics, sexpr  # noqa: E402  (read only)

OUT = ROOT / "runs/referee/prune-cap"
REPORT = ROOT / "scoreboard/reports/2026-10-10-e5-prune-error.json"
TOL, JOIN_TOL = 1e-4, 1e-3  # mm
H, N, M, K = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4", "pcbench__NRC2016_usb_sio", \
    "pcbench__mearm-base-pcb_ServoPCB", "pcbench__4_digit_hex_display_4_digit_display"
V1, V2 = "fr-keepout@v20-e5", "fr-keepout@v20-e5-rr"
CASES = {  # case: (run id, board, kind)
    "E1": ("freerouting-2.4.1-e5-aa1", H, "error"), "E2": (V1, N, "error"), "E3": (V2, K, "error"),
    "S1": (V1, K, "scored"), "S2": (V1, "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator", "scored"),
    "S3": (V1, "pcbench__kitspace_120-channel-test-board", "scored"), "S4": (V1, M, "scored"),
    "S5": (V2, N, "scored"), "S6": (V2, M, "scored"), "S7": (V2, "pcbench__wavegen_waveform-generator", "scored"),
}
BATCH = {  # name: [(case, mode, max_rounds, n_cores)]
    "check": [("S1", "item", 30, 4), ("S7", "item", 30, 4)],
    "main": [(c, "item", 200, 4) for c in ("E1", "E2", "E3")]
    + [(c, "item", 200, 2) for c in ("S2", "S3", "S4", "S5", "S6")] + [(c, "chain", 200, 1) for c in CASES],
}


def _num(node, name, default=0.0):
    n = sexpr.find(node, name)
    try:
        return float(n[1]) if n is not None and len(n) > 1 else default
    except (TypeError, ValueError):
        return default


def _seg_dist(p, a, b) -> float:
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def _inside(p, poly) -> bool:
    x, y, c = p[0], p[1], False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


class Geo:
    """What touches a point on a layer: tracks (by body, width counted), vias, pads, zone fills."""

    def __init__(self, tree):
        nm = geom.netmap(tree)
        self.items: dict[str, dict] = {}
        for c in geom.copper(tree):
            u, kind, net = geom.uuid_of(c), sexpr.head(c), geom.net_of(c, nm)
            if kind == "via":
                at, r = geom.xy(c, "at"), _num(c, "size") / 2 + TOL
                self.items[u] = {"kind": kind, "net": net, "at": at, "r": r, "span": geom.via_span(c),
                                 "box": (at[0] - r, at[1] - r, at[0] + r, at[1] + r)}
            else:
                pts, ends, lay = geom.copper_points(c), geom.end_points(c), geom.layers_of(c)
                m = _num(c, "width") / 2 + TOL
                xs, ys = [q[0] for q in pts], [q[1] for q in pts]
                self.items[u] = {"kind": kind, "net": net, "pts": pts, "ends": ends, "r": m,
                                 "layer": lay[0] if lay else "",
                                 "box": (min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)}
        self.pads = geom.pads(tree, nm)
        self.fills = []
        for z in sexpr.children(tree, "zone"):
            for fp in sexpr.children(z, "filled_polygon"):
                lay, pn = sexpr.find(fp, "layer"), sexpr.find(fp, "pts")
                pts = [(float(q[1]), float(q[2])) for q in sexpr.children(pn, "xy")] if pn is not None else []
                if lay is not None and len(pts) >= 3:
                    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
                    self.fills.append((str(lay[1]), pts, (min(xs), min(ys), max(xs), max(ys))))

    def touch(self, p, layer: str, skip: set, margin: float) -> tuple[list[str], str | None]:
        """(tracks on `layer` whose body covers p, stop reason: via | pad | zone | None)."""
        tracks, stop = [], None
        for u, it in self.items.items():
            b = it["box"]
            if u in skip or not (b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3]):
                continue
            if it["kind"] == "via":
                if (it["span"] is None or layer in it["span"]) and math.dist(p, it["at"]) <= it["r"]:
                    stop = "via"
            elif it["layer"] == layer:
                pts = it["pts"]
                d = min((_seg_dist(p, a, b2) for a, b2 in zip(pts, pts[1:])), default=math.dist(p, pts[0]))
                if d <= it["r"]:
                    tracks.append(u)
        if stop is None and any(pd.on_layer(layer) and pd.contains(p[0], p[1]) for pd in self.pads):
            stop = "pad"
        if stop is None:
            for lay, pts, b in self.fills:
                if lay == layer and b[0] - margin <= p[0] <= b[2] + margin and b[1] - margin <= p[1] <= b[3] + margin \
                        and (_inside(p, pts) or min(_seg_dist(p, a, b2) for a, b2 in zip(pts, pts[1:] + pts[:1]))
                             <= margin + TOL):
                    stop = "zone"
                    break
        return tracks, stop


def dangling_named(report: dict) -> set[str]:
    out = set()
    for v in report.get("violations") or []:
        if v.get("type") == "track_dangling" and (v.get("severity") in ("error", "exclusion") or v.get("excluded")):
            out |= {it["uuid"] for it in v.get("items") or [] if it.get("uuid")}
    return out


def chain_extend(tree, report: dict) -> set[str]:
    """uuids of the tracks that hang on a track named by a track_dangling error (the named ones excluded)."""
    geo, out = Geo(tree), set()
    for u0 in sorted(dangling_named(report)):
        it = geo.items.get(u0)
        if it is None or it["kind"] == "via" or len(it["ends"]) != 2:
            continue
        free = []
        for e in it["ends"]:
            tr, stop = geo.touch(e, it["layer"], {u0}, it["r"])
            free.append(not tr and stop is None)
        if free[0] == free[1]:  # an island of one, or no free end this geometry can see: the evaluator's rule only
            continue
        cur, p, chain = u0, it["ends"][0 if free[1] else 1], {u0}
        while True:
            ci = geo.items[cur]
            tr, stop = geo.touch(p, ci["layer"], chain, ci["r"])
            if stop is not None or len(tr) != 1:
                break
            ni = geo.items[tr[0]]
            ds = [math.dist(p, e) for e in ni["ends"]]
            k = 0 if ds[0] <= ds[-1] else len(ds) - 1
            if ni["net"] != ci["net"] or len(ds) != 2 or ds[k] > JOIN_TOL:
                break
            chain.add(tr[0])
            cur, p = tr[0], ni["ends"][1 - k]
        out |= chain - {u0}
    return out


def _named_by_type(report: dict, own: list[dict], cu: set) -> dict:
    by: dict[str, set] = {}
    for v in report.get("violations") or []:
        if v.get("type") in metrics.ENV_TYPES:
            continue
        if v.get("severity") in ("error", "exclusion") or v.get("excluded"):
            by.setdefault(v.get("type", "?"), set()).update(
                it["uuid"] for it in v.get("items") or [] if it.get("uuid") in cu)
    for o in own:
        if o["uuid"] in cu:
            by.setdefault(o["type"], set()).add(o["uuid"])
    return {t: len(s) for t, s in sorted(by.items()) if s}


def _errors(r: dict, own: list[dict]) -> tuple[int, dict]:
    n, types = metrics._error_count(r)
    for o in own:
        types[o["type"]] = types.get(o["type"], 0) + 1
    return n + len(own), types


def replay(case: str, mode: str, max_rounds: int, max_s: float) -> dict:
    run, board, kind = CASES[case]
    src = ROOT / "runs/eval" / run / "dev-v2" / board / "s0"
    inp, rtd = src / "input.kicad_pcb", src / "routed.kicad_pcb"
    cdir = OUT / case
    cdir.mkdir(parents=True, exist_ok=True)
    log, work = cdir / f"{mode}.jsonl", cdir / f"{mode}-work.kicad_pcb"
    t0 = time.monotonic()
    tree = sexpr.parse_file(rtd)
    assigned = metrics._normalize_uuids(tree)
    req = metrics.required_connections(inp)
    first = rtd if assigned == 0 else metrics._write(tree, cdir / f"{mode}-routed.kicad_pcb")
    r = drc.run(first, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    floor, old_tracks = metrics.width_floor(inp), metrics.track_keys(sexpr.parse_file(inp))
    own = metrics.own_checks(tree, floor, old_tracks)
    t3, err_types = _errors(r, own)
    t1, _ = metrics.count_shorts(r["report"], metrics.item_nets(tree))
    legal = copy.deepcopy(tree)
    report = r["report"]
    bad = metrics._bad_uuids(report) | {o["uuid"] for o in own if o["uuid"]}
    n0 = len(geom.copper(legal))
    lines = [{"round": 0, "case": case, "mode": mode, "run": run, "board": board, "copper": n0,
              "uuids_assigned": assigned, "errors": t3, "errors_by_type": err_types, "T1": t1,
              "unconnected": r["unconnected"], "required": req["required"], "setup_s": round(time.monotonic() - t0, 2)}]
    deleted = stripped = rounds = extra_total = 0
    stop, t_loop = None, time.monotonic()
    with log.open("w") as fh:
        fh.write(json.dumps(lines[0]) + "\n")
        while True:
            cu = {geom.uuid_of(c) for c in geom.copper(legal)}
            zones = {geom.uuid_of(z) for z in sexpr.children(legal, "zone")
                     if any(sexpr.head(c) in geom.FILL_KINDS for c in z)}
            bad_cu, bad_zones = bad & cu, bad & zones
            if not bad_cu and not bad_zones:
                stop = "converged"
                break
            if rounds + 1 > max_rounds:  # the evaluator raises DRCError here with max_rounds = 30
                stop = "max_rounds"
                break
            if time.monotonic() - t0 > max_s:
                stop = "max_s"
                break
            tr = time.monotonic()
            rounds += 1
            named = _named_by_type(report, own, cu)
            extra = (chain_extend(legal, report) & cu) - bad_cu if mode == "chain" else set()
            kill = bad_cu | extra
            legal[:] = [c for c in legal if not (sexpr.head(c) in geom.COPPER_KINDS and geom.uuid_of(c) in kill)]
            for z in sexpr.children(legal, "zone"):
                if geom.uuid_of(z) in bad_zones:
                    z[:] = [c for c in z if sexpr.head(c) not in geom.FILL_KINDS]
            deleted, stripped, extra_total = deleted + len(kill), stripped + len(bad_zones), extra_total + len(extra)
            rr = drc.run(metrics._write(legal, work), rules_from=inp, severity_overrides=metrics.POLICY,
                         return_report=True)
            own = metrics.own_checks(legal, floor, old_tracks)
            report = rr["report"]
            bad = metrics._bad_uuids(report) | {o["uuid"] for o in own if o["uuid"]}
            n_after, types_after = _errors(rr, own)
            line = {"round": rounds, "named_copper_by_type": named, "deleted": len(kill), "chain_extra": len(extra),
                    "zones_stripped": len(bad_zones), "seconds": round(time.monotonic() - tr, 2),
                    "drc_s": rr["runtime_s"], "errors_after": n_after, "errors_after_by_type": types_after,
                    "unconnected_after": rr["unconnected"]}
            lines.append(line)
            fh.write(json.dumps(line) + "\n")
            fh.flush()
    out = {"case": case, "mode": mode, "kind": kind, "max_rounds": max_rounds, "rounds": rounds,
           "converged": stop == "converged", "stop": stop, "loop_s": round(time.monotonic() - t_loop, 1),
           "copper_start": n0, "deleted": deleted, "chain_extra": extra_total, "zones_stripped": stripped,
           "T1": t1, "T2": None, "T3": t3, "required": req["required"], "unconnected_legal": None}
    if stop == "converged":
        if rounds == 0 and r["unconnected"] < metrics.UNCONNECTED_CAP:
            after = r["unconnected"]
        else:
            after = metrics.unconnected(legal, inp, cdir, f"{mode}-final")["unconnected"]
        need = req["required"]
        out["unconnected_legal"] = after
        out["T2"] = (1.0 if after == 0 else 0.0) if need == 0 else max(0.0, 1.0 - after / need)
        left = sorted(geom.uuid_of(c) for c in geom.copper(legal))
        (cdir / f"{mode}-final-uuids.json").write_text(json.dumps(left))
        out["final_copper"], out["final_sha"] = len(left), hashlib.sha256("\n".join(left).encode()).hexdigest()[:16]
    out["total_s"] = round(time.monotonic() - t0, 1)
    out["cores"] = len(os.sched_getaffinity(0))
    (cdir / f"{mode}.summary.json").write_text(json.dumps(out, indent=1))
    return out


def batch(name: str, max_s: float) -> None:
    avail, procs, nxt = sorted(os.sched_getaffinity(0)), [], 0
    for case, mode, cap, n in BATCH[name]:
        cores = [avail[(nxt + i) % len(avail)] for i in range(n)]
        nxt += n
        cmd = [sys.executable, __file__, "--case", case, "--mode", mode, "--max-rounds", str(cap),
               "--max-s", str(max_s), "--cores", ",".join(map(str, cores))]
        procs.append((case, mode, subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)))
    deadline, rows = time.monotonic() + max_s + 90, []
    for case, mode, p in procs:
        try:
            so, se = p.communicate(timeout=max(1.0, deadline - time.monotonic()))
            row = json.loads(so.strip().splitlines()[-1]) if p.returncode == 0 else \
                {"case": case, "mode": mode, "failed": p.returncode, "stderr": se[-300:]}
        except subprocess.TimeoutExpired:
            p.kill()
            row = {"case": case, "mode": mode, "failed": "killed at the batch deadline; see the jsonl"}
        rows.append(row)
    (OUT / f"batch-{name}.json").write_text(json.dumps(rows, indent=1))
    keep = ("case", "mode", "rounds", "stop", "loop_s", "deleted", "T2", "cores", "failed", "stderr")
    for row in rows:
        print(json.dumps({k: row[k] for k in keep if k in row}))


def _find(node, key):
    if isinstance(node, dict):
        if key in node:
            return node[key]
        for v in node.values():
            got = _find(v, key)
            if got is not None:
                return got
    return None


def stored_row(run: str, board: str) -> dict:
    for line in (ROOT / "runs/eval" / run / "dev-v2/results.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row.get("board") == board:
            return {k: _find(row, k) for k in ("T1_shorts", "T2_legal_completion", "T3_drc_errors", "prune_rounds",
                                               "deleted_copper", "error", "drc_runtime_s", "required")}
    return {"missing": True}


def report() -> None:
    cases = {}
    for case, (run, board, kind) in CASES.items():
        c = {"run": run, "board": board, "kind": kind, "stored": stored_row(run, board)}
        for mode in ("item", "chain"):
            f = OUT / case / f"{mode}.summary.json"
            c[mode] = json.loads(f.read_text()) if f.is_file() else None
            lg = OUT / case / f"{mode}.jsonl"
            if lg.is_file():
                ls = [json.loads(x) for x in lg.read_text().splitlines()][1:]
                dl = [x["deleted"] for x in ls]
                keeps = Counter(t for x in ls[1:] for t in x["named_copper_by_type"])
                d = {"rounds_logged": len(ls), "deleted_median": statistics.median(dl) if dl else None,
                     "deleted_max": max(dl, default=None), "rounds_by_named_type_after_round_1": dict(keeps),
                     "rounds_only_track_dangling": sum(set(x["named_copper_by_type"]) == {"track_dangling"} for x in ls),
                     "rounds_deleting_1": sum(x["deleted"] == 1 for x in ls),
                     "drc_s_median": statistics.median([x["drc_s"] for x in ls]) if ls else None}
                if len(ls) >= 30:
                    x = ls[29]
                    need = (c[mode] or {}).get("required")
                    d["after_round_30"] = {"errors": x["errors_after"], "by_type": x["errors_after_by_type"],
                                           "unconnected": x["unconnected_after"],
                                           "t2_of_that_board_not_legal": round(1 - x["unconnected_after"] / need, 4)
                                           if need else None}
                c[f"{mode}_rounds"] = d
        fi, fc = OUT / case / "item-final-uuids.json", OUT / case / "chain-final-uuids.json"
        if fi.is_file() and fc.is_file():
            a, b = set(json.loads(fi.read_text())), set(json.loads(fc.read_text()))
            c["final_board"] = {"same": a == b, "only_item": len(a - b), "only_chain": len(b - a),
                                "t2_equal": c["item"]["T2"] == c["chain"]["T2"]}
        cases[case] = c
    scored = [c for c in cases.values() if c["kind"] == "scored"]
    errs = {k: c for k, c in cases.items() if c["kind"] == "error"}
    both = [c for c in cases.values() if c.get("final_board")]
    summary = {
        "replay_equals_stored_row": {  # item mode against every stored scored row: rounds, deleted copper, T1, T2, T3
            "rows": len(scored),
            "equal": sum(c["item"] is not None and c["stored"]["prune_rounds"] == c["item"]["rounds"]
                         and c["stored"]["deleted_copper"] == c["item"]["deleted"]
                         and c["stored"]["T2_legal_completion"] == c["item"]["T2"]
                         and c["stored"]["T1_shorts"] == c["item"]["T1"]
                         and c["stored"]["T3_drc_errors"] == c["item"]["T3"] for c in scored)},
        "error_rows": {k: {"rounds": c["item"]["rounds"], "converged": c["item"]["converged"], "T2": c["item"]["T2"],
                           "loop_s": c["item"]["loop_s"]} for k, c in errs.items() if c["item"]},
        "smallest_cap_covering_error_rows": max((c["item"]["rounds"] for c in errs.values()
                                                 if c["item"] and c["item"]["converged"]), default=None),
        "chain": {"cases": len(both), "same_final_board": sum(c["final_board"]["same"] for c in both),
                  "t2_equal": sum(c["final_board"]["t2_equal"] for c in both),
                  "copper_only_in_chain_final": sum(c["final_board"]["only_chain"] for c in both),
                  "copper_only_in_item_final": {k: c["final_board"]["only_item"] for k, c in cases.items()
                                                if c.get("final_board") and c["final_board"]["only_item"]},
                  "over_30_rounds": {k: c["chain"]["rounds"] for k, c in cases.items()
                                     if c["chain"] and c["chain"]["rounds"] > 30},
                  "max_rounds": max((c["chain"]["rounds"] for c in cases.values() if c["chain"]), default=None)},
        "unconnected_last_changes_at_round": {},
    }
    for case in cases:  # after which round the unconnected count (so T2) no longer moves, mode item
        lg = OUT / case / "item.jsonl"
        if lg.is_file():
            ls = [json.loads(x) for x in lg.read_text().splitlines()]
            un = [ls[0]["unconnected"]] + [x["unconnected_after"] for x in ls[1:]]
            summary["unconnected_last_changes_at_round"][case] = max((i for i in range(1, len(un))
                                                                      if un[i] != un[i - 1]), default=0)
    REPORT.write_text(json.dumps({"task": "pcb-bmg", "not_a_result": True, "evaluator": metrics.EVALUATOR,
                                  "max_prune_rounds_released": metrics.MAX_PRUNE_ROUNDS,
                                  "generated_by": "scoreboard/tools/prune_replay.py --report",
                                  "load": "batch main: 18 processes at once, pinned; item 4 cores (E) or 2 (S), "
                                          "chain 1 core", "summary": summary, "cases": cases}, indent=1))
    print(json.dumps(summary))
    for case, c in cases.items():
        s, i, ch, fb = c["stored"], c["item"] or {}, c["chain"] or {}, c.get("final_board") or {}
        t2 = s.get("T2_legal_completion")
        print(case, c["board"][9:29], "| stored", s.get("prune_rounds"), None if t2 is None else round(t2, 4),
              "| item", i.get("rounds"), i.get("stop"), i.get("loop_s"), i.get("deleted"),
              None if i.get("T2") is None else round(i["T2"], 4),
              "| chain", ch.get("rounds"), ch.get("stop"), ch.get("loop_s"), ch.get("deleted"),
              None if ch.get("T2") is None else round(ch["T2"], 4),
              "| same", fb.get("same"), fb.get("only_item"), fb.get("only_chain"))


def diff() -> None:
    """Copper in mode item's final board that mode chain deleted: what it is and what touches its ends there."""
    for case in CASES:
        fi, fc = OUT / case / "item-final-uuids.json", OUT / case / "chain-final-uuids.json"
        if not (fi.is_file() and fc.is_file()):
            continue
        only = set(json.loads(fi.read_text())) - set(json.loads(fc.read_text()))
        if not only:
            continue
        work = OUT / case / "item-work.kicad_pcb"  # the board after mode item's last round
        geo, rows = Geo(sexpr.parse_file(work)), []
        for u in sorted(only):
            it = geo.items.get(u)
            if it is None:
                rows.append({"uuid": u, "sig": "not in item-work"})
            elif it["kind"] == "via":
                rows.append({"uuid": u, "sig": "via", "net": it["net"]})
            else:
                ends = []
                for e in it["ends"]:
                    tr, stop = geo.touch(e, it["layer"], {u}, it["r"])
                    ends.append(f"{len(tr)} tracks, {stop or 'nothing else'}")
                rows.append({"uuid": u, "sig": " / ".join(sorted(ends)), "net": it["net"], "layer": it["layer"],
                             "length": round(math.dist(it["ends"][0], it["ends"][-1]), 4)})
        (OUT / case / "diff.json").write_text(json.dumps(rows, indent=1))
        print(case, len(rows), json.dumps(Counter(r["sig"] for r in rows)),
              "lengths", sorted(r.get("length", -1) for r in rows)[:16])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--diff", action="store_true")
    ap.add_argument("--case", choices=sorted(CASES))
    ap.add_argument("--mode", choices=("item", "chain"), default="item")
    ap.add_argument("--max-rounds", type=int, default=30)
    ap.add_argument("--max-s", type=float, default=480.0)
    ap.add_argument("--cores", default="")
    ap.add_argument("--batch", choices=sorted(BATCH))
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        report()
    elif a.diff:
        diff()
    elif a.batch:
        batch(a.batch, a.max_s)
    elif a.case:
        if a.cores:
            os.sched_setaffinity(0, {int(x) for x in a.cores.split(",")})
        print(json.dumps(replay(a.case, a.mode, a.max_rounds, a.max_s)))
    else:
        ap.error("one of --case, --batch, --report")


if __name__ == "__main__":
    main()
