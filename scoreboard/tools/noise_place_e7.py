#!/usr/bin/env python3
"""Noise floor, bar and report for place-v1 under e7 (pcb-cead, release e7 step 3, part B): the e7 twin of
noise_place_p1.py.

The twin changes the row source and the release label only (bead rule R1): it loads noise_place_p1.py as a private
copy and points it at the composed e7 run folders (scoreboard/tools/compose_place_e7.py: the stored p1 runs' boards
scored again under e7). The arithmetic is the old tool's, unchanged: table, noise_e5.group_stats, floor =
max(2.5 x SE, 0.005), bar = per board the mean T2 of the grid's 3 runs, a grid run with no placement or a P0 failure
on a board is a row (T2 = 0). The checks of the old tool that cannot fail on composed folders are listed in the
report under "checks replaced" (place_e7.CHECKS_REPLACED; bead rule R2).

Writes scoreboard/noise/e7-place-v1.json, scoreboard/baselines/grid-e7-place-v1.json and
scoreboard/reports/2026-10-11-place-v1-e7-noise.{json,md}. No line_gain verdict, no promotion, champions.json untouched.

Usage: uv run python scoreboard/tools/noise_place_e7.py [--check]      (--check writes nothing)
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/noise_place_e7.py"


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_noise_place_e7", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


E7 = _tool("place_e7")
P = _tool("noise_place_p1")
STORED = list(P.GRID_RUNS) + list(P.BEST_RUNS)
P.EVALUATOR = E7.RELEASE
P.GRID_RUNS = [E7.cid(x) for x in P.GRID_RUNS]
P.BEST_RUNS = [E7.cid(x) for x in P.BEST_RUNS]
P.NOISE, P.BAR, P.REPORT, P.ME = E7.NOISE, E7.BAR, E7.NOISE_REPORT, ME
_recorder, _build, _markdown = P.recorder, P.build, P.markdown
TASK = "pcb-cead"


def recorder(ids: list) -> tuple:
    """The stored runs' recorder lines under the e7 run ids (the routing is the stored runs')."""
    per, marks, readings, present = _recorder(ids)

    def ren(d):
        return {(E7.cid(k) if k in STORED else k): v for k, v in d.items()}
    return ren(per), ren(marks), readings, present


def against_p1(noise: dict, bar: dict) -> dict:
    """The published p1 numbers beside the e7 ones (the same boards and routes, another evaluator release)."""
    on, ob = json.loads((ROOT / E7.P1_NOISE).read_text()), json.loads((ROOT / E7.P1_BAR).read_text())
    ids = list(bar["boards"])
    return {"p1_files": [E7.P1_NOISE, E7.P1_BAR],
            "floor": {"p1": on["floors"]["champion_grid"], "e7": noise["floors"]["champion_grid"]},
            "se_diff": {"p1": on["groups"]["real"]["se_diff"], "e7": noise["groups"]["real"]["se_diff"]},
            "bar_mean_T2": {"p1": ob["mean_T2"], "e7": bar["mean_T2"]},
            "boards_with_another_bar_T2": [b for b in ids if ob["boards"][b]["T2_by_run"] != bar["boards"][b]["T2_by_run"]],
            "boards_with_another_clean_by_run": [b for b in ids
                                                 if ob["boards"][b]["clean_by_run"] != bar["boards"][b]["clean_by_run"]],
            "line_best_floor": {"p1": on["floors"]["line_best_placement_v4"],
                                "e7": noise["floors"]["line_best_placement_v4"]}}


def build(problems: list):
    rec = E7.record(P.GRID_RUNS + P.BEST_RUNS, problems, ROOT)
    if problems:
        return None
    res = _build(problems)
    if not res:
        return None
    noise, bar, rep = res
    moved = E7.e6_to_e7(rec)
    cmp = against_p1(noise, bar)
    extra = {"release": E7.RELEASE, "release_commit": E7.RELEASE_COMMIT, "scorer_release_commit": E7.P1_COMMIT,
             "task": TASK, "rows": E7.ROW_SOURCE, "composed_record": E7.RECORD,
             "composed_from": {E7.cid(x): x for x in STORED}, "checks_replaced": E7.CHECKS_REPLACED}
    noise.update(extra)
    noise["reference"] = "no reference run of place-v1 under p1 or e7"
    bar.update({k: extra[k] for k in ("release", "release_commit", "scorer_release_commit", "rows", "composed_record")})
    rep.update(extra)
    rep.update({"id": Path(E7.NOISE_REPORT).name, "e6_to_e7": moved, "against_p1": cmp,
                "not_in_this_report": ["no reference run of place-v1 under p1 or e7", "no line_gain verdict",
                                       "no promotion", "scoreboard/champions.json is unchanged (no place-v1 entry)"]})
    return noise, bar, rep


def markdown(rep: dict) -> str:
    text = _markdown(rep)
    text = E7.swap(text, "# place-v1 under p1: noise floor and bar (pcb-cld)",
                   f"# place-v1 under e7: noise floor and bar ({TASK}, release e7 step 3, part B)")
    text = E7.swap(text, "beside evaluator e6,", f"beside evaluator e7 (release {E7.RELEASE_COMMIT}),")
    text = E7.swap(text, "No reference run under p1 yet.", "No reference run of place-v1 under p1 or e7.")
    mv, cmp = rep["e6_to_e7"], rep["against_p1"]
    n_diff = {c: len(r["tier_vector_differs"]) for c, r in mv["runs"].items()}
    add = ["", "## Row source under e7 (what this report is made of)", E7.ROW_SOURCE,
           "- The times, loads, marks, cpus and jobs in this report are the stored routing runs' (2026-10-10); the e7 "
           "re-score routed nothing.",
           "- Runs: " + "; ".join(f"{c} = {s} scored again" for c, s in rep["composed_from"].items()) + ".",
           "", "## e6 to e7 on place-v1",
           f"- Rows whose tier vector ({mv['keys_compared']}) differs from the stored e6 row, per run: "
           + "; ".join(f"{c}: {n} of {mv['runs'][c]['scored_again']} scored again" for c, n in n_diff.items()) + ".",
           f"- Boards that differ: {', '.join(mv['boards_that_differ']) or 'none'}. The pad-model request ({mv['request']}) "
           f"named {', '.join(mv['request_named'])} on place-v1 and predicted that no key moves there. Boards that differ "
           f"and are not named by the request: {', '.join(mv['differ_and_not_named_by_the_request']) or 'none'}.",
           f"- Beside the published p1 numbers ({', '.join(cmp['p1_files'])}): floor {cmp['floor']['p1']} -> "
           f"{cmp['floor']['e7']}; SE {cmp['se_diff']['p1']} -> {cmp['se_diff']['e7']}; bar mean T2 "
           f"{cmp['bar_mean_T2']['p1']} -> {cmp['bar_mean_T2']['e7']}; boards with another bar T2 in a run: "
           f"{len(cmp['boards_with_another_bar_T2'])}; with another clean status in a run: "
           f"{len(cmp['boards_with_another_clean_by_run'])}.",
           "", "## Checks replaced (bead rule R2: a check that cannot hold or cannot fail for a row scored again)"]
    add += [f"- {x}" for x in rep["checks_replaced"]]
    return text.rstrip("\n") + "\n" + "\n".join(add) + "\n"


P.recorder, P.build, P.markdown = recorder, build, markdown

if __name__ == "__main__":
    sys.exit(P.main())
