#!/usr/bin/env python3
"""joint-search@v2 on place-v1 under e7: gate 2 read again, line_gain against the grid bar (A), against placement-v4
(B). The e7 twin of the tool that wrote the p1 report (pcb-l40; pcb-cead part B, bead rule R3: the 8 re-run pairs are
used exactly as the gate 2 report used them).

The old tool is scoreboard/tools/joint_search_v2_p1_report.py: a byte copy of runs/referee/joint-search-v2-p1/report.py
(git-ignored there), pinned here by sha256 and never edited. This twin changes the row source and the release label
only (R1): it points the copy at the composed e7 runs, the e7 bar and the e7 noise files, lets it write into a
scratch folder, then swaps the labels and appends the e7 notes. Every value, rule and threshold is the old tool's.
The RULES section of the .md was copied byte for byte from the p1 report before any e7 row of place-v1 was read.

Since pcb-ne85 the report also carries the hidden test's answer for gate 3 (HIDDEN_TEST, HIDDEN_NOTE below): three
words from the tool and a note with the limits of that answer, written into the results; the head, the RULES section
and every number stay as published.

usage: uv run python scoreboard/tools/gain_joint_search_v2_e7.py [--check]   (--check writes nothing under scoreboard/)
exit 2 = a stop condition (nothing written).
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_joint_search_v2_e7.py"
OLD_TOOL = "scoreboard/tools/joint_search_v2_p1_report.py"
OLD_TOOL_SHA256 = "b01fe7e89ba37abc0848fe9307ebfa5a99b2b2d65fa12eb4894276d820cb3cc0"
OLD_TOOL_SOURCE = "runs/referee/joint-search-v2-p1/report.py"
TASK = "pcb-cead"
P1_STEM = "scoreboard/reports/2026-10-11-joint-search-v2-place-v1-p1"
E7_STEM = "scoreboard/reports/2026-10-11-joint-search-v2-place-v1-e7"
MARKER = ("<!-- results below: written by scoreboard/tools/gain_joint_search_v2_e7.py; everything above this line was "
          "written first -->")
# The hidden test's answer (pcb-ne85, 2026-10-12), added after the report was published: the record holds the tool's
# answer only; the note holds what the tool's own status lines print, what the launch note recorded and the limits the
# order asked to be written beside it. No row of this report was read again for it and no per-board result of the
# hidden test exists outside the tool.
HIDDEN_TEST = {"decision": "gate3-joint-search-v2", "need": "better", "answer": "yes"}
HIDDEN_TASK = "pcb-ne85"
HIDDEN_NOTE = (
    "Hidden test (added by pcb-ne85 on 2026-10-12; the rows, gate 2 and the line_gain of this report are pcb-cead's, "
    "unchanged, and the head's sentence 'not asked in this task' speaks of pcb-cead): answered yes to 'better' "
    "(program.md lines 152-154), read at 09:41 on 2026-10-12. Run gate3-joint-search-v2-20261012-091451, launched "
    "09:14:51 on the 209 hidden boards; the tool prints no end time (it read running right after the launch and "
    "answered at 09:41, so the run took under 27 minutes). Candidate joint-search version 2 "
    "(router/candidates/joint-search.json@e1d8e17, the place_search command; its code is the registered commit "
    "4caa5f9) against grid packing, each followed by the pinned inner router (fr-keepout v21, f5d8428). Releases: e7 "
    "(evaluator), p1 (placement scorer), h1 (the hidden-test path for placement versions, eval/holdout_place.py; "
    "release commit fdd5eef) and h2 (the path's stand-in for uv; release commit d12108c); launched from the tree at "
    "38c2535, whose eval/ had no commit after h2's RELEASES line (601bb12). The month's count after it: 3 of 4 runs. "
    "Boards in the verdict: 18. That is what the path's screen and keep rule left of the 209, the same count as in "
    "placement-v4's run of 2026-10-11; nothing else was read from the run, and per-board results stay private. "
    "Limits of this answer (remarks, not results). (1) The reference. By program.md line 139 a board without a legal "
    "placement counts as T2 = 0 on either side; on place-v1 the grid has none on 8 of 34 boards, and placement-v4, "
    "whose placer this search calls, already got a yes to 'better' against the grid (gate3-placement-v4). So this yes "
    "says little about the search against the plain placer, and how much of it is 'the grid does not fit' on the "
    "hidden boards is not known to anyone. (2) The search's trials. A real run prints the answer and the board count "
    "only, no count of the search's routing calls. That those calls work inside the tool rests on the practice run of "
    "the same command six minutes before the launch (holdout-plumbing-gate3-joint-search-v2-20261012-090836: 5 calls "
    "through the stand-in, 0 failed, on the 3 practice boards kept of the 4 named with --boards), not on the run "
    "itself; if they had failed there, the search would have returned placement-v4's placement without a message "
    "(seen in the rehearsal of 2026-10-11, before h2). (3) Load. The two readings before the launch were 0.56 and 0.38 and no reading was taken while the "
    "run was live. The first reading after the answer (09:41:19) was 0.67 over 1 minute, 3.89 over 5 and 4.27 over "
    "15, so the load was above 2 for part of the run; these averages include the run's own processes, and the one "
    "builder step in that window (pcb-6nsn) routed and placed nothing by its own handoff. (4) Promotion. The human's "
    "answer of 2026-10-12 (commit 7b180e6): 'Yes: for the search method only, one hidden-test yes to \"better\" also "
    "counts as \"not worse\" for its promotion'. The promotion itself is the lead's and waits for the search's runs "
    "on place-v2.")
GATE3 = ("both parts answered yes (Gain: this report's line_gain against the grid bar on place-v1; hidden test: "
         "hidden_test); gate 3 itself is applied by the lead's PLAN, not decided here")


class Stop(Exception):
    pass


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_gain_js2_e7", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E7 = _tool("place_e7")
VS = f"grid packing + the pin (bar {E7.BAR}, p1 beside e7, place-v1)"


def old_tool():
    """The pinned copy of the p1 report's tool, pointed at the e7 rows and files. Returns (module, redirect hits)."""
    if E7.sha((ROOT / OLD_TOOL).read_bytes()) != OLD_TOOL_SHA256:
        raise Stop(f"{OLD_TOOL} is not the pinned copy of the p1 report's tool")
    src = ROOT / OLD_TOOL_SOURCE
    if src.exists() and E7.sha(src.read_bytes()) != OLD_TOOL_SHA256:
        raise Stop(f"{OLD_TOOL_SOURCE} differs from the pinned copy")
    J = _tool(Path(OLD_TOOL).stem)
    stored = {"RUN": J.RUN, "RR": J.RR, "V4": list(J.V4)}
    J.ROOT, J.HERE = ROOT, ROOT / Path(OLD_TOOL_SOURCE).parent
    J.RUN, J.RR, J.V4 = E7.cid(J.RUN), E7.cid(J.RR), [E7.cid(x) for x in J.V4]
    redirect = {str(ROOT / E7.P1_BAR): ROOT / E7.BAR, str(ROOT / E7.P1_NOISE): ROOT / E7.NOISE,
                str(ROOT / (E7.P1_NOISE_REPORT + ".json")): ROOT / (E7.NOISE_REPORT + ".json")}
    hits: Counter = Counter()

    def jl(p):
        q = redirect.get(str(p))
        if q is not None:
            hits[str(p)] += 1
        return json.loads(Path(q or p).read_text())
    J.jl = jl
    return J, hits, redirect, stored


