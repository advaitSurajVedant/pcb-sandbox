---
name: plan-dry-gate-blocks-job-judge-per-board
description: Diagnose with a dry gate ("share >= 0.8 on 2 of 3, else no job") missed while one board passed → next diagnose drops the dry gate, runs the job, judges only boards that reach the bar
metadata:
  type: feedback
---
E103 (10-25): the dry gate (bus copper on the designer's layer >= 0.8 on 2 of 3) missed (0.60/0.58/0.83), so no routing job ran and
the layer question stayed open a third time (E098, E100, E103) although 120-channel reached 0.83.

**Why:** a gate before the job turns a partial pass into zero information; the measurement the directive needs is the job.
**How to apply:** in the follow-up diagnose (E104) write "no gate on the dry", launch the job anyway, and pre-rule the read only on
boards that reach the bar (plus a "no board reached it: name the rule and counts" branch). Long exp args: runs/lead/<x>.py
subprocess script (stop + new + directive read in one call, parse the new id). Bash refuses $(...) and $VAR: run bd create
calls one per command.
