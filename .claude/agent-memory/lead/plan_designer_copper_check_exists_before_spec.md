---
name: plan-designer-copper-check-exists-before-spec
description: Before a spec says "read how the designer joins/routes X on board B", check B has designer copper; ~/pcb-data/pcbench holds unrouted starters + aggregate stats only
metadata:
  type: feedback
---
A step spec built on "read how the designers do it" for named boards must first confirm the designer's routed copper
exists for those boards. E068 step 1 (Nunchuk, Poncho, pwm-2420) found ~/pcb-data/pcbench has only unrouted.kicad_pcb
and aggregate stats, no zones, so its whole gate was unreadable and the step fell back to geometry (2026-10-24).
Also: classify opens as power/signal from the stored run before naming the class in the title (Nunchuk's were signals).

**Why:** one builder step was lost on an input that did not exist; earlier note "19 of 109 copper boards are designers'"
([[plan-referee-task-blocked-by-registering-task]]) means most boards have none.

**How to apply:** in PLAN, one `ls` of the board's data dir (or bd search "designer copper") before a designer-reading
spec; if absent, spec a geometry check (min width + via reachability) as PART 1 instead.
