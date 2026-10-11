#!/usr/bin/env python3
"""line_gain of placement-v5 (34 rows + the re-run of its 8 changed boards) against placement-v4, the placement
line's best, on place-v1 under e7 (pcb-tfe9 step 2).

Reads stored rows and published files only: routes nothing, runs no placer, imports nothing from eval/.
gain() of gain_place_p1.py is called unchanged, with placement-v4's 3 composed e7 runs as the bar side; decide()
applies the report's RULES section to its output (which newly clean and up boards count, which fall is final).
The RULES section was written, and its sha256 recorded (runs/referee/placement-v5-p1/rules_head.sha), before any tier
of a placement-v5 row was read; the tool stops if the head on disk is another text, and appends below the marker.

usage: uv run python scoreboard/tools/gain_placement_v5_e7.py [--check]     (--check: one JSON summary, writes nothing)
exit 2 = a stop condition (nothing written).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_placement_v5_e7.py"


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_gain_placement_v5_e7",
                                                  Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E7 = _tool("place_e7")
G = _tool("gain_place_p1")
SUITE, PIN = E7.SUITE, "f5d8428"
CAND = {"id": "placement-v5", "version": "placement@v5", "commit": "cd0d4e3", "run": "placement-v5-place-v1-p1",
        "rerun": "placement-v5-place-v1-p1-rr"}
V4 = ["placement-v4-place-v1-p1-e7", "placement-v4-place-v1-p1-aa2-e7", "placement-v4-place-v1-p1-aa3-e7"]
RR = ["Arduino_Lipo_Storage_Discharger_Lipo_Storage_Discharger", "AzizLight_AzizLight",
      "PSU-5V-6V-Dual9V_PSU-5V-6V-Dual9V", "RX5808_diversityModule", "SynthDrumTrigger_Synth_Drum_Trigger",
      "WordClock_v2.0_WordClock_v2", "a123-battery-integration_BCM", "kitspace_aquarius"]   # fixed in step 1
EDGE = ["kitspace_aquarius", "a123-battery-integration_BCM"]   # the boards with an edge item under placement-v4
STEM = ROOT / "scoreboard/reports/2026-10-11-placement-v5-place-v1-e7"
SCRATCH = ROOT / "runs/referee/placement-v5-p1"
VS = "placement-v4 (the placement line's best: per board the mean of its 3 composed e7 runs; p1 beside e7, place-v1)"
HIDDEN = "not asked in this task (pcb-tfe9: the PLAN that reads this verdict writes its launch)"
EPS = G.EPS


def row_fails(r: dict) -> list:
    """The guard on one row: P0, T0, T1 (gain_place_p1.fails), an error row, a placer or router status that is not ok."""
    t = r.get("tiers") or {}
    w = list(G.fails(r))
    if r.get("scorer_error") or (t.get("detail") or {}).get("error") or not t:
        w.append("error row")
    if (r.get("placer") or {}).get("status") != "ok":
        w.append("placer")
    if (r.get("router") or {}).get("status") != "ok":
        w.append("router")
    return w


def second_rows(run1: dict, rr: dict) -> dict:
    """The second candidate list for gain(): the re-run row where there is one, else the first-run row again (the
    mean of a row with itself is the row, and 'clean in every row' is the row's own clean)."""
    return {b: rr.get(b, r) for b, r in run1.items()}


def decide(res: dict, rr: set, guard_fail: dict) -> dict:
    """The RULES section on gain()'s output. Pure."""
    r1, r2, r3 = res["rule1"], res["rule2"], res["rule3"]
    first = r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]
    lost = r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]
    counted, named = [b for b in first if b in rr], [b for b in first if b not in rr]
    up, up_named = [b for b in r3["up_boards"] if b in rr], [b for b in r3["up_boards"] if b not in rr]
    fall = r3["fall_beyond_bound"]
    fall_rr, fall_single = [x for x in fall if x[0] in rr], [x for x in fall if x[0] not in rr]
    h1, h2, h3 = bool(r1["holds"]), len(counted) >= 2 and not lost, bool(up) and not fall
    hold = [k for k, v in (("rule 1", h1), ("rule 2", h2), ("rule 3", h3)) if v]
    nums = (f"rule 1: mean T2 {r1['rise']:+.6f} against {r1['threshold']:.6f}; rule 2: {len(counted)} boards newly "
            f"clean in both rows, {len(lost)} lost; rule 3: {len(up)} boards up by .10 or more, {len(fall)} beyond the "
            f"fall bound")
    if guard_fail:
        lg = {"verdict": "no", "rule": "guard: a P0, T0 or T1 failure or an error row on a placement-v5 row"}
    elif fall_single:
        lg = {"verdict": "not decided", "rule": "rule 3: a single-row board falls beyond its bound; the lead orders the "
              f"re-run ({nums})"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" ({nums})"}
    else:
        lg = {"verdict": "no", "rule": f"no gain rule holds ({nums})"}
    lg["vs"] = VS
    return {"line_gain": lg, "rules_that_hold": hold, "rule1_holds": h1, "rule2_holds": h2, "rule3_holds": h3,
            "newly_clean_counted": counted, "newly_clean_single_row_not_counted": named, "lost": lost,
            "up_counted": up, "up_single_row_not_counted": up_named, "fall_rerun_board_final": fall_rr,
            "fall_single_row_board": fall_single}


