# Handoff: pcb-zikvz (E560, fr-keepout-v72) CLOSED
- Verdict E560 no-gain (v72 = v71 + via cost 25). Prereg GAIN fails: karabas 12 x3 v 10 (real), 120-ch 28 v 11, PSLab 12 v 9, pwm 6 v 4 (q1). Gains: Aleste 14/14/13 v 25/26/26, P8000 1 v 2, Balthazar 1 v 5. 0 shorts. q1 opens 63 v 43.
- 120-ch +17: via cause 6 -> 19, free 2 -> 7, wires 3 -> 2.
- Balthazar courtyards_overlap: 4 in the scored row in v71 and v72 alike (not new).
- Bundle score q1 .322 -> .409; Balthazar vias 59 -> 107 (designer 723).
- q2 repeat NOT run (single runs; would only feed E563 labels).
- scoreboard/evaluated.txt: fr-keepout-v72 e14 no-gain. Autopsy: runs/autopsy/fr-keepout@v72-e14-q1/dev-v2-rs2/. Scripts: runs/referee/pcb-zikvz/cmpq.py, cmpb.py.
- NEXT: nothing pending for the referee; v71 stays base.
