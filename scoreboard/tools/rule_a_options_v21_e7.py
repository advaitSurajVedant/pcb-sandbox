"""Options A and B of the promote-comparison request, read on the champion's own runs (pcb-n1bx): a measurement,
no verdict. Stored rows only; nothing is routed, nothing under eval/ is written, no ledger changes.

The request (comms/rfc/2026-10-11-promote-comparison-flipping-boards.md) asks the human how condition 2 of rule A
should treat boards that flip between the champion's runs. This tool reads each option on the 12 null lines of
scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md, on two made-worse controls and on fr-keepout-v22's rows.
The options are computed here from eval.compare's interval function and constants; eval/ is not edited.

Steps (in this order):
  rules   write READING into the draft and its sha256 into runs/referee/rule-a-options/rules-hash.json (once)
  run     guard, released column, control against the null report, then the options; result.json (once), reports
  note    append the marked note to the request (once; no other line of the request is touched)
"""
from __future__ import annotations

import argparse
import copy
import datetime
import json
import math
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bar_pairing as BP  # noqa: E402
import rule_a_null_v21_e7 as N  # noqa: E402
import verdict_rerun as VR  # noqa: E402

ME = "scoreboard/tools/rule_a_options_v21_e7.py"
TASK = "pcb-n1bx"
LABEL = "measurement, no verdict"
SCR = ROOT / "runs/referee/rule-a-options"
DRAFT = ROOT / "scoreboard/reports/2026-10-11-rule-a-options-v21-e7-draft.md"
STEM = ROOT / "scoreboard/reports/2026-10-11-rule-a-options-v21-e7"
NULL_JSON = ROOT / "scoreboard/reports/2026-10-11-rule-a-null-v21-e7.json"
REQUEST = ROOT / "comms/rfc/2026-10-11-promote-comparison-flipping-boards.md"
MARK = "Referee note (measurement, 2026-10-11)"
OPTS = ("released", "A", "B")
NOTE_MAX_LINES = 12

READING = """## Reading (fixed and hashed before any option line was computed)
O1. Sides, as N1 of the null report (scoreboard/reports/2026-10-11-rule-a-null-v21-e7.md): B = rows of v21's
    composed e7 runs named in scoreboard/champions.json (sha256 checked). Null lines: A = run ck alone, k = 1, 2,
    3, against the own bar (B = all 3 runs) and with one left out (B = the other two), on dev-v2 and on dev-v1:
    6 lines a suite.
O2. Released column: eval.compare.decide as released under e7, through verdict_rerun.rule_a, settings and seed
    untouched. Its two halves of condition 2: the clean share holds when the lower end of the clean-share interval
    is >= -GATE_EPS; T2 holds when the lower end of the T2 interval is >= -GATE_EPS.
O3. Control first. Before any option line is computed the released column must equal the null report's json on
    each of its lines: clean-share and T2 mean, lower and upper end to 4 decimals, the condition-2 flag, its
    failing halves and the decision; and v22's line must equal its published rule A result (as N3 of the null
    report). A difference on dev-v2: stop, NOT MEASURED, with the differing line. A difference on dev-v1 only
    removes dev-v1's lines.
O4. Option A. A board is "steady" when its clean flag (eval/compare.py line 49) is the same in every one of B's
    rows, that is when its B clean value is exactly 0 or exactly 1. B's rows are the rows of that line's B side (3
    runs for the own bar, 2 with one left out), so the steady set is derived per line. The clean-share interval
    of option A = eval.compare.bootstrap (N_BOOT, SEED, CONF as released) of A's clean value minus B's clean
    value over the steady boards only, in board-name order. Clean-share half under A: its lower end >= -GATE_EPS
    (no steady board: fails). The T2 half and conditions 1, 3, 4 and 5 are the released ones, computed on every
    board (condition 3 still reads the released all-board intervals).
O5. Option B. Every board and the released clean-share interval. m = max(GATE_EPS, 2.5 x se) with
    se = sqrt(2 x the sum over boards of s_b^2) / n, where s_b^2 is the sample variance (divisor R - 1) of board
    b's clean flag over B's R rows and n the number of boards: the noise files' estimator (scoreboard/noise,
    se_formula) with the clean flag in place of T2. Fewer than 2 rows a board in B, or boards with different row
    counts: m = GATE_EPS. Clean-share half under B: the released lower end >= -m. Everything else as released.
O6. Condition 2 under an option = that option's clean-share half and the released T2 half. "All five hold" =
    conditions 1, 3, 4 and 5 as decide() returned them and that option's condition 2. "Promote branch" = all five
    hold on a suite whose role is dev (eval/compare.py lines 180-181). No other decision word is derived for an
    option.
O7. Controls, on dev-v2 and on dev-v1. WORSE-1 = a copy of run c1's rows in which the first board by name (sorted
    board key) among the boards clean in all 3 runs has clean_pass set to false in A's row; nothing else in the
    row changes (T2 and T3 stay, so only clean-share tests and condition 4 can see it); B = the own bar. WORSE-3 =
    the same with the first three such boards. Per option: "stopped by" = the conditions that fail on the control
    line; "seen by" = those of them that hold on c1's own-bar line under the same option; the failing halves of
    condition 2 are named beside them.
O8. Line 4: fr-keepout-v22's rows as its verdict built them (N1 of the null report) against v21's bar under each
    option, labelled "not a verdict". The published verdict (pcb-fq8p) stands whatever this line reads.
O9. The reading, in these words and no others: per option and suite "condition 2 holds in n of 6 null lines (own
    bar x of 3, leave one out y of 3)", each failing line with its failing half or halves; per control and option
    the stopped-by and seen-by lists; line 4 with its label. Facts only: no word on which option is better and
    none on whether rule A should change.
"""


