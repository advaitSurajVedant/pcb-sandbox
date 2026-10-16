---
name: plan-window-step
description: Lead PLAN when nothing was scored since the last REVIEW and the next builder steps are a side-line block and/or the active line's next window step: confirm the order, spec the next step as a bead, in about 25 tool calls and no raw-row analysis
roles: [lead]
created: 2026-10-16
verified_by: [PLAN c20261016-014019 (placement block kept first, router window step 6 pcb-i5ps specced behind it), about 22 tool calls]
---
## When to use
- [plan-window-step-1] (+0/-0) The last REVIEW handoff's "next" already names the builder step, the Referee is polling a running job, and no Referee report or verdict is newer than that REVIEW. Not when a confirm verdict, a hidden-test answer or a human message arrived: those change best, champion or plan; read them first.

## Steps
- [plan-window-step-2] (+1/-0) Checklist Write + one survey call: `wc -l STATUS.md; rg -n "^## " STATUS.md; bd ready -n 20; ls -t comms/rfc/ comms/ops/ scoreboard/reports/ comms/handoffs/*/ | head`. Then Read STATUS from Results on, the last lead handoff and the newest ops report in one message.
- [plan-window-step-3] (+1/-0) One call: `bd show` the lead tasks and the ready builder task (`cut -c1-220`), `bd list -s in_progress`, `tools/gpu-run --status <job>`. The ledger: `rg -n "^\|" comms/plans/methods.md | cut -c1-700` and the active row's next cell by `sed -n '<row>p' | awk -F'|' '{print $7}'`.
- [plan-window-step-4] (+1/-0) No raw rows in PLAN. A question that needs eval rows, logs or code (why a stage stops, which boards flip) goes into the next bead as its PART 1 (a table from stored files, routing only if the files lack it), with the run folder named (`ls runs/eval/ | rg <version>`), never answered here.
- [plan-window-step-5] (+1/-0) Spec the next window step with targets and must-not-break boards from the Referee's Results lines, the registered command as the fast loop's base (pinned CPUs, foreground under 8 min), program.md's submit rule, done-when files and a 1-step budget. `bd create ... --json | rg -o '"id": *"[^"]*"'`, then `bd dep add <new> <block bead>` and `bd ready -l role:builder` to check the order.
- [plan-window-step-6] (+1/-0) Ledger next cell by a script file (runs/lead/<cycle>/cell.py; split on '|', assert the row name, replace field 6, point to `git show <HEAD>:comms/plans/methods.md`). STATUS: Edit the Next header and its Builder lines only.
- [plan-window-step-7] (+0/-0) Handoff, then memory last.

## Verify
- [plan-window-step-8] (+1/-0) `git diff --stat comms/plans/methods.md` shows 1 insertion, 1 deletion; `bd ready -l role:builder` lists only the step meant to run now.

## Pitfalls
- [plan-window-step-9] (+1/-0) A Bash call with `$(...)`, a for loop or a quoted brace is refused by the shell guard ("cannot be statically analyzed"): use plain commands or a script file.
