---
name: plan-parent-rows-base-needs-same-job-control
description: Trial job at load 31/32 beside a referee job lost to parent rows on every arm (E429/E413/E433 11-07, free 48-59 vs 2) → launchers need a plain control board in the same job
metadata:
  type: feedback
---
A launcher that judges arms against the parent's stored rows needs at least one plain-parent control board in the same job; parent rows only hold when machine load matches.
**Why:** combined job e429e413 (18 boards, load ~31 of 32 cores, v64 referee job alongside) lost on every arm, even boards the arm can't touch: 120-ch free 48-59 vs v63's 2, vias 120 vs 236, every run at full budget. E428 (block-first) also failed big in the same hours. Unjudgeable → diagnose E436 (pcb-wip0j).
**How to apply:** at PLAN, if trial rows show the free class jumping and secs ≈ budget, suspect load before the arm; spec relaunches with a control board and parallel cap ≤ 20, after the referee job ends. Also: `bd update --notes` replaces notes; use --append-notes. Related [[plan-reuse-base-arm-rows-for-launch]].
