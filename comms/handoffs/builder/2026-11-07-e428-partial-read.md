# Builder handoff (informational): E428 step 3, partial read (pcb-cv15z, closed)

Order: read the 3 finished block-first boards (120-channel, PSLab, P8000) against v63; no job touched.

Result (runs/builder/e428/s2-partial.md): not on track yet.
- In-block wires+free opens: 120-ch 1 (v63 4), PSLab 5 (6/5/4), P8000 0 (0). About -3 on 3 boards; the gate needs -5 over 5 (Aleste, karabas still running).
- Between-block wires+free: no rise beyond +1 (PSLab 4 vs 3).
- Total opens rise: 120-ch 15 vs 12, PSLab 18 vs 10, from layer-change ("via") opens the gate does not count.
- P8000 18 vs 13: mostly counting (launcher row includes 3 zone-joined). Same count as v63: 15 vs 13; between-block wire opens 13, unchanged.
- DRC: 120-ch 0; PSLab 8 courtyard overlaps; P8000 163 annular + 163 drill-range + 7 courtyard + 2 mask bridge (not compared with v63 DRC: open).
- Stage 1: 120-ch 94 s leaves 66/73 in-block nets unrouted; PSLab 409 s, 39/90 unrouted; P8000 10.5 s, 1/28.

Launcher bug: router/e428_launch.py read a routed.json the router never writes; fixed to parse the `{"router"` JSON line in log.txt. Safe for the running job (file read at start).

Files: scripts/e428_partial.py, scripts/e428_logline.py, router/e428_launch.py.
Open: Pyright flags two type errors in e428_launch.py (lines 42, 58), unchecked. Compare P8000 DRC with v63. Look at why 120-ch stage 1 routes only 7 of 73 nets.
