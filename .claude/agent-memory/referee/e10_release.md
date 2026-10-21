---
name: e10-release
description: pcb-u6kj e10 = 600 s on dev-v2 + designers' wide widths (eval/wide.py, rs2 suites); RECORDED 10-21 (RELEASES 3 lines at 6be720d5, e10 tree guard); v34 r1 job; wildcard lesson
metadata:
  type: project
---
pcb-u6kj (owner's answers (a) and (c) of 2026-10-20 15:02). Owner set eval/VERSION = e10 in 6be720d5 (10-20 18:25).
10-21 step: eval/RELEASES lines e10, dev-v2-rs2, place-v2-rs2 = 6be720d5 twice + the request. Guard
scoreboard/tools/e10_tree_rule.py (one form, 1552 files, content sha e3145d21; imports tree_map/_diff from e9's) +
scoreboard/tests/test_e10_tree_rule.py; e9's live test skips once e10 is the newest eN line (e8's pattern).
Job plan runs/referee/pcb-u6kj/e10_v34/make_plan.py plan|gate: release_commit = 6be720d5 itself (gate checks
CONTENT equal there, RELEASES line only on the working files; the worktree job never reads RELEASES).
PROTOCOL.md has NO e10 section: noted on pcb-nc4l to add it with the next release.

Staged code: eval/wide.py, suites eval/suites/rs/dev-v2-rs2 (manifest "budget" 600) and place-v2-rs2;
run_suite.budget_of (rs manifest's own budget first); metrics.EVALUATOR "e10"; test_p1_release E10_FILES.
Facts: 192 nets/21 boards dev-v2 (2 skipped: Aleste /Periphery/DSR*, /Periphery/DTR*), 134/10 place-v2.
Width reaches the router only through .kicad_pro classes (DSN export); the scorer only through .kicad_dru
(net-class width alone is not DRC-checked) -> write both. place-v2 manifest has no "budget" dict (pin budget_s).

KEY LESSON: KiCad DRC expressions: a string LITERAL holding * or ? is a WILDCARD pattern, and string == is
case-insensitive (libeval VALUE::EqualTo; only the literal is a pattern). wide.kicad_eq / wide.spill model it.
e9's frozen class-width rules use the same == form (latent, out of e10 scope).

Progress check: board folders under runs/wt/e10-v34-r1/runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2/ (out.log stays
empty; runs/suites/ there holds inputs only). 10-21 16:40: 35 of 56 started.
NEXT: read v34 r1 (record runs/referee/pcb-u6kj/e10_v34/record.json) -> publish + bar rows; then js-v5 on
place-v2-rs2 (one Referee job at a time); v34 runs 2-3 only when a router version screens.
