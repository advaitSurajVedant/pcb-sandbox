---
name: plan-oracle-escape-failed-check-drop-counter-then-corridor
description: When an oracle-input diagnose (designer escapes) still fails, check the drop counter equals the stage's fail count (input was used) before accepting; then name what the conflicts hit
metadata:
  type: feedback
---
E133 gave the bus core the designer's pad escapes on 120-channel; core laid 69 < 110. dropped_stub 92 looked like
"all 92 designer vias dropped" (input never used), but lanes.py:374 counts each failed escape-end→ribbon link and
92 = stub_fail_tail 89 + head 3: input used, the ribbon position (along the pad row, through other-net pads 29 and
in-pad vias 26) was the part. Next exp E135 moves the corridor off the row, budget 2, with a pre-ruled fallback to
D008's via-free-first pass on PSLab/karabas.

**Why:** a counter equal to an input count can mean "oracle never applied" (see [[plan-oracle-not-in-drawn-copper-dig-before-read]]); one rg of the counter's line settles it.
**How to apply:** rg the counter in router/ (1 call), check it sums with the stage's own fail counters, then read the conflict kinds for the next fix. After 6+ fails on one board's piece, give the next fix a 2-step budget and a named fallback bet in its check.