def rules_state() -> dict:
    text = DRAFT.read_text() if DRAFT.exists() else ""
    return {"draft": BP.rel(DRAFT), "reading_sha256": BP.sha_text(READING), "reading_in_draft": READING in text}


def need_rules(problems: list) -> dict:
    p = SCR / "rules-hash.json"
    if not p.exists():
        problems.append("rules-hash.json is missing: run the step `rules` before any option line")
        return {}
    stored, now = BP.load(p), rules_state()
    if stored.get("reading_sha256") != now["reading_sha256"] or not now["reading_in_draft"]:
        problems.append("the reading changed after it was hashed, or the draft no longer holds it")
    return stored


def failing(clean_lo, t2_lo, thr: float, eps: float) -> list:
    """The failing halves of condition 2: clean-share lower end against -thr, T2 lower end against -eps."""
    out = []
    if clean_lo is None or clean_lo < -thr:
        out.append("clean share")
    if t2_lo is None or t2_lo < -eps:
        out.append("T2")
    return out


def base(kind: str, sv: str, side: str, run, tag: str, a: dict, b: dict, compare, problems: list) -> dict:
    """One decide() call (the released column); nothing of an option is computed here."""
    dec, pb = VR.rule_a(a, b, compare)
    boot, eps = dec["bootstrap"], compare.GATE_EPS
    fh = failing(boot["clean_pass"]["lo"], boot["T2"]["lo"], eps, eps)
    if bool(fh) == dec["conditions"]["2_not_worse"]:
        problems.append(f"{tag}: condition 2 and its two halves disagree")
    return {"kind": kind, "suite": sv, "side": side, "run": run, "tag": tag, "a_rows": len(a["rows"]),
            "b_rows": len(b["rows"]), "role": dec["suite_role"], "decision": dec["decision"], "reason": dec["reason"],
            "conditions": dec["conditions"], "T2": boot["T2"], "won": dec["wins"], "lost": dec["losses"],
            "tied": dec["ties"], "regressed_boards": dec["regressed_boards"],
            "a_clean": sum(p["A_clean"] for p in pb), "_dec": dec, "_pb": pb, "_a": a, "_b": b}


def v22_docs(sv: str, ch: dict, pub: dict, problems: list) -> tuple[dict, dict]:
    """A = v22's rows as its verdict built them, B = v21's 3 runs (the null tool's control, N1)."""
    def load(rec):
        p = BP.mp(rec["run"])
        if BP.sha(p) != rec["sha256"]:
            problems.append(f"{rec['run']}: sha256 differs from the published report's")
        return BP.load(p)
    first = load(pub["rows"]["first"][sv])
    rows = list(first["rows"])
    if sv == pub["deciding_suite"]:
        for u in pub["rows"]["second"]:
            rows += load(u)["rows"]
    b, _ = BP.merge_runs(ch["paths"], expected_sha=ch["shas"], per_board=3)
    return {"meta": first["meta"], "rows": rows}, b


