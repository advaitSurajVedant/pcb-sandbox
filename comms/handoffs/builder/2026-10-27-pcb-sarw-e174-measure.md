# pcb-sarw (E174 step 1): closed, pre-ruled stop
No version registered. No code changed. Numbers informational.

120-channel plan path (from E161's e161-plan snapshots), open connections:
- planner 14 (235 of 249 laid) -> take-back 24 -> Freerouting 20 -> import 17
- legalize 67 (about 50 deleted) -> reroute 55 -> fallback 50 -> final 50, 1 rule error
- Clean-up deleted more than half of the loss after take-back: the stop rule applies.
- Freerouting did not use its time: first run finished its passes (26 -> 20 unrouted),
  optimizer stopped on gain below 1%. The reroute Freerouting runs ended with timeout
  (121 s and 42 s of 199 s left), but they gain little (67 -> 55).

Recommendation: the lead stops E174 and plans a fix for the planner's 20-50 um clearance
shortfall (why legalize deletes ~50). I did not look into legalize's reasons.

Files: runs/builder/e174/stages.json, scripts/e174_probe.py, scripts/e174_counts.py.
Not done: pcb-e1fv (E167 model gate on PSLab, 120-channel, Aleste) is still ready.
