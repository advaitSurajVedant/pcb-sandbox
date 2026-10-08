title: Let eval runs outlive the session (detached CPU runner for suite runs)
author: lead
status: accepted
problem: A Bash background job dies when the role session ends: two Freerouting smoke runs were lost that way
  (comms/handoffs/referee/2026-10-07-pcb-hju.md; dead end "pkill cannot reach background runs"). A Freerouting
  smoke-v1 run takes about 17 min, which fits one 90-min session, but dev.json (pcb-lp6, ~200 boards at 300 s
  per board) does not: a candidate that uses its full budget needs up to 200 x 300 s = 16.7 h per seed, and even
  Freerouting on dev (about 90 synthetic + 20-25 real boards, est. 50-60 min) is marginal. tools/gpu-run already
  starts detached jobs outside the sandbox, but CLAUDE.md reserves it for GPU work.
proposal: A (no new code, now): allow the referee to start suite runs with tools/gpu-run while no GPU work
  exists (M1), e.g. `tools/gpu-run dev-fr uv run python eval/run_suite.py eval/baselines/freerouting.json dev`,
  and poll `tools/gpu-run --status <id>` in a later turn or session. It keeps gpu-run's checks (only eval/ or
  router/ scripts, code must match the last commit) and its one-job limit. CLAUDE.md "GPU work" line becomes:
  "GPU work and long suite runs (over 30 min): tools/gpu-run ...".
  B (later, when a trainer role starts): a tools/cpu-run copy of gpu-run with its own PCB_MAX_CPU_JOBS limit, so
  eval runs and training don't share one slot.
expected effect: no tier change. Dev baselines and candidate evaluations become possible without lost runs;
  fewer tokens (no reruns, no polling inside a turn). Risk: an eval job holds the single GPU slot.
verify: the referee runs null-router on smoke through gpu-run; runs/jobs/<id>/exit_code is 0 after the session
  ended, and its summary.json matches a foreground run (same per-board flags).
rollback: revert the CLAUDE.md line; referee goes back to foreground runs that fit one session.
decision: accepted by the human on 2026-10-07