def control(lines: list, null: dict, pub: dict) -> dict:
    """O3: {suite: [differences]} of the released column against the null report and v22's published result."""
    bad: dict = {}
    want = {(x["suite"], x["side"], x["run"]): x for x in null["lines"]}
    for ln in lines:
        dec, diffs = ln["_dec"], []
        boot = dec["bootstrap"]
        if ln["kind"] == "v22":
            got, w = VR.rnd({k: dec[k] for k in N.CONTROL_KEYS}), pub["rule_A"]["by_suite"][ln["suite"]]
            diffs = [f"{k} differs from v22's published result" for k in N.CONTROL_KEYS if got[k] != w.get(k)]
        else:
            w = want.get((ln["suite"], ln["side"], ln["run"]))
            if w is None:
                diffs.append("no such line in the null report")
            else:
                for key, src in (("clean_share", "clean_pass"), ("T2", "T2")):
                    diffs += [f"{key} {e}: {boot[src][e]} here, {w[key][e]} in the null report"
                              for e in ("mean", "lo", "hi") if round(boot[src][e], 4) != round(w[key][e], 4)]
                fh = failing(boot["clean_pass"]["lo"], boot["T2"]["lo"], ln["_eps"], ln["_eps"])
                if (not dec["conditions"]["2_not_worse"]) != w["cond2_fails"] or fh != w["cond2_failing_parts"]:
                    diffs.append("condition 2 or its failing halves differ")
                if dec["decision"] != w["decision"]:
                    diffs.append(f"decision {dec['decision']} here, {w['decision']} in the null report")
        if diffs:
            bad.setdefault(ln["suite"], []).append({"line": ln["tag"], "differs": diffs})
    for sv in {ln["suite"] for ln in lines}:
        if sum(k[0] == sv for k in want if k[2] != "-") != 6:
            bad.setdefault(sv, []).append({"line": sv, "differs": ["the null report does not hold 6 lines"]})
    return bad


def margin(pb: list, b_rows: list, eps: float) -> dict:
    """O5: m from B's own rows. For a 0/1 flag with share p over R rows the sample variance is R/(R-1) p (1-p)."""
    count: dict = {}
    for r in b_rows:
        count[r["board"]] = count.get(r["board"], 0) + 1
    rs, n = sorted(set(count.values())), len(pb)
    if len(rs) != 1 or rs[0] < 2:
        return {"rows_a_board": rs, "se": None, "m": eps, "m_in_boards": eps * n, "why": "fewer than 2 rows a board"}
    R = rs[0]
    ssq = sum(R / (R - 1) * p["B_clean"] * (1 - p["B_clean"]) for p in pb)
    se = math.sqrt(2 * ssq) / n
    m = max(eps, 2.5 * se)
    return {"rows_a_board": R, "sum_of_variances": ssq, "se": se, "se_x_2_5": 2.5 * se, "m": m, "m_in_boards": m * n}


def opt_parts(ln: dict, compare) -> dict:
    """O4-O6: condition 2 and the five conditions of one line under released, A and B."""
    dec, pb, eps = ln["_dec"], ln["_pb"], compare.GATE_EPS
    boot, cond = dec["bootstrap"], dec["conditions"]
    steady = [p for p in pb if p["B_clean"] in (0.0, 1.0)]
    ia = compare.bootstrap([p["A_clean"] - p["B_clean"] for p in steady])
    mg = margin(pb, ln["_b"]["rows"], eps)
    out = {}
    for name, civ, thr in (("released", boot["clean_pass"], eps), ("A", ia, eps), ("B", boot["clean_pass"], mg["m"])):
        fh = failing(civ["lo"], boot["T2"]["lo"], thr, eps)
        c = dict(cond) | {"2_not_worse": not fh}
        out[name] = {"clean_share": civ, "clean_lower_end_tested_against": -thr, "failing_halves": fh,
                     "cond2_holds": not fh, "failing_conditions": [k.split("_")[0] for k, ok in c.items() if not ok],
                     "all_five_hold": all(c.values()), "promote_branch": all(c.values()) and dec["suite_role"] == "dev"}
    out["A"] |= {"steady_boards": len(steady),
                 "left_out": sorted(p["board"] for p in pb if p["B_clean"] not in (0.0, 1.0)),
                 "a_below_b_on_steady": sorted(p["board"] for p in steady if p["A_clean"] < p["B_clean"])}
    out["B"]["margin"] = mg
    return out


