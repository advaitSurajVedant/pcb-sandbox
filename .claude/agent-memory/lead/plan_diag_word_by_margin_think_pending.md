---
name: plan-diag-word-by-margin-think-pending
description: Diag word passing a bar by 2 points on one-run rows (E585 PLACER 52% v 50%) → lead the lesson with the rejected branch; think "waiting" = driver's 3 h gap (tools/pcb:4508), write ETA, no 2nd think, no filler diag
metadata:
  type: project
---
E585 (12-06): check said PLACER if pass boards >=50% of gap; got 52% (worst case 50.0%) on one-run rows where ExG alone swings 28-46.
Lesson led with "RULE rejected" (48% v 70%, ratio reversed) — the solid part — and named the boards (bobc 19, ExG 17, 120ch 16 = 52/81).
Also: brief's 196/84 vs script's 193/81 came from different source rows (E575 r1 via e580/causes.json v E581 30 on ExG); name the source in the lesson.

Think request (08:10) stayed "waiting" through 4 plain PLANs (08:15-08:31). Not a fault: tools/pcb (driver) runs a lead's think at most 3/day and 3 h after the last strategy step (owner's requests exempt); last was 06:22 → ~09:22.
3rd plain PLAN (08:25): the 06:30 strategy's pre-set branch ("neither" → offline option-2 test) was already a decision → opened E586 as diagnose budget 1. 4th: E586 NO-PREDICT, branch used up → no bead.

**Why:** a marginal word on noisy rows invites over-reading; a waiting strategy step leaves main slot empty, and I flagged it as stuck for 3 PLANs before reading the driver rule.
**How to apply:** state the clear rejection first. When think waits: last strategy time (brief) + 3 h = ETA, write it in STATUS Next; flag supervisor only after ETA + ~10 min passes with no STRATEGY prompt. Don't file a 2nd think; open only a branch the last strategy pre-set, never a filler diag; say "no bead" in STATUS. See [[plan-diag-calls-lead-to-closed-work]].
