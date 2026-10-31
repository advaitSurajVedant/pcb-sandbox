---
name: plan-stop-line-from-go-bar
description: A headroom stop line set below what the GO bar needs lets an experiment pass step 1 with a GO it can never reach (E282 gap 11 >= 10, GO needed 62 > ceiling 61)
metadata:
  type: feedback
---
Set a diagnose/headroom stop line from the GO bar's arithmetic, not a round number: if GO = "+20% over plain", the stop line is gap >= 0.2 x plain (E282: plain 51 → need 11 and a ceiling of 62; I wrote 10, ALONE ceiling was 61, so step 1 "passed" with step 2 unreachable).

**Why:** E282 s1 passed narrowly (11 >= 10) but the GO (20% over 51 = 62) was above ALONE's 61 closes, an upper bound for any order of an add-only finisher; I had to stop it on arithmetic, not evidence, after a spent step.

**How to apply:** when writing a check with an ALONE/ceiling step, compute ceiling - plain >= bar x plain and write that number as the stop line; also check one board does not carry the gap (E282: 9 of 11 on 120-channel). Related: [[plan-alone-vs-sequence-gap-names-part]], [[plan-add-only-stage-bar-absolute-count]].
