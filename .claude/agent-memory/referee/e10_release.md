---
name: e10-release
description: pcb-u6kj e10 = 600 s on dev-v2 + designers' wide widths (eval/wide.py, rs2 suites); staging facts, checks, wildcard-spill finding, NEXT
metadata:
  type: project
---
pcb-u6kj (owner's answers (a) and (c) of 2026-10-20 15:02). Step 1 DONE (staged), step 2 DONE 10-20 c20261020-152723-c1.

Staged: eval/wide.py (generator over the frozen e9 rs files + raw designer board), suites
eval/suites/rs/dev-v2-rs2 (manifest "budget" 600) and place-v2-rs2; run_suite.budget_of (rs manifest's own budget
first); metrics.EVALUATOR "e10" (e9 precedent: label staged before VERSION bump); test_wide.py; test_p1_release
E10_FILES + rs2 manifests + RS_FILES 1096. Any wide.py edit -> refreeze --replace (manifest pins its sha) -> re-pin.

Facts: narrowest-piece rule gives 194 nets/21 boards dev-v2, 134/10 place-v2; neck exemption changed 0 nets.
Width reaches the router only through .kicad_pro classes (DSN export); the scorer only through .kicad_dru
(net-class width alone is not DRC-checked) -> write both. place-v2 manifest has no "budget" dict (pin budget_s).
Check 2 PASS. Check 1: 30/31 pass; Aleste FAILS (track_width 0->17).

KEY LESSON: KiCad DRC expressions: a string literal holding * or ? is a WILDCARD pattern, and string == is
case-insensitive. `A.NetName == '/Periphery/DSR*'` also hits '/Periphery/DSR'. Designers do put * in net names
(Aleste, avr_frs_shield, Driverino). .kicad_pro patterns are safe (widths.pattern_for escapes). e9's frozen width
rules use the same == form (latent, unchecked).

Step-2 tooling: control.py --checks c1 --tag X --only ids (rows-X.jsonl); --tags e9 / e10 = one half a process for a
huge board; batches.py --rows files -> check1.json; tw.py (KiCad items of a type), wild.py (spill finder).
Timing: designer-copper scoring ~5 min a pass on 668 pads; Aleste 2210 pads only 3.5 min. 23 boards at --jobs 12
took >10 min (badge2016 11 min) -> run_in_background, then ONE blocking wait.py call (not sleep loops).
NEXT = handoff comms/handoffs/referee/2026-10-20-pcb-u6kj-step2.md (lead rules fix-vs-split first).
