---
name: plan-prereg-rule-fires-off-mechanism-override
description: Pre-registered per-connection REAL rule fired on a connection far from the change (E513 R22 38 mm from rings) → check champion's same-job noise, override with stated reason, Referee decides
metadata:
  type: project
---
E513 s3 (11-12): rule "rings open >=2/3, plain 0/3" fired on 1 mppt connection (1.8 mm, class free, no blockers) 38+ mm
from every ring; 11 of 12 mppt opens were single-run churn; plain itself left mppt unclean 2/3 (4/1/0) in the same job.
I overrode REAL → registered v69 (bead with DSN pre-check: rings fire only on flagged boards) and wrote the reason in the
bead/STATUS, not silently relabelled NOISE.

**Why:** a rule written assuming the change is on the path doesn't measure that when it fires elsewhere; the Referee's
3-run compare is the test it stood in for. Lexicographic check first: if the champion were clean 3/3 on that board, a
clean-board regression would lose the compare anyway — then replicate first.
**How to apply:** when a canary rule fires, check (a) distance/mechanism link to the change, (b) champion/plain
same-job cleanliness on that board. Also: referee scoring beads wait for a running builder job (load clocks both).
