---
name: seed-spread-check
description: Before any multi-seed spread run, verify the seed reaches the stochastic part of the router; fr-keepout seeds were inert (2026-10-08)
metadata:
  type: feedback
---

Before you spend the GPU slot on a seed-spread measurement, grep the router to see whether `seed` reaches
the component that varies. In fr-keepout (as of router c2bf1ad), the seed goes into `info` only. Freerouting
runs with `-mt 1` and no seed, so its output for a given input is deterministic. Coldfire s0 and s1 matched
exactly, and only routed_sha differed (uuids).

**Why:** pcb-6sh was planned as a seed spread, but the only real noise source is wall-clock `job_timeout`
under CPU load. That explains v4 coldfire .745 (loaded) vs v5 .893 (idle). A seed sweep at low load
measures repeatability, which is about zero. It does not measure the delta threshold.

**How to apply:** for time-bounded Freerouting candidates, take noise thresholds from load-perturbed runs
(record `uptime` at launch). Check `fr_final` and `job_timeout_s` in candidate_info. Builder bead pcb-4ba
tracks wiring the seed through. See also [[gpu-run-detached-eval]].
