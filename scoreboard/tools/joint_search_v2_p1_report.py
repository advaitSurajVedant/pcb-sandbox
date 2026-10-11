"""Report of pcb-l40: joint-search@v2 on place-v1 under p1. Gate 2, comparison A (line_gain, against the grid bar),
comparison B (against placement-v4's 3 stored runs). Reads stored rows only; routes nothing.
The RULES section of the .md was written before any T2 was read and is kept as it is (everything above the marker).

usage: uv run python runs/referee/joint-search-v2-p1/report.py [--check]     (--check: print, write nothing)
"""
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RUN, SUITE = "joint-search-v2-place-v1-p1", "place-v1"
RR = RUN + "-rr"
V4 = ["placement-v4-place-v1-p1", "placement-v4-place-v1-p1-aa2", "placement-v4-place-v1-p1-aa3"]
STEM = ROOT / "scoreboard/reports/2026-10-11-joint-search-v2-place-v1-p1"
MARK = "<!-- results below"
CAP_S = 300.0


def jl(p):
    return json.loads(Path(p).read_text())


def rows(run):
    out = {}
    for x in (ROOT / "runs/eval" / run / SUITE / "rows.jsonl").read_text().splitlines():
        if x.strip():
            r = json.loads(x)
            assert r["board"] not in out, (run, r["board"])
            out[r["board"]] = r
    return out


def t2(r):
    t = r.get("tiers") or {}
    return 0.0 if not r.get("P0_ok") else float(t.get("T2_legal_completion") or 0.0)


def clean(r):
    return bool(r.get("P0_ok")) and bool((r.get("tiers") or {}).get("clean_pass"))


def t3(r):
    return (r.get("tiers") or {}).get("T3_drc_errors")


def fails(r):
    t = r.get("tiers") or {}
    d = t.get("detail") or {}
    w = []
    if not r.get("P0_ok"):
        w.append("P0")
    if t.get("T0_integrity_ok") is not True:
        w.append("T0")
    if (t.get("T1_shorts") or 0) > 0:
        w.append("T1")
    if r.get("scorer_error") or d.get("error") or not t:
        w.append("error row")
    if (r.get("placer") or {}).get("status") != "ok" or ((r.get("placer") or {}).get("wall_s") or 0) > CAP_S:
        w.append("placer")
    if (r.get("router") or {}).get("status") != "ok":
        w.append("router " + str((r.get("router") or {}).get("status")))
    return w


def deleted(r):
    v = ((r.get("tiers") or {}).get("detail") or {}).get("deleted_copper")
    if isinstance(v, dict):
        for k in ("n", "count", "total", "items"):
            if isinstance(v.get(k), (int, float)):
                return v[k]
        return sum(x for x in v.values() if isinstance(x, (int, float)))
    return len(v) if isinstance(v, list) else v


def capped(r):
    return ((r.get("tiers") or {}).get("detail") or {}).get("capped_types") or []


def slog(run, b):
    p = ROOT / "runs/eval" / run / SUITE / b / "place" / "placer.log"
    if not p.exists():
        return None
    for line in reversed(p.read_text(errors="replace").splitlines()):
        if line.startswith("{"):
            try:
                return json.loads(line)
            except ValueError:
                return None
    return None


def r6(x):
    return round(x, 6)


