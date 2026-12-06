---
name: plan-version-add-needs-approval
description: lab.py version add refused by session approval (v75 12-06, twice) → RFC + park bead + give the idle machine to other work, gating the directive version before the job's 2nd half
metadata:
  type: feedback
---
`python3 tools/lab.py version add ...` came back "This command requires approval" for builder and lead (v75, 12-06), even as a plain call. No rule in settings/hooks names it; agents can't change it.

**Why:** a refused registration blocks Referee scoring; the builder kept the bead in_progress and would retry, and the prep bead it said "after registration" sat idle.

**How to apply:** after the 2nd refusal: RFC in comms/rfc/ (option A owner runs the exact command, B allow it) + one [human] line; set the register bead open, unassigned, description "do not attempt"; give the idle machine to the next job but split it (run 1 only) so the directive's version goes before run 2 once registered. Rewrite bead descriptions (not notes).
