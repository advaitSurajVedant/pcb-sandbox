---
name: pin37-move
description: pcb-l0hq step 3 DONE 10-22: pin37 bar 19/35 (11/7/1) = pin34 e10 r1, no gained/lost, reopen (1) NOT met; l0hq open; NEXT step 4 champions.json pin move (lead says which entry)
metadata:
  type: project
---
Step 2a: runs/referee/pcb-l0hq/make_pin_spec.py writes pin_v37.json (sha 4c79fe8d): v37 cf3c429b, eval_commit
6be720d, 300 s, seed 0. RELEASES `pin37 c1d0aefe c1d0aefe docs/PCB_PROVISIONAL_CHAMPION.md`.
Step 2b: job e11-js5-pin37-r1-20261022-044720, rows runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/.
Step 3 (cycle 20261022-075719): read_pin37.py (frozen_step3.sha256) -> scoreboard/reports/e11-bar-place-v2-js5-pin37
.{md,json}: clean 19 vs 19, mean T2 .942332 vs .94898 (large .7668 vs .8088), errors 29 vs 35, same 16 unclean;
first-check opens all on wide nets: avr_frs, iCE40-IO, NavigationThing. DRC of 16 boards took 9 s.
Step 4 (not done): champions.json still has place-v2-rs inner_router = pin34 and no place-v2-rs2 entry; PROTOCOL
§11: a suite's pin = its champions entry's inner_router, else the default v21. Writer script = write_champion_v37.py
pattern; run scoreboard/tests after (a new champions block can break tests reading the live one).

**Why:** runs/ is git-ignored, so a pin file never has a commit; the RELEASES line names the commit its sources
live in. A docstring time written without `date` was wrong by 20 min (said ~08:35, clock 08:15): run `date` first.
**How to apply:** place-v2 placing candidates now compare with the pin37 bar (19/35, .942332), not pin34's.
Related: [[provisional-champions]], [[v39-screen-prep]].