def main(check):
    ids = jl(ROOT / "eval/suites/place-v1.json")["ids"]
    r1, rr = rows(RUN), rows(RR)
    v4 = [rows(x) for x in V4]
    v4sha = jl(ROOT / "tests/data/placement_v4_sha256.json")
    bar = jl(ROOT / "scoreboard/baselines/grid-p1-place-v1.json")
    noise = jl(ROOT / "scoreboard/noise/p1-place-v1.json")
    nrep = jl(ROOT / "scoreboard/reports/2026-10-10-place-v1-p1-noise.json")
    summ = jl(ROOT / "runs/eval" / RUN / SUITE / "summary.json")
    meta, meta_rr = jl(ROOT / "runs/eval" / RUN / SUITE / "meta.json"), jl(ROOT / "runs/eval" / RR / SUITE / "meta.json")
    rrlist = jl(HERE / "rr_list.json")["rerun"]
    loads = [json.loads(x) for x in (HERE / "loads.jsonl").read_text().splitlines() if x.strip()]
    assert sorted(r1) == sorted(ids) and all(len(x) == 34 for x in v4), "rows"
    assert sorted(rr) == sorted(rrlist), "re-run rows are not the re-run list"
    assert meta["key"]["scorer"] == "p1" == meta_rr["key"]["scorer"]
    assert all(r.get("scorer") == "p1" for r in list(r1.values()) + list(rr.values()))
    assert meta["key"]["inner_router"]["commit"] == "f5d8428" == meta_rr["key"]["inner_router"]["commit"]
    assert meta["key"]["commit"].startswith("4caa5f9") and meta["key"]["cmd"] == meta_rr["key"]["cmd"]

    # candidate value per board
    val, cln, both = {}, {}, {}
    for b in ids:
        rs = [r1[b]] + ([rr[b]] if b in rr else [])
        both[b] = rs
        val[b] = sum(t2(r) for r in rs) / len(rs)
        cln[b] = all(clean(r) for r in rs)
    cand_mean = sum(val.values()) / 34
    run1_mean = sum(t2(r1[b]) for b in ids) / 34

    # gate 2
    f1 = {b: fails(r1[b]) for b in ids if fails(r1[b])}
    frr = {b: fails(rr[b]) for b in rr if fails(rr[b])}
    pw = sorted(((r1[b]["placer"]["wall_s"], b) for b in ids), reverse=True)
    both_s = max(r1[b]["placer"]["wall_s"] + r1[b]["router"]["wall_s"] for b in ids)
    gate = {"answer": "yes" if len(r1) == 34 and not f1 and not frr else "no", "rows": len(r1),
            "P0_ok": sum(bool(r["P0_ok"]) for r in r1.values()),
            "placer_ok_inside_300s": sum(r["placer"]["status"] == "ok" and r["placer"]["wall_s"] <= CAP_S
                                         for r in r1.values()),
            "T0_failures": sorted(b for b, w in f1.items() if "T0" in w),
            "T1_failures": sorted(b for b, w in f1.items() if "T1" in w),
            "error_rows": sorted(b for b, w in f1.items() if "error row" in w), "first_run_failures": f1,
            "rerun_rows": len(rr), "rerun_failures": frr,
            "longest_placer_wall_s": [[b, round(s, 1)] for s, b in pw[:5]],
            "longest_placer_plus_router_s": round(both_s, 1),
            "longest_router_wall_s": round(max(r["router"]["wall_s"] for r in r1.values()), 1),
            "censored": summ.get("censored")}

    # marks
    my_marked = sorted({b for ln in loads if ln.get("marked") for b in
                        (ln["wave"].split(",") if "," in ln["wave"] else [])} |
                       {ln["wave"] for ln in loads if ln.get("marked") and "," not in ln["wave"]})
    nm = (nrep.get("load") or {}).get("marked") or {}
    grid_marked = sorted({b for k, v in nm.items() if k.startswith("grid") for b in v["boards"]})
    v4_marked = sorted({b for k, v in nm.items() if k.startswith("placement") for b in v["boards"]})

    # comparison A
    barv = {b: bar["boards"][b]["T2"] for b in ids}
    bar_mean = sum(barv.values()) / 34
    floor = noise["groups"]["real"]["noise_floor"]
    spread = {b: noise["boards"][b]["T2_spread"] for b in ids}
    thr_a = max(floor, min(0.01, (1 - bar_mean) / 4))
    keep = [b for b in ids if b not in grid_marked and b not in my_marked]
    rise_a = cand_mean - bar_mean
    rise_a_unmarked = sum(val[b] - barv[b] for b in keep) / len(keep)
    grid_any = {b: any(bar["boards"][b]["clean_by_run"]) for b in ids}
    a2_first = [b for b in ids if cln[b] and not grid_any[b]]
    a2_second = [b for b in ids if grid_any[b] and not cln[b]]
    a3_up = [b for b in ids if val[b] - barv[b] >= 0.10 - 1e-9]
    a3_fall = [[b, r6(barv[b] - val[b]), r6(max(0.03, 3 * spread[b]))] for b in ids
               if barv[b] - val[b] > max(0.03, 3 * spread[b])]
    guard = not f1 and not frr
    a1, a2, a3 = rise_a >= thr_a, len(a2_first) >= 2 and not a2_second, bool(a3_up) and not a3_fall
    hold = [n for n, ok in (("rule 1", a1), ("rule 2", a2), ("rule 3", a3)) if ok]
    if not guard:
        lg = {"verdict": "no", "rule": "guard: a P0, T0 or T1 failure or an error row on a joint-search-v2 row"}
    elif a3_fall:
        lg = {"verdict": "not decided", "rule": "rule 3: a board falls beyond its bound; the lead orders the re-run"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" (rule 1: mean T2 {rise_a:+.6f} against {thr_a:.6f}; "
              f"rule 2: {len(a2_first)} boards newly clean, {len(a2_second)} lost; rule 3: {len(a3_up)} boards up "
              f"by .10 or more, {len(a3_fall)} beyond the fall bound)"}
    else:
        lg = {"verdict": "no", "rule": "no gain rule holds"}
    lg["vs"] = "grid packing + the pin (bar scoreboard/baselines/grid-p1-place-v1.json, p1, place-v1)"
    A = {"bar_mean_T2": r6(bar_mean), "bar_file_mean_T2": bar["mean_T2"], "candidate_mean_T2": r6(cand_mean),
         "floor": floor, "guard_holds": guard,
         "rule1": {"holds": a1, "threshold": r6(thr_a), "rise": r6(rise_a), "rise_without_marked_rows": r6(rise_a_unmarked),
                   "marked_boards_dropped": len(ids) - len(keep)},
         "rule2": {"holds": a2, "clean_on_v2_not_on_grid_in_any_run": a2_first,
                   "clean_on_grid_in_any_run_not_on_v2": a2_second},
         "rule3": {"holds": a3, "up_by_.10_or_more": len(a3_up), "up_boards": a3_up, "fall_beyond_bound": a3_fall},
         "boards_up_down_same": [sum(val[b] > barv[b] + 1e-9 for b in ids), sum(val[b] < barv[b] - 1e-9 for b in ids),
                                 sum(abs(val[b] - barv[b]) <= 1e-9 for b in ids)]}

    # comparison B
    v4t = {b: [t2(x[b]) for x in v4] for b in ids}
    v4m = {b: sum(v4t[b]) / 3 for b in ids}
    v4sd = {b: statistics.stdev(v4t[b]) for b in ids}
    v4c = {b: [clean(x[b]) for x in v4] for b in ids}
    v4_mean = sum(v4m.values()) / 34
    thr_b = max(0.005, min(0.01, (1 - v4_mean) / 4))
    rise_b = cand_mean - v4_mean
    keep_b = [b for b in ids if b not in v4_marked and b not in my_marked]
    b2_first = [b for b in ids if cln[b] and not any(v4c[b])]
    b2_second = [b for b in ids if all(v4c[b]) and not cln[b]]
    b3_up = [b for b in ids if len(both[b]) == 2 and all(t2(r) - v4m[b] >= 0.10 - 1e-9 for r in both[b])]
    b3_up_one_row = [b for b in ids if len(both[b]) == 1 and val[b] - v4m[b] >= 0.10 - 1e-9]
    b3_fall = [[b, r6(v4m[b] - val[b]), r6(max(0.03, 3 * v4sd[b]))] for b in ids
               if v4m[b] - val[b] > max(0.03, 3 * v4sd[b])]
    b3_fall_one_row = [[b, r6(max(v4m[b] - t2(r) for r in both[b]))] for b in ids
                       if any(v4m[b] - t2(r) > max(0.03, 3 * v4sd[b]) for r in both[b])]
    yn = lambda ok: "yes" if ok and guard else "no"   # noqa: E731
    B = {"v4_mean_T2": r6(v4_mean), "candidate_mean_T2": r6(cand_mean), "guard_holds": guard,
         "v4_clean_3_of_3": sum(all(v4c[b]) for b in ids), "v2_clean": sum(cln.values()),
         "B1": {"answer": yn(rise_b >= thr_b), "threshold": r6(thr_b), "rise": r6(rise_b),
                "rise_without_marked_rows": r6(sum(val[b] - v4m[b] for b in keep_b) / len(keep_b)),
                "marked_boards_dropped": len(ids) - len(keep_b)},
         "B2": {"answer": yn(len(b2_first) >= 2 and not b2_second), "clean_on_v2_and_on_v4_in_no_run": b2_first,
                "single_row_boards_among_them": [b for b in b2_first if len(both[b]) == 1],
                "clean_on_v4_3_of_3_not_on_v2": b2_second},
         "B3": {"answer": yn(bool(b3_up) and not b3_fall), "up_by_.10_in_both_rows": b3_up,
                "up_by_.10_single_row_board": b3_up_one_row, "fall_beyond_bound": b3_fall,
                "a_single_row_beyond_bound": b3_fall_one_row},
         "boards_up_down_same": [sum(val[b] > v4m[b] + 1e-9 for b in ids), sum(val[b] < v4m[b] - 1e-9 for b in ids),
                                 sum(abs(val[b] - v4m[b]) <= 1e-9 for b in ids)]}

    # changed boards, search logs
    changed, killed, odd_status, ret = [], [], [], Counter()
    for run, rws in ((RUN, r1), (RR, rr)):
        for b, r in rws.items():
            lg_ = slog(run, b) or {}
            if run == RUN:
                ret[lg_.get("returned")] += 1
            for tr in lg_.get("trials") or []:
                if tr.get("killed"):
                    killed.append([run, b, tr.get("setting")])
                if tr.get("status") != "ok" and not str(tr.get("status")).startswith("same placement"):
                    odd_status.append([run, b, tr.get("setting"), tr.get("status")])
    sha_vs_state = []
    for b in ids:
        l1 = slog(RUN, b) or {}
        differs = r1[b]["sha256"]["placed"] != v4sha[b]
        if differs != (l1.get("returned") != "v4-spread2"):
            sha_vs_state.append([b, l1.get("returned"), differs])
        if b not in rr:
            continue
        l2 = slog(RR, b) or {}
        changed.append({"board": b, "returned": [l1.get("returned"), l2.get("returned")],
                        "search_value": [l1.get("value"), l2.get("value")],
                        "placed_sha_same_in_both_rows": r1[b]["sha256"]["placed"] == rr[b]["sha256"]["placed"],
                        "rerun_sha_is_v4": rr[b]["sha256"]["placed"] == v4sha[b],
                        "T2": [r6(t2(r1[b])), r6(t2(rr[b]))], "T3": [t3(r1[b]), t3(rr[b])],
                        "clean": [clean(r1[b]), clean(rr[b])], "deleted_copper": [deleted(r1[b]), deleted(rr[b])],
                        "placer_wall_s": [round(r1[b]["placer"]["wall_s"]), round(rr[b]["placer"]["wall_s"])],
                        "v4_T2": [r6(x) for x in v4t[b]], "v4_T3": [t3(x[b]) for x in v4],
                        "v4_clean": v4c[b], "v4_deleted_copper": [deleted(x[b]) for x in v4],
                        "value_for_A_and_B": r6(val[b]), "minus_v4_mean": r6(val[b] - v4m[b]),
                        "minus_bar": r6(val[b] - barv[b])})
    same = [b for b in ids if b not in rr]
    same_diff = [[b, r6(val[b]), [r6(x) for x in v4t[b]]] for b in same if any(abs(val[b] - x) > 1e-9 for x in v4t[b])]
    same_clean_diff = [[b, cln[b], v4c[b]] for b in same if any(cln[b] != x for x in v4c[b])]
    cap = {run: {b: capped(r) for b, r in rws.items() if capped(r)} for run, rws in ((RUN, r1), (RR, rr))}
    below1 = [[b, r6(val[b])] for b in ids if val[b] < 1 - 1e-9]
    sev = sorted({str(v.get("severity")) for run in (RUN, RR) for b, ty in cap[run].items()
                  for v in jl(ROOT / "runs/eval" / run / SUITE / b / "routed_drc.json").get("violations", [])
                  if v.get("type") in ty})
    checks = {"run1_mean_T2": r6(run1_mean), "summary_mean_T2": summ.get("mean_T2"),
              "run1_clean": sum(clean(r) for r in r1.values()), "summary_clean": summ.get("clean"),
              "bar_mean_recomputed_equals_file": abs(bar_mean - bar["mean_T2"]) < 1e-6,
              "sha_differs_iff_returned_state_is_not_v4": not sha_vs_state, "sha_vs_state_exceptions": sha_vs_state,
              "last_routing_call_started_minute": max(ln["minute"] for ln in loads if ln["label"] == "before"),
              "waves_marked_for_load": my_marked, "max_load1_before_a_call":
              max(ln["loadavg"][0] for ln in loads if ln["label"] == "before"),
              "max_load1_in_rows": max((r.get("load") or [0])[0] for r in list(r1.values()) + list(rr.values()))}
    out = {"id": "joint-search@v2", "task": "pcb-l40", "date": "2026-10-11", "suite": "place-v1", "scorer": "p1",
           "evaluator": "e6", "p1_release_commit": "c7abc45", "kind": "gate 2 run, line_gain (A), ledger comparison (B)",
           "candidate": {"line": "joint-search", "version": 2, "commit": meta["key"]["commit"],
                         "cmd": meta["key"]["cmd"], "scored_as": "placer (--source placer)"},
           "inner_router": meta["key"]["inner_router"], "runs": [RUN, RR], "jobs": 4, "cpus": "0-7,16-23",
           "rules": "the RULES section of the .md, written before any T2 of the run was read",
           "gate2": gate, "line_gain": lg, "comparison_A": A, "comparison_B": B,
           "rerun_list": rrlist, "changed_boards": changed, "returned_states_first_run": dict(ret),
           "routers_killed_by_the_search": killed, "trial_statuses_other_than_ok": odd_status,
           "boards_with_v4_placement": {"n": len(same), "T2_differs_from_a_v4_run": same_diff,
                                        "clean_differs_from_a_v4_run": same_clean_diff},
           "below_T2_1": below1, "capped_drc_types": cap, "load": {
               "rule": "a call whose 1-minute load was above 6 before it started is marked", "marked": my_marked,
               "before_each_call": [[ln["run"][-5:], ln["wave"][:14], ln["minute"], ln["loadavg"][0]] for ln in loads
                                    if ln["label"] == "before"]},
           "checks": checks, "hidden_test": "not asked: gate 2, and p1 has no hidden-test path",
           "champions_json": "unchanged", "generated_by": "runs/referee/joint-search-v2-p1/report.py"}

    def names(x):
        return ", ".join(s[:28] for s in x) if x else "none"
    unstable = [c["board"] for c in changed if not c["placed_sha_same_in_both_rows"]]
    up_b = [[b[:22], r6(val[b] - v4m[b])] for b in ids if val[b] > v4m[b] + 1e-9]
    down_b = [[b[:22], r6(val[b] - v4m[b])] for b in ids if val[b] < v4m[b] - 1e-9]
    out["pick_not_repeated_in_rerun"] = unstable
    out["comparison_B"]["up_against_v4_mean"], out["comparison_B"]["down_against_v4_mean"] = up_b, down_b
    oc = dict(Counter(s[3] for s in odd_status))
    ob = sorted({s[1][:22] for s in odd_status})
    md = []
    md.append("## RESULTS (generated by runs/referee/joint-search-v2-p1/report.py from the stored rows)\n")
    md.append(f"**Gate 2: {gate['answer']}.** Rows {gate['rows']} of 34, P0 ok {gate['P0_ok']}, placer ok inside 300 s "
              f"{gate['placer_ok_inside_300s']}, T0 failures {len(gate['T0_failures'])}, T1 failures "
              f"{len(gate['T1_failures'])}, error rows {len(gate['error_rows'])}, router not ok or censored "
              f"{len([b for b, w in f1.items() if any(x.startswith('router') for x in w)])}; the {len(rr)} re-run rows: "
              f"failures {len(frr)}. Longest placer + router on a board: {gate['longest_placer_plus_router_s']} s "
              f"(the milestone's 600 s).\n")
    md.append(f"line_gain: {lg['verdict']} (rule: {lg['rule']}; vs: {lg['vs']})\n")
    md.append("### Comparison A (against the grid bar)\n")
    md.append(f"- Guard holds: {'yes' if guard else 'no'}. Candidate mean T2 {cand_mean:.6f} (first run alone "
              f"{run1_mean:.6f}), bar {bar_mean:.6f}, floor {floor}.")
    md.append(f"- Rule 1: {'holds' if a1 else 'does not hold'}. Threshold {thr_a:.6f}; rise {rise_a:+.6f}; without the "
              f"{len(ids) - len(keep)} boards marked for load (the grid's in the noise report, this run's: "
              f"{len(my_marked)}) {rise_a_unmarked:+.6f}.")
    md.append(f"- Rule 2: {'holds' if a2 else 'does not hold'}. Clean on joint-search-v2 and on the grid in no run: "
              f"{len(a2_first)} ({names(a2_first)}). Clean on the grid in a run and not on joint-search-v2: "
              f"{len(a2_second)} ({names(a2_second)}).")
    md.append(f"- Rule 3: {'holds' if a3 else 'does not hold'}. Up by .10 or more: {len(a3_up)} ({names(a3_up)}). "
              f"Beyond the fall bound: {len(a3_fall)} ({names([x[0] for x in a3_fall])}).")
    md.append(f"- Boards up / down / same against the bar: {A['boards_up_down_same']}.\n")
    md.append("### Comparison B (against placement-v4, 3 stored runs; for the ledger, not a line_gain)\n")
    md.append(f"- v4 mean T2 {v4_mean:.6f}, joint-search-v2 {cand_mean:.6f}; clean: v4 in 3 of 3 "
              f"{B['v4_clean_3_of_3']}, v2 {B['v2_clean']} of 34.")
    md.append(f"- B1: {B['B1']['answer']}. Threshold {thr_b:.6f}; rise {rise_b:+.6f} (without the "
              f"{B['B1']['marked_boards_dropped']} boards of v4's marked waves {B['B1']['rise_without_marked_rows']:+.6f}).")
    md.append(f"- B2: {B['B2']['answer']}. Clean on v2 (every row) and on v4 in none of 3: {len(b2_first)} "
              f"({names(b2_first)}); of them with one row only (v4's placement, not re-run): "
              f"{names(B['B2']['single_row_boards_among_them'])}. Clean on v4 in 3 of 3 and not on v2: "
              f"{len(b2_second)} ({names(b2_second)}).")
    md.append(f"- B3: {B['B3']['answer']}. Up by .10 or more in both rows: {names(b3_up)}. Beyond the fall bound: "
              f"{names([x[0] for x in b3_fall])} (a single row beyond it: {names([x[0] for x in b3_fall_one_row])}).")
    md.append(f"- Boards up / down / same against v4's mean: {B['boards_up_down_same']}.\n")
    md.append(f"### The {len(changed)} boards with another placement than placement-v4's (first run), each run twice\n")
    md.append("| board | returned (run, re-run) | same placement in both | T2 | T3 | clean | deleted copper | "
              "v4 T2 x3 | v4 T3 x3 | v4 clean x3 | v4 deleted x3 |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for c in changed:
        md.append(f"| {c['board'][:26]} | {c['returned'][0]}, {c['returned'][1]} | "
                  f"{'yes' if c['placed_sha_same_in_both_rows'] else 'no'}"
                  f"{' (re-run = v4)' if c['rerun_sha_is_v4'] else ''} | {c['T2'][0]}, {c['T2'][1]} | "
                  f"{c['T3'][0]}, {c['T3'][1]} | {int(c['clean'][0])}, {int(c['clean'][1])} | "
                  f"{c['deleted_copper'][0]}, {c['deleted_copper'][1]} | {', '.join(str(x) for x in c['v4_T2'])} | "
                  f"{', '.join(str(x) for x in c['v4_T3'])} | {', '.join(str(int(x)) for x in c['v4_clean'])} | "
                  f"{', '.join(str(x) for x in c['v4_deleted_copper'])} |")
    md.append("")
    md.append("### Also asked\n")
    md.append(f"- Returned state over the 34 boards (first run): {dict(ret)}. The state is the last line of "
              f"place/placer.log in each board's folder (the run keeps no log.json in .ps-work).")
    md.append("- 5 longest placer wall_s (the search; cap 300): " +
              ", ".join(f"{b.split('_')[0][:22]} {s}" for b, s in gate["longest_placer_wall_s"]) + ".")
    md.append(f"- Routers the search killed: {len(killed)}{' ' + str(killed) if killed else ''}. Trials with another "
              f"status than ok: {oc} (settings spread0 / spread3, first run and re-run together) on {ob}.")
    md.append(f"- The pick is not repeated on {len(unstable)} of the {len(changed)} re-run boards ({names(unstable)}): "
              f"the re-run returns v4's placement there, so their second row is a row of v4's placement.")
    md.append(f"- Against v4's mean per board, up: {up_b}; down: {down_b}.")
    md.append(f"- Load marks: {len(my_marked)} calls marked (1-minute load before the 13 routing calls at most "
              f"{checks['max_load1_before_a_call']}; highest value in a row {checks['max_load1_in_rows']}). Last routing "
              f"call started at minute {checks['last_routing_call_started_minute']} of the step.")
    md.append(f"- The {len(same)} boards with v4's placement (one row each): T2 differs from one of v4's 3 runs on "
              f"{len(same_diff)} ({names([x[0] for x in same_diff])}); clean differs on {len(same_clean_diff)} "
              f"({names([x[0] for x in same_clean_diff])}). These differences are the router's, not the search's.")
    md.append(f"- Below T2 = 1 on joint-search-v2: {len(below1)} " +
              "(" + ", ".join(f"{b.split('_')[0][:22]} {v}" for b, v in below1) + ").")
    md.append(f"- DRC types at kicad-cli's cap: first run {len(cap[RUN])} boards "
              f"({sorted({t if isinstance(t, str) else json.dumps(t) for v in cap[RUN].values() for t in v})}), "
              f"re-run {len(cap[RR])}. Severity of those items in the boards' routed_drc.json: {sev} "
              f"({'no error type is at the cap, so no T3 count is cut' if sev == ['warning'] else 'CHECK: T3 may be cut'}).")
    out["capped_drc_severities"] = sev
    md.append(f"- Checks: first-run mean T2 {checks['run1_mean_T2']} = summary.json {checks['summary_mean_T2']}; clean "
              f"{checks['run1_clean']} = summary.json {checks['summary_clean']}; placement differs from v4's exactly "
              f"where the returned state is not v4-spread2: {'yes' if not sha_vs_state else 'no ' + str(sha_vs_state)}.")
    md.append("- Hidden test: not asked (gate 2; p1 has no hidden-test path). scoreboard/champions.json: unchanged.")
    md.append("- E0: each board's routed_drc.json, p0.json and row are under runs/eval/<run id>/place-v1/.")
    text = "\n".join(md) + "\n"
    if not check:
        old = STEM.with_suffix(".md").read_text()
        assert MARK in old, "marker"
        head = old[:old.index(MARK)]
        STEM.with_suffix(".md").write_text(head + MARK + ": written by runs/referee/joint-search-v2-p1/report.py -->\n" + text)
        STEM.with_suffix(".json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({"gate2": gate["answer"], "line_gain": lg["verdict"], "A": [a1, a2, a3, r6(rise_a), r6(thr_a)],
                      "B": [B["B1"]["answer"], B["B2"]["answer"], B["B3"]["answer"], r6(rise_b), r6(thr_b)],
                      "v2_clean": B["v2_clean"], "v4_clean": B["v4_clean_3_of_3"], "cand_mean": r6(cand_mean),
                      "checks": checks, "written": not check}))


if __name__ == "__main__":
    main("--check" in sys.argv[1:])
