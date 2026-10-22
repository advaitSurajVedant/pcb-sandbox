---
name: plan-tidy-candidate-check-referee-median-rule
description: Before screening a tidiness candidate, recompute the builder's numbers with the Referee's aggregator (median change per band); a closer>further count can pass while the median is 0
metadata:
  type: feedback
---
A builder pass rule like "closer on more boards than further" can PASS while the Referee's tidy rule (median of per-board
change over the band's clean boards, above a floor) reads 0: boards the change leaves alone count as 0, so it must move
more than half the band. Via pass, 10-22: m5 10|0 closer|further of 25 small boards, median 0 -> no screen.

**Why:** a 2-hour Referee screen of a version that cannot pass the pre-fixed rule wastes the role's one job slot.
**How to apply:** at PLAN, peek the builder's per-board table with the Referee's exact formula (a short script in
runs/lead/<cycle>/); put the Referee's formula, OFF = median of the bar's runs and the floors in the builder's spec;
target the change at the cluster the current gate skips. Don't re-tune the rule after the read (it was fixed first).
Loosening a keep gate is not enough (pcb-g1np, 10-22: G2/G1 kept the second pass on 15/11 of 25, M still 0, best m5 10
closer): the next step's change must act on every board of the band, so spec "acts on all N" as its first check.
Related: [[plan-check-lever-evidence-on-base-version-runs]].
