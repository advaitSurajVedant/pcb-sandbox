---
name: plan-eval-edit-before-record-step-and-read-scorer-for-answer
description: PLAN when the release's last eval/ edit (hidden path) and its record step are both left - order the eval/ edit first so the suite lines name the final tree; read the scorer before speccing a human answer's form
metadata:
  type: feedback
---

PLAN c20261014-145507 (~$1.5, 16 calls). Left before S8: S6b rest (no eval/ edit), the record step (four w1
RELEASES lines) and S7 (the hidden path: an eval/ edit). I put S7's eval/ part BEFORE the record step, in the same
Referee step as S6b rest, gated (part 2 starts only if part 1 is green by call 28; taken back if not green by 55).

**Why:** the suite lines should name the commit whose eval/ tree is the content every e8 row stands on (R20); a
record before S7 would name a tree S7 then changes (e2e.py is a w1 reader). Record and the first job launch stay
separate steps (a job needs a committed, clean eval/). Reading eval/metrics.py first showed the human's answer C
(own rule file, neck check off) already holds when a board has no neck file: S7 is plumbing + a label, so the spec
could forbid every scorer-file edit and send any need for one back as a release question.

**How to apply:** before ordering a record step, ask "does any eval/ edit still come before the first counted row?"
If yes, order it first. Before speccing a human answer's implementation, grep the scorer for the switch
(here `neck_check`, `track_width_limit`) and cite file:line in the spec. See [[plan-record-step-plus-scratch-build-and-write-area-check]].
