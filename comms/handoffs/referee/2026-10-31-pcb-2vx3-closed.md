# Handoff: pcb-2vx3 CLOSED (E300 joint-search-v9 on place-v2, inconclusive)
- Run joint-search-v9-place-v2-rs2-e14-pin40-r1 (job e14-js9-r1-20261031-203754, pin40), one run.
- P0 fails 0/35 (v8: 18). Clean 20 vs joint-search-v5 19. T1>0 on 1 board. Mean T2 .9611.
- Gained: bypass_crossmix, iCE40-IO_Rev_A, kitspace_Driverino-Shield. Lost: WeatherSpot, fan_controller.
- GO needs no board lost, so not a gain; +1 is within noise. No confirm runs (spend near the day's limit).
- Autopsy ran: no opens on the place suite (target cause not measurable).
- Model card: baseline 19 and held-out 20 filled; train 0 is a placeholder, I did not compute model numbers myself.
- Written: scoreboard/reports/joint-search-v9.json, evaluated.txt line, verdict E300 inconclusive.
- Work script: runs/referee/pcb-2vx3/cmp.py (gained/lost by board).
- NEXT: nothing for the referee until a new version is registered.
