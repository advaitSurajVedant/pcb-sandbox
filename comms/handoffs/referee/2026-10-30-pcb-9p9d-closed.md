# Handoff: pcb-9p9d CLOSED (E233 via-spot-v1 no-gain)
- Run via-spot@v1-e14-c1 on dev-v2-rs2, 56 boards, all ok: clean 46 = v40 (46, 46), no board gained or lost, T0/T1 0.
- Mean T2 .9907 vs .9938/.9928. Total opens 235 vs v40 175; via-cause 113 vs 62 (target 136 -> <=90 missed, rose).
- PSLab 28 -> 67, 120-channel 25 -> 37, Aleste 61 -> 66. Cause: stage gets 40% of budget, v40 60%.
- Verdict E233 no-gain filed; autopsy runs/autopsy/via-spot@v1-e14-c1/dev-v2-rs2; evaluated.txt has "via-spot@v1 e14 no".
- Scripts: runs/referee/pcb-9p9d/cmp.py (clean compare), ap.py (autopsy totals vs v40 c1).
- NEXT: pcb-41i0 (E231 narrow-wire version, name in pcb-gfop's close reason; needs PCB_NECK_WALLED=1 PCB_E190=1). Not launched yet.
