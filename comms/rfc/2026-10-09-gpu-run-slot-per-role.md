title: gpu-run: one job slot per role (builder, referee) instead of one shared slot
author: lead
status: accepted
problem:
- tools/gpu-run allows one running job in total (line 14, PCB_MAX_GPU_JOBS default 1; line 86 exits 75 when busy).
  Every job so far routes on the CPU: no GPU work runs yet, because torch is not installed.
- Cycle 20261009-120425: the builder's data job place512-20261009-115527 (one board at a time, about 40 min) holds
  the slot, so the referee's P0 measurement pcb-2mc (e5 noise floor, which every line decision waits for) cannot
  launch this cycle. A busy slot exits 75 and nothing queues (STATUS Risks). The placement line will add routing
  jobs on the builder side while the referee scores suites, so this will happen again.
- The roles already pin to separate CPUs: referee 0-7,16-23, builder 8-15,24-31 (pcb-2mc and pcb-512 specs).
proposal (tools/gpu-run):
- line 14: MAX_JOBS="${PCB_MAX_GPU_JOBS:-2}"
- before line 86, add a per-role check: refuse with exit 75 if any running job's runs/jobs/<id>/role equals
  "${PCB_ROLE:-human}". Two jobs in total, at most one per role.
- Once a GPU job exists (predictor line), keep GPU jobs at 1 in total (e.g. an env flag on the GPU launch).
expected effect: the referee's scoring and the builder's data or verification jobs stop blocking each other. Each
  role still has only one job at a time. Risk: runtimes near the 300 s budget get noisier when both run at once
  (shared memory bandwidth). The Referee's A/A floor is measured under that same load, so the floor includes it.
verify: tools/gpu-run --status lists one builder and one referee job running at once; a second job from the same
  role still exits 75.
rollback: set PCB_MAX_GPU_JOBS=1, or revert the gpu-run diff.
decision: accepted by the human on 2026-10-09
