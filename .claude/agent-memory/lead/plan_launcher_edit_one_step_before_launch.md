---
name: plan-launcher-edit-one-step-before-launch
description: gpu-run refuses a launcher edited in the same builder step (driver commits at step end) — spec launcher edits one step before the launch
metadata:
  type: feedback
---
A launcher script edited in a builder step cannot be run with tools/gpu-run in that same step: gpu-run refuses uncommitted files, and the driver commits only at step end. E450 s4 (11-08) lost its whole confirm run this way.

**Why:** a lost step on a last-budget experiment forces an extension or a stop on thin evidence.
**How to apply:** when a spec needs a new or changed launcher, put "write + dry-run, do not launch" in step N and "launch first" in step N+1 (as E453 s4/s5). If a launch fails like this, extend once for the tooling loss with a hard stop.

Recurred 11-11 E509: I specced "build arms + gpu-run Aleste" in one step; gpu-run refused uncommitted code, step lost. Any build step whose job needs gpu-run: launch is the NEXT bead.
