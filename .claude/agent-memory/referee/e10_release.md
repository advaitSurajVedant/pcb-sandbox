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

10-21 17:03 v34 r1 exit 0 (rows copied to runs/eval/fr-keepout@v34-e10-r1/dev-v2-rs2, worktree removed).
PUBLISHED (c20261021-170359): e10-bar-dev-v2-v34.{md,json} + e10-table-dev-v2-v34-r1; clean 42/56 (25/10/7), T0 0,
T1 0, mean T2 .983057; lost vs e9 every-run 43: NunchukRF, poncho (wide-net open), wavegen (no wide net). Tool
scoreboard/tools/e10_tables.py (imports e9_tables; --e9 DIRS gives the lost list). IDENTITY LESSON: the e10 guard
FAILS on 6be720d5 itself (RELEASES has no e10 line there) -> e10_tables checks content == e10 on the run tree + guard
ok on the main working files. A guard that wants the record line can't pass the approval commit: say so at launch.
js-v5 job e10-js5-r1-20261021-171303 (launch.json has the read command; 25/35 rows at 17:49, ~0.7 rows/min).
e10_js5/open_nets.py = place twin (placed.kicad_pcb rules); e9 sides = joint-search-v5-place-v2-rs-e9-pin34-r{1,2,3}.
Waiting: a background waiter script (run_in_background) is allowed, a foreground wait is not.
NEXT: read it (+ --e9 the 3 runs), place bar e10-bar-place-v2-js5, close pcb-u6kj.
