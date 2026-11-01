---
name: plan-second-board-fails-upstream-of-new-round
description: E299 round 3 worked on srambo (6->1) but karabas lost 84 vs 10 before round 3 ran; the stop line on the 2nd board judged the whole pipeline, not the new round
metadata:
  type: feedback
---
A new round added to a pipeline was judged on a second board that had never run the pipeline at all (E299: karabas
first lanes-on run; FR pass 1 + legalize already 116 open vs v40 10, round 3 reverted itself). The line failed for
reasons upstream of the change under test.

**Why:** a "no worse on board B" line mixes the new round with every older stage that board B never ran.
**How to apply:** when a check adds a board new to the pipeline, spec a lanes-off/lanes-on stage table for it first
(or run the old pipeline there in an earlier step), and judge the new round by its own stage delta (score_pre/post).
Also check the main pass's time: added rounds take time from the first Freerouting pass (karabas job_timeout 2456 s).
