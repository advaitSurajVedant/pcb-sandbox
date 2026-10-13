---
name: place-suite-verdict-tool
description: pcb-9hh6 - the general place-suite verdict and comparison tool (gain_place_suite_e7.py, sides by a cfg file), its frozen state, what waits on the lead, and how to use it at pcb-n4o3 step 4
metadata:
  type: project
---

scoreboard/tools/gain_place_suite_e7.py is gain_place_v2_e7.py with its sides in a JSON cfg file. BUILT AND FROZEN
2026-10-12 22:03 (tool sha256 6d139b04...fa65d23e, tests scoreboard/tests/test_gain_place_suite_e7.py
4d79065b...0626e3d8, 32 tests). Two modes: verdict (side = the suite's bar file, key line_gain) and comparison (side =
3 run ids of another version, key comparison_gain with the label "a comparison, not a verdict and not a promotion",
no key line_gain). Steps: `rules --cfg FILE` (writes the RULES head from the cfg alone, records the sha256 of head,
cfg and tool; opens no row), `run --cfg FILE --check`, `run --cfg FILE`. `--root DIR` = a made-up tree, `--out DIR`
= read the real tree and write elsewhere. It writes only <stem>.json, <stem>.md and the rules record (never the noise
file, the bar, champions.json or evaluated.txt).

USED UNEDITED 2026-10-13 for pcb-n4o3 step 4 (both words written in 34 calls, about 1.4 dollars; points a to u
were ruled by the lead, none overruled). Part 2 = the playbook draft playbooks/_inbox/place-suite-verdict-from-
stored-rows.md (follow it; record `tools/pb.py used place-suite-verdict-from-stored-rows ok|fail` at the next
verdict). Worked cfg examples to copy: scoreboard/reports/2026-10-13-joint-search-v2-vs-grid-place-v2-e7.cfg.json
(verdict) and ...-vs-placement-v4-place-v2-e7.cfg.json (comparison); cfg and rules record live beside the report
under scoreboard/reports/ as <stem>.cfg.json and <stem>.rules.json (the lead's ruling: git must keep them). See
[[place-v2-search-runs]], [[place-v2-version-runs]].

Found at that step:
- `run --check` before writing prints the word with same_as_stored null; after writing, true for both files.
- The printed line's guard list is [holds, P0, new T0, new T1, not new]; floors is an object in the report
  (suite_floor, candidate_se_diff, side_se_diff, ...); per_board is an object keyed by board with .diff.
- The tool does no leave-one-out: recount without the largest-rise board by jq and put it on the bead as my own
  recount (the comparison's yes rested on one board and a margin of .00069).
- tools/pb.py lint: a playbook description over 200 characters fails (and `lint && bd close` then closes nothing).
- A tools/q pytest log has no count line here: count the marks (509 = 508 passed + 1 skipped on 10-13).

**Why:** a place-suite verdict from stored rows cost about 4 dollars and 60 turns each, and three more were due; the
lead wants the rules fixed in a tested tool before the search's runs 2 and 3 exist.

**How to apply:**
- For any next verdict or comparison on a placement suite: write a cfg, never copy the tool. A new kind of side or a
  rule change = a new frozen version of this tool with the regression test still exact.
- The regression (placement-v4 against the grid bar on place-v2) must stay equal key for key except the 15 keys named
  in the test; the null (placement-v4 against its own runs in comparison mode) must stay "no gain rule holds".
- Rule 2 as written is asymmetric (side "clean in any run", candidate "clean in 3 of 3"): a board clean in 2 of 3 on
  each side reads as lost. It is point i for the lead; do not change it without a ruling.
- When generalizing a published tool: load it as a private copy, reuse its pure functions, turn only the texts that
  carry a version's name into arguments. That gave an exact regression at the first run.
- In a made-up test, work out all three rules before writing the expected list (a board from .9 to 1.0 is "up by
  .10": rule 3 held where I expected rule 1 alone).
- To learn a run report's shape without its rows: jq key names and run-level fields only, and disclose it in the note.
- A free step under a 40-call cap: orientation took 12 calls and the closing 11 (note, two bead notes, handoff, three
  memory calls, checklist). Budget the closing at 10 from the start; the step ran to 44.
