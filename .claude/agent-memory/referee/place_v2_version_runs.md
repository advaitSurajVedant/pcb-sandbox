---
name: place-v2-version-runs
description: pcb-jy5i (OPEN, 4 steps) — placement-v4's 3 runs on place-v2 under e7 and the line_gain verdict against the grid bar; run 1's numbers, the recorder and run-report tool, the wave plan (12 waves of 3), what is left
metadata:
  type: project
---

pcb-jy5i scores placement-v4 (c28ee7c) on place-v2 under e7 / p1: 3 complete runs, ONE PER STEP, then the line_gain
verdict against the grid bar in a 4th step. Follows [[place-v2-floor-bar]] and [[place-v2-grid-runs]].

**State (2026-10-12 07:53):** steps 1 and 2 done. Run 1 `placement-v4-place-v2-e7-r1`: P0 35 of 35, mean T2
.917742, clean 16 of 35, shorts on 1 board (NavigationThing), 7 boards at the DRC report cap, censored and error
rows 0, longest router 265.7 s, longest placement 3.0 s, wall 42.6 min, no LOADED wave (tree a4ed702). Run 2
`-r2`: P0 35 of 35, mean T2 .917593, clean 15 of 35, shorts on the same 1 board, 7 at the cap, censored and error
rows 0, longest router 265.3 s, wall 41.6 min, no LOADED wave (tree 1d95582). Reports
scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run1.json, -run2.json and .md. Left: run -r3 (step 3), then
the verdict (step 4). Handoff comms/handoffs/referee/2026-10-12-pcb-jy5i-step2.md has the exact next commands.

**The lead's extra guard (REVIEW c20261012-053748):** before wave 1 of each later run,
`git diff --name-only a4ed702 HEAD -- router eval` must print nothing; write its output on the bead first; a file
printed = do not start, leave a line for the lead.
Since release h2 (2026-10-12, [[h2-record-tree-rule]]) that guard prints eval/PROTOCOL.md, eval/RELEASES,
eval/holdout_place.py and eval/tests/test_holdout_place.py. I proposed on the bead: those four and nothing under
router/ are as expected; run 3 starts only after the lead confirmed or replaced that reading. The recorder now reads
the tree through scoreboard/tools/place_v2_tree_rule.py (tree_rule_ok); run it first.

**Why:** place-v2 decides promotion of placement and search versions; by program.md's Best rule the line's best must
have rows there before any later version can be compared.

**How to apply (a run = about 22 calls, 43 min, about 1.5 dollars once the tools exist):**
1. `runs/referee/placement-v4-place-v2/step.json` = step N + the `date` of the first call; `rec.py check RUN`
   prints the 12 wave lists (plan_same must be true).
2. One wave per call (timeout 600000): `rec.py pre RUN N && uv run python -m eval.place_suite RUN --source placer
   --commit c28ee7c --cmd "<placement-v4's command: --budget-s 300 --channel 1 --spread 2>" --manifest
   eval/suites/place-v2.json --jobs 4 --cpus 0-7,16-23 --boards <wave> > rN-wK.out 2>&1 && rec.py post RUN N`;
   wave 12's call also runs place_suite with no --boards, `post RUN summary`, `rec.py waves RUN`.
3. Add the run to CFG["runs"] in scoreboard/tools/place_v2_version_run.py; `... N` then `... N --check`.
4. bd note in its own call; the bead stays open until step 4.

Step 4 (verdict): a copy of scoreboard/tools/gain_place_e7.py for place-v2 (definitions unchanged; suite, bar file
scoreboard/baselines/grid-e7-place-v2.json, noise file scoreboard/noise/e7-place-v2.json, run ids), a test beside
it, the RULES section and its sha256 written before the tool reads a placement-v4 row. The word is formed with the
champion's floor .005 (the lead's ruling); the version's own floor (2.5 x SE, at least .005) goes beside it and into
the noise file's floors.line_best; a line for the lead if the two differ by more than a factor 2 or a rule's answer
would differ. A P0 failure in any run = NO. No promotion, champions.json untouched.

Lessons:
- rec.py here loads the grid recorder as a module and overrides names (HERE, RUNS, waves, tree_checks, record):
  40 lines of change instead of a 350-line copy. A new run id (-r2b) goes into RUNS only (plan.json ignores it).
- The lead's "cut to waves of 3 if a wave can pass 10 minutes" was triggered by the 300 s placer cap, but it does not
  bound one board's worst case (300 + 300 s in any wave size); said so on the bead and in the handoff. Each worker
  has its own physical cores (place_suite.cpu_groups), so wave size changes no board's cores.
- This bead's LOADED limit is 20 (not pcb-t27j's 21.4) and a gap sample counts only within 60 s of the wave's end;
  a sample can count for two waves (31 s after wave 9 and inside wave 10).
- Two times I typed without reading them were wrong (a note's "05:56", a "29 s"); take times from `date` or a stamp.
- A backslash inside an f-string expression fails under Python 3.11: compute the value on its own line.
- Cost: long thinking and one-call 300-line files are what cost money, not the waves (about 0.05 dollars each).
  Run 2 took 39 calls and about 1.2 dollars; the routing ended at call 22.
- Do not pipe tools/q through `tail`: it hides the exit line, and pytest's count then has to be read from the dots.
  Read report fields with rg on the JSON (python -c is refused), or add them to the tool's printed line.
