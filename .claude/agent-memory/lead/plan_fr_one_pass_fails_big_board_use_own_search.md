---
name: plan-fr-one-pass-fails-big-board-use-own-search
description: E249 Aleste scoped finisher - Freerouting with all copper fixed joined 0 of 84 via nets in one 989 s pass; 4th FR-based finisher on Aleste failed → own search (E251)
metadata:
  type: project
---
Four finishers handed Aleste's via-cause opens to Freerouting (E084, E242, E245, E249); all kept 0 there, while the
same finisher kept 12 (E242) and 14→7 (E249) on 120-channel/PSLab. E249 scoped it to 170 connections: still 1 pass in
989 s, 0 of 84 nets (model and none), random 11 raw all rejected (163 new errors).

**Why:** Freerouting's pass is the slow, failing part on the biggest board, not the scope, spots or time share.
The autopsy record stores no path (keys net, a, b, class, width, length, power, blockers), but its search found one.

**How to apply:** on Aleste-size boards, stop varying what we hand Freerouting; lay with our own search (E251 arm A
= baseline). Read the job's summary.json yourself at PLAN when it finished, close the read bead and save a step.
Related: [[plan-via-opens-have-no-blockers-rip-nothing]], [[plan-board-zero-under-cap-shorter-than-fr-pass]].
