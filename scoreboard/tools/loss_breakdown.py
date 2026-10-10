#!/usr/bin/env python3
"""Where the champion and plain Freerouting lose connections on dev-v2 (pcb-nig). Diagnosis from stored e5 rows:
no routing, no DRC, no verdict. Reads only the four summary.json files in RUNS, writes rows.jsonl and the report.

Per board and run (fields of .rows[]):
  lost            tiers.detail.unconnected_legal (KiCad's count after the evaluator's legal-completion pruning)
  fr_unrouted     candidate_info.fr_final.unrouted (last score line of Freerouting's FIRST pass, its own count)
  after_router    max(0, lost - fr_unrouted)
  router_deleted  candidate_info.legalize.deleted + .starved.deleted (champion only; plain has no such stage)
  evaluator_deleted  tiers.detail.deleted_copper
  time_cap        champion: candidate_info.reroute.remaining_s <= budget_s - REROUTE_MARGIN_S - job_timeout_s, that
                  is at least job_timeout_s had passed when the reroute stage began (export, first pass, import and
                  legalize together: the first pass's own duration is not stored, so this is an upper bound). No
                  remaining_s: "no" if total_s < job_timeout_s, else "unknown".
                  plain: candidate_info.freerouting_s >= job_timeout_s.
Classes (they sum to lost; no class names a cause):
  A = min(lost, fr_unrouted), split by time_cap: A_cap, A_nocap, A_capunk
  B = after_router, split by the deletion counts above 0: B_router, B_eval, B_both, B_neither; where router
      deletions are not stored (plain): B_evalpos_rns, B_evalzero_rns
  U_nosplit = lost where fr_unrouted is not stored
An evaluator error row is its own class: listed, its connections not counted.
Usage: uv run python scoreboard/tools/loss_breakdown.py        (prints one JSON line)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
RUNS = [("aa1", "champion", "runs/eval/fr-keepout@v16-e5-aa1/dev-v2/summary.json"),
        ("aa2", "champion", "runs/eval/fr-keepout@v16-e5-aa2/dev-v2/summary.json"),
        ("aa3", "champion", "runs/eval/fr-keepout@v16-e5-aa3/dev-v2/summary.json"),
        ("plain", "plain", "runs/eval/freerouting-2.4.1-e5-aa1/dev-v2/summary.json")]
CHAMP = ["aa1", "aa2", "aa3"]
REROUTE_MARGIN_S = 20.0  # router/fr_keepout/__main__.py at 20c48ec (v16): remaining_s = budget - elapsed - this
LEAD_SUMS = {"aa1": 1196, "aa2": 1209, "aa3": 1197}  # the bead's check values
OUT_ROWS = ROOT / "runs/referee/loss-breakdown/rows.jsonl"
REPORT = ROOT / "scoreboard/reports/2026-10-10-dev-v2-loss-breakdown"
FIRST = "Diagnosis from stored rows; not a result, no verdict."
NS = "not stored"
CLASSES = ["A_cap", "A_nocap", "A_capunk", "B_router", "B_eval", "B_both", "B_neither", "B_evalpos_rns",
           "B_evalzero_rns", "U_nosplit"]
LABEL = {"A_cap": "A, time cap", "A_nocap": "A, no time cap", "A_capunk": "A, time cap unknown",
         "B_router": "B, router deleted only", "B_eval": "B, evaluator deleted only", "B_both": "B, both deleted",
         "B_neither": "B, neither deleted", "B_evalpos_rns": "B, evaluator deleted > 0 (router: not stored)",
         "B_evalzero_rns": "B, evaluator deleted 0 (router: not stored)", "U_nosplit": "not split (fr_unrouted not stored)"}


def g(d, *path) -> Any:
    for k in path:
        if not isinstance(d, dict) or d.get(k) is None:
            return None
        d = d[k]
    return d


def time_cap(ci: dict, kind: str) -> str:
    jt = ci.get("job_timeout_s")
    if jt is None:
        return "unknown"
    if kind == "plain":
        fs = ci.get("freerouting_s")
        return "unknown" if fs is None else ("yes" if fs >= jt else "no")
    rem, budget, tot = g(ci, "reroute", "remaining_s"), ci.get("budget_s"), ci.get("total_s")
    if rem is not None and budget is not None:
        return "yes" if rem <= budget - REROUTE_MARGIN_S - jt else "no"
    return "no" if tot is not None and tot < jt else "unknown"


def build(run: str, kind: str, r: dict) -> dict:
    t, ci = r.get("tiers") or {}, r.get("candidate_info") or {}
    d = t.get("detail") or {}
    err = d.get("error") or r.get("error")
    lost, fr = d.get("unconnected_legal"), g(ci, "fr_final", "unrouted")
    rd = None
    if g(ci, "legalize", "deleted") is not None and g(ci, "starved", "deleted") is not None:
        rd = ci["legalize"]["deleted"] + ci["starved"]["deleted"]
    row = {"board": r["board"], "run": run, "kind": kind, "status": r.get("status"), "evaluator_error": err,
           "required": d.get("required"), "lost": lost, "fr_unrouted": fr,
           "after_router": None if lost is None or fr is None else max(0, lost - fr),
           "fr_above_lost": bool(lost is not None and fr is not None and fr > lost),
           "router_deleted": rd, "legalize2_deleted": g(ci, "legalize2", "deleted"),
           "evaluator_deleted": d.get("deleted_copper"), "prune_rounds": d.get("prune_rounds"),
           "zone_strip": d.get("stripped_zone_fills"), "T2": t.get("T2_legal_completion"),
           "T3": t.get("T3_drc_errors"), "error_types": d.get("error_types"), "runtime_s": r.get("runtime_s"),
           "time_cap": time_cap(ci, kind), "job_timeout_s": ci.get("job_timeout_s"),
           "freerouting_cap_s": ci.get("freerouting_cap_s"), "total_s": ci.get("total_s"),
           "freerouting_s": ci.get("freerouting_s"), "freerouting_exit": ci.get("freerouting_exit"),
           "reroute_remaining_s": g(ci, "reroute", "remaining_s"), "reroute_before": g(ci, "reroute", "before"),
           "reroute_after": g(ci, "reroute", "after"),
           "reroute_end": g(ci, "reroute", "skipped") or g(ci, "reroute", "stopped"),
           "stitch_before": g(ci, "stitch", "before"), "stitch_after": g(ci, "stitch", "after")}
    c: dict = {}
    if not err and lost is not None:
        if fr is None:
            c = {"U_nosplit": lost} if lost else {}
        else:
            a, b = min(lost, fr), max(0, lost - fr)
            if a:
                c["A_" + {"yes": "cap", "no": "nocap", "unknown": "capunk"}[row["time_cap"]]] = a
            if b:
                ed = row["evaluator_deleted"] or 0
                if rd is None:
                    c["B_evalpos_rns" if ed else "B_evalzero_rns"] = b
                else:
                    c["B_both" if rd and ed else "B_router" if rd else "B_eval" if ed else "B_neither"] = b
        assert sum(c.values()) == lost, (run, r["board"], c, lost)
    row["classes"] = c
    return row


def f1(x) -> str:
    return "-" if x is None else (f"{x:.1f}" if isinstance(x, float) and x != int(x) else str(int(x)))


def pct(x, n) -> str:
    return "-" if not n else f"{100 * x / n:.1f}%"


def table(head: list[str], lines: list[list]) -> list[str]:
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return out + ["| " + " | ".join(str(v) for v in ln) + " |" for ln in lines]


def main() -> None:
    rows, inputs = [], []
    for run, kind, rel in RUNS:
        raw = (ROOT / rel).read_bytes()
        rr = json.loads(raw)["rows"]
        inputs.append({"run": run, "kind": kind, "path": rel, "sha256": hashlib.sha256(raw).hexdigest(), "rows": len(rr)})
        rows += [build(run, kind, r) for r in rr]
    OUT_ROWS.parent.mkdir(parents=True, exist_ok=True)
    keep_none = {"evaluator_error", "reroute_end", "legalize2_deleted"}
    with OUT_ROWS.open("w") as f:
        for r in rows:
            f.write(json.dumps({k: (NS if v is None and k not in keep_none else v) for k, v in r.items()}) + "\n")

    by = {run: [r for r in rows if r["run"] == run] for run, _, _ in RUNS}
    tot = {}
    for run, rs in by.items():
        ok = [r for r in rs if not r["evaluator_error"]]
        cap_gap = {"largest_yes": max((r["reroute_remaining_s"] for r in ok if r["time_cap"] == "yes"
                                       and r["reroute_remaining_s"] is not None), default=None),
                   "smallest_no": min((r["reroute_remaining_s"] for r in ok if r["time_cap"] == "no"
                                       and r["reroute_remaining_s"] is not None), default=None)}
        st = [r for r in ok if r["stitch_after"] is not None]
        rb = [r for r in ok if r["reroute_before"] and r["reroute_after"]]
        tot[run] = {
            "rows": len(rs), "error_rows": [r["board"] for r in rs if r["evaluator_error"]],
            "lost": sum(r["lost"] for r in ok), "boards_lost": sum(1 for r in ok if r["lost"]),
            "required": sum(r["required"] for r in ok),
            "evaluator_deleted": sum(r["evaluator_deleted"] or 0 for r in ok),
            "router_deleted": sum(r["router_deleted"] for r in ok) if all(r["router_deleted"] is not None for r in ok) else NS,
            "classes": {c: sum(r["classes"].get(c, 0) for r in ok) for c in CLASSES},
            "class_boards": {c: sum(1 for r in ok if r["classes"].get(c)) for c in CLASSES},
            "time_cap": {v: sum(1 for r in ok if r["time_cap"] == v) for v in ("yes", "no", "unknown")},
            "time_cap_remaining_s_gap": cap_gap,
            "freerouting_exit": {v: sum(1 for r in ok if r["freerouting_exit"] == v)
                                 for v in sorted({str(r["freerouting_exit"]) for r in ok})},
            "fr_unrouted_not_stored": [r["board"] for r in ok if r["fr_unrouted"] is None],
            "fr_above_lost": [{"board": r["board"], "fr_unrouted": r["fr_unrouted"], "lost": r["lost"]}
                              for r in ok if r["fr_above_lost"]],
            "legalize2_rows": sum(1 for r in ok if r["legalize2_deleted"]),
            "stitch_after": {"rows": len(st), "sum": sum(r["stitch_after"] for r in st),
                             "lost_same_rows": sum(r["lost"] for r in st),
                             "rows_differ": sum(1 for r in st if r["stitch_after"] != r["lost"]),
                             "max_abs_diff": max((abs(r["stitch_after"] - r["lost"]) for r in st), default=0)},
            "reroute_unconnected": {"rows": len(rb), "before": sum(r["reroute_before"][1] for r in rb),
                                    "after": sum(r["reroute_after"][1] for r in rb)},
            "prune_rounds_max": max((r["prune_rounds"] or 0 for r in ok), default=0),
            "sum_matches_lead": (sum(r["lost"] for r in ok) == LEAD_SUMS[run]) if run in LEAD_SUMS else None}

    # champion per board: mean and range over its runs
    boards = sorted({r["board"] for r in rows})
    champ = []
    for b in boards:
        rs = [r for run in CHAMP for r in by[run] if r["board"] == b and not r["evaluator_error"]]
        if not rs:
            continue
        n = len(rs)
        champ.append({"board": b, "required": rs[0]["required"], "runs": n,
                      "lost_mean": sum(r["lost"] for r in rs) / n, "lost_min": min(r["lost"] for r in rs),
                      "lost_max": max(r["lost"] for r in rs), "lost_runs": [r["lost"] for r in rs],
                      "classes_mean": {c: sum(r["classes"].get(c, 0) for r in rs) / n for c in CLASSES},
                      "time_cap_yes_runs": sum(1 for r in rs if r["time_cap"] == "yes"),
                      "fr_above_lost_runs": sum(1 for r in rs if r["fr_above_lost"]),
                      "router_deleted_mean": sum(r["router_deleted"] or 0 for r in rs) / n,
                      "evaluator_deleted_mean": sum(r["evaluator_deleted"] or 0 for r in rs) / n})
    champ.sort(key=lambda x: (-x["lost_mean"], x["board"]))
    all_mean = sum(c["lost_mean"] for c in champ)
    top10, cum = [], 0.0
    for c in champ[:10]:
        cum += c["lost_mean"]
        top10.append({"board": c["board"], "lost_mean": round(c["lost_mean"], 2), "required": c["required"],
                      "share": round(c["lost_mean"] / all_mean, 4), "cumulative_share": round(cum / all_mean, 4)})
    share = {}
    for c in CLASSES:
        s = [tot[run]["classes"][c] / tot[run]["lost"] for run in CHAMP]
        share[c] = {"mean": round(sum(s) / len(s), 4), "min": round(min(s), 4), "max": round(max(s), 4)}
    grp = {"A": [c for c in CLASSES if c.startswith("A_")], "B": [c for c in CLASSES if c.startswith("B_")]}
    gshare = {}
    for k, cs in grp.items():
        s = [sum(tot[run]["classes"][c] for c in cs) / tot[run]["lost"] for run in CHAMP]
        gshare[k] = {"mean": round(sum(s) / len(s), 4), "min": round(min(s), 4), "max": round(max(s), 4)}

    # plain against the champion mean
    cm = {c["board"]: c for c in champ}
    plain = []
    for r in sorted(by["plain"], key=lambda r: (-(r["lost"] or -1), r["board"])):
        m = cm.get(r["board"], {}).get("lost_mean")
        plain.append({"board": r["board"], "required": r["required"], "error": r["evaluator_error"], "lost": r["lost"],
                      "fr_unrouted": r["fr_unrouted"], "time_cap": r["time_cap"], "classes": r["classes"],
                      "evaluator_deleted": r["evaluator_deleted"], "prune_rounds": r["prune_rounds"], "T3": r["T3"],
                      "champion_lost_mean": None if m is None else round(m, 2),
                      "plain_minus_champion": None if m is None or r["lost"] is None else round(r["lost"] - m, 2)})
    for p in plain:
        p["champion_lost_runs"] = cm.get(p["board"], {}).get("lost_runs")
    fewer = [p for p in plain if p["plain_minus_champion"] is not None and p["plain_minus_champion"] < 0]
    fewer_all = [p for p in fewer if p["lost"] < min(p["champion_lost_runs"])]
    # the same shares without the board that loses most (one board holds most of the champion's lost connections)
    first = champ[0]["board"]
    rest = {}
    for k, cs in {**grp, **{c: [c] for c in ("A_cap", "A_nocap")}}.items():
        s = []
        for run in CHAMP:
            rs = [r for r in by[run] if r["board"] != first and not r["evaluator_error"]]
            s.append(sum(r["classes"].get(c, 0) for r in rs for c in cs) / sum(r["lost"] for r in rs))
        rest[k] = {"mean": round(sum(s) / len(s), 4), "min": round(min(s), 4), "max": round(max(s), 4)}
    more = [p for p in plain if p["plain_minus_champion"] is not None and p["plain_minus_champion"] > 0]
    same = [p for p in plain if p["plain_minus_champion"] == 0]
    paired = [p for p in plain if p["plain_minus_champion"] is not None]

    def rng(d):
        return f"{100 * d['mean']:.1f}% ({100 * d['min']:.1f} to {100 * d['max']:.1f})"
    pl = tot["plain"]
    concl = [
        f"Champion v16, 3 runs: class A (Freerouting's first pass ended with them unrouted) is {rng(gshare['A'])} of the "
        f"lost connections, class B (lost although the first pass counted them routed) {rng(gshare['B'])}, not split "
        f"{rng(share['U_nosplit'])}; shares are of each run's lost count, range = the 3 runs.",
        f"Shares of all lost, by sub-class: A with time cap {rng(share['A_cap'])} on "
        + " / ".join(str(tot[r]["class_boards"]["A_cap"]) for r in CHAMP)
        + f" boards (runs 1 / 2 / 3), A without {rng(share['A_nocap'])}; B on boards with router deletions only "
        f"{rng(share['B_router'])}, evaluator only {rng(share['B_eval'])}, both {rng(share['B_both'])}, neither "
        f"{rng(share['B_neither'])}. Budget 300 s per board, job timeout 203 s.",
        f"The 10 boards with the most lost connections hold {100 * top10[-1]['cumulative_share']:.1f}% of the champion's "
        f"lost connections (the first one {100 * top10[0]['share']:.1f}%); {sum(1 for c in champ if c['lost_max'] == 0)} of "
        f"{len(champ)} boards lose none in any run.",
        f"Plain Freerouting 2.4.1, one run, {len(paired)} boards without its error row: {pl['lost']} lost against "
        f"{sum(p['champion_lost_mean'] for p in paired):.1f} (champion mean, same boards); plain loses fewer on "
        f"{len(fewer)} boards, more on {len(more)}, the same on {len(same)}.",
        "These fields cannot tell: which connections are lost (no net or pad in a row, so A and B are counts by "
        "subtraction and a board can hide swaps); why (a deletion count above 0 is on the board, not on the lost "
        "connection); whether fr_unrouted and lost count the same thing (Freerouting's count against KiCad's); the first "
        "pass's own duration for the champion (time_cap is an upper bound); router deletions for plain Freerouting."]

    summary = {"note": FIRST, "task": "pcb-nig", "evaluator": "e5", "suite": "dev-v2", "inputs": inputs,
               "definitions": {"classes": LABEL, "time_cap": {
                   "champion": "candidate_info.reroute.remaining_s <= budget_s - 20 - job_timeout_s (77.0 s with "
                               "budget 300 and job timeout 203); no remaining_s: no if total_s < job_timeout_s, else "
                               "unknown", "plain": "candidate_info.freerouting_s >= job_timeout_s",
                   "reroute_margin_s": REROUTE_MARGIN_S}},
               "rows_file": str(OUT_ROWS.relative_to(ROOT)), "rows": len(rows), "per_run": tot,
               "champion": {"boards": champ, "top10": top10, "sum_of_mean_lost": round(all_mean, 2),
                            "class_share_of_lost": share, "group_share_of_lost": gshare,
                            "share_without_first_board": {"board": first, "shares": rest}},
               "plain": {"boards": plain, "fewer_than_champion": [p["board"] for p in fewer],
                         "fewer_than_every_champion_run": [p["board"] for p in fewer_all],
                         "more_than_champion": len(more), "same": len(same)},
               "conclusion": concl}
    REPORT.with_suffix(".json").write_text(json.dumps(summary, indent=1) + "\n")

    used = [c for c in CLASSES if any(tot[run]["classes"][c] for run in CHAMP)]
    md = [FIRST, "", "# dev-v2 loss breakdown: champion fr-keepout v16 and plain Freerouting 2.4.1 (e5 stored rows)", "",
          "Task pcb-nig. Tool: scoreboard/tools/loss_breakdown.py (no routing, no DRC). Rows: "
          f"{OUT_ROWS.relative_to(ROOT)} ({len(rows)} rows). Numbers: the .json beside this file.", "",
          "Inputs (.rows[] of each):", ""]
    md += [f"- {i['run']}: {i['path']} ({i['rows']} rows, sha256 {i['sha256'][:12]})" for i in inputs]
    md += ["", "## Definitions", "",
           "- lost = tiers.detail.unconnected_legal. fr_unrouted = candidate_info.fr_final.unrouted: the last score line "
           "of Freerouting's first pass, in Freerouting's own count.",
           "- A = min(lost, fr_unrouted). B = after_router = max(0, lost - fr_unrouted). A + B = lost on every row "
           "(asserted). A row without fr_unrouted is not split. No class names a cause.",
           "- B is split by which deletion count is above 0 on that board and run: router (legalize.deleted + "
           "starved.deleted) and evaluator (tiers.detail.deleted_copper).",
           "- time_cap, champion: field candidate_info.reroute.remaining_s, threshold <= budget_s - 20 - job_timeout_s "
           "= 77.0 s (20 = REROUTE_MARGIN_S of the v16 router, 20c48ec). It says that at least the job timeout (203 s) "
           "had passed when the reroute stage began. That time holds the export, the first pass, the import and the "
           "legalize stage, and the first pass's own duration is not stored, so it is an upper bound on \"the first "
           "pass ran to its job timeout\". Rows without remaining_s: no if total_s < job_timeout_s, else unknown.",
           "- time_cap, plain: field candidate_info.freerouting_s, threshold >= job_timeout_s (203 s).",
           "- Values next to the champion's threshold (remaining_s, largest yes / smallest no): "
           + "; ".join(f"{run} {tot[run]['time_cap_remaining_s_gap']['largest_yes']} / "
                       f"{tot[run]['time_cap_remaining_s_gap']['smallest_no']}" for run in CHAMP) + ".",
           "- freerouting_exit: " + "; ".join(
               f"{run} " + ", ".join(f"{k} {v}" for k, v in tot[run]["freerouting_exit"].items()) for run, _, _ in RUNS)
           + " (\"killed\" would be the hard limit freerouting_cap_s).",
           "- Evaluator error rows (own class, connections not counted): "
           + "; ".join(f"{run}: {', '.join(tot[run]['error_rows']) or 'none'}" for run, _, _ in RUNS) + ".", "",
           "## (i) Champion per board: mean of 3 runs, sorted by lost", "",
           f"{sum(1 for c in champ if c['lost_max'] == 0)} of {len(champ)} boards lose no connection in any run and are "
           "not listed. Class columns are means over the runs.", ""]
    md += table(["board", "required", "lost mean", "lost min-max"] + [LABEL[c] for c in used]
                + ["time_cap yes (runs)", "fr_unrouted > lost (runs)", "router deleted mean", "evaluator deleted mean"],
                [[c["board"], c["required"], f1(round(c["lost_mean"], 1)), f"{c['lost_min']}-{c['lost_max']}"]
                 + [f1(round(c["classes_mean"][k], 1)) for k in used]
                 + [c["time_cap_yes_runs"], c["fr_above_lost_runs"], f1(round(c["router_deleted_mean"], 1)),
                    f1(round(c["evaluator_deleted_mean"], 1))] for c in champ if c["lost_max"] > 0])
    md += ["", "## (ii) The 10 boards with the most lost connections (champion, mean of 3 runs)", "",
           f"Sum of the per-board means: {all_mean:.1f} lost connections.", ""]
    md += table(["board", "required", "lost mean", "share of all lost", "cumulative"],
                [[t["board"], t["required"], f1(round(t["lost_mean"], 1)), f"{100 * t['share']:.1f}%",
                  f"{100 * t['cumulative_share']:.1f}%"] for t in top10])
    md += ["", f"Without {first} (shares of the other boards' lost, mean and range of the 3 runs): A {rng(rest['A'])}, "
           f"of it with time cap {rng(rest['A_cap'])} and without {rng(rest['A_nocap'])}; B {rng(rest['B'])}."]
    md += ["", "## (iii) Totals per class and run", "",
           "Each cell: connections (share of the run's lost; boards with the class).", ""]
    runs = [run for run, _, _ in RUNS]
    md += table(["class"] + runs,
                [[LABEL[c]] + [f"{tot[r]['classes'][c]} ({pct(tot[r]['classes'][c], tot[r]['lost'])}; "
                               f"{tot[r]['class_boards'][c]})" for r in runs] for c in CLASSES]
                + [["lost, all classes"] + [f"{tot[r]['lost']} ({tot[r]['boards_lost']} boards)" for r in runs],
                   ["required (rows counted)"] + [tot[r]["required"] for r in runs],
                   ["router deleted"] + [tot[r]["router_deleted"] for r in runs],
                   ["evaluator deleted"] + [tot[r]["evaluator_deleted"] for r in runs],
                   ["time_cap yes / no / unknown (rows)"] + [f"{tot[r]['time_cap']['yes']} / {tot[r]['time_cap']['no']} / "
                                                             f"{tot[r]['time_cap']['unknown']}" for r in runs],
                   ["prune rounds, max"] + [tot[r]["prune_rounds_max"] for r in runs],
                   ["evaluator error rows"] + [len(tot[r]["error_rows"]) for r in runs]])
    md += ["", "Lead's check values (sum of lost per champion run 1196 / 1209 / 1197): "
           + ", ".join(f"{r} {tot[r]['lost']} {'ok' if tot[r]['sum_matches_lead'] else 'DIFFERS'}" for r in CHAMP) + ".", "",
           "B, neither deleted (a count with its boards, no cause named): "
           + ("; ".join(f"{r['board']} ({r['run']}: {r['classes']['B_neither']})" for r in rows
                        if r["classes"].get("B_neither")) or "none") + ".", "",
           "Listed apart, fr_unrouted above lost (later stages connected some; all of the row's lost is in A): "
           + ("; ".join(f"{b} (" + ", ".join(f"{r['run']} {r['fr_unrouted']} > {r['lost']}" for r in rows
                                             if r["board"] == b and r["fr_above_lost"]) + ")"
                        for b in boards if any(r["board"] == b and r["fr_above_lost"] for r in rows)) or "none") + ".", "",
           "fr_unrouted not stored (lost not split): "
           + "; ".join(f"{r}: {', '.join(tot[r]['fr_unrouted_not_stored']) or 'none'}" for r in runs) + ".", "",
           "The router's own counts, stored by its DRC gate (not the Referee's count), champion runs:", ""]
    md += [f"- {r}: stitch.after sums to {tot[r]['stitch_after']['sum']} on {tot[r]['stitch_after']['rows']} rows, lost on "
           f"the same rows {tot[r]['stitch_after']['lost_same_rows']}; {tot[r]['stitch_after']['rows_differ']} rows differ, "
           f"by at most {tot[r]['stitch_after']['max_abs_diff']}. Reroute stage, unconnected before -> after: "
           f"{tot[r]['reroute_unconnected']['before']} -> {tot[r]['reroute_unconnected']['after']} "
           f"(the {tot[r]['reroute_unconnected']['rows']} rows that store both; the set differs between runs). Rows with a "
           f"second legalize pass: {tot[r]['legalize2_rows']}."
           for r in CHAMP]
    md += ["", "## (iv) Plain Freerouting 2.4.1 (one run) against the champion mean", "",
           "Router deletions, reroute and stitch: not stored (plain Freerouting has no such stage). Boards where "
           "neither loses a connection are not listed.", ""]
    pused = [c for c in CLASSES if tot["plain"]["classes"][c]]
    md += table(["board", "required", "lost (plain)", "fr_unrouted", "time_cap"] + [LABEL[c] for c in pused]
                + ["evaluator deleted", "prune rounds", "T3", "lost (champion mean)", "plain - champion"],
                [[p["board"], f1(p["required"]), "error row" if p["error"] else p["lost"],
                  NS if p["fr_unrouted"] is None else p["fr_unrouted"], p["time_cap"]]
                 + [p["classes"].get(k, 0) for k in pused]
                 + [f1(p["evaluator_deleted"]), f1(p["prune_rounds"]), f1(p["T3"]), f1(p["champion_lost_mean"]),
                    f1(p["plain_minus_champion"])]
                 for p in plain if p["error"] or p["lost"] or p["champion_lost_mean"]])
    md += ["", f"Plain loses fewer than the champion's mean on {len(fewer)} boards: "
           + ("; ".join(f"{p['board']} ({p['lost']} against {f1(p['champion_lost_mean'])}, champion runs "
                        f"{min(p['champion_lost_runs'])}-{max(p['champion_lost_runs'])})" for p in fewer) or "none")
           + f". Fewer than every champion run on {len(fewer_all)} of them. More than the mean on {len(more)}, the same "
           f"on {len(same)}. Plain is one run: its own run-to-run range is not measured here.", "", "## (v) Conclusion", ""]
    md += [f"{i}. {c}" for i, c in enumerate(concl, 1)]
    REPORT.with_suffix(".md").write_text("\n".join(md) + "\n")

    print(json.dumps({"rows": len(rows), "lost": {r: tot[r]["lost"] for r in runs},
                      "lead_sums_ok": all(tot[r]["sum_matches_lead"] for r in CHAMP),
                      "error_rows": {r: tot[r]["error_rows"] for r in runs if tot[r]["error_rows"]},
                      "champion_group_share": gshare, "plain_fewer_boards": len(fewer),
                      "top10_share": top10[-1]["cumulative_share"], "classes_sum_to_lost": True,
                      "report": [str(REPORT.with_suffix(s).relative_to(ROOT)) for s in (".md", ".json")]}))


if __name__ == "__main__":
    main()
