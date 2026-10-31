---
name: plan-add-only-stage-bar-absolute-count
description: An add-only finisher (keeps a wire only on 0 new DRC) can't lose a board, but an absolute opens bar (E252 <=180) may still fail it at ~201 after closing 79 legally
metadata:
  type: feedback
---
A stage that only adds copper when DRC shows 0 new errors, and runs only on unclean boards, cannot make things worse. E252 step 1 closed 79 of 258 opens that way. Its bar, set before the run, was "at most 180 opens or one more clean board". Round 1 alone leaves about 201, so it may miss even though it is a strict gain.

**Why:** if the bar is a number picked in advance, a large legal gain can come out as NO-GO, and the stage gets thrown away.

**How to apply:** for add-only stages, write the GO rule as "opens fall on most unclean boards, 0 new shorts/DRC, 0 clean boards lost". Keep the absolute number as a separate stretch line. Never move a bar after the data is in: take E252's verdict as it comes, and use this rule from the next experiment on. See [[plan-accept-test-ignored-measure-then-ceiling]].
