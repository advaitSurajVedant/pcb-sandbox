---
name: place-suite-verdict-from-stored-rows
description: Verdict (line_gain against the bar) or comparison (against another version's 3 runs) on a placement suite from stored rows with the frozen tool gain_place_suite_e7.py and a cfg file.
roles: [referee]
created: 2026-10-13
verified_by: [pcb-n4o3]
---
## When to use
- [place-suite-verdict-from-stored-rows-1] (+0/-0) A version has its 3 complete run reports on a placement suite under e7 and the lead orders its line_gain against the suite's bar, a comparison with another version's 3 runs, or both. Not for running the suite (run-place-suite-waves), not for a floor or bar (publish-noise-floor-and-bar), not for a promotion or a hidden-test call.

## Steps
- [place-suite-verdict-from-stored-rows-2] (+0/-0) First call, on place-v2: `uv run python scoreboard/tools/place_v2_tree_rule.py` -> `"ok": true`, chained with `sha256sum` of scoreboard/tools/gain_place_suite_e7.py, gain_place_v2_e7.py, gain_place_p1.py and noise_place_p1.py. Compare with the hashes the order names (2026-10-13: 6d139b04, ad2bd161, 471e6578, c9d3f5b6). Not ok or another hash: a note on the bead, stop.
- [place-suite-verdict-from-stored-rows-3] (+0/-0) One cfg per word under scoreboard/reports/ (git keeps it; the rules record stores its path and sha256): `<date>-<candidate>-vs-<side>-<suite>-e7.cfg.json`, with stem = that path without `.cfg.json` and rules_file = `<stem>.rules.json`. Copy scoreboard/reports/2026-10-13-joint-search-v2-vs-grid-place-v2-e7.cfg.json (mode verdict, side kind bar) or 2026-10-13-joint-search-v2-vs-placement-v4-place-v2-e7.cfg.json (mode comparison, side kind runs with published_block). Set date and suite_sha256. Key list: the tool's docstring.
- [place-suite-verdict-from-stored-rows-4] (+0/-0) Fill the key knew before the rules step: every number of the series you have seen (each run's published scalars, the mean they imply, the bar, the other side's published numbers, sentences in STATUS.md) and one sentence on what you have not seen (no per-board row).
- [place-suite-verdict-from-stored-rows-5] (+0/-0) Rules step for EVERY cfg before any run step, from the repo root with the relative cfg path: `uv run python scoreboard/tools/gain_place_suite_e7.py rules --cfg <cfg>` -> one JSON line with `rows_opened: 0`, tool_sha256, cfg_sha256 and the head's sha256. Until all are done, read no rows.jsonl, no rows key of a run report, nothing under runs/board-levels/.
- [place-suite-verdict-from-stored-rows-6] (+0/-0) Per cfg, the verdict before the comparison: `... run --cfg <cfg> --check` (same_as_stored null for both files; the word is printed), `... run --cfg <cfg>` (`written: true`), `... run --cfg <cfg> --check` again (same_as_stored true for .json and .md). Pipe each to `cut -c1-3500`; calls can be chained with `;`.
- [place-suite-verdict-from-stored-rows-7] (+0/-0) Details by jq from `<stem>.json`, path from the repo root: guard (holds, rows, P0_failures, new_T0_failures, new_T1_failures, failures_that_are_not_new), rule1, rule2, rule2_lost_detail, rule3, floors, boards_up_down_same, over_the_3_runs, for_the_lead. The word is in line_gain (verdict mode) or comparison_gain (comparison mode).
- [place-suite-verdict-from-stored-rows-8] (+0/-0) Recount without the largest-rise board from `.per_board` (an object keyed by board; `.value.diff`): sum of the differences over 35, the same with the top one set to 0, and the mean over the other boards. Write it on the bead as your own recount, no rule, beside rule 1's margin over its threshold and the SEs in floors.
- [place-suite-verdict-from-stored-rows-9] (+0/-0) The words go into the bead note and the handoff's first lines exactly as the tool printed them, with every for_the_lead item; then close the bead with both words and their numbers.

## Verify
- [place-suite-verdict-from-stored-rows-10] (+0/-0) `stat -c '%y %n' <stem>*`: the rules record is older than the .md and .json; `rules_fixed.tool_sha256` in the report is the frozen tool's; `git status --short eval scoreboard` shows only the new files (cfg, rules, md, json per word).
- [place-suite-verdict-from-stored-rows-11] (+0/-0) `tools/q uv run pytest -q -rs scoreboard/tests` exits 0 (2026-10-13: 509 marks, one of them the skip "dev-v1 has no champion_run"; the log has no count line, count the marks).

## Pitfalls
- [place-suite-verdict-from-stored-rows-12] (+0/-0) Exit 2 with `{"STOP": ...}` means nothing was written: copy the message into a note on the bead, read no row another way, write no report, end the step. The lead rules on it; the tool is never edited inside a verdict step.
- [place-suite-verdict-from-stored-rows-13] (+0/-0) The rules are fixed once: the rules step stops when `<stem>.md`, `<stem>.json` or the rules file exists. Check the cfg (run ids, report paths, commit, pin) before the rules step.
- [place-suite-verdict-from-stored-rows-14] (+0/-0) The tool writes only `<stem>.md`, `<stem>.json` and the rules record: never the noise file's line_best, the bar, champions.json or evaluated.txt. Publishing another line_best block is its own step on the lead's order.
- [place-suite-verdict-from-stored-rows-15] (+0/-0) A comparison counts on no line, gets no re-run when it reads not decided, and is never worded as a promotion; rule 2 reads the two sides differently (side "clean in any run", candidate "clean in 3 of 3"), so say beside it how the boards read with both sides alike (the report's became_clean and became_unclean keys).
- [place-suite-verdict-from-stored-rows-16] (+0/-0) A compound call starting with `cd` is refused: give jq the path from the repo root. A new verdict is a new cfg, never a copy or an edit of the tool.
- [place-suite-verdict-from-stored-rows-17] (+0/-0) Cost on 2026-10-13 for two words: 36 calls and about 1.4 dollars up to the closed bead (orientation 16 calls, of which 6 only found the cfg keys: this playbook replaces those).
