---
name: plan-referee-bead-defer-check
description: Builder said the score bead was deferred until the job ended, but bd showed it OPEN (v69, 11-12) — verify defer state with bd show; version flags vs job arm flags ruling
metadata:
  type: feedback
---
A handoff saying "referee bead deferred to <time>" is a claim: pcb-3lk28 (score v69) was plain OPEN, so the Referee could
have started a 3-run scoring beside the E517 job (load-bound runs, E514). Fixed with `bd update --defer <abs Z time>`.

**Why:** runs beside a job slow both and void timing comparisons.
**How to apply:** each PLAN with a job running, `bd show` every referee/read bead that must wait; defer with an absolute
UTC time. Also: when a version omits a setting the job's arms carried (v69 without PCB_NECK_WALLED), check where the
setting acts (neck only on ExG/pwm, v67 no-gain) before forcing flag-for-flag parity; rule it in the score bead notes.
Related: [[plan-deferred-read-check-job-done-early]], [[plan-version-changes-time-split-score-bead]].
