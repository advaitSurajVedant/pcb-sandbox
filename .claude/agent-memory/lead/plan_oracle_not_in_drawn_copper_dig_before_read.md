---
name: plan-oracle-not-in-drawn-copper-dig-before-read
description: PLAN when a diagnose's forced/oracle setting (E100 designer layer) does not show in the drawn copper while its job already runs → extend +2, dig task before the read, read excludes boards where the oracle didn't stick
metadata:
  type: project
---
E100 (10-25): the oracle switch set each bus corridor to the designer's layer, but the builder's dry showed drawn copper on that layer fell (.60->.35, .26->.19). The Referee had already launched the job, so arm 3O did not test the layer.

**Why:** a forced input that the later stage (draw.py) overrides makes the pre-rule meaningless; the same override may explain an earlier failure (E098 steering 35%).

**How to apply:** check every oracle/forced arm's dry for the forced quantity measured in the OUTPUT (drawn copper), not the stage it was set in. If it didn't stick: exp budget --add 2 (dig, then read); new dig task p2 after the learning-bet task; bd dep add read -> dig; the read's spec leaves out boards where the measured share is under a bar (0.8) and says "none could fire" if all are out. Let the running job finish (arms 0/3 still give baselines). Related: [[plan-steering-missed-bar-oracle-diagnose-next]].
