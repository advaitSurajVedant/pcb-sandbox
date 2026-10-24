---
name: plan-stored-gate-met-register-own-candidate-and-every-run-risk
description: PLAN after a last-stage add-on (finisher) meets its stored-board gate in k of 3 runs - wire as opt-in switch on the champion's registration-commit command, own candidate file, Referee 3-run job with an r1 "nothing gainable" stop; plan the failing-run case as the next step while it screens
metadata:
  type: feedback
---
When an add-on that acts after the champion (E066 bundle finisher, 2026-10-24) passes its stored-board gate in 2 of 3 runs:
- Wire it as an opt-in switch, default off = champion byte-for-byte; deadline from the router's own start + budget_s - margin; kill the subprocess at it; one summary line per board for the Referee.
- Register it under its OWN candidate file (id = the line name, v1), command = champion's command from its registration commit (`git show <reg commit>:router/candidates/<file>`), never the file's current command (fr-keepout.json held v46, champion v40 = da9944fc).
- Referee: one 3-run job; stop after r1 only if no champion-unclean board is clean in r1 (nothing gainable) or T0/T1 appears.

**Why:** the gain rule counts a board only when it is clean in EVERY run; a fix that works in 2 of 3 stored runs likely misses it, so the failing-run case is the obvious next builder step and keeps the builder busy during the ~9 h screen.

**How to apply:** at the PLAN after registration, spec the failing-run fix as v2 (superset; see [[plan-superset-version-screen-replaces-parent-confirm]]) while v1 screens; pre-create the Referee task blocked-by the registering task ([[plan-referee-task-blocked-by-registering-task]]).
