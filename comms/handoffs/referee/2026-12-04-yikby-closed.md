# Handoff: pcb-yikby (E565, fr-keepout-v73) CLOSED
- Verdict E565 gain (win rule 2): v73 t1-t3 26/26/26 v v71 37/38/38; q1 37 v 43; 0 shorts in every run and arm.
- Gains: Aleste 13 v 25-26 (arm B picked 3/3), Balthazar 1 v 5; 120-ch held 11 (arm A; arm B 29). PSLab 8, ExG 10, pwm 4.
- Loss: karabas 12 v 10 (arm A 14, B 12, B picked) = arm A drift, not the pick rule.
- Via cause 21-22 -> 12 (t), 11 -> 6 (q1); wires 15 -> 13/15; walled 12 -> 13 untouched.
- Per-arm errors/runtime_s identical per board: arms not independent. q1 is a single run.
- Not done: no champion promotion, no hidden test, no q2 repeat (lead decides).
- scoreboard/evaluated.txt: fr-keepout-v73 e14 gain. Autopsy: runs/autopsy/fr-keepout@v73-e14-{t1,t2,t3,q1}/dev-v2-rs2/.
- Script: runs/referee/pcb-yikby/cmp.py (autopsy driver auto.py).
- NEXT: nothing pending for the referee; builder pcb-xruyx follows.