def against_p1(out: dict) -> dict:
    old = json.loads((ROOT / (P1_STEM + ".json")).read_text())
    a, b, oa, ob = out["comparison_A"], out["comparison_B"], old["comparison_A"], old["comparison_B"]
    return {"p1_report": P1_STEM + ".json", "gate2": {"p1": old["gate2"]["answer"], "e7": out["gate2"]["answer"]},
            "line_gain": {"p1": old["line_gain"]["verdict"], "e7": out["line_gain"]["verdict"]},
            "line_gain_rule": {"p1": old["line_gain"]["rule"], "e7": out["line_gain"]["rule"]},
            "candidate_mean_T2": {"p1": oa["candidate_mean_T2"], "e7": a["candidate_mean_T2"]},
            "A_rise": {"p1": oa["rule1"]["rise"], "e7": a["rule1"]["rise"]},
            "B": {"p1": [ob[k]["answer"] for k in ("B1", "B2", "B3")], "e7": [b[k]["answer"] for k in ("B1", "B2", "B3")]},
            "B1_rise": {"p1": ob["B1"]["rise"], "e7": b["B1"]["rise"]},
            "clean": {"p1": [ob["v2_clean"], ob["v4_clean_3_of_3"]], "e7": [b["v2_clean"], b["v4_clean_3_of_3"]]},
            "changed_boards_same_as_p1": [c for c in out["changed_boards"]] == [c for c in old["changed_boards"]]}


