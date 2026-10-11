task: pcb-cld (place-v1 noise floor and bar under p1)   status: PARTIAL, step 1 of 3 done, bead stays in progress
cycle: 20261010-191749-c1. Nothing published, no row compared with a bar, nothing under eval/ or scoreboard/ changed.
did
- Item 0 at 19:28:55: load .52; `git diff --stat c7abc45 HEAD -- eval/` = RELEASES line only; `git status --short eval/ router/` empty; HEAD 50b53a4.
- grid-place-v1-p1-aa1: COMPLETE, 34 rows, 9 foreground calls (19:30:28 to 20:03), none cut, no re-run, whole-suite call scored_now 0.
- grid-place-v1-p1-aa2: 24 of 34 rows (waves 1 to 6, 20:03:47 to 20:27); wave 6 began at 20:23:53, 2 s inside the time rule.
- NOT STARTED: grid-place-v1-p1-aa3, placement-v4 aa2 / aa3, the reference run.
- Wrote the wave recorder runs/referee/place-v1-p1-aa/rec.py (tree check, load, time rule, wave rows) and the playbook draft
  playbooks/_inbox/run-place-suite-waves.md (lint ok).
results (rows are Referee rows under p1; the run-to-run comparison is my reading of wave outputs, not a published floor)
- aa1 (runs/eval/grid-place-v1-p1-aa1/place-v1/summary.json): mean T2 .722338; P0 fails 8 = the grid found no fit (AVR-ISP_level-shifter,
  Arduino_Lipo, AzizLight, E202VAR, boards_shift-register-demo-v2, boatcontrol, cat-trainer, led_array_atmega8: T2 0 and a T0 failure
  by the bead's rule); T2 = 1 on 12; clean 8; T1 above 0 on 2; censored 0, router failed 0, scorer errors 0; router 2899 s in sum.
- Both metas: scorer p1, source grid, manifest 90f48f35, pin f5d8428 / eval cce1b7c / 300 s / seed 0, jobs 4, CPUs 0-7,16-23.
- aa1 against aa2 on the 24 boards both have: T2 differs on 3 (1-Wire-Wing .8958 / .9167, 74Logic .7946 / .7991, Biscay .9113 / .9064),
  clean flags equal on 24, the same 5 P0 failures.
- LOAD: aa1 .58 to 2.56 before every wave (highest in a row 4.32). aa2: 1-minute load 16.4 at the end of wave 3 (not my run; reading at
  20:16:42: 2 of 32 cores busy, pinned cores 8% busy, so the burst was over; cause not visible from the sandbox), 13.8 before wave 4,
  6.18 before wave 5. MARKED by the rule: wave 4 (Open-Source-Power-Supply, PSU-5V-6V-Dual9V, PWRmeter, Phased-Array) and wave 5
  (QRPCard, RX5808, SynthDrumTrigger, Teensy-3.5): T2 equals aa1's on all 8. Biscay (wave 3) ended at load 16.4.
- FOR THE LEAD: a grid run takes 34 min, not 18 (one board per wave runs to about 260 s). Left: aa2 11 min, aa3 34 min, placement-v4
  2 x 19 min = 83 min of routing = two more routing steps; the publish fits step 3 only if its last row lands before minute 60; no reference run.
files: runs/referee/place-v1-p1-aa/{rec.py,step.json,loads.jsonl,readings.jsonl,*.record.json}; runs/eval/grid-place-v1-p1-aa{1,2}/; the playbook draft
next (step 2): follow playbooks/_inbox/run-place-suite-waves.md (item 0, new step.json, one wave per call). Order: aa2 waves 7, 8, 9 (9 chained
  with the no --boards call and `post RUN summary`), aa3 waves 1 to 9, then placement-v4 aa2 with pcb-k9f's item 1 command.
