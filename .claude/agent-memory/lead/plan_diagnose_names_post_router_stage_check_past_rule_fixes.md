---
name: plan-diagnose-names-post-router-stage-check-past-rule-fixes
description: When a diagnose blames a stage after Freerouting (E146: legalize strips ExG's near-complete pass), check past rule-match exps (E081/E082) and open a 1-step classify diagnose before a fix exp
metadata:
  type: feedback
---
A diagnose that names legalize (not time) as the loss (E146: Freerouting 1 open on ExG -> legalize 24 -> reroute 13) is not yet a fix: E081/E082 already matched pad clearance, via drill, edge and still lost 27 there.

**Why:** a fix exp without the rule named repeats E082 (no-gain); a diagnose doesn't count toward the 3-exp cap, so it can be queued (p1, behind p0 reads) while the cap is full.

**How to apply:** `exp similar` on the fix idea first; open a budget-1 diagnose with a pre-rule mapping outcomes to fixes (one rule ≥ half → DSN rule; most shortfalls < 0.05 mm → nudge repair; else segment-only delete). Stop the finished diagnose yourself (builder can't run exp stop). Bash hook blocks `$t` in for-loops: write each command out.