def build():
    """Returns (md text, json dict)."""
    J, hits, redirect, stored = old_tool()
    md_path = ROOT / (E7_STEM + ".md")
    if not E7.rules_copied(md_path, ROOT / (P1_STEM + ".md")):
        raise Stop("the report's RULES section is not the p1 report's, byte for byte")
    problems: list = []
    bar = json.loads((ROOT / E7.BAR).read_text())
    runs = [J.RUN, J.RR] + J.V4 + [e["id"] for e in bar["runs"]]
    rec = E7.record(runs, problems, ROOT)
    if problems or bar.get("release") != E7.RELEASE:
        raise Stop("; ".join(problems) or "the bar file is not the e7 bar")
    tmp = Path(tempfile.mkdtemp(prefix="js2-e7-"))
    try:
        J.STEM = tmp / Path(E7_STEM).name
        shutil.copy(md_path, J.STEM.with_suffix(".md"))
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                J.main(False)
            except AssertionError as e:
                raise Stop(f"the old tool's check failed: {e}") from e
        md, out = J.STEM.with_suffix(".md").read_text(), json.loads(J.STEM.with_suffix(".json").read_text())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if sorted(hits) != sorted(redirect) or set(hits.values()) != {1}:
        raise Stop(f"the old tool did not read each e7 file exactly once: {dict(hits)}")
    old_vs = "grid packing + the pin (bar scoreboard/baselines/grid-p1-place-v1.json, p1, place-v1)"
    if out["line_gain"].get("vs") != old_vs:
        raise Stop("the old tool's vs label changed")
    out["line_gain"]["vs"] = VS
    if out["line_gain"].get("verdict") != "yes":
        raise Stop("GATE3's sentence says the Gain part is a yes; this line_gain is not")
    mv = E7.e6_to_e7({c: rec[c] for c in [J.RUN, J.RR] + J.V4})
    out.update({"task": TASK, "first_report": P1_STEM + ".json (pcb-l40)", "evaluator": E7.RELEASE,
                "e7_release_commit": E7.RELEASE_COMMIT, "hidden_test": dict(HIDDEN_TEST),
                "hidden_test_note": HIDDEN_NOTE, "hidden_test_task": HIDDEN_TASK, "gate3": GATE3, "generated_by": ME,
                "kind": "gate 2 read again, line_gain (A), ledger comparison (B): stored boards scored again under e7",
                "old_tool": {"file": OLD_TOOL, "sha256": OLD_TOOL_SHA256, "copied_from": OLD_TOOL_SOURCE},
                "rows": E7.ROW_SOURCE, "composed_record": E7.RECORD,
                "composed_from": {E7.cid(x): x for x in [stored["RUN"], stored["RR"]] + stored["V4"]},
                "checks_replaced": E7.CHECKS_REPLACED, "e6_to_e7": mv, "rules_copied_from": P1_STEM + ".md"})
    out["against_p1"] = cmp = against_p1(out)
    md = E7.swap(md, "<!-- results below: written by runs/referee/joint-search-v2-p1/report.py -->", MARKER)
    md = E7.swap(md, "## RESULTS (generated by runs/referee/joint-search-v2-p1/report.py from the stored rows)",
                 f"## RESULTS (generated by {ME}: the p1 report's tool, unchanged, on the e7 rows)")
    md = E7.swap(md, old_vs, VS)
    md = E7.swap(md, "- Hidden test: not asked (gate 2; p1 has no hidden-test path).",
                 f"- hidden_test: {json.dumps(out['hidden_test'])}\n  {out['hidden_test_note']}\n- gate3: {out['gate3']}.")
    md = E7.swap(md, "- E0: each board's routed_drc.json, p0.json and row are under runs/eval/<run id>/place-v1/.",
                 "- E0: under e7 the tier vector only (pcb-37dp); each board's routed_drc.json and p0.json are the "
                 "routing-time files, reached through the links of runs/eval/<run id>/place-v1/.")
    add = ["", "### Row source under e7, and the p1 report beside it", "", E7.ROW_SOURCE, "",
           f"- e6 to e7: rows whose tier vector differs from the stored e6 row: "
           f"{sum(len(r['tier_vector_differs']) for r in mv['runs'].values())} of "
           f"{sum(r['scored_again'] for r in mv['runs'].values())} scored again in the {len(mv['runs'])} runs "
           f"(boards: {', '.join(mv['boards_that_differ']) or 'none'}).",
           f"- Beside the p1 report ({cmp['p1_report']}): gate 2 {cmp['gate2']['p1']} -> {cmp['gate2']['e7']}; line_gain "
           f"{cmp['line_gain']['p1']} -> {cmp['line_gain']['e7']}; candidate mean T2 {cmp['candidate_mean_T2']['p1']} -> "
           f"{cmp['candidate_mean_T2']['e7']}; rise against the bar {cmp['A_rise']['p1']} -> {cmp['A_rise']['e7']}; "
           f"B1, B2, B3 {cmp['B']['p1']} -> {cmp['B']['e7']}; clean (v2, v4 in 3 of 3) {cmp['clean']['p1']} -> "
           f"{cmp['clean']['e7']}; the table of changed boards equal to the p1 report's: "
           f"{'yes' if cmp['changed_boards_same_as_p1'] else 'no'}.",
           "- Gate 2 was decided on the p1 report; this reading decides nothing new.", "",
           "Checks replaced (bead rule R2):"]
    add += [f"- {x}" for x in out["checks_replaced"]]
    return md.rstrip("\n") + "\n" + "\n".join(add) + "\n", out


