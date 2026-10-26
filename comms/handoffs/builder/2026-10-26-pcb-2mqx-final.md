# pcb-2mqx (E137 step 1): verdict STOP, task closed
Ran the exact-geometry re-lay engine on the other two boards (scripts/e137_step1.py <short> 99 0.025 -0.025;
P8000's short name is "P8000").
- Put back whole: PSLab 7/12, karabas-nano 0/19, P8000 0/14 (7/45 = 16%, under the 50% stop line).
- Oracle at zero margin: karabas-nano 84%, P8000 88% (under 95%). PSLab needed -0.025 mm margin.
- Connections: PSLab 59 -> 52 (2 track_dangling new); karabas-nano 39 -> 39; P8000 17 -> 17. No other new DRC.
- Failures: search caps (long nets) and walled pad stubs.
- Results: runs/builder/e137/*.json. Lab: E137 step counted with the verdict note. bd pcb-2mqx closed.
Not done: naming the exact rule that rejects the remaining 12-16% of v40 copper (the gate said name it; unresolved).
Next: lead decides what E137's remaining steps become; step 2 (order comparison) is not needed, the gate stops
our own re-lay engines for this cause.
