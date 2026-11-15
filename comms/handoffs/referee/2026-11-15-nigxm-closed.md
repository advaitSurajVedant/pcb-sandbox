# Handoff: pcb-nigxm (E538, fr-keepout-v71) CLOSED
- Verdict E538 gain (3 runs each v70 v v71, dev-v2-rs2, job e14-v71-r123-20261114-125525). Shorts 0, T0 ok, DRC no worse (Aleste T3 1 v 1), no clean board lost (kitspace, mppt, srambo_1, tiny-8088 clean 3/3).
- Aleste opens t1-3: 25/26/26 = 77 v v70 108 (gate <= 84 met). karabas 10/10/10 and P8000 2/2/2 unchanged.
- Autopsy (3 runs each) Aleste free 15 -> 0, via 75 -> 59, wires 18 -> 18; suite free 18 -> 3. Wires class (karabas 9, Aleste 6 per run) untouched.
- Item 7 bundle score (run 1, 7 boards, designer = runs/fixtures/<board>/raw.kicad_pcb, NOT the suite reference): Aleste .572 -> .573, P8000 .361 -> .359, others identical.
- NOT done: per-stage opens (after Freerouting v after finisher) and runtime per stage from PCB_STAGES snapshots; per-board edge-clearance DRC items; missing .kicad_pro check.
- scoreboard/evaluated.txt: fr-keepout-v71 e14 gain. No reports/<id>.json (screen).
- Scripts: runs/referee/pcb-nigxm/cmp.py, bund.py (bundles json bund_<v>_<board>.json).
- NEXT: nothing pending for the referee; lead decides on v71 as the base and the stage split if wanted.