def worse_docs(a: dict, pb: list, n: int, problems: list) -> tuple[dict, list]:
    """O7: a copy of A's rows with the first n boards (by name) that are clean in every B row set to not clean."""
    names = sorted(p["board"] for p in pb if p["B_clean"] == 1.0)[:n]
    a2, hit = copy.deepcopy(a), 0
    for r in a2["rows"]:
        if r["board"] in names:
            t = r["tiers"] if "tiers" in r else r
            if not t.get("clean_pass"):
                problems.append(f"control: {r['board']} is not clean in run c1")
            t["clean_pass"] = False
            hit += 1
    if hit != n or len(names) != n:
        problems.append(f"control WORSE-{n}: {hit} rows changed, {len(names)} boards found")
    return a2, names


def reading(lines: list, measured: list) -> dict:
    """O9's sentences from the lines."""
    out = {}
    for sv in measured:
        mine = [ln for ln in lines if ln["suite"] == sv]
        nl = [ln for ln in mine if ln["kind"] == "null"]
        c1 = next(ln for ln in nl if ln["side"] == "own bar" and ln["run"] == 1)
        v22 = next(ln for ln in mine if ln["kind"] == "v22")
        blk = {}
        for o in OPTS:
            x, y = (sum(ln["options"][o]["cond2_holds"] for ln in nl if ln["side"] == side) for side in N.SIDES)
            ctl = {}
            for ln in mine:
                if ln["kind"] == "worse":
                    st = ln["options"][o]["failing_conditions"]
                    ctl[ln["tag"].split()[-1]] = {
                        "stopped_by": st, "seen_by": [c for c in st if c not in c1["options"][o]["failing_conditions"]],
                        "cond2_failing_halves": ln["options"][o]["failing_halves"]}
            v = v22["options"][o]
            blk[o] = {"cond2_holds": x + y, "own_bar": x, "leave_one_out": y,
                      "sentence": f"under {o}, condition 2 holds in {x + y} of 6 null lines (own bar {x} of 3, leave "
                                  f"one out {y} of 3) on {sv}",
                      "failing": [f"c{ln['run']} {ln['side']}: {' and '.join(ln['options'][o]['failing_halves'])}"
                                  for ln in nl if not ln["options"][o]["cond2_holds"]],
                      "controls": ctl,
                      "line_4": {"label": "not a verdict", "cond2_holds": v["cond2_holds"],
                                 "failing_halves": v["failing_halves"], "failing_conditions": v["failing_conditions"],
                                 "all_five_hold": v["all_five_hold"], "promote_branch": v["promote_branch"]}}
        out[sv] = blk
    return out


