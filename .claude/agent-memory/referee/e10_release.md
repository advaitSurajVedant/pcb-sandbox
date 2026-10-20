---
name: e10-release
description: pcb-u6kj e10 = 600 s on dev-v2 + designers' wide widths (eval/wide.py, rs2 suites); staging facts, checks, NEXT
metadata:
  type: project
---
pcb-u6kj (owner's answers (a) and (c) of 2026-10-20 15:02). Step 1 DONE 10-20 (c20261020-150241-c1).

Staged: eval/wide.py (generator over the frozen e9 rs files + raw designer board), suites
eval/suites/rs/dev-v2-rs2 (manifest "budget" 600) and place-v2-rs2; run_suite.budget_of (rs manifest's own budget
first); metrics.EVALUATOR "e10" (e9 precedent: label staged before VERSION bump); test_wide.py; test_p1_release
E10_FILES + rs2 manifests + RS_FILES 1096. Any wide.py edit -> refreeze --replace (manifest pins its sha) -> re-pin.

Facts: narrowest-piece rule gives 194 nets/21 boards dev-v2, 134/10 place-v2; neck exemption changed 0 nets.
Width reaches the router only through .kicad_pro classes (DSN export); the scorer only through .kicad_dru
(net-class width alone is not DRC-checked) -> write both. place-v2 manifest has no "budget" dict (pin budget_s).
Check 2 PASS. Check 1 (designer copper e9 vs e10 on 31 boards) = runs/referee/pcb-u6kj/control.py.

Lessons: a wait loop on a summary file a trial run already wrote returns at once -> delete trial outputs first;
ThreadPoolExecutor.map yields in order, so a slow first board hides progress.
NEXT = handoff comms/handoffs/referee/2026-10-20-pcb-u6kj-step1.md "Next" (read check 1, full tests, request).
