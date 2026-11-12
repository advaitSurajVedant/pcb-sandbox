---
name: plan-launch-two-steps-circular-gate-note
description: gpu-run refuses uncommitted code so a new launch script costs 2 builder steps; my "start only when X closed" note on a launch bead was circular (X depended on its read) — E517 11-12
metadata:
  type: feedback
---
A launch whose script is written in the same step can't launch: tools/gpu-run refuses uncommitted code, the driver commits after the step. Budget launch = 2 steps (write+dry-run, then launch), plus 1 to read.
Before adding "START ONLY WHEN <bead> closed" to a bead, check `bd show` that <bead> doesn't depend (directly or via the read) on this one: E517 fc3pp had "wait for pph9f" while pph9f deps 32nid deps fc3pp.

**Why:** E517 s2 lost a cycle and needed a budget extension (4->5) on 11-12.
**How to apply:** when speccing a job step, write "step A: write + dry-run; step B: launch" and give the budget for both; check the dep chain of any gate note.
