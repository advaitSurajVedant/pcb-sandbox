---
name: plan-stage-blame-check-opens-at-prior-snapshot
description: E291 blamed stage 09 cleanup for opens 4->40, but KiCad already counted 47 unconnected at the stage-08 snapshot (E293 s1); lanes were unjoined islands
metadata:
  type: feedback
---

Before blaming a stage for opens, read KiCad's unconnected count on the snapshot BEFORE that stage, not the router's own log count.
**Why:** E291 s3 said the dangling cleanup raised srambo opens 4 -> 40; E293 was built to fix the cleaner and hit its stop line (566 < 766 lane mm). Its replay table showed KiCad 47 unconnected at stage 08 already (off run 0): the laid lanes were islands never joined to their pads, and the cleaner only ate them. One wasted experiment.
**How to apply:** every per-stage loss table in a spec carries KiCad unconnected per snapshot next to lane mm; a "stage X opens N" claim needs the X-1 snapshot number. Follow-on was E294 (join lane ends at stage 08). See [[plan-fixed-copper-stripped-by-own-legalize]], [[plan-fr-ignores-fixed-copper-start-at-pad]].
