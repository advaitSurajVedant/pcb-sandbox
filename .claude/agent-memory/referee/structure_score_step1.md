---
name: structure-score-step1
description: pcb-nc4l structure score: tool scoreboard/tools/structure_score.py (out of eval/ until the release after e10); designers' raw boards need a KiCad resave; step 2 check answered NO; stage = rebuilt first-pass board
metadata:
  type: project
---
pcb-nc4l step 1 done 10-21 (v34 e9 r1); step 2 done 10-21 c153651: all six e9 runs in runs/referee/pcb-nc4l/s2/,
check = scoreboard/reports/structure-check-e9.md: NO (D -0.025, p 0.59, equal weights). Tool VERSION 2 (split = gap
under w+2c, the lead's ruling; designer splits 419 -> 208 of 481).
Tool lives under scoreboard/ until step 3's release (the e10 tree guard fails on extra eval/ files).

KEY LESSONS:
- connectivity.raw_board files are OLD KiCad formats ("module" parts): read KiCad 9.0.8's resave (cache designer_k9).
- "Before the finishing pass" on stored v34 runs = fr-work/board.ses imported onto fr-work/board.kicad_pcb with
  eval.kicad_py "import-ses" (exact rebuild, 0.3-2.8 s a board; every board run has the session). fr-work/board.kicad_pcb
  is the input copy, NOT a routed stage. place rows: <b>/fr-work, rows.jsonl, <b>/place/input.kicad_pcb (--shape place).
- eval.layout.numbers(tree, c, 1) reproduces stored detail.layout exactly except on boards with scorer-deleted copper.
- Clean status almost never flips between runs (1 of 27), so 3 runs add little to a clean-rate check.
Step 3 PREP done 10-21 c160345 (scoreboard only): score/freeze_record/record_of/block in the tool, 26 tests,
selfcheck 56/56 + 35/35 exact; plan + PROTOCOL drafts in runs/referee/pcb-nc4l/s3/ (runs/ is git-ignored).
- rs_cases.OVERLAY is REQUIRED per board: a new beside-file needs new suites (rs3 = rs2 + input.structure.json),
  never an edit of rs2; also e2e.CARRY_EXTS. The row block must never raise (an exception in tiers() = error row).
Owner answered (a) 10-21 16:17: VERSION 3 (958e275a) = open spaces, wasted, via spots per connection drawn.
10-21 c190712 REPEAT CHECK: runs/referee/pcb-nc4l/check_e10.py IMPORTS check_stage (rules unchanged, sha e6b306f0) and
only swaps inputs (e10 runs, V3, suite after "-e10-"); self-check e9 273 + e10 91; outputs in pcb-nc4l/e10/.
V3 records keep raw layout numbers in version.detail.raw (compare stored rows against raw, never the per-connection).
RESULT: NO (second no), D -0.0345 p 0.589; report scoreboard/reports/structure-check-e10.md (+5-line owner note).
Self-check 252/273 e9, 84/91 e10 (the 7 = deleted-copper boards). Whole step took 41 s of compute.
NEXT: step 3 = release with the score SHOWN ONLY (counts False), after the lead's measuring recount; no weight fitting.
