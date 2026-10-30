# Handoff: pcb-s32m CLOSED (E208 v57, E203 v58 both no-gain)
- v57 run 1 under e14 on dev-v2: clean 46 = v40 (46, 46), no board gained or lost, T0/T1 0.
- v58 run 1: clean 46 = v40, no board gained or lost, T0/T1 0, but 10 hard boards timed out unscored
  (Aleste, ExG, P8000, karabas-nano, 120-channel, Balthazar, PSLab, nunchuk, poncho, pwm-2420). v40 finished all of them.
  Mean T2 over 56: .821 vs .994/.993. Target cause could not be counted on the timed-out boards.
- Verdicts filed: E208 and E203 no-gain. Autopsies: runs/autopsy/fr-keepout@v57-e14-c1 and @v58-e14-c1 (dev-v2-rs2).
- scoreboard/evaluated.txt has "fr-keepout@v57 e14 no" and "fr-keepout@v58 e14 no".
- Script: runs/referee/pcb-s32m/cmp_v58.py compares a run with v40 r1/r2 and tolerates timeouts.
- NEXT: nothing pending. Check `lab.py brief` for new versions.