def compute(problems: list) -> dict:
    rules = need_rules(problems)
    compare = N.release_compare(problems)
    if problems:
        return {}
    pub, null = BP.load(N.V22_REPORT), BP.load(NULL_JSON)
    lines, sources = [], {}
    for s in N.SUITES:  # phase 1: the released column only
        sv = s["sv"]
        ch = N.champion(s, problems)
        if problems:
            return {}
        sources[sv] = {"champion_runs": ch["paths"], "champion_runs_sha256": ch["shas"],
                       "v22_first": pub["rows"]["first"][sv],
                       "v22_second": pub["rows"]["second"] if sv == pub["deciding_suite"] else []}
        a, b = v22_docs(sv, ch, pub, problems)
        lines.append(base("v22", sv, "v21's bar", "-", f"{sv} v22 rows (not a verdict)", a, b, compare, problems))
        for side in N.SIDES:
            for k in (1, 2, 3):
                a, b = N.side_docs(ch, side, k, problems)
                lines.append(base("null", sv, side, k, f"{sv} c{k} {side}", a, b, compare, problems))
    for ln in lines:
        ln["_eps"] = compare.GATE_EPS
    if problems:
        return {}
    bad = control(lines, null, pub)  # phase 2: O3
    if bad.get("dev-v2"):
        problems.append("the released column differs from the null report on dev-v2: NOT MEASURED")
        return {"not_measured": bad}
    measured = [s["sv"] for s in N.SUITES if s["sv"] not in bad]
    lines = [ln for ln in lines if ln["suite"] in measured]
    for sv in measured:  # phase 3: controls and options
        c1 = next(ln for ln in lines if ln["suite"] == sv and ln["kind"] == "null" and ln["side"] == "own bar"
                  and ln["run"] == 1)
        for n in (1, 3):
            a2, names = worse_docs(c1["_a"], c1["_pb"], n, problems)
            ln = base("worse", sv, "own bar", 1, f"{sv} WORSE-{n}", a2, c1["_b"], compare, problems)
            ln["boards_set_unclean"] = names
            lines.append(ln)
    if problems:
        return {}
    for ln in lines:
        ln["options"] = opt_parts(ln, compare)
    params = {k: getattr(compare, k) for k in ("T2_TOL", "GATE_EPS", "N_BOOT", "SEED", "CONF")}
    return dict(VR.rnd({
        "id": "rule-a-options-v21-e7", "label": LABEL, "task": TASK, "champion": N.CHAMPION, "release": N.RELEASE,
        "release_commit": N.RELEASE_COMMIT, "request": BP.rel(REQUEST), "rules": rules, "params": params,
        "control": {"against": BP.rel(NULL_JSON), "null_report_sha256": BP.sha(NULL_JSON), "differences": bad,
                    "reproduced": measured},
        "suites_measured": measured, "suites_not_measured": sorted(bad), "reading": reading(lines, measured),
        "lines": [{k: v for k, v in ln.items() if not k.startswith("_")} for ln in lines], "sources": sources}))


def iv(b: dict) -> str:
    return "-" if b["mean"] is None else f"{b['mean']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}]"


def c2(o: dict) -> str:
    return "yes" if o["cond2_holds"] else "NO (" + ", ".join(o["failing_halves"]) + ")"


def conds(o: dict) -> str:
    return ",".join(o["failing_conditions"]) or "none"


def who(ln: dict) -> str:
    if ln["kind"] == "v22":
        return "v22's rows (line 4, not a verdict)"
    if ln["kind"] == "worse":
        return ln["tag"].split()[-1] + " (c1 made worse, own bar)"
    return f"c{ln['run']}, {ln['side']}"


