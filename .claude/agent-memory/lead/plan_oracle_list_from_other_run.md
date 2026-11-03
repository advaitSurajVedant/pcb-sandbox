---
name: plan-oracle-list-from-other-run
description: Oracle lists built from the scored run's autopsy can name nets the arm's own control already routes (E319: C arm 10/12 open vs scored 27/25 at same wall budget)
metadata:
  type: feedback
---
An oracle arm must take its "true answers" from the control arm of the same job (or from several runs), not from an older scored run.
**Why:** E319 (11-03) built its oracle list from fr-keepout@v40-e14-c2 (PSLab via 14, 120ch via 16), but its own plain arm at the same ~1990 s wall budget left only 1 and 7 via opens (10 and 12 total vs 27 and 25). The oracle mostly re-ordered nets that were already routed, so the gate read near-moot. The gap itself (2x opens in the suite run) became E323: suite load vs run noise, and own-run label stability.
**How to apply:** when speccing an oracle or a learned-label experiment, check the target's baseline run against a fresh control first; make the oracle from the control arm, or count a connection as open only if it is open in most runs. Related: [[plan-learn-use-check-past-use-attempts]], E191 (count noise).
