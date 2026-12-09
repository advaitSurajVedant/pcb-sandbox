Goal: E612 (diagnose, 1 step, offline, no machine job). Is the E611 per-leg re-lay tool sound? Run it on control legs that already sit on one layer (no via). Read `python3 tools/lab.py exp show E612` first.

Step 0 (E608 job watch, 5 min): rerun the pose check for job e608-20261209-144740 and update runs/e608/pose_check.md. 18 of 21 rows show record sha None, so the MOVED gate can not fire there. Find where the record's layout for each record-clean board is stored (the layout files the record route used, not e599 rows) and fill the record sha for as many as you can. Report: SAME n, MOVED n, PENDING n, NO-RECORD n (of 21). If MOVED is 3 or more: tools/gpu-run --stop the job and write runs/e608/argv_diff.md. Report the job ETA from the times of its last 10 rows.

Step 1: with scripts/e611_legs.py, same stored v74 routed boards and same settings as E611 step 1 (maze, width 0.204 rounded up, hole clearance as E571), on P8000, tiny-8088 and srambo:
- pick legs (pin-to-pin pieces) that hold NO via, up to 40 per board (all if fewer), skip power nets;
- rip one leg at a time, re-lay it on its own layer, DRC-check, put the board back before the next leg;
- count per board: tried, found, blocked (by reason), DRC-pass, DRC-fail (by type).

Word (by letter, from the E612 check): TOOL-OK if found 80 pct or more and DRC-pass 80 pct or more of found on each of the 3 boards. TOOL-FAULT if found under 50 pct or DRC-pass under 50 pct on any board. MIXED otherwise. If TOOL-FAULT, name the fault you see (obstacle map, width, clearance, own copper counted as obstacle) with one example leg.

Output: runs/e612/step1.md (table + word on line 1), runs/e612/step1.json. Record the step: python3 tools/lab.py exp step E612 --note "<word and counts>".
Done when: word written with the per-board table; pose check updated.
Do not: change any router or the E608 job (except the MOVED stop); start a machine job; fix the tool in this step (only name the fault).
Budget: 1 builder step.
