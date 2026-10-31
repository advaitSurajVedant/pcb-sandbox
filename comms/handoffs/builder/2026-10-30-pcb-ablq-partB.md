# Builder handoff: pcb-ablq (E257 step 2, part B) closed, NO-GO
Informational. Arm S on 5 boards after v40: kept once-counted mm 1319 -> 1321 (GO needs 1719). Opens 0 on all 5.
Tries 1137 (some tries are lane runs, not wires); accepted 12 (about 4 mm gained).
Rejections: no own copper within 3 mm of a lane end ~1103 (Control 1002), join blocked 13, not a simple 2-pin chain 12
(tiny-8088: all 10), same point 7, kept-not-up 4.
DRC vs v40: Control errors 8 -> 10 (new); the other four unchanged.
Lesson (the part that failed): joins. The free lane (part A, 809-1003 mm) lies away from the follower's own copper; a
straight/dogleg join of at most 3 mm on one layer almost never finds it. Long joins need a search or a via, which is
what E213/E256 could not do.
Code: scripts/e257_snap.py (copies, joins, accept, writes board), scripts/e257_report.py (table).
Output: runs/builder/e257/s1.md, s1_<board>.json, <board>_e257.kicad_pcb.
Not done: arm P (empty board) is the lead's call; no router/ change.
Logged: lab.py exp step E257. Task closed.
