---
name: plan-bar-stale-after-champion-setting-change
description: A running experiment's gain bar was set against a baseline run with a setting off (E322 Aleste <170 from v40 pass off); with the pass on Aleste is 55 — re-check bars when the champion's setting changes
metadata:
  type: feedback
---
When a diagnose finds the scored champion ran with a setting off (E324: PCB_E190 unset), every open experiment's bar taken from that champion is stale. E322's Aleste bar "fewer than 170 open" came from v40-e14 (pass off); its own arms ran PCB_E190=1 and v57-e14-c1 (pass on) left Aleste at 55 (free 18, via 27, wires 10). Fixed in the read task's notes (11-03 PLAN 171946): judge T vs its same-setting control C, report vs 55.

**Why:** a 3-hour arm would have "passed" against a baseline 3x weaker than the real control.
**How to apply:** after any finding that changes the champion's launch, autopsy the corrected run (`tools/autopsy.py summary <run>`) and rewrite each open experiment's bar and the STATUS win line before its read. See [[plan-champion-launch-missing-pass]], [[plan-judge-variant-against-champion-not-parent]].
