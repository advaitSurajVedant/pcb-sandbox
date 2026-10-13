task: pcb-c1ii ([placement] score placement-v6 on place-v2 against placement-v4; place-v1 guards)
  status: OPEN; item 0 (RULING) done; the TOOLS HALF of step 1 DONE (note TOOLS DONE on the bead); passes A and B,
  the changed list and step 2 wait for the lead's note that starts ROUTES OPEN (after pcb-n4o3's run 3)
  cycle 20261012-203724-c1
  (pcb-h8bb stays IN PROGRESS, untouched: its job's exit_code was missing at 20:45:12, read once, not polled; no
  row, record or run folder of that job opened.)
did (no placer pass, no route, no DRC, no eval/ edit, no placement-v6 file opened; about 38 calls against 40):
- scoreboard/tools/placed_check.py (sha256 2899da54...16d4c1): STANDS or CHANGED per board from hashes only, with
  the lead's condition A (project files .kicad_pro / .kicad_dru); a missing input = exit 2; the changed list is
  written once with its sha256; --check.
- scoreboard/tools/gain_composed_e7.py (sha256 f9f6005c...50d9db): the composed verdict with both sides as
  arguments (a config file); condition B (the drift check first; a companion miss = the drift table, no Gain-rule
  number, exit 3); rule 2 on the changed boards only; the guard on fresh rows only; "check": null = FULL mode (the
  reading of 3 full runs, own floor) = the first half of pcb-9hh6.
- Tests: scoreboard/tests/test_placed_check.py 23 of 23, scoreboard/tests/test_gain_composed_e7.py 43 of 43; the
  lead's 9 cases each have a named test (the list is in the note). scoreboard/tests whole: 422 passed, 1 skipped.
- Note on the bead: runs/referee/pcb-c1ii/note-tools-done.md (hashes, the 9 cases, load before 1.32 / after 1.61,
  ten points a to j that the ruling does not spell out, each for the lead to overrule before ROUTES OPEN).
results: none (no board placed, routed or scored; no number about placement-v6).
FOR THE LEAD (the note's points; the ones that can change a word):
- d: rule 2 is read on the changed boards only (gain() over all boards would count each standing flip board as lost).
- e: a fall beyond the bound is final and only rule 3 loses it; no "not decided" branch as in gain_place_v2_e7.py.
- g: no companion (changed boards fill their waves) = the word is given, drift.witnessed false. Say if that should
  mean no composed word.
- a: the stored router copy of each project file must equal its place/ file, else CHANGED; not yet run on the real
  stored folders.
- c: placed.kicad_prl beside the placed boards is outside condition A (not in eval.e2e.PROJECT_EXTS).
next:
 1. pcb-h8bb step 2 (the verdict) when runs/jobs/fr-keepout-v23-e7-job1-20261012-193309/exit_code reads 0 (about
    22:07): comms/handoffs/referee/2026-10-12-pcb-h8bb-launch.md, steps 2 to 6 (build verdict_v23_e7.py on made-up
    rows before a real row is opened). Any other value: no verdict, report the log. Do not launch pcb-n4o3's run 2
    in the cycle of the verdict (the builder's one route comes first).
 2. Then pcb-n4o3 runs 2 and 3 (two steps a run), pcb-sy38, the search's verdict.
 3. pcb-c1ii after ROUTES OPEN: (i) the pass runner (a script under runs/referee/pcb-c1ii/ that calls
    eval.place_suite.place() with the placer from eval.e2e.tree("38c2535") and writes
    <pass>/<suite>/<board>/place/... + place_status.json), passes A and B on 35 + 34 boards with no live job;
    (ii) placed_check.py on the real folders, the changed list and its sha256 on the bead; (iii) the verdict's
    RULES text + config, `--rules` before any fresh row; (iv) step 2: the waves, `gain_composed_e7.py CONFIG`,
    the report generator (not built), the noise file's line_best block on a yes.
 4. If the job still runs at the next step: pcb-kjca (the lead's order).
open:
- The pass runner and the report generator are not built. The check has not run on a real folder.
- The one skipped test of scoreboard/tests is not named here (not in the two new files).
