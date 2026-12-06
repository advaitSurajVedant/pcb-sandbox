---
name: plan-byhand-fr-arm-not-pipeline-gate-on-current-rows
description: By-hand Freerouting on/off gains (E579 PSLab 85->7) overstate the pipeline gain; gate the version on the current champion's per-cause autopsy rows, not the exp's stale v40 target
metadata:
  type: project
---
E579 by hand (FR alone, fanout off v on): PSLab 85 -> 7. But v74's Referee row on PSLab is 8 open with 0 via-cause; v74 via-cause opens total only 15 (Aleste 6, karabas 3, 120ch 6) v the exp target's 136 (v40 rows).
**Why:** our stages after FR (legalize, reroute, finisher, two arms) already recover most of what FR alone misses; the target line was written from an older version's autopsy.
**How to apply:** when a by-hand FR branch fires, pull `autopsy.py summary <current champion run>` per set before writing the version gate; gate on those per-cause numbers; budget +3 (wire+smoke, register, read). See [[plan-next-target-check-newest-autopsy-seed-inert]].