def note_lines(rep: dict) -> list:
    """The marked note for the request: at most NOTE_MAX_LINES lines of at most 116 characters."""
    R, svs, gloss = rep["reading"], rep["suites_measured"], {"dev-v2": "main set", "dev-v1": "guard set"}

    def cba(f) -> str:  # one cell for C / A / B
        return " / ".join(f(o) for o in OPTS)

    def trio(sv: str) -> str:  # condition 2 holds / fails on the clean share / fails on T2, of the 6 null lines
        nl = [ln["options"] for ln in rep["lines"] if ln["suite"] == sv and ln["kind"] == "null"]
        return "; ".join(f"{'C' if o == 'released' else o} {sum(x[o]['cond2_holds'] for x in nl)} / "
                         f"{sum('clean share' in x[o]['failing_halves'] for x in nl)} / "
                         f"{sum('T2' in x[o]['failing_halves'] for x in nl)}" for o in OPTS)
    def plain(fs: list) -> list:  # the reading's line names in plain words
        return [f.replace(" leave one out: ", " against the other two (").replace(" own bar: ", " against all three (")
                 .replace("clean share", "clean boards").replace("T2", "completion").replace("c", "run ", 1) + ")"
                for f in fs]
    items = [f"{MARK}. Stored rows only, no verdict; C = the test as released, and its lines were reproduced first "
             f"(task {TASK}; {BP.rel(STEM.with_suffix('.md'))})."]
    for i, sv in enumerate(svs):
        fa, fb = plain(R[sv]["A"]["failing"]), plain(R[sv]["B"]["failing"])
        fl = (f" Failing under A and under B alike: {'; '.join(fa)}." if fa and fa == fb else
              "".join(f" Failing under {o}: {'; '.join(f)}." for o, f in (("A", fa), ("B", fb)) if f))
        items.append((f"- {sv} ({gloss.get(sv, sv)}), the champion's own runs in 6 trial comparisons; condition 2 (not "
                      "worse) holds / fails on its clean-board half / fails on its completion half: " if i == 0 else
                      f"- {sv} ({gloss.get(sv, sv)}), the same three counts: ") + trio(sv) + "." + fl)
    own = {sv: next(ln["options"]["B"]["margin"] for ln in rep["lines"] if ln["suite"] == sv and ln["kind"] == "null"
                    and ln["side"] == "own bar") for sv in svs}
    items.append("- Option B's allowance m, from the champion's 3 runs: " + "; ".join(
        f"{sv} {own[sv]['m']:.4f} = {own[sv]['m_in_boards']:.1f} boards" for sv in svs) + ".")
    cells = {f"{sv} {w}": cba(lambda o: ",".join(R[sv][o]["controls"][w]["stopped_by"]) or "none")
             for sv in svs for w in ("WORSE-1", "WORSE-3")}
    worse = [ln for ln in rep["lines"] if ln["kind"] == "worse"]
    tail = ""
    if all(ln["options"][o]["failing_halves"] == ["clean share"] for ln in worse for o in OPTS):
        tail += " Condition 2 fails on its clean-board half in each."
    if all(ln["decision"] == "reject" and "4_no_regression" in ln["reason"] for ln in worse):
        tail += " The released decision is reject on each (condition 4, no regression; 3 = improves)."
    items.append("- Controls (run 1 with 1 or 3 always-clean boards made unclean), conditions that fail under C / A / "
                 "B: " + (f"{next(iter(cells.values()))} on {' and '.join(svs)}, WORSE-1 and WORSE-3 alike"
                          if len(set(cells.values())) == 1 else "; ".join(f"{k} {v}" for k, v in cells.items()))
                 + "." + tail)
    items.append("- Line 4, fr-keepout-v22's rows against the champion's bar, INFORMATIONAL, not a verdict (the "
                 "published verdict stands); conditions that fail under C / A / B (none = all five hold): "
                 + "; ".join(f"{sv} " + cba(lambda o: ",".join(R[sv][o]["line_4"]["failing_conditions"]) or "none")
                             for sv in svs) + ".")
    out = []
    for it in items:
        out += textwrap.wrap(it, width=116, subsequent_indent="  ")
    return out


