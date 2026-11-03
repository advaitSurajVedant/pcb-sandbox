---
name: plan-launcher-kill-shorter-than-router-two-arms
description: E311 11-03 all 14 rows "route timeout" with no label, but the router finished on disk; launcher killed at budget+300 while e182_both runs plan+v40 arms in series (~2x budget), and the kill orphaned the child
metadata:
  type: feedback
---

A label job whose rows all read "route timeout" may be the launcher's wait, not the router: E311 (11-03) killed each
layout at budget+300 s, but e182_both runs its plan arm and v40 arm one after the other (bobc k0: 1055 + 1054 s,
elapsed 2147 s vs kill at 1410 s). The kill hit `uv run` only; the router kept going and wrote routed.kicad_pcb
(12 of 31 dirs), so labels were recoverable without routing, and real concurrency was ~2x --jobs.

**Why:** a 3 h learning run nearly produced 0 labels; I only caught it by reading one router.log's elapsed_s vs the
row's route_s.

**How to apply:** at PLAN, when a label job's rows are all timeouts/failures, open one layout dir: compare router.log
elapsed vs row route_s and check for routed.kicad_pcb before calling it a routing failure. Specs for launchers of the
v40 pipeline: timeout >= 2 x budget + margin, kill the process group, label any routed board that appears. A launcher
fix does NOT reach a job already running it (E311's part of e313-lanes kept the old b+300 kill after pcb-ocs3y): plan a
--relabel after that job ends, or the relaunch with the fixed launcher. Related:
[[plan-count-rows-before-trusting-job-eta]], [[plan-check-launcher-line-before-job-trust]].
