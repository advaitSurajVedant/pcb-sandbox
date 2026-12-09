# Handoff pcb-mxi4j (closed) (c1)
- E605 P1 done, offline, own numbers: word PLANE-WIRE. Report runs/e605/inner2.md, script scripts/e605_inner2.py (run with /usr/bin/python3).
  - 11 of 12 ExG chip-side nets have 8-24 mm of track on Inner2 (157.8 mm total); designer 0 vias, F.Cu only.
  - Autopsy misses it: tools/autopsy.py:1123 _signal_mm matches names; ours In1/In2, designer Inner1/Inner2 -> 0.0.
  - Caveat: In2 = Inner2 is by name only (pcbnew shows ours as Inner2 too).
- RFC written: comms/rfc/2026-12-08-autopsy-plane-layer-names.md (tools/ is human-owned).
- E605 is over budget (3 of 2): lead decides stop with lesson or extend.
- pcb-ug53c (E601 table) stays in progress: job e601-20261208-162236 still running at 19:43, ETA ~22:30. Table rows = boards x 3, first line Driverino clean in how many of 3.
- E604 launcher (pcb-h93uo) not started; launch only after the E601 job ends.
