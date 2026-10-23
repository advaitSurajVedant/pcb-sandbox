---
name: review-fewer-opens-milestone-counts-only-champion-unclean
description: REVIEW/PLAN reading a "fewer open connections than the champion on N boards" milestone — only boards the champion leaves unclean can count; bound it early from a peek
metadata:
  type: feedback
---
A milestone "fewer opens than the champion on >= N large boards" can only be won on boards where the champion has
opens > 0 (its clean boards have 0, so nothing is fewer). Bound it first: count the champion's unclean boards (M2:
9 of 17 large, v40 e11 baseline report), subtract the boards a peek already shows worse (5) -> max reachable (4 < 8).

**Why:** bundle core M2 at step 8 (2026-10-23): the bound showed the miss before the Referee's table, so the REVIEW
could write "M2 DUE, expect MISSED" and point the next step at the real cluster instead of waiting.

**How to apply:** check both "unconnected_legal" and the "opens" column (required - made; nonzero on some clean
boards: 74Logic 1, badge 4, mppt 8) — state the bound under each. The word stays the Referee's; label the bound
informational. See [[review-milestone-missed-in-protected-budget]].
