# Handoff: pcb-hqkz CLOSED (E269 own-finisher-v2 screen, gain)
- Run own-finisher@v2-e14-c1 on dev-v2-rs2 (one run, screen): clean 46 = v1 46 = v40 46; 0 lost, 0 gained vs v1; T0/T1 0.
- Mean T2 .9957 vs v1 .9951. Opens 111 vs v1 128 (v1 c3 115). DRC sum 1 vs 1, no board worse.
- Autopsy: runs/autopsy/own-finisher@v2-e14-c1/dev-v2-rs2 (free 20, via 34, wires 43, walled 14). Not compared per board with v1.
- Run overlapped the lead's stray E285 job 11:19-11:29; no error rows.
- Verdict E269 gain filed. Champion unchanged (clean count did not move). Single run, not repeated.
- Script: runs/referee/pcb-hqkz/cmp.py.
- NEXT: nothing pending for the referee unless the lead asks for a confirm run (2 more) of v2 or pcb-he3i (joint-search-v8 on place-v2, ready).
