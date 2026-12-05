---
name: plan-finisher-drc-reject-hole-clearance
description: E570 P8000 last open = finisher finds path but hole_clearance rejects it; maze_finisher has no hole clearance (E193 fixed gridroute only) → E571
metadata:
  type: project
---
E570 (12-04): v73 own_finisher + E190 last pass both find P8000 VCC, lay closes it, +3 hole_clearance → dropped. rg: no hole/pad-local clearance in router/learn/viaspot/maze_finisher.py or own_finisher.py. E193 put it only in gridroute (fallback.py). P8000 slots need 4.3 mm (E170).
**Why:** "free" opens on nearly-clean boards can be legality rejects, not router quitting.
**How to apply:** for a free-cause open the finisher "should lay", check drc.json new types first; E571 carries the fix (budget 2, step 2 = v74 to Referee, lead specs).