def main(check: bool) -> int:
    try:
        md, out = build()
    except (Stop, ValueError) as e:
        print(json.dumps({"STOP": str(e)}))
        return 2
    js = json.dumps(out, indent=1) + "\n"
    files = {E7_STEM + ".md": md, E7_STEM + ".json": js}
    same = all((ROOT / f).exists() and (ROOT / f).read_text() == t for f, t in files.items())
    if not check:
        for f, t in files.items():
            (ROOT / f).write_text(t)
    a, b = out["comparison_A"], out["comparison_B"]
    print(json.dumps({"written": not check, "same_bytes_as_disk_before": same, "gate2": out["gate2"]["answer"],
                      "line_gain": out["line_gain"], "A": [a["rule1"]["holds"], a["rule2"]["holds"], a["rule3"]["holds"],
                                                           a["rule1"]["rise"], a["rule1"]["threshold"]],
                      "B": [b["B1"]["answer"], b["B2"]["answer"], b["B3"]["answer"], b["B1"]["rise"]],
                      "cand_mean": a["candidate_mean_T2"], "v2_clean": b["v2_clean"], "v4_clean": b["v4_clean_3_of_3"],
                      "hidden_test": out["hidden_test"],
                      "against_p1": {k: out["against_p1"][k] for k in ("gate2", "line_gain", "B",
                                                                       "changed_boards_same_as_p1")}}))
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv[1:]))
