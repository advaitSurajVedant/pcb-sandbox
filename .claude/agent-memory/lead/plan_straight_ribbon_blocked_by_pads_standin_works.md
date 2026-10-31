---
name: plan-straight-ribbon-blocked-by-pads-standin-works
description: E276 stand-in start fixed FR adoption (66/66 survive) but straight ribbon geometry laid 6/33 (pads at exit/run) → any fixed bundle copper must be searched around pads
metadata:
  type: project
---
E276 (10-31): one-pad stand-in at the ribbon end made Freerouting route from our ribbon (karabas 66/66 segments survive; E274 0), but only 5/21 karabas and 1/12 srambo ribbons laid: other nets' pads at the pin-row exit (0.02-0.3 mm short even at 60% width) and on the 4-15 mm run. b spread 1571 -> 1621, 2 open bundle nets: stop line.
**Why:** adoption and laying are separate parts; fixing adoption exposed laying coverage as the limit.
**How to apply:** spec searched (not straight) geometry for any pre-laid bundle copper; reuse ribbon_standin.py for fixed copper FR must connect to (E277 under-pass via rows). See [[plan-fr-ignores-fixed-copper-start-at-pad]].
