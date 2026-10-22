---
name: plan-futile-confirm-holds-slot-no-job-stop
description: PLAN ordering a confirm (r2+r3) - first check it can still change line_gain under program.md's no-lost-board rule; no agent can stop a gpu-run job, so a futile confirm blocks the next version's screen for hours
metadata:
  type: feedback
---
Before ordering a version's 2 confirm runs, check they can still change its line_gain under program.md's rule (no
board clean in every bar run may be unclean; program.md excuses nothing). A bar board lost in the screen run = NO
already, whatever r2/r3 show; a screen word that excuses it (pre-ruled "no lever acted") does not carry into line_gain.
No agent can stop a gpu-run job: the tool has no stop mode and sandboxed Bash cannot see host pids (RFC
comms/rfc/2026-10-22-gpu-run-stop.md asks for `--stop`). So a launched job holds the role's only slot to its end.
**Why:** PLAN c20261022-100351-c1 ordered "GAIN -> v42's screen if registered, else v40's r2+r3 at once"; v42 was one
builder step away; the Referee launched v40 r2+r3 (10:16-14:45) and its own frozen confirm tool already read NO from
r1 (Horticulture lost). v42's screen waits ~3 h.
**How to apply:** when the screen lost a bar board and v(N+1) targets that board and is <=1-2 builder steps from
registering, order "hold: no launch until v(N+1) registers or its task closes" (idle Referee steps also free the
measuring cap). Launch v(N)'s confirm only if it can still read YES, or when nothing better can use the slot for hours.
If the human adds a stop option, rule in the bead when a stop is allowed. Related:
[[plan-superset-version-screen-replaces-parent-confirm]].
