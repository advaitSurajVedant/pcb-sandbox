---
name: plan-builder-background-bash-dies-spec-foreground
description: Builder ran a shell loop as a background Bash task and it died at step end — TWICE (E213 pcb-ge14 0-byte summary; E225 pcb-22tr A2 loop stopped after 1 bundle) — spec foreground, one run per call, in EVERY run spec
metadata:
  type: feedback
---
A builder measuring step (E213 pcb-ge14, 10-29) launched `sh scripts/e213_follow.sh 5 20` as a background Bash task because tools/gpu-run only accepts python scripts; the step ended, the task died, f5.summary.txt was 0 bytes and no numbers came back. One whole builder step lost.

**Why:** background tasks die when a step ends (STATUS Risks), and builders reach for them when a script is not python.

**How to apply:** in every builder spec with runs of a few minutes, write "foreground, one run per Bash call, timeout 600000" (read the run time from file timestamps first); for anything over ~9 min, "through tools/gpu-run with a python wrapper, job id in notes". Related: [[plan-foreground-spec-check-route-runtime]].


**Repeat 10-29 (E225 pcb-22tr):** my spec named gpu-run only for the long arm; the builder ran the second arm as `bash scripts/e225_a2_all.sh` in the background (gpu-run = 1 job/role, already held) and it died 1 bundle in. Write the foreground line for EVERY arm in the spec, not just the long one; check at PLAN by file mtimes under the run dir (pgrep can't see other sandboxes' processes).
