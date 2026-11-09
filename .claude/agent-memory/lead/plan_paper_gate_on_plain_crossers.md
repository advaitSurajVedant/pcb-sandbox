---
name: plan-paper-gate-on-plain-crossers
description: E478 s1 paper gate (80% crosser coverage) measured crossers of a board routed without the bus → substitute, not a stop; drop the bar, run it
metadata:
  type: feedback
---
A paper gate that counts how other wires would react to a new fixed structure, using wires from a board routed WITHOUT
that structure, measures a substitute (E478 s1: 72% of plain A's crossers, 4/8 hop rows failed only because the DP put
hops at 0.1-1 mm crosser gaps next to THT pads). Kept E478, dropped the bar, fixed the construction (forbid pad-blocked
positions), went to the same-job run.
**Why:** those crossers reroute once the bus is locked; the designer's 74/93 is a co-designed population.
**How to apply:** when writing a dry-check gate, gate only on what the plan itself controls (rows fit, ceiling mm);
make reaction-of-others numbers informational. Related: [[plan-nogo-on-substitute-mechanism]], [[plan-stop-rule-trigger-vs-reason]].
