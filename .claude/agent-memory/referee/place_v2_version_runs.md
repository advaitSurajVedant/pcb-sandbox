---
name: place-v2-version-runs
description: pcb-jy5i (OPEN, step 4 left) — placement-v4's 3 runs on place-v2 under e7 are DONE; what is left is the line_gain verdict against the grid bar; the recorder and run-report tool, the wave plan (12 waves of 3), the main-tree ruling of run 3 (placed-board sha256), and why a gpu-run launch order means foreground waves
metadata:
  type: project
---

pcb-jy5i scores placement-v4 (c28ee7c) on place-v2 under e7 / p1: 3 complete runs, ONE PER STEP, then the line_gain
verdict against the grid bar in a 4th step. Follows [[place-v2-floor-bar]] and [[place-v2-grid-runs]].

**State (2026-10-12 10:56):** steps 1 to 3 done, the bead is open for step 4 (the verdict) only.
- Run 1 `placement-v4-place-v2-e7-r1` (tree a4ed702): P0 35 of 35, mean T2 .917742, clean 16, wall 42.6 min.
- Run 2 `-r2` (tree 1d95582): P0 35 of 35, mean T2 .917593, clean 15, wall 41.6 min.
- Run 3 `-r3` (tree 0cfccf2, main tree under my ruling): P0 35 of 35, mean T2 .918641, clean 14, wall 42.0 min.
- Every run: shorts on 1 board (NavigationThing), 7 boards at the DRC report cap, censored and error rows 0, longest
  router about 265.5 s, no LOADED wave. The placed boards are equal on all 35 in the 3 runs (sha256).
- Reports scoreboard/reports/2026-10-12-placement-v4-place-v2-e7-run1.json, -run2, -run3 (and .md).
Handoff comms/handoffs/referee/2026-10-12-pcb-jy5i-step3.md has the next step.

**Step 4 (verdict), not started:** a copy of scoreboard/tools/gain_place_e7.py for place-v2 (definitions unchanged;
suite, bar file scoreboard/baselines/grid-e7-place-v2.json, noise file scoreboard/noise/e7-place-v2.json, run ids), a
test beside it, the RULES section and its sha256 written before the tool reads a placement-v4 row. The word is formed
with the champion's floor .005 (the lead's ruling); the version's own floor (2.5 x SE, at least .005) goes beside it
and into the noise file's floors.line_best; a line for the lead if the two differ by more than a factor 2 or a
rule's answer would differ. A P0 failure in any run = NO. No promotion, champions.json untouched. The tool reads a
wave as counting on same_eval_tree_as_release OR tree_rule_ok ([[h2-record-tree-rule]]) and says in one sentence that
runs 1, 2 and run 3 were scored in trees that differ in h2's three eval/ files and in the main tree's router/, neither
of which a run executes. Which board's clean status flips between the runs (16, 15, 14) belongs to its noisy-board
table, after the rules are written.

**Why:** place-v2 decides promotion of placement and search versions; by program.md's Best rule the line's best must
have rows there before any later version can be compared.

**How a run goes (about 12 calls for the waves, 42 min; a repeat step about 25 calls):**
1. First call `uv run python scoreboard/tools/place_v2_tree_rule.py` (ok true), then
   `runs/referee/placement-v4-place-v2/step.json` = step N + the `date` of the first call; `rec.py check RUN` prints
   the 12 wave lists (plan_same must be true). Guards and any ruling go on the bead BEFORE wave 1.
2. One wave per call (timeout 600000): `rec.py pre RUN N && uv run python -m eval.place_suite RUN --source placer
   --commit c28ee7c --cmd "<placement-v4's command: --budget-s 300 --channel 1 --spread 2>" --manifest
   eval/suites/place-v2.json --jobs 4 --cpus 0-7,16-23 --boards <wave> > rN-wK.out 2>&1 && rec.py post RUN N`;
   wave 12's call also runs place_suite with no --boards, `post RUN summary`, `rec.py waves RUN`.
3. Add the run to CFG["runs"] in scoreboard/tools/place_v2_version_run.py; `... N` then `... N --check`, and
   `--check` of the earlier runs (an edit must move nothing in them).
4. bd note in its own call; the bead stays open until step 4.

**The main tree's router/ moved (run 3): my ruling, for the next version's runs too.** The builder edits router/place
for the next version in the same cycle, so `git diff a4ed702 HEAD -- router` prints files. A place_suite run does not
execute the main tree's router/: no module under eval/ imports router (the 4 router files in
runs/referee/h2-record/closure.json come from command strings, that tool over-includes), the placer runs in
eval.e2e.tree(<commit>) and the inner router in the pin's archive tree. The ruling (written on the bead before wave
1): the run counts from the main tree when the tree rule holds at every pre check, the placer's archive tree equals
the commit blob for blob (rec.py) and `runs/referee/placement-v4-place-v2/placed_sha.py RUN_A RUN_B` (hashes
placed.kicad_pcb only, reads no row) reads 35 of 35 equal to an earlier run BEFORE any score is read. The report tool
repeats it as a closing check for the runs in CFG["placed_ref"] (PLACED_RULE; tests in
scoreboard/tests/test_place_v2_version_run_placed.py). The placer is deterministic on place-v2 (r1 = r2 = r3), which
is what makes the check able to fail. A first run of a NEW version has no earlier run to equal: then (a) and (b)
carry it, or a worktree; say which on the bead.

**An order "launch through tools/gpu-run" for a place suite = foreground waves** (pcb-u85u, closed: the lead's own
decision, for place-v2 too): no job script can start eval.place_suite and cpu_wrap.py is never an entry point. Say it
on the bead before wave 1 as "for the lead to overrule", with "no job id exists". The run then ends inside the step,
so the step also writes the run report; the step after it reads no job.

Lessons:
- rec.py here loads the grid recorder as a module and overrides names (HERE, RUNS, waves, tree_checks, record):
  40 lines of change instead of a 350-line copy. A new run id (-r2b) goes into RUNS only (plan.json ignores it).
- Waves of 3 do not bound one board's worst case (300 + 300 s in any wave size). Each worker has its own physical
  cores (place_suite.cpu_groups), so wave size changes no board's cores.
- This bead's LOADED limit is 20 (not pcb-t27j's 21.4) and a gap sample counts only within 60 s of the wave's end;
  a sample can count for two waves.
- Take times from `date` or a stamp, never from memory of the last call.
- A backslash inside an f-string expression fails under Python 3.11: compute the value on its own line.
- Cost: run 3's step took about 60 calls and 2.3 dollars against the bead's limit of 45 calls: the two decisions
  (tree, launcher) and the report tool's edit with tests were the overrun, not the 12 waves. When a step's order
  cannot be carried out as worded, settle it in at most 5 calls from memory and the closed decision, then run.
- Do not run pytest in the same message as a wave (parallel calls would load the pinned cores); send only
  Edits/Writes/Reads beside a wave.
- Do not pipe tools/q through `tail`: it hides the exit line. Read report fields with jq or rg on the JSON
  (python -c is refused), or add them to the tool's printed line.
