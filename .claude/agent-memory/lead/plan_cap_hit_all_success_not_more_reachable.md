---
name: plan-cap-hit-all-success-not-more-reachable
description: A stage that hit its try cap with every try working may still have nothing left to reach (E187 PSLab 64/64 at cap, 0/8 past it); last step tests the other cap board with the most time left
metadata:
  type: feedback
---
A cap hit with 100% success (E186: PSLab 64/64 added at the fallback's 60-try cap, 388 s left) did not mean more was
reachable: the E187 replay past the cap connected 0 of 8 on PSLab, while 120-channel went 25→20 (25/25). Total −5 < −10 bar.

**Why:** the cap can coincide with running out of reachable opens; "all tries worked" says nothing about the next try.

**How to apply:** before pre-ruling a cap-lift GO on named boards, pre-rule it over every board that hit the cap
(runs/<exp>/cap_boards.json), weighted by time left (Aleste 1292 s). If the bar misses on the named pair, spend the last
budget step on the remaining cap board with the most time left, foreground-capped, same bar; else stop. See
[[plan-diagnose-cap-hit-full-success-lift-cap]].
