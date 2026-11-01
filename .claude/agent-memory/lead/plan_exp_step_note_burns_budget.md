---
name: plan-exp-step-note-burns-budget
description: Builder logged a mid-step note with `lab.py exp step`, which counts a builder step (E275 1 of 2 done shown as 2/2) → spec "log once at the end with exp step --note"
metadata:
  type: feedback
---
`lab.py exp step E<n> --note` counts a builder step; there is no separate note command the builder used correctly. E275 (10-31): step 1 done, the builder tried `exp note`, fell back to `exp step`, and the record showed 2/2 with the deciding check unrun; I had to extend the budget.

Recurred E278 (10-31, next cycle): the builder logged a start note AND an end note in one step (2/3 after one step) although E275's spec said log once at the end, at the spec's tail. Extended with `lab.py exp budget E<n> --add 1 --why ...` (not a positional number).

Recurred E283 + E284 (10-31): a "start"/"started" note on the FIRST step of a new experiment (both 2 logged after 1 done), even with "LOG ONCE at END" on line 1. Pattern = first step of a fresh experiment. The fix is the open RFC comms/rfc/2026-10-30-lab-step-count-per-cycle.md (count one step per cycle); until then, at PLAN, read `exp show` steps and `exp budget --add 1 --why` right away.

**Why:** a burned step makes an experiment look over budget and forces an extension that the REPEAT WATCH and the owner read as extra spend.

**How to apply:** put "LOG ONCE ... at the END" as the FIRST line of the bead description (tail placement failed); also every bead spec ends with "Log once at the end: lab.py exp step E<n> --note '<numbers>' (not exp note)". At PLAN, if steps counted > handoffs written, check for a double log before judging budget. See [[plan-offline-go-followon-prelink-referee]].

E299 (10-31 20:26): brief showed 6/6 after 4 builder steps (start + result note in cycles 201339 and 201909). Fixed with `exp budget --add 2 --why` as bookkeeping, the reason naming both counts. At PLAN count distinct cycles in the steps list, not notes.

Waiting case (E284 s5, 10-31 11:44): the builder logged "read full-board run" while the job still ran (no read) and burned the last step; my bead said "if it still runs, leave untouched" but sat mid-description. → For a read bead gated on a job, line 1: "If <job> still runs: log NO step on E<n>; do <other bead> first." Extend once (+1 read, +1 GO follow-up).
