---
name: plan-next-target-check-newest-autopsy-seed-inert
description: STATUS Next named a target (via off Aleste) from the brief's v40 autopsy; v68 showed wires 58 v via 33 and PSLab via 0. Also FR seeds are inert (load replicates).
metadata:
  type: feedback
---
Before writing the next core bet's target in STATUS Next, read `tools/autopsy.py summary` (newest run), not the brief's WHERE IT FAILS (still v40 on 11-12).
**Why:** 11-12 plan said "via cause off Aleste (PSLab 14, 120-ch 16)"; v68 had PSLab via 0, via off Aleste only 16, wires 58 of 110. Picked P8000 wires (E516) instead.
**How to apply:** one summary call before any target line. Also: Freerouting 2.4.1 takes no random seed (pcb-4ba, seed_inert) -> multi-seed arms are load replicates; gate on the clock-hit rule, not seed sums. Related [[plan-target-from-stale-autopsy]].
