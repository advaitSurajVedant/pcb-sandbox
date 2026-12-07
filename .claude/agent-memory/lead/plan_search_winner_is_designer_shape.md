---
name: plan-search-winner-is-designer-shape
description: E591 arrangement search winner C009 = designer's shape at our spacing; map candidate id to params before telling the owner "search found it"
metadata:
  type: project
---
E591 (12-07): best of 12 big-part arrangements (C009, 10 opens v record 26-29) was index 9 of bigfirst.candidates(seps=(4,8)) = designer shape (H, disp 0, chip 270, fwd, swap 0) at sep 8 (designer 9.9). Sep 8 beat sep 4 in 6/6 pairs (medians 20 v 30).
**Why:** a family that contains the designer's shape can "win" by containing it; the owner must hear it plainly.
**How to apply:** before reporting a search winner, map ids to params (itertools.product order in candidates()) and diff v the falsifier; gate on x3 fills (the selection run is not a repeat). Only the sep-4 pick (C008, 15) was blind; sep 8 added after seeing designer 9.9. Ranking a family by 60 s short route is untested inside a cluster (E590 coarse only). Related: [[plan-hpwl-pick-excludes-designer-bucket]].
