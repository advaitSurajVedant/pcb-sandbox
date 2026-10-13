---
name: placement-v6-composed-ruling
description: pcb-c1ii (placement-v6 on place-v2 against placement-v4) - item 0 ruling done and the two tools built, tested on made-up folders and frozen by hash 2026-10-12; what was fixed before any score, what waits for ROUTES OPEN, and the shape to reuse for a version that changes few boards
metadata:
  type: project
---

pcb-c1ii scores placement-v6 (38c2535 = placement-v4's command + --copper-contact) against the line's best
placement-v4 on place-v2 under e7. The bead stays OPEN. Done so far (2026-10-12):
- Item 0, the RULING (20:28): runs/referee/pcb-c1ii/ruling.md; the lead did not overrule it and added CONDITION A
  (project files .kicad_pro / .kicad_dru beside the placed board are hashed too) and CONDITION B (drift check first;
  a companion miss = no Gain-rule number, the 3 full runs alone give the word): runs/lead/review-201109/note-ruling.md.
- The TOOLS HALF of step 1 (20:59, handoff comms/handoffs/referee/2026-10-12-pcb-c1ii-tools.md, note
  runs/referee/pcb-c1ii/note-tools-done.md): scoreboard/tools/placed_check.py (sha256 2899da54...) and
  scoreboard/tools/gain_composed_e7.py (sha256 f9f6005c...), tests 23 + 43 pass. FROZEN: a change after a
  placement-v6 row exists is named in the report with reason and both hashes.

Waits for the lead's note that starts ROUTES OPEN (after pcb-n4o3's run 3) and for its word on the note's points
a to j (d: rule 2 on changed boards only; e: a fall beyond the bound is final, only rule 3 loses it; g: no
companion = word given, drift.witnessed false; a: stored router copy of project files must equal place/; c:
placed.kicad_prl is outside condition A). Read the next REVIEW before the passes.

The ruling: placement-v4's stored rows stand as placement-v6's rows on every board whose placed board passes MY
check (the builder's 33 of 35 / 34 of 34 is a prediction only). Composed run i = placement-v4's run i rows + fresh
rows of the changed boards, routed in their WHOLE plan waves (run ids placement-v6-place-v2-e7-c1..c3); companions
are never the version's rows; guard on fresh rows only; no 4th route; more than 9 changed boards = full runs;
place-v1 guard carried with no route when 34 of 34 stand.

**Why:** identical placed bytes into the same pinned router give one distribution, so fresh rows on unchanged boards
add only noise, and that noise is not neutral: a flip board can read "becomes clean" (rule 2) or a stray short "a new
T1 failure" (line_gain no). program.md has no sentence on carrying rows, so the reading is mine and said so.

**How to apply:**
- Still to build, in the passes step: the pass runner (calls eval.place_suite.place() with the placer from
  eval.e2e.tree("38c2535"); writes <pass>/<suite>/<board>/place/... and place_status.json with place()'s status:
  the check exits 2 without it) and, in step 2, the report generator. Then: placed_check.py --manifest ... --pass
  A=.. --pass B=.. --stored x3 --out ..; the verdict's RULES text + config; `gain_composed_e7.py CONFIG --rules`
  before any fresh row; waves; `gain_composed_e7.py CONFIG` then `--check`.
- gain_composed_e7.py is the general place-suite verdict tool now (pcb-9hh6's first half): config names the suite,
  the comparison side (kind line_best or bar), the candidate's runs; "check": null = FULL mode (3 full runs, own
  floor). Use it for the search's verdict on place-v2 too (pcb-n4o3) instead of copying gain_place_v2_e7.py; look
  at the bar file's board keys on a made-up copy first.
- For any later version that changes few boards: the same ruling shape, and name in the ruling what would make the
  chosen way fail (here the drift check) with its consequence, before a score exists.
- Lessons of the tools step (38 calls, about 3.3 dollars): read the lead's note for its named test cases first and
  give each one a test of that name; gain() over all boards counts a standing flip board as "lost", so a composed
  rule 2 needs `only=changed`; a guard over composed rows calls a standing row's own short "new", so the guard gets
  the fresh rows only (both traps are shown inside the tests); a "no number" case needs a grep of stdout AND the
  written file plus a control that prints them; keep banned tokens out of the out file's name (tmp paths and file
  names land in the output); dict(a, **b) fails on tuple keys, use {**a, **b}.
- Facts: place_suite has --boards; place() returns status, wall_s, placed; a stored board folder's
  placed.kicad_pcb equals its place/placed.kicad_pcb; placement-v4's placer takes at most 3 s a board on place-v2;
  the plan's waves are in runs/referee/placement-v4-place-v2/plan.json; a place_suite call with no --boards would
  route every board without a row, so a composed run never gets the summary call.
- No placer pass beside a live scoring or hidden-test job, even pinned: it loads a machine whose rows are timed.
