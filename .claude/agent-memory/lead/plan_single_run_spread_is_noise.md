---
name: plan-single-run-spread-is-noise
description: A "best of N layouts beats kept" gap from rows routed once is mostly run spread; check kept layout's own band first (E574 NOISE 2/8)
metadata:
  type: project
---
E574 (12-05): October E292 placement rows (each layout routed once) suggested best-of-16 beats kept by 7-11 opens. Offline band check: kept layout's own 6 runs swing as wide (VarGain 2-4 but Oct row 8; avr_frs 0,0,0 then 7,7,6). Lead >=2 on 2/8 only.
**Why:** a strategy pick built on single-run gaps cost one offline step to refute; it would have cost a multi-hour job.
**How to apply:** before any "pick after X" bet, compute the kept item's run-to-run band from stored runs; a band with two regimes (router change) means count it both ways. When a Referee job ends before its ETA, unblock the next launch bead the same PLAN (bd dep remove). Related [[plan-ceiling-table-gains-only-and-repeat]].
