---
name: e10-release
description: pcb-u6kj e10 = 600 s on dev-v2 + designers' wide widths (eval/wide.py, rs2 suites); REQUEST FILED 10-20 step 3, waits for eval/VERSION e10; wildcard lesson, NEXT
metadata:
  type: project
---
pcb-u6kj (owner's answers (a) and (c) of 2026-10-20 15:02). Steps 1-3 DONE; request comms/rfc/2026-10-20-e10-release.md
status open, lead task pcb-9k9l. Task stays in_progress: "waits for eval/VERSION = e10".

Staged: eval/wide.py (generator over the frozen e9 rs files + raw designer board), suites
eval/suites/rs/dev-v2-rs2 (manifest "budget" 600) and place-v2-rs2; run_suite.budget_of (rs manifest's own budget
first); metrics.EVALUATOR "e10" (e9 precedent: label staged before VERSION bump); test_wide.py; test_p1_release
E10_FILES + rs2 manifests + RS_FILES 1096. Any wide.py edit -> refreeze --replace (manifest pins its sha) -> re-pin
(git hash-object of wide.py, test_wide.py, both rs2 manifests) -> rebuild runs/referee/pcb-u6kj/build + same3.py.

Facts: 192 nets/21 boards dev-v2 (2 skipped: Aleste /Periphery/DSR*, /Periphery/DTR*), 134/10 place-v2.
Width reaches the router only through .kicad_pro classes (DSN export); the scorer only through .kicad_dru
(net-class width alone is not DRC-checked) -> write both. place-v2 manifest has no "budget" dict (pin budget_s).
Checks: 1 = 31/31 (check1.json), 2 PASS (control-step3-c2.json), eval 457, scoreboard green.

KEY LESSON: KiCad DRC expressions: a string LITERAL holding * or ? is a WILDCARD pattern, and string == is
case-insensitive (libeval VALUE::EqualTo; only the literal is a pattern). wide.kicad_eq / wide.spill model it.
Designers do put * in net names (Aleste, avr_frs_shield, Driverino). .kicad_pro patterns are safe (widths.pattern_for
escapes). e9's frozen class-width rules use the same == form (latent, out of e10 scope, one risk line in the request).

Step-2 tooling: control.py --checks c1|c2 --tag X --only ids --tags e9|e10 (one half a process for a huge board);
batches.py --rows files -> check1.json (overwrites: cp first). Timing: Aleste e10 half 207 s; eval tests 391 s.
NEXT after the owner's bump: RELEASES 3 lines (in the request), e10 tree guard, v34 dev-v2-rs2 run via tools/gpu-run
(bare), then js-v5 on place-v2-rs2 (handoff 2026-10-20-pcb-u6kj-step3.md).
