---
name: plan-diag-arm-vs-version-regress-check-env-first
description: Version built from a winning diag arm regressed on the Referee's run 1 (v70 karabas 26 v arm 10 v base 15-19) → rule gate now, env/DSN diff bead; also run exp similar before exp new (E533 dup of E397)
metadata:
  type: feedback
---
When the Referee's first replicate of a version made from a diag arm shows the opposite of the arm (E530 v70 karabas 26 v E526 notrunk arm 10, base v69 15-19), and the board is pre-registered deterministic: rule the gate NOT MET at PLAN (append-notes on the referee bead), then a p0 offline bead diffing the arm's env v the Referee spec + dry-run DSN fixed-item counts (spec still passed PCB_E329 + trunk dir while v70 set NOTRUNK internally).
Also: I created E533 (PSLab blocker origin) and only then saw E397 had answered it (non-trunk boards: FR-own wires block). Run `exp similar` with mechanism words AND read the top lessons before `exp new`; stop a dup unrun with the pointer.
**Why:** watching a 12 h job to the end wastes the rig when one deterministic replicate decides; duplicate diags inflate the diagnose counter (187).
**How to apply:** peek results.jsonl of the Referee's t1 for the gated board each PLAN while a job runs. See [[plan-diag-arm-env-leaks-into-version]], [[plan-gate-decided-before-job-ends]].
