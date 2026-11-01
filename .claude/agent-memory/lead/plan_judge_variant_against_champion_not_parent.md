---
name: plan-judge-variant-against-champion-not-parent
description: E308 lane run's bundle check compared kept mm to its parent lane run (489 -> 570 "kept") while Router v40 keeps 988 mm on karabas; lanes lost on both axes for many exps unnoticed
metadata:
  type: feedback
---

A core variant's check must compare every axis with the champion's number on the same board, not only with the
previous variant of the same line. E308 (11-01) wrote "bundle kept mm not below the lanes run" (489 -> 570/585, a
pass), but runs/builder/e299/baseline.json shows Router v40 keeps 988 mm and 88 vias in rows on karabas, with 10
opens vs the lanes' 54. The lane line lost on completion AND bundle length to the plain router.

**Why:** a line judged only against its own parent can "improve" for 30+ experiments while staying worse than the
champion on the very metric it exists to raise.

**How to apply:** in every core/learning check, add the champion's number for each axis (opens, bundle mm, vias in
rows) on the target boards; if the line is worse than the champion on its own metric, stop or diagnose against the
champion stage by stage (E310). Related: [[plan-proxy-moved-target-did-not]].
