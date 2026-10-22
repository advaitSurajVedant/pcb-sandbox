---
name: plan-human-tidiness-on-saturated-band-new-line-and-decide-rfc
description: PLAN when the human asks for tidier/human-like routing on a band whose clean count is already full (small 25 of 26) - new line, data step first, RFC on whether the numbers decide
metadata:
  type: feedback
---

When the human asks for tidier, designer-like routing (new numbers, "change scoring") on boards that are already
clean, the clean-board gain rule can never reward it, and an earlier owner answer may say tidiness decides nothing.

**Why:** PLAN c20261021-225404-c1: the human's 22:21 message (small boards first, too many vias, not bundled) came
after their 20:18 answer "(a) tidiness shown, decides nothing"; small band was 25 of 26 clean, so no version could gain.

**How to apply:**
- Open a NEW line (protected 6, the human's ask) instead of folding it into a line waiting on its gate's scores.
- Step 1 = builder data step on stored files (ours vs designer numbers per board + svg renders for the human); count
  it as line work, not measuring; step 2 = lever inertness test (rg router/ for which outside-tool knobs it sets).
- One RFC + one [human] line: may the new numbers decide at equal clean boards? Default = guide only (needs no
  scorer release); scorer staging waits for yes AND the measuring cap.
- A side line mid-block keeps its share: put its next block after the new line's first task with `bd dep add`.
Related: [[plan-human-redirect-start-queued-line-park-active]], [[plan-human-asks-scoring-feature-data-first]].
