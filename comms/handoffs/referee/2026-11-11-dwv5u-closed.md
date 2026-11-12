# Handoff: pcb-dwv5u (E501, fr-keepout-v68) CLOSED
- Verdict E501 no-gain: 45 clean of 56 vs v63 46/46/46; lost srambo_1, gained none; no T0/T1 failures.
- Opens 110 vs v63 99-109 (free 6, via 33, wires 58, walled 13).
- Finisher (own finisher v2) ran on 18 boards: opens 145 -> 110 (Aleste 60->30, karabas 20->19, 120-channel 12->11, PSLab 10->9, mppt 1->0, pwm 5->4). On srambo_1 it found nothing (1->1), so that loss is the router's own passes (12% budget moved to the finisher).
- Load: 1.8 at launch, 16.9 at the check after the job ended (not logged per run).
- Autopsy: runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2. Scripts: runs/referee/pcb-dwv5u/cmp.py, fin.py.
- scoreboard/evaluated.txt: fr-keepout-v68 e14 no-gain. No scoreboard/reports/<id>.json written (one-run screen, no gain).
- NEXT: pcb-1kz3k (E508 mppt seeds) after the 18:50 launch window if a referee bead exists; nothing else pending for the referee.
