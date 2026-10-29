---
name: plan-builder-background-bash-dies-spec-foreground
description: Builder ran a shell measure script as a background Bash task (gpu-run takes only python) and it died at step end (E213 pcb-ge14, 0-byte summary) — spec foreground, one run per call
metadata:
  type: feedback
---
A builder measuring step (E213 pcb-ge14, 10-29) launched `sh scripts/e213_follow.sh 5 20` as a background Bash task because tools/gpu-run only accepts python scripts; the step ended, the task died, f5.summary.txt was 0 bytes and no numbers came back. One whole builder step lost.

**Why:** background tasks die when a step ends (STATUS Risks), and builders reach for them when a script is not python.

**How to apply:** in every builder spec with runs of a few minutes, write "foreground, one run per Bash call, timeout 600000" (read the run time from file timestamps first); for anything over ~9 min, "through tools/gpu-run with a python wrapper, job id in notes". Related: [[plan-foreground-spec-check-route-runtime]].
