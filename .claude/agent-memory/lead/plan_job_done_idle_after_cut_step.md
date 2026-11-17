---
name: plan-job-done-idle-after-cut-step
description: After a usage-limit cut, a Referee job can sit finished for a day with its follow-up run unlaunched; check gpu-run status of the score bead's job first
metadata:
  type: feedback
---
At PLAN after a cut step, first check `tools/gpu-run --status <job>` of the in-progress score bead: v72's t1-t3 job ended 11-16 01:12 and the q1 run the verdict needed sat unlaunched ~30 h (found 11-17).
**Why:** the follow-up run lives only in bead notes; nobody acts on notes when steps stop.
**How to apply:** if the job is done, rewrite the bead notes with the numbers and "launch X now", and give the builder an offline step gated by `bd dep add <launch> <score bead>` so nothing runs beside the Referee. compare.decide's regression rule applies only to boards clean in the champion (karabas +2 is a T2 loss, not an automatic reject). Related: [[plan-score-bead-gate-by-dep-not-text]].
