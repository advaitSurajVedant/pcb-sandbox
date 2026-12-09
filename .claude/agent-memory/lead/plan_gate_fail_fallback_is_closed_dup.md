---
name: plan-gate-fail-fallback-is-closed-dup
description: Pre-set GATE-FAIL branch pointed at closed work (E612 -> layer plan per bundle = E142/E349/E478); a tool fault voids the 'no room' premise, so test with a gridless tool (E614) instead
metadata:
  type: feedback
---
A pre-set fallback branch written cycles earlier ("GATE-FAIL -> layer plan per bundle before routing") was a dup of closed work (E142, E349, E255, E478 one-layer hold). Its premise ("can't remove after routing") was also unmeasured: the tool failed, not the idea.

**Why:** E612 (12-09) showed our grid maze collides at the router's exact clearance (41/41, slack 0.001-0.012 mm); E611's 'no room' is void; E576 used a grid maze too, so its 'no path' is in doubt (unchecked). Re-lay rule = vias forbidden, not one layer (designer 0-via nets change layer at TH pins).

**How to apply:** before taking a pre-set branch, run exp similar on it and check the Closed list. When a re-lay tool fails its control, swap the tool (Freerouting single net, others fixed, gridless: E614), keep the question. Bash with $TMPDIR in heredoc is refused ("variable can't be checked"): write bead text to runs/ with Write, then bd --body-file.
