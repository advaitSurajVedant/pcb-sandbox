---
name: plan-split-baseline-off-record-band
description: When a diag job's own-placer arm lands far off the record band (E589 bobc FREE 43-64 v 26-29), put "why" in the read bead description and set the next bet's bar at the record band; no generator prep bead while the strategy leaves it unspecified
metadata:
  type: feedback
---
E589 (12-06): bobc FREE arm 43/64/63 v record 26-29; plan.json showed all 15 big parts 180 off (E584 named 5) — layouts likely not the record ones.
**Why:** a bet judged against the inflated in-job arm would "win" without beating the record.
**How to apply:** append the why-question to the read bead's description (not notes); write the bet's bar as the record band. While waiting on a word, don't add a diagnose filler (diagnose 221 in a row without a gain) and don't open a prep bead for a generator the strategy hasn't specified; one GPU slot means the bet's routes start after queued side jobs — say that ETA in STATUS. See [[plan-one-builder-gpu-job-at-a-time]].
