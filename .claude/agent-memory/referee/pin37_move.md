---
name: pin37-move
description: pcb-l0hq CLOSED 10-22: champions.json suites.place-v2-rs2 = js-v5 under pin37 (19/35, .942332, e11, 1 run); place-v2-rs keeps pin34 (e9 record)
metadata:
  type: project
---
Step 2a: runs/referee/pcb-l0hq/make_pin_spec.py writes pin_v37.json (sha 4c79fe8d): v37 cf3c429b, eval_commit
6be720d, 300 s, seed 0. RELEASES `pin37 c1d0aefe c1d0aefe docs/PCB_PROVISIONAL_CHAMPION.md`.
Step 2b: job e11-js5-pin37-r1-20261022-044720, rows runs/eval/joint-search-v5-place-v2-rs2-e11-pin37-r1/.
Step 3: read_pin37.py -> scoreboard/reports/e11-bar-place-v2-js5-pin37.{md,json}: clean 19 vs 19, same 16 unclean.
Step 4 (cycle 20261022-142800-c1): write_champion_place_pin37.py added suites.place-v2-rs2 (inner_router = pin_v37.json
exactly, replaced_pin_bar = pin34 e10 r1, confirmed_champion grid packing copied); test in scoreboard/tests/test_pin_v37.py.

**Why:** runs/ is git-ignored, so a pin file never has a commit; the RELEASES line names the commit its sources
live in. A docstring time written without `date` was wrong by 20 min: run `date` first.
**How to apply:** place-v2 placing candidates compare with suites.place-v2-rs2 (pin37 bar 19/35, .942332), and pass
--pin-spec runs/referee/pcb-l0hq/pin_v37.json. A new champions entry = a writer script checking every other key equal
to HEAD. Related: [[provisional-champions]], [[v39-screen-prep]].