def verdict(ids, bar, spread, run1, rr, floor, bar_marked=None):
    """gain() unchanged on [first run, first run with the re-run rows], then decide(). Pure."""
    res = G.gain(ids, bar, spread, [run1, second_rows(run1, rr)], floor, bar_marked, None)
    guard_fail = {f"{name}: {b}": row_fails(r) for name, rws in (("run", run1), ("re-run", rr))
                  for b, r in rws.items() if row_fails(r)}
    return res, guard_fail, decide(res, set(rr), guard_fail)


def read_rows(run: str):
    raw = (ROOT / "runs/eval" / run / SUITE / "rows.jsonl").read_bytes()
    out = {}
    for x in raw.decode().splitlines():
        if x.strip():
            r = json.loads(x)
            if r["board"] in out:
                raise G.Stop(f"{run}: board twice: {r['board']}")
            if r.get("scorer") != "p1" or r.get("evaluator") != "e7" or (r.get("inner_router") or {}).get("commit") != PIN:
                raise G.Stop(f"{run}: {r['board']}: scorer, evaluator or inner router")
            out[r["board"]] = r
    return out, raw


def tv(r: dict, key: str):
    return (r.get("tiers") or {}).get(key)


def det(r: dict, key: str):
    return ((r.get("tiers") or {}).get("detail") or {}).get(key)


def drc(path: Path, kind: str = "copper_edge_clearance"):
    if not path.exists():
        return None
    d = G.jl(path)
    return {"edge_items": [[v.get("severity"), v.get("description"), [str(i.get("description"))[:90] for i in
                                                                      v.get("items", [])]]
                           for v in d.get("violations", []) if v.get("type") == kind],
            "unconnected_items": len(d.get("unconnected_items") or [])}


def edge_rows(b: str, sources: list) -> list:
    out = []
    for label, run, r in sources:
        d = ROOT / "runs/eval" / run / SUITE / b
        p0, ro = drc(d / "p0_drc.json"), drc(d / "routed_drc.json")
        out.append({"row": label, "T2": G.r6(G.t2(r)), "T3": tv(r, "T3_drc_errors"), "clean": G.clean(r),
                    "required": det(r, "required"), "open_connections": det(r, "unconnected_legal"),
                    "deleted_copper": det(r, "deleted_copper"), "error_types": det(r, "error_types"),
                    "edge_items_on_the_placed_board": p0 and p0["edge_items"],
                    "edge_items_on_the_routed_board": ro and ro["edge_items"],
                    "unconnected_items_in_routed_drc": ro and ro["unconnected_items"]})
    return out


