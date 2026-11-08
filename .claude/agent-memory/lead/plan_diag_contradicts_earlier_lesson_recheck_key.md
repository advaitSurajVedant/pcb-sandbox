---
name: plan-diag-contradicts-earlier-lesson-recheck-key
description: E460 found Aleste buses laid where E438 said "never laid"; a stored plan read 0 mm by net-name mismatch → recheck the old lesson's keying before building on it
metadata:
  type: feedback
---
When a diagnose finds the opposite of an earlier lesson (E460: 4 of 5 Aleste top-gap net sets laid; E438: 4864 mm
"never laid in stored v62 plans") and also reports a plan file reading 0 mm by a key mismatch, suspect the earlier
number was the same artifact. Spec the recheck as Part A of the next step, before any version.
**Why:** the main-bet chain E437→E438→E459→E460 rested on "the lay never lays them"; a key artifact would redirect it.
**How to apply:** "laid mm = 0 everywhere" is a red flag for keying, not a finding. Related: [[plan-check-what-planned-column-measures]].
