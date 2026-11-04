---
name: plan-choice-oracles-hidden-by-lay-mechanics
description: Choice oracles (designer path E347 +.018, designer layers E349 +.015) read near zero on a lay that loses ~80% to its own pad model; replay arm is the ceiling; re-gate after the mechanics fix (E351)
metadata:
  type: feedback
---
When a learn gate compares "designer's choice vs plain choice" through our own search, and a diagnose (E348) says the
search loses most length to mechanics (pad model mismatch), the gap reads near zero whatever the choice: E347 path
+.018, E349 layers +.015 on own search, while the same layer test on the designer-path replay read +.091 (gate .10).

**Why:** the learn bet stopped twice in one morning (11-04) on gates the mechanics capped; D006 still needs a carrier.

**How to apply:** read the replay arm's gap as the ceiling for a choice model; if it's under the gate, stop. If the
own-search arm is the only one failing, open a cheap re-gate that runs right after the mechanics fix (E351 after
E350, bead dep), with existing arms, instead of training or dropping the directive. See
[[plan-guide-no-gain-trace-legs-and-hidden-oracle]], [[plan-oracle-gate-twice-final-bar]].

Update 11-04 (E351): the re-gate after the partial mechanic fix (E350 exact pads) still read near 0 (path +.024, layers +.019). Rule: do not re-gate the same choices after each partial fix; open the learn exp on the NEW choice the next mechanic creates (E353: where the whole ribbon changes layer as a via row), its bead blocked on the mechanic's step. Tooling: `lab.py exp` has no note op (put caveats in the bead spec); `$(...)` in a Bash call is refused, so create the bead, then `bd list | grep` for its id.
