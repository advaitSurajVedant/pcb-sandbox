# Handoff: pcb-he3i CLOSED (E297 joint-search-v8 on place-v2, broken)
- Run joint-search-v8-place-v2-rs2-e14-pin40-r1 (job e14-js8-r1-20261031-184741, pin40): clean 2/35 vs joint-search-v5 19/35.
- P0 fails 18/35 vs 0: 17 boards have tracks/vias added to the placed board, 1 a changed zone. T1 above 0 on 1 board. Mean T2 .4437.
- Likely cause: learned_pick writes its routed trial boards (copper) as the placed output. The model's pick is not judged.
- Autopsy ran: no opens (nothing routed to diagnose). Model card not filled (output illegal).
- Verdict E297 broken filed; scoreboard/reports/joint-search-v8.json written; "joint-search-v8 e14 broken" appended to scoreboard/evaluated.txt.
- NEXT: nothing for the referee until the builder fixes the output (placement with input tracks and zones intact) and registers a new version.
