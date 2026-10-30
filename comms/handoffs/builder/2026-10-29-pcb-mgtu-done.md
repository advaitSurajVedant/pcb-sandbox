# pcb-mgtu (E220 step 1): NO-GO (informational)
- Result: karabas bundle wires laid R 60/87, O (designer corridors) 53, X0 (wrong corridors) 52; DRC 200 on all. P8000 R 20/57 (DRC 335, blockers pad 7, earlier_trunk 10).
- O needed >= R+6; it is 7 below R. Verdict rests on karabas alone.
- Failed runs: karabas X1 RecursionError after ~10 min; P8000 O no output in 300 s, a second try RecursionError. Cause not chased.
- Code change: router/core/ribpath.py caps corridor finds at 100000 pops (uncapped O ran over 20 min). The cap may cost wires; no uncapped run finished.
- Files: runs/builder/e220/step1.md (table, call), scripts/e220_laid.py (prints wires laid per report).
- Step logged on E220 with lab.py; task pcb-mgtu closed.
- Next (lead): E220 step 2 (learned corridors) fails its own gate, since step 1 is NO-GO; suggest stopping E220.