def build():
    suite_file = ROOT / "eval/suites/place-v1.json"
    ids, suite_sha = G.jl(suite_file)["ids"], E7.sha(suite_file.read_bytes())
    noise, nrep = G.jl(ROOT / E7.NOISE), G.jl(ROOT / (E7.NOISE_REPORT + ".json"))
    lb = noise["line_best"]
    if (noise.get("release"), noise.get("scorer")) != ("e7", "p1") or suite_sha != noise["suite_sha256"] or len(ids) != 34:
        raise G.Stop("noise file: release, scorer or suite")
    floor = noise["groups"]["real"]["noise_floor"]
    if floor != noise["floors"]["line_best_placement_v4"] or lb["placer_commit"] != "c28ee7c":
        raise G.Stop("noise file: the two floors differ, or line_best is not placement-v4")
    if [e["id"] for e in lb["runs"]] != V4:
        raise G.Stop("noise file: line_best runs are not the 3 composed placement-v4 runs")
    v4 = []
    for e in lb["runs"]:
        rs, raw = read_rows(e["id"])
        if E7.sha(raw) != e["rows_sha256"] or sorted(rs) != sorted(ids):
            raise G.Stop(f"{e['id']}: rows.jsonl is not the published file, or not the suite's 34 ids")
        v4.append(rs)
    bar, spread = {}, {}
    for b in ids:
        t = [G.t2(x[b]) for x in v4]
        bar[b] = {"T2": G.mean(t), "T2_by_run": [G.r6(x) for x in t], "clean_by_run": [G.clean(x[b]) for x in v4]}
        p = lb["boards"][b]
        spread[b] = p["T2_spread"]
        m = G.mean(t)
        sd = (sum((x - m) ** 2 for x in t) / 2) ** 0.5
        if p["T2_by_run"] != bar[b]["T2_by_run"] or p["clean_by_run"] != bar[b]["clean_by_run"] or abs(sd - spread[b]) > 1e-6:
            raise G.Stop(f"{b}: the published placement-v4 values are not what the rows give")
    r1, raw1 = read_rows(CAND["run"])
    rr, raw2 = read_rows(CAND["rerun"])
    if sorted(r1) != sorted(ids) or sorted(rr) != sorted(RR):
        raise G.Stop("placement-v5: first-run ids are not the suite's, or re-run ids are not the 8 of the list")
    metas = [G.jl(ROOT / "runs/eval" / CAND[k] / SUITE / "meta.json") for k in ("run", "rerun")]
    for m in metas:
        k = m["key"]
        if (k.get("source"), k.get("scorer")) != ("placer", "p1") or not str(k.get("commit", "")).startswith(CAND["commit"]) \
                or (k.get("inner_router") or {}).get("commit") != PIN:
            raise G.Stop("placement-v5: a run's key is not the placer at cd0d4e3 under p1 with the pin")
    if metas[0]["key"]["cmd"] != metas[1]["key"]["cmd"] or metas[0]["key"]["cmd"][-1] != "--copper-edge":
        raise G.Stop("placement-v5: the two runs' commands differ, or it is not the registered command")
    if any(r1[b]["sha256"]["placed"] != rr[b]["sha256"]["placed"] for b in RR):
        raise G.Stop("placement-v5: a re-run board's placement is not its first-run row's")
    differs = sorted(b for b in ids if r1[b]["sha256"]["placed"] != v4[0][b]["sha256"]["placed"])
    if differs != sorted(RR):
        raise G.Stop("placement-v5: the boards placed differently from placement-v4 are not the 8 of the list")
    md = STEM.with_suffix(".md").read_text()
    if G.MARK not in md:
        raise G.Stop("the report's RULES section (with its marker) is not on disk: write it first")
    head = md[:md.index(G.MARK)] + md[md.index(G.MARK):].splitlines()[0] + "\n"
    if E7.sha(head.encode()) != (SCRATCH / "rules_head.sha").read_text().split()[0]:
        raise G.Stop("the report's head is not the text hashed before the rows were read")

    marked = (nrep.get("load") or {}).get("marked") or {}
    bm = [set((marked.get(x) or {}).get("boards") or []) for x in V4]
    res, guard_fail, dec = verdict(ids, bar, spread, r1, rr, floor, bm)

    both = {b: [r1[b]] + ([rr[b]] if b in rr else []) for b in ids}
    val = {b: G.mean(G.t2(r) for r in both[b]) for b in ids}
    cln = {b: all(G.clean(r) for r in both[b]) for b in ids}
    summ = G.jl(ROOT / "runs/eval" / CAND["run"] / SUITE / "summary.json")
    changed = []
    for b in RR:
        v4t, v4c = bar[b]["T2_by_run"], bar[b]["clean_by_run"]
        changed.append({"board": b, "edge_item_under_v4": b in EDGE,
                        "T2": [G.r6(G.t2(r)) for r in both[b]], "T3": [tv(r, "T3_drc_errors") for r in both[b]],
                        "clean": [G.clean(r) for r in both[b]], "open": [det(r, "unconnected_legal") for r in both[b]],
                        "error_types": [det(r, "error_types") for r in both[b]],
                        "v4_T2": v4t, "v4_T3": [tv(x[b], "T3_drc_errors") for x in v4], "v4_clean": v4c,
                        "v4_open": [det(x[b], "unconnected_legal") for x in v4],
                        "v4_error_types_run1": det(v4[0][b], "error_types"),
                        "value": G.r6(val[b]), "minus_v4_mean": G.r6(val[b] - bar[b]["T2"])})
    lost_detail = {}   # why a board counts as lost under rule 2: its rows, the router's seconds, the open connections
    for b in dec["lost"]:
        lost_detail[b] = []
        for label, run, r in [("v5 run", CAND["run"], r1[b])] + ([("v5 re-run", CAND["rerun"], rr[b])] if b in rr else []):
            p = ROOT / "runs/eval" / run / SUITE / b / "routed_drc.json"
            lost_detail[b].append({
                "row": label, "T2": G.r6(G.t2(r)), "T3": tv(r, "T3_drc_errors"), "required": det(r, "required"),
                "open_connections": det(r, "unconnected_legal"), "deleted_copper": det(r, "deleted_copper"),
                "router_status": (r.get("router") or {}).get("status"), "router_wall_s": (r.get("router") or {}).get("wall_s"),
                "unconnected_items_in_routed_drc": [[str(i.get("description"))[:80] for i in u.get("items", [])]
                                                    for u in (G.jl(p).get("unconnected_items") or [])] if p.exists() else None})
    single = [b for b in ids if b not in rr]
    caps ={k: {b: det(r, "capped_types") for b, r in rws.items() if det(r, "capped_types")}
            for k, rws in ((CAND["run"], r1), (CAND["rerun"], rr))}
    sev = sorted({str(v.get("severity")) for run, bs in caps.items() for b, ty in bs.items()
                  for v in G.jl(ROOT / "runs/eval" / run / SUITE / b / "routed_drc.json").get("violations", [])
                  if v.get("type") in [t if isinstance(t, str) else t.get("type") for t in ty]})
    loads = [json.loads(x) for x in (SCRATCH / "loads.jsonl").read_text().splitlines() if x.strip()]
    before = [[ln["run"][-5:], str(ln["wave"]), ln["time"][-8:], ln["loadavg"][0]] for ln in loads if ln["label"] == "before"]
    closing = G.jl(SCRATCH / "closing.json")
    e0 = {k: sum((ROOT / "runs/eval" / k / SUITE / b / n).exists() for b in rws for n in ("p0_drc.json", "routed_drc.json"))
          for k, rws in ((CAND["run"], r1), (CAND["rerun"], rr))}
    rep = {
        "id": "placement@v5", "report": STEM.name, "kind": "line_gain against the line's best (2 runs made in step 1)",
        "task": "pcb-tfe9", "date": "2026-10-11", "line": "placement", "builder_step": "11 of 27", "candidate": CAND,
        "suite": SUITE, "suite_sha256": suite_sha, "scorer": "p1", "evaluator": "e7",
        "e7_release_commit": E7.RELEASE_COMMIT, "p1_release_commit": E7.P1_COMMIT,
        "inner_router": "fr-keepout v21 (f5d8428, 300 s, seed 0)", "jobs": metas[0].get("jobs"),
        "cpus": "0-7,16-23", "line_best": {"id": "placement-v4", "commit": "c28ee7c", "runs": V4,
                                           "mean_T2": res["rule1"]["bar_mean_T2"],
                                           "clean_3_of_3": res["rule2"]["bar_clean_3_of_3"]},
        "noise": {"file": E7.NOISE, "floor": floor, "spread": "line_best.boards.<id>.T2_spread (placement-v4's)"},
        "rules": "the RULES section of the .md, written and hashed before any tier of a placement-v5 row was read",
        "rules_head_sha256": E7.sha(head.encode()),
        "rows_sha256": {CAND["run"]: E7.sha(raw1), CAND["rerun"]: E7.sha(raw2)},
        "line_gain": dec["line_gain"], "decision": dec, "guard_holds": not guard_fail, "guard_failures": guard_fail,
        "rule1": res["rule1"], "rule2": res["rule2"], "rule3": res["rule3"],
        "boards_up_down_same": res["boards_up_down_same"],
        "counts": {"rows": [len(r1), len(rr)], "P0_ok": [sum(bool(r["P0_ok"]) for r in r1.values()),
                                                         sum(bool(r["P0_ok"]) for r in rr.values())],
                   "mean_T2": G.r6(G.mean(val.values())), "mean_T2_first_run_alone": G.r6(G.mean(G.t2(r) for r in r1.values())),
                   "summary_json_mean_T2": summ.get("mean_T2"), "clean": sum(cln.values()),
                   "clean_first_run_alone": sum(G.clean(r) for r in r1.values()), "summary_json_clean": summ.get("clean"),
                   "T2_eq_1": sum(val[b] >= 1 - EPS for b in ids),
                   "below_T2_1": [[b, G.r6(val[b])] for b in ids if val[b] < 1 - EPS]},
        "up_against_v4_mean": [[b, G.r6(val[b] - bar[b]["T2"])] for b in ids if val[b] > bar[b]["T2"] + EPS],
        "down_against_v4_mean": [[b, G.r6(val[b] - bar[b]["T2"])] for b in ids if val[b] < bar[b]["T2"] - EPS],
        "changed_boards": changed, "rule2_lost_detail": lost_detail,
        "edge_boards": {b: edge_rows(b, [("v5 run", CAND["run"], r1[b]), ("v5 re-run", CAND["rerun"], rr[b]),
                                         ("v4 run 1", V4[0], v4[0][b])]) for b in EDGE},
        "single_row_boards": {"n": len(single),
                              "T2_differs_from_a_v4_run": [[b, G.r6(val[b]), bar[b]["T2_by_run"]] for b in single
                                                           if any(abs(val[b] - x) > 1e-6 for x in bar[b]["T2_by_run"])],
                              "clean_differs_from_a_v4_run": [[b, cln[b], bar[b]["clean_by_run"]] for b in single
                                                              if any(cln[b] != x for x in bar[b]["clean_by_run"])],
                              "T3_differs_from_a_v4_run": [[b, tv(r1[b], "T3_drc_errors"), [tv(x[b], "T3_drc_errors") for x in v4]]
                                                           for b in single if any(tv(r1[b], "T3_drc_errors") != tv(x[b], "T3_drc_errors") for x in v4)]},
        "load": {"rule": "a routing call whose 1-minute load was above 6 before it started is marked",
                 "before_each_call": before, "marked_calls": closing.get("marked_waves"),
                 "max_load1_before_a_call": closing.get("max_load1"), "first_call": closing.get("first_before"),
                 "last_call_ended": closing.get("last_after"), "uptime_after_the_last_call": "12:59:46 = 1.64 2.58 2.68",
                 "max_load1_in_rows": max((r.get("load") or [0])[0] for r in list(r1.values()) + list(rr.values())),
                 "v4_marked_boards": {x: sorted(s) for x, s in zip(V4, bm) if s},
                 "wall_s": {"router": closing.get("router_wall_s"), "placer": closing.get("placer_wall_s"),
                            "longest_router": closing.get("longest_router_s")}},
        "capped_drc_types": caps, "capped_drc_severities": sev, "e0_drc_files_kept": e0,
        "hidden_test": HIDDEN, "champions_json": "unchanged (no promote decision asked; place-v1 has no entry)",
        "gate3": "not decided here",
        "per_board": {b: {"rows": len(both[b]), "v4_T2": G.r6(bar[b]["T2"]), "v5_T2": G.r6(val[b]),
                          "diff": G.r6(val[b] - bar[b]["T2"]), "v4_clean_runs": sum(bar[b]["clean_by_run"]),
                          "v5_clean_rows": sum(G.clean(r) for r in both[b]), "fall_bound": G.r6(max(0.03, 3 * spread[b]))}
                      for b in ids},
        "generated_by": ME,
    }
    return rep, head


