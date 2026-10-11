task: pcb-cld (place-v1 noise floor and bar under p1)   status: PARTIAL, step 2 of 3 done, bead stays in progress
cycle: 20261010-203648-c1. Nothing published, no row compared with a bar, nothing under eval/ or scoreboard/ changed.
did
- Item 0 at 21:28:47: load 1.43; `git diff --stat c7abc45 HEAD -- eval/` = RELEASES line only; `git status --short eval/ router/` empty; HEAD 087d468.
- grid-place-v1-p1-aa2: COMPLETE (waves 7, 8, 9 and the whole-suite call, scored_now 0), 34 rows.
- grid-place-v1-p1-aa3: COMPLETE, 34 rows, 9 foreground calls (minute 9.7 to 42.4), none cut, no re-run, whole-suite call scored_now 0.
- placement-v4-place-v1-p1-aa2: 28 of 34 rows (waves 1 to 7, none cut). The last routing call began 22:23:44, 54 min 57 s after item 0.
- NOT STARTED: placement-v4 aa2 waves 8 and 9 and its whole-suite call, placement-v4 aa3, the publish.
- Playbook draft run-place-suite-waves: this use recorded (1 ok), bullet 7 edited (the placer form has run), bullet 14 added (lint ok).
one stop, nothing routed by it (FOR THE LEAD TO OVERRULE)
- The recorder's first call for placement-v4 aa2 (minute 42.6) exited 1 on its placer check: `git diff --stat c28ee7c HEAD -- router/place`
  shows router/place/placer.py 65+ / 11- (builder, 087d468, this cycle). Registered version is still 4 with the same command; the bead's
  item 0 conditions all held.
- place_suite runs a placer from a git archive of --commit (eval/place_suite.py lines 223-224, eval.e2e.tree; runs/eval/_trees/c28ee7c71ad1),
  not from HEAD, so the HEAD diff was a proxy. I replaced that stop in the recorder (scratch under runs/) by the direct check: the 6 files of
  router/place in that tree hash to the blobs of c28ee7c (all 6 equal, checked before every wave; the HEAD diff is still written to the record).
- By the commit the 28 rows are placement-v4's. If HEAD equal to the commit is to be a condition, say so and they are set aside.
results (rows are Referee rows under p1; the run-to-run lines are my reading of stored rows, not a published floor)
- aa2 (summary.json): mean T2 .722505, P0 fails 8, T2 = 1 on 12, clean 8, T1 above 0 on 2, censored 0, scorer errors 0, router 2864 s.
- aa3 (summary.json): mean T2 .722275, P0 fails 8 (the same 8 boards as aa1 and aa2), T2 = 1 on 12, clean 8, T1 above 0 on 2, censored 0,
  scorer errors 0, router 2888 s, highest load in a row 5.26. (aa1: .722338.)
- Grid, 3 runs, 34 boards: T2 differs on 6 (1-Wire-Wing .8958 / .9167 / .8958; 74Logic .7946 / .7991 / .7969; Amiga-A1012 .9381 / .9381 / .9485;
  Biscay .9113 / .9064 / .9113; one-shift-register .6667 / .6364 / .6364; two-daisy-chained .9062 / .9219 / .9219); clean flips 0; T1 above 0
  on the same 2 boards in each run (Amiga-A1012, RX5808).
- placement-v4 run 1 against aa2 on the 28 boards both have: T2 equal on 28, clean flags equal on 28 (among them 1-Wire-Wing .9792,
  74Logic .9978, RX5808 .9898, a123 .9938, cat-trainer .9403). motor and rgb-led are in waves 8 and 9.
- LOAD before each wave: grid aa2 1.21 1.19 1.39; grid aa3 2.08 1.31 1.31 1.21 .89 3.54 1.61 1.14 1.31; placement-v4 aa2 .66 1.27 2.83 1.41
  1.84 2.41 1.92. Highest on any line of the step 3.85. No wave marked, no reading call.
files: runs/referee/place-v1-p1-aa/{rec.py,diffs.py,step.json,loads.jsonl,*.record.json}; runs/eval/grid-place-v1-p1-aa{1,2,3}/;
  runs/eval/placement-v4-place-v1-p1-aa2/; playbooks/_inbox/run-place-suite-waves.md
next (step 3): item 0 and a new step.json; placement-v4 aa2 waves 8 and 9 (9 chained with the whole-suite call and `post RUN summary`;
  about 5 min, motor runs to about 258 s); placement-v4 aa3 waves 1 to 9 (19 min); `diffs.py` for the reading; then the publish by
  playbooks/active/publish-noise-floor-and-bar.md with the bead's rules (noise file, bar, report pair, and the T1 table for Amiga-A1012 and
  RX5808 from routed_drc.json and p0_drc.json in each grid run) if the last row lands before minute 60.
