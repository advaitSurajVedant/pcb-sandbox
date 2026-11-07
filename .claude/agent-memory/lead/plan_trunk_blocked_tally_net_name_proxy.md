---
name: plan-trunk-blocked-tally-net-name-proxy
description: E398 gate "trunk-blocked opens" counted blockers by net name from the full trunk plan, so cut nets re-laid by Freerouting still counted; opens fell 51->44 anyway
metadata:
  type: feedback
---
A blocker-attribution gate must check whose copper (planned trunk vs Freerouting's wire), not the net name.
**Why:** E398 (11-07) cut 30% of trunk runs; scripts/e398_tally.py read data/trunks (full plan) by net name, trunk-only = 0 on both boards, so the gate (21 -> <=10) could not move; end result still improved (Aleste 32->27). Same family as [[plan-gate-on-end-result-not-tool-count]].
**How to apply:** at spec time, rg the tally for how it marks "ours"; gate removals on end-result opens, send to the Referee as a version.