def render(rep: dict) -> str:
    lg, d, r1, c = rep["line_gain"], rep["decision"], rep["rule1"], rep["counts"]
    yn = lambda x: "HOLDS" if x else "does not hold"   # noqa: E731
    nm = lambda xs: ", ".join(xs) if xs else "none"   # noqa: E731
    sr, ld = rep["single_row_boards"], rep["load"]
    lostl = [f"- lost, {b}, {x['row']}: T2 {x['T2']}, T3 {x['T3']}, open connections {x['open_connections']} of "
             f"{x['required']} (deleted copper {x['deleted_copper']}); router {x['router_status']} after "
             f"{x['router_wall_s']} s of 300; unconnected items in routed_drc.json: "
             f"{json.dumps(x['unconnected_items_in_routed_drc'])}."
             for b, per in rep["rule2_lost_detail"].items() for x in per]
    out = ["## Result", "", f"line_gain: {lg['verdict']}; rule: {lg['rule']}; vs: {lg['vs']}", "",
           f"hidden_test: {rep['hidden_test']}. scoreboard/champions.json: unchanged. gate 3: not decided here.", "",
           "Checks before the comparison (no stop condition met): placement-v4's 3 rows files are the published ones "
           "(sha256) and give the published values; placement-v5 has 34 + 8 rows, the 8 are the list's and the boards "
           "placed differently from placement-v4 are exactly these 8; every row is labelled p1, e7 and f5d8428; both "
           "runs' keys name the placer at cd0d4e3 with the registered command; a re-run board's placement equals its "
           "first-run row's; the head of this file hashes to the value recorded before the rows were read.", "",
           f"Counts: P0 ok {c['P0_ok'][0]} of {c['rows'][0]} (re-run {c['P0_ok'][1]} of {c['rows'][1]}); mean T2 "
           f"{c['mean_T2']:.6f} (first run alone {c['mean_T2_first_run_alone']:.6f}; summary.json "
           f"{c['summary_json_mean_T2']}); clean {c['clean']} of 34 (first run alone {c['clean_first_run_alone']}; "
           f"summary.json {c['summary_json_clean']}); T2 = 1 on {c['T2_eq_1']}. placement-v4: mean T2 "
           f"{rep['line_best']['mean_T2']:.6f}, clean in 3 of 3 runs {rep['line_best']['clean_3_of_3']}.", "",
           f"Guard: {'holds' if rep['guard_holds'] else 'FAILS'} ({len(rep['guard_failures'])} of 42 placement-v5 rows "
           f"with a P0, T0 or T1 failure, an error row or a status that is not ok"
           f"{': ' + json.dumps(rep['guard_failures']) if rep['guard_failures'] else ''}).", "",
           f"Rule 1 {yn(d['rule1_holds'])}: mean T2 {r1['bar_mean_T2']:.6f} -> {r1['candidate_mean_T2']:.6f}, rise "
           f"{r1['rise']:+.6f} against a threshold of {r1['threshold']:.6f} (floor {rep['noise']['floor']}).", "",
           f"Rule 2 {yn(d['rule2_holds'])}: newly clean and counted (both rows clean, placement-v4 clean in no run): "
           f"{len(d['newly_clean_counted'])} ({nm(d['newly_clean_counted'])}); newly clean on a single row, not counted: "
           f"{nm(d['newly_clean_single_row_not_counted'])}; lost: {len(d['lost'])} ({nm(d['lost'])}). The rule needs 2 "
           "or more counted and none lost.", *lostl, "",
           f"Rule 3 {yn(d['rule3_holds'])}: up by .10 or more on a re-run board: {nm(d['up_counted'])} (on a single-row "
           f"board, not counted: {nm(d['up_single_row_not_counted'])}); beyond the fall bound: re-run boards "
           f"{json.dumps(d['fall_rerun_board_final']) if d['fall_rerun_board_final'] else 'none'}, single-row boards "
           f"{json.dumps(d['fall_single_row_board']) if d['fall_single_row_board'] else 'none'}.", "",
           f"Boards up / down / same against placement-v4's mean: {' / '.join(str(x) for x in rep['boards_up_down_same'])}. "
           f"Up: {json.dumps(rep['up_against_v4_mean']) if rep['up_against_v4_mean'] else 'none'}; down: "
           f"{json.dumps(rep['down_against_v4_mean']) if rep['down_against_v4_mean'] else 'none'}.", "",
           "## The 8 boards placed differently from placement-v4 (run, re-run) beside placement-v4's 3 runs", "",
           "| board | edge item under v4 | v5 T2 | v5 T3 | v5 clean | v5 open | v4 T2 | v4 T3 | v4 clean | v4 open | value - v4 mean |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    j = lambda xs: ", ".join(str(int(x) if isinstance(x, bool) else x) for x in xs)   # noqa: E731
    for x in rep["changed_boards"]:
        out.append(f"| {x['board'][:34]} | {'yes' if x['edge_item_under_v4'] else 'no'} | {j(x['T2'])} | {j(x['T3'])} | "
                   f"{j(x['clean'])} | {j(x['open'])} | {j(x['v4_T2'])} | {j(x['v4_T3'])} | {j(x['v4_clean'])} | "
                   f"{j(x['v4_open'])} | {x['minus_v4_mean']:+.6f} |")
    out += ["", "Error types (T3) where a row has any: " + ("; ".join(
        f"{x['board'][:24]}: v5 {json.dumps(x['error_types'])}, v4 run 1 {json.dumps(x['v4_error_types_run1'])}"
        for x in rep["changed_boards"] if any(x["T3"]) or any(x["v4_T3"])) or "none") + ".", "",
        "The 6 changed boards with no edge item under placement-v4, one by one:"]
    for x in rep["changed_boards"]:
        if not x["edge_item_under_v4"]:
            out.append(f"- {x['board']}: T2 {j(x['T2'])} (v4 {j(x['v4_T2'])}); clean {j(x['clean'])} (v4 {j(x['v4_clean'])}); "
                       f"T3 {j(x['T3'])} (v4 {j(x['v4_T3'])}); open connections {j(x['open'])} (v4 {j(x['v4_open'])}).")
    out += ["", "## The two boards with a copper_edge_clearance item under placement-v4", ""]
    for b, rws in rep["edge_boards"].items():
        out.append(f"{b}:")
        for x in rws:
            ep, er = x["edge_items_on_the_placed_board"], x["edge_items_on_the_routed_board"]
            out.append(f"- {x['row']}: T2 {x['T2']}, T3 {x['T3']} ({json.dumps(x['error_types'])}), clean "
                       f"{'yes' if x['clean'] else 'no'}; open connections {x['open_connections']} of {x['required']} "
                       f"(unconnected items in routed_drc.json: {x['unconnected_items_in_routed_drc']}; deleted copper "
                       f"{x['deleted_copper']}); copper_edge_clearance items on the placed board: "
                       f"{'no file' if ep is None else len(ep)}{' ' + json.dumps(ep) if ep else ''}; on the routed "
                       f"board: {'no file' if er is None else len(er)}{' ' + json.dumps(er) if er else ''}.")
        out.append("")
    out += ["## Also reported", "",
            f"- The {sr['n']} single-row boards (placement-v4's placement, one route): T2 differs from one of "
            f"placement-v4's 3 runs on {len(sr['T2_differs_from_a_v4_run'])} "
            f"({json.dumps(sr['T2_differs_from_a_v4_run']) if sr['T2_differs_from_a_v4_run'] else 'none'}); clean differs "
            f"on {len(sr['clean_differs_from_a_v4_run'])} ({nm([x[0] for x in sr['clean_differs_from_a_v4_run']])}); T3 "
            f"differs on {len(sr['T3_differs_from_a_v4_run'])} "
            f"({json.dumps(sr['T3_differs_from_a_v4_run']) if sr['T3_differs_from_a_v4_run'] else 'none'}). These are the "
            "router's differences on one placement, not the placer's.",
            f"- Below T2 = 1 on placement-v5: {len(c['below_T2_1'])} ({json.dumps(c['below_T2_1'])}).",
            f"- Load: 1-minute load before the {len(ld['before_each_call'])} routing calls "
            f"{[x[3] for x in ld['before_each_call']]} (first call {ld['first_call']}, last ended {ld['last_call_ended']}; "
            f"uptime after it {ld['uptime_after_the_last_call']}); calls marked for load (above 6): {ld['marked_calls']}, "
            f"so no board was routed in a load window; highest 1-minute value in a row {ld['max_load1_in_rows']} (below "
            f"the mark; a call runs 4 routes at a time). Router wall time {ld['wall_s']['router']} s, placer {ld['wall_s']['placer']} s, longest "
            f"route {ld['wall_s']['longest_router']} s of 300.",
            f"- DRC types at kicad-cli's cap: first run {len(rep['capped_drc_types'][CAND['run']])} boards, re-run "
            f"{len(rep['capped_drc_types'][CAND['rerun']])}; severity of those items in routed_drc.json: "
            f"{rep['capped_drc_severities']} "
            f"({'no error type is at the cap, so no T3 count is cut' if rep['capped_drc_severities'] in ([], ['warning']) else 'CHECK: a T3 count may be cut'}).",
            f"- E0: p0_drc.json and routed_drc.json kept per board under runs/eval/<run id>/place-v1/ "
            f"({json.dumps(rep['e0_drc_files_kept'])} files; 2 per board).", "",
            "## Per board", "", "| board | v5 rows | v4 T2 (mean of 3) | v5 T2 | diff | v4 clean runs | v5 clean rows |",
            "|---|---|---|---|---|---|---|"]
    for b, v in rep["per_board"].items():
        out.append(f"| {b} | {v['rows']} | {v['v4_T2']:.6f} | {v['v5_T2']:.6f} | {v['diff']:+.6f} | {v['v4_clean_runs']} | "
                   f"{v['v5_clean_rows']} |")
    out += ["", f"Generated by {ME} from the stored rows; numbers in the .json beside this file."]
    return "\n".join(out) + "\n"


def main(check: bool) -> int:
    try:
        rep, head = build()
    except G.Stop as e:
        print(json.dumps({"STOP": str(e)}))
        return 2
    if not check:
        STEM.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
        STEM.with_suffix(".md").write_text(head + render(rep))
    d, c = rep["decision"], rep["counts"]
    print(json.dumps({"written": not check, "line_gain": rep["line_gain"], "guard_holds": rep["guard_holds"],
                      "rule1": [d["rule1_holds"], rep["rule1"]["rise"], rep["rule1"]["threshold"]],
                      "rule2": [d["rule2_holds"], d["newly_clean_counted"], d["newly_clean_single_row_not_counted"], d["lost"]],
                      "rule3": [d["rule3_holds"], d["up_counted"], d["fall_rerun_board_final"], d["fall_single_row_board"]],
                      "mean_T2": [c["mean_T2"], c["mean_T2_first_run_alone"], c["summary_json_mean_T2"]],
                      "clean": [c["clean"], c["clean_first_run_alone"], c["summary_json_clean"]],
                      "up_down_same": rep["boards_up_down_same"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
