---
name: review-killed-smoke-partial-logs-lever-check
description: REVIEW when a builder's smoke died at session end — its partial Freerouting logs still tell whether a pre-pass lever reached the main pass (start count vs base run, load warnings)
metadata:
  type: feedback
---
A builder smoke started with `&` dies when the step ends (info.json 0 bytes, no process). Its partial fr-work logs are
still worth 3 calls: `rg -o 'started on board .{0,80}'` per log (each pass's start count) and a `uniq -c` of WARN
lines in the main freerouting.log. If the main pass starts at the base version's count (karabas-nano 613 on v34), the
pre-pass did not reach it; "wire corner ... outside board bounds" x N = injected wires at wrong coordinates, dropped.
Region logs' start counts also give the lever's size (29/22/22 of 613 = most nets cross regions).

**Why:** fr-regions step 2 (REVIEW c20261020-031346) — this read found a coordinate bug and a small-lever risk that
the builder's handoff did not mention, and turned step 3 into a fix + share count instead of a blind rerun.

**How to apply:** put the finding in the bead by --append-notes with a pass check (0 warnings, start below base),
and tell the next step to run the ≤7-min smoke in the foreground (Bash timeout 420000), not with `&`.
Same check on a RUNNING job (REVIEW c20261020-172400-c1): the first finished row's candidate.log shows whether a switch
is wired (its own key, e.g. grid_ripup, and Freerouting's cap = 0.85 x (budget - reserve): 433 vs 510 s) — put it in
the ledger so step 8 only has to read the targets.
Related: [[plan-test-lever-inertness-before-building]].
