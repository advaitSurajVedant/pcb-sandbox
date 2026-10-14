---
name: e8-dev-waves-launch
description: pcb-2kal S8 dev waves under e8 - how a wave is launched (gpu-run refuses scoreboard/ scripts; wave_io.py pre/post + eval/jobs/aa_runs.py), job ids, the w1 subset runner and its gpu-run gap (F3)
metadata:
  type: project
---

**STATE 2026-10-14 16:55 (pcb-2kal step 1 done; handoff comms/handoffs/referee/2026-10-14-pcb-2kal-step1.md):**
wave 1 = job e8-s8-dev-w1-20261014-165240 (started 16:52, about 3.35 h). launch.md's `tools/gpu-run ...
scoreboard/tools/e8_dev_waves.py run` is REFUSED by gpu-run (exit 64: script must live under router/ or eval/).
Each wave: `python3 runs/referee/pcb-2kal/wave_io.py pre K` (refuses on load/tree), then bare
`tools/gpu-run e8-s8-dev-wK uv run python eval/jobs/aa_runs.py runs/referee/pcb-n0h7/s8/job/waveK.json`; when
runs/jobs/<id>/exit_code exists: `wave_io.py post K <job id>` (same readings.jsonl, gate unchanged).
Subset runner scoreboard/tools/e8_subset_runs.py (13 tests, dry run runs/referee/pcb-2kal/dry.py: 0 problems) also
cannot be a gpu-run job: F3 to the lead (foreground batches or an eval/jobs wrapper = release question).

**Why:** I knew gpu-run's rule (see [[gpu-run-detached-eval]]) but wrote launch.md in pcb-n0h7 without checking it.
**How to apply:** before writing any launch command for a long job, check its script path against gpu-run's rule
(router/ or eval/ only); a tool in scoreboard/tools/ runs either through an existing eval/jobs entry or in the
foreground under about 10 min.
