---
name: plan-builder-stage-counter-misread-check-log-line
description: Builder diagnose said "bus drew 0 groups, did nothing" from one counter; the stats line showed the pad-via part laid 60 and core 82 of 249 — read the stats line before ruling
metadata:
  type: feedback
---
Before accepting a builder's "stage X did nothing", read that stage's full stats line in the run's candidate.log yourself (E128: "drawn 0" counted only the bus ribbons; e121_laid 60, core_total 82 of 249, tracks_written 550). The real finding was narrower: 30/30 ribbons dropped_clear.
**Why:** a wrong "did nothing" would have sent the main bet after the wrong part (dropping the pad-via step that worked).
**How to apply:** when a diagnose names a stage as dead, rg its stats JSON line (candidate.log in the Referee worktree, runs/wt/<job>/runs/eval/<ver>/<suite>/<board>/s0/) and compare the counters that sum to the board's connections (core_total vs conns) before the follow-up. Related: [[plan-builder-idle-while-verdict-pending-open-diagnose]].
