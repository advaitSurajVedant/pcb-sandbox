---
name: plan-job-ended-rule-clear-lead-reads-and-stops
description: When a main-bet read task waits but its job has ended and the pre-ruled check is plainly missed, the lead reads the summary JSON itself, stops the experiment and closes the read task, freeing the builder step and the blocked Referee task
metadata:
  type: feedback
---
At PLAN, if the deciding job has finished (gpu-run --status says exit=0) and the read task is still open, read the
job's summary file (runs/builder/<exp>/<tag>.json: summary + rows) in 1-2 calls. If the pre-ruled check is plainly
missed (no qualifying board), `lab.py exp stop` with the numbers, `bd close` the read task with the lead's read, close
the "score if registered" task "not needed", and start the next main-bet idea in the same PLAN.

**Why:** E074 10-24: lvyc waited a whole cycle behind E076's step; route17b (1047 vs 831 opens, no new clean board)
needed no builder judgment. Stopping it at PLAN freed the builder step for the new bet (E077) and unblocked the
Referee's placement re-measure (d90n) the same cycle.

**How to apply:** only when the rule is unambiguous; if a board is borderline (flipper, v40 1 of 3), the lead's read
still decides by the written rule ("v40 never finishes" excludes it). Re-link directives from the stopped exp
([[plan-relink-directive-from-stopped-experiment]]): `directive read` needs both --reading and --plan, one --exp.
