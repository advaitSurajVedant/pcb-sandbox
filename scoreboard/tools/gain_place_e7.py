#!/usr/bin/env python3
"""line_gain of placement-v4's 3 place-v1 runs against the grid bar under e7 (pcb-cead, part B): the e7 twin of
gain_place_p1.py.

The twin changes the row source and the release label only (bead rule R1): it loads gain_place_p1.py as a private
copy and points it at the e7 bar, the e7 noise file and the composed e7 runs. gain(), the stop checks, the guard and
the three Gain rules are the old tool's, unchanged. The RULES section of the .md was copied byte for byte from the p1
report before any e7 row of place-v1 was read (runs/referee/e7-step3/rules_heads.json); the twin stops if it is not
the p1 report's text.

Since pcb-z8hh the report also carries the hidden test's answer for gate 3 (HIDDEN_TEST, HIDDEN_NOTE below): three
words from the tool and a note, written into the Result section; the RULES section and every number stay as published.

usage: uv run python scoreboard/tools/gain_place_e7.py [--check]     (--check: one JSON summary, writes nothing)
exit 2 = a stop condition (nothing written).
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_place_e7.py"
TASK = "pcb-cead"
P1_STEM = "scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-p1"
E7_STEM = "scoreboard/reports/2026-10-11-placement-v4-vs-grid-place-v1-e7"
# The hidden test's answer (pcb-z8hh, 2026-10-11), added after the report was published: the record holds the tool's
# answer only; the note holds what the tool's own status lines print and what the launch note recorded. No row of this
# report was read again for it and no per-board result of the hidden test exists outside the tool.
HIDDEN_TEST = {"decision": "gate3-placement-v4", "need": "better", "answer": "yes"}
HIDDEN_TASK = "pcb-z8hh"
HIDDEN_NOTE = (
    "Hidden test (added by pcb-z8hh; the rows and the line_gain of this report are pcb-cead's, unchanged): answered yes "
    "to 'better' (program.md lines 152-154) on 2026-10-11, read at 18:43. Run gate3-placement-v4-20261011-174956, "
    "launched 17:49:56 on the 209 hidden boards; the tool prints no end time (it read running at 18:09:40, so the run "
    "ended between 18:09:40 and 18:43:45). Candidate placement-v4 (router/candidates/placement.json@c28ee7c) against "
    "grid packing, each followed by the pinned inner router (fr-keepout v21, f5d8428). Releases: e7 (evaluator), p1 "
    "(placement scorer) and h1 (the hidden-test path for placement versions, eval/holdout_place.py), release commit "
    "fdd5eef; run from the tree at 302c071, whose eval/ is the release commit's plus the RELEASES lines of 3f98bc8. "
    "The month's count after it: 2 of 4 runs. Boards in the verdict: 18. That is what the path's screen and keep rule "
    "left of the 209 (the release request estimated about 9 from the dev pool's share, 34 of 779; program.md line 142 "
    "expected about 40); nothing else was read from the run, and per-board results stay private. Remark, not a "
    "result: by program.md line 139 a board without a legal placement counts as T2 = 0 on either side, and on "
    "place-v1 the grid has none on 8 of 34 boards; how much of this yes is 'the grid does not fit' on the hidden "
    "boards is not known to anyone.")
GATE3 = ("both parts answered yes (Gain: this report's line_gain; hidden test: hidden_test); gate 3 itself is applied by "
         "the lead's PLAN, not decided here")
CHAMPIONS = ("unchanged (pcb-z8hh: 'scoreboard/champions.json stays as it is'; a place-v1 entry waits for the lead's "
             "PLAN and its promotion step)")


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_gain_place_e7", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E7 = _tool("place_e7")
G = _tool("gain_place_p1")
STORED = list(G.CAND["runs"])
G.BAR_FILE, G.NOISE_FILE = ROOT / E7.BAR, ROOT / E7.NOISE
G.NOISE_REPORT = ROOT / (E7.NOISE_REPORT + ".json")
G.CAND = dict(G.CAND, runs=[E7.cid(x) for x in STORED])
G.STEM = ROOT / E7_STEM
G.VS = f"grid packing + the pin (bar {E7.BAR}, p1 beside e7, place-v1)"
_build, _render = G.build, G.render


def against_p1(rep: dict) -> dict:
    """The published p1 verdict beside the e7 one (the same boards and routes, another evaluator release)."""
    old = json.loads((ROOT / (P1_STEM + ".json")).read_text())
    pb, ob = rep["per_board"], old["per_board"]
    return {"p1_report": P1_STEM + ".json", "line_gain_p1": old["line_gain"]["verdict"],
            "rules_that_hold_p1": old["rules_that_hold"], "rules_that_hold_e7": rep["rules_that_hold"],
            "rule1_rise": {"p1": old["rule1"]["rise"], "e7": rep["rule1"]["rise"]},
            "rule1_threshold": {"p1": old["rule1"]["threshold"], "e7": rep["rule1"]["threshold"]},
            "boards_with_another_value": [b for b in pb if pb[b]["bar_T2"] != ob[b]["bar_T2"]
                                          or pb[b]["candidate_T2_by_run"] != ob[b]["candidate_T2_by_run"]
                                          or pb[b]["candidate_clean_runs"] != ob[b]["candidate_clean_runs"]
                                          or pb[b]["bar_clean_runs"] != ob[b]["bar_clean_runs"]]}


def build():
    problems: list = []
    bar = json.loads(G.BAR_FILE.read_text())
    rec = E7.record([e["id"] for e in bar["runs"]] + G.CAND["runs"], problems, ROOT)
    if problems:
        raise G.Stop("; ".join(problems))
    if bar.get("release") != E7.RELEASE or bar.get("evaluator") != E7.RELEASE:
        raise G.Stop("the bar file is not the e7 bar")
    if not E7.rules_copied(G.STEM.with_suffix(".md"), ROOT / (P1_STEM + ".md")):
        raise G.Stop("the report's RULES section is not the p1 report's, byte for byte")
    rep, head = _build()
    for run in G.CAND["runs"]:   # the label on every candidate row (the old tool checks scorer and pin)
        for line in (ROOT / "runs/eval" / run / E7.SUITE / "rows.jsonl").read_text().splitlines():
            if line.strip() and json.loads(line).get("evaluator") != E7.RELEASE:
                raise G.Stop(f"{run}: a row is not labelled {E7.RELEASE}")
    rep.update({"id": Path(E7_STEM).name, "kind": "line_gain from stored boards scored again under e7 (no run)",
                "task": TASK, "evaluator": E7.RELEASE, "p1_release_commit": E7.P1_COMMIT,
                "e7_release_commit": E7.RELEASE_COMMIT, "hidden_test": dict(HIDDEN_TEST),
                "hidden_test_note": HIDDEN_NOTE, "hidden_test_task": HIDDEN_TASK, "gate3": GATE3,
                "champions_json": CHAMPIONS, "generated_by": ME,
                "rows": E7.ROW_SOURCE, "composed_record": E7.RECORD,
                "composed_from": {E7.cid(x): x for x in STORED}, "checks_replaced": E7.CHECKS_REPLACED,
                "e6_to_e7": E7.e6_to_e7(rec), "rules_copied_from": P1_STEM + ".md"})
    rep["bar"]["file"], rep["noise"]["file"] = E7.BAR, E7.NOISE
    rep["checks"]["evaluator_e7_on_every_candidate_row"] = True
    rep["checks"]["rules_section_equals_the_p1_report"] = True
    rep["against_p1"] = against_p1(rep)
    return rep, head


def render(rep: dict) -> str:
    text = _render(rep)
    text = E7.swap(text, "hidden_test: not asked: no path under p1. gate3: Gain part only, not decided.",
                   f"hidden_test: {json.dumps(rep['hidden_test'])}\n\n{rep['hidden_test_note']}\n\ngate3: {rep['gate3']}.")
    text = E7.swap(text, "Generated by scoreboard/tools/gain_place_p1.py from the stored rows;",
                   f"Generated by {ME} (the arithmetic of gain_place_p1.py, unchanged) from the e7 rows;")
    mv, cmp = rep["e6_to_e7"], rep["against_p1"]
    add = ["", "## Row source under e7, and the p1 verdict beside it", "", E7.ROW_SOURCE, "",
           f"e6 to e7: rows whose tier vector differs from the stored e6 row: "
           f"{sum(len(r['tier_vector_differs']) for r in mv['runs'].values())} of "
           f"{sum(r['scored_again'] for r in mv['runs'].values())} scored again in the {len(mv['runs'])} runs "
           f"(boards: {', '.join(mv['boards_that_differ']) or 'none'}).", "",
           f"Under p1 beside e6 ({cmp['p1_report']}): line_gain {cmp['line_gain_p1']} by "
           f"{' and '.join(cmp['rules_that_hold_p1']) or 'no rule'}; rule 1 rise {cmp['rule1_rise']['p1']:+.6f} against "
           f"{cmp['rule1_threshold']['p1']:.6f}. Under e7: {' and '.join(cmp['rules_that_hold_e7']) or 'no rule'}; rise "
           f"{cmp['rule1_rise']['e7']:+.6f} against {cmp['rule1_threshold']['e7']:.6f}. Boards with another value "
           f"(bar T2, candidate T2 in a run, clean runs on a side): {len(cmp['boards_with_another_value'])}.", "",
           "Checks replaced (bead rule R2):"]
    add += [f"- {x}" for x in rep["checks_replaced"]]
    return text.rstrip("\n") + "\n" + "\n".join(add) + "\n"


G.build, G.render = build, render

if __name__ == "__main__":
    sys.exit(G.main("--check" in sys.argv[1:]))
