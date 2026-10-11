#!/usr/bin/env python3
"""Noise floor, bar and report for place-v1 under placement scorer p1 (task pcb-cld).

Reads the stored rows of the grid floor's 3 A/A runs (the champion pipeline of place-v1: grid packing plus the pinned
inner router; no placer is promoted) and of placement-v4's 3 runs (the placement line's best, NOT the champion) and
writes
  scoreboard/noise/p1-place-v1.json
  scoreboard/baselines/grid-p1-place-v1.json            bar: per board the mean T2 of the grid's 3 runs
  scoreboard/reports/2026-10-10-place-v1-p1-noise.json  and .md
Rules (fixed in pcb-cld before any row was read): a grid run with no placement or a P0 failure on a board is a
result (T2 = 0, a T0 failure); noisy = spread above 0 or clean flipped; SE of a difference of two mean T2s over the
34 boards (all real), floor = max(2.5 x SE, 0.005); the Gain rules use the champion's floor; no run is dropped for
load; a wave whose 1-minute load was above 6 before it started is marked. No line_gain verdict, no promotion, and
scoreboard/champions.json is not touched here.
Arithmetic: scoreboard/tools/noise_e5.py (group_stats), run counts: eval.place_suite.summarize, checked against each
run's stored summary.json.

Usage: uv run python scoreboard/tools/noise_place_p1.py [--check]      (--check writes nothing)
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SUITE = "place-v1"
SCORER = "p1"
EVALUATOR = "e6"
P1_COMMIT = "c7abc45"
PIN = "f5d8428"
PLACER_COMMIT = "c28ee7c"
MANIFEST = "90f48f358a24ecad2a85ca57a930c784f872306c770949bcb34755c32402b678"
GRID_RUNS = ["grid-place-v1-p1-aa1", "grid-place-v1-p1-aa2", "grid-place-v1-p1-aa3"]
BEST_RUNS = ["placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3"]
REC = ROOT / "runs/referee/place-v1-p1-aa"  # the wave recorder's files (run artifacts, git-ignored)
NOISE = "scoreboard/noise/p1-place-v1.json"
BAR = "scoreboard/baselines/grid-p1-place-v1.json"
REPORT = "scoreboard/reports/2026-10-10-place-v1-p1-noise"
LOAD_MARK = 6.0
SHORT_TYPES = ("shorting_items", "tracks_crossing")
COPPER_TYPES = SHORT_TYPES + ("clearance", "solder_mask_bridge", "hole_clearance")
ME = "scoreboard/tools/noise_place_p1.py"


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_place_p1", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E5 = _tool("noise_e5")
r6 = E5.r6


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def table(runs: list, ids: list) -> dict:
    """Per board: T2 of each run, spread (sample sd), clean flags, noisy. runs = [{board: row}, ...]."""
    out = {}
    for b in ids:
        rows = [r[b] for r in runs]
        t = [x.get("tiers") or {} for x in rows]
        t2 = [float(x.get("T2_legal_completion") or 0.0) for x in t]
        clean = [bool(r.get("P0_ok") and x.get("clean_pass")) for r, x in zip(rows, t)]
        s = E5.sd(t2)
        flips = len(set(clean)) > 1
        out[b] = {"T2_by_run": [r6(v) for v in t2], "T2_mean": r6(statistics.fmean(t2)), "T2_spread": r6(s),
                  "clean_by_run": clean, "clean_flips": flips, "noisy": bool((s or 0.0) > 1e-12 or flips),
                  "P0_by_run": [bool(r.get("P0_ok")) for r in rows],
                  "T0_by_run": [x.get("T0_integrity_ok") for x in t], "T1_by_run": [x.get("T1_shorts") for x in t],
                  "T3_by_run": [x.get("T3_drc_errors") for x in t],
                  "router_wall_s_by_run": [(r.get("router") or {}).get("wall_s") for r in rows],
                  "load1_by_run": [(r.get("load") or [None])[0] for r in rows],
                  "placed_sha256_same": len({(r.get("sha256") or {}).get("placed") for r in rows}) == 1,
                  "censored_runs": [], "_sd": s, "_t2": t2, "_clean": clean}
    return out


def strip(tab: dict) -> dict:
    return {b: {k: v for k, v in d.items() if not k.startswith("_")} for b, d in tab.items()}


def recorder(ids: list) -> tuple:
    """Per run id from the wave recorder: load before each wave, highest load on any line, wall time of its waves."""
    p = REC / "loads.jsonl"
    per = {}
    for x in (p.read_text().splitlines() if p.exists() else []):
        if not x.strip():
            continue
        ln = json.loads(x)
        w = str(ln.get("wave"))
        d = per.setdefault(ln.get("run"), {"before": {}, "max": 0.0, "wall": 0.0, "t0": {}})
        l1 = float((ln.get("loadavg") or [0.0])[0])
        d["max"] = max(d["max"], l1)
        if w == "summary":
            continue
        ts = time.mktime(time.strptime(ln["time"], "%Y-%m-%d %H:%M:%S"))
        if ln.get("label") == "before":
            d["before"][w] = max(d["before"].get(w, 0.0), l1)
            d["t0"][w] = ts
        elif ln.get("label") == "after" and w in d["t0"]:
            d["wall"] += ts - d["t0"].pop(w)
    marks = {}
    for run, d in per.items():
        ws = sorted(int(w) for w, l1 in d["before"].items() if w.isdigit() and l1 > LOAD_MARK)
        if ws:
            marks[run] = {"waves": ws, "load1_before": [d["before"][str(w)] for w in ws],
                          "boards": [b for w in ws for b in ids[4 * (w - 1):4 * w]]}
    q = REC / "readings.jsonl"
    readings = [json.loads(x) for x in q.read_text().splitlines() if x.strip()] if q.exists() else []
    return per, marks, readings, p.exists()


def load_run(n: int, run_id: str, source: str, ids: list, per: dict, problems: list):
    from eval import place_suite
    rd = ROOT / "runs/eval" / run_id / SUITE
    try:
        raw = (rd / "rows.jsonl").read_bytes()
        key = json.loads((rd / "meta.json").read_text()).get("key") or {}
        stored = json.loads((rd / "summary.json").read_text())
    except OSError as e:
        problems.append(f"{run_id}: {e}")
        return None
    rows = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    by = {r["board"]: r for r in rows}
    if len(rows) != len(ids) or sorted(by) != sorted(ids):
        problems.append(f"{run_id}: {len(rows)} rows, {len(by)} boards, the suite has {len(ids)}")
        return None
    ordered = [by[b] for b in ids]
    s = place_suite.summarize(ordered)
    same = True
    for k, v in s.items():
        w = stored.get(k)
        differs = abs(v - w) > 1e-6 if (k == "mean_T2" and isinstance(w, (int, float))) else v != w
        if differs:
            same = False
            problems.append(f"{run_id}: summary.json {k} = {w}, the rows give {v}")
    if key.get("scorer") != SCORER or key.get("source") != source or key.get("manifest_sha256") != MANIFEST:
        problems.append(f"{run_id}: meta key scorer {key.get('scorer')} source {key.get('source')} "
                        f"manifest {str(key.get('manifest_sha256'))[:8]}")
    if not str((key.get("inner_router") or {}).get("commit", "")).startswith(PIN):
        problems.append(f"{run_id}: meta pin {(key.get('inner_router') or {}).get('commit')}")
    if source == "placer" and key.get("commit") != PLACER_COMMIT:
        problems.append(f"{run_id}: placer commit {key.get('commit')}")
    for r in ordered:
        t = r.get("tiers") or {}
        b = r["board"]
        if r.get("scorer") != SCORER or (r.get("evaluator") or t.get("evaluator")) != EVALUATOR:
            problems.append(f"{run_id}: {b} scored by {r.get('scorer')} / {r.get('evaluator')}")
        if r.get("scorer_error") or (t.get("detail") or {}).get("error"):
            problems.append(f"{run_id}: {b} is an error row")
        if (r.get("router") or {}).get("status") == "timeout":
            problems.append(f"{run_id}: {b} is censored (router timeout)")
        if r.get("router") and not str((r.get("inner_router") or {}).get("commit", "")).startswith(PIN):
            problems.append(f"{run_id}: {b} routed by pin {(r.get('inner_router') or {}).get('commit')}")
    rec = per.get(run_id) or {}
    info = {"run": n, "id": run_id, "dir": str(rd.relative_to(ROOT)), "rows_sha256": sha(raw), "rows": len(rows),
            "source": key.get("source"), "mean_T2": s["mean_T2"], "P0_pass": s["n"] - s["P0_fails"],
            "P0_fails": s["P0_fails"], "P0_fail_boards": [b for b in ids if not by[b].get("P0_ok")],
            "T0_fails": s["T0_fails"], "T1_above_0": s["T1_above_0"],
            "T2_eq_1": sum(float((r.get("tiers") or {}).get("T2_legal_completion") or 0.0) == 1.0 for r in ordered),
            "clean": s["clean"], "censored": s["censored"], "scorer_errors": s["scorer_errors"],
            "placer_failed": s["placer_failed"], "router_failed": s["router_failed"],
            "summary_equals_stored": same,
            "router_wall_s": round(sum((r.get("router") or {}).get("wall_s") or 0.0 for r in ordered), 1),
            "placer_wall_s": round(sum((r.get("placer") or {}).get("wall_s") or 0.0 for r in ordered), 1),
            "waves_wall_s": round(rec["wall"], 1) if rec.get("wall") else None,
            "max_load1_in_rows": max(((r.get("load") or [0.0])[0] or 0.0) for r in ordered),
            "max_load1_recorder": rec.get("max")}
    capped, capped_err = {}, {}  # kicad-cli stops a report at 199 items per type (499 for clearance)
    for r in ordered:
        det = (r.get("tiers") or {}).get("detail") or {}
        c = sorted(det.get("capped_types") or [])
        if c:
            capped[r["board"]] = c
            e = [x for x in c if x in (det.get("error_types") or {})]
            if e:
                capped_err[r["board"]] = e
    info.update({"max_router_wall_s": max(((r.get("router") or {}).get("wall_s") or 0.0) for r in ordered),
                 "capped_drc_types": capped, "capped_error_types": capped_err})
    return {"id": run_id, "dir": info["dir"], "by": by, "ids": ids, "key": key, "info": info}


def item_kind(desc: str) -> str:
    head = (desc or "").split("[")[0].strip().lower()
    if head.startswith("track") or head.startswith("arc"):
        return "track"
    if head.startswith("via"):
        return "via"
    if head.startswith("zone"):
        return "zone"
    return "pad" if "pad" in head else "other"


def short_items(drc: dict) -> list:
    out = []
    for v in drc.get("violations") or []:
        if v.get("type") in SHORT_TYPES:
            it = v.get("items") or []
            out.append({"type": v.get("type"),
                        "kind": " to ".join(sorted(item_kind(i.get("description", "")) for i in it)),
                        "uuids": sorted(str(i.get("uuid")) for i in it),
                        "descriptions": sorted(str(i.get("description")) for i in it)})
    return out


def drc_side(path: Path) -> dict:
    if not path.exists():
        return {"present": False}
    d = json.loads(path.read_text())
    types = {}
    for v in d.get("violations") or []:
        if v.get("type") in COPPER_TYPES:
            types[v["type"]] = types.get(v["type"], 0) + 1
    return {"present": True, "short_items": short_items(d), "copper_types": dict(sorted(types.items())),
            "unconnected_items": len(d.get("unconnected_items") or [])}


def t1_table(runs: list) -> list:
    """Every row with T1 above 0: what routed_drc.json and p0_drc.json hold, and what the row itself stores."""
    out = []
    for run in runs:
        for b in run["ids"]:
            r = run["by"][b]
            t = r.get("tiers") or {}
            if (t.get("T1_shorts") or 0) <= 0:
                continue
            a, p = drc_side(ROOT / run["dir"] / b / "routed_drc.json"), drc_side(ROOT / run["dir"] / b / "p0_drc.json")
            sa, sp = a.get("short_items") or [], p.get("short_items") or []
            kinds = {}
            for s in sa:
                kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
            both = a["present"] and p["present"]
            out.append({"run": run["id"], "board": b, "T1": t.get("T1_shorts"),
                        "row_shorts": (t.get("detail") or {}).get("shorts"), "row_t1_kinds": r.get("t1_kinds"),
                        "routed_drc": {"present": a["present"], "short_items": len(sa) if a["present"] else None,
                                       "kinds": dict(sorted(kinds.items())), "copper_types": a.get("copper_types")},
                        "p0_drc": {"present": p["present"], "short_items": len(sp) if p["present"] else None,
                                   "copper_types": p.get("copper_types")},
                        "same_items_in_p0_drc": None if not both else {
                            "by_uuid": sum(s["uuids"] in [x["uuids"] for x in sp] for s in sa),
                            "by_description": sum(s["descriptions"] in [x["descriptions"] for x in sp] for s in sa)}})
    return out


def differs(d: dict) -> bool:
    return bool(d["noisy"] or len({str(x) for x in d["T3_by_run"]}) > 1 or len({str(x) for x in d["T1_by_run"]}) > 1
                or len(set(d["P0_by_run"])) > 1)


def detail_rows(runs: list, tab: dict, ids: list, marks: dict) -> list:
    """Boards below T2 = 1 in run 1 and every board that differs between runs: losses in each run."""
    out = []
    for b in ids:
        d = tab[b]
        if not (d["T2_by_run"][0] < 1 or differs(d)):
            continue
        per = []
        for run in runs:
            r = run["by"][b]
            t = r.get("tiers") or {}
            det = t.get("detail") or {}
            p = ROOT / run["dir"] / b / "routed_drc.json"
            per.append({"run": run["id"], "T2": r6(float(t.get("T2_legal_completion") or 0.0)),
                        "required": det.get("required"), "lost": det.get("unconnected_legal"),
                        "open_in_returned_board": len(json.loads(p.read_text()).get("unconnected_items") or [])
                        if p.exists() else None,
                        "deleted_copper": det.get("deleted_copper"), "T3": t.get("T3_drc_errors"),
                        "clean": bool(r.get("P0_ok") and t.get("clean_pass")),
                        "router_wall_s": (r.get("router") or {}).get("wall_s"),
                        "load1": (r.get("load") or [None])[0],
                        "marked_for_load": b in (marks.get(run["id"]) or {}).get("boards", [])})
        out.append({"board": b, "below_1_in_run_1": d["T2_by_run"][0] < 1, "differs_between_runs": differs(d),
                    "runs": per})
    return out


def ended_above(runs: list, marks: dict) -> dict:
    out = {}
    for run in runs:
        m = (marks.get(run["id"]) or {}).get("boards", [])
        bs = [[b, (run["by"][b].get("load") or [0.0])[0]] for b in run["ids"]
              if ((run["by"][b].get("load") or [0.0])[0] or 0.0) > LOAD_MARK and b not in m]
        if bs:
            out[run["id"]] = bs
    return out


def build(problems: list):
    sys.path.insert(0, str(ROOT))
    suite_raw = (ROOT / "eval/suites" / f"{SUITE}.json").read_bytes()
    ids = json.loads(suite_raw)["ids"]
    per, marks, readings, rec_present = recorder(ids)
    grid = [load_run(i + 1, x, "grid", ids, per, problems) for i, x in enumerate(GRID_RUNS)]
    best = [load_run(i + 1, x, "placer", ids, per, problems) for i, x in enumerate(BEST_RUNS)]
    if problems or None in grid or None in best:
        return None
    if len({json.dumps(r["key"].get("cmd")) for r in best}) != 1:
        problems.append("placement-v4: the 3 runs' placer commands differ")
    tg, tb = table([r["by"] for r in grid], ids), table([r["by"] for r in best], ids)
    gg, gb = E5.group_stats(tg, ids, 3), E5.group_stats(tb, ids, 3)
    f1, f2 = gg["noise_floor"], gb["noise_floor"]
    ratio = round(max(f1, f2) / min(f1, f2), 3)
    lead = (f"FOR THE LEAD: the two floors differ by more than a factor 2: champion (grid) {f1}, line's best "
            f"(placement-v4) {f2}. Nothing is decided here.") if ratio > 2 else None
    sha_eq = {}
    for k in (1, 2):
        diff = [b for b in ids if (best[k]["by"][b].get("sha256") or {}).get("placed")
                != (best[0]["by"][b].get("sha256") or {}).get("placed")]
        sha_eq[best[k]["id"]] = {"equal": len(ids) - len(diff), "of": len(ids), "differ": diff}
    floor_rule = "noise_floor = max(2.5 * se_diff, 0.005) (program.md, Noise floor)"
    noise = {"release": SCORER, "scorer": SCORER, "evaluator": EVALUATOR, "release_commit": P1_COMMIT, "suite": SUITE,
             "suite_sha256": MANIFEST, "suite_file_sha256": sha(suite_raw),
             "champion": "grid packing + the pinned inner router (the champion pipeline of place-v1: no placer is "
                         "promoted)",
             "inner_router": grid[0]["key"].get("inner_router"), "task": "pcb-cld", "n_runs": 3,
             "se_formula": E5.SE_FORMULA, "floor_rule": floor_rule,
             "p0_rule": "no placement or a P0 failure on a board is a result: T2 = 0 and a T0 failure, never a re-run",
             "censor_rule": "router status timeout: listed, never scored (none in these runs)",
             "generated_by": f"{ME} (arithmetic: scoreboard/tools/noise_e5.py group_stats)",
             "groups": {"real": gg}, "synthetic": "none: the 34 boards of place-v1 are all real",
             "runs": [r["info"] for r in grid], "boards": strip(tg),
             "marked_for_load": {k: v for k, v in marks.items() if k in GRID_RUNS},
             "ended_above_load_mark_unmarked": ended_above(grid, marks),
             "line_best": {"label": "placement-v4: the placement line's best, NOT the champion. The Gain rules use "
                                    "the champion's floor (groups.real above).",
                           "version": "placement@v4", "placer_commit": PLACER_COMMIT,
                           "placer_cmd": best[0]["key"].get("cmd"), "groups": {"real": gb},
                           "runs": [r["info"] for r in best], "boards": strip(tb),
                           "marked_for_load": {k: v for k, v in marks.items() if k in BEST_RUNS},
                           "ended_above_load_mark_unmarked": ended_above(best, marks),
                           "placed_sha256_equal_run_1": sha_eq},
             "floors": {"champion_grid": f1, "line_best_placement_v4": f2, "ratio": ratio, "for_the_lead": lead},
             "recorder": {"loads_file_present": rec_present, "readings": readings},
             "reference": "no reference run under p1 yet"}
    fails_all = [b for b in ids if not any(tg[b]["P0_by_run"])]
    bar = {"suite": SUITE, "suite_sha256": MANIFEST, "scorer": SCORER, "evaluator": EVALUATOR,
           "release_commit": P1_COMMIT,
           "pipeline": "grid packing (eval.place_suite --source grid) + inner router "
                       f"{(grid[0]['key'].get('inner_router') or {}).get('name')} ({PIN}, 300 s, seed 0)",
           "status": "the champion pipeline of place-v1 while no placer is promoted; scoreboard/champions.json has "
                     "no place-v1 entry and is not changed by this file",
           "bar": "per board, T2 = the mean of the 3 A/A runs; P0 as in each run (P0 comes before T2)",
           "runs": [{"id": r["id"], "rows_sha256": r["info"]["rows_sha256"], "mean_T2": r["info"]["mean_T2"],
                     "P0_fails": r["info"]["P0_fails"], "clean": r["info"]["clean"]} for r in grid],
           "n": len(ids), "mean_T2": r6(statistics.fmean(sum(tg[b]["_t2"]) / 3 for b in ids)),
           "P0_fail_in_every_run": fails_all,
           "P0_differs_between_runs": [b for b in ids if len(set(tg[b]["P0_by_run"])) > 1],
           "noise_file": NOISE, "noise_floor": f1, "generated_by": ME,
           "boards": {b: {"T2": tg[b]["T2_mean"], "T2_by_run": tg[b]["T2_by_run"], "P0_by_run": tg[b]["P0_by_run"],
                          "clean_by_run": tg[b]["clean_by_run"], "T1_by_run": tg[b]["T1_by_run"]} for b in ids}}
    rep = {"id": "2026-10-10-place-v1-p1-noise", "task": "pcb-cld", "suite": SUITE, "scorer": SCORER,
           "evaluator": EVALUATOR, "kind": "measurement: no line_gain verdict, no promotion, no champions.json change",
           "floor": {"champion_grid": {"se_diff": gg["se_diff"], "se_diff_run_means": gg["se_diff_run_means"],
                                       "noise_floor": f1},
                     "line_best_placement_v4": {"se_diff": gb["se_diff"], "se_diff_run_means": gb["se_diff_run_means"],
                                                "noise_floor": f2},
                     "ratio": ratio, "for_the_lead": lead, "gain_rules_use": "champion_grid"},
           "runs": {"grid": [r["info"] for r in grid], "placement-v4": [r["info"] for r in best]},
           "grid_noisy_boards": [{"board": b, "T2_by_run": tg[b]["T2_by_run"], "spread": tg[b]["T2_spread"],
                                  "clean_flips": tg[b]["clean_flips"]} for b in ids if tg[b]["noisy"]],
           "grid_other_differences": [b for b in ids if differs(tg[b]) and not tg[b]["noisy"]],
           "placement_v4": {"label": "the placement line's best, not the champion",
                            "boards": detail_rows(best, tb, ids, marks), "placed_sha256_equal_run_1": sha_eq,
                            "noisy_boards": gb["noisy_boards"], "clean_flip_boards": gb["clean_flip_boards"]},
           "side_by_side": {"grid_mean_T2_3_runs": gg["mean_T2_all_runs"], "grid_P0_fails_by_run":
                            [r["info"]["P0_fails"] for r in grid], "placement_v4_mean_T2_3_runs":
                            gb["mean_T2_all_runs"], "placement_v4_P0_fails_by_run":
                            [r["info"]["P0_fails"] for r in best], "floor": f1, "verdict": None},
           "t1_table": t1_table(grid),
           "load": {"rule": "a wave whose 1-minute load was above 6 before it started is marked; no run is dropped",
                    "marked": marks, "ended_above_6_unmarked": {**ended_above(grid, marks), **ended_above(best, marks)},
                    "readings": readings},
           "bar_file": BAR, "noise_file": NOISE,
           "not_in_this_report": ["no reference run under p1 yet", "no line_gain verdict", "no promotion",
                                  "scoreboard/champions.json is unchanged (no place-v1 entry)"]}
    return noise, bar, rep


def f4(x) -> str:
    return "-" if x is None else f"{x:.4f}"


def cell(x: dict) -> str:
    return (f"{f4(x['T2'])} (lost {x['lost']}: open {x['open_in_returned_board']}, deleted {x['deleted_copper']}; "
            f"T3 {x['T3']}{'; MARKED' if x['marked_for_load'] else ''})")


def markdown(rep: dict) -> str:
    fl = rep["floor"]
    g, b = fl["champion_grid"], fl["line_best_placement_v4"]
    s = rep["side_by_side"]
    out = ["# place-v1 under p1: noise floor and bar (pcb-cld)", "",
           f"Suite place-v1 (34 real boards, manifest {MANIFEST[:8]}), placement scorer p1 (release {P1_COMMIT}) beside "
           f"evaluator e6, inner router pin {PIN} (300 s, seed 0), --jobs 4 --cpus 0-7,16-23, 3 runs per column.",
           "A measurement: NO line_gain verdict, no promotion, no champions.json change. No reference run under p1 yet.",
           "", "## Floor",
           f"- Champion pipeline (grid packing + the pin; no placer is promoted): SE of a difference of two mean T2s "
           f"{g['se_diff']:.6f} (from the run means: {g['se_diff_run_means']:.6f}); floor = max(2.5 x SE, .005) = "
           f"{g['noise_floor']:.6f}. The Gain rules use this floor.",
           f"- Line's best, NOT the champion (placement-v4): SE {b['se_diff']:.6f} (from the run means: "
           f"{b['se_diff_run_means']:.6f}); floor {b['noise_floor']:.6f}. Ratio of the two floors: {fl['ratio']}.",
           "- Synthetic boards: none in place-v1."]
    if fl["for_the_lead"]:
        out.append(fl["for_the_lead"])
    out += ["", "## Runs", "| column | run | mean T2 | P0 pass | T2 = 1 | clean | T1 above 0 | router s | placer s | "
            "waves s | highest load (rows / recorder) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for col, runs in rep["runs"].items():
        for r in runs:
            out.append(f"| {col} | {r['id']} | {r['mean_T2']:.6f} | {r['P0_pass']} of {r['rows']} | {r['T2_eq_1']} | "
                       f"{r['clean']} | {r['T1_above_0']} | {r['router_wall_s']} | {r['placer_wall_s']} | "
                       f"{r['waves_wall_s']} | {r['max_load1_in_rows']} / {r['max_load1_recorder']} |")
    allr = [r for runs in rep["runs"].values() for r in runs]
    out.append(f"Longest router wall time on a board: {max(r['max_router_wall_s'] for r in allr)} s (budget 300 s).")
    for r in allr:
        ct = sorted({t for v in r["capped_drc_types"].values() for t in v})
        ce = r["capped_error_types"]
        out.append(f"- DRC report caps (199 per type, 499 for clearance), {r['id']}: {len(r['capped_drc_types'])} "
                   f"boards, types {ct}; capped types of error severity: {json.dumps(ce) if ce else 'none'}.")
    tot = sum(x["spread"] ** 2 for x in rep["grid_noisy_boards"])
    if tot > 0:
        top = max(rep["grid_noisy_boards"], key=lambda x: x["spread"])
        out.append(f"Grid: the board with most of the run-to-run variance is {top['board']} "
                   f"({100 * top['spread'] ** 2 / tot:.0f} percent).")
    out += ["Censored rows, scorer errors: none in the 6 runs. waves s = the recorder's wall time of the 9 routing "
            "calls (run 1 of placement-v4 was recorded elsewhere: 18 min by its report).",
            f"The grid's P0 failures (no grid fit; T2 = 0 by rule), the same boards in each run: "
            f"{', '.join(rep['runs']['grid'][0]['P0_fail_boards'])}.",
            "", "## Grid: noisy boards", "| board | run 1 | run 2 | run 3 | spread | clean flips |", "|---|---|---|---|---|---|"]
    for x in rep["grid_noisy_boards"]:
        t = x["T2_by_run"]
        out.append(f"| {x['board']} | {f4(t[0])} | {f4(t[1])} | {f4(t[2])} | {x['spread']:.6f} | {x['clean_flips']} |")
    out.append(f"Boards that differ in P0, T1 or T3 only: {rep['grid_other_differences'] or 'none'}.")
    pv = rep["placement_v4"]
    out += ["", "## placement-v4 (the line's best, not the champion): boards below 1 in run 1, and boards that differ",
            "| board | run 1 | run 2 | run 3 | differs |", "|---|---|---|---|---|"]
    for x in pv["boards"]:
        out.append(f"| {x['board']} | {cell(x['runs'][0])} | {cell(x['runs'][1])} | {cell(x['runs'][2])} | "
                   f"{'yes' if x['differs_between_runs'] else 'no'} |")
    out.append("lost = connections not legally complete (tiers.detail.unconnected_legal); open = unconnected items in "
               "the board as the router returned it (routed_drc.json); deleted = copper items the scorer deleted.")
    for rid, e in pv["placed_sha256_equal_run_1"].items():
        out.append(f"- {rid}: the placed board's sha256 equals run 1's on {e['equal']} of {e['of']} boards"
                   f"{'' if not e['differ'] else ' (differ: ' + ', '.join(e['differ']) + ')'}.")
    out += ["", "## Side by side (no verdict)",
            f"- grid: 3-run mean T2 {s['grid_mean_T2_3_runs']:.6f}, P0 fails {s['grid_P0_fails_by_run']} per run.",
            f"- placement-v4: 3-run mean T2 {s['placement_v4_mean_T2_3_runs']:.6f}, P0 fails "
            f"{s['placement_v4_P0_fails_by_run']} per run.", f"- floor {s['floor']:.6f}.",
            "", "## Grid rows with T1 above 0: what the two DRC files show",
            "| run | board | T1 | row: tiers.detail.shorts | routed_drc.json short items (kinds) | p0_drc.json short "
            "items | same items in p0_drc.json |", "|---|---|---|---|---|---|---|"]
    zero = False
    for x in rep["t1_table"]:
        a, p = x["routed_drc"], x["p0_drc"]
        sa = "file absent" if not a["present"] else f"{a['short_items']} {a['kinds'] or ''}".strip()
        sp = "file absent" if not p["present"] else str(p["short_items"])
        zero = zero or (a["present"] and a["short_items"] == 0)
        out.append(f"| {x['run']} | {x['board']} | {x['T1']} | {json.dumps(x['row_shorts'])} | {sa} | {sp} | "
                   f"{json.dumps(x['same_items_in_p0_drc'])} |")
    out.append("Short items = violations of type shorting_items or tracks_crossing.")
    if zero:
        out.append("Where routed_drc.json holds 0 short items and T1 is above 0, the T1 is the scorer's own count "
                   "stored in the row (tiers.detail.shorts), not a KiCad DRC item: the two files do not show which "
                   "items it is.")
    ld = rep["load"]
    out += ["", "## Load", f"Rule: {ld['rule']}."]
    for rid, m in ld["marked"].items():
        out.append(f"- MARKED {rid} waves {m['waves']} (1-minute load before: {m['load1_before']}): "
                   f"{', '.join(m['boards'])}.")
    for rid, e in ld["ended_above_6_unmarked"].items():
        out.append(f"- {rid}: ended above 6 in an unmarked wave: " + ", ".join(f"{x[0]} ({x[1]})" for x in e) + ".")
    out.append(f"- Reading calls on file: {len(ld['readings'])} (in the report's JSON; they say whether a burst is "
               "still on, not who caused it).")
    out += ["", "## Files", f"- Noise file: {rep['noise_file']}", f"- Bar (per board the mean T2 of the grid's 3 runs): "
            f"{rep['bar_file']}. scoreboard/champions.json is unchanged and has no place-v1 entry.",
            f"- Generator: {ME}", ""]
    return "\n".join(out)


def main() -> int:
    check = "--check" in sys.argv[1:]
    problems = []
    res = build(problems)
    written = []
    if res and not problems and not check:
        noise, bar, rep = res
        for rel, text in ((NOISE, json.dumps(noise, indent=1) + "\n"), (BAR, json.dumps(bar, indent=1) + "\n"),
                          (REPORT + ".json", json.dumps(rep, indent=1) + "\n"), (REPORT + ".md", markdown(rep))):
            (ROOT / rel).write_text(text)
            written.append(rel)
    summary = {"check": check, "problems": problems, "written": written}
    if res:
        noise, bar, rep = res
        markdown(rep)
        summary.update({"floors": noise["floors"], "grid_run_means": noise["groups"]["real"]["run_means_T2"],
                        "grid_se": noise["groups"]["real"]["se_diff"], "grid_noisy": len(rep["grid_noisy_boards"]),
                        "best_run_means": noise["line_best"]["groups"]["real"]["run_means_T2"],
                        "best_se": noise["line_best"]["groups"]["real"]["se_diff"],
                        "best_noisy": noise["line_best"]["groups"]["real"]["noisy_boards"],
                        "bar_mean_T2": bar["mean_T2"], "t1_rows": len(rep["t1_table"]),
                        "marked": {k: v["waves"] for k, v in rep["load"]["marked"].items()},
                        "placed_sha_equal_run_1": {k: v["equal"] for k, v in
                                                   rep["placement_v4"]["placed_sha256_equal_run_1"].items()}})
    print(json.dumps(summary))
    return 1 if problems or not res else 0


if __name__ == "__main__":
    sys.exit(main())
