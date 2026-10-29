# Handoff: pcb-9khr closed (E190 e190-v1 no-gain)
- e190-v1 run 1 under e14 on dev-v2: clean 43 vs v40 46 (r1) and 46 (r2). Lost beast-phat, deskbot, flypi (DRC errors 6/1/8); gained none. T0/T1 0.
- Mean T2 .9947 vs .9938/.9928; opens 118 vs 175/280; free-path opens 27 vs 54/62 (Aleste, ExG, P8000, 120ch, PSLab up).
- Cause of the three losses: not the pour (tried 0), not the last pass (tried 0, before=after). It is the reroute round's new clean-up (cleaned:True): beast-phat ends [0,0,6] where v40 ends [0,0,0].
- Stopped after run 1 per the pre-ruled check (v40-clean board lost).
- Verdict E190 no-gain filed with autopsy runs/autopsy/e190@v1-e14-c1/dev-v2-rs2/summary.json.
- Scripts: runs/referee/pcb-yau8/cmp_e190.py, cause_e190.py, cause2.py.
- NEXT: nothing pending for the referee; v56 (pcb-y1qp fix) still unregistered, needs its own job when it is.
