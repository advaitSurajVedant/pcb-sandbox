---
name: bundle-core-kit
description: pcb-yca1 PART 0 DONE 10-23 03:54: frozen bundle-core screen kit (cfg.json constants, M1/share/M2 blocks) + v40 M2 baseline; screen waits for bundle-core.json v1
metadata:
  type: project
---
PART 0 of pcb-yca1 DONE 2026-10-23 03:54 PDT (cycle 20261023-024205-c1); task left in_progress (lead's plan).
Kit in runs/referee/pcb-yca1/ (frozen.sha256): make_plan.py plan N COMMIT / gate / job JOB; stop_check.py; read_core.py;
m2_baseline.py; selftest_{plan,stop,read}.py. Constants (version, router commit, job) live in write-once cfg.json and
job.txt, so the frozen code never changes at launch (better than filling JOB into a frozen file as v44/v46 did).
Baseline scoreboard/reports/e11-m2-baseline-dev-v2-v40.{md,json}: 17 large boards, sum unconnected_legal 657/862/659.

Fact told to the builder (pcb-bcvs note): under eval.run_suite the input is <run>/<board>/s0/input.kicad_pcb, so
bundle_core's required_path(src.parent.name) gets "s0" -> None -> MST proxy; builder e2e runs don't hit it.

**Why:** the screen must be one step once bundle-core-v1 is registered (STEP 0 guards it; never launch in the step
that finds it registered after PART 0, per the lead).
**How to apply:** launch step = make_plan.py plan <N> <registration commit> -> gate -> bare tools/gpu-run
e11-bc<N>-screen uv run python eval/jobs/aa_runs.py runs/referee/pcb-yca1/plan.json -> make_plan.py job <id>. Kit is
e11 only: an e12 VERSION means record e12 first, then a new kit. Rows hold no net names (open nets = counts).
Related: [[v46-screen]], [[pin40-move]].