def render(rep: dict) -> str:
    L = [f"# Options A and B of the promote-comparison request on {N.CHAMPION} under {N.RELEASE} ({LABEL})", "",
         f"Task {TASK}; request {rep['request']}. {LABEL.capitalize()}: stored rows only, nothing routed, no DRC, no "
         "eval/ edit, no line in scoreboard/evaluated.txt, champions.json untouched, no hidden-test call. "
         "fr-keepout-v22's verdict stands as published. No word here on which option is better.", "", "## Reading", ""]
    for sv in rep["suites_measured"]:
        r = rep["reading"][sv]
        for o in OPTS:
            L.append(f"- {r[o]['sentence']}." + (" Failing: " + "; ".join(r[o]["failing"]) + "." if r[o]["failing"]
                                                  else ""))
        for w in ("WORSE-1", "WORSE-3"):
            L.append(f"- {sv}, control {w}: " + "; ".join(
                f"under {o} stopped by condition(s) {','.join(r[o]['controls'][w]['stopped_by']) or 'none'}, seen by "
                f"{','.join(r[o]['controls'][w]['seen_by']) or 'none'}, condition 2 failing halves: "
                f"{', '.join(r[o]['controls'][w]['cond2_failing_halves']) or 'none'}" for o in OPTS) + ".")
        L.append(f"- {sv}, line 4 (fr-keepout-v22's rows, INFORMATIONAL, not a verdict): " + "; ".join(
            f"under {o} condition 2 {'holds' if r[o]['line_4']['cond2_holds'] else 'fails on ' + ' and '.join(r[o]['line_4']['failing_halves'])}"
            f", failing conditions {','.join(r[o]['line_4']['failing_conditions']) or 'none'}, promote branch "
            f"{'yes' if r[o]['line_4']['promote_branch'] else 'no'}" for o in OPTS) + ".")
    for sv in rep["suites_not_measured"]:
        L.append(f"- {sv}: not measured (the released column did not reproduce the null report).")
    L += ["", "## Table", "",
          "Intervals: mean [lower, upper] of A - B over boards. Conditions: 1 integrity and no shorts, 2 not worse, 3 "
          "improves, 4 no regression, 5 same conditions. \"Failing\" lists the conditions that fail, for released / A "
          "/ B. Option A's interval is over the steady boards only; option B tests the released interval against -m.",
          "",
          "| suite | A against B | released decision | T2 | clean share, released | cond 2 released | A: left out | "
          "clean share, option A | cond 2 A | B: -m | cond 2 B | failing: released / A / B |", "|" + "---|" * 12]
    for ln in rep["lines"]:
        o = ln["options"]
        L.append(f"| {ln['suite']} | {who(ln)} | {ln['decision']} ({ln['reason']}) | {iv(ln['T2'])} | "
                 f"{iv(o['released']['clean_share'])} | {c2(o['released'])} | {len(o['A']['left_out'])} | "
                 f"{iv(o['A']['clean_share'])} | {c2(o['A'])} | {-o['B']['margin']['m']:+.4f} | {c2(o['B'])} | "
                 f"{conds(o['released'])} / {conds(o['A'])} / {conds(o['B'])} |")
    L += ["", "## Option A: boards left out and steady boards below B", ""]
    for ln in rep["lines"]:
        a = ln["options"]["A"]
        if a["left_out"] or a["a_below_b_on_steady"]:
            L.append(f"- {ln['suite']}, {who(ln)}: left out {len(a['left_out'])} ("
                     + ", ".join(N.short(b) for b in a["left_out"]) + f"); {a['steady_boards']} steady boards; A below "
                     "B on steady boards: " + (", ".join(N.short(b) for b in a["a_below_b_on_steady"]) or "none") + ".")
    L += ["", "## Option B: the margin m", ""]
    seen = set()
    for ln in rep["lines"]:
        g = ln["options"]["B"]["margin"]
        key = (ln["suite"], ln["side"], ln["run"] if ln["kind"] == "null" and ln["side"] != "own bar" else "-")
        if key in seen or ln["kind"] == "worse":
            continue
        seen.add(key)
        L.append(f"- {ln['suite']}, B = {ln['side']}" + (f" (c{ln['run']} left out)" if key[2] != "-" else "")
                 + (f": {g['rows_a_board']} rows a board, sum of the boards' variances {g['sum_of_variances']:.4f}, se "
                    f"{g['se']:.5f}, 2.5 x se {g['se_x_2_5']:.5f}, m {g['m']:.5f} = {g['m_in_boards']:.2f} boards."
                    if g["se"] is not None else f": m = GATE_EPS ({g['why']})."))
    L += ["", "## Controls: the boards set to not clean", ""]
    L += [f"- {ln['tag']}: " + ", ".join(N.short(b) for b in ln["boards_set_unclean"]) + f"; released decision "
          f"{ln['decision']} ({ln['reason']}); boards the released condition 4 names: {len(ln['regressed_boards'])}."
          for ln in rep["lines"] if ln["kind"] == "worse"]
    c, p = rep["control"], rep["params"]
    L += ["", "## Control (before any option line)", "",
          f"- The released column reproduces {c['against']} (sha256 {c['null_report_sha256'][:12]}) on "
          f"{', '.join(c['reproduced'])}: each null line's clean-share and T2 mean, lower and upper end to 4 decimals, "
          "the condition-2 flag, its failing halves and the decision; and v22's line equals its published rule A "
          "result (decision, reason, won / lost / tied, five conditions, three intervals to 6 decimals).",
          "", "## Not checked", "",
          "- Nothing was routed and no DRC ran: every number comes from stored rows of the 3 composed e7 runs.",
          "- Seed 0 only; 3 champion runs, so option B's se rests on 3 runs (2 with one left out) and each count is "
          "out of 6 with no interval of its own.",
          "- The controls change only clean_pass in A's row: a version that also loses T2 on a board is not modelled.",
          "- The controls start from run c1, which is clean on none of the 3 flipping dev-v2 boards, so against the "
          "own bar its clean share starts at -.0238 and each control adds to that. A control that starts level with "
          "the bar on those boards was not in the task and was not run; what option B's clean-share half reads "
          "there is not measured (condition 4 does not depend on the option).",
          "- With one run left out the bar has 2 runs, and option A's steady set is derived from those 2: a board "
          "that flips over 3 runs can be steady over 2 (c1 with one left out: cat-trainer_teensy_base_pcb).",
          "- Option A and option B are this task's formulas (O4, O5 below); a release could write them differently.",
          "- Whether rule A should change, and which option is better: not asked here and not answered.",
          "", "## How it was computed", "",
          f"- Tool: {ME} (steps rules, run, note). eval.compare from the main tree: eval/VERSION = {N.RELEASE}, eval/ "
          f"clean, only eval/RELEASES differs from the release commit {N.RELEASE_COMMIT}.",
          f"- Settings as released: N_BOOT {p['N_BOOT']}, SEED {p['SEED']}, CONF {p['CONF']}, GATE_EPS {p['GATE_EPS']}, "
          f"T2_TOL {p['T2_TOL']}.",
          f"- The reading below was hashed at {rep['rules'].get('written')} (sha256 "
          f"{rep['rules'].get('reading_sha256', '')[:12]}), before the first option line was computed.",
          "- Row files and their sha256: the json beside this file, under sources.", "", READING]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["rules", "run", "note"])
    a = ap.parse_args(argv)
    SCR.mkdir(parents=True, exist_ok=True)
    hp, rp = SCR / "rules-hash.json", SCR / "result.json"
    if a.step == "rules":
        if hp.exists():
            print(json.dumps({"step": "rules", "kept": BP.load(hp), "note": "written once; not replaced"}))
            return 0
        if rp.exists():
            print(json.dumps({"step": "rules", "problem": "a result exists without a rules hash"}))
            return 1
        now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        DRAFT.write_text(f"# Options A and B on the champion's own runs: draft ({TASK})\n\nWritten {now}, before any "
                         f"option line of this measurement.\n\n{READING}")
        rec = rules_state() | {"written": now, "head": N.git("rev-parse", "--short", "HEAD")}
        hp.write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps({"step": "rules"} | rec))
        return 0
    if a.step == "note":
        rep, text = BP.load(rp), REQUEST.read_text()
        note = note_lines(rep)
        (SCR / "note.txt").write_text("\n".join(note) + "\n")
        if len(note) > NOTE_MAX_LINES:
            print(json.dumps({"step": "note", "problem": f"{len(note)} lines, at most {NOTE_MAX_LINES}"}))
            return 1
        if MARK not in text:
            REQUEST.write_text(text + ("" if text.endswith("\n") else "\n") + "\n" + "\n".join(note) + "\n")
        print(json.dumps({"step": "note", "lines": len(note), "appended": MARK not in text}))
        return 0
    problems: list = []
    rep = compute(problems)
    if not problems and rp.exists() and BP.load(rp) != json.loads(json.dumps(rep)):
        problems.append("result.json exists and this run differs from it")
    if problems:
        if rep.get("not_measured"):
            STEM.with_suffix(".md").write_text(f"# Options A and B on {N.CHAMPION}: NOT MEASURED ({TASK})\n\nThe "
                                               "released column did not reproduce the null report; no option line "
                                               "was computed.\n\n" + json.dumps(rep["not_measured"], indent=1) + "\n")
        print(json.dumps({"step": "run", "problems": problems[:8], "not_measured": rep.get("not_measured")})[:1800])
        return 1
    rp.write_text(json.dumps(rep, indent=1) + "\n")
    STEM.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    STEM.with_suffix(".md").write_text(render(rep))
    print(json.dumps({"step": "run", "control_reproduced": rep["control"]["reproduced"],
                      "reading": {sv: {o: [r[o]["cond2_holds"], r[o]["failing"]] for o in OPTS}
                                  for sv, r in rep["reading"].items()},
                      "report": BP.rel(STEM.with_suffix(".md"))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
